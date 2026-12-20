# Split a graph too large for one call by communities over Daodan's cycles, with neighbours by personalised PageRank

- **Status:** Accepted
- **Date:** 2026-12-04

## Context

A file graph too large for one model call must be cut into groups that cut few imports, each group shown with a few
files of the groups next to it. Measured without a model on the import graphs (`sem_edges`) of the 13 corpus cases,
in groups of 60, 240 and 600 files, with three files shown per neighbouring group.

## Decision

- **Groups.** The import cycles become one node each, then Louvain communities (`networkx`, seed 0) are split again
  until each fits a group. Rule, written after two of the thirteen cases: communities replace folders if they cut
  fewer imports in at least two thirds of the cases that have imports. Result: fewer in 9 of 10 at 60 files, equal in
  one.
- **Cycles from Daodan's own algorithm.** The cycles come from `graph_algorithms.strongly_connected_components`
  (Tarjan), numbered in path order so the result does not depend on who finds them, not from `networkx`. They are the
  same cycles in every case and cut; the Louvain groups shift by up to three points with the numbering of the nodes
  alone, so the literal rule (the same groups) did not hold, and Daodan's cycles stay.
- **Neighbours by personalised PageRank.** The three files shown per neighbouring group are ranked by PageRank
  restarting from the group's files (`graph_algorithms.pagerank` with `weights`), not by the global rank (`sem_rank`).
  Rule: it replaces the global rank if it covers more of the cut imports in most cases. Result: more in every case
  at every size (8 of 8, 5 of 5, 3 of 3), one or two points under the ceiling on average.

## Alternatives considered

- Folders as groups: they need no dependency, but cut more imports.
- `networkx.condensation` for the cycles: the same cycles from a second implementation of the algorithm ([Give each graph algorithm one named implementation](2026-12-11-give-each-graph-algorithm-one-named-implementation.md)).
- The global rank for neighbours: covers fewer cut imports.

## Consequences

- No product code splits a graph yet: the split lives in `benchmarks/box-context/split_graph.py` and `networkx` stays in
  the benchmark. `dependency_graph.pagerank_and_cycles` accepts a `personalization`, which no caller in `daodan/`
  passes. The split is meant for the context of flows on the call graph, to be measured on Modal with the analyzers
  in the container first.
- Cases with no imports in the snapshot (Clojure, Go, Zig) split by path only.
- Communities here only cut context into call-sized groups; modules remain what the build declares ([Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)).

## Evidence

- [`benchmarks/box-context/graph-split.md`](../../benchmarks/box-context/graph-split.md)
- [Architecture](../architecture/README.md), «Graph algorithms»

## Related

- [Give each graph algorithm one named implementation](2026-12-11-give-each-graph-algorithm-one-named-implementation.md)
- [Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)
- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
