# Choose the modules to start with a model before asking their commands

- **Status:** Accepted
- **Date:** 2026-12-05

## Context

Asking commands for every module of the graph spends calls on libraries, plugins and support units, and the starts
given for them lower cleanliness. Whether a module starts cannot be read from its manifest: a folder with a manifest
may be a library (Alizer, evaluated the same day, says nothing more). Three steps written that morning were replaced,
after a colleague's reading, by two.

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
- Alizer to choose the modules: rejected ([A36]).

## Consequences

- The selection is not yet in the pipeline: `run_and_observe` asks `commands` for every unit (`script_discovery.assist`)
  until the selection passes its gates with both Sonnet and Haiku. With Sonnet it does (34 of 36 relevant kept,
  irrelevant 50 to 16); with Haiku it does not (30 of 36).
- `runnable` runs from `daodan delegate runnable`, and its record already classifies modules in the map
  (`visual.build_envelope`) and selects units for `module_commands.prepared`.
- A module the model wrongly calls not startable loses its commands; in doubt the instruction keeps it.

## Evidence

- [`benchmarks/box-context/README.md`](../../benchmarks/box-context/README.md), section 5, «Fase A» and «C con le
  correzioni»
- [`daodan/core/delegated_tasks/README.md`](../../daodan/core/delegated_tasks/README.md), «Il compito `runnable`»

## Related

[A36], [A38], [A39], [A44]
