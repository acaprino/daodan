# What the context lets a model reach

Part of [box-context](README.md), which holds the cases and the labels.

## Question

Before any model is asked: does a context read by unit, from an index of files the model chooses from, contain the
text of more label commands than one prompt with the project's evidence compacted? The count is the ceiling of what
a model can find.

## Component

The index of the `commands` task: `daodan/core/delegated_tasks/commands.py`, `_evidence` and `_tracked`. For each
unit it lists, as path and size with no text, the files no code analyzer reads (the snapshot's files without a
language: manifests, CI, containers, documents) and the text files Git tracks that the snapshot does not record
([ADR](../../docs/adr/2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md)).

## Method

No model is asked and nothing of a project runs. A label command of `examples/<case>/commands.json` that the project
writes cites its line (`declared_in`) and the text of that line (`has`). A context covers it when it holds that file
and the file holds that text, runs of white space as one.

```sh
python benchmarks/box-context/measure_context.py <work> --out benchmarks/box-context/results/evidence.json
```

`measure_context.py` counts the index of the task as the checkout has it (`evidence.json`). The three files
`results/context-<size>.json` are the same count at commit `3ea7b4f`, on the snapshot's evidence alone, for the single
prompt of that commit and for the evidence read in pieces of 6,000, 24,000 and 60,000 characters with a header of 400
characters a unit; the script of that commit made them and they are not rerun from here. Their `needed` is the calls
a model would make if it chose from the index without error.

## Decision rule

The context by unit passes if it covers at least as many label commands as the single prompt.

## Result

Passes. Measured on 4 December 2026 on the thirteen static snapshots; files `results/context-6000.json`,
`results/context-24000.json`, `results/context-60000.json` (commit `3ea7b4f`) and `results/evidence.json` (task
version 2).

| Case | Labels with a line | Single prompt: covered | Snapshot evidence in pieces: covered | Calls to read it all, pieces of 24,000 | Calls an exact choice needs | Index with Git-tracked files: covered | Of which outside the snapshot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `actual` | 151 | 55 | 137 | 547 | 33 | 148 | 11 |
| `biff` | 36 | 1 | 4 | 65 | 4 | 36 | 32 |
| `czkawka` | 54 | 5 | 26 | 86 | 12 | 54 | 28 |
| `fiber-go-template` | 24 | 22 | 24 | 16 | 2 | 24 | 0 |
| `healthchecks` | 36 | 9 | 36 | 109 | 9 | 36 | 0 |
| `javapoet` | 4 | 2 | 4 | 11 | 2 | 4 | 0 |
| `linkding` | 66 | 38 | 56 | 67 | 16 | 66 | 10 |
| `mealie` | 65 | 13 | 58 | 571 | 12 | 65 | 7 |
| `otel-demo` | 140 | 2 | 136 | 413 | 38 | 140 | 4 |
| `python-semver` | 24 | 4 | 23 | 68 | 10 | 23 | 0 |
| `simplenote-electron` | 40 | 23 | 30 | 71 | 5 | 40 | 10 |
| `tududi` | 49 | 22 | 49 | 422 | 8 | 49 | 0 |
| `zls` | 14 | 1 | 5 | 15 | 4 | 14 | 9 |
| **All** | 703 | 197 | 588 | 2,461 | 155 | 699 | 111 |

- The single prompt holds the text of 197 of 703 commands (28%), the snapshot's evidence in pieces 588 (84%) at every
  piece size. The size changes the number of calls, not what can be found.
- Reading every piece is not sustainable: up to 1,494 calls for one project at 6,000 characters and 571 at 24,000.
  An exact choice from the index needs 155 calls over the thirteen cases at 24,000.
- With the text files Git tracks, the index holds 699 of 703 commands: 111 are in files the snapshot does not record
  (`justfile`, `build.zig`, scripts without a suffix, `*.Dockerfile`, `.devcontainer/`, `.vscode/`, `.buildkite/`,
  Clojure sources). The 4 left are in files a code analyzer reads. The index is 3,062 files and 137,099 characters
  over the thirteen cases.

## Limits

- The count is a ceiling: it says a file with the text is offered, not that a model chooses it
  ([model-answers.md](model-answers.md)).
- The figures are of version 2 of the task. The task (`commands.VERSION` is 6) also adds to the index the sources of
  a unit that imports a desktop toolkit; that is not in these counts.
