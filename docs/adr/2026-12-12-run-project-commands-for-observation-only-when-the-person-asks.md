# Run project commands for observation only when the person asks

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

`run_and_observe` runs tests and starts applications in Daodan's container to observe the calls they make.
This takes time and memory and runs project code. The person can review the available commands once the static
map is ready. The App saves their choice and starts a separate process to carry out the analysis.

## Decision

The step plans every slot's alternatives and records their sources in `dynamic-runs/offered.json`. Planning
starts no tests or applications. The run's `run_commands` argument controls execution
(`dynamic.RUN_COMMANDS` in `daodan/core/dynamic/__init__.py`).

| Mode | What runs |
| --- | --- |
| `none` (default) | Nothing. The step records `step.skipped` with its cause. |
| `preselected` | Each slot's first eligible command, in order of user, CI, project and convention. `dynamic.preselected` excludes every proposal (`proposto`). |
| `chosen` | Only alternatives matching the selection the person approved on this computer for this project (`commands.chosen`, `dynamic.picked`). |

MCP (`daodan/core/mcp_server.py`) and `snapshot.py write` accept only `none` and `preselected`. The MCP tool
description tells the assistant to ask the person before requesting execution.

The App groups start and test commands by unit and shows their sources. The person can accept the preselections,
pick other commands, supply their own or leave slots empty. The App saves the selection with `commands.choose`
and requests `chosen` for that run and for reruns. In `daodan/core/engine_pass.py`, `engine_command` builds the
command that `ensure_edges` launches as a detached process. For a saved choice it includes
`python -m daodan.core.resolve_edges <manifest> --pass --run-commands chosen`. The flag carries no command text.

The same invocation works directly from a terminal. For a saved `.daodan` file, `commands.chosen` in
`daodan/core/commands.py` checks the current choice's fingerprint against local approvals for that file's path
(`egress.approved`). The author's name alone grants no permission. A missing, unapproved or empty selection
runs nothing. Unselected slots stay empty. Selecting a proposal allows that exact command to run while its
grade stays `proposto`. If its arguments change, `dynamic._same` requires a new selection.

## Alternatives considered

- Asking before analysis would require a decision before the person could see the available commands.
- Running observation by default would spend time and memory on every analysis.
- Restricting `chosen` to processes launched by the App would require a separate check of the caller. The
  detached process already checks local approval and matches the selection against the commands on offer.

## Consequences

- Rerunning with another choice reuses the fresh static steps, so only what is missing runs.
- A direct invocation can reuse a locally approved selection without another click in the App.
- A slot the project no longer offers after a choice is the gap `chosen_command_gone`.
- Without a run the graph stays static, and Step 8's `not-observed` gaps do not make the graph `partial`.

## Evidence

- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)
- [Public command-line modes](../../tests/test_codebase_map_pipeline.py) and [detached pass arguments](../../tests/test_codebase_map_resolve_edges.py)
- [Local approval of choices](../../tests/test_codebase_map_commands.py) and [matching offered commands](../../tests/test_codebase_map_dynamic.py)

## Related

- [Keep each stated command as a log, with its source and author, and trust only what the person approved](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)
- [Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Run the analysis as eight steps with one owner per fact](2026-12-12-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
- [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)
- [Ask the commands task only for the starts and tests the dynamic step runs](2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md)
