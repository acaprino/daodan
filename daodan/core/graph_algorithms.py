"""The graph algorithms of Daodan, each under its own name, backed by NetworkX (`networkx`).

One entry point per algorithm for graphs held in memory. Nodes are any hashable values
and `successors(node)` returns the nodes an edge leads to; the caller decides which edges
count, and sorts them when the order of discovery must be deterministic.

Ready libraries evaluated:
- `networkx` (BSD-3-Clause, pure Python, zero transitive dependencies): used here for BFS
  (`generic_bfs_edges`), Tarjan SCC (`strongly_connected_components`), condensation DAG and
  topological ordering (`condensation`, `topological_sort`, `lexicographical_topological_sort`; NetworkX counts
  what one node reaches, `descendants`, or builds the whole closure as a graph, `transitive_closure_dag`, never
  what every node reaches or its count at once: `closure` and `reach_counts` below),
  and Menger's split-vertex node-disjoint paths (`node_disjoint_paths`, `shortest_path`),
  and Dijkstra's least cost from several starts (`multi_source_dijkstra_path_length`), which with
  costs 0 and 1 gives the totals of a 0-1 BFS (NetworkX has no deque form of its own).
- `rustworkx` (Apache-2.0): evaluated and not chosen because it lacks `max_flow` and
  `node_disjoint_paths` (which cyclic simple-path projection requires) and pulls `numpy`
  into every lightweight check and portable runtime.
- `pagerank` below stays on `math.fsum` power iteration (24 lines) because `networkx.pagerank`
  requires `scipy` and raises `PowerIterationFailedConvergence` when `max_iter` is reached
  instead of returning `(ranks, False, max_iterations)` with the total-vector L1 tolerance
  verified against `store_graph_metrics.py`'s SQLite PageRank.
"""
from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Mapping
import functools
import math
import operator
import sys

import networkx as nx

__all__ = [
    "breadth_first_search",
    "closure",
    "condensation_reachability",
    "disjoint_paths_checker",
    "disjoint_step_paths",
    "least_cost",
    "lexicographical_topological_sort",
    "pagerank",
    "reach_counts",
    "reachable",
    "strongly_connected_components",
]


class _LazyDiGraph(nx.DiGraph):
    """Sentinel `nx.DiGraph` for `nx.generic_bfs_edges` over callback-defined graphs of unknown size."""

    def __len__(self) -> int:
        return sys.maxsize


_LAZY_GRAPH = _LazyDiGraph()
_NO_GOAL = object()


def _sort_nodes(items: Iterable[Hashable]) -> list:
    """Deterministic ordering over homogeneous or heterogeneous hashable nodes."""
    listed = list(items)
    try:
        return sorted(listed)
    except TypeError:
        return sorted(listed, key=lambda item: (type(item).__qualname__, repr(item)))


def breadth_first_search(
    starts: Iterable[Hashable],
    successors: Callable[[Hashable], Iterable[Hashable]],
    *,
    limit: int | None = None,
    goal: Hashable = _NO_GOAL,
) -> dict:
    """Breadth-first search (BFS, Moore 1959) from several starts at once via `nx.generic_bfs_edges`.

    Returns `{node: (depth, parent)}` in the order of discovery: `depth` is the length
    of a shortest path from a start and `parent` the node it was reached through
    (`None` for a start), so a parent always comes before its children. A node at
    depth `limit` is returned and not expanded. Stop at discovery of `goal` when supplied.
    """
    found = dict.fromkeys(starts, (0, None))
    if not found or limit == 0 or goal in found:
        return found

    # NetworkX requests the iterator at discovery, one level before expanding the node.
    def deferred(node: Hashable):
        yield from successors(node)

    neighbors = successors if limit is None and goal is _NO_GOAL else deferred
    root = next(iter(found))
    if len(found) > 1:
        root = object()
        sources = tuple(found)
        neighbors = lambda node: iter(sources) if node is root else deferred(node)
        if limit is not None:
            limit += 1
    for parent, target in nx.generic_bfs_edges(_LAZY_GRAPH, root, neighbors=neighbors, depth_limit=limit):
        if target in found:
            continue
        found[target] = (found[parent][0] + 1, parent)
        if target == goal:
            break
    return found


