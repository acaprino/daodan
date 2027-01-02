# Python family

What [uv](../uv.md), [pip](../pip.md), [Poetry](../poetry.md) and [tox](../tox.md) share in Daodan. Each card states
only its tool's differences from this page. The step names are those of
[How Daodan works](../../../overview/how-daodan-works.md).

One rule shapes the family: every Python environment is installed by Daodan's pinned uv, and pip's command line is
never run. The reason is in the ADR
[Install Python environments with pinned uv and never run pip](../../../adr/2026-11-28-install-python-environments-with-pinned-uv-and-never-run-pip.md).

The problems met with these tools, the rule that holds today and the tests to run when one changes are in the
[tool playbook](../../tool-playbook.md#python).

## The pinned uv

uv is pinned at `0.11.28` in three places that name each other:

| Where | Constant | What it brings |
| --- | --- | --- |
| Containers | `UV` in `daodan/core/preparation/base.py`, `UV_VERSION` in `preparation/python.py` | The Linux x64 release archive with its SHA-256, unpacked once into `/daodan/state/tools` (`UNPACK_UV`) |
| Pre-map sources | `VERSION` in `daodan/core/premap/uv.py` and `premap/uv_pip.py` | The version written beside the facts the source states |
| Host | `UV_VERSION` and `UV_ASSETS` in `daodan/core/engine_tools.py` | One release asset per platform (Linux x64 and arm64, Windows x64, macOS arm64 and x64), each checked against its SHA-256; never the `uv` on the `PATH` |

Poetry (`POETRY_NEED`) and tox (`NEED` in `preparation/tox.py`) are themselves installed by this uv, each in a virtual
environment of its own under `/daodan/state/tools`.

## Recognition (step 3)

The stack analyser names the build tools of a project. `daodan/data/build-tools.json` maps each name to the pre-map
sources that may run for it; a source named there runs only when the stack found the tool, and a source it does not
name runs on every project (`BUILD_TOOLS` in `daodan/core/premap/__init__.py`).

| Stack name | Sources it enables |
| --- | --- |
| `python` | `uv`, `requirements`, `uv-pip`, `tox`, `python-tests` |
| `uv` | `uv` |
| `pip` | `requirements`, `uv-pip` |
| `poetry` | `poetry` |

The `python-build` source is not in the file and runs on every project. See
[Step 3](../../../architecture/steps/03-recognize-stack.md).

## The model (step 4)

Readers run on the host and only read files:

| Source | Module | What it states |
| --- | --- | --- |
| `python-build` | `premap/python_build.py` | `source_roots` from the build configuration (setuptools, Hatch, Poetry, PDM, uv build backend, `setup.cfg`, a literal `package_dir` passed to `setup()`), the unit's `registries`, declared dependencies for uv projects with a lock, and a start for each script of `[project.scripts]`, `[project.gui-scripts]`, `[tool.poetry.scripts]` and of the `console_scripts` and `gui_scripts` of `setup.cfg` or a literal `setup(entry_points=...)` where setuptools reads them (no other build backend; setup()'s in place of setup.cfg's; none beside a `[project]` with programs of its own; a gap beside one whose `dynamic` misses a table they fill, where setuptools 61–68 and 69 onward differ). Which of them opens a window is `script_discovery/launchers.py`'s |
| `requirements` | `premap/requirements.py` | Units, `packages` and registries from requirements files, read with `pip-requirements-parser` |
| `python-tests` | `premap/python_tests.py` | `tests` for configured or declared pytest and for literal unittest commands in a `tox.ini` command setting or a make recipe. A group, an extra or a requirements file can supply pytest dependencies. One in a dot folder only gives its packages to the suite that a configuration, another manifest or a `conftest.py` declares for the folder above the outermost dot folder. It declares no suite, and takes the place of none |

**Example.** The shop keeps `pytest` in `.github/workflows/requirements.txt`, and its Makefile runs
`python -m unittest discover -s tests`. The suite is the unittest one. In another project, `pyproject.toml` has
`[tool.pytest.ini_options]`: its suite runs with the packages of that hidden file.

The module reader uses TOML, INI and Python syntax. A single `setup()` call can supply a literal name.
A direct call at module scope can also refer to a literal assigned there before the call, when nothing else in the
file binds that name: another assignment, an augmented assignment, an import, a loop, a `global` declaration in a
function or a star import. A list, dict or set is a constant only when the file names it nowhere else outside the
call, since a method can change it. A name a function binds without `global` is its own local.
Nested calls leave variable references unresolved.
Computed names and package directories produce `not_executed` gaps with suggestions for declaring them.
A `dynamic` list in `[project]` that names `dependencies` or `optional-dependencies` produces a `not_executed` gap:
the build backend computes them. A `file:` directive in a `setup.cfg` requirements option produces a
`manifest_partial` gap that names the files.
The reader accepts complete PEP 508 requirements through `packaging`, installed with `pip-requirements-parser`.
Versions use the parser's normalized spelling and ordering. Poetry constraints keep their TOML spelling.
A malformed requirement gets a `manifest_unreadable` gap and leaves the other declarations available.

Outside the scope of a frozen uv model the module reader maps project declarations from `pyproject.toml`, including uv
workspace patterns and local dependencies. With a sibling `uv.lock`, the root and matching non-excluded
project manifests wait for uv to supply units, membership and local edges. The fast scan can still show
declared packages and scripts. Build settings and requirements files augment units supplied by uv.
The tox model alone supplies the dependencies, extras and groups of evaluated test environments,
including those for a matching direct runner.

The model sources run in Daodan's container and include `uv` (`uv export`, `uv tree`), `uv-pip` (`uv pip compile`),
`poetry` (`poetry show`) and `tox` (`tox list`, `tox config`). A command that fails is a `model_failed` gap carrying
the tool's own words. The cards give the commands. See [Step 4](../../../architecture/steps/04-find-modules.md).

## Restore (`RESTORES`)

`RESTORES` in `daodan/core/preparation/python.py` has three managers of the family `python`. A folder is a Python
environment when it holds `pyproject.toml`, `requirements.txt` or `setup.py`; the lockfile beside the manifest chooses
the manager. In a project where no folder does, each folder another requirements file speaks for is one
(`requirements-dev.txt`, `requirements/base.txt`: `requirements_only`). A requirements file in a dot folder that no
criterion names makes no folder an environment: it only serves the suite that declares it.

**Example.** The shop has its application in `app/requirements.txt` and `.ops/requirements-test.txt` at the top. Its one
environment is `app/`, and the tests at the top use it.

| Manager | Chosen by | Restore line | Hosts beside the registries |
| --- | --- | --- | --- |
| `uv` | `uv.lock` | `uv sync --locked --all-packages --no-install-project` | `releases.astral.sh` |
| `poetry` | `poetry.lock` | `poetry install --no-root --no-interaction` | none |
| `pip` | no lockfile | `uv venv` then `uv pip install -r ...` | none |

- uv and pip environments live in `/daodan/state/venvs/<key>`, the key being the first 16 hexadecimal digits of the
  SHA-256 of the folder's path (`python.venv`): one folder of its own each, so that the root's never holds another's.
  Poetry keeps its own and is asked for the interpreter (`poetry env info -e`, `python_interpreter`).
- A folder with `setup.py` or a `[build-system]` table is also installed into its environment, editable and without
  dependencies: `uv pip install -q --python <python> --no-deps -e <folder>`.
- A VCS requirement that cannot be installed: the restore of uv and pip is tried again without the project's VCS
  requirements (`without`, `/daodan/state/without-vcs.txt`) and the gap is `vcs_not_installed`. Poetry has no such
  second attempt.
- A local dependency whose path is absolute or leaves the copy is refused before the restore
  (`local_dependency_refused`); the environment is not made and its runs do not run.
- A restore that fails is a `restore_failed` gap with the manager, the folder and the matching lines of the log. So is
  one that installed a folder's root requirements file alone because its other files did not install with it: the gap
  names them, and the folder's suites run.
- A folder with requirements files of other names alone (`requirements-dev.txt`) and a CI step of its own that installs
  one of them: the suite follows that step, and a failed restore does not stop it.
- A distribution with no Linux wheel is built by the restore. For pycairo and PyGObject the Ubuntu packages their
  own guides name for that build are installed first, from APT as root, for an environment whose manifests declare
  one (`SOURCE_BUILDS`, `source_builds`). The names are the declared ones, not those a dependency brings.
- An environment that declares PyGObject also gets the package of each typelib its sources ask: the calls
  `gi.require_version("Gtk", "3.0")`, or the bare `require_version("Gtk", "3.0")`, are read from the syntax tree
  (`preparation/typelibs.py`), and the table of
  [system libraries](c-cpp.md#system-libraries-from-ubuntus-indexes) gives the package of `Gtk-3.0.typelib`. A
  typelib the table holds in no single package is a `DAODAN-LIBRARIES` line of `prepare.log`. A failed install is the
  missing tool `<distribution>@ubuntu`.

## Which interpreter

The image is `buildpack-deps:noble` at a pinned digest (`IMAGE` in `daodan/core/preparation/__init__.py`). A project
command runs on the Python that a file of its folder, or of one above, states, installed by [mise](../mise.md) before
the restore. Where none does it runs on the latest stable release.

**Example.** The shop's catalog has a `uv.lock` that holds `requires-python = ">=3.11"`. Daodan installs the newest
release of that range in the pinned uv's list, 3.14.6, and uv builds the environment of the tests on it. A catalog with
a `requirements.txt` that states no Python gets the latest stable, 3.15.3. The result of the suite records the version
it ran on.

| Case | Interpreter |
| --- | --- |
| uv folder | uv chooses as `uv sync` does: the nearest `.python-version` or `.python-versions`, else `requires-python`; it downloads one when none installed matches (`UV_PYTHON_DOWNLOADS=automatic`) |
| uv folder, tests under the recorder | The same choice. mise installs a release of what uv reads there (`_uv_reads`): the version file of the project's folder, in the range uv wrote in `uv.lock` for the whole workspace. uv finds it first on the path |
| pip folder, tests under the recorder | mise installs the newest release that is the version a file names and lies in every stated range |
| pip folder of a module the step 7 runner prepares (start, build or test, verified or not) | `UV_PYTHON_DOWNLOADS=automatic uv venv -q --seed` (`project_line`): uv chooses and may download |
| Poetry folder of a module the step 7 runner prepares | Poetry's own choice where the path holds a Python for the project (`uv python find --no-managed-python`); otherwise the one uv picks for it, downloaded when none is installed, given with `poetry env use` (`project_line`, `POETRY_PYTHON`) |
| Poetry folder, tests under the recorder | The one of the environment Poetry made (`poetry env info -e`); mise installs the stated Python as for pip |
| No environment folder | An empty environment `uv venv -q --python python3 /daodan/state/venvs/<key>`, the key of `.daodan-<n>` |
| Step 5 | The Python the unit's folder states first, as uv reads it (`stated_python`); the image's `python3` when uv cannot provide it |

Gaps: `python_too_old` (the project states a Python below 3.12, which the recorder cannot run on),
`python_unavailable` (two statements no release satisfies together, or in step 5 a stated Python the container could
not provide or did not run on). Suites under the recorder that ask different Pythons run in containers of their own.
A suite whose Python was not installed (`toolchain_unavailable`) is not started on the image's (`tests_not_started`).

In a uv folder only what uv reads counts, with one exception: a Python below 3.12 in any file above the suite is still
`python_too_old`. A version file outside the lock's range is `python_unavailable`, and uv refuses it too. For a range
the pinned list does not reach, such as `>=3.15`, the latest release goes on the path. uv takes it only if the range
admits it, else it looks for another Python or downloads one. A tox suite there gets the same Python, and tox does not
check the range.

## The index (step 5)

The analyzer is `scip-python` (`daodan/core/indexers/python.py`): release `0.6.8` with one repair, from the owner's fork
(`PACKAGE`, [decision](../../../adr/2027-01-01-install-scip-python-from-the-owners-fork.md)), and a second
Pyright, `1.1.414` (`PYRIGHT`), for the checker's pass. It declares `NEEDS_CONTAINER = True`: everything
below runs in Daodan's container, and without a container engine Python is `unavailable`. Nothing of the project runs
on the host in this step ([Run project code only in Daodan's container](../../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).

One run per outermost Python project (`premap.python_runs`), in two phases of the same container:

1. **Preparation**, behind the egress proxy. It unpacks Daodan's Node and uv, installs with npm and `--ignore-scripts`
   the package of `scip-python` the host downloaded and checked, and `pyright`, then runs `python_prep.py`. That script builds a wheel-only environment in
   `/daodan/state/venv` from the manifests the unit states: uv never builds a source distribution
   (`--only-binary :all:`), and `.pth` import lines, `sitecustomize` and `usercustomize` are removed (`_inert`). It
   writes the installed distributions, read from their `.dist-info` records, for scip-python.
2. **Execution** (`BOX`). `scip-python index .` with that environment and, unless the project configures Pyright
   itself, a `pyrightconfig.json` holding the source roots the unit states. Then `python_unbound.py` starts Pyright's
   language server (`node langserver.index.js --stdio`) over the same environment and asks its hover at every member
   the project's files read. It parses the files with `ast` and runs no project code. Its lines
   (`<index>.unbound.jsonl`) give the cause where the index names nothing at a member. This pass has 15 minutes, and
   the index is already written when it starts.

scip-python prints where it is between two files. After 180 seconds without a line (`STILL`) it is inside the types of
one file and has no option to leave them. Daodan then stops it and runs it once more with the `.pyi` files of the
installed packages moved away, as it does after an error of scip-python's own. A kill by the memory limit is not run
again. Pyright then reads the packages' sources: the functions written in Python keep their names, and a package with
compiled modules, such as numpy, loses part of its own
([measured](../../../../benchmarks/scip-indexing/README.md#python-the-types-that-never-end)). The stubs come back before
the checker's pass
([decision](../../../adr/2027-01-01-index-python-again-without-package-stubs-when-scip-python-does-not-end.md)).

**Example.** The shop's `filters.py` calls scipy's `get_window` with numpy 2.6.0, and scip-python ends with an error. It
starts again without the packages' stubs and ends in seconds. The call still leads to scipy's function, Python is
`partial`, and `library_types_unread` says why. With numpy 2.5 the first run ends and nothing of this happens.

The environment combines [pip's parsed requirements](../pip.md#in-the-pipeline) with `pyproject.toml`
(`uv export --frozen` where a `uv.lock` lies beside it, else the pins of a `poetry.lock`, else its dependency tables),
standalone `uv.lock` files, and the literal `install_requires` and `extras_require` of `setup.cfg` and `setup()`, read
on the host by the pre-map's readers (`python_manifests.setup_cfg`, `setup_keywords`, `engine_tools.python_inputs`),
where a computed value gives nothing. The indexer supplies Daodan's copy of `packaging` to validate PEP 508 declarations
in the container. Editable installs, local paths, URLs and options stay out.

| Gap | When |
| --- | --- |
| `manifest_unread` | A file the unit states that the environment does not read (a `.in` file, for one) |
| `restore_failed` (manager `uv`) | A requirement uv could not install from wheels, with uv's words |
| `python_unavailable` | See the table above |
| `library_types_unread` | The index was made without the packages' type stubs: scip-python did not end the types of one file, or ended with an error |
| `checker_not_run` | Pyright's pass ended with an error or after its 15 minutes: a member the index names nothing at keeps no cause |

See [Step 5](../../../architecture/steps/05-link-calls.md).

On the host, uv does one thing for Python, in step 2: where a file is written in a syntax newer than Daodan's own
interpreter, `languages/python_newer.py` asks `engine_tools.python_environment` for an interpreter of the stated
version, with no packages, and parses the file with it (`-I -S`, outside the project).

## Tests and apps (step 7)

The Python observer (`daodan/core/dynamic/python.py`) runs the project's tests in one container run.

- **Preparation**, with the registries and the hosts the project declares: toolchains, uv, git when the project has VCS
  requirements, each environment's restore, the tests' own dependencies (`uv sync --inexact` with `--group` or
  `--extra` in a uv folder, `uv pip install` elsewhere), the editable install, and pytest `9.1.1` (`PYTEST`) where the
  project declares pytest and its environment does not hold it (`runner_brought`).
- **Execution**, behind the run's proxy: `python -m pytest ... --continue-on-collection-errors` or
  `python -m unittest ...` with the arguments the project wrote, or `tox run` where the entry's runner is tox (see
  the [tox card](../tox.md#commands-daodan-runs)); each is stopped by an interrupt after 3600 seconds (`LIMIT`).

The command is always one the project declares: a project that declares none is a `no_test_command` gap.

A reader says [how many of the tests have ended](../../languages.md#progress-of-the-tools-without-a-card), of how many.
pytest finds it on `PYTHONPATH`, as an installed plugin. The commands of unittest and Django name it
(`counted` in `daodan/core/dynamic/python.py`): `python -m daodan_progress ...` in the place of
`python -m unittest ...`, and `--testrunner=daodan_progress.Runner` after Django's `test`.

The recorder is `daodan/core/dynamic/python_record.py`, built on `sys.monitoring` (Python 3.12 or later). It is loaded
through a `sitecustomize.py` on `PYTHONPATH`, so it starts before any project code and in subprocesses, and writes
one `observed-<run>-<pid>.json` per process. It is verified on CPython 3.12 and 3.13; a run on another version carries
a `recorder_unverified` gap. The reason for the method is in
[Observe calls with exact recorders injected through the environment](../../../adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md).

Gaps of a run: `tests_not_started`, `tests_failed`, `tests_not_collected`, `no_tests`, `tests_timeout`, `tests_killed`,
`services_unreachable`, `test_dependencies_not_installed`, `project_not_installed`. Their meanings are in
[Gap kinds](../../gap-kinds.md).

Starts, builds and the tests the plan verifies run through `daodan/core/dynamic/runner.py`, prepared by `plan` in
`preparation/python.py`: the same restores, the environment's `bin` folder first on the `PATH`, and a check that the
restore left no failure marker and that the interpreter is executable. See
[Step 7](../../../architecture/steps/07-run-and-observe.md).

## CPU and memory in the container

No Python specialist (`preparation/python.py`, `preparation/tox.py`) declares `VERSION_RULES`. The register and the
rule for adding one are in
[Version rules: how they are maintained](../../../upstream-gaps.md#version-rules-how-they-are-maintained).
The shape's CPUs (`container.shape`) reach Python's tools as worker caps: both specialists name the same ones
(`WORKERS`: `PYTHON_CPU_COUNT`, `PYTEST_XDIST_AUTO_NUM_WORKERS`, `UV_CONCURRENT_BUILDS`), each set to the CPUs the run
is pinned to (`DAODAN_CPUS`) unless the project asks fewer, because `os.cpu_count()` counts the machine's CPUs and
Python reads `PYTHON_CPU_COUNT` in its place only from 3.13. A module that runs tox gets them too; tox hands a command
only the variables of its `pass_env`, and Daodan adds the caps there (`TOX_OVERRIDE` for a module, `-x` under the
recorder; see [tox](../tox.md#commands-daodan-runs)). No parameter receives the shape's memory: these tools size
nothing by it, and the container's limit holds them (the table below).

| Run | Memory | CPUs | A process killed for memory |
| --- | --- | --- | --- |
| Step 5, scip-python | At least 2 GiB (`CONTAINER_MEMORY`), raised to what the host gives (`container.granted`); Node's heap is four fifths of that memory (`node.heap_mb`). The analyzer does not start with less than 1920 MiB free on the host (`MIN_FREE`) | The shape's CPUs (`container.granted`): the preparation and the index are pinned to them with `taskset`, and get the number in `DAODAN_CPUS` and the worker caps | The run has no index: the analyzer is `failed` with the exit code and the end of the log. The peak the kernel measured is kept as `peak_mb` |
| Step 7, tests under the recorder | At least 3 GiB (`MEMORY`), raised to what the host gives | The shape's CPUs (`container.granted`): the preparation and the tests are pinned to them with `taskset`, and get the number in `DAODAN_CPUS` | `tests_killed`: the run was killed before its time limit, with the limit it ran with in GB and the end of the tests' log |
| Step 7, a module's build, tests and start | The memory the person set for the project, else the shape of the host's free memory (`runner.shape`) | The shape's CPUs: the script is pinned to them with `taskset`, and gets the number in `DAODAN_CPUS` | `memory_limit_reached`: the kernel's count of killed processes rose during the step; the gap gives the limit, the log and, where the machine shows more CPUs than the step was given, both numbers |

The sizing rule is in
[Size project containers like a CI runner from free memory](../../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md);
the order of the analyzers and what an analyzer that runs out of memory stops is in
[Run analyzers lightest first](../../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md).

## Code

- `daodan/core/preparation/python.py`, `preparation/tox.py`, `preparation/base.py`: pins, `RESTORES`, the plan of a
  module's environment.
- `daodan/core/premap/python_build.py`, `requirements.py`, `python_tests.py`, `uv.py`, `uv_pip.py`, `poetry.py`,
  `tox.py`: the step 4 sources.
- `daodan/core/indexers/python.py`, `python_prep.py`, `python_unbound.py`: the analyzer, its environment, the checker's
  pass.
- `daodan/core/dynamic/python.py`, `python_record.py`: the observer and its recorder.
- `daodan/core/engine_tools.py`, `daodan/core/languages/python_newer.py`: the host's uv and its one use.
