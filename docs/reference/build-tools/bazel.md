# Bazel

Bazel is a multi-language build system that evaluates `BUILD` files into a graph of targets (`MODULE.bazel`,
`WORKSPACE`, `BUILD.bazel`). It belongs to no family page: this card is complete by itself
([index of the cards](README.md)). Its C and C++ targets are indexed and observed with the tools of the
[C and C++](families/c-cpp.md) family.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5, with steps 5 and 7 for C and C++ targets ([scale](README.md#support-scale)) |
| Capabilities | Read on host: no. Model: yes. Command nodes: yes. Restore: yes (`bazel fetch`). Index: yes (C and C++). Run and test: yes (tests of C and C++ targets; `bazel build`, `run` and `test` commands) |
| Official site | [bazel.build](https://bazel.build/) |
| Bundled tools | `9.3.1` (`VERSION` in `daodan/core/preparation/bazel.py`; the same binary and SHA-256 in `DOWNLOAD` of `daodan/core/premap/bazel.py`), scip-clang `v0.4.1` (`VERSION` in `daodan/core/indexers/clang.py`), Valgrind `3.22.0` (`VALGRIND_VERSION` in `daodan/core/dynamic/callgrind.py`) |
| Trigger files | `MODULE.bazel`, `WORKSPACE`, `WORKSPACE.bazel` (`WORKSPACES`): the model runs in the top folder that holds one |
| Gate | None: `daodan/data/build-tools.json` does not name the `bazel` source, so it runs on every project and emits a command only where a workspace file exists |

## In the pipeline

Project builds use the version selected by [mise](mise.md) from the project's declarations.
An unconstrained project uses the latest stable Bazel.

No static reader exists for Bazel: loading a `BUILD` file runs Starlark, so the model comes only from Bazel in
Daodan's container
([Run project code only in Daodan's container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md),
[Take command nodes from the build tool first](../../adr/2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)).

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| [4 `find_modules`](../../architecture/steps/04-find-modules.md) | Container, in the preparation (Bazel fetches the module graph and the rules its `BUILD` files load) | `bazel query` of every library, binary and test rule of `//...`; with a `MODULE.bazel`, `bazel mod graph` | `units` (`bazel-target` per rule, with its rule class, sources, defines and internal `deps`; `bazel-module` for the root module), `workspace`, `package_graphs` (ecosystem `bazel`), `command_files` (a `bazel run` and a `bazel build` node per binary, a `bazel test` node per test, a `bazel build` node per library, each with the line of its rule), `starts` and `builds` per binary, one `tests` entry per workspace with the count of test rules |
| [5 `link_calls`](../../architecture/steps/05-link-calls.md) | Container (analyzer `scip-clang`) | In the preparation `bazel aquery` lists the `CppCompile` actions without building; they become a `compile_commands.json` for scip-clang. The rest is as the [C and C++ family](families/c-cpp.md) | A SCIP index of the workspace's C and C++ files |
| [7 `run_and_observe`](../../architecture/steps/07-run-and-observe.md) | Container (observer `dynamic-callgrind-clang`; `dynamic/runner.py` for builds, starts and module tests) | `bazel fetch` in the preparation, then `bazel test` offline with each test under Valgrind's Callgrind, in each workspace that owns a C or C++ target; the runner rewrites a `bazel build`, `run` or `test` command to share that cache and stay offline | Observed C and C++ call sites; built and started binaries |

The restore is `bazel fetch` of the targets a command names
([Restore dependencies in the preparation](../../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)).
The preparation and the execution share one output root (`--output_user_root=/daodan/state/home/.cache/bazel-root`)
and one user name (`USER=daodan`), because Bazel names its output root after the user.

## Commands Daodan runs

Step 4, in the preparation, with `USER=daodan`:

```sh
bazel --max_idle_secs=5 query 'kind(".*_(library|binary|test) rule", //...)' --output=streamed_jsonproto --keep_going
bazel --max_idle_secs=5 mod graph --output=json      # where the folder holds a MODULE.bazel
```

Step 5, in the preparation:

```sh
bazel --max_idle_secs=5 aquery 'mnemonic("CppCompile", //...)' --output=jsonproto --include_artifacts=false --keep_going
bazel --max_idle_secs=5 info output_base
```

Step 7, the observer; each workspace stops after 3600 seconds:

```sh
# preparation
USER=daodan bazel --output_user_root=/daodan/state/home/.cache/bazel-root --batch fetch <targets>
# execution
export USER=daodan
bazel --output_user_root=/daodan/state/home/.cache/bazel-root --batch test --compilation_mode=dbg \
  --copt=-fdebug-prefix-map=/proc/self/cwd=<workspace> --copt="-fdebug-prefix-map=$execroot=<workspace>" \
  --nofetch --strategy=TestRunner=local --test_env=VALGRIND_LIB \
  --run_under="valgrind -q --tool=callgrind ..." --test_output=errors //...
```

`--test_output=errors //...` is the default; a `tests` entry of the pre-map that declares its own `bazel test`
supplies these words instead. Step 7, the runner, for a `bazel build`, `run` or `test` command of a module
(`command_argv`):

```sh
bazel --output_user_root=/daodan/state/home/.cache/bazel-root --batch <build|run|test> --nofetch <the command's words>
```

## CPU and memory in the container

- **What Bazel counts.** Daodan passes Bazel no `--jobs`, `--local_cpu_resources` or `--local_ram_resources`. The
  step-4 run and the observer start their container with a memory limit and no CPU limit, so Bazel sizes its local
  resources by what the container shows. The analyzer's container is limited to its `cpus` argument (1 by default,
  `indexers/clang.py`), which is also scip-clang's job count. The commands of `dynamic/runner.py` run on the CPUs of the run's shape: the script
  is pinned to them with `taskset` and receives their number as `DAODAN_CPUS`.
- **Which parameter receives `container.shape`.** None of Bazel's own. `container.shape` gives a memory to each run
  over the least its module states: 3 GB at step 4 (`memory` in `TOOLS["bazel"]`, `container_runner.py`), at least
  the same 3 GB for the analyzer when a Bazel build is among its units (`indexers/clang.py`), 6 GB for the observer
  (`MEMORY` in `dynamic/clang.py`)
  ([Size project containers like a CI runner](../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)).
  Bazel has no entry in `VERSION_RULES`
  ([Version rules: how they are maintained](../../upstream-gaps.md#version-rules-how-they-are-maintained)).
- **How a process killed for memory reaches the person.**
  - Step 4: a killed `bazel query` or `bazel mod graph` is a `model_failed` gap with the end of its error output,
    and a second one on its folder whose cause names the memory limit of its run in GB.
  - Step 5: a killed `bazel aquery` leaves the unit without a compilation database; the unit is `failed` with the
    exit code of the aquery and keeps its static facts.
  - Step 7, tests: an exit code 137 before the time limit is the `tests_killed` gap, which states the container's
    memory limit in GB and that a killed process writes no trace.
  - Step 7, runner commands: the gap is `memory_limit_reached`, with the limit and the remedy.

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), not returned yet.

`--build_event_json_file=<path>` writes the
[Build Event Protocol](https://bazel.build/remote/bep), which Bazel publishes for programs: the targets requested,
then each one, with the tests in it, as they complete. The unit is `targets`. One large binary is one target and goes
from 0 to 1.
`fetch`, `query` and `aquery` give events without a total, and `mod graph` writes no event file.

## Code

- [`daodan/core/premap/bazel.py`](../../../daodan/core/premap/bazel.py): the model source (`COMMAND_NODES = True`).
- [`daodan/core/preparation/bazel.py`](../../../daodan/core/preparation/bazel.py): the pin, the hosts, the shared
  output root, the fetch and the rewrite of a command;
  [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) (`TOOLS["bazel"]`).
- [`daodan/core/indexers/clang.py`](../../../daodan/core/indexers/clang.py) (`BUILDS["bazel-target"]`) and
  [`clang_run.py`](../../../daodan/core/indexers/clang_run.py) (`bazel_prepare`, `bazel`, `aquery_database`).
- [`daodan/core/dynamic/clang.py`](../../../daodan/core/dynamic/clang.py): the observer;
  [`dynamic/runner.py`](../../../daodan/core/dynamic/runner.py): family `bazel`.

## Limits and known gaps

- Bazel reaches `bcr.bazel.build`, `mirror.bazel.build` and GitHub's hosts (`HOSTS`). They are not package
  registries, so the run waits for the person's approval before it starts
  ([Open only package registries and toolchain hosts without asking](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).
- Steps 5 and 7 cover C and C++ targets only (`cc_*` rules, or C and C++ sources). Targets of other languages keep
  their units, edges and command nodes from step 4.
- A query that ends with exit code 3 under `--keep_going` keeps the targets that loaded, with a `model_partial` gap;
  any other failure is `model_failed`.
- A `bazel_dep` of the root module is in the package graph and is never a unit.
- A failed fetch is `restore_failed`, and a module's tests or start do not run after it (`checks`). Bazel's exit
  code 4 is `no_tests`; the other outcomes are `tests_not_started`, `tests_failed`, `tests_timeout` and
  `tests_killed`.

## Tests

- [`tests/test_codebase_map_premap_bazel.py`](../../../tests/test_codebase_map_premap_bazel.py)
- [`tests/test_codebase_map_dynamic_clang.py`](../../../tests/test_codebase_map_dynamic_clang.py)
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py), with the real tools.

Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/compiled-languages.md).
