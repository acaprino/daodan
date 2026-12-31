"""Join verified string sites to static flow evidence. These rows never create reachability."""
from __future__ import annotations

from collections import defaultdict
from urllib.parse import urlsplit

from daodan.core import address_sites, egress_proxy, entries, flows, secret_mask, service_registry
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


def _node_key(facts, tree, value):
    """Node's process.env keys have an index signature. Require SCIP's Node global at the root."""
    if tree.grammar not in ("javascript", "typescript", "tsx") or value.type not in (
            "member_expression", "subscript_expression"):
        return None
    env = value.child_by_field_name("object")
    if (env is None or env.type != "member_expression"
            or flows._key_name(env.child_by_field_name("property"), tree) != "env"):
        return None
    root = env.child_by_field_name("object")
    if root is None or root.type != "identifier" or entries._text(tree.source, root) != "process":
        return None
    at = (tree.file, *entries._at(root))
    symbols = set(facts.occurrences.get(at, ()))
    for read in facts.reads.get(at, ()):
        # A longer member read starts at the same column and names its final property.
        if read["parts"] != ["process"]:
            continue
        if read.get("binding_id") or read.get("target_id"):
            return None
        symbols.update(read.get("external_symbols") or ())
    if not _node_global(symbols):
        return None
    return flows._key_name(value.child_by_field_name("property") or value.child_by_field_name("index"), tree)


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
    else:
        return None
    if not mapping or mapping.type not in ("identifier", "attribute") or not key or key.type != "string":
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
    identity = protocol_stores._descriptor_key("python", "python-stdlib", "os/environ.")
    if not symbols or any(protocol_stores._symbol_key(s) != identity for s in symbols):
        return None
    return _literal_key(tree, key)


def _setting(facts, tree, value):
    if value is None:
        return None
    read = facts.env_read(value, tree)
    if read:
        key = _literal_key(tree, read[0])
    elif tree.grammar == "python":
        key = _python_key(facts, tree, value)
    else:
        key = _node_key(facts, tree, value)
    if key and key.isascii() and key.isidentifier() and len(key) <= 128 and not secret_mask.named_credential(key, "x"):
        try:
            if secret_mask.mask_prompt(key) == key:
                return {"key": key, "file": tree.file, "line": entries._at(value)[0]}
        except ValueError:
            pass
    return None


def _inference(bindings, tree, pattern, holes):
    """Consider only expressions in the authority and keep their original order."""
    try:
        url = urlsplit(pattern)
    except ValueError:
        return None
    authority = url.netloc
    count = authority.count(address_sites.HOLE)
    if not url.scheme or not count or len(holes) != pattern.count(address_sites.HOLE) or "@" in authority:
        return None
    # A variable in the path has no bearing on the host. Do not evaluate it, even when it is a constant.
    names = []
    for hole in holes[:count]:
        children = [child for child in hole.named_children if not child.is_extra]
        if len(children) != 1:
            return None
        names.append(children[0])
    return bindings.evidence(tree, names, f"{url.scheme}://{authority}")


def collect(manifest, facts, references):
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
        if "configuration" in site:
            row["configuration"] = site["configuration"]
        if row["function"]:
            holder = facts.enclosing(file, site["line"], column=site["column"])
            row["function"] = facts.own_node(holder["id"]) if holder else None
        host = None if site.get("computed_user") else _host(pattern)
        grade = "mentioned" if host else "unresolved"
        if not host and site["parts"] and not site.get("computed_user"):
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
    return list({repr(row): row for row in rows}.values())
