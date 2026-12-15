# Link calls before finding entry points

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

[Run the analysis as nine steps with one owner per fact](2026-12-13-run-the-analysis-as-nine-steps-with-one-owner-per-fact.md)
put `find_entry_points` fifth and `link_calls` sixth. Neither step reads the other's output: `FindEntryPoints.INPUTS`
holds no `edges`, `LinkCalls.INPUTS` no `entry_points`. A route the binder cannot tie to one function stays a row with
a gap, while the proven edges of the official indexers (Pyright under scip-python, the TypeScript compiler under
scip-typescript) are the facts that could later decide it.

## Decision

- `link_calls` is step 5 and `find_entry_points` step 6 (`pipeline.STEPS`, `pipeline.IDS`). The ids do not change.
- When `link_calls` fails, `find_entry_points` still runs if it is in the slice, and the run then stops: the routes
  need no edge.
- `discovery_only` still runs `recognize_stack`, `find_modules`, `find_entry_points` and `check_dependencies`, now
  steps 3, 4, 6 and 9.

## Alternatives considered

- Keep the old order: the two steps are independent, so it changes nothing today, but it keeps the edges out of reach
  of the step that binds routes.

## Consequences

- A binder that reads the edges for the rows left with a gap can be added to `find_entry_points` without moving a
  step again. Today it reads none.
- The documents, the App's fixtures and `viewer/pipeline/data.ts` follow the new numbers; the architecture pages are
  `05-link-calls.md` and `06-find-entry-points.md`.

## Evidence

- [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) (`STEPS`, `_run_steps`)
- [Pipeline contract](../specs/pipeline-contract.md), «Order and dependencies», «Failure»
