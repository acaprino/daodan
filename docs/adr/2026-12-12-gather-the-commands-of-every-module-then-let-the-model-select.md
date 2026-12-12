# Gather the commands of every module, then let the model select

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

[Choose the modules to start with a model before asking their commands](2026-12-05-choose-the-modules-to-start-with-a-model-before-asking-their-commands.md)
put the selection first: a model chooses the modules that start (`runnable`), and the commands are asked only for
those. The code does the opposite. `script_discovery.assist` asks `commands` for every unit of the graph
(`commands.ensure`, `commands._physical`), and `runnable.units`, which would narrow them, has no caller in `daodan/`.
A selection made first decides with less than there is to know: a module the model wrongly calls not startable
loses its commands before anyone has seen them.

The owner's rule of 12 December 2026: the code is right. First everything possible is gathered, then the model
evaluates, filters and organizes it.

## Decision

- **Gather first.** The `commands` task is asked for every unit of the module graph. No selection stands before it.
- **Select after.** The model's judgement comes over what was gathered. It filters and orders modules and their
  commands by whether the module starts, how useful it is to watch, its surface and its kind
  (`module_taxonomy`). It removes nothing from the record: what it sets aside stays there with the reason.
- `runnable` is that judgement on modules. It keeps its input, its output and its rule that code decides nothing
  ([Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)).
- The gates of the earlier ADR measure the selection wherever it stands: at least 90% of the labelled modules of
  interest kept, at least 25% fewer irrelevant ones, and no project loses a start.

## Alternatives considered

- Selection before the commands, as the earlier ADR decided: rejected by the owner. It saves calls, and pays for
  them with commands lost on a wrong judgement.
- No selection at all: rejected. Starts given for libraries and support units lower the cleanliness of what the
  dynamic step runs.

## Consequences

- More calls to the model than a selection made first: one `commands` request per unit.
- Not in code yet: nothing in the pipeline applies the selection after the commands. `runnable` runs from
  `daodan delegate runnable`, its record classifies modules in the map (`visual.build_envelope`), and
  `run_and_observe` plans from every command gathered.
- A wrong judgement costs an order or a filter that a person can read and undo, never a command that was not asked.

## Evidence

- [`daodan/core/script_discovery/__init__.py`](../../daodan/core/script_discovery/__init__.py), `assist`
- [`daodan/core/delegated_tasks/commands.py`](../../daodan/core/delegated_tasks/commands.py), `_physical`
- [`daodan/core/delegated_tasks/runnable.py`](../../daodan/core/delegated_tasks/runnable.py), `units`
- [`benchmarks/box-context/starts-and-tests.md`](../../benchmarks/box-context/starts-and-tests.md)

## Related

- [Choose the modules to start with a model before asking their commands](2026-12-05-choose-the-modules-to-start-with-a-model-before-asking-their-commands.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Ask the commands task only for the starts and tests the dynamic step runs](2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md)
