"""Join verified string sites to static flow evidence. These rows never create reachability."""
from __future__ import annotations

from collections import defaultdict
from urllib.parse import urlsplit

from daodan.core import address_sites, egress_proxy, entries, flows, secret_mask, service_registry
from daodan.core.languages import _treesitter
from daodan.core.snapshot_store import inventory_digest


def _host(value):
    if not value or "\\" in value or any(c in value for c in "\n\r\t"):
        return None
    try:
        url = urlsplit(value)
        if not url.scheme or not url.hostname or url.port == 0:
            return None
        _, host, valid = egress_proxy._parse_host_entry(url.hostname)
        if valid and len(host) <= 253 and ".." not in host and not host.startswith(".") and not host.endswith(("-", "_")):
            return host if secret_mask.mask_prompt(host) == host else None
    except ValueError:
        pass
    return None


def _node_global(symbols):
    """TypeScript declaration merging can give one Node global several SCIP occurrences.

    @types/node declares the value in globals.d.ts and the global block of node:process.
    Its namespace can accompany a value declaration but cannot supply one.
    """
    from daodan.core import protocol_stores

    value = False
    for symbol in symbols:
        key = protocol_stores._symbol_key(symbol)
        if not key or key[:2] != ("npm", "@types/node") or len(key[2]) < 2:
            return False
        parent, (name, kind) = key[2][-2:]
        if (parent not in (("globals.d.ts", "namespace"), ("global", "namespace"))
                or name != "process" or kind not in ("term", "namespace")):
            return False
        if kind == "term":
            value = True
    return value


def _node_process_symbol(symbols) -> bool:
    """SCIP `@types/node` proof for an unprefixed `import process from 'process'` / `* as process`."""
    from daodan.core import protocol_stores

    if _node_global(symbols):
        return True
    matched = False
    for symbol in symbols:
        key = protocol_stores._symbol_key(symbol)
        if not key or key[:2] != ("npm", "@types/node") or len(key[2]) < 2:
            return False
        parent, (name, kind) = key[2][-2:]
        if parent == ("process.d.ts", "namespace") and name in ('"process"', '"node:process"') and kind == "namespace":
            matched = True
        elif parent in (("globals.d.ts", "namespace"), ("global", "namespace")) and name == "process" and kind in (
                "term", "namespace"):
            if kind == "term":
                matched = True
        else:
            return False
    return matched


def _node_env_symbol(symbols) -> bool:
    """SCIP `@types/node` proof for an unprefixed `import { env } from 'process'`."""
    from daodan.core import protocol_stores

    matched = False
    for symbol in symbols:
        key = protocol_stores._symbol_key(symbol)
        if not key or key[:2] != ("npm", "@types/node") or len(key[2]) < 2:
            return False
        parent, (name, kind) = key[2][-2:]
        if parent != ("Process", "type") or name != "env" or kind != "term":
            return False
        matched = True
    return matched


def _lookup_js_binding(facts, file: str, scope: str, name: str) -> tuple[list[tuple] | None, str | None]:
    """Lexical lookup skipping only TS generic type-parameter scopes, which bind no runtime values."""
    from daodan.core.languages import semantic

    while scope:
        record = facts.resolver.scope_record(file, scope)
        if record is None:
            return None, "scope-missing"
        if record.get("unresolved") and record.get("reason") != semantic.GENERIC_SCOPE_REASON:
            return None, "scope-unresolved"
        if found := facts.resolver.bindings_named(file, scope, name):
            return found, None
        scope = record.get("parent")
    return None, "unbound-name"


def _ident_scope_and_symbols(facts, tree, ident) -> tuple[str | None, set[str], bool]:
    """Return `(scope, scip_symbols, has_local_read_target)` for a JS/TS identifier node."""
    from daodan.core import edge_view

    name = entries._text(tree.source, ident)
    at = (tree.file, *entries._at(ident))
    symbols = set(facts.occurrences.get(at, ()))
    scopes: set[str] = set()
    has_local_target = False
    for read in facts.reads.get(at, ()):
        parts = read.get("parts") or ()
        if not parts or parts[0] != name:
            continue
        if scope := read.get("scope"):
            scopes.add(scope)
        if parts == [name]:
            if edge_view.uncertainty(read):
                return None, set(), True
            if read.get("binding_id") or read.get("target_id"):
                has_local_target = True
            symbols.update(read.get("external_symbols") or ())
    if len(scopes) != 1:
        return None, set(), has_local_target
    return next(iter(scopes)), symbols, has_local_target


