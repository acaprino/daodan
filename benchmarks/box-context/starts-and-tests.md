# Starts and tests for the dynamic step

Part of [box-context](README.md), which holds the cases, the needs (`needed/`) and the scoring rules.

## Question

This measurement covers starts and tests. Does the per-module command task,
asked on the modules a model selects, give more of the needed starts and tests than the pipeline's `commands` task,
with fewer stray starts and no more characters, with a large model and with a small one?

## Component

- Version 6 of `daodan/core/delegated_tasks/commands.py` asked for starts and tests only (`ASKED`), by the
  index of a unit's files ([model-answers.md](model-answers.md)), and its answers reach the dynamic step as proposals
  graded `proposto` (proposed), never preselected (`merged`). The pipeline asks it for every unit
  (`script_discovery.assist`) unless the `commands` setting selects the per-module variant
  ([ADR](../../docs/adr/2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)).
- The per-module task: `daodan/core/delegated_tasks/module_commands.py`. One call per unit on a text Daodan builds
  ([module-text.md](module-text.md)); the answer names a command node ([command-nodes.md](command-nodes.md)) and
  `check` takes folder, words and place from the node. Before version 9 a `build` that did not hold dropped its
  command and a `prepare` that did not hold dropped itself alone (`_settled`). From version 9 the answer is each
  unit's ordered plan, and `check` keeps or drops each item alone: the record's output is
  `{modules: {unit: {root, plan, set_aside}}, revision}`, and `score.py` reads the starts and tests of each plan, with
  the unit's commands as the builds and preparations they bring (`planned`). It is not a registered task
  (`delegated_tasks.TASKS`): the pipeline asks it in place of the per-unit task only where the
  `commands` setting selects it (`module_commands.enabled`), until it passes the gate of the
  [module-runtime decision rule](../module-runtime/README.md#decision-rule)
  ([ADR](../../docs/adr/2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)).
- The selection: `daodan/core/delegated_tasks/runnable.py`, `units`: every module but the ones the model said do not
  run ([ADR](../../docs/adr/2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md);
  its instruction is measured in [runnable-taxonomy.md](runnable-taxonomy.md)).

The code gathers facts, the model judges, and only a person confirms
([ADR](../../docs/adr/2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)).

## Method

```sh
python benchmarks/box-context/score.py <work> --out benchmarks/box-context/results/score-premap.json   # pre-map alone
python benchmarks/box-context/ask.py <work> --needed-run <base|B|C|G> --model <sonnet|haiku>           # asks a model
python benchmarks/box-context/score.py <work> --answers <work>/needed-<run>-<model> --out <score.json>
python benchmarks/box-context/score.py <work> --answers <dir-C> --against <score-all-units.json> --out <score.json>
```

| Run | What is asked |
| --- | --- |
| pre-map | no model: the starts and tests of the pre-map record, which the dynamic step reads when no model answered |
| `base` | the pipeline's `commands` task, every unit |
| `B`, `G` | the per-module task, every unit |
| `C` | the `runnable` task first, then the per-module task on the units it lets through |

`ask.py --needed-run` reads snapshots already prepared and keeps one record per case, with every call. `score.py`
asks no model: it scores the pre-map joined with the answers, and each alone, with the rules of
[README.md](README.md#scoring). `--against` applies the selection gate to a `C` run against a run on every unit of the
same model. Every run is made with Sonnet and with Haiku: the task must work with a small model.

Of the characters sent, the text repeated identically (the root's README files sent with each unit after the first,
and a unit's text sent again by its second call) is counted apart (`repeated`).

## Decision rule

- **Promotion.** The per-module task replaces the pipeline's if, with each of the two models, completeness falls by
  no more than 5% and cleanliness rises by at least 10 points, or completeness rises by more than 5% and cleanliness
  does not fall; and the non-repeated characters sent are at most the pipeline task's with the same model.
- **Haiku is enough** if its completeness is within 10 points of Sonnet's and its cleanliness no more than 10 points
  lower.
- **Selection gate.** Against the run on every unit of the same model, the selection keeps at least 90% of the units
  the labels name, lets through at least 25% fewer of the others, no project covers fewer starts, and every record
  ran (`score.selection_gate`).

## Result

The promotion fails with Haiku: the pipeline keeps its `commands` task.

| Run | Model | Date, snapshots | Results file | Modules with a start | Modules with a test | Builds right | Cleanliness | Calls | Characters not repeated | Repeated |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pre-map alone | none | 5 Dec 2026, static | `score-premap.json` | 6 / 33 | 8 / 33 | 0 / 1 | 80.0% | 0 | 0 | 0 |
| Pipeline task (version 4) | Sonnet | 5 Dec 2026, static | `score-needed-base-sonnet.json` | 13 / 33 | 20 / 33 | 0 / 1 | 68.9% | 116 | 1,287,085 | 0 |
| Pipeline task (version 4) | Haiku | 5 Dec 2026, static | `score-needed-base-haiku.json` | 13 / 33 | 20 / 33 | 0 / 2 | 76.1% | 111 | 1,183,790 | 0 |
| Per-module, every unit | Sonnet | 5 Dec 2026, static | `score-needed-G-sonnet.json` | 14 / 33 | 23 / 33 | 0 / 1 | 50.9% | 69 | 1,190,580 | 565,736 |
| Per-module, every unit | Haiku | 5 Dec 2026, static | `score-needed-G-haiku.json` | 14 / 33 | 22 / 33 | 0 / 2 | 51.8% | 73 | 1,258,766 | 664,929 |
| Per-module after selection | Sonnet | 6 Dec 2026, native | `score-phaseA-C2-sonnet.json` | 23 / 33 | 26 / 33 | 13 / 14 | 70.7% | 67 | 1,023,421 | 464,478 |
| Per-module after selection | Haiku | 6 Dec 2026, native | `score-phaseA-C2-haiku.json` | 15 / 33 | 23 / 33 | 3 / 4 | 61.2% | 55 | 819,107 | 334,622 |

The saved answers are in `results/needed-G-<model>/` and `results/needed-phaseA-C2-<model>/`. The runs after
selection used `runnable` at the version the records name (6) and the per-module task at version 6; their calls and
characters include the 13 selection calls.

- **Promotion, Sonnet: holds.** Completeness rises from 39.4% (13 of 33) to 69.7% (23 of 33), cleanliness from 68.9%
  to 70.7%, with fewer characters.
- **Promotion, Haiku: does not hold.** Completeness rises from 39.4% to 45.5%, cleanliness falls from 76.1% to 61.2%.
  Haiku is not enough: 24 points of completeness under Sonnet.
- **Selection gate.** Sonnet passes: 34 of 36 labelled units kept, the others from 50 to 16, no project loses a
  start. Haiku fails: 30 of 36 kept (it drops modules whose row has commands and no entry), starts lost in `czkawka`
  and `otel-demo`, one record partial (`simplenote-electron`).
- **Without selection** the per-module task covers one module more than the pipeline's and loses cleanliness, so the
  rule does not hold with either model.
- **With the Cargo workspace rule** of [README.md](README.md#scoring), the answers after selection score 26 of 33
  starts with Sonnet (78.8%; `czkawka` 0 to 3) and 17 of 33 with Haiku (51.5%), cleanliness unchanged. No results
  file holds this rescoring; `score.py --answers results/needed-phaseA-C2-<model>` on the native snapshots gives it.

Modules with a start covered, per case:

| Case | Modules a start names | Pre-map alone | Pipeline task: Sonnet / Haiku | Per-module, every unit: Sonnet / Haiku | Per-module after selection: Sonnet / Haiku |
| --- | ---: | ---: | ---: | ---: | ---: |
| `actual` | 5 | 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| `biff` | 1 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `czkawka` | 4 | 0 | 0 / 0 | 1 / 1 | 0 / 1 |
| `fiber-go-template` | 1 | 0 | 1 / 1 | 1 / 1 | 1 / 1 |
| `healthchecks` | 1 | 0 | 0 / 0 | 1 / 1 | 1 / 1 |
| `javapoet` | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `linkding` | 1 | 0 | 1 / 1 | 1 / 1 | 1 / 1 |
| `mealie` | 2 | 1 | 2 / 2 | 1 / 1 | 2 / 2 |
| `otel-demo` | 14 | 1 | 4 / 4 | 4 / 4 | 13 / 4 |
| `python-semver` | 1 | 0 | 1 / 1 | 1 / 1 | 1 / 1 |
| `simplenote-electron` | 1 | 1 | 1 / 1 | 1 / 1 | 1 / 1 |
| `tududi` | 1 | 1 | 1 / 1 | 1 / 1 | 1 / 1 |
| `zls` | 1 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |

With the per-service Compose alternatives of `otel-demo` in the labels, the answers on every unit score 8 of 14
starts in `otel-demo` with Sonnet and 6 of 14 with Haiku, with 3 and 4 stray starts
(`results/score-otel-service-commands.json`,
[Modal](https://modal.com/apps/alfio-caprino/main/ap-AccbzNFpxJYKwtJn1GCACM)); the two files `score-needed-G-*.json`
keep the score with the labels of their date (4 of 14).

## Limits

- The comparison is approximate: the pipeline task was measured at version 4 on static snapshots with the labels of
  that date, the runs after selection on native snapshots with later labels. Only the scores of the pipeline task are
  kept, not its answers, so it cannot be scored again. `commands.VERSION` is 6: the task of the checkout is not the
  one measured.
- The static pre-map run does not launch the tools of seven cases (`make`, `cargo`, `go`, `gradle`, `maven`,
  `dotnet`, `uv`): its coverage is a lower bound. With the tools in the container the pre-map covers 7 of 33 starts
  ([command-nodes.md](command-nodes.md)).
- The pre-map's tests are a lower bound outside npm: a pre-map test carries its runner and its place but not its
  words.
- The selection used in these runs is not the `runnable` instruction of the checkout (version 10).
- One run per row. The instructions were tuned on the same thirteen cases.
- Nothing is started: a covered start matches a label, it is not proved to run.
- Three modules have only a start gap (the mobile apps of `actual` and `otel-demo`) and are outside the denominator.
