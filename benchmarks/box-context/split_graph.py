"""A graph too large for one call, divided into groups a call can hold: by folders, or by communities.

    python benchmarks/box-context/split_graph.py <work> [--group N] [--out results/split.json] [case ...]

The graph is the one the snapshot holds with no analyzer run: its files and the imports among them (`sem_edges`), with
the rank Daodan already gives each file (`sem_rank`). A group holds at most `--group` files. Two ways divide it:

- `folders`: the deepest folders whose files fit a group; the files of a larger folder, in the order of their paths;
- `communities`: the cycles as one node (`networkx.condensation`), then Louvain's communities
  (`networkx.community.louvain_communities`, seeded), a community larger than a group divided again; one that Louvain
  leaves whole is cut in the order of its paths (`cut`, counted).

For each way: the groups, the largest, the share of imports that cross two groups (what a call on one group does not
see), and the lines a call reads when each neighbouring group is shown by its `NEAR` highest-ranked files on the
border. networkx is the benchmark's only: Daodan does not depend on it.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import statistics
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402

GROUP = 60  # the files of a group where `--group` gives none: a line a file, 100 characters a line, 6,000 a call
NEAR = 3  # the files that stand for a neighbouring group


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


def communities(nodes, edges, size: int) -> tuple[list[list[str]], int]:
    import networkx
    graph = networkx.DiGraph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from(edges)
    packed = networkx.condensation(graph)
    members = {node: sorted(data["members"]) for node, data in packed.nodes(data=True)}
    groups, cut = [], 0

    def divide(part) -> None:
        nonlocal cut
        files = [file for node in part for file in members[node]]
        if len(files) <= size:
            groups.append(sorted(files))
            return
        found = networkx.community.louvain_communities(packed.subgraph(part).to_undirected(), seed=0)
        if len(found) == 1:  # Louvain leaves it whole: a cycle larger than a group, or files with no import
            cut += 1
            groups.extend(in_order(files, size))
            return
        for one in sorted(found, key=lambda one: min(members[node][0] for node in one)):
            divide(one)
    for one in sorted(networkx.weakly_connected_components(packed), key=lambda one: min(members[node][0] for node in one)):
        divide(one)
    # the files no import joins make groups of one: joined in the order of their paths, as the folders' leftovers are
    alone = [group[0] for group in groups if len(group) == 1]
    return [group for group in groups if len(group) > 1] + in_order(alone, size), cut


def told(found: tuple, edges) -> dict:
    groups, cut = [group for group in found[0] if group], found[1]
    of = {node: index for index, group in enumerate(groups) for node in group}
    crossing = [(source, target) for source, target in edges if of[source] != of[target]]
    border: dict = {}  # for each group, each neighbouring group's files on the border
    for source, target in crossing:
        border.setdefault(of[source], {}).setdefault(of[target], set()).add(target)
        border.setdefault(of[target], {}).setdefault(of[source], set()).add(source)
    lines = [len(group) + sum(min(NEAR, len(files)) for files in border.get(index, {}).values())
             for index, group in enumerate(groups)]
    sizes = [len(group) for group in groups]
    return {"groups": len(groups), "largest": max(sizes), "median": statistics.median(sizes), "cut_in_order": cut,
            "crossing": round(len(crossing) / len(edges), 3) if edges else 0.0,
            "largest_call_lines": max(lines), "median_call_lines": statistics.median(lines),
            "neighbours_largest": max((len(near) for near in border.values()), default=0)}


def measured(case: str, work: Path, group: int = GROUP) -> dict:
    store = sqlite3.connect(f"file:{cases.analysed(case, work)}?mode=ro", uri=True)
    rank = dict(store.execute("SELECT node, score FROM sem_rank"))
    edges = [(source, target) for source, target in store.execute("SELECT source, target FROM sem_edges")
             if source != target and source in rank and target in rank]
    return {"case": case, "files": len(rank), "imports": len(edges),
            "folders": told(folders(rank, group), edges), "communities": told(communities(rank, edges, group), edges)}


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
        asked.out.write_text(json.dumps({"group": asked.group, "near": NEAR, "cases": rows}, indent=1) + "\n", encoding="utf-8")
