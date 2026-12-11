# Bind extension evidence to inventoried files and read every inventoried manifest

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

Technologies are recognized by stack-analyser, Specfy's tool, through the owner's fork `acaprino/stack-analyzer-daodan`
at the release pinned in `stack_analyser.VERSION` (`daodan/core/stack_analyser.py`, [Recognize technologies only with the pinned stack-analyser fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md)). In the design approved on
2026-11-21 languages belonged to go-enry, so Daodan dropped from the fork's result every technology recognized only by
a file extension ([spec of 2026-11-21, line 81](https://github.com/acaprino/daodan/blob/96d4dc12c/docs/specs/2026-11-21-stack-dal-fork.md#L81)).

On 2026-11-27 `list_files` (pipeline step 1) took over language detection, and `recognize_stack` (step 3) became an
input of `find_modules` (step 4), which chooses its build-tool sources from the tools the stack names. The extension
filter then kept manifests already in the inventory from being read: of 37 corpus cases with a Python build manifest
in a module, six did not select the `python-build` reader, and two of them (`[project.scripts]` in `pyproject.toml`)
lost a declared start.

## Decision

- The fork recognizes the technologies. When it reports a file extension and a folder (or file), Daodan binds the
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
- The binding relies on the pinned fork reporting the suffix (compound and case-sensitive) and the cited folder or
  file; raising `stack_analyser.VERSION` must keep that evidence.
- A source absent from `build-tools.json` runs on every project. A listed source runs only when the stack names one of
  its tools, and always when the stack did not run (`tools` is `null`).
- `python-build` turns each script of `[project.scripts]`, of Poetry's `[tool.poetry.scripts]` and of
  `[project.gui-scripts]` (on the `desktop` surface) into a start of its folder.

## Evidence

- [benchmarks/box-context](../../benchmarks/box-context/README.md), section «Perché un bisogno manca»: the six cases
  before the fix and the rerun after it (Python evidenced by a file in 6 of 6, `python-build` selected in all, the
  starts `pysemver` and `elia` reach the classifier with their `pyproject.toml#project.scripts.*` provenance).
- [docs/upstream-gaps.md](../upstream-gaps.md): the row of the stack-analyser fork.

## Related

- [Recognize technologies only with the pinned stack-analyser fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md)
- [Recognize the stack first, from the inventory alone](2026-11-27-recognize-the-stack-first-from-the-inventory-alone.md)
- [Build the pre-map from the build tools' own models](2026-11-14-build-the-pre-map-from-the-build-tools-own-models.md)
