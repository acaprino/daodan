# Run the analysis as eight steps with one owner per fact

- **Status:** Accepted, partially superseded by [Complete the module graph's edges in the first reader that needs them](2026-12-12-complete-the-module-graphs-edges-in-the-first-reader-that-needs-them.md)
- **Date:** 2026-11-25

## Context

When the contract was written on 25 November 2026, the analysis ran six steps named `stack`, `scan`, `parse`,
`analyze`, `dynamic` and `union`. Their order was inconsistent: `scan` held the build model together with routes and
events, and `stack` ran after `scan`, which needed its result. Steps carried too many tasks, rediscovered each
other's facts, and grew case-specific code. The specs and plans that described them overlapped. The refactoring of
25 November 2026 replaced them with one contract: clear steps, each module with one responsibility.

## Decision

- The analysis has eight steps with stable semantic ids, used by code, events, journal and folders: `list_files`,
  `read_code`, `recognize_stack`, `find_modules`, `find_entry_points`, `link_calls`, `run_and_observe`,
  `assemble_graph` (`pipeline.IDS` in `daodan/core/pipeline/__init__.py`). The numbers 1 to 8 are presentation order
  only. `list_files` and `read_code` write the snapshot in `snapshot.read_project`; the other six are `pipeline.STEPS`.
- One competence per step and one owner per fact. A step never rediscovers what an earlier step established: it
  reads that step's record. Where the owner could not establish a fact, the step that needs it uses a fallback and
  writes the fallback beside the datum.
- Every step declares `NAME`, `INPUTS`, `OUTPUTS`, `EXECUTES` and `WITHOUT`. A failure the step foresees
  (`StepFailed`) stops the run with its cause and remedy. An unforeseen error stops it where `WITHOUT` is `None`,
  because the later steps need the step; otherwise `WITHOUT` is the remedy logged with the error, and the run goes on
  (`pipeline._run`). One orchestrator, `pipeline.run`, runs the steps in order. It skips steps 3 to 5 when their
  inputs are unchanged (`step.skipped`); steps 6 and 7 skip per node, and step 8 always runs.
- Nothing left undone is silent. Every `warning` or `error` event carries a `cause` and a `remedy`: `events.Bus.emit`
  raises without them. Everything a step could not do is a gap with its cause and remedy.
- Catalog gating fails open. `router.CatalogRouter.select` passes every candidate source when the upstream
  recognizer did not run (`detected is None`). A source the catalog does not name always passes. This holds for the
  build-tool sources of `find_modules` (`premap._chosen`, `daodan/data/build-tools.json`) and for the framework
  sources of `find_entry_points` (`registry_build.READERS`).

## Alternatives considered

- Keep the six steps: rejected; `scan` mixed the build model with entry points, and the stack came after the step
  that needed it.
- Make `list_files` and `read_code` steps of the orchestrator: not done; their callers keep `snapshot.read_project`,
  and the plan reports their state from the snapshot header.

## Consequences

- Journals written with the old names are read through one table, `events.LEGACY`.
- The order follows the owners: `find_entry_points` runs after `read_code`, `recognize_stack` and `find_modules`,
  because it needs symbols, frameworks and restored packages.
- With fail-open gating, a missing stack record makes every gated source run: slower, but no fact is lost.
- Steps left open by a killed process are closed as failed, with cause and remedy, by `events.close_open`.
- Build-tool recognition still has two owners, a declared departure from this contract
  ([pre-map ADR](2026-11-14-build-the-pre-map-from-the-build-tools-own-models.md)).

## Evidence

- [Pipeline orchestration](../architecture/services/pipeline-orchestration.md)
- [`pipeline-contract.md`](../specs/pipeline-contract.md), «Principles» and «The eight steps»
- [`tests/test_codebase_map_pipeline.py`](../../tests/test_codebase_map_pipeline.py),
  [`tests/test_codebase_map_pipeline_modes.py`](../../tests/test_codebase_map_pipeline_modes.py)

## Related

- [Complete the module graph's edges in the first reader that needs them](2026-12-12-complete-the-module-graphs-edges-in-the-first-reader-that-needs-them.md) (partially supersedes this decision)
- [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)
- [Recognize the stack first, from the inventory alone](2026-11-27-recognize-the-stack-first-from-the-inventory-alone.md)
- [Build the pre-map from the build tools' own models](2026-11-14-build-the-pre-map-from-the-build-tools-own-models.md)
- [Run project commands for observation only when the person asks](2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md)
