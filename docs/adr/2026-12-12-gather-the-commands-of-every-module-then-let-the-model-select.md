# Gather the commands of every module, then let the model select

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

Commands asked of a library, a plugin or a support unit spend calls, and the starts given for them lower the
cleanliness of what the dynamic step runs. Whether a module starts cannot be read from its manifest: a folder with a
manifest may be a library. A model can judge it on the facts Daodan holds, but a selection made before the commands
decides with less than there is to know: a module the model wrongly calls not startable loses its commands before
anyone has seen them.

The owner's rule of 12 December 2026: first everything possible is gathered, then the model evaluates, filters and
organizes it.

## Decision

- **Gather first.** `run_and_observe` asks the `commands` task before it runs anything
  (`RunAndObserve.discover_commands`, `script_discovery.assist`, `commands.ensure`), and no selection stands before
  it: its input holds every module a file can belong to (`commands._physical`), and `commands.asked` asks the model
  for each unit that holds a file of its index (`commands._evidence`), and for the whole system (`""`) on the files no
  module holds. Its starts and tests reach the plan as `proposto`, never preselected (`script_discovery.proposed`,
  `commands.merged`).
- **The model judges the modules**, in the `runnable` task (`daodan/core/delegated_tasks/runnable.py`), a second
  delegated task with its own record (`runnable.FILE`, beside `commands.FILE`). Code gathers a
  row for each module (`runnable.given`, `runnable._rows`: folder, manifest, kind, the manifest's description,
  languages, source files, tools, frameworks and surfaces, the processes and images that start it, the pre-map's starts, the names
  of its command nodes, the modules it uses and that use it) and decides nothing. The model answers each module's
  `category`, `kind`, `surfaces`, `runnable` and `description` (`runnable.OUTPUT`, on `module_taxonomy`), as many rows
  a call as `commands.PIECE` characters hold; in doubt whether a product module starts, it starts (`runnable.SYSTEM`).
  Where there is no judgement the module stays in (`runnable.units`): every module where the record did not run, and
  each module the model did not answer. `runnable.registry` joins each row with the model's words by id.
- **Not in code yet: select after.** The model's judgement comes over what `commands` gathered: it filters and orders
  modules and their commands by whether the module starts, how useful it is to watch, its surface and its kind
  (`module_taxonomy`), and removes nothing from the record: what it sets aside stays there with the reason. Today
  `runnable` runs only from `daodan delegate runnable`, nothing in `daodan/` calls `runnable.units`, and
  `run_and_observe` plans from every command gathered.
- **The gate**, written before measuring, holds wherever the selection stands: against the run on every unit with
  the same model, the selection keeps at least 90% of the labelled modules of interest, lets through at least 25%
  fewer of the others, no project loses a start, and every record ran (`selection_gate` in
  `benchmarks/box-context/score.py`).

## Alternatives considered

- Select first and ask commands only for the modules that pass: rejected by the owner's rule of 12 December 2026. It
  saves calls, and pays for them with commands lost on a wrong judgement.
- No selection at all: rejected; starts given for libraries and support units lower the cleanliness of what the
  dynamic step runs.
- A third task for commands no file declares: not made; `commands` proposes them in a unit's last call (`LAST`,
  `source` `proposal`), and a task of its own waits for a measure that shows the search needs a flow of its own.
- Alizer to choose the modules: rejected
  ([Do not use Alizer to choose the modules to start and observe](2026-12-05-do-not-use-alizer-to-choose-modules.md)).

## Consequences

- More calls to the model than a selection made first: `commands` asks every unit with indexed files
  (`commands._read_unit`: a `pick` call where its files exceed `commands.READ`, then the `read` calls),
  `commands.WORKERS` units side by side.
- A wrong judgement of `runnable` costs no command, since none is asked after it; once the selection is applied, it
  costs an order or a filter that a person can read and undo.
- `runnable`'s record classifies modules in the map (`visual.build_envelope`). In `benchmarks/box-context` (`ask.py`,
  run `C`) `runnable.units` still selects the units before the per-module task (`module_commands.prepared`), which the
  pipeline does not use.
- The gate has been measured only on that selection before the per-module task, with `runnable` at version 6
  (6 December 2026): Sonnet passes (34 of 36 labelled units kept, the others from 50 to 16, no project loses a
  start); Haiku fails (30 of 36 kept, starts lost in `czkawka` and `otel-demo`). The selection after `commands` has
  no measure yet.

## Evidence

- [`benchmarks/box-context/starts-and-tests.md`](../../benchmarks/box-context/starts-and-tests.md), «Decision rule»
  and «Result»
- [`daodan/core/delegated_tasks/README.md`](../../daodan/core/delegated_tasks/README.md), «The `commands` task» and
  «The `runnable` task»
- [`daodan/core/script_discovery/__init__.py`](../../daodan/core/script_discovery/__init__.py), `assist`, `proposed`
- [`daodan/core/delegated_tasks/commands.py`](../../daodan/core/delegated_tasks/commands.py), `_physical`, `asked`,
  `merged`
- [`daodan/core/delegated_tasks/runnable.py`](../../daodan/core/delegated_tasks/runnable.py), `given`, `units`,
  `registry`
- [`benchmarks/box-context/score.py`](../../benchmarks/box-context/score.py), `selection_gate`
- [`tests/test_box_runnable.py`](../../tests/test_box_runnable.py)

## Related

- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Ask the commands task only for the starts and tests the dynamic step runs](2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
- [Do not use Alizer to choose the modules to start and observe](2026-12-05-do-not-use-alizer-to-choose-modules.md)
- [Make each build unit a module, keep loose files in one virtual module, and classify modules on four orthogonal axes with a deterministic key](2026-12-12-make-each-build-unit-a-module-and-classify-modules-on-four-orthogonal-axes-with-a-deterministic-key.md)
- [Keep `module_commands` v6 out of the pipeline until it passes its gate](2026-12-06-keep-module-commands-v6-out-of-the-pipeline-until-it-passes-its-gate.md)
