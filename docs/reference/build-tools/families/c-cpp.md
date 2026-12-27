# C and C++

C and C++ have no single build tool: a project is built by [CMake](../cmake.md), [Meson](../meson.md),
[GNU Autotools](../autotools.md) or a plain Makefile ([GNU Make](../make.md), in the
[task runners](task-runners.md) family), and its libraries may come from [Conan](../conan.md) or
[vcpkg](../vcpkg.md). This page states once what those tools share. Each card keeps only its differences.

Every one of these builds is code of the project (CMake scripts, `meson.build`, `configure`, recipes), so each runs
only in Daodan's container
([Run project code only in Daodan's container](../../../adr/2026-12-11-run-project-code-only-in-daodans-container.md));
`premap.EXECUTES` names the unit kinds `cmake-target`, `meson-target`, `make-target` and `autotools-project` for
that reason.

The problems met with these tools, the rule that holds today and the tests to run when one changes are in the
[tool playbook](../../tool-playbook.md#c-and-c).

## How the family is recognised

None of the family's sources (`cmake`, `meson`, `autotools`, `autotools-model`, `vcpkg`) is named in
`daodan/data/build-tools.json`, so [step 3](../../../architecture/steps/03-recognize-stack.md) does not gate them:
they run on every project (`premap/__init__.py`, `_chosen`). Each source finds its own file by name
(`CMakeLists.txt`, `meson.build` and `vcpkg.json` in the inventory; `configure.ac` or `configure.in` on disk, in a
folder the snapshot holds) and states nothing for a project without one.

## The model in step 4

[Step 4](../../../architecture/steps/04-find-modules.md) asks each build tool for its own model. CMake, Meson and
Autotools configure first, into a build folder outside the project's copy:

| Build | What answers | Unit kind |
| --- | --- | --- |
| CMake | the file API (`codemodel-v2`, `cache-v2`) and `ctest --show-only=json-v1` | `cmake-target` |
| Meson | `meson introspect --targets --projectinfo --tests --buildsystem-files --installed` | `meson-target` |
| Autotools | `autoconf --trace`, the project's `configure`, `make -pnk` | `autotools-project` |
| Make | `make -pnk` (see [GNU Make](../make.md)) | `make-target` |

- Each model source also states what the build declares to run: command nodes (`command_files`), `builds`, `starts`
  (an executable the build produces, or a [script that Meson installs](../meson.md#programs-that-are-not-targets),
  `needs_build: true`, no port) and `tests`
  ([data model](../../../concepts/data-model.md)).
- The commands run through `container_runner.py`, behind the run's proxy, which opens the package registries and the
  hosts the person approved.
- A cross compiler a preset, a Conan profile or a Meson cross file names is brought onto the path only where
  `preparation.COMPILERS` knows it. For `arm-none-eabi-gcc`, `-g++`, `-cc` and `-c++`, Kiri installs
  the requested Arm GNU toolchain or its latest stable release, verified against Arm's SHA-256 file.
  Any other compiler stays the configure's own failure.

## The compilation database is the common product

A compilation database (`compile_commands.json`) lists, for each source file, the exact compiler command that builds
it. It is the one input of the C and C++ index, and every build gives it from its own run
(`indexers/clang_run.py`):

| Build | How the database is written |
| --- | --- |
| CMake | the configure, with `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` |
| Meson | `meson setup`, whose Ninja backend writes it |
| Autotools | `autoreconf -fi`, an out-of-tree `configure`, then `make` under Bear |
| Make | the project's `make` under Bear, with the targets the pre-map states ([GNU Make](../make.md)) |

- **Bear** records the compiler commands a build starts. It is Ubuntu 24.04's package `3.1.3`, carried with the
  libraries it needs as `.deb` files checked by SHA-256 (`indexers/clang.py`, `BEAR`) and installed with `dpkg -i` in
  the execution. A build under Bear that ends with an error runs once more with `--append`.
- A build that ends with an error keeps the commands it ran; a build that writes no database, or one with no compile
  command, makes its unit `failed` with the tool's own output.
- The same module takes a database from a Go module's cgo packages and from Bazel's compile actions. An MSBuild
  project gives none: its unit is `unavailable`.

## Ninja

Kiri prepares Ninja through [mise](../mise.md). An unversioned build uses the latest stable release.
Daodan never reads a `build.ninja` file and Ninja has no card.

- With Meson it is carried in every step, as Meson's backend.
- With CMake it is carried in step 4 only, as a generator a preset may name (`container_runner.py`,
  `TOOLS["cmake"]`). The configures of steps 5 and 7 name no preset and carry no Ninja.

## Dependencies

- Conan and vcpkg restore only beside a `CMakeLists.txt`
  ([Restore Conan and vcpkg dependencies only for CMake consumers](../../../adr/2026-12-11-restore-conan-and-vcpkg-dependencies-only-for-cmake-consumers.md)).
  The restore writes an initial cache, `/daodan/state/prep/<key>/init.cmake`, that names the manager's toolchain
  file; every configure of that folder in steps 4, 5 and 7 reads it with `-C`
  (`preparation/cmake.py`, `managed_restores`).
- A restore that fails is a `restore_failed` gap with the manager's name and its error, and the configure runs
  without it.
- Meson never downloads a wrap
  ([Configure Meson projects without downloading wraps](../../../adr/2026-12-11-configure-meson-without-downloading-wraps.md)).
  Autotools and Make restore nothing.

## System libraries from Ubuntu's indexes

`preparation/libraries.py` maps each shared library the loader finds by name to the Ubuntu package that ships it.

- The table (`daodan/data/system-libraries.tsv`) is built from the Contents indexes of the Ubuntu archive for the
  image's release and architecture, in its three pockets, each index taken by the digest its `Release` file gives,
  and from the system search path of the image's loader (`ld.so --help`).
  `.github/workflows/libraries.yml` rebuilds it every week.
- A library keeps the packages of the first Ubuntu component that ships it (`main`, `restricted`, `universe`,
  `multiverse`). More than one package is a choice Daodan does not make.
- The table also holds each typelib a package puts in the `girepository-1.0` folder of one of the loader's folders,
  where GObject Introspection looks for it. The [Python family](python.md#restore-restores) reads those rows on the
  host for a PyGObject project, and the [Meson specialist](../meson.md#programs-that-are-not-targets) for the scripts Meson
  installs (`preparation/typelibs.py`). The [.NET specialist](../dotnet.md#programs-with-a-window) reads them in the
  container, for GirCore's packages.
- Two more tables from the same indexes name the package of each pkg-config module (`system-pkgconfig.tsv`) and of each
  CMake package's configuration file (`system-cmake.tsv`). A configure that fails uses these two to install
  [what it lacks](../cmake.md#system-packages-the-configure-lacks).
- The first table is also used in the preparation of a module that starts on a desktop screen (`preparation/display.py`): after the
  restores, `ldd` lists what the shared objects under `/work`, the Python environments and the run's home need and
  the loader does not find; `apt-get` installs the packages the table names.
- A library in no package, or in more than one, is a `DAODAN-LIBRARIES` line of `prepare.log`. An install that fails
  is the missing tool `libraries@ubuntu`.

## The index in step 5

[Step 5](../../../architecture/steps/05-link-calls.md) indexes C and C++ with `scip-clang` `v0.4.1`
(`indexers/clang.py`: `VERSION`, `NEEDS_CONTAINER = True`). The versions in use are listed in
[Languages and tools](../../languages.md).

- The analyzer takes the pre-map's units as they are and discovers none. One container run configures or builds each
  root (`clang_run.py`) and then runs, per root:
  `scip-clang --compdb-path=<database> --package-map-path=<packages> --jobs=<JOBS> --show-compiler-diagnostics`.
- The image is `buildpack-deps:noble`, pinned by digest (`IMAGE`): gcc and g++ with their headers, glibc 2.39, dpkg
  and python3.
- The package map names the project and, for each system include folder, the Debian package that owns most of its
  files (dpkg's file lists).
- A command of a compiler that is not clang reads the builtin headers of clang `21.1.8`, which the copy carries
  (`CLANG_HEADERS`, `builtin_headers`).
- A CMake root that this run does not index is built and indexed in the stage of a Dockerfile that copies in its
  `CMakeLists.txt` (`_docker`).

Limits of `scip-clang`:

- It has an x86-64 Linux build only: on another architecture the language is `unavailable`.
- It writes no occurrence for a name declared in an `extern "C"` block. Daodan declares the gap (`EXTERN_C`); the
  register row and its state are in [upstream gaps](../../../upstream-gaps.md#scip-clang-names-declared-in-extern-c)
  ([ADR](../../../adr/2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md)).
- A site in a branch of `#if` the build does not compile has no occurrence (`INACTIVE`).
- A call through a function pointer, a struct field or a parameter ends on that value.

## The recorder in step 7

[Step 7](../../../architecture/steps/07-run-and-observe.md) observes C and C++ tests with Valgrind's Callgrind
(`dynamic/clang.py`, observer `dynamic-callgrind-clang`; `dynamic/callgrind.py`, shared with Rust). The comparison
with uftrace, LLVM XRay, `-finstrument-functions` and perf is written at the top of `dynamic/clang.py`
([Observe calls with exact recorders](../../../adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)).

- Valgrind is Ubuntu noble's package `3.22.0`, checked by SHA-256, unpacked with `dpkg-deb -x` in the preparation
  and never installed in the system. It reads one more file: the symbols of the image's dynamic linker, out of Ubuntu's
  `libc6-dbg` at the version of the image's C library (`LOADER`).
- Its options (`callgrind.OPTIONS`): `-q --tool=callgrind --vgdb=no --dump-instr=yes --dump-line=no
  --compress-pos=no --extra-debuginfo-path=/daodan/state/tools/loader --trace-children=yes
  --trace-children-skip=/usr/*,/bin/*,/sbin/*,/daodan/state/tools/*`, with one `callgrind.out.<pid>` per traced process.
- A CMake, Meson or Autotools root is built for debugging (the build type `Debug` or `debug`, `-g -O0` for
  Autotools) in `/daodan/state/build/`, outside the copy, then its tests run under Callgrind. One root's configure,
  build and tests may take 3600 seconds (`LIMIT`).
- A Make folder with a C or C++ source runs in the copy itself: the command its `tests` entries declare, else its
  `check` or `test` goal (`GOALS`), under Callgrind, after its own `configure` and `make all` where it has them, with
  `CFLAGS=-g CXXFLAGS=-g` in the environment (`EMULATED`). A makefile that sets `CFLAGS` itself keeps it.
- After the tests `callgrind_sites.py` turns the traces into call sites in the container, with their columns from the
  objects' DWARF line tables (`eu-addr2line` of elfutils `0.194`, from Ubuntu 26.04's archive, checked by SHA-256 and
  unpacked like Valgrind), within 900 seconds (`SYMBOLIZE`). On the host each site is placed on the call expression
  tree-sitter reads.
- A call to a function of a shared library reaches that function, the project's own libraries included. In between is a
  stub, a piece of code of the linkage table that jumps to the function. Callgrind skips the stubs of the section `.plt`
  alone, so for those of GCC's `.plt.sec` the reader does it
  ([rule](../../../../benchmarks/recording-time/README.md#calls-through-a-linkage-table)).
- CTest starts through `callgrind_run.py`. A test it reports as `Timeout` runs once more, alone and without Callgrind
  ([decision](../../../adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)). Meson has no limit under the
  recorder, and no test of Bazel, Make, Autotools or a script runs again.
- Not seen: an inlined call, a call written inside a macro's arguments or made by an operator or a destructor, code
  without line tables, a program started through a shell or an interpreter of the system.
- Seen without its place: a function in a section of its own (GCC's `section` attribute). The call to it stays external,
  with `???` for its package, because Callgrind knows the code of `.text` alone. The calls it makes are not seen, and no
  gap says so.
- Seen without its name: a function the C library chooses by the processor, such as `memcpy` or `strlen`. The call says
  `libc.so.6` and an address, and no gap says so.

**Example.** The shop's test calls `receipt` in `libtill.so`, which calls `price_total` in `libprice.so`. Both calls go
through a stub. The person sees `test_shop.c` reach `receipt` in `till.c`, and `till.c` reach `price_total` in `price.c`.
If the shop's CI installs `gcc-multilib`, the C library changes and its symbols are not there. The second call then has no
function, and the person reads in `recorder_messages` how many calls are like it.

A module's executable is started by `dynamic/runner.py` (families `cmake`, `meson`, `autotools`): the configure runs
in the preparation, the build and the artifact in the execution. A program with a window that CMake or Meson builds is
[installed](../../../adr/2026-12-27-install-a-program-with-a-window-before-it-starts.md) between the two.

## CPU and memory in the container

How containers are sized is decided in
[Size project containers like a CI runner](../../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md):
no container has a fixed memory, each takes what the host gives when it starts, and never less than its tool's
least (`container.granted`).

| Run | Least memory | CPUs | Parallelism |
| --- | --- | --- | --- |
| Step 4 model (`container_runner.py`) | 2 GiB | the run's shape | none: configures and a `make -pnk` dry run |
| Step 5 index (`indexers/clang.py`) | 2 GiB (`MIN_FREE`); 8 GiB for a Dockerfile stage | the run's shape, or the caller's `cpus` where it gives one | `scip-clang --jobs=<cpus>`, `make -j<cpus>` under Bear |
| Step 7 tests (`dynamic/clang.py`) | 6 GiB (`MEMORY`) | the run's shape | `CMAKE_BUILD_PARALLEL_LEVEL` for the CMake build, `-j "$DAODAN_CPUS"` for the Meson and Autotools ones, no `-j` for Make; Callgrind runs threads one at a time |
| Step 7 start (`dynamic/runner.py`) | the run's shape | the run's shape | the build command as the pre-map states it |

- **Step 5 counts the step's allowance.** `JOBS` is the container's share of the machine, never the machine's processor
  count (`clang_run.py`). The same number is the container's CPU limit.
- **Step 7 tests receive the shape.** The observer's script is pinned to the CPUs of the run with `taskset` and receives
  their number as `DAODAN_CPUS`. `cmake --build` reads it from `CMAKE_BUILD_PARALLEL_LEVEL`. `meson compile` and the
  Autotools `make all` run with `-j "$DAODAN_CPUS"`. A Make folder's `make all` and its test command run as written.
- **Step 7 starts receive it too.** `runner.shape` reads `container.shape` (four CPUs and 16 GiB, or as many CPUs as the
  free memory carries at 2.5 GiB each) or the memory the person set. The execution pins itself to those CPUs with
  `taskset` and exports their number as `DAODAN_CPUS`. The builds take it as those of the tests do.
- No specialist of this family has a `VERSION_RULES` row (`preparation/cmake.py`, `meson.py`, `autotools.py`). The
  register and its upkeep are in
  [Version rules: how they are maintained](../../../upstream-gaps.md#version-rules-how-they-are-maintained).
- The system-library scan takes no shape: `ldd` and `apt-get` start no workers.

How a process killed for memory reaches the person:

| Where | What the person reads |
| --- | --- |
| Step 5, before the stage | the analyzer is `failed`: the memory free and the 2 GiB `scip-clang` starts with, with the remedy to close programs |
| Step 5, in the stage | the unit is `failed` with the step's exit code and output; a stage whose log says it ran out of memory stops the heavier analyzers ([ADR](../../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)) |
| Step 7 tests | `tests_killed`: the command, the seconds it ran and the container's memory limit; a killed process writes no trace |
| Step 7 start | `memory_limit_reached`: the step, the limit and, where the machine shows more CPUs than the step had, both numbers |
| System libraries | an `apt-get` killed for memory is `libraries@ubuntu`; a scan killed for memory installs less, and `app_not_started` names the library the start lacked |

The run of step 5 records the container's memory peak (`peak_mb`, from the cgroup's `memory.peak`).

## Shared gaps

Gap kinds are defined in [gap kinds](../../gap-kinds.md).

| Gap | Cause |
| --- | --- |
| `model_failed` | a configure failed: no model for that folder |
| `model_partial` | part of the model is unknown (see each card) |
| `restore_failed` | a Conan or vcpkg install failed |
| `no_tests` | the build registers no test, or declares no test goal |
| `runner_not_observed` | a native unit no observed build covers |
| `tests_not_started` | the configure or the build failed before any test |
| `tests_failed`, `tests_timeout`, `tests_killed` | the outcome of a run under Callgrind |
| `recorder_timeouts` | tests CTest stopped for time under Callgrind, which passed alone at normal speed |
| `not_observed` | a Make run ended well and recorded no call in its folder |
| `recorder_failed`, `recorder_messages` | Valgrind did not run, the traces or a program's line table were not read, a trace was cut short, or a call stops in a linkage table or in code made as the program runs |
| `approval_required`, `host_denied` | a host outside the registries that nobody allowed, or that the person refused |

## Code

- [`daodan/core/premap/cmake.py`](../../../../daodan/core/premap/cmake.py),
  [`meson.py`](../../../../daodan/core/premap/meson.py),
  [`autotools.py`](../../../../daodan/core/premap/autotools.py),
  [`vcpkg.py`](../../../../daodan/core/premap/vcpkg.py): the models of step 4.
- [`daodan/core/preparation/cmake.py`](../../../../daodan/core/preparation/cmake.py),
  [`meson.py`](../../../../daodan/core/preparation/meson.py),
  [`autotools.py`](../../../../daodan/core/preparation/autotools.py): pins, restores and configures of step 7.
- [`daodan/core/preparation/libraries.py`](../../../../daodan/core/preparation/libraries.py): the system-library
  table and its install lines.
- [`daodan/core/indexers/clang.py`](../../../../daodan/core/indexers/clang.py),
  [`clang_run.py`](../../../../daodan/core/indexers/clang_run.py): the index of step 5.
- [`daodan/core/dynamic/clang.py`](../../../../daodan/core/dynamic/clang.py),
  [`callgrind.py`](../../../../daodan/core/dynamic/callgrind.py),
  [`callgrind_run.py`](../../../../daodan/core/dynamic/callgrind_run.py),
  [`callgrind_sites.py`](../../../../daodan/core/dynamic/callgrind_sites.py): the observer of step 7.
- Tests: [`tests/test_codebase_map_indexers_clang.py`](../../../../tests/test_codebase_map_indexers_clang.py),
  [`tests/test_codebase_map_dynamic_clang.py`](../../../../tests/test_codebase_map_dynamic_clang.py),
  [`tests/test_preparation_libraries.py`](../../../../tests/test_preparation_libraries.py),
  [`tests/test_real_compiled_build_tools.py`](../../../../tests/test_real_compiled_build_tools.py).
