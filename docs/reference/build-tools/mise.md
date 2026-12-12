# mise

mise is a toolchain manager and task runner: a `mise.toml` declares tool versions and tasks. Family:
[Task runners](families/task-runners.md). Daodan uses it in two roles: it lists and runs the project's tasks, and it
installs the toolchains any project declares, in every step that runs in the container.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, model in the container, command nodes, run in step 7, toolchain install; no step 6 index |
| Official site | [mise.jdx.dev](https://mise.jdx.dev/) · [github.com/jdx/mise](https://github.com/jdx/mise) |
| Pinned version | `2026.11.8`, the Linux x64 binary with its SHA-256 (`preparation/mise.py`, `VERSION` and `BINARY`) |
| Trigger files (tasks) | `mise.toml`, `.mise.toml`, `mise/config.toml`, `.mise/config.toml`, `.config/mise.toml`, `.config/mise/mise.toml`, `.config/mise/config.toml` (`premap/command_nodes.py`, `MISEFILES`) |
| Trigger (toolchains) | a `toolchains` entry of `premap.json` with a version, a name or a range (`preparation.is_range`) |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 | container | mise's JSON task list; installs the toolchains a model source runs on (`container_runner.py`, `runs_on`) | `command_files` with `mise run <task>` nodes |
| 5 | container | installs the Node the project declares (`node_preparation.py`) | |
| 6 | container | installs declared toolchains for the analyzers that call `preparation.toolchains` (`indexers/clang.py`, `csharp.py`, `rust.py`, `typescript.py`) | |
| 7 | container | installs declared toolchains; runs tasks as the [family](families/task-runners.md#step-7-running-a-task) | |

What differs from the family
([List mise tasks from the shared configuration files](../../adr/2026-12-11-list-mise-tasks-from-the-shared-configuration-files.md)):

- One listing per folder covers all its configurations. It is then split into one `command_files` entry per
  configuration file that declares tasks.
- A task runs in the folder its configuration belongs to: the one that holds the file, or the one that holds its
  `mise/`, `.mise/` or `.config/` folder (`command_nodes.folder`).
- Global tasks, and tasks of a configuration above the folder, are dropped: a parent's tasks are recorded at their
  own folder.
- In step 7 a `mise` module gets the toolchains declared by mise configurations and `.tool-versions` files in its
  folder and the folders above it, the nearest declaration of each tool (`preparation/mise.py`, `toolchains_at`).

## Installer of declared toolchains

`preparation.toolchains` installs each toolchain the pre-map states at the most specific release its declaration
allows: what the project states is kept, and each level it does not state takes the newest release. It wraps every
program of it in `/daodan/state/tools/bin`
([Install the most specific version of each declared toolchain, with mise, in the container](../../adr/2026-12-12-install-the-most-specific-declared-toolchain-version-with-mise.md)).

- Tools with an installer: `node`, `go`, `python`, `java`, `ruby`, `rust`, `dotnet`, `swift`, `zig`, `bun`, `deno`,
  `cmake`, `bazel`, `uv`, `maven`, `gradle` (`MISE_HOSTS`, which also names the hosts each download needs).
- A whole or partial version (`EXACT`) and a name (`NAME`: `lts`, `lts/hydrogen`, `latest`, `stable`, `nightly`) go to
  mise as written: mise turns a partial version into the newest release that starts with it, and a name into a release
  through its own aliases. nvm's names that mise does not take become mise's for Node: `node` and `stable` are
  `latest`, `lts/*` is `lts` (`node.NVM`).
- A range is anything else, an x-range such as `20.x` included (`is_range`). Its tool's official resolver turns it into
  one release in the container (`RESOLVERS`), and mise installs that release. For Node, Bun and Deno, npm's semver,
  from the npm of Daodan's pinned Node, picks the newest release of `mise ls-remote <tool>` that satisfies every range
  of the tool (`node.newest`). For Python, the pinned uv picks the newest final CPython of its built-in download list
  that every PEP 440 specifier admits (`python.newest`). A range of any other tool is a gap.
- One request per tool per run. A version comes first, then a name, then the ranges: a range or a name beside a version,
  or a range beside a name, is no second version. Two release versions where one is the start of the other (`24` and
  `24.21.0`) are one request for the more precise; two other versions, or two names, are a gap for the second.
- An image's tag that holds no version (`alpine`, `lts-alpine` in a Dockerfile, a Compose file or a dev container)
  names a variant, not a release: a gap (`_imaged`).
- A Go version stated as a minimum is satisfied by Daodan's bundled Go when that is recent enough.
- A JDK vendor maps to mise's name through `JDK_VENDORS` (`preparation/jvm.py`).

## Commands Daodan runs

Step 4, in each folder with a configuration, with `MISE_TRUSTED_CONFIG_PATHS=/work MISE_YES=1`:

```sh
mise tasks ls --json --hidden
```

Preparation: `install -m 755 /daodan/state/in/mise /daodan/state/tools/bin/mise`, then for each toolchain:

```sh
MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/tools/bin/mise install <tool>@<version>
MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/tools/bin/mise bin-paths <tool>@<version>
```

Each program found is wrapped as `exec env … mise x <tool>@<version> -- <program> "$@"`.

A range is resolved first, in the same line, and the release is kept in `$v` for `mise install <tool>@"$v"`. Node,
Bun and Deno, after the pinned Node is unpacked:

```sh
mise ls-remote <tool> | /daodan/state/tools/node/bin/node -e <newest> -- <npm's semver> <tool>@<ranges> <range>...
```

Python, after the pinned uv is unpacked (the list is built into uv: no network):

```sh
/daodan/state/tools/bin/uv python list --only-downloads --all-versions --output-format json --no-config --offline '<specifiers>' | python3 -I -c <newest> python@<specifiers> '<specifiers>'
```

No satisfying release writes `DAODAN-MISSING <tool>@<ranges> <cause>`.

Step 7, before the modules run, then the node's call:

```sh
export MISE_DATA_DIR=/daodan/state/tools/mise MISE_TRUSTED_CONFIG_PATHS=/work MISE_TASK_RUN_AUTO_INSTALL=false MISE_YES=1
mise run <task>
```

## Code

- [`daodan/core/premap/task_commands.py`](../../../daodan/core/premap/task_commands.py): the `mise` source and the
  `_mise` decoder.
- [`daodan/core/premap/command_nodes.py`](../../../daodan/core/premap/command_nodes.py): `_mise`, `MISEFILES`,
  `folder`.
- [`daodan/core/preparation/mise.py`](../../../daodan/core/preparation/mise.py): the pin, `ENV`, `toolchains_at`.
- [`daodan/core/preparation/__init__.py`](../../../daodan/core/preparation/__init__.py): `toolchains`, `_requests`,
  `is_range`, `EXACT`, `NAME`, `RESOLVERS`, `MISE_HOSTS`.
- [`daodan/core/preparation/node.py`](../../../daodan/core/preparation/node.py): `newest`, `NVM`, `SEMVER`.
- [`daodan/core/preparation/python.py`](../../../daodan/core/preparation/python.py): `newest`.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["mise"]` and `plan`.

## Limits and known gaps

- Not read as task files: the personal `*.local.toml`, the `conf.d/*.toml` fragments and the `mise.<env>.toml` of an
  environment.
- `toolchain_unavailable`: a tool without an installer, a declaration without a version, an image's tag that names no
  release, a range of a tool no resolver reads (all but Node, Bun, Deno and Python), a range no release satisfies, a
  JDK vendor mise does not carry (`ADOPTOPENJDK`, `APPLE`, `HEWLETT_PACKARD`), or a second version or name of a tool in
  one run.
- A partial version, a name and a range resolve to the newest release on the day of the run: two runs can install two
  releases. The newest CPython is the newest the pinned uv knows.
- An install that fails writes `DAODAN-MISSING <tool>@<version>` on the preparation's log, read back as a
  `toolchain_unavailable` gap (`preparation.missing`).
- Step 7 runs tasks with `MISE_TASK_RUN_AUTO_INSTALL=false`: a toolchain the preparation did not install is the
  task's error, not a download.
- `command_origin_missing`, `model_failed`: as the [family](families/task-runners.md#shared-gaps).
- The static reader reads the `[tasks]` table of one file: `run`, `depends`, `dir`. It reads no file task, template
  or plugin.

## Tests

- [`tests/test_command_nodes.py`](../../../tests/test_command_nodes.py)
- [`tests/test_native_command_nodes.py`](../../../tests/test_native_command_nodes.py)
- [`tests/test_codebase_map_preparation.py`](../../../tests/test_codebase_map_preparation.py)
- [`tests/test_real_native_task_tools.py`](../../../tests/test_real_native_task_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/task-runners-and-containers.md)
  ([`results/task-runners.json`](../../../benchmarks/tool-coverage/results/task-runners.json)).
