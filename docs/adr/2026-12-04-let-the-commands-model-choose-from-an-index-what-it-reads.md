# Let the commands model choose from an index of files what it reads

- **Status:** Accepted
- **Date:** 2026-12-04

## Context

The first `commands` task sent the model one prompt with the project's evidence rewritten in compact form: manifests
without line numbers. The model then cited text that the file did not hold in that form, and the task's check dropped
the command. Reading every evidence file in pieces finds most commands, but costs up to 1,494 calls for one project.

## Decision

This governs the per-unit `commands` task, which runs where the `commands` setting selects `variant: "commands"`
(`module_commands.enabled`); with an engine and no such setting the
[module planner](2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md) runs.

- **The index.** For each unit the task shows the files that may write a command, as path and size with no text: the
  files no code analyzer reads (manifests, CI, container and launch files, documents), the text files Git tracks that
  the snapshot does not record (`justfile`, a script without a suffix, `.vscode/`; `.devcontainer/` until 27 December
  2026, when the snapshot took it in) and, in a unit whose sources import a desktop toolkit, those sources.
- **The reads.** Where the unit's files fit in `READ` characters they are all read; otherwise a `pick` call on the
  index chooses which. `read` calls give them with each line's number, `PIECE` characters a call, `WORKERS` units side
  by side. Only a unit's last call (`LAST`, with `SO FAR`) may propose a command the files do not write.
- **The budget.** `READ` = `PIECE` = 24,000 characters, `WORKERS` = 4 (`daodan/core/delegated_tasks/commands.py`:
  `asked`, `PICK`).

Decision rules, written before each measure (13 corpus cases, Sonnet): the index enters if it finds more commands than
the single prompt in at least two thirds of the cases; the task stays at 24,000 characters if it finds at least 324
commands by line with at most 25% more characters than the index run of reference. Results: more in 12 of 13 cases at
every cut (41 of 703 with one prompt; 325, 341 and 359 with the index); the task at 24,000 found 381 with 10% more
characters.

## Alternatives considered

- One prompt with the evidence compacted: 41 of 703 commands found by line; the line numbers were lost.
- Reading every piece of evidence: up to 1,494 calls for a project.
- 72,000 characters per unit: 468 commands (+23%) for 62% more characters, past the cost cap; `READ` is a choice
  between coverage and tokens, kept constant.
- Each module's toolchains in the input (variant `toolchains`): rejected; the share of proposals whose first word is a
  declared tool did not grow.

## Consequences

- The index costs 5 to 8 times the characters of the single prompt; the instruction and schema repeated in each call
  are half of it at 6,000 characters a call and a third at 24,000, and an engine that decodes to the schema does not
  read them.
- A file longer than the budget is not read at all: 7 of 54 uncovered groups of needs were lost that way
  (`justfile` of czkawka, `build.zig` of zls, a `README.md` of healthchecks).
- One run per setting, one model: the spread between runs is about 5%.

## Evidence

- [`benchmarks/box-context/context-reach.md`](../../benchmarks/box-context/context-reach.md) and
  [`benchmarks/box-context/model-answers.md`](../../benchmarks/box-context/model-answers.md)

## Related

- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Plan module commands with the model and resolve tool versions in preparation](2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md)