def reachable(starts: Iterable[Hashable], successors: Callable[[Hashable], Iterable[Hashable]]) -> set:
    """Every node that a path leads to from `starts`, the starts included (`breadth_first_search`)."""
    return set(breadth_first_search(starts, successors))


def _closure(condensed: nx.DiGraph, seed: Callable[[int], object], *, backward: bool = False) -> dict:
    """The transitive closure over a condensation (Purdom 1970): each component's value is its `seed` united (`|`)
    with its successors' values, in reverse topological order (`nx.topological_sort`), or with its predecessors' in
    topological order where `backward`, so that each is final before a component that reaches it reads it. `seed` is
    asked for each component in that order; a value is a set, or an integer of bits."""
    order = list(nx.topological_sort(condensed))
    closure: dict = {}
    for component in order if backward else reversed(order):
        value = seed(component)
        for other in condensed.predecessors(component) if backward else condensed.successors(component):
            value |= closure[other]
        closure[component] = value
    return closure


def closure(nodes: Iterable[Hashable], successors: Callable[[Hashable], Iterable[Hashable]],
            seed: Callable[[Hashable], object], *, backward: bool = False) -> dict:
    """Each of `nodes` with its `seed` united (`|`) with the seeds of every node it reaches, or of every node that
    reaches it where `backward`: the transitive closure over the condensation (`_closure` on `nx.condensation`), each
    component seeded with its members'. A seed is a bool, an integer of bits or a set of its own, which the union may
    change. Only edges between `nodes` count."""
    inside = set(nodes)
    graph = nx.DiGraph()
    graph.add_nodes_from(inside)
    graph.add_edges_from((node, target) for node in inside for target in successors(node) if target in inside)
    condensed = nx.condensation(graph)
    found = _closure(condensed, lambda component: functools.reduce(
        operator.or_, map(seed, condensed.nodes[component]["members"])), backward=backward)
    mapping = condensed.graph["mapping"]
    return {node: found[mapping[node]] for node in inside}


def reach_counts(nodes: Iterable[Hashable], successors: Callable[[Hashable], Iterable[Hashable]]) -> dict:
    """How many of `nodes` each one reaches, itself included (the size of `reachable` from it), for all at once: the
    transitive closure over the condensation (`_closure` on `nx.condensation`). A closure is kept as the bits of an
    integer, the members of a component on the bits after those of the components it reaches, so that a union is one
    `|` and memory stays one bit per pair of nodes, where `reachable` from each node would walk the shared part of the
    graph again. Only edges between `nodes` count."""
    inside = set(nodes)
    graph = nx.DiGraph()
    graph.add_nodes_from(inside)
    graph.add_edges_from((node, target) for node in inside for target in successors(node) if target in inside)
    condensed = nx.condensation(graph)
    start = 0

    def members(component: int) -> int:  # the next bits, in the order `_closure` asks
        nonlocal start
        size = len(condensed.nodes[component]["members"])
        start += size
        return ((1 << size) - 1) << (start - size)

    closure = _closure(condensed, members)
    mapping = condensed.graph["mapping"]
    return {node: closure[mapping[node]].bit_count() for node in inside}


