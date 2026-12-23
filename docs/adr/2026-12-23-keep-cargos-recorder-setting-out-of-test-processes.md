# Keep Cargo's recorder setting out of test processes

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

**Example.** Cedar's integration suite starts a second program to check its output.
Cargo uses a runner to record the suite. The suite also reads Cargo's runner variable
and tries to launch the same recorder again for the child. The second invocation
can fail before the child exercises any application code.

Both Bottom and assert_cmd read the target runner. One treats its contents as a
single executable name. The other splits the arguments but clears the environment
that the second Valgrind needs.

## Decision

The [Rust observer](../../daodan/core/dynamic/rust.py) sets Cargo's target runner
to `/usr/bin/env -u CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER` followed by the
existing Callgrind command. Cargo receives the setting for each test executable.
The test process and its children do not inherit this Daodan setting.
Callgrind follows child processes through its existing `--trace-children=yes`.
The command the person selected stays intact.

## Alternatives considered

Turning off child recording lost call sites in the server under test.
A separate run without the recorder can isolate timing effects. An automatic
retry would execute project code twice and provide no evidence for calls in the second run.
The benchmark runs that control only on explicit request.

## Consequences

The recorded exit code, test totals and calls remain visible even on failure.
Callgrind can still affect deadlines. A helper that examines Cargo's runner sees
the environment of a direct invocation. A nested Cargo invocation also starts
without this variable, while the parent recorder still follows child processes.

## Evidence

- [Runner controls in Kiri](../../benchmarks/module-runtime/README.md#what-recording-changes-in-cargo-tests)
- [Command, fixture and call evidence](../../tests/test_codebase_map_dynamic_rust.py)

## Related

- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
