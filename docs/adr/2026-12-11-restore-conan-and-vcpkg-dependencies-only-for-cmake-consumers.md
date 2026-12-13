# Restore Conan and vcpkg dependencies only for CMake consumers, with Conan's in Release

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

A CMake project that declares vcpkg or Conan cannot configure until the declared libraries are installed: its
`find_package` calls fail. ConanCenter (`center2.conan.io`, a canonical host) serves Release binaries. A Debug
dependency is built from sources, which `--build=missing` fetches from hosts such as GitHub that need approval.
vcpkg installs `.pc` files that Meson could find through `PKG_CONFIG_PATH`.

## Decision

- **Scope.** A top CMake folder that declares vcpkg (`vcpkg.json`) or Conan (`conanfile.txt`, `conanfile.py`) gets
  that manager's install in the preparation. The install writes an initial cache, `init.cmake`, naming its toolchain
  file, and every configure of the folder reads it. This holds for the pre-map, the index and the dynamic step
  (`premap/cmake.py` `MANAGERS`, `VCPKG`, `conan()`; `preparation/cmake.managed_restores`).
- **Precedence.** When a folder declares both, the manager that a preset's `CMAKE_TOOLCHAIN_FILE` names wins. Without
  such a preset vcpkg wins, with a `choice` gap.
- **Conan.** The default install's dependencies are always `build_type=Release`, with `--build=missing` and
  `conan.lock` honoured. The project itself has the consumer's type (`&:build_type`): Release for the pre-map and the
  index, Debug for the dynamic step. The project's profiles in `profiles/` are extra installs, at the pre-map only,
  each at the build type its profile states (`premap/cmake.py` `CONAN_PROFILE`).
- **vcpkg.** The triplet is fixed at `x64-linux`. The install goes under `/daodan/state/prep/<key>`, with
  `VCPKG_MANIFEST_INSTALL=OFF`.
- Nothing is written into the checkout (Conan: `tools.cmake.cmaketoolchain:user_presets=""`).
- An install that fails is a `restore_failed` gap, and the configures run without it.
- Without CMake there is no restore. A `vcpkg.json` alone gives only the `packages` of its manifest.

## Alternatives considered

- Debug dependencies for the dynamic step: rejected. ConanCenter has no Debug binaries, and building them fetches
  sources from hosts that ask for approval.
- vcpkg for Meson through pkg-config: evaluated and not adopted. It enters only when a Meson project with
  `vcpkg.json` is measured on more than one project ("no overfitting").

## Consequences

- The dynamic step builds a Debug project on Release libraries. CMakeDeps writes the dependencies' files for the
  consumer's type.
- The index and the dynamic step do not use the project's Conan profiles.
- vcpkg's setup and its ports reach GitHub hosts, which ask for approval ([Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)).

## Evidence

- [Conan](../reference/build-tools/conan.md), [vcpkg](../reference/build-tools/vcpkg.md)
- [Compiled languages on real projects](../../benchmarks/tool-coverage/compiled-languages.md) and
  [`results/cpp-packages.json`](../../benchmarks/tool-coverage/results/cpp-packages.json)
- [`tests/test_codebase_map_premap_cmake.py`](../../tests/test_codebase_map_premap_cmake.py),
  [`tests/test_codebase_map_premap_vcpkg.py`](../../tests/test_codebase_map_premap_vcpkg.py),
  [`tests/test_codebase_map_dynamic_clang.py`](../../tests/test_codebase_map_dynamic_clang.py)

## Related

- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
