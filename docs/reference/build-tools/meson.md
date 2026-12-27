# Meson

Meson is a build system for C and C++ (`meson.build`) that configures a build Ninja then runs.
Family: [C and C++](families/c-cpp.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | container model, command nodes, step 5 index, step 7 tests and starts; no static read, no restore |
| Official site | [mesonbuild.com](https://mesonbuild.com/) |
| Project version | [mise](mise.md) selects Meson and Ninja separately. Each uses the latest stable release without a constraint. |
| Trigger files | `meson.build`; a cross file under the same top folder (`.txt`, `.ini`, `.cross`, `.cfg` with a `[host_machine]` section) |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | container (`premap/meson.py`) | `meson setup` of each top folder, then its introspection; beside it the introspection of `meson.build` without a configure; one more setup per cross file | `units` (`meson-target`: type, sources, include folders, `-D` definitions, links, `cross_files`), `command_files`, `builds`, `starts`, `tests` (runner `meson test`, with `count`) |
| 5 `link_calls` | container | as the [family](families/c-cpp.md#the-compilation-database-is-the-common-product): `meson setup` from the outermost folder that holds a `meson.build` | `compile_commands.json`, then the SCIP index |
| 7 `run_and_observe` | container (`dynamic/clang.py`) | a debug build, then `meson test` with Valgrind as its wrapper; a top folder whose count is zero is skipped | call sites of observer `dynamic-callgrind-clang` |
| 7 `run_and_observe` | container (`dynamic/runner.py`, `preparation/meson.py`) | starts an executable: setup in the preparation, `meson compile` and the artifact in the execution | the outcome of the start |

Each `executable` target is a command node `meson compile -C build <name>` and, unless a test runs it, a start (its
file under `/daodan/state/build/meson-<key>`). Each test is a command node `meson test -C build <name>`.

The setup exit status selects the configured model. If setup fails, a successful plain introspection supplies
partial information. Machine file diagnostics remain visible in either case.

Wraps are never downloaded:
[Configure Meson projects without downloading wraps](../../adr/2026-12-11-configure-meson-without-downloading-wraps.md).

## Programs with a window

An executable starts on the `desktop` surface when the linker's parameters in Meson's introspection hold a library that
makes windows. The libraries, the limits and an example are [CMake's](cmake.md#programs-with-a-window). A setup that fails
gives no parameters, so its programs stay as they were.

## System packages the setup lacks

A setup that fails runs again with the Ubuntu packages Meson did not find, as
[CMake's configure](cmake.md#system-packages-the-configure-lacks) does
([decision](../../adr/2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md)).
After each round Daodan reads the modules that pkg-config's wrapper recorded and the lines `Program msgfmt found: NO`:
Meson writes no log a program can read. It does not look for libraries (`find_library`) or for the modules of a Python
(`find_installation`). A setup that still fails is `model_partial`, with the packages in `installed`: the targets of the
source tree stay.

**Example.** The shop's catalogue is written in Vala with GTK 4. Its `meson.build` asks for `gtk4` and a Vala compiler.
The first setup stops at the compiler. Daodan installs `valac`, then `libgtk-4-dev`, and the third setup passes.

## Commands Daodan runs

Step 4 (`SETUP`, the plain introspection, `CROSS`):

```sh
b=$(mktemp -d) && meson setup --wrap-mode nodownload "$b" >&2 \
  && meson introspect "$b" --targets --projectinfo --tests --buildsystem-files
meson introspect meson.build --targets --projectinfo --tests --buildsystem-files
b=$(mktemp -d) && meson setup --wrap-mode nodownload --cross-file "$1" "$b" >&2 \
  && meson introspect "$b" --targets --projectinfo --tests --buildsystem-files
```

Step 5 (`clang_run.py`, `meson`):

```sh
env NINJA=/daodan/state/tools/bin/ninja \
  /daodan/state/tools/bin/meson setup --wrap-mode nodownload <build>
```

Step 7, tests (`<b>` is `/daodan/state/build/meson-<key>`, `<valgrind>` the family's Callgrind command; the whole
line under `timeout -k 30 3600`):

```sh
meson setup --buildtype=debug --wrap-mode nodownload <b> && meson compile -j "$DAODAN_CPUS" -C <b> \
  && meson test -C <b> --no-rebuild --timeout-multiplier=0 --wrapper='<valgrind>' --print-errorlogs
```

Step 7, start of an executable:

```sh
meson setup --buildtype=debug --wrap-mode nodownload /daodan/state/build/meson-<key>   # preparation
meson compile -j "$DAODAN_CPUS" -C /daodan/state/build/meson-<key>                     # execution
/daodan/state/build/meson-<key>/<artifact>
```

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), returned in step 7 for the build and the
tests.

- **Build.** `meson compile` starts Ninja, whose status line begins with the steps finished and the total, `[%f/%t] `
  unless [`NINJA_STATUS`](https://ninja-build.org/manual.html) says otherwise. The script of the observer and of a start
  reads the last one in the log of the build. The unit is `steps`.
- **Tests.** `meson test` writes a line as each test ends, with its number, how many there are and its seconds
  ([`1/2 m:basic OK 0.01s`](https://mesonbuild.com/Unit-tests.html)). Under the observer it goes in the log of the build,
  so the tests take the place of the steps once these have all ended. The unit is `tests`.
- **Setup.** `meson setup` says nothing to a program.

## Code

- [`daodan/core/premap/meson.py`](../../../daodan/core/premap/meson.py): the model source.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) (`TOOLS["meson"]`): what the step 4
  run carries.
- [`daodan/core/preparation/meson.py`](../../../daodan/core/preparation/meson.py): the pins (`NEED`) and the setup
  of a start (`restores`).
- [`daodan/core/indexers/clang.py`](../../../daodan/core/indexers/clang.py) (`BUILDS`, `meson_top`) and
  [`clang_run.py`](../../../daodan/core/indexers/clang_run.py) (`meson`, `meson_tools`).
- [`daodan/core/dynamic/clang.py`](../../../daodan/core/dynamic/clang.py): `meson test` under Callgrind.

## Limits and known gaps

1. Where `meson setup` fails and the plain introspection answers, the model is the source tree's with a
   `model_partial` gap: dependencies, conditions and links are unknown, and no `tests` entry is stated. Where both
   fail, `model_failed`.
2. A cross configure that fails is `model_failed` with its `cross_file`. Only the compilers of
   `preparation.COMPILERS` are brought onto the path (see the [family](families/c-cpp.md#the-model-in-step-4)).
   Preparation reads the cross file as INI and uses literal `c` and `cpp` values from `[binaries]`, including
   the first word of an array. A computed compiler or an unreadable machine section leaves a `model_partial`
   gap. Meson still receives the cross file and evaluates it in the container.
3. A configured build with no test is a `no_tests` gap.
4. A `meson.build` under the top folder that neither the host configure nor a cross configure read (Meson's
   `--buildsystem-files`: a `subdir()` behind an option that is off) is `model_partial`: its targets are unknown. The
   source tree's introspection has no such list (Meson answers only `--targets` and `--projectinfo` without a
   configure), so where the setup failed the top folder's own `model_partial` stands for it.
5. A `meson-target` whose top folder holds no target with a C or C++ source is `runner_not_observed` in step 7.
6. Command nodes carry no line: the introspection gives the defining file only.

## Tests

- [`tests/test_codebase_map_premap_meson.py`](../../../tests/test_codebase_map_premap_meson.py)
- [`tests/test_codebase_map_indexers_clang.py`](../../../tests/test_codebase_map_indexers_clang.py)
- [`tests/test_codebase_map_dynamic_clang.py`](../../../tests/test_codebase_map_dynamic_clang.py)
- [`tests/test_tool_progress.py`](../../../tests/test_tool_progress.py)
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/compiled-languages.md)
  ([`lotto3-compiled.json`](../../../benchmarks/tool-coverage/results/lotto3-compiled.json)).