def _is_node_process_require(facts, tree, node) -> bool:
    """Whether `node` is an unshadowed CommonJS `require('node:process')` call."""
    from daodan.core import edge_view

    node = flows._unwrapped(node)
    if node is None or node.type != "call_expression" or node.has_error:
        return False
    callee = node.child_by_field_name("function")
    if callee is None or callee.type != "identifier" or entries._text(tree.source, callee) != "require":
        return False
    calls = facts.calls_at.get((tree.file, *entries._at(callee)), ())
    if not calls or any(c.get("target_id") or c.get("binding_id") or edge_view.uncertainty(c) for c in calls):
        return False
    scopes = {c.get("scope") for c in calls if c.get("scope")}
    if len(scopes) != 1 or _lookup_js_binding(facts, tree.file, next(iter(scopes)), "require") != (None, "unbound-name"):
        return False
    args = flows._positional(node, tree)
    if not args or len(args) != 1 or args[0] is None:
        return False
    return entries._string(args[0], tree.source, tree.grammar, exact=True) == "node:process"


def _is_node_local_binding(facts, tree, decl_id: str, use_node, *, want_env: bool, depth: int) -> bool:
    """Verify a unique, dominating local binding to Node's `process` or `process.env`."""
    from daodan.core import address_bindings, semantic_store
    from daodan.core.snapshot_store import _unpack

    if depth >= 2:
        return False
    decl = facts.declarations.get(decl_id)
    if decl is None or decl["kind"] != "binding" or decl["file"] != tree.file:
        return False
    row = facts.db.execute("SELECT status, payload FROM sem_coverage WHERE file=?", (tree.file,)).fetchone()
    if row is None or row[0] not in semantic_store.READ or (_unpack(row[1]) or {}).get("unread"):
        return False
    scope_rec = facts.resolver.scope_record(tree.file, decl["scope"])
    if scope_rec is None or scope_rec.get("unresolved"):
        return False
    if facts.resolver.bindings_named(tree.file, decl["scope"], decl["name"]) != [("declaration", decl["id"])]:
        return False
    if not address_bindings._dominates(tree, decl, tree, use_node):
        return False
    rhs = address_bindings._binding_rhs(tree, decl)
    if rhs is None:
        return False
    if not want_env:
        return rhs[0] == "direct" and _is_node_process(facts, tree, rhs[1], depth=depth + 1)
    if rhs[0] == "destructured":
        return rhs[2] == "env" and rhs[3] is None and _is_node_process(facts, tree, rhs[1], depth=depth + 1)
    return _is_node_env(facts, tree, rhs[1], depth=depth + 1)


def _is_node_process(facts, tree, root, *, depth: int = 0) -> bool:
    """Whether `root` is Node's `process` via `@types/node` global, `node:process` import/require, or alias."""
    root = flows._unwrapped(root)
    if root is None or depth >= 2:
        return False
    if _is_node_process_require(facts, tree, root):
        return True
    if root.type != "identifier":
        return False
    name = entries._text(tree.source, root)
    scope, symbols, has_local_target = _ident_scope_and_symbols(facts, tree, root)
    if scope is None:
        return False
    found, reason = _lookup_js_binding(facts, tree.file, scope, name)
    if found is None:
        return reason == "unbound-name" and name == "process" and not has_local_target and _node_global(symbols)
    if len(found) != 1:
        return False
    kind, val = found[0]
    if kind == "import":
        if val.get("type_only") or val.get("unresolved") or val.get("mode") not in ("namespace", "default"):
            return False
        mod = val.get("module")
        return mod == "node:process" or (mod == "process" and _node_process_symbol(symbols))
    return kind == "declaration" and _is_node_local_binding(facts, tree, val, root, want_env=False, depth=depth)


