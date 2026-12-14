# Give each graph algorithm one named implementation

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded, the sources state no decision date)

## Context

Many modules traverse or rank a graph: reachability from an entry point, the files that import a changed file,
import cycles, reading order. Each module that writes its own copy of a search can drift from the others, and an
unnamed loop hides which classic algorithm it is and what it guarantees.

## Decision

- Every traversal and metric of a graph is a classic algorithm, named beside its code.
- The algorithms several modules need live once in `daodan/core/graph_algorithms.py`, on NetworkX where it has
  the algorithm whole. These include `reachable` and `breadth_first_search` (multi-source, with depth, parent
  and optional limit or goal, on `nx.generic_bfs_edges`), `strongly_connected_components` (Tarjan),
  `lexicographical_topological_sort`, `condensation_reachability` and `disjoint_paths_checker`
  (dominators and node-disjoint paths, also available as `disjoint_step_paths` for one query). `pagerank` stays on
  the standard library: `nx.pagerank` needs SciPy and raises when the iterations run out, where the callers need
  the last iterate and whether it converged.
- A variant stays beside its data only for a named reason, with the algorithm's name in its comment, and is listed in
  `docs/architecture/algorithms.md` («Graph algorithms», «Kept beside their data, with the reason»): for example PageRank
  and cycles on SQLite tables so memory stays bounded (`store_graph_metrics`), or a breadth-first search that judges
  each edge (`flows._bfs_trace`, `flow_paths._bfs_steps`).
- The same holds for syntax trees: the one walk is `descendants` in `daodan/core/languages/_treesitter.py`, and a
  pick by type is `nodes_of_types`
  ([tree-sitter query ADR](2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md)); both are listed in
  «Syntax tree walks».

## Alternatives considered

- Writing them on the standard library (until 2026-12-14): four functions in about a hundred lines, but the hidden-node
  projection then needed dominators, condensation and disjoint paths too, and a maintained library has them tested.
  NetworkX is BSD-3-Clause, pure Python and depends on nothing. rustworkx was not taken: no node-disjoint paths or
  flow, and it brings NumPy into every runtime, the portable Windows one included.
- The searches that decide edge by edge (a barrier, an effect, a gap) stay beside their data: neither library's
  search expresses them.
- tree-sitter's `TreeCursor` for the walk: measured on 160,000 nodes, same order, 0.022 s against 0.029 s; not used,
  because it has no walk limited to named children or pruned at a node without the same bookkeeping.

## Consequences

- A new traversal either calls `graph_algorithms` or adds its row, with the reason, to the
  [algorithm catalogue](../architecture/algorithms.md#graph-algorithms).
- Keep NetworkX for the shared algorithms. The complete projection change preserved the supporting
  edges for all 1,153 pairs across 48 reference views. The extra time per view was 0.27 ms at the
  median and 1.73 ms at most. Neither time nor peak Python allocations reached the threshold for
  further work. The comparison includes changes to evidence ordering and cycle checks, so it
  cannot isolate the cost of the library.
- The SQLite PageRank is checked by a test against the in-memory one
  (`tests/test_codebase_map_storage_queries.py`, `test_disk_graph_metrics_match_cycles_and_pagerank`).

## Evidence

- [Graph algorithms](../architecture/README.md#graph-algorithms) and
  [Syntax tree walks](../architecture/README.md#syntax-tree-walks)
- [`graph_algorithms.py`](../../daodan/core/graph_algorithms.py) module docstring (libraries evaluated)
- [`tests/test_graph_algorithms.py`](../../tests/test_graph_algorithms.py)
- [Paired projection benchmark and decision thresholds](../../benchmarks/codebase-explorer/README.md#paired-projection-benchmark)

## Related

- [Pick syntax nodes by type with a tree-sitter query](2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md)
- [Project simple paths by hidden component](2026-12-13-project-simple-paths-by-hidden-component.md)
