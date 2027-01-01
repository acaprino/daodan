"""Step 8 address evidence specific to one declared deployment, cross-file binding or call site."""
from __future__ import annotations

from collections import defaultdict
from functools import cached_property
from inspect import Parameter, Signature
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from daodan.core import (
    address_links,
    address_settings,
    address_sites,
    edge_view,
    entries,
    flows,
    graph_algorithms,
    http_wrappers,
    premap,
    resolution,
    secret_mask,
    semantic_store,
)
from daodan.core.languages import _treesitter, javascript, semantic
from daodan.core.module_inventory import _Inventory
from daodan.core.snapshot_store import _unpack

MAX_BINDING_DEPTH = 16
MAX_CALLER_DEPTH = 4
MAX_LITERAL_LEN = 512

# Control-flow constructs whose child branches do not unconditionally dominate later statements.
_BRANCH_NODES = frozenset({
    "if_statement", "elif_clause", "else_clause", "for_statement", "for_in_statement",
    "while_statement", "do_statement", "try_statement", "except_clause", "catch_clause",
    "finally_clause", "with_statement", "switch_statement", "switch_case", "switch_default",
    "match_statement", "case_clause", "conditional_expression", "ternary_expression",
    "list_comprehension", "dictionary_comprehension", "set_comprehension", "generator_expression",
})
_SCOPE_BOUNDARIES = frozenset({
    "module", "program", "function_definition", "function_declaration", "function_expression",
    "function", "generator_function", "generator_function_declaration", "arrow_function",
    "method_definition", "lambda", "class_definition", "class_declaration", "class",
})
_DICT_MUTATORS = frozenset({"update", "setdefault", "pop", "popitem", "clear"})
_OBJECT_MUTATORS = frozenset({
    ("Object", "assign"), ("Object", "defineProperty"), ("Object", "defineProperties"),
    ("Reflect", "set"), ("Reflect", "deleteProperty"),
})
_DYNAMIC_ATTR_MUTATORS = frozenset({"setattr", "delattr"})


def _root_depth(root: str) -> int:
    return 0 if root in ("", ".") else len(PurePosixPath(root).parts)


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


def _node_at(tree: flows.Tree, line: int, column: int, span: list | None = None):
    start = (line - 1, column)
    end = (span[2] - 1, span[3]) if span and len(span) >= 4 else start
    return tree.root.descendant_for_point_range(start, end)


def _enclosing_scope_node(node):
    cur = node.parent if node is not None else None
    while cur is not None and cur.type not in _SCOPE_BOUNDARIES:
        cur = cur.parent
    return cur


def _branch_ancestors(node) -> list:
    """Branch containers enclosing `node` up to its nearest function, class or module scope."""
    branches = []
    cur = node
    while cur is not None and cur.type not in _SCOPE_BOUNDARIES:
        parent = cur.parent
        if parent is not None and parent.type in _BRANCH_NODES:
            branches.append(cur)
        elif parent is not None and parent.type == "binary_expression" and any(
            not ch.is_named and ch.type in ("&&", "||", "??") for ch in parent.children
        ):
            branches.append(cur)
        cur = parent
    return branches


def _dominates(decl_tree: flows.Tree, decl: dict, use_tree: flows.Tree | None, use_node) -> bool:
    """Refuse a conditional-only write unless the read stays inside the same branch after it."""
    decl_node = _node_at(decl_tree, decl["line"], decl["column"], decl.get("span"))
    if decl_node is None:
        return False
    branches = _branch_ancestors(decl_node)
    if not branches:
        if use_tree is not None and use_tree.file == decl_tree.file and use_node is not None:
            if _enclosing_scope_node(decl_node) == _enclosing_scope_node(use_node):
                return decl_node.end_byte <= use_node.start_byte
        return True
    if use_tree is None or use_tree.file != decl_tree.file or use_node is None:
        return False
    use_ancestors = set()
    cur = use_node
    while cur is not None:
        use_ancestors.add(cur.id)
        cur = cur.parent
    if not all(branch.id in use_ancestors for branch in branches):
        return False
    if _enclosing_scope_node(decl_node) == _enclosing_scope_node(use_node):
        return decl_node.end_byte <= use_node.start_byte
    return True


def _binding_rhs(tree: flows.Tree, decl: dict) -> tuple | None:
    """Locate the initializer of `decl`: plain assignment or destructured `const { K: x = def } = rhs`."""
    direct = tree.placed.get((decl["line"], decl["column"]))
    if direct is not None:
        return "direct", direct
    node = _node_at(tree, decl["line"], decl["column"], decl.get("span"))
    if node is None:
        return None
    cur = node
    pattern = None
    while cur is not None and cur.type != "variable_declarator":
        if cur.type == "object_pattern":
            if pattern is not None:
                return None  # nested destructuring is not unwrapped
            pattern = cur
        elif cur.type in _SCOPE_BOUNDARIES or cur.type in ("array_pattern", "rest_pattern"):
            return None
        cur = cur.parent
    if cur is None or pattern is None or cur.child_by_field_name("name") != pattern:
        return None
    rhs = cur.child_by_field_name("value")
    if rhs is None:
        return None
    target_at = (decl["line"], decl["column"])
    for key_node, local_node in javascript.object_bindings(pattern):
        if local_node is None or entries._at(local_node) != target_at:
            continue
        if key_node.type == "computed_property_name":
            return None
        prop = (entries._text(tree.source, key_node) if key_node == local_node
                else flows._key_name(key_node, tree))
        if not prop or secret_mask.named_credential(prop, "x"):
            return None
        default = _destructured_default(local_node)
        return "destructured", rhs, prop, default
    return None


def _destructured_default(local_node):
    parent = local_node.parent
    if parent is None:
        return None
    if parent.type in ("object_assignment_pattern", "assignment_pattern") and parent.child_by_field_name("left") == local_node:
        return parent.child_by_field_name("right")
    return None


def _object_member(node, tree: flows.Tree, key: str):
    """Exact static lookup on `{...}` object/dict literal. Refuse spreads, dynamic keys or duplicates."""
    node = flows._unwrapped(node)
    if node is None or node.type not in flows.OBJECTS:
        return None
    found = None
    for child in node.named_children:
        if child.type in flows.SPREADS:
            return None
        if child.type == "pair":
            key_node = child.child_by_field_name("key")
            if key_node is None or key_node.type == "computed_property_name":
                return None
            name = (entries._text(tree.source, key_node)
                    if key_node.type in ("property_identifier", "private_property_identifier")
                    else _is_plain_literal(key_node, tree) if key_node.type == "string" else None)
            if name is None or name == "__proto__":
                return None
            if name == key:
                if found is not None:
                    return None
                found = child.child_by_field_name("value")
        elif child.type == "shorthand_property_identifier":
            name = entries._text(tree.source, child)
            if name == key:
                if found is not None:
                    return None
                found = child
        elif child.type == "method_definition":
            name = flows._key_name(child.child_by_field_name("name"), tree)
            if not name or name == key:
                return None
        elif not child.is_extra:
            return None
    return found


def _js_static_field(class_node, tree: flows.Tree, key: str):
    """Unambiguous `static PROP = value` on a JS/TS class body."""
    body = class_node.child_by_field_name("body")
    if body is None:
        return None
    found = None
    for child in body.named_children:
        if child.type not in ("public_field_definition", "field_definition"):
            continue
        if not any(tok.type == "static" for tok in child.children):
            continue
        name_node = child.child_by_field_name("name") or child.child_by_field_name("property")
        if name_node is None or name_node.type == "computed_property_name":
            return None
        if flows._key_name(name_node, tree) == key:
            if found is not None:
                return None
            found = child.child_by_field_name("value")
    return found


def _dotted_parts(node, tree: flows.Tree) -> list[str] | None:
    parts = []
    cur = flows._unwrapped(node)
    while cur is not None and cur.type in flows.MEMBERS:
        prop = cur.child_by_field_name("property") or cur.child_by_field_name("attribute")
        if prop is None:
            return None
        parts.append(entries._text(tree.source, prop))
        cur = flows._unwrapped(cur.child_by_field_name("object"))
    if cur is None or cur.type != "identifier":
        return None
    parts.append(entries._text(tree.source, cur))
    parts.reverse()
    return parts