def least_cost(starts: Iterable[Hashable], edges: Iterable[tuple[Hashable, Hashable, int]]) -> dict:
    """Least total cost from any of `starts` (Dijkstra 1959, `nx.multi_source_dijkstra_path_length`).

    `edges` are `(source, target, cost)` with a cost of 0 or more; between two nodes the cheapest counts.
    With costs 0 and 1 the totals are those of a 0-1 BFS. Returns `{node: total}` for every node a path
    reaches, the starts at 0, in increasing total; edges are added in sorted order so ties do not depend
    on the order of the input.
    """
    graph = nx.DiGraph()
    sources = _sort_nodes(set(starts))
    graph.add_nodes_from(sources)
    cheapest: dict = {}
    for source, target, cost in edges:
        if cost < cheapest.get((source, target), cost + 1):
            cheapest[source, target] = cost
    for (source, target), cost in sorted(cheapest.items(), key=lambda item: (_sort_key(item[0][0]), _sort_key(item[0][1]))):
        graph.add_edge(source, target, cost=cost)
    if not sources:
        return {}
    return dict(nx.multi_source_dijkstra_path_length(graph, sources, weight="cost"))


def strongly_connected_components(
    nodes: Iterable[Hashable],
    successors: Callable[[Hashable], Iterable[Hashable]],
) -> list[list]:
    """Strongly connected components by Tarjan's algorithm (`nx.strongly_connected_components`).

    Only edges between `nodes` count. Each component is sorted. The list is in reverse
    topological order: a component comes after every component it leads to. Roots and
    edges are added in sorted order so the answer is independent of input order.
    """
    inside = set(nodes)
    if not inside:
        return []
    ordered = _sort_nodes(inside)
    graph = nx.DiGraph()
    graph.add_nodes_from(ordered)
    graph.add_edges_from((node, target) for node in ordered
                         for target in _sort_nodes({item for item in successors(node) if item in inside}))
    return [_sort_nodes(component) for component in nx.strongly_connected_components(graph)]


def lexicographical_topological_sort(
    nodes: Iterable[Hashable],
    successors: Callable[[Hashable], Iterable[Hashable]],
    *,
    key: Callable | None = None,
) -> list:
    """Topological ordering of a DAG with deterministic tie-breaking (`nx.lexicographical_topological_sort`)."""
    inside = set(nodes)
    graph = nx.DiGraph()
    graph.add_nodes_from(_sort_nodes(inside))
    for node in list(graph.nodes):
        for target in successors(node):
            if target in inside and target != node:
                graph.add_edge(node, target)
    return list(nx.lexicographical_topological_sort(graph, key=key))


def condensation_reachability(
    hidden_nodes: Iterable[Hashable],
    hidden_edges: Iterable[tuple[Hashable, Hashable]],
    incoming_visible: Mapping[Hashable, set],
    outgoing_visible: Mapping[Hashable, set],
) -> tuple[dict[Hashable, set], dict[Hashable, set]]:
    """Multi-hop visible ancestors and descendants for every hidden node: the transitive closure over the condensation
    (`_closure` on `nx.condensation`), backward for the ancestors."""
    graph = nx.DiGraph()
    graph.add_nodes_from(hidden_nodes)
    graph.add_edges_from((u, v) for u, v in hidden_edges if u != v)
    if len(graph) == 0:
        return {}, {}
    condensed = nx.condensation(graph)

    def visible(ends: Mapping[Hashable, set]) -> Callable[[int], set]:
        return lambda component: set().union(*(ends.get(member, ()) for member in condensed.nodes[component]["members"]))

    scc_in = _closure(condensed, visible(incoming_visible), backward=True)
    scc_out = _closure(condensed, visible(outgoing_visible))
    mapping = condensed.graph["mapping"]
    vis_in = {node: scc_in[mapping[node]] for node in graph.nodes}
    vis_out = {node: scc_out[mapping[node]] for node in graph.nodes}
    return vis_in, vis_out


def disjoint_step_paths(
    edges: Iterable[tuple[Hashable, Hashable]],
    start: Hashable,
    prev: Hashable,
    target: Hashable,
    end: Hashable,
) -> tuple[bool, tuple[list, list] | None]:
    """One question of `disjoint_paths_checker`: the same answer for a graph asked once."""
    return disjoint_paths_checker(edges, start, end)(prev, target)


