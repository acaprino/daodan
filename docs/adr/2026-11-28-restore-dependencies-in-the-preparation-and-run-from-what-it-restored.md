# Restore dependencies in the preparation and run from what it restored

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

Tests, builds and starts need the project's dependencies, and a build tool left to itself fetches them while it
runs the tests. Until 28 November 2026 every container run had two phases: a preparation behind the egress proxy, and an execution
without network. That day the owner decided that the execution also goes behind the proxy ([Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)). On delegation
it was decided that the two phases stay: restore first, commands after. Only the execution's network changed.

## Decision

- A container run that executes project code has an execution and, where it needs one, a preparation before it
  (`container.run_in_container`, `container.PHASES`). The preparation installs the tools and toolchains and restores
  the dependencies, through the `plan`, `RESTORE` or `restores` hook of each technology specialist in
  `daodan/core/preparation/` (`preparation.base.plan_technology`). The execution starts from the same image with only
  the two volumes the preparation filled: the copy at `/work` and the state at `/daodan/state`. With `keep_root` (a
  Dockerfile stage, a browser), it starts from everything the preparation wrote instead.
- Each specialist restores with the tool's own command. The execution then starts the tool from what the restore
  left, in the tool's no-fetch mode where it has one:
  - Bazel runs `fetch`, then `--nofetch` on the same `--output_user_root` with `USER=daodan`
    (`preparation/bazel.py` `ROOT`, `ENV`, `command_argv`).
  - sbt runs `update compile`, or `update Test/compile` for the tests (`preparation/sbt.py` `restores`,
    `dynamic/jvm.py`). The execution passes no offline flag of its own.
  - tox runs `tox run --notest`, then `--skip-pkg-install` (`preparation/tox.py`, `TOX_SKIP_PKG_INSTALL=1`).
  - Maven runs `dependency:go-offline`. The tests run with Gradle's `--offline` and Maven's `-o`
    (`dynamic/jvm.py` `OPTIONS`).
  - Cargo runs `cargo fetch`. Zig fills the cache that the execution reads.
- A restore that fails is a `restore_failed` gap, and the preparation goes on (`preparation.base.guarded`). For a
  module with verified tests it also leaves a failure marker (`failure_marker`), and the module's `checks(one)` then
  stop its tests and its start.
- Both phases reach out only through the run's proxy. So does the phase between them that runs the lifecycle scripts
  of the Node packages ([lifecycle scripts](2026-11-28-install-node-packages-without-lifecycle-scripts-then-rebuild.md)).

## Alternatives considered

- An execution without network, where a host the execution named became a request and the command ran again in
  the preparation: replaced on 2026-11-28, since every phase now runs behind the proxy.
- Merging the two phases once the execution had the network: not taken. On delegation, the phases were kept.

## Consequences

- A dependency a build fetches only while it runs is not reached. Examples are Ant's Ivy or `<get>`, and a Gradle
  runtime-only dependency that the preparation does not resolve (`dynamic/jvm.py` docstring): Gradle runs offline,
  and the JVM observer's execution gives the JVM no proxy properties (`preparation.JAVA_PROXY` runs in its
  preparation only). The tests then fail or are a gap.
- The execution is never without network. "Offline" means the tool's own no-fetch mode.

## Evidence

- [Bazel](../reference/build-tools/bazel.md), [sbt](../reference/build-tools/sbt.md), [tox](../reference/build-tools/tox.md),
  [Gradle](../reference/build-tools/gradle.md), [Maven](../reference/build-tools/maven.md)
- [Compiled languages](../../benchmarks/tool-coverage/compiled-languages.md), [JVM and .NET](../../benchmarks/tool-coverage/jvm-and-dotnet.md) and
  [JavaScript and Python](../../benchmarks/tool-coverage/javascript-and-python.md) on real projects
- [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py),
  [`tests/test_codebase_map_dynamic_jvm.py`](../../tests/test_codebase_map_dynamic_jvm.py),
  [`tests/test_codebase_map_dynamic_python.py`](../../tests/test_codebase_map_dynamic_python.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
