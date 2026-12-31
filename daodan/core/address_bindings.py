"""Step 8 address evidence specific to one declared deployment or one call site."""
from __future__ import annotations

from collections import defaultdict
from functools import cached_property
from inspect import Parameter, Signature

from daodan.core import address_links, address_settings, address_sites, edge_view, entries, flows, http_wrappers, premap, secret_mask
from daodan.core.module_inventory import _Inventory


def _destination(value, template):
    """A complete client URL, or one authority substitution. A path cannot supply a host."""
    if not value or any(c.isspace() or c in "@\\${}" for c in value):
        return None
    if template:
        if any(c in value for c in "/?#"):
            return None
        value = template.replace(address_sites.HOLE, value)
    return address_links._host(value)


def _deployments(manifest, facts):
    """Use only the service's own build context and a public assignment matching its Compose model."""
    try:
        model = premap.load_record(manifest)
    except premap.Unavailable:
        return
    profiles = defaultdict(list)
    for row in model.get("profiles", ()):
        if row.get("tool") == "compose" and row.get("profile"):
            profiles[row["declared_in"]].append(row)
    starts = defaultdict(list)
    for start in model.get("starts", ()):
        image = start.get("image")
        if not isinstance(image, dict):
            continue
        file, unit, root = (image.get(k) for k in ("compose_file", "compose_service", "context"))
        if (file and unit and root and start.get("root") == root
                and start.get("declared_in") == f"{file}#services.{unit}"):
            starts[file].append(image)
    if not starts:
        return
    inventory = _Inventory(facts.store)
    for file, images in starts.items():
        wanted = {(image["compose_service"], key): value for image in images
                  for key, value in image.get("env", {}).items()
                  if isinstance(value, str) and key not in image.get("dotenv", {})}
        lines = address_settings.environment_lines(inventory, file, wanted) if wanted else {}
        for profile in profiles[file] or [None]:
            for image in images:
                unit = image["compose_service"]
                if profile and unit not in profile.get("units", ()):
                    continue
                source = {"file": file, "unit": unit}
                env = image.get("env", {})
                if profile:
                    source["profile"] = profile["profile"]
                    env = profile.get("config", {}).get("env", {}).get(unit, {})
                declarations = {key: (value, {**source, "line": lines[unit, key]}) for key, value in env.items()
                                if (unit, key) in lines and wanted[unit, key] == value}
                yield source.get("profile", ""), image["context"], declarations


def _python_signature(tree, formal):
    """The graph locates the callee. Let Python bind its syntax nodes without importing the project."""
    kind = (Parameter.POSITIONAL_ONLY if any(p.type == "positional_separator" for p in formal)
            else Parameter.POSITIONAL_OR_KEYWORD)
    parameters = []
    try:
        for item in formal:
            if item.type == "positional_separator":
                kind = Parameter.POSITIONAL_OR_KEYWORD
                continue
            if item.type == "keyword_separator":
                kind = Parameter.KEYWORD_ONLY
                continue
            pattern = http_wrappers._pattern(item)
            if pattern is None:
                return None
            if pattern.type in ("list_splat_pattern", "dictionary_splat_pattern"):
                kind = Parameter.VAR_POSITIONAL if pattern.type == "list_splat_pattern" else Parameter.VAR_KEYWORD
                pattern = next(iter(pattern.named_children), None)
            if pattern is None or pattern.type != "identifier":
                return None
            default = item.child_by_field_name("value")
            parameters.append(Parameter(entries._text(tree.source, pattern), kind, default=default or Parameter.empty))
            if kind == Parameter.VAR_POSITIONAL:
                kind = Parameter.KEYWORD_ONLY
        return Signature(parameters)
    except ValueError:
        return None


def _bind_python(call, signature, receiver):
    """Keep omission distinct from a supplied expression whose value is unknown."""
    positional, named = [None] * receiver, {}
    for key, value in entries._arguments(call["node"], call["tree"].source):
        if value.type in ("list_splat", "dictionary_splat") or key in named:
            return None
        if key is not None:
            named[key] = value
        elif named:
            return None
        else:
            positional.append(value)
    try:
        return signature.bind(*positional, **named).arguments
    except TypeError:
        return None


