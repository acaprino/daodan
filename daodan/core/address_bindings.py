"""Step 8 address evidence specific to one declared deployment or one call site."""
from __future__ import annotations

from collections import defaultdict
from functools import cached_property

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
    starts = defaultdict(dict)
    for start in model.get("starts", ()):
        image = start.get("image") or {}
        file, unit, root = (image.get(k) for k in ("compose_file", "compose_service", "context"))
        if file and unit and root and start.get("root") == root:
            starts[file][unit] = image
    inventory = None
    for profile in model.get("profiles", ()):
        file = profile.get("declared_in")
        if profile.get("tool") != "compose" or file not in starts:
            continue
        env = profile.get("config", {}).get("env", {})
        wanted = {}
        for unit, image in starts[file].items():
            for key, value in env.get(unit, {}).items():
                if isinstance(value, str) and value == image.get("env", {}).get(key) and key not in image.get("dotenv", {}):
                    wanted[unit, key] = value
        if not wanted:
            continue
        if inventory is None:
            inventory = _Inventory(facts.store)
        for (unit, key), line in address_settings.environment_lines(inventory, file, wanted).items():
            source = {"profile": profile["profile"], "file": file, "unit": unit, "line": line}
            yield key, starts[file][unit]["context"], wanted[unit, key], source


class Bindings:
    def __init__(self, manifest, facts, references, registry):
        self.manifest, self.facts, self.registry = manifest, facts, registry
        self.snapshot = http_wrappers._Snapshot(facts)
        self.references = references

    @cached_property
    def deployments(self):
        by_key = defaultdict(list)
        for key, root, value, source in _deployments(self.manifest, self.facts):
            by_key[key].append((root, value, source))
        return by_key

    def _answer(self, host):
        return {"host": host, "grade": "inferred", "services": sorted(self.registry.get(host, ()))}

    def _configured(self, setting, template):
        result = {"configuration": setting}
        candidates = defaultdict(list)
        for root, value, source in self.deployments.get(setting["key"], ()):
            if root == "." or setting["file"].startswith(root + "/"):
                candidates[source["profile"]].append((value, source))
        choices = []
        for profile in sorted(candidates):
            if len(candidates[profile]) != 1:
                continue
            (value, source), = candidates[profile]
            if host := _destination(value, template):
                choices.append({"source": source, **self._answer(host)})
        if choices:
            result["profiles"] = choices
        return result

    def _expression(self, tree, value):
        """Follow uniquely bound names only. Never use Facts.literal's environment or default fallback."""
        visited = set()
        value = flows._unwrapped(value)
        while value is not None and value.type in flows.NAMES:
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
            tree = self.facts.tree(target["file"])
            if not isinstance(tree, flows.Tree):
                return None, None
            value = flows._unwrapped(tree.placed.get((target["line"], target["column"])))
        return tree, value

    @cached_property
    def callers(self):
        result = defaultdict(list)
        for ref in self.references:
            if (ref.get("resolution") == "resolved" and ref.get("target_id") and not edge_view.uncertainty(ref)
                    and not edge_view.undecided(ref) and ref.get("confidence") != edge_view.OBSERVED):
                result[ref["target_id"]].append(ref)
        return result

    def _arguments(self, tree, name, template):
        """Reuse the HTTP wrapper proof of a position, including shadowing, rest and receiver checks."""
        owner = self.facts.enclosing(tree.file, entries._at(name)[0], column=entries._at(name)[1])
        if not owner or not self.facts.own_node(owner["id"]):
            return
        text = entries._text(tree.source, name)
        reads = self.facts.reads.get((tree.file, *entries._at(name)), ())
        if (len(reads) != 1 or reads[0].get("caller") != owner["id"] or reads[0].get("detail") != "parameter"
                or edge_view.uncertainty(reads[0]) or secret_mask.named_credential(text, "x")):
            return
        declared = self.snapshot.declared(owner, text)
        if ([d["kind"] for d in declared] != ["parameter"] or self.snapshot.unresolved(owner)
                or self.snapshot.unread(owner) or self.snapshot.reads_arguments(owner)):
            return
        index, _ = http_wrappers._place(owner, tree, declared[0], text)
        if index is None:
            return
        for ref in self.callers.get(owner["id"], ()):
            caller = self.facts.own_node(ref.get("caller"))
            call = flows._read_call(self.facts, ref, ref["parts"])
            if not caller or isinstance(call, str) or index >= len(call["args"]):
                continue
            if any(arg is None or arg.type in ("spread_element", "list_splat") for arg in call["args"][:index + 1]):
                continue
            home, arg = self._expression(call["tree"], call["args"][index])
            if arg is None:
                continue
            if setting := address_links._setting(self.facts, home, arg):
                proof = self._configured(setting, template)
            else:
                literal = entries._string(arg, home.source, home.grammar, exact=True)
                host = _destination(literal, template)
                if not host:
                    continue
                proof = self._answer(host)
            yield {"caller": {"function": caller, "file": ref["file"], "line": ref["span"][0],
                              "column": ref["span"][1]}, **proof}

    def authority(self, tree, name, scheme, authority):
        template = f"{scheme}://{authority}"
        home, node = self._expression(tree, name)
        if node is not None and (setting := address_links._setting(self.facts, home, node)):
            return self._configured(setting, template)
        if name.type in flows.NAMES and (arguments := list(self._arguments(tree, name, template))):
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
            tree, node = self._expression(call["tree"], value)
            if node is not None and (setting := address_links._setting(self.facts, tree, node)):
                yield {"file": ref["file"], "line": ref["span"][0], "column": ref["span"][1], "function": function,
                       "host": None, "grade": "unresolved", "services": [], **self._configured(setting, None)}


def reached(rows, seen, followed, profile):
    """A helper has no universal argument. Select only the calls the trace actually followed."""
    calls = {(edge["from"], edge["to"], edge["site"]) for edge in followed
             if edge["type"] == "chiama" and edge.get("origin") == "diretto" and not edge_view.uncertainty(edge)}
    for row in rows:
        if row["function"] not in seen:
            continue
        base = dict(row)
        arguments = []
        for argument in base.pop("arguments", ()):
            caller = argument["caller"]
            if (caller["function"], row["function"], f"{caller['file']}:{caller['line']}") in calls:
                arguments.append(argument)
        for argument in arguments or [{}]:
            item = {**base, **argument}
            sources = [s for s in item.pop("profiles", ()) if profile is None or s["source"]["profile"] == profile]
            for source in sources or [{}]:
                yield {**item, **source}
