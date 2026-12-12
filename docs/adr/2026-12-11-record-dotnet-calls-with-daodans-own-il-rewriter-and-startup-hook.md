# Record .NET calls with Daodan's own IL rewriter and a startup hook

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

Every observer of `run_and_observe` is an exact recorder: every call, with its caller, its callee and the call site
([Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)). For .NET the existing tools were compared from their own documentation and source in November 2026, and none
gives the three together:

- the CLR profiling API's enter and leave hooks give the callee only; a caller needs a shadow stack and a call site a
  stack snapshot and a PDB lookup per call, and the profilers built on it hook chosen library methods as spans;
- coverlet and AltCover rewrite the built assemblies with Mono.Cecil, as wanted, but count sequence points and
  branches, not calls;
- Harmony detours chosen methods at run time, entries only, and misses inlined methods; Mono's log profiler works on
  Mono's runtime only; SharpDetect is a CoreCLR profiler for races and deadlocks;
- EventPipe's sample profiler samples stacks, which name no call site.

## Decision

- The recorder is Daodan's own, in `daodan/core/dynamic/dotnet_record/`: `rewrite/Rewrite.cs` rewrites in place, with
  Mono.Cecil (`dotnet.CECIL`, 0.11.6, one NuGet package pinned by sha256), each assembly the tests built from the
  project's sources; `record/Record.cs` (netstandard2.0) is what the rewritten code calls.
- Both are built in the container's preparation by the SDK the pre-map states (`csharp.structure`), else Daodan's,
  so Daodan carries no .NET binary.
- The recorder reaches the tests through `DOTNET_STARTUP_HOOKS`, which every .NET process reads at start and the
  processes `dotnet test` starts inherit; the project is not changed.
- Tests run with `dotnet test --no-build`, after a build in the preparation (a declared command is built there with
  `--list-tests`), so a build does not undo the rewrite.
- A site is a `call`, `callvirt` or `newobj` instruction placed through its PDB sequence point on the snapshot's
  reference; two candidates in one statement are `sites_ambiguous`.

## Alternatives considered

The tools listed in Context: each was rejected for the reason given there.

## Consequences

- A process that clears its environment runs unrecorded: `not_observed`.
- An arbitrary test script is not observed for .NET: it rebuilds, and the rebuild undoes the rewrite.
- A test project that is an Aspire app host, or tests one with Aspire.Hosting.Testing, needs a container engine the
  execution does not give: `tests_need_container_engine`, and its tests do not run.
- A call the source does not name (`: base(...)`, a delegate's `Invoke`, an operator) is counted, never placed.

## Evidence

- [`daodan/core/dynamic/dotnet.py`](../../daodan/core/dynamic/dotnet.py) module docstring and `CECIL`
- [`daodan/core/dynamic/dotnet_record/`](../../daodan/core/dynamic/dotnet_record/)
- [`docs/reference/build-tools/dotnet.md`](../reference/build-tools/dotnet.md)

## Related

- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
