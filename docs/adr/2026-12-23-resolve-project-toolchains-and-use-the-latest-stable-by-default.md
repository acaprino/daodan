# Resolve project toolchains in Kiri and use the latest stable release by default

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

A project states its toolchains in many places: `.nvmrc`, `.python-version`, `.java-version`, `rust-toolchain.toml`,
`go.mod`, `engines` in `package.json`, `requires-python`, `.tool-versions` and others. A fixed version of Daodan's
own fails late or silently when the project asks for another. mise reads these files and installs versions of many
runtimes and compilers; it is MIT-licensed and maintained. It resolves a partial version to the newest release that
starts with it (`node@24`), and its aliases (`latest`, `lts`); it does not accept npm-style ranges such as `^24` or
`>=20` ([mise, «Version requests and version files»](https://mise.jdx.dev/dev-tools/versions.html)).

## Decision

**Example.** The shop pins Node 22.14.0 for checkout. Its separate catalog has no Node requirement.
Checkout keeps 22.14.0 and catalog uses the latest stable release. Each command runs with the copy selected
during preparation, even if the registry publishes another release before the tests start.

**Example.** The shop needs Bun and the registry returns a release candidate or times out.
The preparation reports `toolchain_unavailable` for `bun@latest`. The user can retry when a stable release is available.

- A project command tells preparation which tools it requires. A declaration gives the constraint, if any.
  The planner never invents a version, and a default never enters the pre-map as a project fact.
- With no constraint on a mise-managed tool, Kiri runs `mise latest` for that backend. Only a numeric release with optional numeric
  build metadata is eligible. Install, executable lookup and the generated launchers use that concrete result.
  The preparation records `DAODAN-RESOLVED` and stops on an empty answer, preview or failed installation.
  An unsupported constraint or conflicting requests remain visible as gaps.
- Use the publisher's release data directly where mise lacks a current installer. On 23 December 2026 its
  Arm backend stopped at 13.3 while [Arm](https://gitlab.arm.com/tooling/gnu-toolchains-for-arm) offered
  16.2.rel1. Git sorts the official release branches. Accept only Arm release identifiers and verify the
  archive against the published SHA-256. For [vcpkg](../reference/build-tools/vcpkg.md), verify the
  Linux binary using the digest on the GitHub release. Keep registry tags and manifest baselines
  separate from the program version. Conan uses mise's PyPI backend.
- Daodan's own utilities keep their verified inputs. For example, the Go compiler that builds a recorder can
  differ from the Go compiler that runs project tests. A user-supplied environment, a wrapper distribution and
  a project's dependency lock continue to govern their own contents.

- The pre-map states the toolchains the project declares (the `toolchains` facet, from Daodan's readers and
  Renovate's version-file managers, `premap/renovate.py`). The preparation in Daodan's container installs them with
  mise, pinned at `preparation.mise.VERSION` with the binary checked by sha256 (`preparation.toolchains`), and wraps
  each executable in the container's tool folder so every step runs on the declared version.
- The version installed is always the most specific one the project allows, at every level, major, minor and patch:
  what the project states is kept, and each level it does not state takes the newest release. Each request is
  classified by `versions.tool_request` before the native resolver reads it.
  - A whole version (`24.3.1`) is installed as it is.
  - mise selects the newest release matching a partial version (`24`, `24.3`). A project with `24` in
    `.nvmrc` gets the newest `24.x.y`.
  - mise resolves channel names (`lts`, `lts/hydrogen`, `latest`, `stable`, `nightly`). A refusal produces a
    `DAODAN-MISSING` line and a `toolchain_unavailable` gap. nvm's `node`,
    `stable` and `lts/*`, which mise does not take as requests (`lts/*` only in an `.nvmrc` it reads itself),
    become mise's `latest` and `lts`. So do `current` of `actions/setup-node` and, for Go, `stable` of `actions/setup-go`
    (`preparation.CHANNELS`, `node.NVM`, with nvm's README and mise's source cited beside it). An image's tag that holds no
    version (`alpine`, `lts-alpine`, in a Dockerfile, a Compose file or a dev container) names a variant, not a
    release: a `toolchain_unavailable` gap (`preparation._imaged`).
  - A range (`>=20`, `^20.1`, `20.x`, `1.24.x`, `9.0.x`, `>=3.10,<3.13`) is installed as the newest release that satisfies it, found in
    the container by the ecosystem's own resolver (`preparation.RESOLVERS`), then installed by mise. For Node, npm,
    Bun, Deno, Go and .NET, npm's own `semver`, in the npm of Daodan's pinned Node (`preparation.node.NODE`, sha256-checked),
    judges the releases `mise ls-remote` lists (`preparation.node.newest`). For Python, the pinned uv judges the PEP
    440 specifier over the CPython downloads built into it, with no network, and the newest final release is taken
    (`preparation.python.newest`). When none satisfies it, the resolver writes `DAODAN-MISSING` with that cause: a
    `toolchain_unavailable` gap. A range of a tool with no resolver wired is a `toolchain_unavailable` gap that says
    so.
  - Of the requests of one tool, a version is the most specific, then a name, then a range: one stated beside a more
    specific one is no second version (`preparation._requests`: `.nvmrc` `24` beside `engines` `>=20` installs `24`;
    `.nvmrc` `lts/*` beside it installs `lts`). A range beside a version must admit it (`versions.constrain_tool`):
    where it admits only part of the version's series, both go to the resolver; where it excludes the version, the
    request is a `toolchain_unavailable` gap. Two versions where one is the start of the other are one request, the
    more precise (`preparation._fuzzy`: `.nvmrc` `24` beside `engines` `24.21.0` installs `24.21.0`). Two versions, or
    two names, that ask for different releases are one version per tool per run: the second is a
    `toolchain_unavailable` gap. The tag of a container image is always the second, whichever reader found it first
    (`preparation._imaged`, since 2 January 2027). Several ranges of a tool with nothing beside them install the newest release that
    satisfies them all.
  - The `go` line of `go.mod` or `go.work` is a minimum: the highest one is installed, unless Daodan's own Go already
    meets it; beside a range such as `1.24.x` (and with no exact pin), the minimum enters the range set as `>=<min>`.
    When a minimum raises the chosen version to a release that already satisfies an earlier pin (`1.25.0` for `1.25`,
    or `1.27.4` for `1.27.4`), or when two Java pins denote the same major (`8` and `1.8`), no second-version conflict
    gap is emitted (`preparation._compatible_pin`).
  - Per-folder toolchain lookup (`preparation.base.nearest_toolchains`, used by Node, Go, .NET and other tools) matches
    each declaration's `root` (or `.` for the workflow folders of GitHub, Forgejo and Gitea Actions), ignores
    unrelated sibling or vendored folders, and prefers native runtime files over container
    image files (`Dockerfile`, Compose files, `devcontainer.json`;
    `preparation.base.imaged`) at the same depth.

**Example.** The shop has `.nvmrc` (`24.22.3`), `package.json` (`>= 12.14.1`) and an old `docker-compose.yml` image
(`node:8.16.1`) in the root. Because `docker-compose.yml` is a container file, Daodan selects Node `24.22.3` from the
native declarations and ignores the older Compose image tag.
- A tool with no installer in `preparation.PROJECT_HOSTS`, or a JDK vendor mise does not have, is a
  `toolchain_unavailable` gap that names the tool, the version and the declaring file.
- mise's downloads go through the egress proxy like every other host. At `run_and_observe` mise tasks run with
  `MISE_TASK_RUN_AUTO_INSTALL=false` (`preparation.mise.ENV`): a toolchain the preparation did not install is the
  task's error, never a download.
- A scoped Node, npm or Bun install is shared only by folders with the same requests. The release of npm
  shipped by Node may lag behind npm's stable release. Resolve npm separately when the project declares
  `packageManager` or `engines.npm`, or when Node itself is unconstrained; when the project constrains Node
  without stating an npm version, keep the npm bundled with that declared Node release because `npm@latest`
  drops older Node lines (measured on 24 December 2026: `npm@12.2.3` fails on Node 14 with `EBADENGINE` and on
  Node 18 with `ERR_REQUIRE_ESM`). TypeScript obtains the
  Node major from the selected executable when the declaration does not identify it. Python suites with
  different requests run separately. A Python lockfile selects uv or Poetry for the restore. Its file
  format does not set the version of that manager. Daodan's own uv still prepares plain pip requirements.
  PyPI tools such as Meson and tox use the uv backend in Kiri.
- For Yarn without a nearest Corepack `packageManager` naming `yarn`, honor an exact `engines.yarn`, use
  `yarn@1` (latest Classic 1.x) when `yarn.lock` carries Yarn Classic's `# yarn lockfile v1` header without
  `.yarnrc.yml`, and use `yarn@latest` otherwise. Yarn Classic and Berry are separate major generations:
  running Berry (`yarn@latest`) on a v1 lockfile triggers migration (`YN0087`) and always aborts under
  `--immutable` (`YN0028`). When an independent nested folder restores with a different Corepack manager than
  an ancestor's `packageManager`, run it in its own isolated `COREPACK_HOME` with `COREPACK_ENABLE_STRICT=0`.

**Example.** The shop pins Node 18 in `.nvmrc` and declares no `npm` version. Daodan installs Node 18 and
keeps the `npm 10` shipped with it instead of installing `npm@latest`. Separately, its legacy `ui/` folder has
a Yarn 1 lockfile (`# yarn lockfile v1`) without `packageManager`: Daodan runs `corepack install -g yarn@1` in
an isolated `COREPACK_HOME` and restores with `--frozen-lockfile`, leaving the lockfile untouched.
- For JVM builds, keep Daodan's bundled Temurin JDK 17 when a project pins a Gradle version (for example in
  `gradle/wrapper/gradle-wrapper.properties`) without declaring a `java` version (`preparation.jvm.default_java`),
  and let `gradle.asked_jdk` / `_newer` upgrade if a build plugin requests a newer JDK (`21`, `25`). Each Gradle
  release has a bounded maximum JVM in Gradle's official compatibility matrix (for example Gradle `7.3` stops at
  Java 17 and Gradle `9.5` at Java 26), so unbounded `java@latest` (JDK 27, class file major `71`) breaks pinned
  Gradle builds before dependency resolution (`actual`, `klaxon`). Unconstrained JVM builds without a `java` or
  `gradle` version still follow `java@latest` (`for_tool` keeps Gradle pins scoped away from Maven).

**Example.** The shop's `billing` service pins Gradle 7.3 in `gradle-wrapper.properties` and states no Java
version. Daodan runs Gradle 7.3 on its bundled Temurin JDK 17 instead of installing `java@latest` (JDK 27),
and upgrades only if Gradle reports that a plugin requires a newer JVM.
- In a folder uv restores, uv still picks the interpreter from what it reads: the version file of the project's folder
  and the range in `uv.lock`, which uv writes for the whole workspace. The preparation installs a release of those
  (`daodan/core/dynamic/python.py`, `_uv_reads`). uv takes the first Python on the path the range admits, and the
  latest can be in the range and have no ready build of a locked package.
- The declaration takes precedence over a default even if it is unreadable or unsatisfiable. A failure to
  satisfy a declaration is never a reason to request the latest release. The one exception is a range of `uv.lock`
  that Daodan's pinned uv lists no release for: the latest goes on the path, since uv checks it against the range
  before it takes it.

## Alternatives considered

- Daodan's own fixed versions for every tool: rejected; a mismatch failed late or silently.
- Only whole versions, a partial one a gap: rejected; a project that writes `24` means any `24.x`, and the newest is
  the most specific choice it allows.
- Railpack, Cloud Native Buildpacks, Nixpacks, Volta, asdf, SDKMAN and Devbox: discarded. Railpack needs the network
  to resolve, Cloud Native Buildpacks detect only in a Linux environment with Docker, Nixpacks and Volta are no
  longer maintained, and asdf, SDKMAN and Devbox do not run on Windows; proto was discarded too, its reason not
  recorded.

## Consequences

- The newest release of a partial version, a name or an npm range is the one the network offers on the day of the
  analysis: two analyses on different days can install different patch or minor releases.
- The newest CPython for a specifier is the newest in the pinned uv's built-in list: a later release is chosen only
  once uv's pin moves. A Poetry constraint (`^3.10`) is translated to PEP 440 alternatives
  (`versions.python_specs`) before uv judges it.
- A Gradle build's Java version lives in build scripts only Gradle runs: without
  `gradle/gradle-daemon-jvm.properties` it is a `toolchain_undeclared` gap (`premap/jvm_files.py`) until Gradle's
  model configures the build in the container and states the targets it sets. A pom's Java release is read from the
  pom.

## Evidence

- [Executable version checks](../../benchmarks/module-runtime/README.md#project-tool-releases)
- [Preparation contracts](../../tests/test_toolchain_defaults.py)

- [Per-folder CI steps, tests and starts](../../benchmarks/module-runtime/README.md#the-ci-shell-in-the-module-environment)
  with two versions each of Node, pnpm and Bun.
- [Pre-map tools survey](../research/stack-project-model-tools.md), §1.2 and §2.4
- [Mise](../reference/build-tools/mise.md)
- [`daodan/core/preparation/__init__.py`](../../daodan/core/preparation/__init__.py) (`RESOLVERS`, `_requests`, `_fuzzy`, `toolchains`, `MISE_HOSTS`)
- [`daodan/core/preparation/node.py`](../../daodan/core/preparation/node.py) (`NVM`, `SEMVER`, `newest`) and
  [`daodan/core/preparation/python.py`](../../daodan/core/preparation/python.py) (`newest`)
- [mise's Node page](https://mise.jdx.dev/lang/node.html): `lts`, `lts/<line>` and `latest`; mise reads no
  `engines` range. Its source at v2026.11.8: `src/plugins/core/node.rs` (`get_aliases`; `_parse_idiomatic_file`,
  `lts/*` as `lts`), `src/cli/ls_remote.rs` (one release per line)
- [mise's Rust page](https://mise.jdx.dev/lang/rust.html) (`docs/lang/rust.md` at v2026.11.8): `stable`, `beta`,
  `nightly` and a dated nightly are channels mise installs
- [nvm's README at v0.40.4](https://github.com/nvm-sh/nvm/blob/v0.40.4/README.md), «Usage»: `node`, `stable`,
  `lts/*`
- uv at 0.11.28: `crates/uv/src/commands/python/list.rs` (the JSON fields; pre-releases listed with every request)
  and `crates/uv-python/src/downloads.rs` (the download list built into the binary)
- [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py)

## Related

- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
- [Restore dependencies in the preparation and run from what it restored](2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)
