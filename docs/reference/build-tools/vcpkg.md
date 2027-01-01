# vcpkg

vcpkg is Microsoft's C and C++ package manager: a manifest (`vcpkg.json`) declares the ports a project needs.
Family: [C and C++](families/c-cpp.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read of the manifest, restore for a CMake consumer in steps 4, 5 and 7, installed package graph; no command nodes |
| Official site | [vcpkg.io](https://vcpkg.io/) |
| Project version | The declared vcpkg-tool release or the latest stable release. The manifest controls the dependency baseline. |
| Trigger files | `vcpkg.json` anywhere for the read; beside a top `CMakeLists.txt` for the restore |
| `build-tools.json` gate | none: the reader runs on every project |

vcpkg restores only beside a `CMakeLists.txt`:
[Restore Conan and vcpkg dependencies only for CMake consumers](../../adr/2026-12-11-restore-conan-and-vcpkg-dependencies-only-for-cmake-consumers.md).

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host (`premap/vcpkg.py`, rank `reader`) | reads `vcpkg.json` as JSON: each `dependencies` entry with the version the manifest writes (its `overrides` entry, else its `version>=`) | `packages` of ecosystem `vcpkg` |
| 4 `find_modules` | container, preparation of [CMake](cmake.md)'s model | installs the ports in manifest mode, then prints the installed tree | `init.cmake`; `package_graphs` (the project to its direct ports, each port to its dependencies, versions as `version#port-version`) |
| 5 `link_calls` | container, preparation of the index | the same install before the configure | resolved headers for `scip-clang` |
| 7 `run_and_observe` | container, preparation of the tests and of a start | the same install before the Debug configure | dependencies ready for CTest and for the started program |

Renovate, which reads the other manifests, has no vcpkg manager: the reader is Daodan's (`premap/vcpkg.py`). The
initial cache and how every configure reads it are in the [family](families/c-cpp.md#dependencies).

## Commands Daodan runs

The installer runs in Kiri with `VCPKG_ROOT=/daodan/state/tools/vcpkg`, `VCPKG_DISABLE_METRICS=1`
and `VCPKG_BINARY_SOURCES=clear`. It reads the requested release of `microsoft/vcpkg-tool` from
GitHub, or the latest stable release if unspecified. It verifies the SHA-256 digest of `vcpkg-glibc`
before making the file executable. A draft, preview or missing digest stops preparation.

Git sorts the dated release tags of `microsoft/vcpkg`. The installer checks out the newest of those
tags and then takes only the `versions` directory from `origin/HEAD`.

The checkout's ports and scripts are those of the registry's release: a manifest without `builtin-baseline` builds
them (vcpkg reads the checkout's `ports`). Its `versions` folder is the newest, and only grows: vcpkg reads the port
versions of a manifest's `builtin-baseline` from it, and the baseline itself from the clone's history, so a baseline
newer than the release still resolves.

Install, steps 4, 5 and 7 (`premap/cmake.py`, `VCPKG`; `$1` is the folder's key):

```sh
vcpkg install --x-manifest-root=. --x-install-root="/daodan/state/prep/$1/vcpkg_installed" --triplet=x64-linux
```

The `init.cmake` it writes sets `CMAKE_TOOLCHAIN_FILE` to `$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake`,
`VCPKG_MANIFEST_INSTALL` to `OFF`, `VCPKG_TARGET_TRIPLET` to `x64-linux` and `VCPKG_INSTALLED_DIR` to the install
folder.

Installed graph, after the install of step 4 (`GRAPHS["vcpkg"]`):

```sh
vcpkg list --x-json --x-manifest-root=. --x-install-root=<install folder>
vcpkg x-package-info --x-installed --x-json --x-manifest-root=. --x-install-root=<install folder> <port:triplet>...
```

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

`Installing 3/20 …` is a message for people, translated with the rest of the output.
[`vcpkg install`](https://learn.microsoft.com/en-us/vcpkg/commands/install) has no option that writes its progress for a
program.

## Code

- [`daodan/core/premap/vcpkg.py`](../../../daodan/core/premap/vcpkg.py): the manifest reader.
- [`daodan/core/premap/cmake.py`](../../../daodan/core/premap/cmake.py): `VCPKG`, `GRAPHS`, `_manager`, `_vcpkg`.
- [Native installer](../../../daodan/core/preparation/native_tools.py) and [CMake restores](../../../daodan/core/preparation/cmake.py).
- [`daodan/core/indexers/clang.py`](../../../daodan/core/indexers/clang.py) (`restores`): the restore steps 5 and 7
  share.

## Limits and known gaps

1. A `vcpkg.json` without a `CMakeLists.txt` beside it gives only the `packages` of the manifest. The triplet is
   always `x64-linux`.
2. A manifest that is not a JSON object is `model_failed`.
3. The setup needs GitHub's hosts, which are not among the registries the proxy opens without asking
   ([ADR](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)); a port may
   need the hosts of its own sources as well.
4. An install that fails is `restore_failed`, and the configure runs without it.
5. An install whose tree Daodan cannot read keeps the restore and states `model_partial`.
6. The versions of `packages` are those the manifest writes. The versions vcpkg resolves from the baseline are only
   in the installed graph.
7. With a conanfile beside `vcpkg.json`, see [CMake](cmake.md#limits-and-known-gaps), item 8.
8. A port of a `builtin-baseline` newer than the release builds with the release's `scripts`; the registry's pin
   moves with the tool's.

## Tests

- [`tests/test_codebase_map_premap_vcpkg.py`](../../../tests/test_codebase_map_premap_vcpkg.py)
- [`tests/test_codebase_map_premap_cmake.py`](../../../tests/test_codebase_map_premap_cmake.py)
- [`tests/test_codebase_map_dynamic_clang.py`](../../../tests/test_codebase_map_dynamic_clang.py)
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/compiled-languages.md)
  ([`cpp-packages.json`](../../../benchmarks/tool-coverage/results/cpp-packages.json)).
