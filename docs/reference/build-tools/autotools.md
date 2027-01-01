# GNU Autotools

GNU Autotools (Autoconf, Automake, Libtool) is the build suite of C and C++ projects that ship a `configure.ac` and
`Makefile.am` files: it generates a `configure` script that writes the Makefiles.
Family: [C and C++](families/c-cpp.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | orphan template checks, container model, command nodes, step 5 index, step 7 tests and starts; no restore |
| Official site | [gnu.org/software/automake](https://www.gnu.org/software/automake/) |
| Pinned version | none of its own: `autoconf`, `automake`, `libtool` and `make` are those of the image `buildpack-deps:noble`, pinned by digest (`IMAGE` in `daodan/core/container_runner.py`; `NEED = None` in `daodan/core/preparation/autotools.py`). Bear `3.1.3` as the family |
| Trigger files | `configure.ac` or `configure.in`; `Makefile.am` in the folders below |
| `build-tools.json` gate | none: both sources run on every project |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host (`premap/autotools.py`, source `autotools`, rank `reader`) | checks whether each `Makefile.am` has an enclosing `configure.ac` or `configure.in` | `not_executed` for orphan templates |
| 4 `find_modules` | container (source `autotools-model`, rank `model`) | traces `AC_INIT` and `AC_CONFIG_SUBDIRS`, generates and runs `configure` in a build folder of its own, reads Make's database and expanded Automake variables | `autotools-project` units (name, `subdirs`, `sources`), `command_files` (the goals `all`, `check`, `install`, `clean` the Makefile declares, as `make <goal>`), `builds`, `starts` (each `bin_PROGRAMS` entry, in its folder of the build tree), `tests` (`make check`) |
| 5 `link_calls` | container | as the [family](families/c-cpp.md#the-compilation-database-is-the-common-product): `autoreconf`, out-of-tree `configure`, `make` under Bear | `compile_commands.json`, then the SCIP index |
| 7 `run_and_observe` | container (`dynamic/clang.py`) | configures with `-g -O0`, builds `all`, then runs `make check` under Callgrind, the shell of each recipe line traced | call sites of observer `dynamic-callgrind-clang` |
| 7 `run_and_observe` | container (`dynamic/runner.py`, `preparation/autotools.py`) | starts a `bin_PROGRAMS` program: `autoreconf` and `configure` in the preparation, `make` and the program in the execution | the outcome of the start |

A `configure.ac` below another one makes no unit: the outer configure configures it (`AC_CONFIG_SUBDIRS`). The
snapshot leaves out a linked `configure.ac`, so the file is looked for on disk, in a folder the snapshot holds, as the
preparation looks for it, and never read: a link counts as the file. The container's copy keeps a link inside the
project and leaves out one outside it (`link_outside`). A `Makefile.am` or `Makefile.in` of an Autotools build belongs to this source, not to [GNU Make](make.md).

## Commands Daodan runs

Step 4, in each top folder (`PROBE_SCRIPT`):

```sh
autoconf --trace='AC_INIT:$1|$2'
autoconf --trace='AC_CONFIG_SUBDIRS:$1'
autoreconf -fi && b=$(mktemp -d) && src="$PWD" && (cd "$b" && "$src/configure") \
  && make -C "$b" -pnk | grep -E "^(all|check|install|clean)[[:space:]]*:"
```

For each folder with a `Makefile.am`, GNU Make expands `SOURCES` and `DIST_SOURCES`, then `bin_PROGRAMS`, from
its configured Makefile with a dry-run goal each. The model keeps the source paths present in the snapshot. A
program starts from the same folder of the build tree.

Step 5 (`clang_run.py`, `autotools`; the last line runs once more with `bear --append` when it ends with an error):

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
  && make -j "$DAODAN_CPUS" -C <b> all && <valgrind> make -C <b> check
```

Step 7, start of a program:

```sh
autoreconf -fi && mkdir -p <b> && ( cd <b> && /work/<root>/configure CFLAGS='-g -O0' CXXFLAGS='-g -O0' )   # preparation
make -j "$DAODAN_CPUS" -C <b> all                                                                         # execution
<b>/<program>
```

## Progress

[`events`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), not returned yet.

Only for `make check` of an Automake project: the parallel test harness writes one
[`.trs` file](https://www.gnu.org/software/automake/manual/html_node/Log-files-generation-and-test-results-recording.html)
as each test script ends, with no total. `autoreconf`, `configure` and `make` say nothing to a program.

## Code

- [`daodan/core/premap/autotools.py`](../../../daodan/core/premap/autotools.py): the orphan check (`run`) and the container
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

1. The fast scan reports `model_not_run`. The unit and its source list wait for the container. A failed
   default configure or Make probe leaves a `model_failed` gap.
2. Missing `AC_INIT` output or a Makefile that fails to report its source lists leaves a `model_partial` gap.
   The distribution list can include conditional sources. Step 5 uses the compilation database for the files
   actually compiled.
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