def _is_node_env(facts, tree, env, *, depth: int = 0) -> bool:
    """Whether `env` is Node's `process.env` via `@types/node` global, `node:process` import/require, or alias."""
    env = flows._unwrapped(env)
    if tree.grammar not in ("javascript", "typescript", "tsx") or env is None or depth >= 2:
        return False
    if env.type == "identifier":
        scope, symbols, _ = _ident_scope_and_symbols(facts, tree, env)
        if scope is None:
            return False
        found, _ = _lookup_js_binding(facts, tree.file, scope, entries._text(tree.source, env))
        if not found or len(found) != 1:
            return False
        kind, val = found[0]
        if kind == "import":
            if val.get("type_only") or val.get("unresolved") or val.get("mode") != "named" or val.get("imported") != "env":
                return False
            mod = val.get("module")
            return mod == "node:process" or (mod == "process" and _node_env_symbol(symbols))
        return kind == "declaration" and _is_node_local_binding(facts, tree, val, env, want_env=True, depth=depth)
    return (env.type == "member_expression"
            and flows._key_name(env.child_by_field_name("property"), tree) == "env"
            and _is_node_process(facts, tree, env.child_by_field_name("object"), depth=depth))


def _node_key(facts, tree, value):
    """Node's process.env keys have an index signature. Require `@types/node` or explicit `node:process`."""
    if tree.grammar not in ("javascript", "typescript", "tsx") or value.type not in (
            "member_expression", "subscript_expression"):
        return None
    if not _is_node_env(facts, tree, value.child_by_field_name("object")):
        return None
    return flows._key_name(value.child_by_field_name("property") or value.child_by_field_name("index"), tree)


def _valid_env_key(key: str | None) -> bool:
    if not (key and key.isascii() and key.isidentifier() and len(key) <= 128 and not secret_mask.named_credential(key, "x")):
        return False
    try:
        return secret_mask.mask_prompt(key) == key
    except ValueError:
        return False


def _literal_key(tree, key):
    if tree.grammar == "python":
        # A query for text alone could return just the fixed prefix of a formatted key.
        if not key or key.type != "string" or key.has_error or [n.type for n in key.named_children] != [
                "string_start", "string_content", "string_end"]:
            return None
        if "b" in entries._text(tree.source, key.named_children[0]).lower():
            return None
    return entries._string(key, tree.source, tree.grammar, exact=True)


def _python_key(facts, tree, value):
    """SCIP identifies os.environ even under an alias. A generic mapping.get alone cannot."""
    from daodan.core import edge_view, protocol_stores

    if value.has_error:
        return None
    default = None
    if value.type == "subscript" and not any(child.type == "," for child in value.children):
        mapping = value.child_by_field_name("value")
        key = value.child_by_field_name("subscript")
    elif value.type == "call":
        method = value.child_by_field_name("function")
        prop = method.child_by_field_name("attribute") if method else None
        if not prop or entries._text(tree.source, prop) != "get":
            return None
        args = flows._positional(value, tree)
        if not args or len(args) > 2 or any(
                arg is None or arg.type in ("list_splat", "dictionary_splat") for arg in args):
            return None
        mapping = method.child_by_field_name("object")
        key = args[0]
        default = args[1] if len(args) == 2 else None
    else:
        return None
    if not mapping or mapping.type not in ("identifier", "attribute") or not key or key.type != "string":
        return None
    if default is not None and _contains_env_read(facts, tree, default):
        return None
    # When the read covers .get, the mapping has a separate occurrence at its own position.
    member = mapping.child_by_field_name("attribute") or mapping
    symbols = set(facts.occurrences.get((tree.file, *entries._at(member)), ()))
    for read in facts.reads.get((tree.file, *entries._at(mapping)), ()):
        if tuple(read["span"][2:]) != (mapping.end_point[0] + 1, mapping.end_point[1]):
            continue
        if read.get("target_id") or read.get("binding_id") or edge_view.uncertainty(read):
            return None
        symbols.update(read.get("external_symbols") or ())
    if not protocol_stores.env_mapping(symbols):
        return None
    return _literal_key(tree, key)


