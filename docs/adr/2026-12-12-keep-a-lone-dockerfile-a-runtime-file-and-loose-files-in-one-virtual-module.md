# Keep a lone Dockerfile a runtime file, and loose files in one virtual module

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

[Classify build units on four orthogonal axes, with a deterministic unit key](2026-12-08-classify-build-units-on-four-orthogonal-axes-with-a-deterministic-key.md)
names one exception to "a module is a build unit": a standalone `Dockerfile` that builds a product image in a folder
with no other manifest. It also says that loose folders stay folders. The code does neither. No reader makes a unit
of a `Dockerfile` (`build_units.READERS`); it is a runtime file of the module around it
(`module_derive._is_runtime_file`). The source and runtime files that lie outside every unit become one `virtual`
module of kind `source-tree` at the project's root (`module_derive._virtual_source_tree`).

The owner's choice of 12 December 2026: a `Dockerfile` alone is not a module of the map.

## Decision

- A `Dockerfile` is never a build unit. It says how something is packaged and started, and belongs, as a runtime
  file, to the module whose folder holds it.
- The source and runtime files that lie outside every build unit form one `virtual` module of kind `source-tree` at
  the project's root, so that they stay in sight on the map. A folder of loose files is not a module of its own.
- The rest of the earlier ADR holds: a module is a build unit, classified on the four axes, with its unit key.

## Alternatives considered

- A lone `Dockerfile` as a unit: rejected by the owner. An image is how code runs, not code of its own.
- Loose files left out of every module: rejected. Files the map does not hold cannot be read, linked or reviewed.

## Consequences

- A project of scripts and a `Dockerfile` has one module, the virtual `source-tree`, with the `Dockerfile` among its
  runtime files.
- The images a `Dockerfile` builds are read by the pre-map (`premap/dockerfile.py`), not by the module graph.

## Evidence

- [`daodan/core/module_derive.py`](../../daodan/core/module_derive.py), `_is_runtime_file`, `_virtual_source_tree`
- [`daodan/core/build_units.py`](../../daodan/core/build_units.py), `READERS`

## Related

- [Classify build units on four orthogonal axes, with a deterministic unit key](2026-12-08-classify-build-units-on-four-orthogonal-axes-with-a-deterministic-key.md)
