# Run recorded monorepo tests live, never from the task runner's cache

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The JavaScript recorder starts through `NODE_OPTIONS` and reads its own `DYN_*` variables. In its default `strict`
env mode, Turborepo passes a task `NODE_OPTIONS` but not those variables. Turborepo and Nx can replay a cached task
instead of running it, and Nx also has a daemon and a cloud cache. A replayed task records no call.

## Decision

- The JavaScript test observer (`dynamic/javascript.py`, the execution script of `observe`) exports:
  `TURBO_ENV_MODE=loose TURBO_FORCE=true TURBO_TELEMETRY_DISABLED=1 NX_DAEMON=false NX_NO_CLOUD=true
  NX_SKIP_NX_CACHE=true`.
- The observer also sets `CI=true` before an Nx test script.
- The module runner's starts, builds and verified test suites (`dynamic/runner.py`) export only `TURBO_ENV`, which turns
  telemetry off and sets `TURBO_ENV_MODE=loose`, and `NX_ENV`, which turns the daemon and the cloud off
  (`preparation/node.execute_lines`).

## Alternatives considered

None recorded.

## Consequences

- A script that forces `--env-mode=strict`, or a Turborepo older than 2.1.0 (which has no `loose` mode), drops the
  recorder's variables. The run is `nothing_recorded`, with the cause in `dynamic/javascript.UNREACHED["turbo"]`.
- Every observed test task runs, together with the tasks it depends on, such as `^build`.

## Evidence

- [Turborepo](../reference/build-tools/turborepo.md), [Nx](../reference/build-tools/nx.md)
- [JavaScript and Python on real projects](../../benchmarks/tool-coverage/javascript-and-python.md)
- [`tests/test_codebase_map_dynamic_javascript.py`](../../tests/test_codebase_map_dynamic_javascript.py)

## Related

- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
