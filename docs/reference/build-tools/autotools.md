# GNU Autotools

GNU Autotools (Autoconf, Automake, Libtool) is the build suite of C and C++ projects that ship a `configure.ac` and
`Makefile.am` files: it generates a `configure` script that writes the Makefiles.
Family: [C and C++](families/c-cpp.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, container model, command nodes, step 6 index, step 7 tests and starts; no restore |
| Official site | [gnu.org/software/automake](https://www.gnu.org/software/automake/) |
| Pinned version | none of its own: `autoconf`, `automake`, `libtool` and `make` are those of the image `buildpack-deps:noble`, pinned by digest (`IMAGE` in `daodan/core/container_runner.py`; `NEED = None` in `daodan/core/preparation/autotools.py`). Bear `3.1.3` as the family |
| Trigger files | `configure.ac` or `configure.in`; `Makefile.am` in the folders below |
| `build-tools.json` gate | none: both sources run on every project |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host (`premap/autotools.py`, source `autotools`, rank `reader`) | reads the outermost `configure.ac` of a folder (its `AC_INIT` name) and the `_SOURCES` variables of the `Makefile.am` files below it; runs nothing | `units` (`autotools-project`, with `sources`) |
| 4 `find_modules` | container (source `autotools-model`, rank `model`) | traces `AC_INIT` and `AC_CONFIG_SUBDIRS`, generates and runs `configure` in a build folder of its own, reads Make's database | `units` (name, `subdirs`), `command_files` (the goals `all`, `check`, `install`, `clean` the Makefile declares, as `make <goal>`), `builds`, `starts` (each `bin_PROGRAMS` entry), `tests` (`make check`) |
| 6 `link_calls` | container | as the [family](families/c-cpp.md#the-compilation-database-is-the-common-product): `autoreconf`, out-of-tree `configure`, `make` under Bear | `compile_commands.json`, then the SCIP index |
| 7 `run_and_observe` | container (`dynamic/clang.py`) | configures with `-g -O0`, builds `all`, then runs `make check` under Callgrind, the shell of each recipe line traced | call sites of observer `dynamic-callgrind-clang` |
| 7 `run_and_observe` | container (`dynamic/runner.py`, `preparation/autotools.py`) | starts a `bin_PROGRAMS` program: `autoreconf` and `configure` in the preparation, `make` and the program in the execution | the outcome of the start |

A `configure.ac` below another one makes no unit: the outer configure configures it (`AC_CONFIG_SUBDIRS`). The
snapshot does not hold `configure.ac`, so it is read from disk, in a folder the snapshot holds, after the check
against symbolic links (`origins.disk_text`, `confinement.reject_link_chain`). A `Makefile.am` or `Makefile.in` of an
Autotools build belongs to this source, not to [GNU Make](make.md).

## Commands Daodan runs

Step 4, in each top folder (`PROBE_SCRIPT`):

```sh
autoconf --trace='AC_INIT:$1|$2'
autoconf --trace='AC_CONFIG_SUBDIRS:$1'
autoreconf -fi && b=$(mktemp -d) && src="$PWD" && (cd "$b" && "$src/configure") \
  && make -C "$b" -pnk | grep -E "^(all|check|install|clean|bin_PROGRAMS)[[:space:]]*[:=]"
```

Step 6 (`clang_run.py`, `autotools`; the last line runs once more with `bear --append` when it ends with an error):

```sh
dpkg -i /daodan/state/clang/bear/*.deb
autoreconf -fi                      # in /work/<root>
/work/<root>/configure              # in <build>
bear --output <build>/compile_commands.json -- make -k -j<JOBS>
```

Step 7, tests (`<b>` is `/daodan/state/build/autotools-<key>`; `<valgrind>` is the family's Callgrind command with
`--trace-children-skip=/usr/*,/daodan/state/tools/*`; the whole line under `timeout -k 30 3600`):

```sh
autoreconf -fi && mkdir -p <b> && ( cd <b> && /work/<root>/configure CFLAGS="-g -O0" CXXFLAGS="-g -O0" ) \
  && make -C <b> -j "$(nproc)" all && <valgrind> make -C <b> check
```

Step 7, start of a program:

```sh
autoreconf -fi && mkdir -p <b> && ( cd <b> && /work/<root>/configure CFLAGS='-g -O0' CXXFLAGS='-g -O0' )   # preparation
make -C <b> -j2 all                                                                                       # execution
<b>/<program>
```

## Code

- [`daodan/core/premap/autotools.py`](../../../daodan/core/premap/autotools.py): the reader (`run`) and the container
  model (`MODEL`).
- [`daodan/core/premap/make.py`](../../../daodan/core/premap/make.py): leaves the `Makefile.am` and `Makefile.in` of
  an Autotools build to this source.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) (`TOOLS["autotools-model"]`).
- [`daodan/core/preparation/autotools.py`](../../../daodan/core/preparation/autotools.py): the configure of a start.
- [`daodan/core/indexers/clang.py`](../../../daodan/core/indexers/clang.py) (`BUILDS`) and
  [`clang_run.py`](../../../daodan/core/indexers/clang_run.py) (`autotools`).
- [`daodan/core/dynamic/clang.py`](../../../daodan/core/dynamic/clang.py): `make check` under Callgrind
  (`SHELL_OPTIONS`, `MADE`).

## Limits and known gaps

1. `configure` runs with its defaults. Where it fails (a missing system library, an option the project needs), step 4
   states `model_failed` and the reader's unit stays; step 6 makes the unit `failed` with the step's output; step 7
   states `tests_not_started` with the step that failed.
2. The reader lists every file a `_SOURCES` variable names, conditional ones included: which of them a build compiles
   is known only from the compilation database.
3. Only `bin_PROGRAMS` entries are starts.
4. The outcome of `make check` is its exit code: no count of tests passed and failed. A non-zero code is
   `tests_failed`.
5. A program `make check` starts through an interpreter under `/usr` is not traced.

## Tests

- [`tests/test_codebase_map_premap_autotools.py`](../../../tests/test_codebase_map_premap_autotools.py)
- [`tests/test_codebase_map_indexers_clang.py`](../../../tests/test_codebase_map_indexers_clang.py)
- [`tests/test_codebase_map_dynamic_clang.py`](../../../tests/test_codebase_map_dynamic_clang.py)
- [`tests/test_real_compiled_build_tools.py`](../../../tests/test_real_compiled_build_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/compiled-languages.md)
  ([`lotto3-compiled.json`](../../../benchmarks/tool-coverage/results/lotto3-compiled.json)).