def _cjs_exports(tree: flows.Tree) -> tuple | None:
    """Top-level unconditional CommonJS `module.exports` / `exports.X` assignments."""
    whole, named = [], {}
    for assign in _treesitter.nodes_of_types(
        tree.grammar, tree.root, ("assignment_expression", "augmented_assignment_expression")
    ):
        left = flows._unwrapped(assign.child_by_field_name("left"))
        right = assign.child_by_field_name("right")
        if left is None or right is None:
            continue
        root = left
        while root.type in (*flows.MEMBERS, *flows.SUBSCRIPTS):
            root = flows._unwrapped(root.child_by_field_name("object") or root.child_by_field_name("value"))
            if root is None:
                break
        if root is None or root.type != "identifier" or entries._text(tree.source, root) not in ("module", "exports"):
            continue
        top = (assign.type == "assignment_expression" and assign.parent is not None
               and assign.parent.type == "expression_statement" and assign.parent.parent == tree.root)
        parts = _dotted_parts(left, tree)
        if not top or parts is None:
            return None
        if parts == ["module", "exports"]:
            whole.append((right, entries._at(assign)[0]))
        elif (len(parts) == 3 and parts[:2] == ["module", "exports"]) or (len(parts) == 2 and parts[0] == "exports"):
            prop = parts[-1]
            if prop in named or secret_mask.named_credential(prop, "x"):
                return None
            named[prop] = (right, entries._at(assign)[0])
        else:
            return None
    if not whole and not named:
        return None
    if len(whole) > 1 or (whole and named):
        return None
    return ("whole", *whole[0]) if whole else ("named", named)


def _scan_mutations(tree: flows.Tree) -> dict:
    """Identify target-scoped attribute/subscript writes and mutating stdlib calls in `tree`."""
    attr_by_root: dict[str, set[str]] = defaultdict(set)
    dynamic_roots: set[str] = set()
    sources: dict[str, set[str]] = defaultdict(set)
    unknown_mutated = False

    def root_ident(node):
        cur = flows._unwrapped(node)
        while cur is not None and cur.type in (*flows.MEMBERS, *flows.SUBSCRIPTS):
            cur = flows._unwrapped(cur.child_by_field_name("object") or cur.child_by_field_name("value"))
        return cur if cur is not None and cur.type == "identifier" else None

    def record_target(target) -> None:
        target = flows._unwrapped(target)
        if target is None:
            return
        if target.type in flows.MEMBERS:
            prop = target.child_by_field_name("property") or target.child_by_field_name("attribute")
            root = root_ident(target.child_by_field_name("object"))
            if root is not None and prop is not None:
                root_name = entries._text(tree.source, root)
                if root_name not in entries.RECEIVERS:
                    attr_by_root[root_name].add(entries._text(tree.source, prop))
        elif target.type in flows.SUBSCRIPTS:
            root = root_ident(target.child_by_field_name("object") or target.child_by_field_name("value"))
            if root is not None:
                root_name = entries._text(tree.source, root)
                if root_name not in entries.RECEIVERS:
                    dynamic_roots.add(root_name)

    write_types = ("assignment", "assignment_expression", "variable_declarator", "update_expression", "augmented_assignment",
                   "augmented_assignment_expression", "delete_statement", "unary_expression", "call", "call_expression")
    for node in _treesitter.nodes_of_types(tree.grammar, tree.root, write_types):
        if node.type in ("assignment", "assignment_expression", "variable_declarator"):
            target = node.child_by_field_name("left") or node.child_by_field_name("name")
            value = node.child_by_field_name("right") or node.child_by_field_name("value")
            record_target(target)
            # A syntactic alias can only veto an inference. It never proves a value.
            origin = root_ident(value)
            if target is not None and target.type == "identifier" and origin is not None:
                sources[entries._text(tree.source, target)].add(entries._text(tree.source, origin))
        elif node.type == "update_expression":
            record_target(node.child_by_field_name("argument"))
        elif node.type in ("augmented_assignment", "augmented_assignment_expression"):
            record_target(node.child_by_field_name("left"))
        elif node.type == "delete_statement":
            for child in node.named_children:
                record_target(child)
        elif node.type == "unary_expression":
            if any(not ch.is_named and ch.type == "delete" for ch in node.children):
                record_target(node.child_by_field_name("argument"))
        elif node.type in ("call", "call_expression"):
            callee = node.child_by_field_name("function")
            parts = _dotted_parts(callee, tree) if callee is not None else None
            if not parts:
                continue
            args = [arg for _, arg in entries._arguments(node, tree.source)]
            if (len(parts) == 1 and parts[0] in _DYNAMIC_ATTR_MUTATORS) or (
                    len(parts) == 2 and tuple(parts) in _OBJECT_MUTATORS):
                first = flows._unwrapped(args[0]) if args else None
                if first is not None and first.type == "identifier":
                    dynamic_roots.add(entries._text(tree.source, first))
                else:
                    unknown_mutated = True
            elif len(parts) >= 2 and parts[-1] in _DICT_MUTATORS and parts[0] not in entries.RECEIVERS:
                dynamic_roots.add(parts[0])
    if sources:
        # Walk backwards from mutated aliases, including cycles. Keep unrelated roots independent.
        origins = {src for alias in dynamic_roots | attr_by_root.keys() for src in sources.get(alias, ())}
        dynamic_roots.update(graph_algorithms.reachable(origins, lambda name: sources.get(name, ())))
    return {"attr_by_root": dict(attr_by_root), "dynamic_roots": dynamic_roots, "unknown_mutated": unknown_mutated}


def _python_expected_parent(rel: str, written: str) -> PurePosixPath | None:
    if not written.startswith("."):
        return None
    level = len(written) - len(written.lstrip("."))
    parent = PurePosixPath(rel).parent
    if level - 1 > len(parent.parts):
        return None
    for _ in range(level - 1):
        parent = parent.parent
    remainder = written[level:]
    return parent.joinpath(*remainder.split(".")) if remainder else parent


def _dedup_decls(decls: list[dict], *, with_name: bool) -> list[dict]:
    out, seen = [], set()
    for item in decls:
        key = (item["file"], item["line"], item.get("name")) if with_name else (item["file"], item["line"])
        if key not in seen:
            seen.add(key)
            out.append(item if with_name else {"file": item["file"], "line": item["line"]})
    return out


def _chain_profiles(calls: dict, keys: list[tuple]) -> set:
    allowed = None
    for key in keys:
        profiles = calls[key]
        if None in profiles:
            continue
        allowed = set(profiles) if allowed is None else allowed & profiles
        if not allowed:
            return set()
    return {None} if allowed is None else allowed


def _is_plain_literal(node, tree: flows.Tree) -> str | None:
    if node.type == "template_string" and any(ch.type == "template_substitution" for ch in node.named_children):
        return None
    if tree.grammar == "python" and node.type == "string":
        if any(ch.type == "interpolation" for ch in node.named_children):
            return None
        first = node.named_children[0] if node.named_children else None
        if first is not None and first.type == "string_start" and "b" in entries._text(tree.source, first).lower():
            return None
    return entries._string(node, tree.source, tree.grammar, exact=True)


def _valid_authority_part(value: str, template: str) -> bool:
    if not value or "${" in value or any(c in value for c in "/?#@\\"):
        return False
    if ":" not in value:
        return True
    # Allow `host:port` or `[::1]:port` only when the hole stands for the entire authority without a port.
    scheme, _, rest = template.partition("://")
    if rest != address_sites.HOLE or not scheme:
        return False
    try:
        parsed = urlsplit(f"{scheme}://{value}")
        return bool(parsed.hostname) and parsed.port != 0
    except ValueError:
        return False


