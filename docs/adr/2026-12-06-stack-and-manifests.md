# Bind extension evidence to inventoried files and read every inventoried manifest

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

Daodan's [internal stack recognizer](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
is based on Specfy's stack-analyser. In the design approved on 2026-11-21 languages belonged to go-enry,
so Daodan dropped from the recognizer's result every technology recognized only by
a file extension ([spec of 2026-11-21, line 81](https://github.com/acaprino/daodan/blob/96d4dc12c/docs/specs/2026-11-21-stack-dal-fork.md#L81)).

On 2026-11-27 `list_files` (pipeline step 1) took over language detection, and `recognize_stack` (step 3) became an
input of `find_modules` (step 4), which chooses its build-tool sources from the tools the stack names. The extension
filter then kept manifests already in the inventory from being read: of 37 corpus cases with a Python build manifest
in a module, six did not select the `python-build` reader, and two of them (`[project.scripts]` in `pyproject.toml`)
lost a declared start.

## Decision

- When the recognizer reports a file extension and a folder (or file), Daodan binds the
  result to an inventoried file in that folder bearing that suffix. The file must be inside the analysis perimeter, and
  its content classification (the inventory's language) must agree with the extension. The file's path attributes the
  technology to the module that holds it (`stack_recognition._extension_sites`, `stack_recognition._signs`).
- A manifest present in the inventory is enough to read the declarations it holds. For Python packaging,
  `python-build` (`daodan/core/premap/python_build.py`) reads the supported manifests even when the stack result lacks
  `python`: it is not listed in `daodan/data/build-tools.json`, so it runs on every project.
- The classifier (the `runnable` delegated task) receives the names of the declared starts, and the pre-map keeps their
  provenance in `declared_in` (for example `pyproject.toml#project.scripts.<name>`).
- The stack still selects the sources listed in `build-tools.json` (`premap._chosen`, a `CatalogRouter` over
  `premap.BUILD_TOOLS`).

## Alternatives considered

- Keep dropping technologies found only by extension: rejected; the rule was made when go-enry owned languages, and it
  hid inventoried manifests from their readers.

## Consequences

- An extension sign whose matching files are all excluded, or classified by content as another language, is dropped.
  A cited folder with no inventoried file of that suffix counts in the `evidence_outside_snapshot` gap.
- The binding relies on the recognizer reporting the suffix (compound and case-sensitive) and the cited folder or
  file. Updating the package must preserve that evidence.
- A source absent from `build-tools.json` runs on every project. A listed source runs only when the stack names one of
  its tools, and always when the stack did not run (`tools` is `null`).
- `python-build` turns each script of `[project.scripts]`, of Poetry's `[tool.poetry.scripts]` and of
  `[project.gui-scripts]` (on the `desktop` surface) into a start of its folder.

## Evidence

- [benchmarks/box-context](../../benchmarks/box-context/python-starts.md): the six cases
  before the fix and the rerun after it (Python evidenced by a file in 6 of 6, `python-build` selected in all, the
  starts `pysemver` and `elia` reach the classifier with their `pyproject.toml#project.scripts.*` provenance).
- [Updating the stack recognizer from Specfy](../upstream-gaps.md#updating-the-stack-recognizer-from-specfy).

## Related

- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
