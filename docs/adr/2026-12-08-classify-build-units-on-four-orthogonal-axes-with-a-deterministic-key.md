# Classify build units on four orthogonal axes, with a deterministic unit key

- **Status:** Accepted, partially superseded by [Keep a lone Dockerfile a runtime file, and loose files in one virtual module](2026-12-12-keep-a-lone-dockerfile-a-runtime-file-and-loose-files-in-one-virtual-module.md)
- **Date:** 2026-12-08

## Context

A module carried one scalar `type` that mixed four questions: is the unit part of the product, what role it has, which
user interfaces it offers, and whether it starts. One of its values, `engine`, overlapped `service` and `worker`. In
monorepos several units share a name across folders, or a folder across ecosystems, so a name could not identify a unit
in module edges, commands and entry points. Prompts, the `runnable` and `commands` delegated tasks and the corpus
verifiers each kept their own lists.

## Decision

- A module is a build unit: a real tracked build manifest of a build ecosystem, owned by the analysed project. The only
  exception is a standalone `Dockerfile` that builds a product image in a folder with no other manifest. Loose folders,
  empty grouping parents, vendored code, fixtures and templates, and CMake, Meson or Make subdirectories without an
  artifact of their own stay folders. Manifests of one ecosystem and one target in one folder are one unit; different
  ecosystems or named targets in one folder stay distinct units.
- A unit is classified on four orthogonal axes, defined once in `daodan/core/module_taxonomy.py` and checked together
  by `validate_module_classification`:
  - `category`: `module` (product code) or `support` (outside product flows);
  - `kind`: `MODULE_KINDS` (`app`, `service`, `worker`, `cli`, `library`, `plugin`) or `SUPPORT_KINDS` (`workspace`,
    `config`, `tooling`, `test`, `benchmark`, `example`, `docs`);
  - `surfaces`: values of `registry_build.SURFACES`; at least one exactly when the unit is a `module` `app`, and then
    every surface the unit really targets; empty otherwise;
  - `runnable`: true exactly for a `module` whose kind is `app`, `service`, `worker` or `cli` (`expected_runnable`).
- `engine` is not a kind. A daemon or local core is a `service` when it answers requests (RPC, IPC, LSP, network) and a
  `worker` when it processes background jobs; `from_legacy_type` returns `None` for `engine`.
- `unit_key(name, root, tool, all_units=...)` gives each unit a deterministic key: its `name`; `name@root` for a name
  repeated across folders; `name@root@tool` for a name repeated across ecosystems in one folder; `root` or `root@tool`
  for an unnamed unit. References between modules never use an ambiguous name; `duplicate_unit_identities` reports
  collisions.
- Edges between modules have 18 closed kinds (`MODULE_EDGE_KINDS`).
- Code that needs the vocabulary imports it instead of keeping its own list: `delegated_tasks/runnable.py` (schema and
  check), `delegated_tasks/commands.py` (`unit_key`), `project_rows.py` (`from_legacy_type`) and the corpus verifiers in
  `tests/references/`; the prompts write the same words out. The `runnable` task asks a model for the four axes;
  `runnable.check` keeps the model's words and marks a contradiction `box_module_inconsistent` ([Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)).

## Alternatives considered

- The scalar `type`: rejected; one value cannot state role, surfaces and runnability without contradictions.
- Keeping `engine`: rejected; it had no meaning that `service` or `worker` does not cover.
- One surface per app: rejected; a multiplatform app (web, Android, iOS) would hide the surfaces it really targets.
- Units cut from folder names or responsibilities: rejected; logical modules live in `codebase-modules.json` and in the
  system map, separate from build units ([Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)).

## Consequences

- A unit is classified for what it is even when Daodan cannot start or test it; that inability is a gap with its cause.
- Ten boundary rules verified on the corpus (documentation sites, workspace roots, libraries with an accessory binary,
  multiplatform apps, internal build plugins) settle the doubtful cases.
- A workspace root never has starts of its own: commands that start other modules belong to the whole system or to the
  modules they start.
- The `runnable` prompt moved to this schema with version 9 and 10; version 10 is in force (`runnable.VERSION`).

## Evidence

- [04 · `find_modules`, «Canonical module taxonomy (`module_taxonomy.py`)»](../architecture/steps/04-find-modules.md#canonical-module-taxonomy-module_taxonomypy)
- [`docs/concepts/modules.md`](../concepts/modules.md), «The build unit», «Identity: `id` and `unit_key`»,
  «Classification: `category`, `kind`, `surfaces`, `runnable`»
- [`benchmarks/box-context/runnable-taxonomy.md`](../../benchmarks/box-context/runnable-taxonomy.md)

## Related

- [Keep a lone Dockerfile a runtime file, and loose files in one virtual module](2026-12-12-keep-a-lone-dockerfile-a-runtime-file-and-loose-files-in-one-virtual-module.md)
- [Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
- [Choose the modules to start with a model before asking their commands](2026-12-05-choose-the-modules-to-start-with-a-model-before-asking-their-commands.md)
