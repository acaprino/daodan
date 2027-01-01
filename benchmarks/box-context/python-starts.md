# Starts of a Python manifest the stack does not name

Part of [box-context](README.md).

## Question

Where a project's stack names a Python build tool (`setuptools`) and not `python`, does the pre-map still read the
project's Python build manifest, and does a start declared in `[project.scripts]` reach the `runnable` task?

## Component

- `daodan/core/stack_recognition.py`: a technology the stack analyser reports by a file extension is bound to an
  inventoried file of that suffix (`_extension_sites`, `_signs`).
- `daodan/core/premap/python_build.py`: each script of `[project.scripts]`, of Poetry's `[tool.poetry.scripts]` and
  of `[project.gui-scripts]` is a start of its folder. The reader is not listed in `daodan/data/build-tools.json`, so
  it runs on every project.
- `daodan/core/delegated_tasks/runnable.py`, `given`: the starts of a module's row.

The decision is in the [ADR](../../docs/adr/2026-12-06-stack-and-manifests.md).

## Method

[measure_python_starts.py](measure_python_starts.py) ran in the retired environment.
A new run requires [conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

The script takes the six corpus cases that have a Python build manifest in a module and whose stack did not select
the `python-build` reader: `czkawka`, `python-semver`, `atuin`, `elia`, `frogmouth`, `rich` (other cases are named
after the folder). It fetches each at its pinned commit, runs the pipeline through `find_modules` with the pinned
stack analyser, and prints: the file that evidences Python, the state of the `python-build` source, the starts with
a `#project.scripts.` place, and the starts shown in the rows of `runnable`. It fails where the stack analyser did
not run.

## Decision rule

On the six commits: Python is evidenced by a file of the perimeter and the `python-build` reader is selected in all
six. For `python-semver` and `elia` the pre-map gives the starts `pysemver` and `elia` with their place in
`[project.scripts]`.

## Result

Passes. Measured in December 2026 on Modal
([run](https://modal.com/apps/alfio-caprino/main/ap-k9yxEVZBnyd7HGnP9YMW7r)); no results file is kept in `results/`.

| Measure | Result |
| --- | --- |
| Cases with Python evidenced by a file | 6 / 6 |
| `python-build` selected | 6 / 6: `ran` for `python-semver`, `elia`, `frogmouth`, `rich`; `not_needed` for `czkawka`, `atuin` |
| Declared starts in the rows of `runnable` | `pysemver` for the module `semver` (`pyproject.toml#project.scripts.pysemver`), `elia` for `elia_chat` (`pyproject.toml#project.scripts.elia`) |

## Limits

- The figures are those of the Modal run's output; the folder keeps no file to check them against.
- The scripts of `setup.py` are not read.
- Six cases, chosen because they failed.
