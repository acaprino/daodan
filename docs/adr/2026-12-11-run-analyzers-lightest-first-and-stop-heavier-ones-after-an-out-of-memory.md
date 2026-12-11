# Run analyzers lightest first and stop the heavier ones after an out-of-memory

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The analyzers of `link_calls` need very different memory: from about 1.5 GiB for the stylesheet compilers to 8 GiB
for rust-analyzer's check and index. They run one at a time on the person's machine, inside containers sized from
the memory the host has free when they start (`container.granted`, [Size project containers like a CI runner: four CPUs, memory from what is free](2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)). An out-of-memory in a heavy build must not cost the results of the
cheaper analyzers, and starting a stage that cannot fit only wastes time.

## Decision

- Each adapter in `daodan/core/indexers/` declares `MIN_FREE`, the free memory its stage starts with, measured on real
  projects where a measurement exists (for example 1,852 MB for scip-python, 4,688 MB for scip-kotlin).
- `indexers.analyzers()` orders the stages by `(MIN_FREE, NAME)`, lightest first.
- `MIN_FREE` is also a start condition (`engine_pass.run_pass`): a stage whose free memory is below it does not start
  and is `failed` with `MEMORY_REMEDY`; that alone does not stop the later stages.
- A stage that runs out of memory (`MEMORY_EXHAUSTED` in its log or result) stops every later stage: each is `failed`
  as "not started" with `MEMORY_REMEDY`. Completed stages stay in the store and in `index-cache/`, so the next
  analysis does not run them again.

## Alternatives considered

None recorded.

## Consequences

- On a machine short of memory the light languages get a graph and the heavy ones get a gap with cause and remedy.
- A heavy stage that would have fit after a lighter one failed for memory is not tried in that run.
- Some `MIN_FREE` values carry no measurement beside them (scip-clang, scip-go, scip-typescript, scip-rust; scip-dotnet
  says "not measured yet"): they are estimates until measured.

## Evidence

- [Step 06 · `link_calls`](../architecture/steps/06-link-calls.md), «Analyzers ordered by RAM»
- [`daodan/core/indexers/__init__.py`](../../daodan/core/indexers/__init__.py), `analyzers`
- [`benchmarks/module-runtime`](../../benchmarks/module-runtime/README.md) for what each tool sees of the container's
  memory

## Related

- [Size project containers like a CI runner: four CPUs, memory from what is free](2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)
- [Run the analysis as eight steps with one owner per fact](2026-11-25-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
