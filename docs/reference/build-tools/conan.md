# Conan

Conan is a C and C++ package manager driven by recipes and profiles (`conanfile.txt`, `conanfile.py`, `conan.lock`).
Family: [C and C++](families/c-cpp.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | manifest read (through Renovate), restore for a CMake consumer in steps 4, 6 and 7, package graph; no command nodes |
| Official site | [conan.io](https://conan.io/) |
| Pinned version | `2.34.0`, installed from PyPI with uv into `/daodan/state/tools/conan` (`CONAN_NEED` in `daodan/core/preparation/cmake.py`) |
| Trigger files | `conanfile.txt`, `conanfile.py`; beside them `conan.lock` and the profiles of a `profiles` folder (a file with a `[settings]` section) |
| `build-tools.json` gate | none |

Conan restores only beside a `CMakeLists.txt`, and its dependencies are always Release:
[Restore Conan and vcpkg dependencies only for CMake consumers, with Conan's in Release](../../adr/2026-12-11-restore-conan-and-vcpkg-dependencies-only-for-cmake-consumers.md).

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | container (Renovate `44.239.1`, manager `conan`) | reads the requirements of the conanfile | `packages` of ecosystem `conan` |
| 4 `find_modules` | container, preparation of [CMake](cmake.md)'s model | installs the dependencies of each top CMake folder that declares Conan, then asks Conan for its graph; one more install and configure per profile | `init.cmake` naming `conan_toolchain.cmake`; `package_graphs` (the project, each package, `context` `build` for a tool requirement); `config.conan_profiles` on the targets |
| 6 `link_calls` | container, preparation of the index | the default install (Release consumer) before the configure | resolved headers for `scip-clang` |
| 7 `run_and_observe` | container, preparation of the tests and of a start | the install with a Debug consumer on Release dependencies before the Debug configure | dependencies ready for CTest and for the started program |

The initial cache and how every configure reads it are in the [family](families/c-cpp.md#dependencies).

## Commands Daodan runs

Setup (`CONAN_NEED`; the run's environment sets `CONAN_HOME=/daodan/state/conan-home`):

```sh
uv venv -q --python python3 /daodan/state/tools/conan \
  && uv pip install -q --python /daodan/state/tools/conan conan==2.34.0 \
  && ln -sf /daodan/state/tools/conan/bin/conan /daodan/state/tools/bin/conan
```

Default install (`premap/cmake.py`, `conan`; `$1` is the folder's key):

```sh
conan profile detect --force \
  && conan install . $([ -f conan.lock ] && echo --lockfile=conan.lock) \
     --output-folder="/daodan/state/prep/$1/conan" --build=missing -s build_type=Release \
     -c tools.cmake.cmaketoolchain:user_presets=""
```

In step 7 the same line carries `-s "&:build_type=Debug"` (`&` is Conan's pattern for the consumer), and
`init.cmake` sets `CMAKE_BUILD_TYPE` to `Debug`.

Graph, after the install of step 4 (`GRAPHS["conan"]`):

```sh
conan graph info . $([ -f conan.lock ] && echo --lockfile=conan.lock) -s build_type=Release --format=json
```

Per profile, step 4 only (`CONAN_PROFILE`; `$2` is the profile, the build type is the one it states):

```sh
conan profile show -pr:h "$2" -pr:b default --format=json
conan install . $([ -f conan.lock ] && echo --lockfile=conan.lock) -pr:h "$2" -pr:b default \
  --output-folder="/daodan/state/prep/$1/conan" --build=missing -c tools.cmake.cmaketoolchain:user_presets=""
```

## Code

- [`daodan/core/preparation/cmake.py`](../../../daodan/core/preparation/cmake.py): `CONAN_NEED`, `managed_restores`.
- [`daodan/core/premap/cmake.py`](../../../daodan/core/premap/cmake.py): `conan`, `CONAN_PROFILE`, `GRAPHS`,
  `_manager`, `_profiles`, `_conan`.
- [`daodan/core/premap/renovate.py`](../../../daodan/core/premap/renovate.py): the `conan` manager's packages.
- [`daodan/core/source_files.py`](../../../daodan/core/source_files.py) (`BUILD_FOLDERS`): keeps the files without a
  suffix of a `profiles` folder in the inventory.
- [`daodan/core/indexers/clang.py`](../../../daodan/core/indexers/clang.py) (`restores`): the restore steps 6 and 7
  share.

## Limits and known gaps

1. Without a `CMakeLists.txt` beside the conanfile only the `packages` of the manifest are stated.
2. `center2.conan.io` is among the registries the proxy opens without asking
   ([ADR](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)). A
   `--build=missing` that fetches sources from another host fails until the person allows that host.
3. An install that fails is `restore_failed` (with its `profile` where it is a profile's), and the configure runs
   without it.
4. An install whose graph Daodan cannot read keeps the restore and states `model_partial`.
5. Profiles are installed in step 4 only. The INI parser reads `CC` and `CXX` under `[buildenv]` and
   the literal `tools.build:compiler_executables` dictionary under `[conf]` to select compilers before
   installation. A computed dictionary leaves a `model_partial` gap. Conan evaluates the profile in the
   container. Steps 6 and 7 run the default install.
6. `-c tools.cmake.cmaketoolchain:user_presets=""` keeps Conan from writing `CMakeUserPresets.json` into the project.
7. With `vcpkg.json` beside the conanfile, see [CMake](cmake.md#limits-and-known-gaps), item 8.

## Tests

- [`tests/test_codebase_map_premap_cmake.py`](../../../tests/test_codebase_map_premap_cmake.py)
- [`tests/test_codebase_map_premap.py`](../../../tests/test_codebase_map_premap.py)
- [`tests/test_codebase_map_dynamic_app.py`](../../../tests/test_codebase_map_dynamic_app.py)
- [`tests/test_codebase_map_dynamic_clang.py`](../../../tests/test_codebase_map_dynamic_clang.py)
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/compiled-languages.md)
  ([`cpp-packages.json`](../../../benchmarks/tool-coverage/results/cpp-packages.json)).