class Bindings:
    def __init__(self, manifest, facts, references, registry):
        self.manifest, self.facts, self.registry = manifest, facts, registry
        self.snapshot = http_wrappers._Snapshot(facts)
        self.references = references
        self._hidden_lines = {}

    @cached_property
    def deployments(self):
        return list(_deployments(self.manifest, self.facts))

    def _public(self, tree, value):
        if tree.file not in self._hidden_lines:
            text = tree.source.decode("utf-8")
            try:
                masked = secret_mask.mask_prompt(text, tree.file)
            except ValueError:
                self._hidden_lines[tree.file] = None
            else:
                self._hidden_lines[tree.file] = {i for i, (a, b) in enumerate(zip(text.split("\n"), masked.split("\n")))
                                                 if a != b} if text.count("\n") == masked.count("\n") else None
        hidden = self._hidden_lines[tree.file]
        return hidden is not None and not any(i in hidden for i in range(value.start_point[0], value.end_point[0] + 1))

    def _answer(self, host):
        return {"host": host, "grade": "inferred", "services": sorted(self.registry.get(host, ()))}

    def _configured(self, setting, template):
        result = {"configuration": setting}
        candidates = defaultdict(list)
        for profile, root, declarations in self.deployments:
            if flows._under(setting["file"], root):
                candidates[profile].append(declarations.get(setting["key"]))
        choices = []
        for profile in sorted(candidates):
            if len(candidates[profile]) != 1 or not candidates[profile][0]:
                continue
            (value, source), = candidates[profile]
            if host := _destination(value, template):
                choices.append({"source": source, **self._answer(host)})
        if choices:
            result["profiles"] = choices
        return result

    def _expression(self, tree, value, declarations):
        """Follow uniquely bound names only. Never use Facts.literal's environment or default fallback."""
        visited = set()
        value = flows._unwrapped(value)
        while value is not None:
            if not self._public(tree, value):
                return None, None
            if value.type not in flows.NAMES:
                break
            name = entries._text(tree.source, value)
            at = (tree.file, *entries._at(value))
            reads = self.facts.reads.get(at, ())
            if (len(reads) != 1 or reads[0]["parts"] != [name] or edge_view.uncertainty(reads[0])
                    or secret_mask.named_credential(name, "x")):
                return None, None
            targets = self.facts.constants(name, *at)
            if len(targets) != 1:
                return None, None
            target = targets[0]
            if (target["id"] != (reads[0].get("binding_id") or reads[0].get("target_id"))
                    or target["id"] in visited or len(visited) >= 16):
                return None, None
            visited.add(target["id"])
            declarations.append({"file": target["file"], "line": target["line"], "name": name})
            tree = self.facts.tree(target["file"])
            if not isinstance(tree, flows.Tree):
                return None, None
            value = flows._unwrapped(tree.placed.get((target["line"], target["column"])))
        return tree, value

    @cached_property
    def callers(self):
        return http_wrappers._calls({"references": self.references})

    def _parameter(self, tree, name, owner, formal, receiver, signature):
        """Require the exact lexical parameter binding or its indexed read in this scope."""
        text = entries._text(tree.source, name)
        reads = self.facts.reads.get((tree.file, *entries._at(name)), ())
        if (len(reads) != 1 or reads[0].get("caller") != owner["id"] or reads[0]["parts"] != [text]
                or edge_view.uncertainty(reads[0]) or secret_mask.named_credential(text, "x")):
            return None
        declared = self.snapshot.declared(owner, text)
        if [d["kind"] for d in declared] != ["parameter"]:
            return None
        binding = reads[0].get("binding_id")
        if binding != declared[0]["id"] and (binding or reads[0].get("detail") != "parameter"):
            return None
        declaration = {"file": tree.file, "line": declared[0]["line"], "name": text}
        if signature is not None:
            param = signature.parameters.get(text)
            if not param or param.kind in (Parameter.VAR_POSITIONAL, Parameter.VAR_KEYWORD):
                return None
            if receiver and text == next(iter(signature.parameters)):
                return None
            return text, None if param.default is Parameter.empty else param.default, declaration
        index, _ = http_wrappers._place(owner, tree, declared[0], text)
        if index is None:
            return None
        default = None
        if tree.grammar in ("javascript", "typescript", "tsx"):
            item = formal[index + receiver]
            default = item.child_by_field_name("right" if item.type == "assignment_pattern" else "value")
        return index, default, declaration

    def _arguments(self, tree, names, template):
        """Bind only a resolved call to a readable declaration and a distinct graph caller."""
        line, column = entries._at(names[0])
        owner = self.facts.enclosing(tree.file, line, column=column)
        if (not owner or not self.facts.own_node(owner["id"]) or self.snapshot.unresolved(owner)
                or self.snapshot.unread(owner) or self.snapshot.reads_arguments(owner)):
            return
        formal, receiver, reason = http_wrappers._formals(owner, tree)
        if reason:
            return
        signature = None
        if tree.grammar == "python":
            signature = _python_signature(tree, formal)
            if signature is None:
                return
        parameters = [self._parameter(tree, name, owner, formal, receiver, signature) for name in names]
        if not all(parameters):
            return
        for ref in self.callers.get(owner["id"], ()):
            if edge_view.undecided(ref) or ref.get("confidence") == edge_view.OBSERVED:
                continue
            caller = self.facts.own_node(ref.get("caller"))
            if ref.get("caller") is None and ref.get("scope") == "module":
                caller = f"{ref['file']}::{flows.MODULE}"
            call = flows._read_call(self.facts, ref, ref["parts"])
            if not caller or isinstance(call, str) or call["node"].has_error:
                continue
            if signature is not None:
                supplied = _bind_python(call, signature, receiver)
                if supplied is None:
                    continue
            else:
                # Spreading later arguments does not change an already supplied position.
                last = max(index for index, _, _ in parameters)
                args = call["args"][:last + 1]
                if any(arg is None or arg.type in ("spread_element", "list_splat") for arg in args):
                    continue
                supplied = dict(enumerate(args))
            if not (proof := self._substitute(tree, call["tree"], supplied, parameters, template)):
                continue
            yield {"caller": {"function": caller, "file": ref["file"], "line": ref["span"][0],
                              "column": ref["span"][1]}, **proof}

    def _substitute(self, tree, caller, supplied, parameters, template):
        """Only combine arguments from this call. A leading literal slash ends the authority."""
        declarations, used = [], []
        pieces = template.split(address_sites.HOLE) if template else []
        authority = pieces[0] if pieces else ""
        setting = None
        for i, (index, default, declaration) in enumerate(parameters):
            if index in supplied:
                home, arg = self._expression(caller, supplied[index], declarations)
            elif (default is not None and self._public(tree, default)
                  and entries._string(default, tree.source, tree.grammar, exact=True)):
                home, arg = tree, default
                declaration = {**declaration, "default_line": entries._at(default)[0]}
            else:
                return None
            if arg is None:
                return None
            used.append(declaration)
            if key := address_links._setting(self.facts, home, arg):
                if setting:
                    return None
                setting = key
                literal = address_sites.HOLE
            elif template:
                literal = entries._string(arg, home.source, home.grammar, exact=True)
                if literal and literal.startswith("/"):
                    break
                if not literal or any(c in literal for c in "/?#@\\${}"):
                    return None
            else:
                return None  # a whole literal already has its own Step 6 location
            if template:
                authority += literal + pieces[i + 1]
        if setting:
            proof = self._configured(setting, authority or None)
        elif host := _destination(authority, None):
            proof = self._answer(host)
        else:
            return None
        if declarations:
            proof["declarations"] = declarations
        if len(used) == 1:
            proof["parameter"] = used[0]
        else:
            proof["parameters"] = used
        return proof

    def evidence(self, tree, names, template=None):
        """One binding walk for both constants and configuration. A withheld read has no fallback."""
        declarations = []
        authority = template
        for name in names:
            home, node = self._expression(tree, name, declarations)
            if node is None:
                break
            if len(names) == 1 and (setting := address_links._setting(self.facts, home, node)):
                proof = self._configured(setting, template)
                if declarations:
                    proof["declarations"] = declarations
                return proof
            if not template or name.type not in flows.NAMES:
                return None
            literal = entries._string(node, home.source, home.grammar, exact=True)
            if not literal or "${" in literal or any(c in literal for c in "/?#@\\:"):
                return None
            authority = authority.replace(address_sites.HOLE, literal, 1)
        else:
            if host := address_links._host(authority):
                return {"host": host, "declarations": [{"file": d["file"], "line": d["line"]} for d in declarations]}
            return None
        if all(name.type in flows.NAMES and self._public(tree, name) for name in names):
            if arguments := list(self._arguments(tree, names, template)):
                return {"arguments": arguments}
        return None

    def clients(self):
        """An indexed client's URL argument can come entirely from a setting, without a string site."""
        for ref in self.references:
            if not ref.get("external_symbols") or edge_view.uncertainty(ref) or not (spec := http_wrappers.asked(ref)):
                continue
            function = self.facts.own_node(ref.get("caller"))
            call = flows._read_call(self.facts, ref, ref["parts"])
            if not function or isinstance(call, str):
                continue
            value = flows._argument(call, spec["url"], self.facts)
            if value is None or value is flows.ABSENT:
                continue
            if proof := self.evidence(call["tree"], [value]):
                yield {"file": ref["file"], "line": ref["span"][0], "column": ref["span"][1], "function": function,
                       "host": None, "grade": "unresolved", "services": [], **proof}


def reached(rows, seen, followed, profile):
    """A helper has no universal argument. Select only the calls the trace actually followed."""
    calls = None
    for row in rows:
        if row["function"] not in seen:
            continue
        base = dict(row)
        arguments = []
        for argument in base.pop("arguments", ()):
            if calls is None:
                calls = defaultdict(set)
                for edge in followed:
                    if edge["type"] == "chiama" and edge.get("origin") == "diretto" and not edge_view.uncertainty(edge):
                        calls[edge["from"], edge["to"], edge.get("site")].add(edge.get("profile"))
            caller = argument["caller"]
            key = caller["function"], row["function"], f"{caller['file']}:{caller['line']}"
            if key in calls:
                arguments.append((argument, calls[key]))
        for argument, allowed in arguments or [({}, {None})]:
            item = {**base, **argument}
            sources = []
            for candidate in item.pop("profiles", ()):
                declared = candidate["source"].get("profile")
                if declared is None or (profile in (None, declared) and (None in allowed or declared in allowed)):
                    sources.append(candidate)
            for source in sources or [{}]:
                yield {**item, **source}