def _setting(facts, tree, value):
    value = flows._unwrapped(value)
    if value is None:
        return None
    read = facts.env_read(value, tree)
    if read:
        key_node, call, spec = read
        if "default" in spec:
            default = flows._argument(call, spec["default"], facts)
            if default is not None and default is not flows.ABSENT and _contains_env_read(facts, tree, default):
                return None
        key = _literal_key(tree, key_node)
    elif tree.grammar == "python":
        key = _python_key(facts, tree, value)
    else:
        key = _node_key(facts, tree, value)
    if _valid_env_key(key):
        return {"key": key, "file": tree.file, "line": entries._at(value)[0]}
    return None


def _contains_env_read(facts, tree, node) -> bool:
    """Whether `node` or any sub-expression directly reads an environment variable."""
    if node is None:
        return False
    for item in _treesitter.descendants(node, named=True, mirrored=True):
        if _setting(facts, tree, item) is not None:
            return True
    return False


def _split_authority(authority: str) -> tuple[str, str] | None:
    """Split `[host]:port` or `host:port` into `(host, port)`. Refuse userinfo or extra colons."""
    if not authority or "@" in authority:
        return None
    if authority.startswith("["):
        close = authority.find("]")
        if close < 0:
            return None
        rest = authority[close + 1:]
        if not rest:
            return authority, ""
        if rest.startswith(":") and ":" not in rest[1:]:
            return authority[:close + 1], rest[1:]
        return None
    if ":" not in authority:
        return authority, ""
    host, _, port = authority.partition(":")
    return None if ":" in port else (host, port)


def _public_hole(bindings, tree, hole) -> bool:
    """A variable part of the authority must be public and hold no credential-named identifier."""
    if not bindings._public(tree, hole):
        return False
    for node in _treesitter.nodes_of_types(tree.grammar, hole, address_sites.NAMES):
        if secret_mask.named_credential(entries._text(tree.source, node), "x"):
            return False
    return True


def _inference(bindings, tree, pattern, holes):
    """Consider only expressions in the host part of the authority and keep their original order."""
    try:
        url = urlsplit(pattern)
    except ValueError:
        return None
    if not url.scheme or address_sites.HOLE in url.scheme or len(holes) != pattern.count(address_sites.HOLE):
        return None
    split = _split_authority(url.netloc)
    if split is None:
        return None
    host_tpl, port_tpl = split
    host_count = host_tpl.count(address_sites.HOLE)
    if not host_count:
        return None
    if not port_tpl:
        template = f"{url.scheme}://{host_tpl}"
    elif len(port_tpl) <= 5 and port_tpl.isascii() and port_tpl.isdigit() and 1 <= int(port_tpl) <= 65535:
        template = f"{url.scheme}://{host_tpl}:{port_tpl}"
    elif port_tpl == address_sites.HOLE:
        if not _public_hole(bindings, tree, holes[host_count]):
            return None
        # Keep a syntactically valid numeric port so `urlsplit` still rejects host values containing `:port`.
        template = f"{url.scheme}://{host_tpl}:1"
    else:
        return None
    # A variable in the path has no bearing on the host. Do not evaluate it, even when it is a constant.
    names = []
    for hole in holes[:host_count]:
        children = [child for child in hole.named_children if not child.is_extra]
        if len(children) != 1:
            return None
        names.append(children[0])
    proof = bindings.evidence(tree, names, template) or {}
    # Only the complete fixed remainder of the DNS name can match a catalog key.
    # A variable label could contain a delimiter. Even a unique match is no service proof.
    first, _, suffix = host_tpl.lower().partition(".")
    if (not proof.get("host") and first == address_sites.HOLE and host_count == 1
            and suffix in bindings.registry and _public_hole(bindings, tree, holes[0])):
        proof["registry_suffix"] = {"host": suffix, "candidates": sorted(bindings.registry[suffix])}
    return proof


