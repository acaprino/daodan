# Use the project's CMake requirement or the latest stable release

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

**Example.** The shop builds a native library with CMake and has no version requirement. Daodan provisions the
latest stable CMake before configuration. The user can see the selected release in the preparation log.

## Decision

Use the shared installer for an unconstrained CMake configuration during module discovery, indexing and
execution. Keep the File API query and `ctest --show-only=json-v1` for discovery. A declared minimum (the File API's
`minimumCMakeVersion`, recorded as a toolchain by `daodan/core/premap/cmake.py`) is a constraint. The indexer can use
its existing CMake if it meets that minimum. A higher minimum goes to mise.

## Alternatives considered

A fixed version for all builds can miss newer features and policies. Selecting a tool per project keeps the
project's requirement visible.

## Consequences

A new major release can reject syntax a project still uses. Keep the configure diagnostic and leave the
project's build files untouched.

## Evidence

- [Native indexer tests](../../tests/test_codebase_map_indexers_clang.py)
- [Observed builds](../../tests/test_codebase_map_dynamic_clang.py)

## Related

- [Project toolchain selection](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
