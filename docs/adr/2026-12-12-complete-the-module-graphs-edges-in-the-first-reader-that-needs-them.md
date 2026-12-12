# Complete the module graph's edges in the first reader that needs them

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

[Give `assemble_graph` no record of its own](2026-11-27-give-assemble-graph-no-record-of-its-own.md) says that
`assemble_graph` writes no output file, and
[Run the analysis as eight steps with one owner per fact](2026-11-25-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
gives the edges between modules to that step. The code writes `modules.json` twice:

- `find_modules` writes the structure only (`modules.ensure_structure`): the modules and their members, with no
  symbol read and no `imports` or `calls` edge, marked `structure_only`.
- `modules.ensure_graph` adds the `imports` and `calls` edges (`modules._complete`) for whoever needs the whole graph
  first: in a full run `run_and_observe` (`script_discovery.assist`), then `assemble_graph`; outside the pipeline the
  MCP service, the envelope (`visual`), the flows, the system map and the brief.

The edges read the symbols of the reading and the edge store, which `link_calls` and `run_and_observe` write after
`find_modules`. `modules.graph_state` says `structure_only` again whenever the reading or the edge store changed
since the edges were written (`logical_digest`, `_edges_stamp`).

## Decision

- The module graph has two writes, both by `modules`: its structure by `find_modules`, and its `imports` and `calls`
  edges by `modules.ensure_graph`, which every reader of the whole graph calls.
- The first caller after the reading or the edge store changes writes the edges; every later caller finds them fresh
  and writes nothing. A write checks that the snapshot and the ledger did not change during the derivation, and
  replaces the file whole.
- `assemble_graph` writes no file of its own. Its call to `ensure_graph` may be the one that writes the edges.

## Alternatives considered

- The edges in `find_modules`: rejected. The edge store is not written yet at that step.
- The edges written only by one later step, with every reader only reading: rejected. A reader outside the pipeline
  (MCP, the App, an export) would find a graph without edges after a run stopped before that step.

## Consequences

- One owner per fact holds as one owner per write: `find_modules` owns the structure, `modules.ensure_graph` the
  edges, whichever reader triggers it.
- `modules.json` is the one record a reader may write. A reader that needs the edges calls `ensure_graph`; one that
  needs only the modules reads the structure (`ensure_structure`, `load_graph`).

## Evidence

- [Step 04 · `find_modules`](../architecture/steps/04-find-modules.md) and
  [Step 08 · `assemble_graph`](../architecture/steps/08-assemble-graph.md#contract-departures)
- [`daodan/core/modules.py`](../../daodan/core/modules.py) (`ensure_structure`, `ensure_graph`, `_complete`,
  `graph_state`)

## Related

- [Give `assemble_graph` no record of its own](2026-11-27-give-assemble-graph-no-record-of-its-own.md) (partially superseded by this decision)
- [Run the analysis as eight steps with one owner per fact](2026-11-25-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md) (partially superseded by this decision)
