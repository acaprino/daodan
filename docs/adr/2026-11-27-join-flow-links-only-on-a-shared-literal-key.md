# Join flow links only on a shared literal key, with one link type

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

A flow crosses a boundary when one point asks (an HTTP call, a write, an emitted event) and another offers (a declared
route, a read, a listener). The connection-points guide of 2026-11-14 sets the rule for every boundary: two points
are linked only when they share the same key, and a type of link enters the product only with a real case in
`benchmarks/`, its expectations written before the code, where it joins islands that would otherwise stay apart.
Adapters per framework would be the shape rules the golden rule forbids.

## Decision

- `link_types.join` meets each asking point with the offering points of best match: one is a link, several an uncertain
  link (a gap with its candidates), none a single side. A key that is computed, not literal, is a gap; nothing guesses
  it.
- `link_types.REST` is the only link type: a route reached and a route declared meet by service, method and path
  schema, with the path handed as text by whoever declares it (a rule, a source of `find_entry_points`).
- Tables, queues and events have no type of their own: who writes and who reads meet on the same
  `store:<store>/<key>` node that `flows.link_facts` gives; a `STORE` type would repeat it.
- The link code names no framework, library or tool. `tests/test_codebase_map_link_types.py` checks it on Python's own
  syntax tree (`ast`), with the forbidden names taken from the service registry and from `premap.SOURCES` and
  `entry_points.SOURCES`, over `link_types.py` and the link functions of `flows.py`.
- A new link type needs a benchmark case written before its code.

## Alternatives considered

- A `STORE` link type: rejected; it would repeat the `store:` node.
- A hand-written list of forbidden framework names in the test: rejected; the names come from Daodan's data.

## Consequences

- Same key is not same moment: a link says two points touch the same information, not that one reaches the other at a
  given time.
- A single side is legitimate (an event nobody listens to) and is explained, not corrected.
- Boundary kinds other than REST and stores have no link type until a benchmark case justifies one. Tauri's IPC commands
  and events are joined outside `link_types`, by name, in `link_strategies.IpcEventAdapter` (`tauri_event`, resolver
  `tauri-event`) and `link_strategies.IpcCommandAdapter` (resolver `tauri-invoke`): the test matches whole names only
  and does not read `link_strategies.py`, so it does not see them.

## Evidence

- [`docs/research/flow-connection-points.md`](../research/flow-connection-points.md), «When a type enters the product»
- [`daodan/core/link_types.py`](../../daodan/core/link_types.py) module docstring and `join`
- [`tests/test_codebase_map_link_types.py`](../../tests/test_codebase_map_link_types.py)

## Related

- [Find entry points with each framework's own tool first and Noir on every project](2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md)
- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [List HTTP client functions in a data table keyed by the analyzer's symbol](2026-11-27-list-http-client-functions-in-a-data-table.md)
- [Reject OpenTelemetry auto-instrumentation for runtime frontiers](2026-12-01-reject-opentelemetry-for-runtime-frontiers.md)
