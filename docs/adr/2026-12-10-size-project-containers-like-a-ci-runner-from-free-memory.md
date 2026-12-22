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

1. **Four CPUs.** The module runner, test observers and indexers run project commands on at most four CPUs
   (`container.CPUS`). Each phase inherits the affinity of its parent shell (`container.phase`, `taskset`).
   `DAODAN_CPUS` gives the number actually available after pinning. This covers restores, package lifecycle
   scripts, CI steps, builds, tests and starts in Daodan's own images. Five of the eight were no longer killed and none
   lost a ready module or a passed test (threshold: at least four, no loss).
2. **Memory from the host.** Without the person's setting (`commands.memory_gb`), a container takes the shape of the
   host's free memory as it starts (`container.shape`, `container.granted`). It gets four CPUs and 16 GB where that much is
   free, else as many CPUs as fit at 2.5 GB each (`container.WORKER`), never less than its tool starts with
   (`container.granted`). With `memory_gb`, it gets up to four CPUs and that memory. A change to this setting
   invalidates cached test results. Where not even one worker fits, the run is the
   gap that says the free memory. On Windows the free memory is what Windows reports plus what the WSL 2 machine of
   the analysis's running engine holds and does not use (`engine_tools.free_memory`, 22 December 2026). Kept: in a 16 GB machine (shape: four CPUs, 10 GB) two of the three builds still
   killed at 4 GB were no longer killed and no project lost a ready module or a passed test (threshold: two of three,
   no loss).
3. **Each specialist owns its tool's parallelism.** `preparation.resources` takes one reading of CPU and
   memory for the run. Each specialist checks how its runtime, compiler, build tool and test runner count workers
   inside Kiri. Use affinity where the tool follows it. Otherwise supply the tool's own setting at the point
   that starts it. Specialists list numeric environment controls in `WORKERS`. The phase caps them at its
   available CPUs and keeps smaller positive values. It repeats this after applying each CI step's environment.
   `WORKER_OVERRIDES` only caps existing variables. For example, Cargo sees its own configuration when
   `CARGO_BUILD_JOBS` is absent, while libtest receives `RUST_TEST_THREADS` directly.
   Document the memory limit and how a kill is reported. Verify the count in Kiri when
   adding a tool or changing its version.

## Alternatives considered

- Every CPU the machine shows, the earlier behaviour: tools started more workers than the memory held.
- On Windows, only what Windows reports: it counts as used the files the machine caches and, for seconds, what was
  just freed. On a PC with 16 GB, writing 6 GB of files moved the report from 12.1 to 6.1 GB while the machine still
  had 7.3 GB available, and it took 13 seconds to come back after the files were removed. Paperless's start got one CPU
  and 2.5 GB, where the kernel killed it.
- Emptying that cache before each reading: Windows gets the memory back only seconds later, and the next step reads
  its files from the disk again.
- A fixed 4 GB per container, the earlier behaviour: three single-process builds (two Next.js builds and a `rustc`)
  stayed killed.

## Consequences

- On Windows WSL 2 gives its machine half of the PC's memory unless the person's `.wslconfig` says otherwise, and the
  size of a container does not know that limit: on a PC with 16 GB a container can be given 10 GB in a machine of
  7.75 GB. A process that needs more than the machine has is killed there, below the container's limit that
  the gap `memory_limit_reached` names. Before the engine starts, for about a minute after it stops and in the App's
  memory field, the reading is what Windows reports. An older Windows gives every virtual machine the same process
  name: beside another one the reading counts the file cache alone.
- A tool that counts the machine's CPUs instead of its affinity escapes the pin. Measured in Kiri with four CPUs given
  on a machine of twenty: `nproc`, `os.sched_getaffinity` and Node's `os.availableParallelism()` see 4; `nproc --all`,
  Python 3.12's `os.cpu_count()` and Node's `os.cpus()` see 20. With two CPUs on a host showing twenty, Kiri
  reported two for the JVM, .NET, Go, Cargo, CMake's Make jobs, Python affinity and Node parallelism.
  Affinity limits where processes run. A project can still override a tool default or request extra workers.
- Where a tool changes how it counts between versions, its specialist handles the affected range. Next.js before 16.5.0 gets
  `CIRCLE_NODE_TOTAL` (`VERSION_RULES` in `daodan/core/preparation/node.py`, AGENTS.md «Regole per versione degli
  esperti»). This override expires at the end of the module or test run. Other runs keep their original CI setting.
  Every expert or launcher states how its tool counts CPUs and memory and which parameter receives
  `container.shape`.
- A memory kill is the gap `memory_limit_reached`, with the CPUs the step had and those the machine shows when they
  differ (`module_runtime.CPUS_LINE`, `runner.memory_gap`). Use the cgroup event
  count for individual checks in a shared process. A preparation or observer
  may die before emitting its marks. On a nonzero exit read the engine's
  `State.OOMKilled` before removing the phase container (`container._memory_kill`).
  Exit code 137 alone cannot establish a memory kill. See the
  [Kiri controls](../../benchmarks/minimum-product/w3.md#container-memory).

## Evidence

- [Native worker-count checks](../../tests/test_dynamic_workers.py) in a Kiri VM on Modal.
- [benchmarks/module-runtime](../../benchmarks/module-runtime/README.md), «Memory from the machine, on Windows», and
  `windows_memory.py` beside it, which measures it again.
- [benchmarks/module-runtime](../../benchmarks/module-runtime/README.md), «Decision rule» and «Result»: CPUs of the
  modules, Memory from the machine, What each tool sees, Next.js version rule
- [`docs/upstream-gaps.md`](../upstream-gaps.md), the Next.js row

## Related

- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
- [Verify only selected suites before application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md)
