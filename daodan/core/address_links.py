"""Join verified string sites to static flow evidence. These rows never create reachability."""
from __future__ import annotations

from collections import defaultdict
from urllib.parse import urlsplit

from daodan.core import address_sites, edge_view, egress_proxy, entries, flows, secret_mask, service_registry
from daodan.core.snapshot_store import inventory_digest


def _host(value):
    if not value or "\\" in value or any(c in value for c in "\n\r\t"):
        return None
    try:
        url = urlsplit(value)
        if not url.scheme or not url.hostname or url.port == 0:
            return None
        _, host, valid = egress_proxy._parse_host_entry(url.hostname)
        if valid and len(host) <= 253 and ".." not in host and not host.startswith("."):
            return host if secret_mask.mask_prompt(host) == host else None
    except ValueError:
        pass
    return None


def _setting(facts, tree, value):
    read = facts.env_read(value, tree) if value else None
    if read:
        key = entries._string(read[0], tree.source, tree.grammar, exact=True)
        if key and key.isascii() and key.isidentifier() and len(key) <= 128 and not secret_mask.named_credential(key, "x"):
            try:
                if secret_mask.mask_prompt(key) == key:
                    return {"key": key, "file": tree.file, "line": entries._at(value)[0]}
            except ValueError:
                pass
    return None


def _inference(facts, tree, pattern, holes, bindings):
    """Only direct, unambiguous constant reads. Never substitute a private setting or a same-named property."""
    try:
        url = urlsplit(pattern)
    except ValueError:
        return None, []
    authority = url.netloc
    count = authority.count(address_sites.HOLE)
    if not url.scheme or not count or len(holes) != pattern.count(address_sites.HOLE) or "@" in authority:
        return None, []
    declarations = []
    # A variable in the path has no bearing on the host. Do not evaluate it, even when it is a constant.
    for hole in holes[:count]:
        children = [child for child in hole.named_children if not child.is_extra]
        if len(children) != 1:
            return None, []
        name = children[0]
        if count == 1:
            proof = bindings.evidence(tree, name, f"{url.scheme}://{authority}")
            if proof:
                return None, proof
        if name.type not in flows.NAMES:
            return None, []
        text = entries._text(tree.source, name)
        reads = facts.reads.get((tree.file, *entries._at(name)), ())
        if len(reads) != 1 or reads[0]["parts"] != [text] or edge_view.uncertainty(reads[0]):
            return None, []
        if not (reads[0].get("binding_id") or reads[0].get("target_id")):
            return None, []
        bindings = facts.constants(text, tree.file, *entries._at(name))
        if len(bindings) != 1 or secret_mask.named_credential(text, "value"):
            return None, []
        binding = bindings[0]
        if binding["id"] != (reads[0].get("binding_id") or reads[0].get("target_id")):
            return None, []
        home = facts.tree(binding["file"])
        if not isinstance(home, flows.Tree):
            return None, []
        value = home.placed.get((binding["line"], binding["column"]))
        literal = entries._string(value, home.source, home.grammar, exact=True) if value else None
        if not literal or "${" in literal or any(c in literal for c in "/?#@\\:"):
            return None, []
        authority = authority.replace(address_sites.HOLE, literal, 1)
        declarations.append({"file": binding["file"], "line": binding["line"]})
    host = _host(f"{url.scheme}://{authority}")
    return (host, declarations) if host else (None, [])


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
                    nodes = {entries._at(node): (raw, holes) for node, raw, holes in
                             address_sites._strings(query, tree.root, tree.source)}
            found = nodes.get((site["line"], site["column"]))
            if found:
                host, proof = _inference(facts, tree, *found, bindings)
                if host:
                    grade = "inferred"
                    row["declarations"] = proof
                elif proof:
                    row.update(proof)
        rows.append({**row, "host": host, "grade": grade, "services": sorted(registry.get(host, ()))})
    rows.extend(bindings.clients())
    return rows
