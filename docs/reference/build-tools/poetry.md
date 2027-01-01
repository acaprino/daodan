# Poetry

Poetry is a Python build tool and package manager (`pyproject.toml` with `[tool.poetry]`, and `poetry.lock`). Family:
[Python](families/python.md). It is the one manager of the family that restores its own environment: Poetry runs
`poetry install`, and uv only installs Poetry itself.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | Static read, model in the container, command nodes, restore, index (step 5), tests and starts (step 7) |
| Official site | [python-poetry.org](https://python-poetry.org/) |
| Project version | [mise](mise.md) installs the declared release or the latest stable release. |
| Trigger files | A `poetry.lock` beside a `pyproject.toml` |
| `build-tools.json` gate | `"poetry": ["poetry"]` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 3 `recognize_stack` | Host | As the [family](families/python.md#recognition-step-3) | The `poetry` source is enabled |
| 3 `recognize_stack` | Host | Reads the releases of `poetry.lock` and the groups that Poetry 2, and Poetry before 1.5, write there | [`lockfiles`](../../architecture/steps/03-recognize-stack.md#lockfiles) |
| 4 `find_modules` | Host | The family's readers read `[tool.poetry]`: `packages[].from`, `source`, `scripts`, the dependency tables | `source_roots`, `registries`, `starts`, `tests`; command nodes for `[tool.poetry.scripts]` |
| 4 `find_modules` | Host | Reads from `poetry.lock` where each package comes from, and the `priority` of each `source` | `package_origins` |
| 4 `find_modules` | Container | In each folder with a `poetry.lock`, Poetry prints its own resolution of the lock, creating no environment | One `package_graphs` entry (`pypi`) per folder |
| 5 `link_calls` | Container | The wheel-only environment uses the lock's registry pins and markers, skipping Git, directory, file and URL sources. The rest follows the [family](families/python.md#the-index-step-5) | The environment `scip-python` reads |
| 7 `run_and_observe` | Container | `poetry install` restores the folder; Poetry names the interpreter | Poetry's own virtual environment |

## Commands Daodan runs

Step 4, with `POETRY_VIRTUALENVS_CREATE=false`, `POETRY_NO_INTERACTION=1` and `NO_COLOR=1`:

```sh
poetry show --format json --all --why         # every locked package, its version, what requires it
poetry show --format json --all --top-level   # the packages the project itself requires, every group
```

For a Poetry project, `poetry.lock` selects the installer. Without a declaration for the installer,
`mise latest poetry` resolves the release in Kiri before the restore.

Step 7 (`RESTORES["poetry"]`, `python_interpreter`):

```sh
# for a module the runner prepares (`project_line`): where the path holds no Python for the project, Poetry is given
# the one uv picks for it, downloaded first when none is installed (`POETRY_PYTHON`)
uv python find --no-managed-python || poetry env use "$(uv python find)"
poetry install --no-root --no-interaction
"$(cd /work/<folder> && poetry env info -e)"   # the interpreter every later command uses
```

The editable install of the project and the pytest that Daodan brings go through `uv pip install --python` on that
interpreter, as in the [family](families/python.md#restore-restores).

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

`poetry install` prints a line for people for each operation. In the
[command line](https://python-poetry.org/docs/cli/), `--format json` exists only on commands that read.

## Code

- [`daodan/core/premap/poetry.py`](../../../daodan/core/premap/poetry.py): the step 4 source `poetry`.
- [`daodan/core/premap/python_build.py`](../../../daodan/core/premap/python_build.py),
  [`python_tests.py`](../../../daodan/core/premap/python_tests.py) and `_pyproject` in
  [`command_nodes.py`](../../../daodan/core/premap/command_nodes.py): the readers of `[tool.poetry]`.
- [`daodan/core/preparation/python.py`](../../../daodan/core/preparation/python.py): `POETRY_VERSION`, `POETRY_NEED`,
  `RESTORES["poetry"]`, `python_interpreter`, `local_entries`.
- [`python_prep.py`](../../../daodan/core/indexers/python_prep.py) and [`engine_tools.py`](../../../daodan/core/engine_tools.py)
  share the `tomllib` reader `_poetry_locked`.
- [`daodan/core/dynamic/python.py`](../../../daodan/core/dynamic/python.py): `admits`, which reads Poetry's `^` and
  `~` clauses of a stated Python.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["poetry"]`.

## Limits and known gaps

- A `poetry show` that fails, for one because `pyproject.toml` changed after the lock, is a `model_failed` gap with
  Poetry's words. Daodan does not write the lock again.
- `RESTORES["poetry"]` has no second attempt without the VCS requirements: one that cannot be installed is a
  `restore_failed` gap.
- A registry package uv cannot install from wheels at step 5 produces a `restore_failed` gap with manager `uv`.
- Without a lock, step 5 has only the names of Poetry's dependency tables (`dependencies`, `dev-dependencies`,
  `group.*.dependencies`), with no version.
- A `directory` or `file` source of `poetry.lock` whose path is absolute or leaves the copy:
  `local_dependency_refused`.
- For the tests under the recorder the interpreter is not uv's choice: mise installs the newest release that is the
  version a file names and lies in every stated range. Statements no release satisfies together are
  `python_unavailable`.

## Tests

- [`tests/test_codebase_map_premap_poetry.py`](../../../tests/test_codebase_map_premap_poetry.py)
- [`tests/test_codebase_map_preparation.py`](../../../tests/test_codebase_map_preparation.py)
- [`tests/test_codebase_map_local_deps.py`](../../../tests/test_codebase_map_local_deps.py)
- [`tests/test_codebase_map_dynamic_python.py`](../../../tests/test_codebase_map_dynamic_python.py)
- [`tests/test_real_package_build_tools.py`](../../../tests/test_real_package_build_tools.py)
- Real-project measure: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md), with the graph in
  [`results/poetry-graph.json`](../../../benchmarks/tool-coverage/results/poetry-graph.json).
