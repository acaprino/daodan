"""A graph too large for one call, divided into groups a call can hold: by folders, or by communities.

    python benchmarks/box-context/split_graph.py <work> [--group N] [--out results/split.json] [case ...]

The graph is the one the snapshot holds with no analyzer run: its files and the imports among them (`sem_edges`), with
the rank Daodan already gives each file (`sem_rank`). A group holds at most `--group` files. Two ways divide it:

- `folders`: the deepest folders whose files fit a group; the files of a larger folder, in the order of their paths;
- `communities`: the cycles as one node (`graph_algorithms.strongly_connected_components`, Daodan's own: `cycles_same`
  says they are the ones `networkx` finds), then Louvain's communities (`networkx.community.louvain_communities`,
  seeded), a community larger than a group divided again; one that Louvain leaves whole is cut in the order of its
  paths (`cut`, counted).

For each way: the groups, the largest, the share of imports that cross two groups (what a call on one group does not
see), the lines a call reads when each neighbouring group is shown by `NEAR` of its files on the border, and `near`,
the share of a group's crossing imports whose other end is among the files shown, for three ways of choosing them:
`rank` (the rank Daodan already gives each file, `sem_rank`), `personal` (PageRank restarting from the group's own
files, `graph_algorithms.pagerank` with `weights`, on the imports read both ways) and `count` (the crossing imports
that touch the file: the ceiling, no `NEAR` files cover more). Louvain is networkx's, the benchmark's only: Daodan
does not depend on it.
"""
from __future__ import annotations

import argparse
from contextlib import closing
import json
import sqlite3
import statistics
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402

GROUP = 60  # the files of a group where `--group` gives none: a line a file, 100 characters a line, 6,000 a call
NEAR = 3  # the files that stand for a neighbouring group
DAMPING, TOLERANCE, ITERATIONS = 0.85, 1e-6, 50  # of the personalized PageRank: `dependency_graph`'s own


def in_order(nodes, size: int) -> list[list[str]]:
    nodes = sorted(nodes)
    return [nodes[at:at + size] for at in range(0, len(nodes), size)]


def folders(nodes, size: int) -> tuple[list[list[str]], int]:
    under: dict = {}
    for node in nodes:
        for parent in (".", *(str(folder) for folder in reversed(PurePosixPath(node).parents) if str(folder) != ".")):
            under.setdefault(parent, []).append(node)
    children: dict = {}
    for folder in under:
        if folder != ".":
            children.setdefault(str(PurePosixPath(folder).parent), []).append(folder)
    groups, cut = [], 0

    def divide(folder: str) -> None:
        nonlocal cut
        if len(under[folder]) <= size:
            groups.append(sorted(under[folder]))
            return
        own = [node for node in under[folder] if str(PurePosixPath(node).parent) == folder]
        cut += len(own) > size
        groups.extend(in_order(own, size))
        for child in sorted(children.get(folder, ())):
            divide(child)
    divide(".")
    return groups, cut


def communities(nodes, edges, size: int) -> tuple[list[list[str]], int, bool]:
    import networkx
    from daodan.core import graph_algorithms
    after: dict = {}
    for source, target in edges:
        after.setdefault(source, []).append(target)
    # numbered in the order of their paths: Louvain's answer moves with the numbers of its nodes, not with who found them
    members = dict(enumerate(sorted(graph_algorithms.strongly_connected_components(nodes, lambda node: after.get(node, ())))))
    of = {file: index for index, files in members.items() for file in files}
    packed = networkx.Graph()
    packed.add_nodes_from(members)
    packed.add_edges_from((of[source], of[target]) for source, target in edges if of[source] != of[target])
    graph = networkx.DiGraph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from(edges)
    same = {frozenset(files) for files in members.values()} == set(map(frozenset, networkx.strongly_connected_components(graph)))
    groups, cut = [], 0

    def divide(part) -> None:
        nonlocal cut
        files = [file for node in part for file in members[node]]
        if len(files) <= size:
            groups.append(sorted(files))
            return
        found = networkx.community.louvain_communities(packed.subgraph(part), seed=0)
        if len(found) == 1:  # Louvain leaves it whole: a cycle larger than a group, or files with no import
            cut += 1
            groups.extend(in_order(files, size))
            return
        for one in sorted(found, key=lambda one: min(members[node][0] for node in one)):
            divide(one)
    for one in sorted(networkx.connected_components(packed), key=lambda one: min(members[node][0] for node in one)):
        divide(one)
    # the files no import joins make groups of one: joined in the order of their paths, as the folders' leftovers are
    alone = [group[0] for group in groups if len(group) == 1]
    return [group for group in groups if len(group) > 1] + in_order(alone, size), cut, same


