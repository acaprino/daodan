# Run project commands for observation only when the person asks

- **Status:** Amended on 2026-12-16 for the initial execution mode
- **Date:** 2026-12-13

## Amendment of 16 December

The owner asked to recover the automatic observation branch. A new analysis now uses the saved local choice
by default and falls back to preselection when no selection exists. An explicit empty list stays empty.
The App remembers the switch on the repository screen. For a static pass use that switch, `--run-commands none`
on the command line or `run_commands="none"` over MCP. Host approvals, the container boundary, the exclusion
of unconfirmed proposals from preselection and the option to change the selection later still apply.
The original decision below records the previous default.

## Context

`run_and_observe` runs tests and starts applications in Daodan's container to observe the calls they make.
This takes time and memory and runs project code. The person can review the available commands once the static
map is ready. The App saves their choice and starts a separate process to carry out the analysis.

## Decision

The person decides once whether to run the dynamic step. No leaves it skipped with no outcome and no gap
for missing observations. Yes requests every eligible test suite, named Dockerfile test stage and application
start in the container. Host approvals still apply. Alternatives for the same suite or application provide
different ways of doing one job. Separate test declarations in a single observer plan remain independent
even when they share a runner and folder. The module launcher uses the same selection for its required checks.

The step plans alternatives and records their sources in `dynamic-runs/offered.json`. Planning starts no
tests or applications. The engine uses `run_commands` to convey the decision and the source of the commands.

| Mode | What runs |
| --- | --- |
| `none` (default) | Nothing. The step records `step.skipped` with its cause. |
| `preselected` | Each slot's first eligible command, in order of user, CI, project and convention. `dynamic.preselected` excludes every proposal (`proposto`). |
| `chosen` | Only alternatives matching the selection the person approved on this computer for this project (`commands.chosen`, `dynamic.picked`). |

MCP (`daodan/core/mcp_server.py`) and `snapshot.py write` accept only `none` and `preselected`. The MCP tool
description tells the assistant to ask the person before requesting execution.

The App sends `enabled` to `/api/app/run`. With Yes, `dynamic.all_commands` fills every eligible slot from
the current offers and applies the person's alternatives and variable sources. The list includes services that
start without a browser. If a submitted list no longer covers the eligible commands, the App asks the person
to review it again before granting approval. The App saves that concrete
selection with `commands.choose` and requests `chosen` for the worker. No clears the approval and requests
`none`. Either choice starts a new pass. In `daodan/core/engine_pass.py`, `engine_command` builds the
command that `ensure_edges` launches as a detached process. For a saved choice it includes
`python -m daodan.core.resolve_edges <manifest> --pass --run-commands chosen`. The flag carries no command text.

The same invocation works directly from a terminal. For a saved `.daodan` file, `commands.chosen` in
`daodan/core/commands.py` checks the current choice's fingerprint against local approvals for that file's path
(`egress.approved`). The author's name alone grants no permission. A missing, unapproved or empty selection
runs nothing. Replaying a saved choice never adds newly offered commands. Selecting a proposal allows that exact command to run while its
grade stays `proposto`. If its arguments change, `dynamic._same` requires a new selection.

## Alternatives considered

- Asking before analysis would require a decision before the person could see the available commands.
- Running observation by default would spend time and memory on every analysis.
- A switch per command makes a deliberately omitted suite hard to distinguish from an unsuccessful attempt.
- Restricting `chosen` to processes launched by the App would require a separate check of the caller. The
  detached process already checks local approval and matches the selection against the commands on offer.

## Consequences

- Rerunning with another choice reuses the fresh static steps, so only what is missing runs.
- A direct invocation can reuse a locally approved selection without another click in the App.
- A command that disappears before replay leaves a `chosen_command_gone` gap and a failed item in the result.
  Other completed commands then give a partial result.
- Each analysis revision stores the nine step states and their action results in `analyses.config_json.pipeline`.
  The dynamic step keeps the boolean `requested` separately. The outcome of completed work is `total`,
  `partial` or `none`. A requested run with no successful activity has outcome `none`. A completed suite
  counts as executed even if an assertion fails. A timeout does not count as completion. An app records each
  required check with its declaration, state and available exit code, including checks that blocked startup.
- The final graph has its own verdict. Static analysis can produce a usable graph even when observation failed.

## Evidence

- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)
- [Public command-line modes](../../tests/test_codebase_map_pipeline.py) and [detached pass arguments](../../tests/test_codebase_map_resolve_edges.py)
- [Local approval of choices](../../tests/test_codebase_map_commands.py) and [matching offered commands](../../tests/test_codebase_map_dynamic.py)
- [Revision history](../../tests/test_codebase_map_app.py) and [step and action outcomes](../../tests/test_codebase_map_plan.py)

## Related

- [Keep each stated command as a log, with its source and author, and trust only what the person approved](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)
- [Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Run the analysis as nine steps with one owner per fact](2026-12-13-run-the-analysis-as-nine-steps-with-one-owner-per-fact.md)
- [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)
- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
