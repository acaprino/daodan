# Model Makefiles with Make's own database, only in the container

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

Make evaluates variables, includes, `$(shell ...)` and `!=` when it reads a Makefile, so a reader that does not run
Make cannot know the real targets. GNU Make prints its internal database with `-p`. With `-n` it runs no recipe
except the ones it always runs (`$(MAKE)` and `+` lines), and it still evaluates `$(shell ...)` and `!=`. All of
these are project code.

## Decision

- The pre-map's Make source (`premap/make.py`) runs `make -pnk --no-print-directory` with the image's GNU Make 4.3,
  in Daodan's container only. It reads the targets from that database.
- When a folder has a `Makefile.in` and a `configure` script not made by Autotools, the project's `configure` runs
  first, in the container.
- On the host, Make never runs. `command_nodes._make` reads targets, prerequisites, recipes and lines with
  tree-sitter's `make` grammar ([Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers](2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)). The model takes its declaration lines from this reader, and without a
  container the reader is the static fallback.
- Makefiles GNU Make does not read are `not_executed` gaps (`premap/make.py` `OTHERS`): other dialects such as
  `Makefile.win`, `*.mak`, `*.mms` and `descrip.mms`, and a `Makefile.in` or `Makefile.am` that neither Autotools
  nor a configure run here turns into a Makefile.

## Alternatives considered

- Running `make -pn` on the host: excluded, since `$(shell ...)` would run project code on the host ([Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)).

## Consequences

- The model needs the container. The host reading has no evaluated variables or includes.
- A target that a project's `configure` adds without a line in the template is a `command_origin_missing` gap.

## Evidence

- [GNU Make](../reference/build-tools/make.md)
- [Task runners and containers on real projects](../../benchmarks/tool-coverage/task-runners-and-containers.md)
- [`tests/test_codebase_map_premap_make.py`](../../tests/test_codebase_map_premap_make.py),
  [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers](2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
