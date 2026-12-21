# The instruction of `runnable` and the module taxonomy

Part of [box-context](README.md), which holds the cases and the definition of a module of interest.

## Question

Which instruction of the `runnable` task keeps the modules that start, lets through the fewest of the others, and
classifies each unit as the corpus' references do, with a large model and with a small one?

## Component

- `daodan/core/delegated_tasks/runnable.py` (`VERSION` 10, `SYSTEM`, `given`, `units`). The code gathers one row for
  each module and decides nothing: its folder, manifest, kind, what its manifest states of it, languages, tools,
  frameworks and the surfaces of its technologies, the processes that start it, the starts the pre-map found in its
  folder, the names of its command nodes, and the project's modules it uses and is used by. The model answers, for
  each unit, `category`, `kind`, `surfaces`, `runnable` and `description`.
- `daodan/core/module_taxonomy.py`: `CATEGORIES` (`module`, `support`), `MODULE_KINDS` (`app`, `service`, `worker`,
  `cli`, `library`, `plugin`), `SUPPORT_KINDS` (`workspace`, `config`, `tooling`, `test`, `benchmark`, `example`,
  `docs`) and `SURFACES`
  ([ADR](../../docs/adr/2026-12-12-make-each-build-unit-a-module-and-classify-modules-on-four-orthogonal-axes-with-a-deterministic-key.md);
  [step 4](../../docs/architecture/steps/04-find-modules.md)).

In `daodan/` the command line asks this task (`daodan delegate runnable`), and so does the pipeline's per-module
planner when the `commands` setting selects it (`module_commands.ensure`).

## Method

```sh
python benchmarks/box-context/selection.py given <work> --out benchmarks/box-context/results/runnable-given-static.json   # on Modal
python benchmarks/box-context/selection.py ask benchmarks/box-context/results/runnable-given-static.json --runs 2 --out <file>
python benchmarks/box-context/selection.py gate <before.json> <after.json>
```

`given` reads each case up to the static graph and keeps the task's input, so every instruction is asked on the same
rows. `ask` runs the task of the checkout it runs in (the record keeps its version) on that input, `--runs` times,
and scores the units that pass against the labels of `needed/` (`score.selection`): `relevant` are the units a need
or a gap names, the others are `irrelevant`. It also counts how many classifications equal the corpus' reference
(`examples/<case>/graph.json`, a module by its folder and name). `gate` applies the rule below to two files of the
same model. Two runs of thirteen cases are 26 calls a file.

## Decision rule

On the same saved static input, two sequential runs pooled, every call answered, with each of Sonnet and Haiku: the
instruction keeps at least 90% of the relevant units (65 of 72) and no fewer than the instructions it is compared
with, versions 5 and 8 (68 of 72). The agreement with the references and the irrelevant units let through are
reported and do not decide.

## Result

Version 10 is the instruction of the checkout
([ADR](../../docs/adr/2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md), which holds the
other instructions tried). Measured on 8 and 9 December 2026; 72 relevant and 98 irrelevant units over the two runs;
input `results/runnable-given-static.json`.

| Model | Version | Results file | Relevant kept | Irrelevant let through | Classification equal to the reference | Rule |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Sonnet | 5 | `selection-v5-sonnet.json` | 68 / 72 | 38 / 98 | 52 / 92 (`type`) | compared against |
| Sonnet | 8 | `selection-v8-sonnet.json` | 68 / 72 | 36 / 98 | 74 / 91 (`type`) | compared against |
| Sonnet | 10 | `selection-v10-sonnet.json`, `selection-gate-v10-sonnet.json` | 68 / 72 | 5 / 98 | 81 / 104 (`category`, `kind`, `surfaces`) | holds |
| Haiku | 5 | `selection-v5-haiku.json` | 68 / 72 | 44 / 98 | 51 / 92 (`type`) | compared against |
| Haiku | 8 | `selection-v8-haiku.json` | 68 / 72 | 45 / 98 | 69 / 92 (`type`) | compared against |
| Haiku | 10 | `selection-v10-haiku.json`, `selection-gate-v10-haiku.json` | 67 / 72 | 16 / 98 | 76 / 104 (`category`, `kind`, `surfaces`) | does not hold: one fewer |

- With Sonnet version 10 keeps every relevant unit the earlier instructions kept and lets through 5 irrelevant units
  where version 8 let through 36.
- With Haiku it misses the rule by one unit: `zls` in one run of two. The static row of `zls` is empty (`files` 0,
  no entry, start or command): without the container `build.zig` does not run.
- Versions 5 and 8 answered a single `type`; version 10 answers the taxonomy, so the agreement counts are not on the
  same field.

## Limits

- Static records only: the rows lack what the pre-map's tools give in the container.
- Thirteen cases, on which the instruction was tuned.
- The selection in the runs of [starts-and-tests.md](starts-and-tests.md) used an earlier instruction, not
  version 10: no run of the per-module task after a version 10 selection is kept here.
- A wrong `runnable: false` removes a module's commands in a run with selection; in doubt the instruction says
  `true`.
