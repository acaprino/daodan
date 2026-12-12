# Lay out Yarn Plug'n'Play projects in node_modules only for the index

- **Status:** Accepted
- **Date:** 2026-12-10

## Context

Yarn 2 and later use Plug'n'Play unless `.yarnrc.yml` sets `nodeLinker`. Packages are then resolved through
`.pnp.cjs`, and no `node_modules` folder exists. Two readers find packages only in `node_modules`: the TypeScript
resolver that scip-typescript uses, and Daodan's Tailwind script. The specification
`module-preparation-and-start` requires that a module's runner respect the linker the project chose, Plug'n'Play included.

## Decision

- For the index, each Yarn folder on Plug'n'Play is restored with `YARN_NODE_LINKER=node-modules`, in the
  container's copy only. A `build_edited` gap per folder says so. The code is `indexers/typescript.node_modules`,
  called from `_prepared` for the TypeScript index, and the CSS indexer (`indexers/css.py`) applies the same layout.
- The dynamic step keeps the project's own linker (`indexers/typescript.node_modules`, docstring). The module
  runner restores through `preparation.node_prepared_roots` (`dynamic/runner.py`), which changes no linker, so its
  builds, verified tests and starts run as the project declares.

## Alternatives considered

None recorded.

## Consequences

- The index reads a package layout that the project itself does not use, and the gap names each folder.
- Each indexed Yarn Berry project on Plug'n'Play carries a `build_edited` gap.
- The JavaScript test observer still restores through `typescript._prepared` without `runtime_roots`
  (`dynamic/javascript.py`), so its recorded tests run on the node_modules layout, with the same gap. The rule is not
  yet carried there.

## Evidence

- [Yarn](../reference/build-tools/yarn.md)
- [Spec: Module preparation and start](../specs/module-preparation-and-start.md#tools-with-a-preparation-in-the-runner),
  "Tools with a preparation in the runner"
- [`tests/test_codebase_map_indexers_ts_py.py`](../../tests/test_codebase_map_indexers_ts_py.py),
  [`tests/test_codebase_map_css_graph.py`](../../tests/test_codebase_map_css_graph.py)

## Related

- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
- [Run project commands for observation only when the person asks](2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md)
