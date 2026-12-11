# Keep `module_commands` v6 out of the pipeline until it passes its promotion gate

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

`module_commands` v6 is measured beside the pipeline's `commands` task, on the 13 corpus cases, with Sonnet and Haiku:
the task must work with a small model. Promotion rule, written before the runs: with each of the two models, either
completeness (modules with a covered start) falls by no more than 5% and cleanliness rises by at least 10 points, or
completeness rises by more than 5% and cleanliness does not fall; and the non-repeated characters sent do not exceed
the pipeline task's with the same model. Haiku is enough if it stays within 10 points of Sonnet on both.

| Run | Sonnet: completeness, cleanliness | Haiku: completeness, cleanliness |
| --- | --- | --- |
| Pipeline task (then version 4) | 39.4%, 68.9% | 39.4%, 76.1% |
| v6, static snapshots | 42.4%, 50.9% | 42.4%, 51.8% |
| v6 with module selection and the corrections of 6 December | 69.7%, 70.7% | 45.5%, 61.2% |

## Decision

The owner's decision: the measured changes stay in `develop`, and the pipeline keeps its `commands` task until the
promotion passes with both models. `module_commands` is not a registered task (`delegated_tasks.TASKS` names
`commands` and `runnable`); it runs from `benchmarks/box-context`.

## Alternatives considered

- Promote on Sonnet's result alone: rejected; the rule asks both models, and Haiku stays 24 points under Sonnet.

## Consequences

- Two command tasks share the name `commands`: the pipeline's (`commands.VERSION`, now 5) and v6
  (`module_commands.TASK`); `runnable` reuses v6's command nodes (`module_commands._nodes`).
- A later scoring rule for Cargo workspaces raised completeness to 78.8% with Sonnet and 51.5% with Haiku; Haiku's
  cleanliness stays under the pipeline task's, so the gate still fails.
- The comparison is approximate: the pipeline task was measured on static snapshots with the labels of the time.

## Evidence

- [`benchmarks/box-context/README.md`](../../benchmarks/box-context/README.md), «Risultati della v6 con i modelli»,
  «Fase A», «C con le correzioni» and «Workspace Cargo e alternative approvate»

## Related

- [Describe a module to the commands model by its subgraph, in three levels](2026-12-05-describe-a-module-to-the-commands-model-by-its-subgraph-in-three-levels.md)
- [Ask the commands task only for the starts and tests the dynamic step runs](2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md)
