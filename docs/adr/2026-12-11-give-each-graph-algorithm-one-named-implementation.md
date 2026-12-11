# Give each graph algorithm one named implementation

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

Many modules traverse or rank a graph: reachability from an entry point, the files that import a changed file,
import cycles, reading order. Each module that writes its own copy of a search can drift from the others, and an
unnamed loop hides which classic algorithm it is and what it guarantees.

## Decision

- Every traversal and metric of a graph is a classic algorithm, named beside its code.
- The algorithms several modules need live once, on the standard library, in `daodan/core/graph_algorithms.py`:
  `reachable` (graph search), `breadth_first_search` (multi-source, with depth, parent and an optional limit),
  `strongly_connected_components` (Tarjan) and `pagerank` (power iteration; Personalized PageRank with `weights`).
- A variant stays beside its data only for a named reason, with the algorithm's name in its comment, and is listed in
  `docs/architecture/algorithms.md` («Graph algorithms», «Kept beside their data, with the reason»): for example PageRank
  and cycles on SQLite tables so memory stays bounded (`store_graph_metrics`), or a breadth-first search that judges
  each edge (`flows._bfs_trace`, `flow_paths._bfs_steps`).
- The same holds for syntax trees: the one walk is `descendants` in `daodan/core/languages/_treesitter.py`, and a
  pick by type is `nodes_of_types`
  ([tree-sitter query ADR](2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md)); both are listed in
  «Syntax tree walks».

## Alternatives considered

- NetworkX or rustworkx: not used; the four functions are about a hundred lines with no dependency, and the searches
  that would gain most decide edge by edge (a barrier, an effect, a gap), which neither library's search expresses.
- tree-sitter's `TreeCursor` for the walk: measured on 160,000 nodes, same order, 0.022 s against 0.029 s; not used,
  because it has no walk limited to named children or pruned at a node without the same bookkeeping.

## Consequences

- A new traversal either calls `graph_algorithms` or adds its row, with the reason, to the list in
  `docs/architecture/README.md`.
- The SQLite PageRank is checked by a test against the in-memory one
  (`tests/test_codebase_map_storage_queries.py`, `test_disk_graph_metrics_match_cycles_and_pagerank`).

## Evidence

- [Graph algorithms](../architecture/README.md#graph-algorithms) and
  [Syntax tree walks](../architecture/README.md#syntax-tree-walks)
- [`graph_algorithms.py`](../../daodan/core/graph_algorithms.py) module docstring (libraries evaluated)
- [`tests/test_graph_algorithms.py`](../../tests/test_graph_algorithms.py)

## Related

- [Pick syntax nodes by type with a tree-sitter query](2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md)
