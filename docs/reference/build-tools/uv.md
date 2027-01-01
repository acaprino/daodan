# uv

uv is Astral's Python package and environment manager (`pyproject.toml` with `uv.lock`). Family:
[Python](families/python.md), where uv is also the tool that installs every other Python environment.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | Static read, model in the container, command nodes for `[project.scripts]` only (the static reader `_pyproject` of `premap/command_nodes.py`; uv's model states none), restore, index (step 5), tests and starts (step 7) |
| Official site | [docs.astral.sh/uv](https://docs.astral.sh/uv/) |
| Bundled tools | `0.11.28`: `UV` in `daodan/core/preparation/base.py` (containers), `UV_VERSION` in `daodan/core/engine_tools.py` (host), `VERSION` in `daodan/core/premap/uv.py` |
| Trigger files | A `uv.lock` beside a `pyproject.toml` |
| `build-tools.json` gate | `"uv": ["uv"]`, and `uv` among the sources of `"python"` |

## In the pipeline

Project commands and restores selected by `uv.lock` use the declared version of uv or
[the latest stable release](mise.md). Daodan keeps a separate copy to resolve Python ranges
and to prepare dependencies when the project only supplies pip requirements.

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 2 `read_code` | Host | An interpreter of the Python the project states, with no packages, to parse a file in a syntax newer than Daodan's interpreter | The file's syntax tree |
| 3 `recognize_stack` | Host | As the [family](families/python.md#recognition-step-3) | The `uv` source is enabled |
| 3 `recognize_stack` | Host | Mercury reads the releases, roots, extras and conditional links of `uv.lock` | [`lockfiles`](../../architecture/steps/03-recognize-stack.md#lockfiles) |
| 4 `find_modules` | Host | Reads from `uv.lock` where each package comes from, extras and groups included | `package_origins` |
| 4 `find_modules` | Container | Exports the lock and prints its tree, offline and without locking again | `units` (`python-project`) with `depends_on` and `registries`, `workspace` (`tool: "uv"`) |
| 5 `link_calls` | Container | Exports the lock to requirement lines for the wheel-only environment and asks its interpreter for the PEP 508 environment | The environment `scip-python` reads and the target of each lock for [dependency groups](../../architecture/services/security.md) |
| 7 `run_and_observe` | Container | `uv sync --locked` restores the environment; uv picks the [interpreter](families/python.md#which-interpreter) from the project's version file and the lock's range | `/daodan/state/venvs/<key>`, the folder's [own](families/python.md#restore-restores) |

The host uses `tool.uv.workspace` patterns in a locked project to identify which manifests to defer.
Only uv establishes the units, workspace membership and local edges for these projects. During a fast
scan, `model_not_run` explains their absence. If uv omits a selected project, check workspace membership
and refresh the lock. A project outside this scope keeps the units declared by its Python manifests.

## Commands Daodan runs

Step 4, in each folder with a `uv.lock` beside a `pyproject.toml`, with `UV_OFFLINE=1`, `UV_PYTHON_DOWNLOADS=never`
and `UV_NO_PROGRESS=1`:

```sh
uv export --frozen --all-packages --no-hashes --format pylock.toml
uv tree --frozen --depth 1 --universal
```

Step 4 reads the direct edges printed by [uv 0.11.28](https://github.com/astral-sh/uv/blob/0.11.28/crates/uv-resolver/src/lock/tree.rs).
Both a root and a dependency can appear without a version. The reader retains the local edge and
leaves the version unknown. A dependency group on a virtual root supplies no package identity for that root.

Step 5, in the container's preparation, on a copy of `pyproject.toml` and `uv.lock`:

```sh
uv export --frozen --no-build --no-emit-project --no-emit-workspace --all-groups --all-extras \
  --no-hashes --no-header --format requirements-txt --no-config
uv venv --no-config /daodan/state/venv --python <stated version or python3>
uv pip install --no-config --python /daodan/state/venv --only-binary :all: -r /daodan/state/venv/daodan-requirements.txt
```

When the install of the whole file fails, each requirement is installed alone with the same options.

Step 7, in the container's preparation (`RESTORES["uv"]`, after `export UV_PYTHON_DOWNLOADS=never UV_NO_PROGRESS=1`),
in each folder `$f`, with `$v` its environment (`v=/daodan/state/venvs/<key>`, written before each folder):

```sh
UV_PYTHON_DOWNLOADS=automatic UV_PROJECT_ENVIRONMENT="$v" \
  /usr/bin/env -u UV_FROZEN uv sync --locked --all-packages --no-install-project
# second attempt, when the project declares VCS requirements and the first fails:
... /usr/bin/env -u UV_FROZEN uv sync --locked --all-packages --no-install-project --no-install-package <name> ...
# the tests' groups and extras, declared apart:
UV_PROJECT_ENVIRONMENT=/daodan/state/venvs/<key> /usr/bin/env -u UV_FROZEN uv sync --locked \
  -q --inexact --all-packages --no-install-project [--group <g>] [--extra <e>]
```

**Example.** Cedar starts with `UV_FROZEN=1`. Only the three commands above
clear that setting for [lock validation](../../adr/2026-12-23-share-the-prepared-python-environment-within-each-module.md).
The application still receives it.

Step 2, on the host, with `--no-config --cache-dir <Daodan's shared cache>/uv`:

```sh
uv venv <shared cache>/python/<digest> --python <stated version>
```

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

uv says nothing to a program while it downloads or installs: its
[command line](https://docs.astral.sh/uv/reference/cli/) has only `--no-progress`. `uv sync --dry-run --output-format json`
lists the changes before, in a form uv calls experimental, and never how many are done.

## Code

- [`daodan/core/premap/uv.py`](../../../daodan/core/premap/uv.py): the step 4 source `uv`.
- [`daodan/core/preparation/python.py`](../../../daodan/core/preparation/python.py): `UV_NEED`, `RESTORES["uv"]`.
- [`daodan/core/preparation/base.py`](../../../daodan/core/preparation/base.py): `UV`, `UNPACK_UV`, `WITHOUT`.
- [`daodan/core/indexers/python_prep.py`](../../../daodan/core/indexers/python_prep.py): the export and the
  wheel-only environment of step 5.
- [`daodan/core/dynamic/python.py`](../../../daodan/core/dynamic/python.py): `_installs`, the interpreter request.
- [`daodan/core/engine_tools.py`](../../../daodan/core/engine_tools.py) and
  [`daodan/core/languages/python_newer.py`](../../../daodan/core/languages/python_newer.py): the host's uv.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["uv"]`, the uv of step 4.

## Limits and known gaps

- Step 4 states the local packages, their edges and the registries of the lock. The third-party releases come from
  Step 3, without the package that asks for each one: there is no `package_graphs` for a `uv.lock`.
- The edges between units come from `uv tree` alone: when it fails and the export succeeds, the units have no
  `depends_on`, and the folder carries a `model_failed` gap.
- A lock that does not match its `pyproject.toml` fails `uv sync --locked`: `restore_failed`.
- A package with no wheel is not in the step 5 environment: `restore_failed` with manager `uv`.
- A `directory`, `editable` or `path` source of `uv.lock` that is absolute or leaves the copy:
  `local_dependency_refused`.
- The host environment of step 2 is not built with less than 3 GiB free in Daodan's shared directory
  (`ENVIRONMENT_MIN_FREE`); the file then keeps its parse error with that cause.

## Tests

- [`tests/test_codebase_map_premap.py`](../../../tests/test_codebase_map_premap.py)
- [`tests/test_codebase_map_python_environments.py`](../../../tests/test_codebase_map_python_environments.py)
- [`tests/test_codebase_map_indexers_python_runs.py`](../../../tests/test_codebase_map_indexers_python_runs.py)
- [`tests/test_codebase_map_python_newer.py`](../../../tests/test_codebase_map_python_newer.py)
- [`tests/test_codebase_map_preparation.py`](../../../tests/test_codebase_map_preparation.py)
- [`tests/test_real_package_build_tools.py`](../../../tests/test_real_package_build_tools.py)
- Real-project measure: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md).
