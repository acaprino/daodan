# Make each build unit a module, keep loose files in one virtual module, and classify modules on four orthogonal axes with a deterministic key

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

A module carried one scalar `type` that mixed four questions: is the unit part of the product, what role it has, which
user interfaces it offers, and whether it starts. One of its values, `engine`, overlapped `service` and `worker`. In
monorepos several units share a name across folders, or a folder across ecosystems, so a name could not identify a unit
to a model or in the corpus references. Prompts, the `runnable` and `commands` delegated tasks and the corpus verifiers
each kept their own lists.

A `Dockerfile` says how code is packaged and started, not what code there is: the owner's choice of 12 December 2026 is
that a `Dockerfile` alone is not a module of the map. Files that lie outside every build unit still have to stay on the
map, to be read, linked and reviewed.

## Decision

- A physical module (`module_derive.PHYSICAL`) is a build unit, or the one virtual `source-tree` below. A build unit
  is one that a host reader of `build_units._read_units` (`READERS`, `SUFFIX_READERS`, `*.tf.json`) reads from its
  manifest, or one that a build tool's model gives the pre-map (`module_derive.enrich_with_premap`,
  `PREMAP_KIND_ECOSYSTEM`). A manifest the snapshot's walk leaves out (`tree_scope.Perimeter`: a dependency folder such
  as `vendor/` or `node_modules/`, a path Git ignores) makes none. A folder without a build unit is not a module: a grouping
  parent, a folder of loose files, a CMake, Meson or Make folder without a target or project of its own. Manifests of one ecosystem family in one folder are one
  unit (`module_derive._merge_units`, keyed by folder, `build_units._family` and a project file's own slot); different
  families, independent project files and model targets in one folder stay distinct units.
- A runtime file (`module_derive._is_runtime_file`: a `Dockerfile` or `*.Dockerfile`, a Compose file, a
  `requirements*.txt`) is never a module of its own: no reader of `build_units.READERS` makes a unit of it, and
  `enrich_with_premap` leaves out a pre-map unit known only from requirements files. It belongs to the physical module
  whose folder holds it at the most specific path (`modules.owners_of`).
- Where the root holds no build unit and some file with a language, or a runtime file, lies outside every build unit,
  those files form one module of provenance `virtual` and kind `source-tree` at `.`, with the build units' folders in
  its `excluded` (`module_derive._virtual_source_tree`). `enrich_with_premap` drops it when a model unit takes the root
  or it no longer holds such a file.
- A physical module is classified on four orthogonal axes, defined once in `daodan/core/module_taxonomy.py` and checked
  together by `validate_module_classification`:
  - `category`: `module` (product code) or `support` (outside product flows);
  - `kind`: `MODULE_KINDS` (`app`, `service`, `worker`, `cli`, `library`, `plugin`) or `SUPPORT_KINDS` (`workspace`,
    `config`, `tooling`, `test`, `benchmark`, `example`, `docs`);
  - `surfaces`: values of `registry_build.SURFACES`; at least one exactly when the unit is a `module` `app`, and then
    every surface the unit really targets; empty otherwise;
  - `runnable`: true exactly for a `module` whose kind is `app`, `service`, `worker` or `cli` (`expected_runnable`).
- The classification is a model's: the `runnable` delegated task (`runnable.VERSION` 10) sends one row per physical
  module, a unit once (`runnable._rows`), and asks for the four axes (`runnable.SYSTEM`, `runnable.OUTPUT`); `runnable.check` keeps the model's words and
  marks a contradiction `box_module_inconsistent`. `modules.json` carries none of the four axes: its `kind` is the
  build reader's or the model's (`npm-package`, `cargo-crate`), or `source-tree`.
- `engine` is not a kind: `runnable.SYSTEM` asks for `service` (a headless API, backend, daemon or proxy) or `worker` (a
  background job, queue consumer or helper) in its place, and `from_legacy_type` returns `None` for it.
- `unit_key(name, root, tool, all_units=...)` gives each unit a deterministic key: its `name`; `name@root` for a name
  repeated across folders; `name@root@tool` for a name repeated across ecosystems in one folder; `root` or `root@tool`
  for an unnamed unit. A model is told of a unit and answers by its key (`commands.unit`); `duplicate_unit_identities`
  reports collisions, and the corpus verifiers resolve a module reference only when it is unambiguous
  (`real_references._lookup_ref`).
- The edges between modules of the corpus references (`module_edges` of `graph.json`) have 18 closed kinds
  (`MODULE_EDGE_KINDS`), checked by `real_references.strict_shape`. `modules.json` keeps its own: `declares`,
  `contains`, `imports`, `calls`, `uses`.
- Code that needs the vocabulary imports it instead of keeping its own list: `delegated_tasks/runnable.py` (schema and
  check), `delegated_tasks/commands.py` (`unit_key`), `project_rows.py` (`from_legacy_type`) and the corpus verifiers in
  `tests/references/`; the prompts (`runnable.SYSTEM`, `commands.SYSTEM`) write the same words out.

## Alternatives considered

- The scalar `type`: rejected; one value cannot state role, surfaces and runnability without contradictions.
- Keeping `engine`: rejected; it had no meaning that `service` or `worker` does not cover.
- One surface per app: rejected; a multiplatform app (web, Android, iOS) would hide the surfaces it really targets.
- Units cut from folder names or responsibilities: rejected; logical modules live in `codebase-modules.json` and in the
  system map, separate from build units
  ([Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)).
- A lone `Dockerfile` as a unit: rejected by the owner; an image is how code runs, not code of its own.
- Loose files left out of every module: rejected; files the map does not hold cannot be read, linked or reviewed.

## Consequences

- A unit is classified for what it is even when Daodan cannot start or test it; that inability is a gap with its cause
  (`commands.SYSTEM`, `commands.LABELLED_GAPS`).
- The boundary cases between kinds (a documentation site with a preview server, a workspace root, a library with an
  accessory command line, a multiplatform app, an internal build plugin) are written out in `runnable.SYSTEM`.
- A workspace root never has starts of its own: commands that start other modules belong to the whole system or to the
  modules they start (`commands.SYSTEM`).
- A project of scripts and a `Dockerfile` has one module, the virtual `source-tree`, with the `Dockerfile` among its
  files.
- The images a `Dockerfile` builds are read by the pre-map (`premap/dockerfile.py`: `docker_builds` facts and `image`
  starts), not by the module graph; the `runnable` task lists each image among the entries of the module that holds
  its `Dockerfile` (`runnable._images`).
- At the module level of a flow, a file held only by the `source-tree` belongs to no module (`flows.file_modules`).

## Evidence

- [04 · `find_modules`, «Canonical module taxonomy (`module_taxonomy.py`)»](../architecture/steps/04-find-modules.md#canonical-module-taxonomy-module_taxonomypy)
- [`docs/concepts/modules.md`](../concepts/modules.md), «The build unit», «Identity: `id` and `unit_key`»,
  «Classification: `category`, `kind`, `surfaces`, `runnable`»
- [`benchmarks/box-context/runnable-taxonomy.md`](../../benchmarks/box-context/runnable-taxonomy.md)
- [`daodan/core/module_taxonomy.py`](../../daodan/core/module_taxonomy.py)
- [`daodan/core/module_derive.py`](../../daodan/core/module_derive.py), `_is_runtime_file`, `_virtual_source_tree`,
  `_merge_units`, `enrich_with_premap`
- [`daodan/core/build_units.py`](../../daodan/core/build_units.py), `READERS`

## Related

- [Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
