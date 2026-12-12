# Observe calls with exact recorders injected through the command's environment

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

An observed edge must land on a reference of the snapshot, by position, or it cannot close a static hole. A sampling
profiler's stacks name no call site, so its pairs could only be matched by name. A project's tests are often started by
a script of its own (`./scripts/check.sh`) rather than by a runner an observer knows, and Daodan cannot know what
such a script does.

## Decision

- Every observer is an exact recorder: every call, with its caller, its callee and the call site's position
  (`{file, line, column, name, role, callees}`), in the processes the command starts. No observer has a second,
  sampled source; the sampled join is removed. `dynamic.join` places each call on the snapshot's reference by exact
  position, and `code_graph.write_observed` saves it with the resolver `NAME@VERSION`.
- The recorder enters from the command's environment and follows the processes it starts, without changing the
  project: `NODE_OPTIONS` for JavaScript, `JAVA_TOOL_OPTIONS` for the JVM, an environment hook for Python
  (`sys.monitoring`), `DOTNET_STARTUP_HOOKS` for .NET, Valgrind Callgrind with `--trace-children` for Rust, C and C++,
  a rewritten disposable copy of the sources for Go.
- A test command whose runner no observer declares runs as written, and Daodan does not read it (`dynamic.arbitrary`,
  `dynamic.scripted`): it goes to the observers of the units of its exact folder, for the languages where the
  measurement gave the same rows as the direct command (Python, JavaScript, Go, Rust, C and C++, Java and Kotlin).
  Elsewhere it is the gap `runner_not_observed`. This holds for the person's, the assistant's and the CI's commands.
- Exit code 0 counts as `ran`, whatever the script prints.

## Alternatives considered

- A sampling profiler as a second source: rejected; its stacks have no call-site coordinates.
- Open and interpret the script to find its runner: not taken; the recorder entering from the environment was chosen
  as the only way.
- Run the script in place of the folder's convention: rejected; Daodan does not know what the script runs, so both
  stay in the list.

## Consequences

- An observed edge proves that a call can reach a callee, never that it reaches only that one; code no test executed
  keeps its static status.
- A process that clears its environment escapes a recorder that enters through it (stated for .NET: the
  `not_observed` gap).
- A script keeps its own runner and slot, so a folder's convention may run beside it; the person picks «None» on the
  one they do not want.
- .NET is not covered for arbitrary scripts: the script rebuilds and undoes the rewritten assemblies ([Record .NET calls with Daodan's own IL rewriter and a startup hook](2026-12-11-record-dotnet-calls-with-daodans-own-il-rewriter-and-startup-hook.md)).
- The grade `sampled` is gone from writers, readers and the viewer: a store written with it is not read, and the
  analysis is run again.

## Evidence

- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)
- [`daodan/core/dynamic/__init__.py`](../../daodan/core/dynamic/__init__.py) module docstring
- The measurement on a real container, eight runs on 2026-11-29, cited as `benchmarks/any-command` by
  `dynamic.arbitrary`; the folder is not in the current tree.

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Reject OpenTelemetry auto-instrumentation for runtime frontiers](2026-12-01-reject-opentelemetry-for-runtime-frontiers.md)
- [Record .NET calls with Daodan's own IL rewriter and a startup hook](2026-12-11-record-dotnet-calls-with-daodans-own-il-rewriter-and-startup-hook.md)
