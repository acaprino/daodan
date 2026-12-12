# Choose the modules to start with a model before asking their commands

- **Status:** Accepted, partially superseded by [Gather the commands of every module, then let the model select](2026-12-12-gather-the-commands-of-every-module-then-let-the-model-select.md)
- **Date:** 2026-12-05

## Context

Asking commands for every module of the graph spends calls on libraries, plugins and support units, and the starts
given for them lower cleanliness. Whether a module starts cannot be read from its manifest: a folder with a manifest
may be a library (Alizer, evaluated the same day, says nothing more).

## Decision

Two delegated tasks, each a module with its own record: the program first, then the model on the context already
prepared.

1. **Which modules** (`runnable`, `daodan/core/delegated_tasks/runnable.py`). Code gathers what it knows of each
   module of the graph (folder, manifest, technologies, entries, the pre-map's starts, the names of its command nodes)
   and decides nothing. The model judges each, in one call per project where the rows fit: whether it starts, its kind,
   a sentence on what it does; in doubt, it starts. Without an engine, or where the model does not answer, the module
   passes (`runnable.units`). The module registry keeps the graph's data and the model's words (`runnable.registry`).
2. **Their commands** (`commands`), only for the modules that passed.

Gates, written before measuring: the selection keeps at least 90% of the labelled modules of interest, passes at least
25% fewer irrelevant modules than asking every module, and no project loses a start.

## Alternatives considered

- Commands for every module: more calls and lower cleanliness.
- A third task for commands no file declares: only if a measure shows that search needs a flow of its own.
- Alizer to choose the modules: rejected ([Do not use Alizer to choose the modules to start and observe](2026-12-05-do-not-use-alizer-to-choose-modules.md)).

## Consequences

- The selection is not in the pipeline: `run_and_observe` asks `commands` for every unit (`script_discovery.assist`).
  Measured on 6 December, it passes its gates with Sonnet (34 of 36 relevant kept, irrelevant 50 to 16) and not with
  Haiku (30 of 36).
- `runnable` runs from `daodan delegate runnable`; its record classifies modules in the map (`visual.build_envelope`),
  and in `benchmarks/box-context` it selects the units for `module_commands.prepared`.
- A module the model wrongly calls not startable loses its commands; in doubt the instruction keeps it.

## Evidence

- [`benchmarks/box-context/starts-and-tests.md`](../../benchmarks/box-context/starts-and-tests.md), «Decision rule»
  and «Result»
- [`daodan/core/delegated_tasks/README.md`](../../daodan/core/delegated_tasks/README.md), «The `runnable` task»

## Related

- [Gather the commands of every module, then let the model select](2026-12-12-gather-the-commands-of-every-module-then-let-the-model-select.md)
- [Do not use Alizer to choose the modules to start and observe](2026-12-05-do-not-use-alizer-to-choose-modules.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
- [Ask the commands task only for the starts and tests the dynamic step runs](2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md)
- [Classify build units on four orthogonal axes, with a deterministic unit key](2026-12-08-classify-build-units-on-four-orthogonal-axes-with-a-deterministic-key.md)
