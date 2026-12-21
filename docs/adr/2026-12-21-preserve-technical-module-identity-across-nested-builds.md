# Preserve technical module identity across nested builds

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

A library may be usable on its own, be a member of a larger build and register plugins
of its own. Flattening that structure hides who registers each plugin. Inferring membership
from paths includes unrelated packages. A functional responsibility can span pieces of
several packages or coincide with exactly one.

Names repeat across folders and ecosystems. A single type cannot express a unit's role,
user interfaces and ability to start. Loose files still need an owner for reading and review.

## Decision

### Identify units and direct membership

A technical module can be built, run or used as a unit. Independent use includes a
library's public interface. A technical module can contain other technical modules at
any depth. A parent's role and its children's identities are separate facts.

- `daodan/core/build_units.py` (`_read_units`) reads supported declarations.
  `daodan/core/module_derive.py` (`enrich_with_premap`) incorporates the tools' models.
  `_merge_units` combines manifests by directory, ecosystem family and project slot.
  Different families, independent project files and model targets can share a folder.
- Record direct membership as `contains` with its evidence. Preserve the intermediate
  module in a nested build. A dependency is a separate `declares` fact. Neither a shared
  folder nor an indirect path through a child registers a direct member.
- A root can supply a usable development environment or orchestrate other units.
  Establish that role from what the project configures. A pinned tool version or an
  empty lockfile importer alone cannot identify its members. Retain the gap when the
  manager cannot supply its model.
- `modules.owners_of` uses the most specific physical scope. Each parent excludes the
  child directories from its own file set. A dependency's provenance does not determine
  its authorship or remove its source files from consideration.
- A Dockerfile, Compose file or requirements list alone supplies runtime evidence.
  A resolved Compose service can be a unit without owning the directory containing
  the Compose file. `module_derive._technical_units` requires adjacent Python source
  for an unnamed project known only from requirements. A Terraform configuration
  can stand alone without a local module call.
- When no build unit owns the root, `module_derive._virtual_source_tree` groups loose
  language and runtime files under one virtual `source-tree` at `.`. A model that supplies
  a root unit or leaves no such files removes the fallback. The structural value
  `nature: virtual` can also describe a workspace. It implies no functional boundary.

### Keep responsibilities separate

Functional modules group whole units or parts of them by responsibility. Workflows,
work cards and semantic analysis supply context for these boundaries.
`module_derive._declared_modules` reads explicit declarations and proposals.
`_verified_module` resolves their members against the snapshot. Even when a functional
boundary coincides with a technical one, it does not change file ownership or add
another build unit. This decision does not imply automatic discovery of every workflow.

### Give each unit one key and one classification

`daodan/core/module_taxonomy.py` owns `unit_key`. A unique name suffices. Disambiguate
by `name@root`, then `name@root@tool`. An unnamed unit uses `root` or `root@tool`.
`commands.unit` uses those keys. `duplicate_unit_identities` reports collisions and
`real_references._lookup_ref` accepts only unambiguous references.

The delegated task in `daodan/core/delegated_tasks/runnable.py` (version 10) sends a
single row per physical unit through `_rows`. The model classifies it on four axes,
checked together by `validate_module_classification`.

| Axis | Rule |
| --- | --- |
| `category` | `module` for product code or `support` for supporting units. A technical parent can have either role. |
| `kind` | Use `MODULE_KINDS` for product code and `SUPPORT_KINDS` for support. |
| `surfaces` | Report every applicable `registry_build.SURFACES` value for an app and an empty list for all other units. |
| `runnable` | `expected_runnable` is true exactly for product apps, services, workers and CLIs. |

`runnable.check` keeps the model's answer and reports contradictions as
`box_module_inconsistent`. The graph's `kind` identifies the structural unit, such as
`npm-package` or `source-tree`. Consumers share the taxonomy, including
`delegated_tasks/commands.py`, `project_rows.py` and the reference verifiers.
The corpus uses the 18 `MODULE_EDGE_KINDS` checked by `real_references.strict_shape`.
The module graph uses `contains`, `declares`, `imports`, `calls` and `uses`.

## Alternatives considered

- Flatten every build into root and leaves. This loses the intermediate build's own members.
- Treat every enclosing directory as a technical parent. Directory layout cannot establish registration.
- Split build units by inferred responsibilities. This makes file ownership depend on a semantic interpretation.
- Keep a scalar type or allow only one surface. These lose information for multi-platform apps.
- Keep `engine`. A service or worker describes the role more precisely. `from_legacy_type` returns `None` for it.
- Promote a Dockerfile alone or omit loose files. Packaging alone supplies no independent project, and loose code needs review.

## Consequences

- A pure support workspace has no start of its own. Commands that launch children belong
  to those children or the system. A root with product code or a process of its own is
  classified by what it does. An unavailable start or test remains a gap.
- A project consisting only of scripts and a Dockerfile retains its virtual source tree.
  `premap/dockerfile.py` supplies image and build facts. `runnable._images` associates
  images with their owner. `flows.file_modules` leaves files owned only by the fallback
  outside the module level of a flow.
- Extra memberships require independent review. The Terraform reader can record a local
  call as both a dependency and membership. The uv model also reports local directory
  packages as members. The reference can record only the dependency for these same pairs.

## Evidence

- [Direct memberships and nested parents across 15 projects](../../benchmarks/module-discovery/w2/README.md#technical-parents)
- [Module identity, ownership and classification](../concepts/modules.md)
- [Classification benchmark](../../benchmarks/box-context/runnable-taxonomy.md)
- [Controlled nested build with registration removed](../../tests/test_w2_modules.py)
- [Build model and taxonomy](../architecture/steps/04-find-modules.md#canonical-module-taxonomy-module_taxonomypy)
- [Module derivation](../../daodan/core/module_derive.py)
- [Taxonomy](../../daodan/core/module_taxonomy.py)
- [Build unit readers](../../daodan/core/build_units.py)

## Related

- [Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
- [Read Node workspaces with the project's package manager](2026-12-21-read-node-workspaces-with-the-projects-package-manager.md)
- [Keep bundled sources and their links in the analysis](2026-12-21-keep-bundled-sources-and-their-links-in-the-analysis.md)
