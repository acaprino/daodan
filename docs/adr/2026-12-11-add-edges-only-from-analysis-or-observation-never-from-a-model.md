# Add edges only from analysis or observation, never from a model

- **Status:** Accepted, partially superseded by [Mark each edge with its generators and keep it no more certain than its nodes](2026-12-12-mark-each-edge-with-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The graph is trusted only as far as each edge can be traced to a proof: an analyzer's resolution, a declaration, a
shared key, a recorded call. Research on repository graphs for language models shows that a model can select and
explain evidence, and propose specifications for an analyzer, but that a better answer from a model does not prove a
path exists, and that a query cannot recover a chain the graph does not hold. Research on graph construction shows that
absence from a trace says nothing: even an extended test base covers 12% to 81% of the methods.

## Decision

- A model never writes an edge. It may write rules that the deterministic link code applies (`flow-rules.json`,
  checked by `flows.load_rules` and `validate_rules`), labels, names and descriptions; each of these is checked before
  it is stored, and none becomes a proven fact by itself.
- Every edge carries its origin: `diretto` (a call the analyzer resolved), `dedotto` (a join on a shared key or a rule),
  `dichiarato` (a use the build or the configuration declares), `osservato` (a call or request a run recorded).
- An observed edge adds and never removes a static one. Where a run's edge contradicts a proven edge at the same call,
  both are kept and `assemble_graph` reports `observed-conflict`; an observed request that matches a proven link stays
  one edge with both grades (`flows._join_observed_routes`).
- An uncertain edge is a barrier: a trace does not cross it (`flows._bfs_trace`).

## Alternatives considered

- A call graph asked of a language model: rejected; it loses to a static tool on completeness and correctness (C2).
- A learned pruner of call edges: rejected; it trades recall for precision and needs data one project lacks (C7).

## Consequences

- Code no test executed keeps its static status; missing observation is never read as absence of a call.
- How a link from a model's rule is told from a rule-free join, what the project file keeps of an edge, and the
  status of the relations of the UI model's targets are decided in
  [Mark each edge with its generators and keep it no more certain than its nodes](2026-12-12-mark-each-edge-with-its-generators-and-keep-it-no-more-certain-than-its-nodes.md).

## Evidence

- [`docs/research/graph-construction-literature.md`](../research/graph-construction-literature.md), «An observed edge
  is added, it does not delete a static one» and the rejected options (C2, C5, C7)
- [`docs/research/flow-reconstruction-literature.md`](../research/flow-reconstruction-literature.md), §10 and §12
- [`docs/architecture/services/ai-touchpoints.md`](../architecture/services/ai-touchpoints.md)
- [`daodan/core/flows.py`](../../daodan/core/flows.py) (`link_facts`, `_join_observed_routes`, `_bfs_trace`);
  [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) (`AssembleGraph.observed`)

## Related

- [Mark each edge with its generators and keep it no more certain than its nodes](2026-12-12-mark-each-edge-with-its-generators-and-keep-it-no-more-certain-than-its-nodes.md) (partially supersedes this decision)
- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
- [Give `assemble_graph` no record of its own](2026-11-27-give-assemble-graph-no-record-of-its-own.md)
