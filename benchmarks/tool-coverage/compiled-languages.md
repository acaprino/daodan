# Compiled languages on real projects

## Question

On public projects, do Go, Cargo, CMake, Meson, Autotools, Bazel, vcpkg and Conan give Daodan their model, and does
step 7 build, test and record calls with them in the container?

## Component

- Models: `daodan/core/premap/go.py`, `cargo.py`, `cmake.py`, `meson.py`, `autotools.py`, `bazel.py`, `vcpkg.py`.
- Preparation: `daodan/core/preparation/` (`go.py`, `rust.py`, `cmake.py`, `meson.py`, `autotools.py`, `bazel.py`).
- Runs and recorders: `daodan/core/dynamic/go.py`, `rust.py`, `clang.py`, `callgrind.py`, `callgrind_sites.py`.
- Cards: [C and C++ family](../../docs/reference/build-tools/families/c-cpp.md),
  [Go](../../docs/reference/build-tools/go.md), [Cargo](../../docs/reference/build-tools/cargo.md).

Decisions: [Meet a project's minimum with the latest release and the tool's own switch](../../docs/adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md),
[Configure Meson without downloading wraps](../../docs/adr/2026-12-11-configure-meson-without-downloading-wraps.md),
[Restore Conan and vcpkg dependencies only for CMake consumers](../../docs/adr/2026-12-11-restore-conan-and-vcpkg-dependencies-only-for-cmake-consumers.md),
[Restore dependencies in the preparation](../../docs/adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md).

## Method

Tests of [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py), on Modal with
Daodan's engine, on public repositories at pinned commits. [replay-and-scope.md](replay-and-scope.md) has the
commands that replay the folder.

## Decision rule

A row passes when the tool returns its model in the container, Daodan names the unit at its manifest, and the run
ends with what the case checks: a test result, an executable that runs, or recorded call sites. A failure the
project causes must be a gap with its cause.

## Result

| Tool | Project | Result | Provenance |
| --- | --- | --- | --- |
| Go | `google/uuid` | The model gives the module at `go.mod`; `go test -vet=off ./...` passes its package. | [`compiled-real.json`](results/compiled-real.json), Modal `ap-pmNxCNB8dCiPJow5zsZd8T` |
| Cargo | `BurntSushi/byteorder` | With no lockfile `--locked` fails; `cargo metadata --no-deps` gives the model. 802 tests pass. | the same |
| CMake and Ninja | `xiph/ogg` | File API model, configure and build succeed; the executables `test_bitwise` and `test_framing` pass. The project registers no test in CTest. | the same |
| CMake, executables and CTest | `madler/zlib` | `ctest --show-only=json-v1` gives 2 tests: 6 command nodes and 4 starts. Step 7 configures in the preparation, builds and starts `example`, which exits with 0. | [`cmake-executables.json`](results/cmake-executables.json), Modal `ap-7d1XqWSVi2urZnJa7fGWeo` |
| Meson | `xiph/opus` | The model gives 14 tests and 30 command nodes, with `package_version` from the official archive. Step 7 runs one test under Valgrind and records 27 C call sites. | [`lotto3-compiled.json`](results/lotto3-compiled.json), Modal `ap-uMI2DzlVczU1RN2GCpeInI` |
| Autotools | `xiph/ogg` | The model gives the unit `libogg` and the goals `all`, `check`, `clean`, `install`. Step 7 runs `make check` under Callgrind and records 498 C call sites. | the same |
| Bazel | `google/googletest` | The module graph has 27 Bzlmod nodes; the query gives 44 tests. Step 7 runs `//googletest/test:gtest_unittest` under Valgrind and records 3,207 C++ call sites. | the same; [`bazel-real.json`](results/bazel-real.json), Modal `ap-CTAIIMdPj43fZGMUBdmcnx` |
| vcpkg | `MicrosoftDocs/vcpkg-docs`, CMake example | Daodan restores `fmt`, `cxxopts` and `range-v3`, models the target `fibo` and builds it; it prints `fib(10) = 55`. | [`package-native.json`](results/package-native.json), Modal `ap-XYWMjLAkugDi8nFtlHmT63` |
| Conan | `conan-io/examples2`, CMake example | Daodan restores zlib 1.3.1 and uses the toolchain Conan generates; `compressor` compresses 207 bytes to 149. | the same |
| vcpkg and Conan, graph and step 7 | the same two | vcpkg: the project depends on cxxopts 3.3.1#1, fmt 12.2.1 and range-v3 0.12.0#5 (5 packages). Conan: on zlib 1.3.1. Step 7 restores for Debug, configures, builds and starts `fibo` and `compressor`, which exit with 0. | [`cpp-packages.json`](results/cpp-packages.json), Modal `ap-ndQZ0aW3gctIQ79WfWo2oF` |

The results files record no date. `compiled-real.json` records a failed run (`returncode` 1): its Bazel test row
fails on a cache folder, and the Bazel row above is from the other two files.

## Limits

- The vcpkg example pins the project's commit and resolves the packages from the registry at the time of the run.
- [`compiled-real-a.json`](results/compiled-real-a.json), [`compiled-real-b.json`](results/compiled-real-b.json) and
  [`compiled-real-remedied.json`](results/compiled-real-remedied.json) hold earlier measures of the same cases; the
  rows above do not use them.