class Bindings:
    def __init__(self, manifest, facts, references, registry):
        self.manifest, self.facts, self.registry = manifest, facts, registry
        self.snapshot = http_wrappers._Snapshot(facts)
        self.references = references
        self._hidden_lines: dict[str, set[int] | None] = {}
        self._coverage_cache: dict[str, tuple | None] = {}
        self._mutations_cache: dict[str, dict] = {}
        self._cjs_cache: dict[str, tuple | None] = {}
        self._imported_locals_cache: dict[tuple[str, str], set[str]] = {}
        self._post_star_cache: dict[str, int | None] = {}

    @cached_property
    def deployments(self):
        return list(_deployments(self.manifest, self.facts))

    @cached_property
    def _importers(self) -> dict[str, tuple[str, ...]]:
        reverse: dict[str, set[str]] = defaultdict(set)
        for source, targets in self.facts.imports.items():
            for target in targets:
                reverse[target].add(source)
        return {target: tuple(sorted(sources)) for target, sources in reverse.items()}

    def _coverage(self, file: str) -> tuple | None:
        if file not in self._coverage_cache:
            row = self.facts.db.execute(
                "SELECT status, language, module_scope, payload FROM sem_coverage WHERE file=?", (file,)
            ).fetchone()
            self._coverage_cache[file] = (row[0], row[1], row[2], _unpack(row[3])) if row else None
        return self._coverage_cache[file]

    def _has_unread(self, file: str, start_line: int | None = None, end_line: int | None = None) -> bool:
        cov = self._coverage(file)
        if cov is None or cov[0] not in semantic_store.READ:
            return True
        unread = cov[3].get("unread") or ()
        if not unread:
            return False
        if start_line is None or end_line is None:
            return True
        return any(lines[0] <= end_line and start_line <= lines[1] for lines in unread)

    def _mutations(self, file: str) -> dict:
        if file not in self._mutations_cache:
            tree = self.facts.tree(file)
            self._mutations_cache[file] = _scan_mutations(tree) if isinstance(tree, flows.Tree) else {
                "attr_by_root": {}, "dynamic_roots": set(), "unknown_mutated": True,
            }
        return self._mutations_cache[file]

    def _imported_locals(self, importer: str, target_file: str) -> set[str]:
        """Local binding names in `importer` that import from `target_file`."""
        key = (importer, target_file)
        if key not in self._imported_locals_cache:
            locals_found: set[str] = set()
            for name, payload in self.facts.db.execute(
                "SELECT name, payload FROM sem_bindings WHERE file=? AND kind='import'", (importer,)
            ):
                module = (_unpack(payload) or {}).get("module")
                if module and target_file in self.facts.resolver.targets(importer, module):
                    locals_found.add(name)
            self._imported_locals_cache[key] = locals_found
        return self._imported_locals_cache[key]

    def _cjs(self, file: str) -> tuple | None:
        if file not in self._cjs_cache:
            tree = self.facts.tree(file)
            if (not isinstance(tree, flows.Tree)
                    or self.facts.resolver.bindings_named(file, "module", "exports")
                    or self.facts.resolver.bindings_named(file, "module", "module")):
                self._cjs_cache[file] = None
            else:
                muts = self._mutations(file)
                if "exports" in muts["dynamic_roots"] or "module" in muts["dynamic_roots"] or muts["unknown_mutated"]:
                    self._cjs_cache[file] = None
                else:
                    self._cjs_cache[file] = _cjs_exports(tree)
        return self._cjs_cache[file]

    def _public(self, tree, value) -> bool:
        if tree.file not in self._hidden_lines:
            text = tree.source.decode("utf-8")
            try:
                masked = secret_mask.mask_prompt(text, tree.file)
            except ValueError:
                self._hidden_lines[tree.file] = None
            else:
                self._hidden_lines[tree.file] = ({i for i, (a, b) in enumerate(zip(text.split("\n"), masked.split("\n")))
                                                  if a != b} if text.count("\n") == masked.count("\n") else None)
        hidden = self._hidden_lines[tree.file]
        return hidden is not None and not any(i in hidden for i in range(value.start_point[0], value.end_point[0] + 1))

    def _public_text(self, text: str, file: str) -> bool:
        try:
            return secret_mask.mask_prompt(text, file) == text
        except ValueError:
            return False

    def _answer(self, host: str) -> dict:
        return {"host": host, "grade": "inferred", "services": sorted(self.registry.get(host, ()))}

    def _configured(self, setting: dict, template: str | None, *, use_file: str | None = None) -> dict:
        result = {"configuration": setting}
        matched = defaultdict(list)
        covered = False
        for profile, root, declarations in self.deployments:
            if flows._under(setting["file"], root):
                covered = True
                matched[profile].append((_root_depth(root), declarations.get(setting["key"])))
        if not covered and use_file and use_file != setting["file"]:
            for profile, root, declarations in self.deployments:
                if flows._under(use_file, root):
                    matched[profile].append((_root_depth(root), declarations.get(setting["key"])))
        choices = []
        for profile in sorted(matched):
            entries_p = matched[profile]
            deepest = max(depth for depth, _ in entries_p)
            nearest = [decl for depth, decl in entries_p if depth == deepest]
            broader = [decl for depth, decl in entries_p if depth < deepest and decl is not None]
            if len(nearest) != 1 or not nearest[0] or broader:
                continue
            (value, source), = nearest
            if host := _destination(value, template):
                choices.append({"source": source, **self._answer(host)})
        if choices:
            result["profiles"] = choices
        return result

    def _is_mutated(self, decl: dict, *, is_object: bool = False, prop: str | None = None) -> bool:
        file, name = decl["file"], decl["name"]
        cov = self._coverage(file)
        lang = cov[1] if cov else None
        is_module = decl.get("scope") == "module"
        own = self._mutations(file)
        if is_object:
            if name in own["dynamic_roots"] or bool(own["attr_by_root"].get(name)) or own["unknown_mutated"]:
                return True
            if is_module:
                for imp in self._importers.get(file, ()):
                    muts = self._mutations(imp)
                    if muts["unknown_mutated"]:
                        return True
                    aliases = self._imported_locals(imp, file)
                    for alias in aliases:
                        if alias in muts["dynamic_roots"] or bool(muts["attr_by_root"].get(alias)):
                            return True
                    if not aliases and prop and any(prop in attrs for attrs in muts["attr_by_root"].values()):
                        return True
            return False
        if is_module and lang == "python":
            if own["unknown_mutated"]:
                return True
            for imp in self._importers.get(file, ()):
                muts = self._mutations(imp)
                if muts["unknown_mutated"]:
                    return True
                for alias in self._imported_locals(imp, file):
                    if alias in muts["dynamic_roots"] or name in muts["attr_by_root"].get(alias, ()):
                        return True
        return False

    def _python_wildcard_only(self, file: str) -> int | None:
        """Last line of every `from ... import *` when wildcard import is the sole unresolved reason on module scope."""
        if file in self._post_star_cache:
            return self._post_star_cache[file]
        result: int | None = None
        cov = self._coverage(file)
        scope_rec = self.facts.resolver.scope_record(file, "module") if cov else None
        if (cov is not None and cov[1] == "python" and cov[0] in semantic_store.READ
                and not self._has_unread(file) and scope_rec is not None
                and scope_rec.get("unresolved") and scope_rec.get("reason") == semantic.PY_WILDCARD_SCOPE_REASON
                and not any("may introduce or mutate" in note for note in self.facts.notes(file))):
            tree = self.facts.tree(file)
            if isinstance(tree, flows.Tree):
                last_star = 0
                ok = True
                for stmt in _treesitter.nodes_of_types(tree.grammar, tree.root, ("import_from_statement",)):
                    if stmt.has_error:
                        ok = False
                        break
                    if any(child.type == "wildcard_import" for child in stmt.named_children):
                        last_star = max(last_star, stmt.end_point[0] + 1)
                if ok and last_star > 0:
                    result = last_star
        self._post_star_cache[file] = result
        return result

    def _is_post_star_decl(self, file: str, decl: dict | None, last_star: int) -> bool:
        """Whether `decl` is an unconditional, unique module binding written strictly after every wildcard import."""
        if decl is None or decl["file"] != file or decl["scope"] != "module" or decl["line"] <= last_star:
            return False
        if self.facts.resolver.bindings_named(file, "module", decl["name"]) != [("declaration", decl["id"])]:
            return False
        tree = self.facts.tree(file)
        if not isinstance(tree, flows.Tree):
            return False
        decl_node = _node_at(tree, decl["line"], decl["column"], decl.get("span"))
        return decl_node is not None and not _branch_ancestors(decl_node)

    def _python_post_star_lookup(self, file: str, scope: str, name: str) -> tuple | None:
        """Resolve an unconditional post-star module declaration without crossing any other unresolved scope."""
        cur: str | None = scope
        while cur and cur != "module":
            rec = self.facts.resolver.scope_record(file, cur)
            if rec is None or rec.get("unresolved") or self.facts.resolver.bindings_named(file, cur, name):
                return None
            cur = rec.get("parent")
        if cur != "module":
            return None
        last_star = self._python_wildcard_only(file)
        if last_star is None:
            return None
        found = self.facts.resolver.bindings_named(file, "module", name)
        if len(found) != 1 or found[0][0] != "declaration":
            return None
        decl = self.facts.declarations.get(found[0][1])
        return ("decl", decl) if self._is_post_star_decl(file, decl, last_star) else None

    def _verified_binding(self, decl: dict | None, use_tree: flows.Tree | None, use_node, *,
                          allow_class: bool = False, is_object: bool = False, prop: str | None = None) -> flows.Tree | None:
        if decl is None or decl["kind"] not in (("binding", "class") if allow_class else ("binding",)):
            return None
        file, scope, name = decl["file"], decl["scope"], decl["name"]
        if secret_mask.named_credential(name, "x"):
            return None
        cov = self._coverage(file)
        if cov is None or cov[0] not in semantic_store.READ:
            return None
        scope_rec = self.facts.resolver.scope_record(file, scope)
        if scope_rec is None:
            return None
        if scope_rec.get("unresolved"):
            last_star = self._python_wildcard_only(file) if scope == "module" else None
            if last_star is None or not self._is_post_star_decl(file, decl, last_star):
                return None
        if self.facts.resolver.bindings_named(file, scope, name) != [("declaration", decl["id"])]:
            return None
        if scope == "module":
            if self._has_unread(file):
                return None
        else:
            owner = self.facts.enclosing(file, decl["line"], column=decl["column"])
            span = owner["span"] if owner else (decl["line"], decl["column"], decl["line"], decl["column"])
            if self._has_unread(file, span[0], span[2]):
                return None
        decl_tree = self.facts.tree(file)
        if not isinstance(decl_tree, flows.Tree):
            return None
        if not _dominates(decl_tree, decl, use_tree, use_node):
            return None
        if self._is_mutated(decl, is_object=is_object, prop=prop):
            return None
        return decl_tree

    def _scip_decl(self, ref: dict | None) -> dict | None:
        if ref is None:
            return None
        ident = ref.get("binding_id") or ref.get("value_id") or ref.get("target_id")
        if not ident:
            return None
        if ident in self.facts.declarations:
            return self.facts.declarations[ident]
        if isinstance(ident, str) and "::" in ident:
            rel, qualified = ident.split("::", 1)
            matches = [d for d in self.facts.declarations.values()
                       if d["file"] == rel and (d.get("qualified_name") or d["name"]) == qualified]
            if len(matches) == 1:
                return matches[0]
        return None

    def _python_follow_import(self, file: str, imported: dict, visited: frozenset) -> tuple | None:
        written, orig = imported["module"], imported["imported"]
        targets = self.facts.resolver.targets(file, written)
        if not targets or orig in (None, "*"):
            return None
        expected = _python_expected_parent(file, written)
        written_parts = tuple(written.split(".")) if not written.startswith(".") else ()
        sub_matches, pkg_matches = [], []
        for target in targets:
            path = PurePosixPath(target)
            mod_path = path.parent if path.name == "__init__.py" else path.with_suffix("")
            if mod_path.name == orig:
                if (written.startswith(".") and mod_path.parent == expected) or (
                        not written.startswith(".") and mod_path.parent.parts[-len(written_parts):] == written_parts):
                    sub_matches.append(target)
                    continue
            if written.startswith("."):
                remainder = written.lstrip(".")
                if (remainder and mod_path == expected) or (not remainder and path == expected / "__init__.py"):
                    pkg_matches.append(target)
            elif mod_path.parts[-len(written_parts):] == written_parts:
                pkg_matches.append(target)
        if len(sub_matches) == 1:
            path = PurePosixPath(sub_matches[0])
            init_rel = ((path.parent.parent if path.name == "__init__.py" else path.parent) / "__init__.py").as_posix()
            if self.facts.resolver.scope_record(init_rel, "module") is not None:
                if (self.facts.resolver.bindings_named(init_rel, "module", orig)
                        or self.facts.resolver.bindings_named(init_rel, "module", "__getattr__")):
                    return None
            elif self.facts.resolver.language(init_rel) is not None:
                return None
            return "module", sub_matches[0]
        if sub_matches:
            return None
        if len(pkg_matches) == 1:
            return self._resolve_export(pkg_matches[0], orig, visited)
        if len(targets) == 1:
            return self._resolve_export(targets[0], orig, visited)
        return None

    def _follow_import(self, file: str, imported: dict, visited: frozenset) -> tuple | None:
        if imported.get("unresolved") or imported.get("type_only"):
            return None
        mode, module, orig = imported.get("mode"), imported.get("module"), imported.get("imported")
        if not module:
            return None
        targets = self.facts.resolver.targets(file, module)
        if mode == "namespace":
            return ("module", targets[0]) if len(targets) == 1 else None
        if mode == "default":
            return self._resolve_export(targets[0], "default", visited) if len(targets) == 1 else None
        if mode != "named" or orig in (None, "*"):
            return None
        if self.facts.resolver.language(file) == "python":
            return self._python_follow_import(file, imported, visited)
        return self._resolve_export(targets[0], orig, visited) if len(targets) == 1 else None

    def _js_special_export(self, file: str, tree: flows.Tree, exported: str, visited: frozenset) -> tuple | None:
        notes = self.facts.notes(file)
        if exported == "default" and semantic.ANONYMOUS_DEFAULT in notes:
            defaults = [n for n in tree.root.named_children
                        if n.type == "export_statement" and n.child_by_field_name("source") is None
                        and any(c.type == "default" for c in n.children)]
            if len(defaults) == 1:
                expr = defaults[0].child_by_field_name("value") or defaults[0].child_by_field_name("declaration")
                if expr is not None:
                    return "expr", tree, expr, entries._at(expr)[0]
        if exported != "default" and "wildcard/namespace export is unresolved" in notes:
            star_targets = []
            for stmt in tree.root.named_children:
                if stmt.type != "export_statement" or stmt.has_error:
                    continue
                source = stmt.child_by_field_name("source")
                if source is None:
                    continue
                mod = entries._string(source, tree.source, tree.grammar, exact=True)
                if not mod:
                    return None
                ns = next((c for c in stmt.named_children if c.type == "namespace_export"), None)
                if ns is not None:
                    alias = next((c for c in ns.named_children if c.type == "identifier"), None)
                    if alias is not None and entries._text(tree.source, alias) == exported:
                        targets = self.facts.resolver.targets(file, mod)
                        return ("module", targets[0]) if len(targets) == 1 else None
                    continue
                if any(not c.is_named and c.type == "*" for c in stmt.children):
                    targets = self.facts.resolver.targets(file, mod)
                    if len(targets) != 1:
                        return None
                    star_targets.append(targets[0])
            if star_targets:
                found = [res for target in star_targets
                         if (res := self._resolve_export(target, exported, visited)) is not None]
                return found[0] if len(found) == 1 else None
        cjs = self._cjs(file)
        if cjs is None:
            return None
        if cjs[0] == "whole":
            if exported == "default":
                return "expr", tree, cjs[1], cjs[2]
            member = _object_member(cjs[1], tree, exported)
            return ("expr", tree, member, entries._at(member)[0]) if member is not None else None
        if exported == "default":
            return "cjs_namespace", tree, cjs[1]
        if exported in cjs[1]:
            expr, line = cjs[1][exported]
            return "expr", tree, expr, line
        return None

    def _resolve_export(self, file: str, exported: str, visited: frozenset) -> tuple | None:
        key = ("export", file, exported)
        if key in visited or len(visited) >= MAX_BINDING_DEPTH or secret_mask.named_credential(exported, "x"):
            return None
        visited = visited | {key}
        cov = self._coverage(file)
        if cov is None or cov[0] not in semantic_store.READ or self._has_unread(file):
            return None
        _, language, module_scope, _ = cov
        scope_rec = self.facts.resolver.scope_record(file, module_scope)
        if scope_rec is None:
            return None
        post_star = None
        if scope_rec.get("unresolved"):
            post_star = self._python_wildcard_only(file) if language == "python" and module_scope == "module" else None
            if post_star is None:
                return None
        if language == "python":
            if self.facts.resolver.bindings_named(file, module_scope, "__getattr__"):
                return None
            found = self.facts.resolver.bindings_named(file, module_scope, exported)
            if len(found) != 1:
                return None
            kind, val = found[0]
            if post_star is not None:
                if kind != "declaration":
                    return None
                decl = self.facts.declarations.get(val)
                return ("decl", decl) if self._is_post_star_decl(file, decl, post_star) else None
            return ("decl", self.facts.declarations.get(val)) if kind == "declaration" else self._follow_import(file, val, visited)
        if language not in ("javascript", "typescript"):
            return None
        matches = self.facts.db.execute(
            "SELECT payload FROM sem_exports WHERE file=? AND name=? ORDER BY rowid", (file, exported)
        ).fetchmany(2)
        if len(matches) == 1:
            exp = _unpack(matches[0][0])
            if exp.get("type_only"):
                return None
            if exp.get("module"):
                targets = self.facts.resolver.targets(file, exp["module"])
                return self._resolve_export(targets[0], exp["local"], visited) if len(targets) == 1 else None
            found = self.facts.resolver.bindings_named(file, module_scope, exp.get("local"))
            if len(found) != 1:
                return None
            kind, val = found[0]
            return ("decl", self.facts.declarations.get(val)) if kind == "declaration" else self._follow_import(file, val, visited)
        if len(matches) > 1:
            return None
        tree = self.facts.tree(file)
        return self._js_special_export(file, tree, exported, visited) if isinstance(tree, flows.Tree) else None

    def _require_module(self, tree: flows.Tree, node) -> str | None:
        node = flows._unwrapped(node)
        if (tree.grammar not in ("javascript", "typescript", "tsx")
                or node is None or node.type != "call_expression" or node.has_error):
            return None
        callee = node.child_by_field_name("function")
        if callee is None or callee.type != "identifier" or entries._text(tree.source, callee) != "require":
            return None
        calls = self.facts.calls_at.get((tree.file, *entries._at(callee)), ())
        if any(c.get("target_id") or c.get("binding_id") or edge_view.uncertainty(c) for c in calls):
            return None
        scope = calls[0].get("scope") if calls else "module"
        if scope and self.facts.bound(tree.file, scope, "require") is not None:
            return None
        args = flows._positional(node, tree)
        if not args or len(args) != 1 or args[0] is None:
            return None
        mod = _is_plain_literal(args[0], tree)
        if not mod:
            return None
        targets = self.facts.resolver.targets(tree.file, mod)
        return targets[0] if len(targets) == 1 else None

    def _unwrap_frozen_object(self, tree: flows.Tree, node):
        """Treat `Object.freeze({...})` as its literal argument when `Object` is unshadowed."""
        node = flows._unwrapped(node)
        if (tree.grammar not in ("javascript", "typescript", "tsx")
                or node is None or node.type != "call_expression" or node.has_error):
            return node
        parts = _dotted_parts(node.child_by_field_name("function"), tree)
        if parts != ["Object", "freeze"]:
            return node
        calls = self.facts.calls_at.get((tree.file, *entries._at(node.child_by_field_name("function"))), ())
        if any(c.get("target_id") or c.get("binding_id") or edge_view.uncertainty(c) for c in calls):
            return node
        scope = calls[0].get("scope") if calls else "module"
        if scope and self.facts.bound(tree.file, scope, "Object") is not None:
            return node
        args = flows._positional(node, tree)
        if args and len(args) == 1 and args[0] is not None and flows._unwrapped(args[0]).type in flows.OBJECTS:
            return flows._unwrapped(args[0])
        return node

    def _resolve_identifier(self, tree: flows.Tree, node, visited: frozenset, *,
                            scope_hint: str | None = None, allow_class: bool = False) -> tuple | None:
        name = entries._text(tree.source, node)
        if secret_mask.named_credential(name, "x"):
            return None
        at = (tree.file, *entries._at(node))
        matching = [r for r in self.facts.reads.get(at, ()) if r.get("parts") == [name]]
        if len(matching) > 1 or any(
            edge_view.uncertainty(r) or r.get("engine_candidate") or r.get("external") or r.get("external_symbols")
            for r in matching
        ):
            return None
        ref = matching[0] if matching else None
        scip_decl = self._scip_decl(ref)
        scope = (ref.get("scope") if ref else None) or scope_hint
        lex_target = None
        if scope:
            found, reason = self.facts.bindings(tree.file, scope, name)
            if found and len(found) == 1:
                kind, val = found[0]
                if kind == "declaration":
                    lex_target = ("decl", self.facts.declarations.get(val))
                elif kind == "import":
                    lex_target = self._follow_import(tree.file, val, visited)
            elif reason == "scope-unresolved" and tree.grammar == "python":
                lex_target = self._python_post_star_lookup(tree.file, scope, name)
        if lex_target is not None and lex_target[0] == "decl":
            decl = lex_target[1]
            if scip_decl is not None and decl is not None and scip_decl["id"] != decl["id"]:
                # Allow SCIP resolving directly through a local CommonJS `require` binding.
                rhs = _binding_rhs(tree, decl) if decl["file"] == tree.file else None
                if not (rhs and self._require_module(tree, rhs[1]) is not None):
                    return None
            return lex_target
        if lex_target is not None:
            return lex_target
        if scip_decl is not None and (scip_decl["kind"] == "binding" or (allow_class and scip_decl["kind"] == "class")):
            return "decl", scip_decl
        return None

    def _python_class_member(self, cls_decl: dict, key: str) -> tuple | None:
        mro = resolution._project_mro(self.facts.resolver, cls_decl["id"])
        if not mro or resolution.members_unknown(self.facts.resolver, mro, key):
            return None
        for identity in mro:
            owner = self.facts.declarations.get(identity)
            if owner is None or owner.get("dynamic_class"):
                return None
            if self._has_unread(owner["file"]) or self._is_mutated(owner, is_object=True, prop=key):
                return None
            body_scope = owner.get("body")
            scope_rec = self.facts.resolver.scope_record(owner["file"], body_scope) if body_scope else None
            if scope_rec is None or scope_rec.get("reason") != "class body namespace order is unresolved":
                return None
            found = self.facts.resolver.bindings_named(owner["file"], body_scope, key)
            if not found:
                continue
            if len(found) != 1 or found[0][0] != "declaration":
                return None
            member = self.facts.declarations.get(found[0][1])
            if member is None or member["kind"] != "binding":
                return None
            tree = self.facts.tree(member["file"])
            if not isinstance(tree, flows.Tree):
                return None
            member_node = _node_at(tree, member["line"], member["column"], member.get("span"))
            if member_node is None or _branch_ancestors(member_node):
                return None
            return "decl", member, tree
        return None

    def _step_member(self, target: tuple, key: str, visited: frozenset,
                     use_tree: flows.Tree, use_node, decls: list[dict]) -> tuple | None:
        if secret_mask.named_credential(key, "x") or len(visited) >= MAX_BINDING_DEPTH:
            return None
        kind = target[0]
        if kind == "module":
            return self._resolve_export(target[1], key, visited)
        if kind == "cjs_namespace":
            tree, mapping = target[1], target[2]
            if key in mapping:
                expr, line = mapping[key]
                return "expr", tree, expr, line
            return None
        if kind == "expr":
            tree, expr = target[1], self._unwrap_frozen_object(target[1], target[2])
            if expr is None or not self._public(tree, expr):
                return None
            if expr.type in flows.OBJECTS:
                member = _object_member(expr, tree, key)
                return ("expr", tree, member, entries._at(member)[0]) if member is not None else None
            if (mod := self._require_module(tree, expr)) is not None:
                return self._resolve_export(mod, key, visited)
            if expr.type in flows.NAMES:
                resolved = self._resolve_identifier(tree, expr, visited, allow_class=True)
                return self._step_member(resolved, key, visited | {("expr", tree.file, entries._at(expr))},
                                         tree, expr, decls) if resolved else None
            return None
        if kind != "decl":
            return None
        decl = target[1]
        if decl is None or decl["id"] in visited:
            return None
        visited = visited | {decl["id"]}
        if decl["kind"] == "class":
            cls_tree = self._verified_binding(decl, use_tree, use_node, allow_class=True, is_object=True, prop=key)
            if cls_tree is None:
                return None
            decls.append({"file": decl["file"], "line": decl["line"], "name": decl["name"]})
            if cls_tree.grammar == "python":
                found = self._python_class_member(decl, key)
                if found is None:
                    return None
                _, member, member_tree = found
                rhs = member_tree.placed.get((member["line"], member["column"]))
                if rhs is None:
                    return None
                decls.append({"file": member["file"], "line": member["line"], "name": member["name"]})
                return "expr", member_tree, rhs, member["line"]
            cls_node = _node_at(cls_tree, decl["line"], decl["column"], decl.get("span"))
            if cls_node is None:
                return None
            while cls_node is not None and cls_node.type not in ("class_declaration", "class", "abstract_class_declaration"):
                cls_node = cls_node.parent
            field_val = _js_static_field(cls_node, cls_tree, key) if cls_node is not None else None
            return ("expr", cls_tree, field_val, entries._at(field_val)[0]) if field_val is not None else None
        decl_tree = self._verified_binding(decl, use_tree, use_node, is_object=True, prop=key)
        if decl_tree is None:
            return None
        decls.append({"file": decl["file"], "line": decl["line"], "name": decl["name"]})
        rhs = _binding_rhs(decl_tree, decl)
        if rhs is None:
            return None
        if rhs[0] == "destructured":
            container = self._eval_container(decl_tree, rhs[1], visited, decls)
            if container is None:
                return None
            mid = self._step_member(container, rhs[2], visited, decl_tree, rhs[1], decls)
            return self._step_member(mid, key, visited, decl_tree, rhs[1], decls) if mid else None
        container = self._eval_container(decl_tree, rhs[1], visited, decls)
        return self._step_member(container, key, visited, decl_tree, rhs[1], decls) if container else None

    def _eval_container(self, tree: flows.Tree, node, visited: frozenset, decls: list[dict]) -> tuple | None:
        node = self._unwrap_frozen_object(tree, node)
        if node is None or not self._public(tree, node):
            return None
        if node.type in flows.OBJECTS:
            return "expr", tree, node, entries._at(node)[0]
        if (mod := self._require_module(tree, node)) is not None:
            return "module", mod
        if node.type in flows.NAMES:
            return self._resolve_identifier(tree, node, visited, allow_class=True)
        if node.type in (*flows.MEMBERS, *flows.SUBSCRIPTS):
            return self._resolve_chain(tree, node, visited, decls)
        return None

    def _resolve_chain(self, tree: flows.Tree, node, visited: frozenset, decls: list[dict]) -> tuple | None:
        steps = []
        cur = flows._unwrapped(node)
        while cur is not None and cur.type in (*flows.MEMBERS, *flows.SUBSCRIPTS):
            if cur.type in flows.MEMBERS:
                prop = cur.child_by_field_name("property") or cur.child_by_field_name("attribute")
                if prop is None:
                    return None
                steps.append(("attr", entries._text(tree.source, prop)))
                cur = flows._unwrapped(cur.child_by_field_name("object"))
            else:
                idx = cur.child_by_field_name("index") or cur.child_by_field_name("subscript")
                if idx is None or (cur.type == "subscript" and any(c.type == "," for c in cur.children)):
                    return None
                steps.append(("index", idx))
                cur = flows._unwrapped(cur.child_by_field_name("object") or cur.child_by_field_name("value"))
        if cur is None or not steps:
            return None
        steps.reverse()
        keys = []
        for kind, raw_key in steps:
            if kind == "attr":
                keys.append(raw_key)
            else:
                evaluated = self._eval_value(tree, raw_key, visited)
                if evaluated is None or evaluated[0] != "literal":
                    return None
                keys.append(evaluated[1])
        dotted = _dotted_parts(node, tree)
        full_reads = ([r for r in self.facts.reads.get((tree.file, *entries._at(node)), ()) if r.get("parts") == dotted]
                      if dotted else [])
        if any(edge_view.uncertainty(r) or r.get("engine_candidate") or r.get("external") or r.get("external_symbols")
               for r in full_reads):
            return None
        scip_decl = self._scip_decl(full_reads[0]) if len(full_reads) == 1 else None
        scope_hint = full_reads[0].get("scope") if len(full_reads) == 1 else None
        if scope_hint is None and cur.type == "identifier":
            # For `cfg.api["host"]`, read the scope from the outermost dotted read at `cur`.
            for ref in self.facts.reads.get((tree.file, *entries._at(cur)), ()):
                if ref.get("scope"):
                    scope_hint = ref["scope"]
                    break
        if (mod := self._require_module(tree, cur)) is not None:
            current: tuple | None = ("module", mod)
        elif cur.type in flows.NAMES:
            current = self._resolve_identifier(tree, cur, visited, scope_hint=scope_hint, allow_class=True)
        else:
            return None
        for key in keys:
            if current is None:
                break
            current = self._step_member(current, key, visited, tree, node, decls)
        if current is not None and current[0] == "decl" and scip_decl is not None:
            if current[1] is not None and scip_decl["id"] != current[1]["id"]:
                return None
        if current is None and scip_decl is not None and scip_decl["kind"] == "binding":
            return "decl", scip_decl
        return current

    def _eval_template(self, tree: flows.Tree, node, visited: frozenset) -> tuple | None:
        chunks, decls = [], []
        if node.type == "template_string":
            if any(ch.type == "escape_sequence" for ch in node.named_children):
                return None
            pos, end = node.start_byte + 1, node.end_byte - 1
            for child in node.named_children:
                if child.type != "template_substitution":
                    continue
                chunks.append(tree.source[pos:child.start_byte].decode("utf-8", errors="replace"))
                inner = [ch for ch in child.named_children if not ch.is_extra]
                if len(inner) != 1:
                    return None
                res = self._eval_value(tree, inner[0], visited, use_tree=tree, use_node=inner[0])
                if res is None or res[0] != "literal":
                    return None
                chunks.append(res[1])
                decls.extend(res[2])
                pos = child.end_byte
            chunks.append(tree.source[pos:end].decode("utf-8", errors="replace"))
        elif tree.grammar == "python" and node.type == "string":
            children = node.named_children
            if not children or children[0].type != "string_start":
                return None
            if "b" in entries._text(tree.source, children[0]).lower():
                return None
            for child in children[1:-1]:
                if child.type == "string_content":
                    if child.named_children:
                        return None  # escape sequence inside f-string
                    chunks.append(entries._text(tree.source, child))
                elif child.type == "interpolation":
                    if any(sub.type in ("format_specifier", "type_conversion") for sub in child.named_children):
                        return None
                    expr = child.child_by_field_name("expression")
                    if expr is None:
                        return None
                    res = self._eval_value(tree, expr, visited, use_tree=tree, use_node=expr)
                    if res is None or res[0] != "literal":
                        return None
                    chunks.append(res[1])
                    decls.extend(res[2])
                else:
                    return None
        else:
            return None
        joined = "".join(chunks)
        if len(joined) > MAX_LITERAL_LEN or not self._public_text(joined, tree.file):
            return None
        return "literal", joined, decls

    def _eval_fallback(self, tree: flows.Tree, node, visited: frozenset) -> tuple | None:
        is_js_fb = (node.type == "binary_expression"
                    and any(not ch.is_named and ch.type in ("||", "??") for ch in node.children))
        is_py_fb = (node.type == "boolean_operator"
                    and any(not ch.is_named and ch.type == "or" for ch in node.children))
        if not (is_js_fb or is_py_fb):
            return None
        left, right = node.child_by_field_name("left"), node.child_by_field_name("right")
        if left is None or right is None:
            return None
        lhs = self._eval_value(tree, left, visited, use_tree=tree, use_node=left)
        if lhs is None or lhs[0] != "setting":
            return None
        if address_links._contains_env_read(self.facts, tree, right):
            return None
        rhs = self._eval_value(tree, right, visited, use_tree=tree, use_node=right)
        if rhs is not None and rhs[0] == "setting":
            return None
        return lhs

    def _eval_target(self, target: tuple, visited: frozenset, use_tree: flows.Tree, use_node,
                     prefix_decls: list[dict]) -> tuple | None:
        kind = target[0]
        if kind == "expr":
            expr_tree, expr_node, line = target[1], target[2], target[3]
            key = ("expr", expr_tree.file, *entries._at(expr_node))
            if key in visited or not self._public(expr_tree, expr_node):
                return None
            res = self._eval_value(expr_tree, expr_node, visited | {key}, use_tree=expr_tree, use_node=expr_node)
            if res is None:
                return None
            decls = [*prefix_decls, {"file": expr_tree.file, "line": line}, *res[2]] if not prefix_decls else [*prefix_decls, *res[2]]
            return res[0], res[1], decls
        if kind != "decl":
            return None
        decl = target[1]
        if decl is None or decl["id"] in visited:
            return None
        decl_tree = self._verified_binding(decl, use_tree, use_node)
        if decl_tree is None:
            return None
        decls = [*prefix_decls, {"file": decl["file"], "line": decl["line"], "name": decl["name"]}]
        rhs = _binding_rhs(decl_tree, decl)
        if rhs is None:
            return None
        next_visited = visited | {decl["id"]}
        if rhs[0] == "destructured":
            _, source_expr, prop, default_node = rhs
            if address_links._is_node_env(self.facts, decl_tree, source_expr):
                if not address_links._valid_env_key(prop):
                    return None
                if default_node is not None:
                    if address_links._contains_env_read(self.facts, decl_tree, default_node):
                        return None
                    def_eval = self._eval_value(decl_tree, default_node, next_visited)
                    if def_eval is not None and def_eval[0] == "setting":
                        return None
                return "setting", {"key": prop, "file": decl_tree.file, "line": decl["line"]}, decls
            container = self._eval_container(decl_tree, source_expr, next_visited, decls)
            if container is None:
                return None
            member = self._step_member(container, prop, next_visited, decl_tree, source_expr, decls)
            return self._eval_target(member, next_visited, decl_tree, source_expr, decls) if member else None
        res = self._eval_value(decl_tree, rhs[1], next_visited, use_tree=decl_tree, use_node=rhs[1])
        return (res[0], res[1], [*decls, *res[2]]) if res is not None else None

    def _eval_value(self, tree: flows.Tree, value, visited: frozenset, *,
                    use_tree: flows.Tree | None = None, use_node=None) -> tuple | None:
        """Evaluate an expression to `('literal', str, decls)` or `('setting', dict, decls)` or None."""
        node = flows._unwrapped(value)
        if node is None or len(visited) >= MAX_BINDING_DEPTH or not self._public(tree, node):
            return None
        if (plain := _is_plain_literal(node, tree)) is not None:
            return "literal", plain, []
        if node.type == "concatenated_string":
            parts = []
            for child in node.named_children:
                piece = _is_plain_literal(child, tree)
                if piece is None or not self._public(tree, child):
                    return None
                parts.append(piece)
            joined = "".join(parts)
            return ("literal", joined, []) if len(joined) <= MAX_LITERAL_LEN and self._public_text(joined, tree.file) else None
        if node.type == "template_string" or (tree.grammar == "python" and node.type == "string"):
            return self._eval_template(tree, node, visited)
        if (node.type in ("binary_expression", "binary_operator")
                and any(not ch.is_named and ch.type == "+" for ch in node.children)):
            left, right = node.child_by_field_name("left"), node.child_by_field_name("right")
            lhs = self._eval_value(tree, left, visited, use_tree=tree, use_node=left)
            rhs = self._eval_value(tree, right, visited, use_tree=tree, use_node=right) if lhs and lhs[0] == "literal" else None
            if lhs and rhs and lhs[0] == "literal" and rhs[0] == "literal":
                joined = lhs[1] + rhs[1]
                if len(joined) <= MAX_LITERAL_LEN and self._public_text(joined, tree.file):
                    return "literal", joined, [*lhs[2], *rhs[2]]
            return None
        if (setting := address_links._setting(self.facts, tree, node)) is not None:
            # Refuse `os.getenv("A", fallback_var)` if `fallback_var` resolves to another env read.
            if node.type == "call":
                args = flows._positional(node, tree)
                if args and len(args) >= 2 and args[1] is not None:
                    def_eval = self._eval_value(tree, args[1], visited, use_tree=tree, use_node=args[1])
                    if def_eval is not None and def_eval[0] == "setting":
                        return None
            return "setting", setting, []
        if (fb := self._eval_fallback(tree, node, visited)) is not None:
            return fb
        u_tree, u_node = use_tree or tree, use_node or node
        if node.type in flows.NAMES:
            target = self._resolve_identifier(tree, node, visited)
            return self._eval_target(target, visited, u_tree, u_node, []) if target else None
        if node.type in (*flows.MEMBERS, *flows.SUBSCRIPTS):
            prefix: list[dict] = []
            target = self._resolve_chain(tree, node, visited, prefix)
            return self._eval_target(target, visited, u_tree, u_node, prefix) if target else None
        return None

    def _starts_with_slash(self, tree: flows.Tree, value) -> bool:
        """Whether `value` is a public string/template literal starting with `/`, closing any authority."""
        node = flows._unwrapped(value)
        if node is None or not self._public(tree, node):
            return False
        raw = entries._string(node, tree.source, tree.grammar, exact=True)
        return bool(raw and raw.startswith("/"))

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

    def _is_unbound_class_call(self, call: dict, owner: dict) -> bool:
        """Refuse Python `ClassName.method(inst, host)` where positional args include explicit `self`."""
        callee = call["node"].child_by_field_name("function")
        if callee is None or callee.type != "attribute":
            return False
        obj = callee.child_by_field_name("object")
        if obj is None or obj.type != "identifier":
            return False
        resolved = self._resolve_identifier(call["tree"], obj, frozenset(), scope_hint=call.get("scope"), allow_class=True)
        return bool(resolved and resolved[0] == "decl" and resolved[1] is not None and resolved[1]["kind"] == "class")

    def _caller_node(self, ref: dict) -> tuple[str | None, bool]:
        """Graph caller node matching `flows.py`: fold anonymous callbacks to their unique owner or `<module>`."""
        caller_id = ref.get("caller")
        if caller_id is None:
            return f"{ref['file']}::{flows.MODULE}", False
        if direct := self.facts.own_node(caller_id):
            return direct, True
        decl = self.facts.declarations.get(caller_id)
        if decl is None or not self.facts.folds(decl):
            return None, False
        while decl is not None and self.facts.folds(decl):
            if self.facts.property_label(decl):
                return self.facts.own_node(decl["id"]), False
            decl = self.facts.owner(decl)
        if decl is None:
            return f"{ref['file']}::{flows.MODULE}", False
        return self.facts.own_node(decl["id"]), False

    def _arguments(self, tree, names, template, *, depth: int = 0, visited: frozenset = frozenset(),
                   base_declarations: tuple = ()):
        """Bind resolved calls to readable declarations and distinct graph callers, up to MAX_CALLER_DEPTH hops."""
        if depth >= MAX_CALLER_DEPTH:
            return
        line, column = entries._at(names[0])
        owner = self.facts.enclosing(tree.file, line, column=column)
        owner_node = self.facts.own_node(owner["id"]) if owner else None
        if (not owner or not owner_node or owner["id"] in visited or self.snapshot.unresolved(owner)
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
        next_visited = visited | {owner["id"]}
        for ref in self.callers.get(owner["id"], ()):
            if edge_view.undecided(ref) or ref.get("confidence") == edge_view.OBSERVED:
                continue
            caller, direct_owner = self._caller_node(ref)
            call = flows._read_call(self.facts, ref, ref["parts"])
            if not caller or isinstance(call, str) or call["node"].has_error:
                continue
            if signature is not None:
                if receiver and self._is_unbound_class_call(call, owner):
                    continue
                supplied = _bind_python(call, signature, receiver)
                if supplied is None:
                    continue
            else:
                last = max(index for index, _, _ in parameters)
                args = call["args"][:last + 1]
                if any(arg is None or arg.type in ("spread_element", "list_splat") for arg in args):
                    continue
                supplied = dict(enumerate(args))
            sub = self._substitute(tree, call["tree"], supplied, parameters, template, base_declarations)
            if sub is None:
                continue
            if sub[0] == "proof":
                yield {"caller": {"function": caller, "file": ref["file"], "line": ref["span"][0],
                                  "column": ref["span"][1]}, **sub[1]}
            elif sub[0] == "forward" and direct_owner and depth + 1 < MAX_CALLER_DEPTH:
                _, next_names, next_template, fwd_decls = sub
                hop = {"from": caller, "to": owner_node, "file": ref["file"], "line": ref["span"][0]}
                for upper in self._arguments(call["tree"], next_names, next_template,
                                             depth=depth + 1, visited=next_visited, base_declarations=tuple(fwd_decls)):
                    prior = upper.get("chain") or [{"from": upper["caller"]["function"], "to": caller,
                                                    "file": upper["caller"]["file"], "line": upper["caller"]["line"]}]
                    yield {**upper, "chain": [*prior, hop]}

    def _substitute(self, tree, caller, supplied, parameters, template, base_declarations=()):
        """Combine arguments from this call, or forward unresolved parameter arguments one hop up."""
        declarations, used = list(base_declarations), []
        pieces = template.split(address_sites.HOLE) if template else []
        authority = pieces[0] if pieces else ""
        setting = None
        unresolved: list = []
        for i, (index, default, declaration) in enumerate(parameters):
            if index in supplied:
                raw_arg = flows._unwrapped(supplied[index])
                evaluated = self._eval_value(caller, raw_arg, frozenset(), use_tree=caller, use_node=raw_arg)
                if evaluated is None and template and self._starts_with_slash(caller, raw_arg):
                    used.append(declaration)
                    break
            elif default is not None and self._public(tree, default):
                lit = _is_plain_literal(default, tree)
                evaluated = ("literal", lit, []) if lit is not None else None
                raw_arg = default
                declaration = {**declaration, "default_line": entries._at(default)[0]}
            else:
                return None
            used.append(declaration)
            if evaluated is None:
                if (index in supplied and raw_arg is not None
                        and raw_arg.type in flows.NAMES and self._public(caller, raw_arg)):
                    unresolved.append(raw_arg)
                    if template:
                        authority += address_sites.HOLE + pieces[i + 1]
                    continue
                return None
            declarations.extend(evaluated[2])
            if evaluated[0] == "setting":
                if setting is not None:
                    return None
                setting = evaluated[1]
                literal = address_sites.HOLE
            elif template:
                literal = evaluated[1]
                if literal.startswith("/"):
                    break
                if not _valid_authority_part(literal, template):
                    return None
            else:
                return None  # a whole literal already has its own Step 6 location
            if template:
                authority += literal + pieces[i + 1]
        if unresolved:
            if setting is not None:
                return None
            return "forward", unresolved, (authority or None), _dedup_decls(declarations, with_name=True)
        if setting is not None:
            proof = self._configured(setting, authority or None, use_file=caller.file)
        elif host := _destination(authority, None):
            proof = self._answer(host)
        else:
            return None
        if declarations:
            proof["declarations"] = _dedup_decls(declarations, with_name=True)
        if len(used) == 1:
            proof["parameter"] = used[0]
        else:
            proof["parameters"] = used
        return "proof", proof

    def evidence(self, tree, names, template=None):
        """Evaluate authority holes independently: literals, env read, or mixed literal + parameters."""
        evaluated = [self._eval_value(tree, hole, frozenset(), use_tree=tree, use_node=hole) for hole in names]
        if not template:
            if len(names) == 1 and evaluated[0] is not None and evaluated[0][0] == "setting":
                proof = self._configured(evaluated[0][1], None, use_file=tree.file)
                if evaluated[0][2]:
                    proof["declarations"] = _dedup_decls(evaluated[0][2], with_name=True)
                return proof
            if len(names) == 1 and evaluated[0] is None and names[0].type in flows.NAMES and self._public(tree, names[0]):
                if arguments := list(self._arguments(tree, names, None)):
                    return {"arguments": arguments}
            return None
        pieces = template.split(address_sites.HOLE)
        if len(pieces) != len(names) + 1:
            return None
        authority = pieces[0]
        decls, settings, unresolved = [], [], []
        for i, (hole, res) in enumerate(zip(names, evaluated)):
            if res is None:
                unresolved.append(hole)
                authority += address_sites.HOLE + pieces[i + 1]
            elif res[0] == "setting":
                settings.append(res[1])
                decls.extend(res[2])
                authority += address_sites.HOLE + pieces[i + 1]
            else:
                if not _valid_authority_part(res[1], template):
                    return None
                decls.extend(res[2])
                authority += res[1] + pieces[i + 1]
        if not settings and not unresolved:
            if not decls and any(hole.type not in flows.NAMES for hole in names):
                return None
            if host := address_links._host(authority):
                return {"host": host, "declarations": _dedup_decls(decls, with_name=False)}
            return None
        if len(settings) == 1 and not unresolved:
            proof = self._configured(settings[0], authority, use_file=tree.file)
            if decls:
                proof["declarations"] = _dedup_decls(decls, with_name=True)
            return proof
        if not settings and unresolved and all(h.type in flows.NAMES and self._public(tree, h) for h in unresolved):
            base = tuple(_dedup_decls(decls, with_name=True))
            if arguments := list(self._arguments(tree, unresolved, authority, base_declarations=base)):
                return {"arguments": arguments}
        # A proven constant in a mixed authority remains useful even when its neighbour is unknown.
        if decls:
            return {"declarations": _dedup_decls(decls, with_name=True)}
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
            chain = argument.get("chain")
            if chain:
                keys = [(step["from"], step["to"], f"{step['file']}:{step['line']}") for step in chain]
            else:
                caller = argument["caller"]
                keys = [(caller["function"], row["function"], f"{caller['file']}:{caller['line']}")]
            if all(key in calls for key in keys):
                if allowed := _chain_profiles(calls, keys):
                    arguments.append((argument, allowed))
        for argument, allowed in arguments or [({}, {None})]:
            item = {**base, **argument}
            sources = []
            for candidate in item.pop("profiles", ()):
                declared = candidate["source"].get("profile")
                if declared is None or (profile in (None, declared) and (None in allowed or declared in allowed)):
                    sources.append(candidate)
            for source in sources or [{}]:
                selected = {**item, **source}
                if selected["host"]:
                    selected.pop("registry_suffix", None)
                yield selected