def disjoint_paths_checker(
    edges: Iterable[tuple[Hashable, Hashable]],
    start: Hashable,
    end: Hashable,
) -> Callable[[Hashable, Hashable], tuple[bool, tuple[list, list] | None]]:
    """Menger vertex-disjointness test and witness via `nx.immediate_dominators` and `nx.node_disjoint_paths`.

    The answer to `check(prev, target)`: whether two vertex-disjoint directed paths exist in `edges`,
    `start ~> prev` and `target ~> end`. `(False, None)` when impossible, `(True, (left, right))` when
    Menger's 2-flow pairs the ends as asked, `(True, None)` when the only disjoint pair found is crossed
    (`start ~> end`, `target ~> prev`), which leaves the question open (NP-complete in general).
    Before the flow, a vertex that dominates `prev` from `start` (Lengauer-Tarjan; Cooper, Harvey &
    Kennedy in NetworkX) and dominates `end` from `target` lies on both halves: no pair exists.
    The graph and the two dominator trees are built once, for all the questions on one graph.
    """
    full = nx.DiGraph()
    full.add_nodes_from((start, end))
    full.add_edges_from(sorted({(u, v) for u, v in edges if u != v},
                               key=lambda pair: (_sort_key(pair[0]), _sort_key(pair[1]))))
    reverse = full.reverse(copy=False)
    from_start = nx.immediate_dominators(full, start)
    to_end = nx.immediate_dominators(reverse, end)

    def check(prev: Hashable, target: Hashable) -> tuple[bool, tuple[list, list] | None]:
        if start == end or prev == target or start == target or prev == end:
            return False, None
        if prev not in from_start or target not in to_end:
            return False, None
        if start == prev and target == end:
            return True, ([start], [end])
        if start == prev:
            return _shortest(nx.restricted_view(full, [start], []), target, end, ([start], None))
        if target == end:
            return _shortest(nx.restricted_view(full, [end], []), start, prev, (None, [end]))
        if _chain(from_start, start, prev) & _chain(to_end, end, target):
            return False, None
        src_root, sink_root = object(), object()
        graph = nx.DiGraph(list(edge for edge in full.edges if edge[0] not in (prev, end) and edge[1] not in (start, target)))
        graph.add_edges_from(((src_root, start), (src_root, target), (prev, sink_root), (end, sink_root)))
        try:
            paths = [path[1:-1] for path in nx.node_disjoint_paths(graph, src_root, sink_root, cutoff=2)]
        except nx.NetworkXNoPath:
            return False, None
        if len(paths) < 2:
            return False, None
        first, second = paths
        if first[0] == start and first[-1] == prev:
            return True, (first, second)
        if second[0] == start and second[-1] == prev:
            return True, (second, first)
        return True, None

    return check


def _sort_key(node: Hashable) -> tuple:
    return (type(node).__qualname__, node) if isinstance(node, (str, int, float)) else (type(node).__qualname__, repr(node))


def _shortest(graph, source, sink, halves):
    """The shortest path in `graph` as the missing half of `halves`, or no pair."""
    if source not in graph or sink not in graph:
        return False, None
    try:
        path = nx.shortest_path(graph, source, sink)
    except nx.NetworkXNoPath:
        return False, None
    left, right = halves
    return True, (left or path, right or path)


def _chain(idom: dict, root: Hashable, node: Hashable) -> set:
    """Every vertex on all paths between `root` and `node`: the dominator chain of `nx.immediate_dominators`."""
    found = {node}
    while node != root:
        node = idom[node]
        found.add(node)
    return found


def pagerank(
    adjacency: Mapping[Hashable, list],
    *,
    damping: float,
    tolerance: float,
    max_iterations: int,
    weights: Mapping[Hashable, float] | None = None,
) -> tuple[dict, bool, int]:
    """PageRank (Brin & Page 1998) by power iteration; Personalized PageRank with `weights`.

    Kept on `math.fsum` instead of `nx.pagerank` (which requires `scipy` and raises on
    non-convergence) so the non-throwing `(ranks, converged, iterations)` contract and
    total-vector L1 norm match `store_graph_metrics.py`'s SQLite PageRank without SciPy.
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
