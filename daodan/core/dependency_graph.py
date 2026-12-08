"""Static import diagnostics over caller-supplied, already confined file graphs.

Edges point from an importer to its dependencies. Centrality is a reading aid,
and reverse reachability is not a claim that a change propagates at runtime.
This module reads no source files and changes no incremental-update decision.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
import math

from daodan.core import graph_algorithms


__all__ = ["pagerank_and_cycles", "bfs_importers"]


def _normalise_graph(graph: dict[str, list[str]]) -> dict[str, list[str]]:
    """Copy, validate and order edges; targets without rows are dangling nodes."""
    if not isinstance(graph, dict):
        raise ValueError("graph must be a dictionary of string nodes and adjacency lists")
    adjacency: dict[str, list[str]] = {}
    targets: set[str] = set()
    for node, neighbors in graph.items():
        if not isinstance(node, str):
            raise ValueError("graph nodes must be strings")
        if not isinstance(neighbors, (list, tuple, set, frozenset)):
            raise ValueError("graph adjacency must be a collection of string nodes")
        if any(not isinstance(target, str) for target in neighbors):
            raise ValueError("graph targets must be strings")
        adjacency[node] = sorted(set(neighbors))
        targets.update(adjacency[node])
    for target in targets:
        adjacency.setdefault(target, [])
    return {node: adjacency[node] for node in sorted(adjacency)}


def _import_cycles(graph: dict[str, list[str]]) -> list[list[str]]:
    """Import cycles: the strongly connected components with more than one file, or a self-import."""
    return sorted(component for component in graph_algorithms.strongly_connected_components(graph, graph.__getitem__)
                  if len(component) > 1 or component[0] in graph[component[0]])


def pagerank_and_cycles(
    graph: dict[str, list[str]],
    *,
    damping: float = 0.85,
    tolerance: float = 1e-10,
    max_iterations: int = 100,
    personalization: Mapping[str, float] | Iterable[str] | None = None,
) -> dict:
    """Return cycles and PageRank (Brin & Page 1998) on importer-to-dependency edges.

    Both are computed by `graph_algorithms`.

    Rank uses uniform teleportation by default, or seed-weighted teleportation
    (Personalized PageRank) when ``personalization`` is supplied, and
    redistributes dangling-node mass with the same distribution.
    ``tolerance`` bounds the L1 change of the complete probability vector.
    The final iterate is returned even when the iteration limit is reached,
    with explicit convergence metadata. No rank threshold classifies a file.
    """
    if (isinstance(damping, bool) or not isinstance(damping, (int, float))
            or not math.isfinite(damping) or not 0 < damping < 1):
        raise ValueError("damping must be finite and strictly between zero and one")
    if (isinstance(tolerance, bool) or not isinstance(tolerance, (int, float))
            or not math.isfinite(tolerance) or tolerance <= 0):
        raise ValueError("tolerance must be finite and positive")
    if isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or max_iterations < 1:
        raise ValueError("max_iterations must be a positive integer")

    adjacency = _normalise_graph(graph)
    nodes = list(adjacency)
    weights: dict[str, float] | None = None
    if personalization is not None:
        if isinstance(personalization, Mapping):
            for key, val in personalization.items():
                if not isinstance(key, str):
                    raise ValueError("personalization keys must be string nodes")
                if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val < 0:
                    raise ValueError("personalization weights must be finite non-negative numbers")
            raw = {n: float(personalization.get(n, 0.0)) for n in nodes}
        else:
            if isinstance(personalization, (str, bytes)) or not isinstance(personalization, Iterable):
                raise ValueError("personalization must be a mapping or iterable of string nodes")
            seed_list = list(personalization)
            if any(not isinstance(item, str) for item in seed_list):
                raise ValueError("personalization nodes must be strings")
            seeds = set(seed_list)
            raw = {n: 1.0 if n in seeds else 0.0 for n in nodes}
        if nodes:
            total_w = math.fsum(v for v in raw.values() if v > 0)
            if total_w > 0:
                weights = {n: (raw[n] / total_w if raw[n] > 0 else 0.0) for n in nodes}
    ranks, converged, iterations = graph_algorithms.pagerank(
        adjacency, damping=damping, tolerance=tolerance, max_iterations=max_iterations, weights=weights)
    return {
        "nodes": nodes,
        "edges": [[node, target] for node, targets in adjacency.items() for target in targets],
        "import_cycles": _import_cycles(adjacency),
        "pagerank": ranks,
        "pagerank_converged": converged,
        "pagerank_iterations": iterations,
        "pagerank_damping": damping,
        "pagerank_tolerance": tolerance,
        "pagerank_max_iterations": max_iterations,
    }


def bfs_importers(index: dict[str, list[str]], seeds: Iterable[str]) -> list[dict]:
    """Return reachable importers by shortest depth, then file name.

    Multi-source breadth-first search (`graph_algorithms.breadth_first_search`).

    ``index`` points from a dependency to its direct importers. Every result
    gives the selected ``seed`` and immediate predecessor ``via``, so a witness
    can be reconstructed without storing every path prefix on deep chains.
    Sorted seeds and neighbors choose a deterministic shortest witness; every
    seed is excluded from the output even when reachable from another seed.
    Unknown targets have no fabricated edges. The caller owns removed-file and
    perimeter semantics.
    """
    adjacency = _normalise_graph(index)
    if isinstance(seeds, (str, bytes)):
        raise ValueError("seeds must be an iterable of string nodes")
    try:
        roots = list(seeds)
    except TypeError as exc:
        raise ValueError("seeds must be an iterable of string nodes") from exc
    if any(not isinstance(node, str) for node in roots):
        raise ValueError("seeds must contain string nodes")
    roots = sorted(set(roots))
    found = graph_algorithms.breadth_first_search(roots, lambda node: adjacency.get(node, ()))
    origin: dict[str, str] = {}
    for node, (_depth, parent) in found.items():
        origin[node] = node if parent is None else origin[parent]
    depth = {node: found[node][0] for node in found}
    parent = {node: found[node][1] for node in found}

    return [
        {"file": node, "depth": depth[node], "via": parent[node], "seed": origin[node]}
        for node in sorted((node for node in parent if depth[node]), key=lambda item: (depth[item], item))
    ]