def collect(manifest, facts, references, *, per_site=False):
    """An address belongs to its original file, position and function even without a known service."""
    if not address_sites.path(manifest).is_file():
        return []
    record = address_sites.for_inventory(manifest, inventory_digest(facts.store))
    if not record or any(g["kind"] in {"address_record_too_large", "address_snapshot_missing"} for g in record["gaps"]):
        return []
    registry = defaultdict(set)
    for entry in service_registry.load()["entries"]:
        for host in entry.get("hosts", ()):
            registry[host.lower()].add(entry["id"])
    from daodan.core.address_bindings import Bindings
    bindings = Bindings(manifest, facts, references, registry)
    rows = []
    current, nodes = None, {}
    for site in record["sites"]:
        file, pattern = site["file"], site["pattern"]
        row = {key: site[key] for key in ("file", "line", "column", "function")}
        if "nth" in site:
            row["nth"] = site["nth"]
        if "configuration" in site:
            row["configuration"] = site["configuration"]
        if row["function"]:
            holder = facts.enclosing(file, site["line"], column=site["column"])
            row["function"] = facts.own_node(holder["id"]) if holder else None
        host = None if site.get("computed_user") else _host(pattern)
        grade = "mentioned" if host else "unresolved"
        if not host and pattern and site["parts"] and not site.get("computed_user"):
            if file != current:
                current, nodes = file, {}
                tree = facts.tree(file)
                if isinstance(tree, flows.Tree) and (query := entries._query(tree.grammar, "strings")):
                    nodes = {(*entries._at(node), nth): (address, inside)
                             for node, raw, holes, after in address_sites._strings(tree.grammar, query, tree.root, tree.source)
                             for nth, (address, inside, _) in enumerate(address_sites.addresses(raw + after, holes))}
            found = nodes.get((site["line"], site["column"], site.get("nth", 0)))
            if found and (proof := _inference(bindings, tree, *found)):
                row.update(proof)
                if host := proof.get("host"):
                    grade = "inferred"
        rows.append({**row, "host": host, "grade": grade, "services": sorted(registry.get(host, ()))})
    rows.extend(bindings.clients())
    # A text that names several pages of one host gives the same row for each.
    if per_site:
        return rows
    unique = {}
    for row in rows:
        identity = repr({key: value for key, value in row.items() if key != "nth"})
        unique.setdefault(identity, row)
    return list(unique.values())


def _lexical_lines(sites):
    """Step 6 can locate a parameter declaration even when no caller supplied a provable value."""
    if len(sites) != 1:
        return
    site, = sites
    pattern = site["pattern"]
    if not pattern or site.get("computed_user") or len(site["parts"]) != pattern.count(address_sites.HOLE):
        return
    url = urlsplit(pattern)
    if not url.scheme or not url.hostname:
        return
    for part in site["parts"][:url.hostname.count(address_sites.HOLE)]:
        for ref in part:
            if "line" in ref and not secret_mask.named_credential(ref["name"], "x"):
                yield ref["file"], ref["line"]


