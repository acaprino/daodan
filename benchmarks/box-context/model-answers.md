# What the model finds when it chooses what to read

Part of [box-context](README.md), which holds the cases and the labels.

## Question

Does a model find more of the project's commands when it chooses files from an index and reads only those, than from
one prompt? How many characters of a unit's files should it read, and does telling it each module's toolchains help?

## Component

The calls of the `commands` task: `daodan/core/delegated_tasks/commands.py`, `asked` and `_read_unit`. A unit at a
time, `WORKERS` (4) units side by side, each call at most `PIECE` (24,000) characters: where the unit's files fit in
`READ` (24,000) characters they are all read, otherwise a `pick` call on the index chooses which; `read` calls give
them with each line after its number. Only the last call of a unit may propose a command the files do not write
([ADR](../../docs/adr/2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md)).

## Method

```sh
python benchmarks/box-context/ask.py <work> --out benchmarks/box-context/results/ask-box-24000-sonnet.json
python benchmarks/box-context/ask.py <work> --read 72000 --out <file>          # another count of characters a unit
python benchmarks/box-context/ask.py <work> --variant toolchains --out <file>  # toolchains in the input
python benchmarks/box-context/ask.py <work> --rescore --out <file>             # score the kept answers, ask nothing
```

`ask.py` runs the task of the checkout on the static snapshots, with the engine of
[README.md](README.md#engine-and-models), and scores the answer against `examples/<case>/commands.json` after the
task's own check:

- `placed` (found by line): a command of the answer cites the label's file within `NEAR` (3) lines of its line;
- `found` (found by words): the answer holds the label's words (`argv`); stricter, because a label gives a script's
  body where an answer may give the words that call it;
- `proposed_tool`: of the proposals kept, those whose first word is a tool the unit's module declares.

Cost is counted as characters: the instruction with its schema, the text sent, and what is received.

`--variant toolchains` gives each module of the input its `toolchains` (tool and version, from the graph) and where a
command runs (Daodan's Linux container, the tools on its PATH).

`results/ask-single-sonnet.json` and `results/ask-index-<size>-sonnet.json` are the measure at commit `3ea7b4f` that
chose the index: the single prompt of that commit against calls by index of 6,000, 24,000 and 60,000 characters, on
the snapshot's evidence alone and with no proposal. They are not rerun from here.

## Decision rule

- **Index against single prompt.** The calls by index enter the task if they find more commands by line than the
  single prompt on at least two thirds of the cases.
- **The task's size.** The task keeps `READ` at 24,000 if the commands found by line do not fall under 324 (the 341 of
  the index at 24,000 less 5%, the spread seen between the three sizes) and the characters sent are at most 25% over
  the 1,317,075 of that run.
- **Toolchains.** The variant enters the input if the commands found by line fall by no more than 5% against the task
  and the share of kept proposals whose first word is a declared tool grows.

## Result

Measured on 4 December 2026, model `sonnet`, one run per column, thirteen static snapshots. Index and single prompt:
commit `3ea7b4f`. Task columns: task version 2.

| Run | Results file | Found by line | By words | Calls | Characters sent | Received | Proposals kept (first word a declared tool) | Dropped by the check |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single prompt | `ask-single-sonnet.json` | 41 / 703 | 39 | 13 | 260,649 | 154,194 | 26 | 107 |
| Index, 6,000 | `ask-index-6000-sonnet.json` | 325 / 703 | 242 | 263 | 2,011,021 | 809,641 | 12 | 52 |
| Index, 24,000 | `ask-index-24000-sonnet.json` | 341 / 703 | 201 | 140 | 1,317,075 | 473,464 | 13 | 35 |
| Index, 60,000 | `ask-index-60000-sonnet.json` | 359 / 703 | 233 | 133 | 1,713,633 | 502,516 | 9 | 30 |
| Task, `READ` 24,000 | `ask-box-24000-sonnet.json` | 381 / 703 | 270 | 143 | 1,450,630 | 741,977 | 26 (20) | 161 |
| Task, `READ` 72,000 | `ask-box-72000-sonnet.json` | 468 / 703 | 352 | 177 | 2,348,920 | 1,060,458 | 26 (16) | 146 |
| Task with toolchains | `ask-box-toolchains-sonnet.json` | 374 / 703 | 292 | 141 | 1,445,523 | 692,626 | 19 (14) | 156 |

Commands found by line, per case:

| Case | Labels | Single prompt | Index, 6,000 | Index, 24,000 | Index, 60,000 | Task, `READ` 24,000 | Task, `READ` 72,000 | Task with toolchains |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `actual` | 151 | 0 | 109 | 101 | 113 | 92 | 101 | 96 |
| `biff` | 36 | 0 | 1 | 2 | 2 | 5 | 11 | 6 |
| `czkawka` | 54 | 0 | 18 | 13 | 17 | 18 | 32 | 7 |
| `fiber-go-template` | 24 | 17 | 19 | 17 | 17 | 17 | 20 | 21 |
| `healthchecks` | 36 | 0 | 19 | 16 | 15 | 25 | 27 | 19 |
| `javapoet` | 4 | 0 | 4 | 4 | 4 | 4 | 4 | 4 |
| `linkding` | 66 | 17 | 48 | 33 | 42 | 48 | 63 | 44 |
| `mealie` | 65 | 0 | 0 | 21 | 23 | 26 | 42 | 25 |
| `otel-demo` | 140 | 0 | 58 | 60 | 53 | 59 | 65 | 68 |
| `python-semver` | 24 | 2 | 14 | 9 | 9 | 16 | 16 | 15 |
| `simplenote-electron` | 40 | 2 | 26 | 23 | 20 | 26 | 36 | 20 |
| `tududi` | 49 | 3 | 4 | 37 | 39 | 38 | 38 | 42 |
| `zls` | 14 | 0 | 5 | 5 | 5 | 7 | 13 | 7 |

- **Index against single prompt: passes.** By line, the index finds more commands than the single prompt in 12 of 13
  cases at every size (equal in `mealie` at 6,000 and in `fiber-go-template` at 24,000 and 60,000). The single
  prompt's packet rewrites the manifests in compact form with no line numbers: the model cites text the file does not
  hold in that form, and the check drops it.
- **Cost.** The index costs 5 to 8 times the characters of the single prompt. At 6,000 characters half of the cost is
  the instruction repeated with its schema (1,036,397 of 2,011,021); at 24,000 a third (444,416 of 1,317,075).
- **The task's size: passes at 24,000.** 381 found by line (threshold 324) for 1,450,630 characters sent, 10% over
  the reference (cap 25%).
- **At 72,000** the task finds 468 (+23%) for 2,348,920 characters (+62%) and 177 calls against 143: past the cost
  cap. `READ` is a choice between coverage and tokens.
- **Toolchains: does not pass.** Found by line stays within 5% (374 against 381), but the share of proposals whose
  first word is a declared tool does not grow (14 of 19 against 20 of 26). With 26 proposals over thirteen projects
  the measure does not tell the two apart.

## Limits

- The figures are of version 2 of the task, whose instruction asked for every command a file writes. The task
  (`commands.VERSION` is 6) asks only for the starts and tests the dynamic step runs
  ([ADR](../../docs/adr/2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md)):
  these counts against the corpus' inventory do not describe it; [starts-and-tests.md](starts-and-tests.md) does.
- The inventory rewards whoever lists more commands; it does not say whether the dynamic step can use them.
- One run per column, none repeated: the differences between the three index sizes (325, 341, 359) are within the
  variation of the model's choice from one run to the next. The 5% of the rules is an estimate from those three runs.
- Sonnet only.
- A proposal cannot be judged here: whether a proposed command starts needs the container.
- A unit that holds the whole project (`biff`, `mealie`) is the worst case for a fixed `READ`.
