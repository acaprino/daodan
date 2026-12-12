# Run project commands for observation only when the person asks

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

`run_and_observe` runs the project's tests and starts its applications in Daodan's container to observe the calls they
really make. It costs time, memory and resources, and it runs the project's code. Until then it ran whenever a
container engine was present, switched off only by an environment variable (`DAODAN_DYNAMIC=off`); the App, MCP and the
command line had no choice. The commands come from several sources: the person, an assistant, the CI, the project's
files and the build tool's convention.

## Decision

- The step is optional and starts switched off. The static analysis runs without asking; the step always plans, which
  runs nothing, and writes every slot's alternatives with their source (`dynamic-runs/offered.json`).
- What runs is an argument of the run, `run_commands` (`dynamic.RUN_COMMANDS` in `daodan/core/dynamic/__init__.py`):
  `none` (the default: the step is `step.skipped` with its cause), `preselected` (each slot's preselection) or
  `chosen` (what the person ticked in the App; nothing ticked is `skipped` too). MCP and the command line take `none` or
  `preselected`, `none` by default, and the MCP tool's description tells the assistant to ask the person first.
- After the map, the App lists every start and test command found, grouped by the unit it starts, each with its
  source; one button starts the preselections as they are, and the person can pick another command, none, or a
  command of their own.
- The preselection is the first of user, CI, project and convention (`dynamic.preselected`). A proposal, the
  assistant's or one the person did not approve on their computer (grade `proposto`), is offered and never preselected, and never run from MCP or the
  command line, until the person confirms it in the App.
- `DAODAN_DYNAMIC=off` is removed: there is one way to switch the step.

## Alternatives considered

- Ask before the analysis starts: rejected by the owner the same day; the choice comes after the static map, when the
  commands are known.
- Keep the step on by default: rejected for its cost.

## Consequences

- Rerunning with another choice reuses the fresh static steps, so only what is missing runs.
- A slot the project no longer offers after a choice is the gap `chosen_command_gone`.
- Without a run the graph stays static, and Step 8's `not-observed` gaps do not make the graph `partial`.

## Evidence

- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)
- [`tests/test_codebase_map_dynamic.py`](../../tests/test_codebase_map_dynamic.py),
  [`tests/test_codebase_map_pipeline.py`](../../tests/test_codebase_map_pipeline.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Run the analysis as eight steps with one owner per fact](2026-12-12-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
- [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)
- [Ask the commands task only for the starts and tests the dynamic step runs](2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md)
