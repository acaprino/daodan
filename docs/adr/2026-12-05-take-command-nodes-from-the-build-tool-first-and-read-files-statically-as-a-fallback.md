# Take command nodes from the build tool first, and read a file statically only as a fallback

- **Status:** Accepted
- **Date:** 2026-12-05

## Context

Of the 54 groups of needed starts and tests that the pre-map left uncovered on the 13 corpus cases, 45 have their
command in a task a file declares. Outside the container no source listed those tasks in full: make targets, just
recipes, `build.zig` steps, every npm script (the pre-map took `dev`, `start`, `test` and `build`), mise tasks,
`deps.edn` aliases. The pinned tree-sitter package has grammars for make, just, zig, toml, yaml, json, dockerfile,
markdown and clojure.

## Decision

The owner's rules, written before the task changed:

- **Where a command node comes from.** First the build tool's own listing, run in Daodan's container (`make -pn`,
  `just --dump --dump-format json`, `npm query`, `mise tasks ls --json`, `task --list-all --json`, `tox list` and
  `tox config`, `docker compose config`, Ant's `ProjectHelper`, `turbo run --dry=json`, `cargo metadata`). Where there
  is no container or the tool has no listing, a static read of the file with its tree-sitter grammar or its parser
  (`json`, `tomllib`, PyYAML, `configparser`), running nothing (`daodan/core/premap/command_nodes.py`, `READERS`).
  Where neither exists, the need stays a gap with its cause.
- **Provenance.** A node carries `by`: `tool` or `static`; a tool's node replaces the static one with the same id. A
  static node gives name, line and words as written, and resolves no variable, parameter or include (`open`).
- **What is read first.** A module's stack, build tools and toolchains are known before asking, and say which files
  are each tool's own (the `Makefile`, the `justfile`, `package.json`, `pyproject.toml`, the Compose file). Their nodes
  enter the module's text before any other file, of the module and of the folders above it; the model does not
  choose them.
- **Which formats get a reader.** Only a format the corpus reference commands cite in more than one project. On 238
  cases: `package.json` 107, Compose 70, `Makefile` 59, `pyproject.toml` 27, Taskfile 6, `mise.toml` 5, `justfile` 3,
  `tox.ini` 3; `deps.edn` and `build.zig`, one project each, stay gaps.

Decision rule, written before the measure: the nodes pass if at least 40 of the 54 groups have their command in a
node, each shown with its lines, every needed build is shown, the longest module text is at most 12,000 characters and
the sum at most 500,000. Measured without model or container: 522 static nodes, 40 of 54 groups, all 40 with lines,
13 of 13 builds, longest 11,073, sum 462,237.

## Alternatives considered

- Static reading only: it cannot evaluate `$(shell …)`, includes, workspace filters or a tool's plugins.
- Tool listings only: with no container, nothing.
- A reader for every format seen once: rejected as overfitting.

## Consequences

- Static nodes resolve nothing; `just --dump` flattens imports, so a recipe's origin line can be missing.
- Tool listings run only in the container ([Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)); listed nodes reach the pipeline's `commands` task as `CALL` lines,
  and static nodes fill absent or partial listings for `module_commands` and `runnable` (`module_commands._nodes`).
- Zig (`zig build --list-steps`) and Clojure (tools.deps aliases) later got tool listings, measured in
  `benchmarks/tool-coverage`; neither has a static reader.

## Evidence

- [`benchmarks/box-context/README.md`](../../benchmarks/box-context/README.md), «Direzione: il sottografo del modulo»
  and «Nodi di comando dagli strumenti nel container»
- [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py),
  [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Build the pre-map from the build tools' own models](2026-11-14-build-the-pre-map-from-the-build-tools-own-models.md)
- [Describe a module to the commands model by its subgraph, in three levels](2026-12-05-describe-a-module-to-the-commands-model-by-its-subgraph-in-three-levels.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