def told(found: tuple, edges, rank: dict) -> dict:
    from daodan.core import graph_algorithms
    groups, cut = [group for group in found[0] if group], found[1]
    of = {node: index for index, group in enumerate(groups) for node in group}
    crossing = [(source, target) for source, target in edges if of[source] != of[target]]
    border: dict = {}  # for each group, each neighbouring group's files on the border, with the crossing imports on each
    for source, target in crossing:
        for here, there in ((source, target), (target, source)):
            files = border.setdefault(of[here], {}).setdefault(of[there], {})
            files[there] = files.get(there, 0) + 1
    both: dict = {node: [] for node in of}
    for source, target in edges:
        both[source].append(target)
        both[target].append(source)
    covered = {"rank": 0, "personal": 0, "count": 0}
    for index, near in border.items():
        weights = {node: (1 / len(groups[index]) if of[node] == index else 0.0) for node in of}
        personal = graph_algorithms.pagerank(both, damping=DAMPING, tolerance=TOLERANCE, max_iterations=ITERATIONS,
                                             weights=weights)[0]
        for files in near.values():
            for way, order in (("rank", rank), ("personal", personal), ("count", files)):
                covered[way] += sum(files[file] for file in sorted(files, key=lambda file: (-order[file], file))[:NEAR])
    lines = [len(group) + sum(min(NEAR, len(files)) for files in border.get(index, {}).values())
             for index, group in enumerate(groups)]
    sizes = [len(group) for group in groups]
    return {"groups": len(groups), "largest": max(sizes), "median": statistics.median(sizes), "cut_in_order": cut,
            **({"cycles_same": found[2]} if len(found) > 2 else {}),
            "crossing": round(len(crossing) / len(edges), 3) if edges else 0.0,
            "largest_call_lines": max(lines), "median_call_lines": statistics.median(lines),
            "neighbours_largest": max((len(near) for near in border.values()), default=0),
            "near": {way: round(count / (2 * len(crossing)), 3) if crossing else None for way, count in covered.items()}}


def measured(case: str, work: Path, group: int = GROUP) -> dict:
    with closing(sqlite3.connect(f"file:{cases.analysed(case, work)}?mode=ro", uri=True)) as store:
        rank = dict(store.execute("SELECT node, score FROM sem_rank"))
        edges = [(source, target) for source, target in store.execute("SELECT source, target FROM sem_edges")
                 if source != target and source in rank and target in rank]
    return {"case": case, "files": len(rank), "imports": len(edges),
            "folders": told(folders(rank, group), edges, rank),
            "communities": told(communities(rank, edges, group), edges, rank)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--group", type=int, default=GROUP)
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    rows = []
    for name in asked.names or cases.CASES:
        try:
            rows.append(measured(name, asked.work.resolve(), asked.group))
        except Exception as error:  # noqa: BLE001 - one case that fails stops no other, and is said
            rows.append({"case": name, "failed": f"{type(error).__name__}: {error}"})
        print(json.dumps(rows[-1]), flush=True)
    if asked.out:
        asked.out.parent.mkdir(parents=True, exist_ok=True)
        asked.out.write_text(json.dumps({"group": asked.group, "near": NEAR, "cases": rows}, indent=1) + "\n", encoding="utf-8")
