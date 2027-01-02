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
| Trigger files | A `.txt` or `.in` file whose name holds `requirements`, or one in a `requirements/` folder; for the restore, a folder with `requirements.txt`, `pyproject.toml` or `setup.py` and no lockfile, or, where the project has none, with another requirements file |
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
that includes it, a `-c` constraint to none. Includes are followed to the last, as pip reads them, each file read by
pip's parser. A file that `pip-compile` or `uv pip compile` wrote has the indexes of the `.in` files its header names,
and belongs to a unit even when another file takes it as a constraint. The output that the header names says where the
command ran, and so which file each name is, unless both are absolute paths under different top folders. A `.in` that
only a header names gives its indexes and nothing else. One that is not read is a gap: it is missing, or its folder
holds only `.in` files.

A line that pip refuses is a gap with the name of the file and the number of the line. One with `://` that pip does not
fetch is refused too: no local path holds an address. The gap never repeats the words of a line, because they can hold a
password or a token.

**Example.** The shop's `requirements.txt` holds `index-url = https://till:secret@pypi.example.test/simple`, copied from
`pip.conf`. Daodan says "pip rejected line 4." beside the file's name. The address and the password are in no file of the
map.

Correct the lines that the gap names. Until then the recognition of step 3 takes the text after a name and a sign for a
version: `acme==1.0 token=secret` is `acme` with the version `==1.0 token=secret`.

A root file, for `uv-pip`, is a `.txt` that no other file of the unit includes and no other `.txt` constrains.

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
- [`daodan/core/premap/uv_pip.py`](../../../daodan/core/premap/uv_pip.py): the source `uv-pip`.
- [`daodan/core/preparation/python.py`](../../../daodan/core/preparation/python.py): `RESTORES["pip"]`, `PIP_FILES`,
  `python_vcs`, `local_dependencies`.
- [`daodan/core/indexers/python_prep.py`](../../../daodan/core/indexers/python_prep.py) and `python_manifests` in
  [`daodan/core/engine_tools.py`](../../../daodan/core/engine_tools.py): which files the step 5 environment reads.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["uv-pip"]`.

## Limits and known gaps

- The restore installs the root file (`requirements.txt`, else `pyproject.toml`, `setup.py` or the first other
  requirements file) together with every other `*requirements*.txt` and `requirements/*.txt` of the folder. When that
  one resolution fails it installs the root file alone, and a `restore_failed` gap names the files left out with uv's words.
- A graph exists only for a `.txt` root file: a `.in` without its compiled `.txt` has none. A resolution that fails is
  a `model_failed` gap with uv's words.
- A package `--universal` prints twice, under different markers, is one node per line.
- The `# via` lines of uv's output are comments with no grammar: `uv_pip._graph` reads them word by word.
- Step 5 reads requirements `.txt` files only: a `.in` file the unit states is a `manifest_unread` gap. Editable
  installs, local paths, URLs and option lines of a file stay out of the environment.
- A `-e` or bare local path that is absolute or leaves the copy: `local_dependency_refused`. A local path with no
  build unit at it: `dependency_unresolved`.
- A `-r` include not read (missing, ignored by Git, outside the copy, a link, a URL): `manifest_partial`, cause
  `include not read`, on the including file. A URL is named by its origin only, never with its user or token. An
  included `.in` is read from disk like the others, whatever its name.
- A `.in` file that is a link, or cannot be read: `manifest_unreadable` on that file; the other files are still read.

## Tests

- [`tests/test_codebase_map_premap_uv_pip.py`](../../../tests/test_codebase_map_premap_uv_pip.py)
- [`tests/test_codebase_map_premap_packages.py`](../../../tests/test_codebase_map_premap_packages.py)
- [`tests/test_codebase_map_preparation.py`](../../../tests/test_codebase_map_preparation.py)
- [`tests/test_codebase_map_local_deps.py`](../../../tests/test_codebase_map_local_deps.py)
- [`tests/test_real_package_build_tools.py`](../../../tests/test_real_package_build_tools.py)
- Real-project measure: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md), with the graph in
  [`results/pip-graph.json`](../../../benchmarks/tool-coverage/results/pip-graph.json).
