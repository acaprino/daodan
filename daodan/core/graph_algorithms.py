"""The graph algorithms of Daodan, each under its own name, on the standard library.

One implementation per algorithm, for graphs held in memory. Nodes are any hashable
values and `successors(node)` returns the nodes an edge leads to; the caller decides
which edges count, and sorts them when the order of discovery must be deterministic.

Ready libraries evaluated: NetworkX and rustworkx provide all four. They are not used
because these functions are about a hundred lines with no dependency, and the two
searches that would gain most from a library decide edge by edge (a barrier, an
effect, a gap: `flows._bfs_trace`, `flow_paths._bfs_steps`), which neither library's
search expresses. `store_graph_metrics.py` runs PageRank and the cycles on SQLite
tables instead, so that memory stays bounded on a graph of any size.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Callable, Hashable, Iterable, Mapping
import math

__all__ = ["breadth_first_search", "pagerank", "reachable", "strongly_connected_components"]


def reachable(starts: Iterable[Hashable], successors: Callable[[Hashable], Iterable[Hashable]]) -> set:
    """Every node that a path leads to from `starts`, the starts included: graph search.

    The order of the visit is not part of the answer, so none is promised.
    """
    reached = set(starts)
    pending = list(reached)
    while pending:
        for target in successors(pending.pop()):
            if target not in reached:
                reached.add(target)
                pending.append(target)
    return reached


def breadth_first_search(starts: Iterable[Hashable], successors: Callable[[Hashable], Iterable[Hashable]],
                         *, limit: int | None = None) -> dict:
    """Breadth-first search (BFS, Moore 1959) from several starts at once.

    Returns `{node: (depth, parent)}` in the order of discovery: `depth` is the length
    of a shortest path from a start and `parent` the node it was reached through
    (`None` for a start), so a parent always comes before its children. A node at
    depth `limit` is returned and not expanded.
    """
    found = {node: (0, None) for node in starts}
    pending = deque(found)
    while pending:
        node = pending.popleft()
        depth = found[node][0]
        if depth == limit:
            continue
        for target in successors(node):
            if target not in found:
                found[target] = (depth + 1, node)
                pending.append(target)
    return found


def strongly_connected_components(nodes: Iterable[Hashable],
                                  successors: Callable[[Hashable], Iterable[Hashable]]) -> list[list]:
    """Strongly connected components by Tarjan's algorithm (Tarjan 1972), without recursion.

    Only edges between `nodes` count. Each component is sorted. The list is in the order
    the algorithm closes them, a reverse topological order: a component comes after every
    component it leads to. Roots and edges are taken in sorted order, so the answer does
    not depend on the order of the input.
    """
    inside = set(nodes)
    index: dict = {}
    lowlink: dict = {}
    stack: list = []
    on_stack: set = set()
    components: list[list] = []
    for root in sorted(inside):
        if root in index:
            continue
        work = [(root, iter(sorted(item for item in successors(root) if item in inside)))]
        index[root] = lowlink[root] = len(index)
        stack.append(root)
        on_stack.add(root)
        while work:
            node, children = work[-1]
            for child in children:
                if child not in index:
                    index[child] = lowlink[child] = len(index)
                    stack.append(child)
                    on_stack.add(child)
                    work.append((child, iter(sorted(item for item in successors(child) if item in inside))))
                    break
                if child in on_stack:
                    lowlink[node] = min(lowlink[node], index[child])
            else:
                work.pop()
                if work:
                    parent = work[-1][0]
                    lowlink[parent] = min(lowlink[parent], lowlink[node])
                if lowlink[node] == index[node]:
                    component = []
                    while True:
                        item = stack.pop()
                        on_stack.remove(item)
                        component.append(item)
                        if item == node:
                            break
                    components.append(sorted(component))
    return components


def pagerank(adjacency: Mapping[Hashable, list], *, damping: float, tolerance: float, max_iterations: int,
             weights: Mapping[Hashable, float] | None = None) -> tuple[dict, bool, int]:
    """PageRank (Brin & Page 1998) by power iteration; Personalized PageRank with `weights`.

    `adjacency` has a row for every node, with the nodes its edges lead to. A step
    follows an edge with probability `damping` and otherwise restarts, uniformly or,
    with `weights` (a distribution over the nodes), on the weighted nodes; the rank
    of a node without edges is redistributed the same way. The iteration stops when
    the L1 change of the ranks is at most `tolerance`, or after `max_iterations`.
    Returns the ranks, whether they converged, and the iterations run.
    """
    nodes = list(adjacency)
    ranks = dict(weights) if weights is not None else {node: 1 / len(nodes) for node in nodes}
    converged = not nodes
    iterations = 0
    if nodes:
        for iterations in range(1, max_iterations + 1):
            dangling = math.fsum(ranks[node] for node in nodes if not adjacency[node])
            if weights is None:
                base = (1 - damping + damping * dangling) / len(nodes)
                updated = {node: base for node in nodes}
            else:
                scale = 1 - damping + damping * dangling
                updated = {node: scale * weights[node] for node in nodes}
            for node, targets in adjacency.items():
                if targets:
                    contribution = damping * ranks[node] / len(targets)
                    for target in targets:
                        updated[target] += contribution
            difference = math.fsum(abs(updated[node] - ranks[node]) for node in nodes)
            ranks = updated
            if difference <= tolerance:
                converged = True
                break
    return ranks, converged, iterations
