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


def _inference(facts, tree, node, holes):
    """Only direct, unambiguous constant reads. Never substitute a private setting or a same-named property."""
    declarations = []
    for hole in holes:
        children = [child for child in hole.named_children if not child.is_extra]
        if len(children) != 1 or children[0].type not in flows.NAMES:
            return None, []
        name = children[0]
        text = entries._text(tree.source, name)
        reads = facts.reads.get((tree.file, *entries._at(name)), ())
        if len(reads) != 1 or reads[0]["parts"] != [text] or edge_view.uncertainty(reads[0]):
            return None, []
        bindings = facts.constants(text, tree.file, *entries._at(name))
        if len(bindings) != 1 or secret_mask.named_credential(text, "value"):
            return None, []
        binding = bindings[0]
        home = facts.tree(binding["file"])
        if not isinstance(home, flows.Tree):
            return None, []
        value = home.placed.get((binding["line"], binding["column"]))
        literal = entries._string(value, home.source, home.grammar, exact=True) if value else None
        if not literal or "${" in literal or any(c in literal for c in "/?#@\\:"):
            return None, []
        declarations.append({"file": binding["file"], "line": binding["line"]})
    host = _host(facts.literal(node, tree))
    return (host, declarations) if host else (None, [])


def collect(manifest, facts):
    """An address belongs to its original file, position and function even without a known service."""
    if not address_sites.path(manifest).is_file():
        return []
    record = address_sites.for_inventory(manifest, inventory_digest(facts.store))
    if not record.get("sites"):
        return []
    registry = defaultdict(set)
    for entry in service_registry.load()["entries"]:
        for host in entry.get("hosts", ()):
            registry[host.lower()].add(entry["id"])
    rows = []
    current, nodes = None, {}
    for site in record["sites"]:
        file, pattern = site["file"], site["pattern"]
        row = {key: site[key] for key in ("file", "line", "column", "function")}
        host = _host(pattern)
        grade = "mentioned" if host else "unresolved"
        if not host and site["parts"]:
            if file != current:
                current, nodes = file, {}
                tree = facts.tree(file)
                if isinstance(tree, flows.Tree) and (query := entries._query(tree.grammar, "strings")):
                    nodes = {entries._at(node): (node, holes) for node, _, holes in
                             address_sites._strings(query, tree.root, tree.source)}
            found = nodes.get((site["line"], site["column"]))
            if found and len(found[1]) == len(site["parts"]):
                host, proof = _inference(facts, tree, *found)
                if host:
                    grade = "inferred"
                    row["declarations"] = proof
        rows.append({**row, "host": host, "grade": grade, "services": sorted(registry.get(host, ()))})
    return rows
