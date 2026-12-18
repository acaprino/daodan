# Compute the plan on each call and share it across the App, MCP and the CLI

- **Status:** Accepted
- **Date:** 2026-11-25

## Context

Before a run starts, a person must see what it will do: every step, the policy (network, container engine) and the
stop conditions. Actions that depend on discovery (models, downloads, builds, test suites, app starts) become
known only as `recognize_stack`, `find_modules` and `find_entry_points` write their records. In the six-step pipeline
the plan was only a `log` event of the `parse` step. The App rebuilt the phases from the event journal, and MCP
exposed its own per-step keys, so each surface showed its own version of the state.

## Decision

- The plan is a function, never a pipeline step and never a file. `pipeline.plan.plan(rows)` gives the adapter nodes
  (which adapter runs on which files, in the container or not, waiting for which nodes) and their gaps. The executors
  run those nodes and nothing else (`snapshot.write_reading`, `engine_pass.pass_plan`, `dynamic.run`).
- `pipeline.plan.current(manifest)` is the one plan: `{steps, policy, actions, gaps}`, computed at each call from the
  step records, the event journal and `egress`. The working plan is never saved.
- The same object reaches every surface: the App (`run.plan` of the state, read by `viewer/app/plan.ts`), MCP (`plan`
  of `codebase_map_status`) and the command line (`daodan snapshot plan MANIFEST`).
- The plan is complete in its constraints before the run: steps, policy and stop conditions. It is incremental in its
  actions: those that discovery finds are added as steps 3, 4 and 6 write their records. Action kinds come from a
  closed list (`plan.ACTIONS`) and states from another (`plan.ACTION_STATES`). `not_possible` carries a cause and a
  remedy. `awaiting_approval` carries only the waiting `hosts`; host, port, address and declaring file stay in
  `egress`.
- The size of the downloads has no source: every plan carries the gap `download_size_unknown`.

## Alternatives considered

- Store the plan in a file: rejected; the records, the journal and `egress` already hold every fact, and a copy
  would be a second truth.

## Consequences

- The App keeps no list of phases of its own: it shows the plan's steps, actions, current action and gaps.
- The plan is recomputed on every call: the App's state reads it again every 1.5 seconds while a pass runs
  (`app.RECHECK`), and MCP's status reads it without writing.
- The alternatives of an `observe` or `explore` action are those the last run of `run_and_observe` wrote
  (`dynamic.offered_of`), never planned by the plan itself.

## Evidence

- [Pipeline orchestration](../architecture/services/pipeline-orchestration.md), «The shared plan (`plan.current`)»
- [`pipeline-contract.md`](../specs/pipeline-contract.md#the-plan), «The plan»
- [`tests/test_codebase_map_plan.py`](../../tests/test_codebase_map_plan.py)

## Related

- [Run the analysis as nine steps with one owner per fact](2026-12-13-run-the-analysis-as-nine-steps-with-one-owner-per-fact.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Run project commands for observation only when the person asks](2026-12-13-run-project-commands-for-observation-only-when-the-person-asks.md)
