# pip (`requirements.txt`)

pip is the standard installer of Python packages; here the card covers its requirements files and a `pyproject.toml`
without a lockfile. Family: [Python](families/python.md). Daodan never runs pip's command line: it reads the files
with pip's own parser and lets uv resolve and install them.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | Static read, model in the container, restore, index (step 5), tests and starts (step 7); no command nodes |
| Official site | [pip.pypa.io](https://pip.pypa.io/) |
| Pinned version | `pip-requirements-parser==32.0.1` (`dependencies` in `pyproject.toml`); resolution and install by uv `0.11.28` (`UV` in `daodan/core/preparation/base.py`) |
| Trigger files | A `.txt` or `.in` file whose name holds `requirements`, or one in a `requirements/` folder; in a dot folder that no criterion names, only those [Git tracks](../../architecture/steps/01-list-files.md#mechanics); for the restore, a folder with `requirements.txt`, `pyproject.toml` or `setup.py` and no lockfile, or, where the project has none, with another requirements file |
| `build-tools.json` gate | `"pip": ["requirements", "uv-pip"]`, and both among the sources of `"python"` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 3 `recognize_stack` | Host | As the [family](families/python.md#recognition-step-3) | The `requirements` and `uv-pip` sources are enabled |
| 4 `find_modules` | Host | `requirements` reads each file with `pip-requirements-parser`, never running it | `units` (`python-project`, with `config.requirements`, `config.wheel_requirements`, `registries`, `depends_on` for local paths), `packages` (`pypi`), `package_origins` per file |
| 4 `find_modules` | Container | `uv-pip` resolves each root `.txt` file as pip would install it, for every platform, writing nothing in the project | One `package_graphs` entry (`pypi`) and the `package_origins` per file |
| 5 `link_calls` | Container | The indexer passes the pre-map's parsed registry requirements to the [wheel-only environment](families/python.md#the-index-step-5) | The environment `scip-python` reads |
| 7 `run_and_observe` | Container | `uv venv` and `uv pip install` restore the folder | `/daodan/state/venvs/<key>`, the folder's [own](families/python.md#restore-restores) |

The [technical module rule](../../concepts/modules.md#what-is-not-a-module) distinguishes
an environment from a Python project. Files beside a `pyproject.toml` or below a Python unit
add to that unit. A `-r` include belongs to the unit of the file
that includes it. Includes are followed to the last, as pip reads them, each file read by pip's parser. A file that
`pip-compile` or `uv pip compile` wrote has the indexes of the `.in` files its header names. The output that the header
names says where the command ran, and so which file each name is, unless both are absolute paths under different top
folders. A `.in` that only a header names gives its indexes and nothing else. One that is not read is a gap: it is
missing, or its folder holds only `.in` files.

pip's `-c` gives the versions to take of what something else installs. It does not say that no other command installs the
file. Daodan looks for the file in the commands it can read: the `RUN` of a Dockerfile, a pipeline, tox, make and the
other command files. The file is a list of limits, in no unit, only when a command installs a list that takes it and none
can install the file itself. Its packages then stay on the map with `catalog: constraints`, and the dependency check asks
for none of them. In every other case they stay requests: a command installs the file with `-r`, no command is known, a
name is computed (`-r requirements/$(ENV).txt`), or another file of the project names it. A compiled file and the
`requirements.txt` or `requirements.in` of the folder that takes it are never lists of limits.

**Example.** The shop's `requirements/base.txt` has `flask` and `-c limits.txt`, and its Makefile runs `pip install -r
requirements/base.txt`. `requirements/limits.txt` says `flask==3.0.0` and `celery==5.3.0`. Flask is checked as 3.0.0, and
Celery is in no list, because nothing asks for it. If the Dockerfile installs `limits.txt` too, Celery is checked.

A request without a version has the versions of every line that limits it in its run, as pip intersects them, and
`version_from` names the first of those lines. This needs no container. A line with a condition becomes a request with that
condition. A request with versions of its own keeps them as written.

**Example.** `requirements.txt` asks for `django` and takes `constraints.txt`, which says `django>=4,<5` and
`django!=4.2.0`. Step 4 shows one request for Django, `!=4.2.0,<5,>=4`, with its version from `constraints.txt`, line 1.

A URL gives a package its name with the `egg` fragment, with `-e` or without. The map keeps the origin of the URL and no
version, because what follows `@` is a branch, a tag or a commit. A path, or a repository on this machine
(`git+file:///srv/checks.git`), is a local project whatever its `egg` says, and is refused when it is outside the project.
Git's own short form, `git@github.com:example/checks.git`, is a line that pip refuses, with or without `git+`: Daodan
reports the number of the line, and no package.

**Example.** The shop's tests ask for `git+https://github.com/example/checks.git@master#egg=checks`. The map lists
`checks` from `https://github.com`. The check says that it cannot compare it with PyPI's advisories, and never shows
`master` as a release.

A line that pip refuses is no package. A word and a sign that [PEP 508](https://peps.python.org/pep-0508/) has no
operator for (`password = ...`) is one, and so are a line with more text after its versions (`acme==1.0#note`) and a
line with `://` that pip does not fetch: no local path holds an address. The gap names the file and the number of the
line and never repeats its words, because such a line can hold a password or a token.

**Example.** The shop's `requirements.txt` holds `index-url = https://till:secret@pypi.example.test/simple`, copied from
`pip.conf`. Daodan says "pip rejected line 4." beside the file's name. The address and the password are in no file of the
map.

**Example.** A lost line break leaves `acme==1.0 other==2.0` on line 2 of the same file. pip refuses the line, so the map
shows neither package and says "pip rejected line 2." Put each one on a line of its own.

A requirements file is read by its byte order mark, as pip reads it, and as UTF-8 without one.

**Example.** The shop's developer runs `pip freeze > requirements.txt` in Windows PowerShell 5, which writes UTF-16. The
map shows the same packages as for a file in UTF-8.

The options of a requirement start at the first word of its line with a dash, as in pip (`break_args_options`). They are
no part of the version.

**Example.** `gadget==3.0.0 --config-settings editable_mode=compat` is `gadget` with the version `==3.0.0`. The pinned
`pip-requirements-parser` 32.0.1 does not know this option, which pip takes since 23.1. Until the library does, the package
is on the map with "pip rejected line 1." beside its file, and that gap is wrong.

A root file, for `uv-pip`, is a `.txt` that no other file of the unit includes.

For step 5, the pre-map keeps the name, extras, version constraints and environment marker from each registry
requirement in a unit's `.txt` files. Pip joins continued lines. File options, including `--hash`, stay out of the
generated requirements. An indexer run without a pre-map uses the same parser on the host.

## Commands Daodan runs

Step 4, in the unit's folder, one command per root file, with `UV_NO_PROGRESS=1` and `UV_PYTHON_DOWNLOADS=never`:

```sh
uv pip compile --universal --no-header --quiet --emit-index-annotation <file>.txt
```

Step 5: the commands of the [uv card](uv.md#commands-daodan-runs), without the export.

Step 7, in the container's preparation (`RESTORES["pip"]`, after `export UV_PYTHON_DOWNLOADS=never UV_NO_PROGRESS=1`),
in each folder `$f`, with `$v` its environment (`v=/daodan/state/venvs/<key>`, written before each folder):

```sh
for r in requirements.txt pyproject.toml setup.py *requirements*.txt requirements/*.txt; do [ ! -f "$r" ] || break; done; set -- -r "$r"
for x in *requirements*.txt requirements/*.txt; do [ -f "$x" ] && [ "$x" != "$r" ] && set -- "$@" -r "$x"; done
uv venv -q --python python3 "$v" \
  && { uv pip install -q --python "$v" "$@" \
       || { [ $# -gt 2 ] && uv pip install -q --python "$v" -r "$r" && echo "DAODAN-ALONE $r is installed alone, ..."; }; }
# second attempt, when the project declares VCS requirements and the first fails:
uv pip install -q --python "$v" "$@" --overrides /daodan/state/without-vcs.txt
```

For a module the step 7 runner prepares (a start, a build or a test, verified or not), the first command is
`UV_PYTHON_DOWNLOADS=automatic uv venv -q --seed "$v"` (`project_line`). `releases.astral.sh`
is opened beside the registries only when one of the module's tests is verified.

## Progress

[`events`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

Daodan installs with [uv](uv.md#progress), and pip runs only as the installer of [tox](tox.md).
[`--progress-bar=raw`](https://pip.pypa.io/en/stable/user_guide/) (pip 24.1) gives the bytes of one file at a time and
does not name it: no total of the installation.

## Code

- [`daodan/core/premap/requirements.py`](../../../daodan/core/premap/requirements.py): the source `requirements`,
  and the VCS and local requirements the preparation asks for.
- [`daodan/core/premap/pip_commands.py`](../../../daodan/core/premap/pip_commands.py): which requirements files the
  commands of the project install.
- [`daodan/core/premap/uv_pip.py`](../../../daodan/core/premap/uv_pip.py): the source `uv-pip`.
- [`daodan/core/preparation/python.py`](../../../daodan/core/preparation/python.py): `RESTORES["pip"]`, `PIP_FILES`,
  `python_vcs`, `local_dependencies`.
- [`daodan/core/indexers/python_prep.py`](../../../daodan/core/indexers/python_prep.py) and `python_manifests` in
  [`daodan/core/engine_tools.py`](../../../daodan/core/engine_tools.py): which files the step 5 environment reads.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["uv-pip"]`.

## Limits and known gaps

- The restore installs the root file (`requirements.txt`, else `pyproject.toml`, `setup.py` or the first other
  requirements file) together with every other `*requirements*.txt` and `requirements/*.txt` of the folder, a list of
  limits included. When that one resolution fails it installs the root file alone, and a `restore_failed` gap names the
  files left out with uv's words.
- A graph exists only for a `.txt` root file: a `.in` without its compiled `.txt` has none. A resolution that fails is
  a `model_failed` gap with uv's words.
- A package `--universal` prints twice, under different markers, is one node per line.
- The `# via` lines of uv's output are comments with no grammar: `uv_pip._graph` reads them word by word.
- Step 5 reads requirements `.txt` files only: a `.in` file the unit states is a `manifest_unread` gap. Editable
  installs, local paths, URLs and option lines of a file stay out of the environment.
- A `-e` or bare local path, or the repository of a `file:` URL, that is absolute or leaves the copy:
  `local_dependency_refused`. A local path with no build unit at it: `dependency_unresolved`.
- A file that is installed only by a command outside the repository, and that no file of the project names, can be taken
  for a list of limits. So can one that only a dot folder out of the perimeter installs (`.ebextensions/`), that
  `setup.py` opens under a computed name, or that `pip-sync` takes with a wildcard (`requirements/*.txt`).
  **Example.** `requirements/test.txt` has `-c prod.txt` and the Makefile installs `test.txt`. Only
  `.ebextensions/01_python.config` installs `requirements/prod.txt`, which asks for `gunicorn`. Gunicorn is in no list.
- The requirements files of an unusual name (`deps.txt`) that a command installs are not on the map.
- A file that only a command gives as a limit (`pip install --constraint=limits.txt …`) stays a list of requests, and its
  versions do not reach the other requests.
- A package that one list asks for on two lines (`django` and `django[argon2]`) has the version of its constraint on the
  first line only.
- A `-r` include not read (missing, ignored by Git, outside the copy, a link, a URL): `manifest_partial`, cause
  `include not read`, on the including file. A URL is named by its origin only, never with its user or token. An
  included `.in` is read from disk like the others, whatever its name.
- In a dot folder that no criterion names three kinds of file stay out: one deeper than its `requirements/`
  (`.ci/docker/requirements.txt`), one that Git does not track, and a `.in` whose name does not say requirements
  (`base.in`). Where another file includes one of them, that is an `include not read` gap.
- A `.in` file that is a link, or cannot be read: `manifest_unreadable` on that file; the other files are still read.
- Only the source `requirements` reads a file by its byte order mark. The reader of Python tests and `uv-pip` still take it
  as UTF-8. **Example.** The shop's `requirements-dev.txt` is in UTF-16 and asks for `pytest`. The map shows the package and
  no pytest suite. Save the file in UTF-8.

## Tests

- [`tests/test_codebase_map_premap_uv_pip.py`](../../../tests/test_codebase_map_premap_uv_pip.py)
- [`tests/test_codebase_map_premap_packages.py`](../../../tests/test_codebase_map_premap_packages.py)
- [`tests/test_codebase_map_premap_python_manifests.py`](../../../tests/test_codebase_map_premap_python_manifests.py)
- [`tests/test_codebase_map_preparation.py`](../../../tests/test_codebase_map_preparation.py)
- [`tests/test_codebase_map_local_deps.py`](../../../tests/test_codebase_map_local_deps.py)
- [`tests/test_real_package_build_tools.py`](../../../tests/test_real_package_build_tools.py)
- [`benchmarks/mercury-kiri/native/test_03_python.py`](../../../benchmarks/mercury-kiri/native/test_03_python.py), against
  pip's own installation report
- Real-project measure: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md), with the graph in
  [`results/pip-graph.json`](../../../benchmarks/tool-coverage/results/pip-graph.json).
