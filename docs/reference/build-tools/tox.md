# tox

tox runs a Python project's tests and tasks in named environments (`tox.toml`, `tox.ini`, `[tool.tox]` in
`pyproject.toml`, `[tox:tox]` in `setup.cfg`). Family: [Python](families/python.md). It is a runner, not a manager:
it has no entry in `RESTORES` and makes its own environments.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | Static read of `tox.ini` (command nodes), model in the container, its own restore (`--notest`), index through the family (step 5), tests and starts (step 7) |
| Official site | [tox.wiki](https://tox.wiki/) |
| Project version | [mise](mise.md) installs the declared release or the latest stable release. |
| Trigger files | `tox.toml`, `tox.ini`, a `pyproject.toml` with `[tool.tox]`, a `setup.cfg` with `[tox:tox]`; in one folder the first of these wins |
| `build-tools.json` gate | `tox` among the sources of `"python"`; no key of its own |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 3 `recognize_stack` | Host | As the [family](families/python.md#recognition-step-3) | The `tox` source is enabled with `python` |
| 4 `find_modules` | Container | tox prints its environments and their resolved configuration, with every factor and `{...}` substitution expanded by tox | `command_files`: one `tox run -e <env>` node per environment that has commands. `tests` includes one `tox` entry per folder with a compatible test environment and resolved dependencies for matching direct runners |
| 4 `find_modules` | Host | `command_nodes._tox` gives the declaration lines of a `tox.ini`; `python_tests` reads the `[pytest]` section and literal `python -m unittest` commands under `[testenv]` or named test environments | Lines of the nodes; `tests` entries of the runners pytest and unittest |
| 5 `link_calls` | Container | As the [family](families/python.md#the-index-step-5); tox is not run | |
| 7 `run_and_observe` | Container | The environment is made in the preparation, the tests run in the execution under the family's recorder | Observed call sites, the run's log and outcome |

The fast scan leaves environment dependencies to `tox config`. The Bash grammar reads one invocation per nonempty line.
Quoted text stays in its argument. Nested commands, compound commands and invalid quoting produce a
`model_failed` gap. A direct runner receives the dependencies of its highest-ranked compatible environment.

The `tox` entry of a folder selects one environment whose commands run pytest or unittest. The selection
prefers Python 3.13, then 3.12, then an environment named `py3`, `py`, `test`, `tests` or `unit`, then one for a later Python
(the lowest first), then any other. The Python is the `base_python` tox resolves, from the environment name's factor
or as set, read as virtualenv reads a spec, undotted or dotted, with or without an interpreter (`py311`, `python3.11`,
`pypy3.10`, `3.11`). An environment for a Python below 3.12 is never chosen. A `base_python` given as a path has no
version before tox finds that interpreter: the environment is ranked by its name.

When a folder has both a tox entry and a pytest or unittest entry, the observer runs one of them: the direct entry
when its `deps` hold no tox substitution or factor condition, unless the person chose tox; the tox entry otherwise.

## Commands Daodan runs

Kiri supplies uv for the PyPI backend. For a project without a tox constraint, `mise latest pypi:tox`
resolves the release before `mise install` prepares it.

Step 4, with `NO_COLOR=1` and `TOX_WORK_DIR=/tmp/daodan-tox-work`:

```sh
tox list --no-desc
tox config -e ALL -k commands deps extras dependency_groups description package skip_install base_python
```

Step 7, tests under the recorder (`daodan/core/dynamic/python.py`):

```sh
# preparation; `-e <env>` only when the entry's command names an environment
tox run --workdir /daodan/state/tox-work-<n> [-e <env>] --notest
# execution
env PYTHONPATH=/daodan/site:/daodan/progress DYN_ROOT=/work DYN_OUT=/daodan/out/observed-<n>-%p.json \
  timeout -s INT -k 30 3600 tox run --workdir /daodan/state/tox-work-<n> --skip-pkg-install \
  -x testenv.pass_env+=PYTHONPATH -x testenv.pass_env+=DYN_ROOT -x testenv.pass_env+=DYN_OUT \
  -x testenv.pass_env+=DAODAN_PROGRESS \
  -x testenv.pass_env+=PYTHON_CPU_COUNT,PYTEST_XDIST_AUTO_NUM_WORKERS,UV_CONCURRENT_BUILDS [-e <env>]
```

Step 7, a module's start, build or verified test that calls tox (`daodan/core/preparation/tox.py`):

```sh
# preparation, once per folder and named environment
tox run --workdir /daodan/state/tox-work/<sha256 of the folder> [-e <env>] --notest
# execution
export TOX_SKIP_PKG_INSTALL=1 TOX_OVERRIDE=testenv.pass_env+=PYTHON_CPU_COUNT,PYTEST_XDIST_AUTO_NUM_WORKERS,UV_CONCURRENT_BUILDS
export TOX_WORK_DIR=/daodan/state/tox-work/<sha256 of the folder>
```

The variables added to `pass_env` are Python's worker caps (`WORKERS`), which a module that runs tox gets as a Python
module does: tox hands a command only the variables its `pass_env` names. `TOX_OVERRIDE` is the default of `-x`.

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool): the tests are returned in step 7, the environments not yet.

- **Tests.** Under the observer, the tests inside an environment have the count of
  [pytest](../languages.md#progress-of-the-tools-without-a-card), which starts again at each environment. The module
  tests of the same step pass neither `PYTHONPATH` nor `DAODAN_PROGRESS` into the environment, so they have no count.
- **Environments.** The [hooks](https://tox.wiki/en/stable/plugin/howto.html) of a plugin hear each one install, run and
  end, and [`EnvSelector.iter()`](https://tox.wiki/en/stable/plugin/api.html) gives those of the run. The unit would be
  `tasks`. A command that names one environment with `-e` would go from 0 to 1.

## Code

- [`daodan/core/premap/tox.py`](../../../daodan/core/premap/tox.py): the step 4 source `tox`.
- [`daodan/core/premap/python_tests.py`](../../../daodan/core/premap/python_tests.py) and `_tox` in
  [`command_nodes.py`](../../../daodan/core/premap/command_nodes.py): the static readers of `tox.ini`.
- [`daodan/core/preparation/tox.py`](../../../daodan/core/preparation/tox.py): `VERSION`, `NEED`, `ENV`, `WORK`,
  `WORKERS`, `PASS_ENV`, `restores`, `module_lines`, `checks`.
- [`daodan/core/dynamic/python.py`](../../../daodan/core/dynamic/python.py): the choice between tox and a direct
  runner (`plan`, `TOX_ONLY`), and the `toxrun` function of the execution.
- [`daodan/core/test_runners.py`](../../../daodan/core/test_runners.py): `tox` among `PYTHON_RUNNERS`.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["tox"]`.

## Limits and known gaps

- The recorder needs Python 3.12 or later. An environment for an older Python has its command node and no test run.
  In the execution the interpreter is the first one found in the tox work folder, else the image's; one without
  `sys.monitoring` is a `python_too_old` gap.
- `tox config` that fails, or prints what is not INI, is a `model_failed` gap. What it prints holds what tox
  resolved, `set_env` values too, and never reaches the gap: the gap gives the end of tox's error output, else the
  number of lines printed, and the number of a line that is not INI.
- A `--notest` that fails under the recorder is a `test_dependencies_not_installed` gap; for a module it leaves a
  failure marker that fails the module's check, with a `restore_failed` gap.
- Declaration lines exist only for `tox.ini`: the nodes of the other three formats have no line, and their listing is
  marked `partial`.
- A `deps` line with a tox substitution or a factor condition is not installed for a direct pytest or unittest run:
  `test_dependencies_not_installed`.
- The variables Daodan adds to `pass_env` reach the `[testenv]` of an INI configuration and the environments that
  inherit its list. An environment that sets its own `pass_env`, or one of `tox.toml` or `[tool.tox]` (`env_run_base`),
  keeps its own list: its commands count the CPUs themselves.

## Tests

- [`tests/test_codebase_map_premap_tox.py`](../../../tests/test_codebase_map_premap_tox.py)
- [`tests/test_codebase_map_premap_python_tests.py`](../../../tests/test_codebase_map_premap_python_tests.py)
- [`tests/test_codebase_map_dynamic_python.py`](../../../tests/test_codebase_map_dynamic_python.py)
- Real-project measure: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md), with the result in
  [`results/tox-real.json`](../../../benchmarks/tool-coverage/results/tox-real.json).
