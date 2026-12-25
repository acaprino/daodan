# GNU Make

GNU Make builds the targets a `Makefile` declares, each from its prerequisites and a shell recipe. Family:
[Task runners](families/task-runners.md); for C and C++ builds, [C and C++](families/c-cpp.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, model in the container, command nodes, step 5 index for C and C++, run in step 7; no restore |
| Official site | [gnu.org/software/make](https://www.gnu.org/software/make/) |
| Pinned version | `4.3`, the image's own (`premap/make.py`, `VERSION`; `container_runner.py`, `IMAGE` and `TOOLS["make"]`) |
| Trigger files | `GNUmakefile`, `makefile`, `Makefile` (`premap/make.py`, `MAKEFILES`); a folder with `Makefile.in` and `configure` and no Autotools build (`own_configure`) |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 | container | Make's own database: rules, prerequisites, recipes and their origin, with variables, includes and `$(shell …)` evaluated | `units` of kind `make-target`, `command_files` with `make <target>` nodes |
| 6 | container | as [C and C++](families/c-cpp.md) | |
| 7 | container | as the [family](families/task-runners.md#step-7-running-a-task); tests of C and C++ folders as [C and C++](families/c-cpp.md) | |

What differs from the family in step 4
([Model Makefiles with Make's own database in the container](../../adr/2026-12-11-model-makefiles-with-makes-own-database-in-the-container.md)):

- Make also states **build units**. A target is a `make-target` unit when it is explicit, not phony, has a
  prerequisite and a recipe that names it (`$@` or its name), is not an object file (`.o`, `.obj`, `.lo`) and is not a
  goal of the GNU Coding Standards or `test` (`STANDARD`). Its sources are the project files among its prerequisites;
  the units among them are its edges. The Make syntax tree identifies automatic variables. The shell
  tree identifies arguments and redirection destinations and excludes comments: its name is a whole argument,
  `$@` an expansion that ends one (`-o$@`, `--output=$@`, `"$@"`), not one inside text (`"Building $@"`) or
  before a suffix (`$@.d`).
- The last database of the output is read: a recursive make prints its own first.
- Every rule with a recipe origin, a phony mark or prerequisites, a unit's included, is a command node, cited at
  the line the database gives and matched with the static reader's node for its recipe as written.
- In a folder whose `configure` writes the Makefile, the configure runs first and the nodes are cited in
  `Makefile.in`: by name, or for a target a variable computes, at the rule on the same line.
- In step 7 the same configure runs in the preparation of each such folder (`preparation/make.py`, `restores`); a
  failed one fails the module's environment check.

## Commands Daodan runs

Step 4, in each folder with a makefile, with `LC_ALL=C`:

```sh
make -pnk --no-print-directory
```

Step 4, in a folder with `Makefile.in` and the project's own `configure`:

```sh
{ if [ -x ./configure ]; then ./configure; else sh ./configure; fi ; } > /tmp/daodan-configure.log 2>&1 || { tail -n 20 /tmp/daodan-configure.log >&2; exit 3; }; exec make -pnk --no-print-directory
```

Step 7: the preparation runs `if [ -x ./configure ]; then ./configure; else sh ./configure; fi` in such a folder; the
execution runs the node's call, `make <target>`.

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[No option](https://www.gnu.org/software/make/manual/html_node/Options-Summary.html) says how far `make` is. Counting the
commands of a dry run would be Daodan's estimate, and with recursive makefiles it does not match what runs.

## Code

- [`daodan/core/premap/make.py`](../../../daodan/core/premap/make.py): the model source, the database parser, units
  and command nodes.
- [`daodan/core/premap/command_nodes.py`](../../../daodan/core/premap/command_nodes.py): `_make` and
  `computed_rules`, the static reader.
- [`daodan/core/preparation/make.py`](../../../daodan/core/preparation/make.py): the configure of step 7.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["make"]`.
- [`daodan/core/premap/compose.py`](../../../daodan/core/premap/compose.py): a `make` command that a CI step uses to
  start Compose is a `compose_not_read` gap.

## Limits and known gaps

- `make -pnk` is a dry run of the default goal, in which Make runs `$(shell …)`, `$(MAKE)` and `+` lines all the
  same: it runs in the container only.
- `not_executed`: a makefile GNU Make does not read (`makefile.*`, `*.mak`, `*.mms`, `descrip.mms`), and a
  `Makefile.in` with no configure. A file of such a name that a dry run read, through `include` or `-f`, is in its
  database's `MAKEFILE_LIST` and has none. [Autotools](autotools.md) reports orphan `Makefile.am` files.
- `model_failed`: the output holds no database. `model_partial`: Make exited with an error after printing one.
  A recipe outside the Make or Bash grammar leaves a `model_partial` gap for that target.
- `command_origin_missing`: the database or a source location is incomplete, such as a target a configure adds
  without a rule in `Makefile.in`.
- The static reader reads no included file and names no target a variable computes.

## Tests

- [`tests/test_codebase_map_premap_make.py`](../../../tests/test_codebase_map_premap_make.py)
- [`tests/test_command_nodes.py`](../../../tests/test_command_nodes.py)
- [`tests/test_native_command_nodes.py`](../../../tests/test_native_command_nodes.py)
- [`tests/test_real_native_task_tools.py`](../../../tests/test_real_native_task_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/task-runners-and-containers.md)
  ([`results/task-runners.json`](../../../benchmarks/tool-coverage/results/task-runners.json)).