def contexts(manifest, links, *, all_sites=False):
    """Render unresolved Step 8 evidence on demand. Never put source lines in flow-links.json."""
    from functools import lru_cache

    from daodan.core import address_settings
    from daodan.core.module_inventory import _Inventory
    from daodan.core.snapshot_store import open_snapshot

    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)
        record = address_sites.for_inventory(manifest, inventory.digest)
        if not record:
            return []
        hide = None
        if all_sites:
            from daodan.core import commands, container
            hide = container.masker(commands.env_values(str(inventory.root)))
        hidden = defaultdict(set)
        locations = defaultdict(list)
        for site in record["sites"]:
            locations[site["file"], site["line"], site["column"]].append(site)
            if not site["pattern"] or site.get("computed_user"):
                hidden[site["file"]].update(range(site["line"], site["end_line"] + 1))

        @lru_cache(maxsize=8)
        def source(file):
            kind = address_settings.format_of(file)
            if kind == "private":
                raise ValueError("private source")
            if kind == "example":
                text = secret_mask.example_text(inventory.root, file, inventory.hash(file))
                if text is None:
                    raise ValueError("withheld example")
            else:
                text = inventory.text(file, cache=False)
            masked = secret_mask.mask_prompt(hide(text) if hide else text, file)
            if masked.count("\n") != text.count("\n"):
                raise ValueError("source coordinates changed")
            return masked.split("\n")

        def excerpt(points):
            lines = []
            for file, line in sorted(points):
                text = source(file)
                if 1 <= line <= len(text) and line not in hidden[file]:
                    lines.append({"file": file, "line": line, "text": text[line - 1]})
            return lines

        def evidence(row, shared, *, use=False):
            group = {k: row[k] for k in ("caller", "chain", "parameter", "parameters", "configuration") if k in row}
            if "profiles" in row:
                group["profiles"] = [choice["source"] for choice in row["profiles"]]
            refs = [row[k] for k in ("caller", "parameter", "configuration") if k in row]
            for key in ("declarations", "parameters", "chain"):
                refs.extend(row.get(key, ()))
            points = {(r["file"], r["line"]) for r in refs if "line" in r}
            points.update((r["file"], r["default_line"]) for r in refs if "default_line" in r)
            if use:
                points.update(_lexical_lines(locations[row["file"], row["line"], row["column"]]))
            group["lines"] = excerpt(points - shared)
            return group

        packets = []
        for row in links.get("addresses", ()):
            key = row["file"], row["line"], row["column"]
            if ((not all_sites and row["grade"] != "unresolved") or row["line"] in hidden[row["file"]]
                    or (all_sites and not locations.get(key))):
                continue
            try:
                site = {k: row[k] for k in ("file", "line", "column", "function")}
                if "nth" in row:
                    site["nth"] = row["nth"]
                window = {(site["file"], i) for i in range(site["line"] - 3, site["line"] + 4)}
                packet = {"site": site, **evidence(row, window, use=True)}
                packet["lines"] = excerpt(window) + packet["lines"]
                shared = {(item["file"], item["line"]) for item in packet["lines"]}
                if "arguments" in row:
                    packet["arguments"] = [evidence(a, shared) for a in row["arguments"]]
            except ValueError:
                if all_sites:
                    raise
                continue  # Unavailable, changed or unmaskable source withholds the entire packet.
            if safe := secret_mask.tool_result({"packet": packet}).get("packet"):
                packets.append(safe)
            elif all_sites:
                raise ValueError(secret_mask.UNAVAILABLE)
        return packets


def reviewed(manifest, facts, rows, service):
    """Join verified answers by string coordinate and occurrence. Only internal requests enter the REST join."""
    from daodan.core.delegated_tasks import addresses
    from daodan.core.link_types import REST

    if not addresses.path(manifest).is_file():
        return []
    record = address_sites.for_inventory(manifest, inventory_digest(facts.store))
    if not record:
        return []

    def at(row):
        return row["file"], row["line"], row["column"], row.get("nth", 0)

    answers = {at(proposal): proposal for proposal in addresses.recorded(manifest, record)}
    if not answers:
        return []
    registry = defaultdict(set)
    for entry in service_registry.load()["entries"]:
        for host in entry.get("hosts", ()):
            registry[host.lower()].add(entry["id"])
    requests = []
    for row in rows:
        judgement = answers.get(at(row))
        if not judgement:
            continue
        row["judgement"] = judgement
        if not row["host"] and len(judgement["hosts"]) == 1 and not row.get("arguments"):
            host, = judgement["hosts"]
            row.update(host=host, grade="inferred", services=sorted(registry.get(host, ())))
            row.pop("registry_suffix", None)
        if judgement["target"] == "internal" and row["function"]:
            key = REST.key(service, judgement["method"], judgement["path"])
            if key:
                requests.append({"symbol": row["function"], "site": f'{row["file"]}:{row["line"]}',
                                 "key": key, "column": row["column"], "generators": ["addresses"]})
    return requests
