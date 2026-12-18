# Model CMake builds with a recent CMake, and configure them for the index and the run with Ubuntu 24.04's

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The pre-map reads a CMake project from CMake's own model, the File API (`codemodel-v2`, `cache-v2`), after a
configure. The codemodel of CMake 4.4 also lists interface libraries (`premap/cmake.py`, `COMMAND_NODES`). The index
(`compile_commands.json` for scip-clang) and the dynamic step (a Debug build, CTest under Callgrind, a started
executable) configure and build the project. They run on the base image `buildpack-deps:noble`, which is Ubuntu 24.04.

## Decision

- The pre-map's model uses CMake 4.4.5 with Ninja 1.13.2, both checked by sha256 (`premap/cmake.py` `VERSION`,
  `DOWNLOAD`). It configures each top folder with a File API query, then reads the replies and
  `ctest --show-only=json-v1`.
- The configures of the index and of the dynamic step use CMake 3.28.3, the version Ubuntu 24.04 ships, from
  Kitware's release checked by sha256 (`preparation/cmake.py` `VERSION`, `CMAKE`; `indexers/clang.py` `CMAKE`;
  `dynamic/clang.py`).
- A project may state a `cmake_minimum_required` above 3.28.3. mise then installs the newest such minimum, which
  comes first on the path (`indexers/clang.wanted_cmake`, `newest_above`; mise as in [Install the most specific version of each declared toolchain, with mise, in the container](2026-12-12-install-the-most-specific-declared-toolchain-version-with-mise.md)).

## Alternatives considered

None recorded.

## Consequences

- Two CMake pins to keep. One project is read by one CMake and built by another.
- A minimum above 3.28.3 is met by mise at that exact version. A minimum that mise cannot install is a gap.

## Evidence

- [CMake](../reference/build-tools/cmake.md)
- [Compiled languages on real projects](../../benchmarks/tool-coverage/compiled-languages.md)
- [`tests/test_codebase_map_premap_cmake.py`](../../tests/test_codebase_map_premap_cmake.py),
  [`tests/test_codebase_map_dynamic_clang.py`](../../tests/test_codebase_map_dynamic_clang.py)

## Related

- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Install the most specific version of each declared toolchain, with mise, in the container](2026-12-12-install-the-most-specific-declared-toolchain-version-with-mise.md)
- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
