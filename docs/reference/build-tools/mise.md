# mise

mise is a toolchain manager and task runner: a `mise.toml` declares tool versions and tasks. Family:
[Task runners](families/task-runners.md). Daodan uses it in two roles: it lists and runs the project's tasks, and it
installs the toolchains any project declares, in every step that runs in the container.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, model in the container, command nodes, run in step 7, toolchain install; no step 5 index |
| Official site | [mise.jdx.dev](https://mise.jdx.dev/) · [github.com/jdx/mise](https://github.com/jdx/mise) |
| Pinned version | `2026.11.8`, the Linux x64 binary with its SHA-256 (`preparation/mise.py`, `VERSION` and `BINARY`) |
| Trigger files (tasks) | `mise.toml`, `.mise.toml`, `mise/config.toml`, `.mise/config.toml`, `.config/mise.toml`, `.config/mise/mise.toml`, `.config/mise/config.toml` (`premap/command_nodes.py`, `MISEFILES`) |
| Trigger (toolchains) | A project declaration or a tool required by a command. `versions.tool_request` classifies declarations. |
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

## Project toolchains

**Example.** A Python command with no version requirement gets the latest stable Python. A sibling module
that declares a version keeps it. The model supplies neither version. Kiri resolves the unversioned tool with
`mise latest` once during preparation and uses that release for execution. If resolution fails or the answer
is a preview, preparation stops and reports the missing tool.

`preparation.toolchains` installs each toolchain the pre-map states at the most specific release its declaration
allows: what the project states is kept, and each level it does not state takes the newest release. It wraps every
program of it in `/daodan/state/tools/bin`
([Resolve project toolchains in Kiri and use the latest stable release by default](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)).

- Tools with an installer: `node`, `go`, `python`, `java`, `ruby`, `rust`, `dotnet`, `swift`, `zig`, `bun`, `deno`,
  `cmake`, `bazel`, `uv`, `maven`, `gradle`, `ant`, `clojure`, `sbt`, `just`, `task`, `meson`, `tox`, `poetry`,
  `pnpm`, `yarn`, `npm`, `helm`, `ninja`. `MISE_HOSTS` records known endpoints. Further hosts require approval.
- A whole or partial version (`EXACT`) and a name (`NAME`: `lts`, `lts/hydrogen`, `latest`, `stable`, `nightly`) go to
  mise as written: mise turns a partial version into the newest release that starts with it, and a name into a release
  through its own aliases. The names that mise does not take become mise's (`preparation.CHANNELS`). For Node, `node`,
  `stable` and `current` are `latest`, and `lts/*` is `lts`. For Go, `stable`, as `actions/setup-go` writes it, is `latest`.
- A range includes an x-range such as `20.x` (`versions.tool_request`). Its tool's official resolver turns it into
  one release in the container (`RESOLVERS`), and mise installs that release. For Node, npm, Bun, Deno, Go and .NET,
  npm's semver, from the npm of Daodan's pinned Node, picks the newest release of `mise ls-remote <tool>` that satisfies
  every range of the tool (`node.newest`). For Python, the pinned uv picks the newest final CPython of its built-in
  download list that every PEP 440 specifier admits (`python.newest`). A range of any other tool is a gap.
- One request per tool per run. A version comes first, then a name, then the ranges: a range or a name beside a version,
  or a range beside a name, is no second version. What is installed must satisfy the range beside it. A version outside
  the range leaves the tool out with a gap, and a name whose release is outside it stops the preparation.
  **Example.** One workflow of the shop asks for Node `20.x` and another for `lts/*`. The newest long-term support
  release is no 20, so Daodan installs no Node and says which range failed.
- Two release versions where one is the start of the other (`24` and `24.21.0`) are one request for the more precise; two
  other versions, or two names, are a gap for the second. An image's version always counts as the second: with `node:20`
  in a Dockerfile and `22` in `.nvmrc`, the run gets Node 22.
- An image's tag that holds no version (`alpine`, `lts-alpine` in a Dockerfile, a Compose file or a dev container)
  names a variant, not a release: a gap (`_imaged`).
- A Go version stated as a minimum is satisfied by Daodan's bundled Go when that is recent enough.
- A JDK vendor maps to mise's name through `JDK_VENDORS` (`preparation/jvm.py`).

## Tools from a package registry

Some tools of `mise.toml` and `.tool-versions` are packages: `npm:`, `pypi:` (also written `pipx:`), `cargo:`, `gem:` and
`dotnet:` name a package of npm, PyPI, crates.io, RubyGems and NuGet
([backends](https://mise.jdx.dev/dev-tools/backends/)). The map lists each as a package of that ecosystem, stated by the file,
in the group `tools`. It is no toolchain, and no module has it among its libraries, because mise installs each tool in a
folder of its own. The [security step](../../architecture/services/security.md) checks it as a development package.

**Example.** The shop's `mise.toml` says `"npm:shop-schema-tool" = "2.1.0"`. The map has that npm package, and the module
`shop` does not depend on it. The security step checks release 2.1.0. With `latest` the package is there and the step
reports a gap, because a tag is no version.

mise takes `3.1` for the newest 3.1 that exists and `3.1.4` for that release, so the map writes them as the package manager
would: `3.1.*`, and for Cargo `=3.1.4`.

## Commands Daodan runs

Step 4, in each folder with a configuration, with `MISE_TRUSTED_CONFIG_PATHS=/work MISE_YES=1`:

```sh
mise tasks ls --json --hidden
```

Preparation installs mise with `install -m 755 /daodan/state/in/mise /daodan/state/tools/bin/mise`.
For an unconstrained tool, `mise latest <tool>` supplies the release for both commands below.

```sh
MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/tools/bin/mise install <tool>@<version>
MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/tools/bin/mise bin-paths <tool>@<version>
```

Each program found is wrapped as `exec env … mise x <tool>@<version> -- <program> "$@"`.

A range is resolved first, in the same line, and the release is kept in `$v` for `mise install <tool>@"$v"`. Node,
npm, Bun, Deno, Go and .NET, after the pinned Node is unpacked:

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

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[`terminal_progress`](https://mise.jdx.dev/configuration/settings.html) sends the percentage of an install to a terminal
mise knows by name. Daodan's runs have no terminal, and `mise install` has no other form for programs.

## Code

- [`daodan/core/premap/task_commands.py`](../../../daodan/core/premap/task_commands.py): the `mise` source and the
  `_mise` decoder.
- [`daodan/core/premap/command_nodes.py`](../../../daodan/core/premap/command_nodes.py): `_mise`, `MISEFILES`,
  `folder`.
- [`daodan/core/preparation/mise.py`](../../../daodan/core/preparation/mise.py): the pin, `ENV`, `toolchains_at`.
- [`daodan/core/preparation/__init__.py`](../../../daodan/core/preparation/__init__.py): `toolchains`, `_requests`,
  `RESOLVERS`, `MISE_HOSTS`. [Version matching](../../../daodan/core/versions.py) classifies each request.
- [`daodan/core/preparation/node.py`](../../../daodan/core/preparation/node.py): `newest`, `NVM`, `SEMVER`.
- [`daodan/core/preparation/python.py`](../../../daodan/core/preparation/python.py): `newest`.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["mise"]` and `plan`.

## Limits and known gaps

- A tool of the other backends (`go:`, `spm:`, `aqua:`, `github:`, `ubi:`, `conda:`, a plugin) gives no package, and neither
  does one with a registry of its own (`registry_url`, `source`). A tool by its short name in mise's registry, such as
  `semgrep = "1.185.0"`, stays a toolchain. `mise.lock` is not read.
- Not read as task files: the personal `*.local.toml`, the `conf.d/*.toml` fragments and the `mise.<env>.toml` of an
  environment.
- `toolchain_unavailable`: a tool without an installer, an unavailable stable release, an image's tag that names no
  release, a range of a tool no resolver reads (all but Node, npm, Bun, Deno, Go, .NET and Python), a range no release
  satisfies, a JDK vendor mise does not carry (`ADOPTOPENJDK`, `APPLE`, `HEWLETT_PACKARD`), or a second version or name
  of a tool in one run.
- A partial version, a name and a range resolve to the newest release on the day of the run: two runs can install two
  releases. Python ranges use the newest CPython that uv knows. Unconstrained Python follows mise.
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
