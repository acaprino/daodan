# Install the most specific version of each declared toolchain, with mise, in the container

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

A project states its toolchains in many places: `.nvmrc`, `.python-version`, `.java-version`, `rust-toolchain.toml`,
`go.mod`, `engines` in `package.json`, `requires-python`, `.tool-versions` and others. A fixed version of Daodan's
own fails late or silently when the project asks for another. mise reads these files and installs versions of many
runtimes and compilers; it is MIT-licensed and maintained. It resolves a partial version to the newest release that
starts with it (`node@24`), and its aliases (`latest`, `lts`); it does not accept npm-style ranges such as `^24` or
`>=20` ([mise, «Version requests and version files»](https://mise.jdx.dev/dev-tools/versions.html)).

## Decision

- The pre-map states the toolchains the project declares (the `toolchains` facet, from Daodan's readers and
  Renovate's version-file managers, `premap/renovate.py`). The preparation in Daodan's container installs them with
  mise, pinned at `preparation.mise.VERSION` with the binary checked by sha256 (`preparation.toolchains`), and wraps
  each executable in the container's tool folder so every step runs on the declared version.
- The version installed is always the most specific one the project allows, at every level, major, minor and patch:
  what the project states is kept, and each level it does not state takes the newest release.
  - A whole version (`24.3.1`) is installed as it is.
  - A partial version (`24`, `24.3`) is installed as the newest release that starts with it, which mise resolves
    (`preparation.EXACT` admits it). `.nvmrc` `24` installs the newest `24.x.y`.
  - Two declarations of one tool where one is the start of the other are one request, the more precise
    (`preparation._fuzzy`: `.nvmrc` `24` beside `engines` `24.21.0` installs `24.21.0`). Two that ask for different
    releases are one version per tool per run: the second is a `toolchain_unavailable` gap.
  - The `go` line of `go.mod` or `go.work` is a minimum: the highest one is installed, unless Daodan's own Go already
    meets it.
- A tool with no installer in `preparation.MISE_HOSTS`, or a JDK vendor mise does not have, is a
  `toolchain_unavailable` gap that names the tool, the version and the declaring file.
- mise's downloads go through the egress proxy like every other host. At `run_and_observe` mise tasks run with
  `MISE_TASK_RUN_AUTO_INSTALL=false` (`preparation.mise.ENV`): a toolchain the preparation did not install is the
  task's error, never a download.
- Not in code yet:
  - A range (`>=20`, `^20.1`, `~3.11`, a `requires-python` specifier) or an alias (`lts/*`, `node`, `stable`) is a
    `toolchain_unavailable` gap («a range, not a version to install»). Under the rule above it is the newest release
    that satisfies it, resolved with mise's list of releases and the ecosystem's own resolver of ranges.
  - A tool the project needs and declares no version of runs at Daodan's own pinned version (`preparation.NEEDS`).
    Under the rule above it is the newest release.

## Alternatives considered

- Daodan's own fixed versions for every tool: rejected; a mismatch failed late or silently.
- Only whole versions, a partial one a gap: rejected; a project that writes `24` means any `24.x`, and the newest is
  the most specific choice it allows.
- Railpack, Cloud Native Buildpacks, Nixpacks, Volta, asdf, SDKMAN and Devbox: discarded. Railpack needs the network
  to resolve, Cloud Native Buildpacks detect only in a Linux environment with Docker, Nixpacks and Volta are no
  longer maintained, and asdf, SDKMAN and Devbox do not run on Windows; proto was discarded too, its reason not
  recorded.

## Consequences

- The newest release of a partial version is the one the network offers on the day of the analysis: two analyses
  on different days can install different patch or minor releases.
- A Gradle build's Java version lives in build scripts only Gradle runs: without
  `gradle/gradle-daemon-jvm.properties` it is a `toolchain_undeclared` gap (`premap/jvm_files.py`) until Gradle's
  model configures the build in the container and states the targets it sets. A pom's Java release is read from the
  pom.

## Evidence

- [Pre-map tools survey](../research/stack-project-model-tools.md), §1.2 and §2.4
- [Mise](../reference/build-tools/mise.md)
- [`daodan/core/preparation/__init__.py`](../../daodan/core/preparation/__init__.py) (`EXACT`, `_fuzzy`,
  `toolchains`, `MISE_HOSTS`)
- [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py)

## Related

- [Build the pre-map from the build tools' own models](2026-11-14-build-the-pre-map-from-the-build-tools-own-models.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Restore dependencies in the preparation and run from what it restored](2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)
