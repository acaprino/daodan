# Zig

Zig is a compiler whose build system is a Zig program (`build.zig`, with the packages of `build.zig.zon`). It belongs
to no family page: this card is complete by itself ([index of the cards](README.md)).

The problems met with it, the rule that holds today and the tests to run when it changes are in the
[tool playbook](../tool-playbook.md#rust-go-net-and-zig).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 4/5: no step-6 index ([scale](README.md#support-scale)) |
| Capabilities | Read on host: partial (`build.zig.zon` only). Model: yes. Command nodes: yes. Restore: yes (the package fetch of `zig build --list-steps`). Index: no. Run and test: yes (build steps run offline; no call observer) |
| Official site | [ziglang.org](https://ziglang.org/) |
| Bundled tools | `0.16.0` (`VERSION` in `daodan/core/preparation/zig.py`, with the archive's SHA-256; `daodan/core/premap/zig.py` reads the same constant) |
| Trigger files | `build.zig` (model, command nodes), `build.zig.zon` (static reading, restore) |
| Gate | None: `daodan/data/build-tools.json` does not name the `zig` source, so it runs on every project and emits a command only where a `build.zig` exists |

## In the pipeline

`build.zig` is code: listing its steps compiles and runs it. It runs only in Daodan's container
([Run project code only in Daodan's container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md),
[Take command nodes from the build tool first](../../adr/2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)).

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| [4 `find_modules`](../../architecture/steps/04-find-modules.md) | Host (`build_units._zig` reads the name and the path dependencies of `build.zig.zon`), then container, in the preparation (`zig build --list-steps`, which also fetches the packages) | The top-level steps of each `build.zig` | `units` (`zig-package`, where the static reader named none), `command_files` (one `zig build <step>` node per step, with its description), a `builds` entry (`zig build`), a `starts` entry (`zig build run`) where a `run` step exists, a `tests` entry (`zig build test`) where a `test` step exists |
| [5 `link_calls`](../../architecture/steps/05-link-calls.md) | Nowhere | Zig is not among the languages the snapshot reads, and no analyzer lists it | Nothing |
| [7 `run_and_observe`](../../architecture/steps/07-run-and-observe.md) | Container (`dynamic/runner.py`, family `zig`) | The preparation fetches the packages where the folder holds a `build.zig.zon`; the execution runs the chosen `zig build <step>` offline. No observer records Zig calls | Built, started or tested steps, with their outcome |

mise installs the project's whole or partial Zig version, or the latest stable Zig release if unspecified
([Resolve project toolchains in Kiri and use the latest stable release by default](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)).

## Commands Daodan runs

Step 4, with `NO_COLOR=1 ZIG_GLOBAL_CACHE_DIR=/daodan/state/zig-cache`:

```sh
zig version                  # execution, project root
zig build --list-steps       # preparation, in each folder that holds a build.zig
```

Step 7, with the same two variables and Zig on the `PATH` (`ENV`):

```sh
zig build --list-steps       # preparation, where the folder holds a build.zig.zon: the restore
zig build <step>             # execution, offline
```

## CPU and memory in the container

- **What Zig counts.** Daodan passes `zig build` no `-j` and no memory option. The step-4 run starts its container
  with a memory limit and no CPU limit, so Zig sizes its parallelism by the CPUs the container shows. The steps of
  `dynamic/runner.py` run on the CPUs of the run's shape: the script is pinned to them with `taskset` and receives
  their number as `DAODAN_CPUS`.
- **Which parameter receives `container.shape`.** None of Zig's own. Zig's memory option, `--maxrss`, schedules only
  the steps a `build.zig` declares with a `max_rss`, and is the machine's memory where none is given
  (`process.totalSystemMemory`, `sysinfo`, in `lib/compiler/build_runner.zig` of 0.16.0). Daodan passes none, so such
  steps run side by side by the machine's memory: a shortcut, until a measured project has one killed for memory.
  `container.shape` gives the step-4 run a memory over 4 GB (`memory` in `TOOLS["zig"]`, `container_runner.py`); the
  runner takes the whole shape, CPUs and memory
  ([Size project containers like a CI runner](../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)).
  Zig has no entry in `VERSION_RULES`
  ([Version rules: how they are maintained](../../upstream-gaps.md#version-rules-how-they-are-maintained)).
- **How a process killed for memory reaches the person.**
  - Step 4: a killed `zig build --list-steps` is a `model_failed` gap on its `build.zig`, with the end of its error
    output or its exit status, and a second one on its folder whose cause names the memory limit of its run in GB.
  - Step 7: the kernel's kill count of the container rises during the step, and the gap is `memory_limit_reached`,
    with the limit and the remedy (give the project's containers more memory, or free some).

## Progress

[`undocumented`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[`ZIG_PROGRESS`](https://andrewkelley.me/post/zig-new-cli-progress-bar-explained.html) (Zig 0.13) sends the steps of
`zig build` with their total. The published specification describes messages with names of 40 bytes. The
[release notes of Zig 0.16.0](https://ziglang.org/download/0.16.0/release-notes.html), which Daodan runs, raise them to
120, and the specification was not updated. Neither says which message counts the steps: that is in the source.

## Code

- [`daodan/core/build_units.py`](../../../daodan/core/build_units.py) (`_zig`): the static reader of `build.zig.zon`.
- [`daodan/core/premap/zig.py`](../../../daodan/core/premap/zig.py): the model source (`COMMAND_NODES = True`).
- [`daodan/core/preparation/zig.py`](../../../daodan/core/preparation/zig.py): the pin, the environment, the restore
  and the check that it succeeded;
  [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) (`TOOLS["zig"]`).
- [`daodan/core/dynamic/runner.py`](../../../daodan/core/dynamic/runner.py): family `zig`.

## Limits and known gaps

- No call graph: step 5 has no analyzer and step 7 no observer for Zig.
- `zig build --list-steps` gives no line and no dependency between steps: a command node cites its `build.zig`
  without a line.
- The step names are read from the fixed-width table Zig prints (28 columns for the name). A row with no unambiguous
  name is skipped, with a `model_partial` gap. A failed command, or a list without the `install` and `uninstall`
  steps, is `model_failed`.
- The static reader uses the Zig syntax tree for the `build.zig.zon` package name and the `.path` entries in
  `.dependencies`. An unreadable object or name leaves a gap. `zig build --list-steps` supplies the build steps.
- A failed package fetch is `restore_failed`, and the module's tests or start do not run after it (`checks`). A
  package host outside the package registries opens only after the person approves it
  ([Open only package registries and toolchain hosts without asking](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).

## Tests

- [`tests/test_zig_build_steps.py`](../../../tests/test_zig_build_steps.py)

Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/zig-build-steps.md).
