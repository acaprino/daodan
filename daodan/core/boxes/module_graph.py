"""Import graph facts for the commands box, read from the static snapshot."""
from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Mapping
from itertools import zip_longest

from daodan.core.graph_algorithms import reachable


def available(connection) -> bool:
    return connection is not None and connection.execute(
        "SELECT count(*) FROM sqlite_schema WHERE type='table' AND name IN ('sem_edges', 'sem_rank')"
    ).fetchone()[0] == 2


def collect(connection, graph: dict, names: Mapping[str, str], entry_rows) -> dict:
    """Keep the snapshot's PageRank order and visit the imports within each module from each entry file."""
    from daodan.core.modules import owners_of

    facts = {name: {"ranked": [], "unimported": [], "entries": {}, "uses": [], "used_by": []}
             for name in dict.fromkeys(names.values())}
    if not facts:
        return facts

    owners: dict[str, set[str]] = {}
    imports: dict[str, set[str]] = defaultdict(set)
    incoming: dict[str, set[str]] = defaultdict(set)
    if connection is not None:
        for (path,) in connection.execute("SELECT node FROM sem_rank ORDER BY score DESC, node"):
            owners[path] = {names[owner] for owner in owners_of(graph, path) if owner in names}
            for owner in owners[path]:
                facts[owner]["ranked"].append(path)
        for source, target in connection.execute("SELECT source, target FROM sem_edges WHERE source <> target"):
            if source in owners and target in owners:
                imports[source].add(target)
                incoming[target].add(source)

    uses: dict[str, set[str]] = defaultdict(set)
    used_by: dict[str, set[str]] = defaultdict(set)
    for edge in graph.get("edges") or ():
        source, target = names.get(edge["source"]), names.get(edge["target"])
        if source and target and source != target and edge["kind"] in {"declares", "imports", "uses"}:
            uses[source].add(target)
            used_by[target].add(source)

    for row in entry_rows:
        if str(row.get("shape") or "").startswith("github.on."):
            continue
        site = str(row.get("site") or "")
        file, _, line = site.rpartition(":")
        path = file if line.isdecimal() else site
        if not path:
            continue
        for owner in {names[ident] for ident in owners_of(graph, path) if ident in names}:
            facts[owner]["entries"].setdefault(path, [])

    for name, fact in facts.items():
        order = {path: index for index, path in enumerate(fact["ranked"])}
        files = set(order)
        fact["unimported"] = [path for path in fact["ranked"] if incoming.get(path, set()).isdisjoint(files)]
        for entry in sorted(fact["entries"]):
            reached = reachable([entry], lambda path: imports.get(path, set()) & files)
            fact["entries"][entry] = sorted(reached - {entry}, key=order.__getitem__)
        fact["uses"] = sorted(uses[name])
        fact["used_by"] = sorted(used_by[name])
    return facts


def lines(facts: dict):
    """Render the facts in reading order, keeping entry files and module links first."""
    for field in ("uses", "used_by"):
        for unit in facts[field]:
            yield f"{field}: {json.dumps(unit, ensure_ascii=False)}"
    for path in sorted(facts["entries"]):
        yield f"entry: {json.dumps(path, ensure_ascii=False)}"
    reached = (f"reachable: {json.dumps([path, target], ensure_ascii=False, separators=(',', ':'))}"
               for path, targets in sorted(facts["entries"].items()) for target in targets)
    unimported = set(facts["unimported"])
    ranked = (f"{'unimported' if path in unimported else 'file'}: {json.dumps(path, ensure_ascii=False)}"
              for path in facts["ranked"])
    for pair in zip_longest(ranked, reached):
        yield from filter(None, pair)


def excerpt(facts: dict, limit: int) -> str:
    """Keep complete lines in the context budget."""
    if limit <= 0:
        return ""
    kept, size = [], 0
    for line in lines(facts):
        size += len(line) + 1
        if size + 1 > limit:
            return "\n".join([*kept, "…"])
        kept.append(line)
    return "\n".join(kept)
