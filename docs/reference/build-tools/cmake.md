# CMake

CMake is the meta-build system of C and C++ projects (`CMakeLists.txt`, `CMakePresets.json`): it configures a build
that another tool, Make or Ninja, then runs. Family: [C and C++](families/c-cpp.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, container model, command nodes, restore through [Conan](conan.md) or [vcpkg](vcpkg.md), step 5 index, step 7 tests and starts |
| Official site | [cmake.org](https://cmake.org/) |
| Project version | The version the project asks for (`.tool-versions`), or the latest stable release from mise. `cmake_minimum_required` is not a request |
| Trigger files | `CMakeLists.txt`; beside it `CMakePresets.json`, `vcpkg.json`, `conanfile.txt`, `conanfile.py` |
| `build-tools.json` gate | none: the source runs on every project |

[How the CMake requirement is applied](../../adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host (`premap/cmake.py`) | uses the CMake syntax tree for nested `project()` calls and the compilers the presets' toolchain files set | a configure plan and `model_not_run` until the container answers |
| 4 `find_modules` | container (`premap/cmake.py`) | configures each top folder, each folder below it that calls `project()`, each configure preset CMake lists for it and each Conan profile; reads the file API and CTest's listing | `cmake-project` units, `workspace` membership, `units` (`cmake-target`: type, sources, include folders, definitions, links, `presets`, `conan_profiles`), `toolchains` (`cmake`, `c`, `c++`), `command_files`, `builds`, `starts`, `tests` (runner `ctest`, with `count`), `package_graphs` |
| 5 `link_calls` | container | as the [family](families/c-cpp.md#the-index-in-step-5); a dependency FetchContent asks for is recorded and not downloaded | `compile_commands.json`, then the SCIP index |
| 7 `run_and_observe` | container (`dynamic/clang.py`) | a Debug build with `BUILD_TESTING=ON`, then CTest under Callgrind; a root where CTest registers no test is skipped | call sites of observer `dynamic-callgrind-clang` |
| 7 `run_and_observe` | container (`dynamic/runner.py`, `preparation/cmake.py`) | starts an executable: configure in the preparation, build and artifact in the execution, with `cmake --install` between the two where it has a window | the outcome of the start |

What the model of step 4 states to run:

- each `EXECUTABLE` target is a command node `cmake --build build --target <name>` at the line of its
  `add_executable`, or of the project's call that leads there (Qt's `qt_add_executable`), and a start (its artifact under `/daodan/state/build/cmake-<key>`), unless CTest names it as a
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

Daodan's image has no Qt and no GTK. A project that requires one gets it from Ubuntu
([below](#system-packages-the-configure-lacks)), or from [vcpkg](vcpkg.md) or [Conan](conan.md) where it declares them.

Daodan installs a program with a window before it starts it, with `cmake --install <build>`
([decision](../../adr/2026-12-27-install-a-program-with-a-window-before-it-starts.md)): its icons and data are then at
the paths the configure gave it. The program still runs from the build folder: data that it looks for beside itself
(`applicationDirPath() + "/../share"`) is not there. A script that `install(PROGRAMS)` installs adds no start, because CMake's file API does not list it.

**Example.** The shop's `CMakeLists.txt` builds `shop-till`, which links the project's static library `desk`, and
`stock-sync`. `desk` uses GTK 4, so `-lgtk-4` is on `shop-till`'s link line and Daodan waits for its window. `stock-sync`
links GIO alone, and Daodan waits for its port.

## System packages the configure lacks

When a configure fails, step 4 runs the commands of that folder once more in a container where it can install packages
([decision](../../adr/2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md)). This holds
for the folder's own configure and for one with a Conan profile. A preset's runs again only beside one of those. A
configure whose vcpkg or Conan restore failed does not run again: that failure is the cause.

CMake writes what it looked for in vain in its
[configure log](https://cmake.org/cmake/help/latest/manual/cmake-configure-log.7.html): the configuration files of each
`find_package` and the programs. It does so from version 4.1. pkg-config's modules come from Daodan's
[wrapper](../../../daodan/core/preparation/pkgconfig.py), with any CMake. Daodan installs the Ubuntu package of each,
configures again and goes on until the configure passes or nothing new can be installed, for 20 rounds at most. A
configure that fails and asks for nothing more gets, once, the private headers that Ubuntu keeps apart from the libraries
there, such as `qt6-base-private-dev`: a project that uses `Qt6::GuiPrivate` needs them, and only CMake's error says so.

- The packages become facts of the project at its `CMakeLists.txt`. The index of step 5 and the starts and tests of
  step 7 install them without asking.
- A name in several packages, with no reason to prefer one, is not installed: `system_package_unavailable` names them.
- A configure that still fails is `model_failed`, with the packages installed until then in `installed`.
- `system_packages_failed` says that the second run did not end, or that its vcpkg or Conan restore failed: the first
  answer stays. It also names a package that APT did not install while the configure still asks for it. The next analysis
  tries again.

**Example.** The shop's till asks for `find_package(Qt6 COMPONENTS Widgets)`. The first configure stops. The log says that
CMake looked for `Qt6Config.cmake`, which Ubuntu ships in `qt6-base-dev`. Daodan installs it, configures again and finds
the program `shop-till` with its window.

**Example.** The shop's remote desk asks for `find_package(FreeRDP)`. Ubuntu ships `FreeRDPConfig.cmake` in
`freerdp2-dev` and in `freerdp3-dev`. Daodan installs neither, and the gap `system_package_unavailable` names both.

A configure that passes runs again too, where a [menu entry](#programs-with-a-window) of its folder opens a program that
no configure of CMake builds. The project may have left it out because it found no window toolkit. Then Daodan installs only the
toolkits that CMake looked for in vain, the libraries made with one, and what the configure lacks with them. If the program does not come, those
packages go away. A preset that configured in the first run and fails in the second keeps its first answer.

**Example.** The shop's print server builds `labels` only if `find_package(Qt6 COMPONENTS Widgets)` finds Qt. The
configure passes without it, and `labels.desktop` opens `labels`. Daodan installs `qt6-base-dev`, configures again and
finds the program with its window.

**Example.** During the second run Ubuntu's archive does not answer. The person reads that the till has no model because
Qt is missing (`model_failed`), and that Daodan could not try to install it (`system_packages_failed`).

## Older projects and newer CMake

`cmake_minimum_required(VERSION 3.10)` says which CMake is old enough to fail, not which one to install. Daodan takes the
latest stable release, which follows the rules of version 3.10 for that project
([decision](../../adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)). CMake 4
refuses a project older than 3.5. Every run therefore has CMake's own remedy, `CMAKE_POLICY_VERSION_MINIMUM=3.5`, which
changes nothing for the other projects.

## Commands Daodan runs

Step 4, per top folder, preset or profile (`SCRIPT`; `$i` is the restore's `init.cmake`, read when it exists), the
presets in the same command as CMake lists them beside a `CMakePresets.json` (`LISTED`):

```sh
cmake --list-presets=configure                   # LISTED: the two below for each preset "$p" it lists
cmake [-C "$i"] -S . -B "$b" [--preset "$p"]     # with the queries codemodel-v2, cache-v2 and configureLog-v1 in
                                                 # "$b/.cmake/api/v1/query"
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
cmake --install /daodan/state/build/cmake-<key>                                     # with a window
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
  `managed_restores`, the configure of a start (`plan`), the remedy for older projects (`POLICY`).
- [`daodan/core/preparation/configure_packages.py`](../../../daodan/core/preparation/configure_packages.py): the rounds
  that install what a configure lacks.
- [`daodan/core/indexers/clang.py`](../../../daodan/core/indexers/clang.py),
  [`clang_run.py`](../../../daodan/core/indexers/clang_run.py): configure roots, the FetchContent provider
  (`PROVIDER`), the approval round (`approved`), the Dockerfile stage (`_docker`).
- [`daodan/core/dynamic/clang.py`](../../../daodan/core/dynamic/clang.py): CTest under Callgrind.

## Limits and known gaps

1. A configure that fails is `model_failed` (with its `preset` or `profile`); a `CMakeLists.txt` no configure
   reached is `model_partial`. The same gap identifies a nested project or compiler the grammar could
   not read, a computed compiler, or a File API reply missing a project name or directory. Daodan does not install
   a library that `find_library` looks for, or that the project looks for by compiling a test program: the log has the
   failed compilation, but no event that names the library. LLVM's and Clang's packages are not in the table either: CMake
   reaches them through a link that Ubuntu's index does not follow.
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
- [`tests/test_preparation_configure_packages.py`](../../../tests/test_preparation_configure_packages.py)
- [`tests/test_codebase_map_indexers_clang.py`](../../../tests/test_codebase_map_indexers_clang.py)
- [`tests/test_codebase_map_dynamic_clang.py`](../../../tests/test_codebase_map_dynamic_clang.py)
- [`tests/test_callgrind_run.py`](../../../tests/test_callgrind_run.py): the second run at normal speed
- [`tests/test_codebase_map_dynamic_app.py`](../../../tests/test_codebase_map_dynamic_app.py)
- [`tests/test_tool_progress.py`](../../../tests/test_tool_progress.py)
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/compiled-languages.md)
  ([`cmake-executables.json`](../../../benchmarks/tool-coverage/results/cmake-executables.json)). The system packages:
  [`benchmarks/configure-packages`](../../../benchmarks/configure-packages/README.md).
