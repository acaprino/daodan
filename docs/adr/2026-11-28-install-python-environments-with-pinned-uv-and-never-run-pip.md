# Install Python environments with pinned uv, and never run pip

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

Python projects declare their dependencies in `uv.lock`, `poetry.lock`, requirements files or `pyproject.toml`.
To resolve, pip builds source distributions, which runs the packages' build scripts. On 28 November 2026 Daodan
measured readers for local dependencies. `pip install --dry-run --report` was rejected as a reader because it
builds sdists and so runs project code. `pip-requirements-parser` was chosen in its place. Several of Daodan's own
tools also need a Python environment: Poetry, tox and Conan.

## Decision

- uv installs the Python environments in the container. Daodan's own uv is pinned and checked by sha256
  (`preparation.base.UV`, version 0.11.28). A project whose lock names its manager (`uv.lock`, `poetry.lock`)
  restores with that manager (`python.PROJECT_MANAGERS`), at the release
  [Resolve project toolchains in Kiri and use the latest stable release by default](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
  resolves; Daodan's own uv prepares everything else. uv handles:
  - `uv sync --locked` for `uv.lock`.
  - `uv venv` plus `uv pip install` for requirements files, or for a `pyproject.toml` without a lock
    (`preparation/python.py` `RESTORES`).
  - The environments of Daodan's Python tools: `POETRY_NEED`, `tox.NEED`.
  - The requirements graph, with `uv pip compile --universal` (`premap/uv_pip.py`).
- Daodan never runs pip's command line:
  - Requirement files are read with `pip-requirements-parser` (`premap/requirements.py`).
  - The packages installed in an environment are read from its `.dist-info` records
    (`indexers/python._packages`), not from `pip show`.
- On the host, Daodan's uv (`engine_tools.uv_binary`) only builds the inert, wheel-only environment that step 2
  uses to parse newer syntax (`engine_tools.python_environment`). No package build script runs there.
- Poetry itself restores a Poetry project (`poetry install --no-root`, with Poetry 2.5.0 installed by uv). Poetry also
  resolves the lock (`premap/poetry.py`, `poetry show`).
- A VCS requirement that fails is retried without it, through uv's `--no-install-package` or `--overrides`
  (`base.WITHOUT`).
- Poetry has no such retry. Poetry 2.5.0 cannot install a lock minus one package: `install` filters only by group,
  and `export` is a plugin that is not included. The failure is a `restore_failed` gap.

## Alternatives considered

- pip's own command line: not run, for safety and speed (the pip card). As a reader, `install --dry-run --report`
  builds sdists and so runs project code; `show` is replaced by the `.dist-info` records.
- A retry without VCS requirements for Poetry: not possible with Poetry 2.5.0.

## Consequences

- Daodan's pinned uv builds every Python environment and every Python tool, except a project's own environment
  where its lock names the manager.
- A Poetry project whose VCS dependency cannot be installed has no environment, where a uv or pip project would
  have one without that package.

## Evidence

- [uv](../reference/build-tools/uv.md), [pip](../reference/build-tools/pip.md), [Poetry](../reference/build-tools/poetry.md)
- [Pre-map tools survey](../research/stack-project-model-tools.md)
- [JavaScript and Python on real projects](../../benchmarks/tool-coverage/javascript-and-python.md)
- [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py),
  [`tests/test_codebase_map_local_deps.py`](../../tests/test_codebase_map_local_deps.py),
  [`tests/test_codebase_map_premap_uv_pip.py`](../../tests/test_codebase_map_premap_uv_pip.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
