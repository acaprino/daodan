# Size project containers like a CI runner: four CPUs, memory from what is free

- **Status:** Accepted
- **Date:** 2026-12-10

## Context

A project's commands are written for the runner its CI hosts: GitHub's `ubuntu-latest` for public repositories has 4
CPUs and 16 GB. Build and test tools start workers by the CPUs they see (Jest all but one, Next.js's build), and on a
machine that shows twenty CPUs they start more than the container's memory holds. With a fixed 4 GB and every CPU of
the machine, eight corpus projects had a step killed by the kernel or a `rustc` killed. Each change below was measured
on those projects with its threshold written before the measurement.

## Decision

1. **Four CPUs.** Builds, tests and starts of a project's modules run on four CPUs (`container.CPUS`), fewer where
   point 2 says so: the script's shell takes them as its affinity (`javascript.pinned`, `taskset`) and receives their
   number in `DAODAN_CPUS` (`runner.CPUS_ENV`). Kept: five of the eight were no longer killed for memory and none
   lost a ready module or a passed test (threshold: at least four, no loss).
2. **Memory from the host.** Without the person's setting (`commands.memory_gb`), a container takes the shape of the
   host's free memory as it starts (`container.shape`, `runner.automatic`): four CPUs and 16 GB where that much is
   free, else as many CPUs as fit at 2.5 GB each (`container.WORKER`), never less than its tool starts with
   (`container.granted`). With `memory_gb`, four CPUs and that memory. Where not even one worker fits, the run is the
   gap that says the free memory. Kept: in a 16 GB machine (shape: four CPUs, 10 GB) two of the three builds still
   killed at 4 GB were no longer killed and no project lost a ready module or a passed test (threshold: two of three,
   no loss).

## Alternatives considered

- Every CPU the machine shows, the earlier behaviour: tools started more workers than the memory held.
- A fixed 4 GB per container, the earlier behaviour: three single-process builds (two Next.js builds and a `rustc`)
  stayed killed.

## Consequences

- A tool that counts the machine's CPUs instead of its affinity escapes the pin. Measured in Kiri with four CPUs given
  on a machine of twenty: `nproc`, `os.sched_getaffinity` and Node's `os.availableParallelism()` see 4; `nproc --all`,
  Python's `os.cpu_count()` and Node's `os.cpus()` see 20. JVM, .NET, Go and Rust are not measured.
- Such a tool is handled by a version rule of its expert, never by a project rule: Next.js before 16.5.0 gets
  `CIRCLE_NODE_TOTAL` (`VERSION_RULES` in `daodan/core/preparation/node.py`, AGENTS.md «Regole per versione degli
  esperti»). Every expert or launcher states how its tool counts CPUs and memory and which parameter receives
  `container.shape`.
- A memory kill is the gap `memory_limit_reached`, with the CPUs the step had and those the machine shows when they
  differ (`module_runtime.CPUS_LINE`, `runner.memory_gap`).

## Evidence

- [benchmarks/module-runtime](../../benchmarks/module-runtime/README.md): «Le CPU dei moduli», «La memoria dei moduli
  dalla macchina», «Che cosa vede ogni strumento», «La regola per versione di Next.js»
- [`docs/upstream-gaps.md`](../upstream-gaps.md), the Next.js row

## Related

- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
- [Run project commands for observation only when the person asks](2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md)
