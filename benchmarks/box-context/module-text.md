# The size of the text built for a module

Part of [box-context](README.md), which holds the cases.

## Question

The per-module command task sends one text per unit, built by Daodan in three levels. Does that text fit one call,
and how much of it repeats between the units of a project?

## Component

`daodan/core/delegated_tasks/module_commands.py`: `prepared`, `_around`, `_ci` (since v7) and `repeated`, with `module_graph.text`
(`daodan/core/delegated_tasks/module_graph.py`). The three levels
([ADR](../../docs/adr/2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)):

- prose and environment whole: the README files of the root, of each folder above the unit and of the unit, the
  root's first and the same for every unit of a project, then (since v7) the CI files and Daodan's verdict on each job,
  the same for every unit too, then the example environment files of those folders; the other prose files are a list
  of paths and sizes (`PROSE`);
- build tool files as command nodes, those of the unit's own files with every line;
- sources as a map of what the entry files declare (`SKELETON`), never whole.

`CALL_CHARS` (60,000) is the limit of a call's text: what does not fit is left out and told as a gap. An answer may
ask to read more (`read`), and then the unit has one second call.

## Method

```sh
python benchmarks/box-context/measure_module_graph.py <work> --out benchmarks/box-context/results/module-text.json
python benchmarks/box-context/measure_module_graph.py <work> --show <case> <unit>   # print one unit's text
```

No model is asked and nothing of a project runs: the script builds the first call's text of every unit of the saved
snapshots. Per case and in all: `characters`, the sum of the texts; `repeated`, the root's README files (and since v7
the CI) sent again with each unit after the first (`module_commands.repeated`); `before`, the files given whole and the
prose list; `largest`; `left`, what a text left out (since v7 whatever the cause: a file, a CI job, a node, a FOUND fact,
a file past a list).

## Decision rule

No call is over `CALL_CHARS`. The non-repeated characters sent (the instruction and schema of every call, the texts
of the first calls less the repeated prefixes, the lines a second call adds) are at most those the pipeline's
`commands` task sent with the same model. The repeated characters, a prefix an engine with a cache pays once, are
reported beside and stay out of the comparison.

## Result

The texts fit. Measured on 6 December 2026 on the thirteen static snapshots, 67 units; file
`results/module-text.json`. These figures are of v6: v7 adds the CI after the root's README files (F1 of
`docs/plans/avvio-guidato-dal-modello.md`), within the call's limit, and has not been measured yet.

| Measure | Result |
| --- | --- |
| Text of the first calls | 1,318,414 characters: 556,705 repeated, 761,709 not repeated |
| Of which README, environment files and the `PROSE` list | 808,527 |
| Text per unit | median 22,048, 90th percentile 28,787, largest 45,805 |
| Texts over 60,000 | 0 |

| Case | Units | Text | Repeated | README, environment, list | Longest call |
| --- | ---: | ---: | ---: | ---: | ---: |
| `actual` | 17 | 201,541 | 75,456 | 106,598 | 21,185 |
| `biff` | 1 | 6,076 | 0 | 5,965 | 6,076 |
| `czkawka` | 15 | 396,591 | 223,370 | 263,656 | 44,955 |
| `fiber-go-template` | 1 | 10,306 | 0 | 5,916 | 10,306 |
| `healthchecks` | 1 | 30,918 | 0 | 28,329 | 30,918 |
| `javapoet` | 1 | 35,864 | 0 | 33,731 | 35,864 |
| `linkding` | 2 | 25,001 | 5,128 | 17,818 | 12,674 |
| `mealie` | 3 | 38,900 | 13,158 | 20,696 | 14,366 |
| `otel-demo` | 20 | 494,821 | 232,921 | 277,733 | 45,805 |
| `python-semver` | 1 | 6,546 | 0 | 4,143 | 6,546 |
| `simplenote-electron` | 3 | 29,699 | 6,672 | 10,392 | 10,850 |
| `tududi` | 1 | 39,196 | 0 | 30,756 | 39,196 |
| `zls` | 1 | 2,955 | 0 | 2,794 | 2,955 |

With a model, on all units of the static snapshots (5 December 2026; `results/score-needed-G-sonnet.json`,
`results/score-needed-G-haiku.json`, against `results/score-needed-base-<model>.json`):

| Model | Pipeline task: characters sent | Per-module task: not repeated | Repeated | Rule |
| --- | ---: | ---: | ---: | --- |
| Sonnet | 1,287,085 | 1,190,580 | 565,736 | holds |
| Haiku | 1,183,790 | 1,258,766 | 664,929 | does not hold |

After the selection of the units that start ([starts-and-tests.md](starts-and-tests.md)) the non-repeated characters
are 1,023,421 with Sonnet and 819,107 with Haiku, within the pipeline task's for both.

## Limits

- The unit counts and the texts are of the static snapshots. A native snapshot of `biff` has 19 units (one per
  `libs/*`) where the static one has one.
- The pipeline task's characters are of its version at the time of the measure (version 4), not of
  `commands.VERSION` 6.
