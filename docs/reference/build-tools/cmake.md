# CMake

CMake is the meta-build system of C and C++ projects (`CMakeLists.txt`, `CMakePresets.json`): it configures a build
that another tool, Make or Ninja, then runs. Family: [C and C++](families/c-cpp.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, container model, command nodes, restore through [Conan](conan.md) or [vcpkg](vcpkg.md), step 5 index, step 7 tests and starts |
| Official site | [cmake.org](https://cmake.org/) |
| Project version | Project constraint or the latest stable release from mise |
| Trigger files | `CMakeLists.txt`; beside it `CMakePresets.json`, `vcpkg.json`, `conanfile.txt`, `conanfile.py` |
| `build-tools.json` gate | none: the source runs on every project |

[How the CMake requirement is applied](../../adr/2026-12-23-use-the-projects-cmake-requirement-or-the-latest-stable-release.md)

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host (`premap/cmake.py`) | uses the CMake syntax tree for nested `project()` calls and the compilers the presets' toolchain files set | a configure plan and `model_not_run` until the container answers |
| 4 `find_modules` | container (`premap/cmake.py`) | configures each top folder, each folder below it that calls `project()`, each configure preset CMake lists for it and each Conan profile; reads the file API and CTest's listing | `cmake-project` units, `workspace` membership, `units` (`cmake-target`: type, sources, include folders, definitions, links, `presets`, `conan_profiles`), `toolchains` (`cmake`, `c`, `c++`), `command_files`, `builds`, `starts`, `tests` (runner `ctest`, with `count`), `package_graphs` |
| 5 `link_calls` | container | as the [family](families/c-cpp.md#the-index-in-step-5); a dependency FetchContent asks for is recorded and not downloaded | `compile_commands.json`, then the SCIP index |
| 7 `run_and_observe` | container (`dynamic/clang.py`) | a Debug build with `BUILD_TESTING=ON`, then CTest under Callgrind; a root where CTest registers no test is skipped | call sites of observer `dynamic-callgrind-clang` |
| 7 `run_and_observe` | container (`dynamic/runner.py`, `preparation/cmake.py`) | starts an executable: configure in the preparation, build and artifact in the execution | the outcome of the start |

What the model of step 4 states to run:

- each `EXECUTABLE` target is a command node `cmake --build build --target <name>` at the line of its
  `add_executable`, and a start (its artifact under `/daodan/state/build/cmake-<key>`), unless CTest names it as a
  test's program;
- each test CTest registers is a command node `ctest --test-dir build -R ^<name>$` at the line of its `add_test`.

The File API names each project and its first directory. The workspace groups the subdirectories reported
in `childIndexes` at every depth under their configure root. The C and C++ indexer can then configure the
whole tree once. Projects and targets can share a name. The model includes interface
libraries and excludes `UTILITY` and imported targets. The fast scan waits for the model for all these facts.

## Programs with a window

An executable starts on the `desktop` surface when its link line, in the file API, holds a library that makes windows:
Qt's Widgets or Quick, GTK 3 or 4, wxWidgets' core, SDL 2 or 3, GLFW
([decision](../../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)).
The surface is inferred: a `ui.json` of the project can state another. A toolkit that only a shared library of the
project links is not on the line, so that program stays as it was. [Meson](meson.md#programs-with-a-window) follows the
same rule.

Step 4 configures on Daodan's own image, without the system packages the project's CI installs. A project that requires
Qt or GTK stops there with `model_failed`, which names the missing package, and has no start. One that finds its toolkit
through [vcpkg](vcpkg.md) or [Conan](conan.md) goes on.

**Example.** The shop's `CMakeLists.txt` builds `shop-till`, which links the project's static library `desk`, and
`stock-sync`. `desk` uses GTK 4, so `-lgtk-4` is on `shop-till`'s link line and Daodan waits for its window. `stock-sync`
links GIO alone, and Daodan waits for its port.

## Commands Daodan runs

Step 4, per top folder, preset or profile (`SCRIPT`; `$i` is the restore's `init.cmake`, read when it exists), the
presets in the same command as CMake lists them beside a `CMakePresets.json` (`LISTED`):

```sh
cmake --list-presets=configure                   # LISTED: the two below for each preset "$p" it lists
cmake [-C "$i"] -S . -B "$b" [--preset "$p"]     # with the queries codemodel-v2 and cache-v2 in "$b/.cmake/api/v1/query"
ctest --test-dir "$b" --show-only=json-v1
```

Step 5 (`clang_run.py`, `configure_command`):

```sh
cmake [-C <init>] -S /work/<root> -B <build> -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
  -DCMAKE_PROJECT_TOP_LEVEL_INCLUDES=/tmp/daodan-clang/provider.cmake -DDAODAN_FETCH_LOG=<log>
```

A root whose FetchContent hosts are all allowed is configured again in the preparation, with
`-DFETCHCONTENT_BASE_DIR=<deps>` in place of `-DFETCHCONTENT_FULLY_DISCONNECTED=ON`; the commands of the downloaded
dependencies' files are dropped from the database.

Step 7, tests (`dynamic/clang.py`; `<valgrind>` is the family's Callgrind command, the whole line under
`timeout -k 30 3600`; the build takes its jobs from `CMAKE_BUILD_PARALLEL_LEVEL`, the CPUs of the run):

```sh
cmake [-C "$i"] -S . -B /daodan/state/build/<key> -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON \
  && cmake --build /daodan/state/build/<key> && cd /daodan/state/build/<key> \
  && callgrind_run.py ctest ... <valgrind> "$CTEST" --output-on-failure --timeout 1800
```

Step 7, start of an executable:

```sh
cmake [-C <init>] -S . -B /daodan/state/build/cmake-<key> -DCMAKE_BUILD_TYPE=Debug   # preparation
cmake --build /daodan/state/build/cmake-<key>                                       # execution
/daodan/state/build/cmake-<key>/<artifact>
```

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), returned in step 7 for the tests.

- **Tests.** CTest writes a line as each test ends, which begins with how many have ended and how many there are
  ([` 1/21 Test  #1: SystemInformationNew ......   Passed    5.78 sec`](https://cmake.org/cmake/help/book/mastering-cmake/chapter/Testing%20With%20CMake%20and%20CTest.html)).
  The observer reads the last one in the log of the run, and the checks before a start too. The unit is `tests`. A
  command of the project with `--quiet` or `--progress` writes no such line: it has no count.
- **Build.** Only with the Ninja generator, which has the total of [Ninja](meson.md#progress). The builds Daodan writes
  name no preset and [carry no Ninja](families/c-cpp.md#ninja), so CMake takes Makefiles, its default on Linux, and
  `make` gives nothing.
- **Configure.** Nothing while it runs.

## Code

- [`daodan/core/premap/cmake.py`](../../../daodan/core/premap/cmake.py): the file API model, presets, the choice of
  Conan or vcpkg, the package graphs.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) (`TOOLS["cmake"]`): what the step 4
  run carries.
- [`daodan/core/preparation/cmake.py`](../../../daodan/core/preparation/cmake.py): the pin (`CMAKE`, `NEED`),
  `managed_restores`, the configure of a start (`plan`).
- [`daodan/core/indexers/clang.py`](../../../daodan/core/indexers/clang.py),
  [`clang_run.py`](../../../daodan/core/indexers/clang_run.py): configure roots, the FetchContent provider
  (`PROVIDER`), the approval round (`approved`), the Dockerfile stage (`_docker`).
- [`daodan/core/dynamic/clang.py`](../../../daodan/core/dynamic/clang.py): CTest under Callgrind.

## Limits and known gaps

1. A configure that fails is `model_failed` (with its `preset` or `profile`); a `CMakeLists.txt` no configure
   reached is `model_partial`. The same gap identifies a nested project or compiler the grammar could
   not read, a computed compiler, or a File API reply missing a project name or directory.
2. In step 5 FetchContent downloads nothing. A root that needs a download is `unavailable`
   (`download-outside-registries`) with the hosts CMake recorded; hosts nobody decided give `approval_required`,
   refused ones `host_denied`. Daodan takes a host only from an `https` URL at port 443 (`clang_run._host`): for
   any other URL, git's scp form (`git@host:path`) among them, it asks for nothing and the root stays `unavailable`.
   `file(DOWNLOAD)` and `ExternalProject` are not recorded.
3. A configure that reads a git submodule not checked out makes its unit `unavailable` (`submodule-absent`).
4. After a configure alone CTest lists the tests without their program, so every `EXECUTABLE` target is then a
   possible start, tests' programs included.
5. The test count of step 4 comes from the project's own configure, without `-DBUILD_TESTING=ON`. Where it is zero,
   step 7 runs no CTest and the `no_tests` gap names the project's `BOOL` options left off (`cache-v2`).
6. Not observed in step 7: a test CTest runs through a shell or an interpreter, and a test CTest stops at its own
   `TIMEOUT`. The second runs once more, alone and without Callgrind. If it passes, the gap is `recorder_timeouts`
   and no failure ([decision](../../adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)).
   With `--stop-on-failure` the tests CTest did not reach stay not run, and the run stays `tests_failed`.
7. A started program that ends at once is `app_not_started`, with its exit code.
8. With vcpkg and Conan both declared and no preset naming either toolchain file, vcpkg prepares the configure and a
   `choice` gap says so.
9. The presets configured are those `cmake --list-presets=configure` lists: with the files `include` names, without
   a hidden preset or one whose `condition` is false on Linux. Presets CMake cannot read are a `manifest_unreadable`
   gap of `CMakePresets.json` with CMake's error; the plain configure runs. The compilers are planned before CMake
   lists the presets, from the toolchain files the presets of `CMakePresets.json` name: a compiler only a preset of an
   included file names stays that configure's `model_failed`.

## Tests

- [`tests/test_codebase_map_premap_cmake.py`](../../../tests/test_codebase_map_premap_cmake.py)
- [`tests/test_codebase_map_indexers_clang.py`](../../../tests/test_codebase_map_indexers_clang.py)
- [`tests/test_codebase_map_dynamic_clang.py`](../../../tests/test_codebase_map_dynamic_clang.py)
- [`tests/test_callgrind_run.py`](../../../tests/test_callgrind_run.py): the second run at normal speed
- [`tests/test_codebase_map_dynamic_app.py`](../../../tests/test_codebase_map_dynamic_app.py)
- [`tests/test_tool_progress.py`](../../../tests/test_tool_progress.py)
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/compiled-languages.md)
  ([`cmake-executables.json`](../../../benchmarks/tool-coverage/results/cmake-executables.json)).
