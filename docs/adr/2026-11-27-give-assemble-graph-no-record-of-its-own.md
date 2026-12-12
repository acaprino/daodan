# Give `assemble_graph` no record of its own

- **Status:** Accepted, partially superseded by [Complete the module graph's edges in the first reader that needs them](2026-12-12-complete-the-module-graphs-edges-in-the-first-reader-that-needs-them.md)
- **Date:** 2026-11-27

## Context

Steps 3 to 5 own records whose freshness lets the pipeline skip them, and steps 6 and 7 skip per analyzer ([Run the analysis as eight steps with one owner per fact](2026-11-25-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)).
`assemble_graph` gathers what the other steps left: the module graph, each language's graph, the observed edges and the
static links between routes and calls. A file of its own would be a second copy of facts whose owners already store
them, and one more thing to invalidate.

## Decision

- `assemble_graph` writes no output file. The graph is the envelope (`visual.build_envelope`), built on request from
  the owners' records; persistence is the project's `.daodan` file.
- The step always runs (`pipeline._fresh` returns nothing for it). It reports, as `gap` events of the journal, what
  the graph does not hold, and ends with `graph.ready` or `graph.failed`; its verdict (`ready`, `partial`, `failed`)
  goes into `engine-report.json` (`assembly`, `complete`).
- `pipeline.runtime` reads the runtime gaps from the journal, between the last two `graph.ready`/`graph.failed`
  events, rather than from a record.
- The static links are computed once per input and shared: `flows.cached_links` writes `flow-links.json`, keyed by
  `LINKS_SCHEMA`, the digest of the link readers (`_links_reader_digest`), the model's rules, the inputs' stamp and
  the analyzers' versions. Whichever reader needs them first (`AssembleGraph.routes` or `visual._flows`) writes it; the
  others read it.

## Alternatives considered

None recorded.

## Consequences

- No stale assembly can survive a change in a step it reads; the cost is a re-read of the owners' records at every
  analysis.
- The cache of links is only as fresh as its key: a link reader left out of `_links_reader_digest` does not invalidate
  `flow-links.json` when it changes. Today `link_strategies.py`, which `flows.link_facts` imports, is left out.
- A failure to compute the links is a `routes-unavailable` gap and stops no other report.

## Evidence

- [Step 08 · `assemble_graph`](../architecture/steps/08-assemble-graph.md)
- [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) (`AssembleGraph`, `_fresh`, `runtime`)
- [`daodan/core/flows.py`](../../daodan/core/flows.py) (`cached_links`, `_links_key`, `_links_reader_digest`)

## Related

- [Complete the module graph's edges in the first reader that needs them](2026-12-12-complete-the-module-graphs-edges-in-the-first-reader-that-needs-them.md) (partially supersedes this decision)
- [Run the analysis as eight steps with one owner per fact](2026-11-25-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
