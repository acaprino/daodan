# Install the declared toolchains exactly, with mise, in the container

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

On 14 November 2026 Daodan honoured almost none of the toolchain versions a project declares. It used fixed versions
of its own (Go, Rust, a Java runtime, Node): a project that asked for a newer Go failed with no gap, and one that
asked for a newer JDK became a gap only after its build had failed. mise reads the idiomatic version files
(`.nvmrc`, `.python-version`, `.java-version`, `rust-toolchain.toml`, `go.mod` and others) and installs versions of
many runtimes and compilers; it is MIT-licensed and maintained. Other candidates were discarded: Railpack needs the
network to resolve, Cloud Native Buildpacks detect only in a Linux environment with Docker, Nixpacks and Volta are
no longer maintained, and asdf, SDKMAN and Devbox do not run on Windows.

## Decision

- The pre-map states the toolchains the project declares (the `toolchains` facet, from Daodan's readers and
  Renovate). The preparation in Daodan's container installs exactly those versions with mise, pinned at
  `preparation.mise.VERSION` with the binary checked by sha256 (`preparation.toolchains`), and wraps each executable
  in the container's tool folder so every step runs on the declared version.
- Only an exact version is installed (`preparation.EXACT`). A range such as `>=20`, a tool with no installer in
  `preparation.MISE_HOSTS`, or a JDK vendor mise does not have is a `toolchain_unavailable` gap that names the tool,
  the version and the declaring file. The `go` line of `go.mod` or `go.work` is a minimum: the highest one is
  installed, unless Daodan's own Go already meets it. One version per tool per run; a second is a gap.
- mise's downloads go through the egress proxy like every other host. At `run_and_observe` mise tasks run with
  `MISE_TASK_RUN_AUTO_INSTALL=false`: a toolchain the preparation did not install is the task's error, never a
  download.

## Alternatives considered

- Daodan's own fixed versions: rejected; a mismatch failed late or silently.
- Resolve a range to a version: not done; it needs the network.
- Railpack, Cloud Native Buildpacks, Nixpacks, Volta, asdf, SDKMAN and Devbox: discarded for the reasons above; proto
  was discarded too, its reason not recorded.

## Consequences

- A project that declares only a range, or `lts/*`, gets the gap instead of a guessed version.
- A Gradle build's Java version lives in build scripts only Gradle runs: without
  `gradle/gradle-daemon-jvm.properties` it is a `toolchain_undeclared` gap (`premap/jvm_files.py`). A pom's Java
  release is read from the pom.

## Evidence

- [Pre-map tools survey](../research/stack-project-model-tools.md), §1.2 and §2.4
- [Mise](../reference/build-tools/mise.md)
- [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py)

## Related

- [Build the pre-map from the build tools' own models](2026-11-14-build-the-pre-map-from-the-build-tools-own-models.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Restore dependencies in the preparation and run from what it restored](2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)
