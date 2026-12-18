# Take modules from the build, and use PageRank only as a reading order

- **Status:** Accepted
- **Date:** 2026-12-09 (the graph-construction review that states it; the sources state no earlier decision date)

## Context

A repository graph can be grouped and ranked in many ways. The graph-construction review of 2026-12-09 found that:

- grouping dependencies alone does not recover a system's modules; recent gains come from extra signals (code text,
  folders, a model that refines the groups), on at most twelve systems with a reference architecture;
- community detection (Leiden, Louvain) has no measurement against a reference architecture;
- network centrality on the static graph does not predict defects across releases or projects, and on static coupling
  it finds key classes poorly;
- regression test selection by the module the build declares saves time comparable to selection by class.

## Decision

- The unit of the map is the module the build declares, as `find_modules` reads it from the build model. The map
  derives no groups from the dependency graph, and the product has no clustering or community-detection code;
  communities serve only to split a graph too large for one model call, measured in a benchmark ([Split a graph too large for one call by communities over Daodan's cycles, with neighbours by personalised PageRank](2026-12-04-split-a-large-graph-by-communities-over-daodans-cycles-with-neighbours-by-personalised-pagerank.md)).
- PageRank on import edges is a reading order of files, never a proof of runtime behavior
  (`dependency_graph.pagerank_and_cycles` on `graph_algorithms`; `store_graph_metrics.build_pagerank_and_cycles` on
  SQLite for large graphs, a variant kept beside its data and tested against `graph_algorithms.pagerank`). No rank
  threshold classifies a file.
- Daodan builds no importance or risk ranking from the static graph.

## Alternatives considered

- Modules from community detection presented as architecture: rejected; no measurement supports them, and at most
  they are a view.
- Architecture recovery that fuses dependencies, text and folders, or refines groups with a model: rejected; its gains
  are relative to tools that start inaccurate, and the build already declares the modules.
- An importance or risk ranking from network measures: rejected; it does not hold outside the project it was built on.

## Consequences

- A project whose build declares one module shows one module; finer structure comes from folders and the call graph,
  not from inferred groups.
- Any future grouping or ranking must be measured on several projects against a reference, with the decision rule
  written first.

## Evidence

- [`docs/research/graph-construction-literature.md`](../research/graph-construction-literature.md), «What it
  means for Daodan» (sources I3, A1, A2, R2, R3)
- [`docs/architecture/README.md`](../architecture/README.md), «Graph algorithms»
- [`daodan/core/dependency_graph.py`](../../daodan/core/dependency_graph.py) (`pagerank_and_cycles`)

## Related

- [Give each graph algorithm one named implementation](2026-12-11-give-each-graph-algorithm-one-named-implementation.md)
- [Split a graph too large for one call by communities over Daodan's cycles, with neighbours by personalised PageRank](2026-12-04-split-a-large-graph-by-communities-over-daodans-cycles-with-neighbours-by-personalised-pagerank.md)
- [Make each build unit a module, keep loose files in one virtual module, and classify modules on four orthogonal axes with a deterministic key](2026-12-12-make-each-build-unit-a-module-and-classify-modules-on-four-orthogonal-axes-with-a-deterministic-key.md)
