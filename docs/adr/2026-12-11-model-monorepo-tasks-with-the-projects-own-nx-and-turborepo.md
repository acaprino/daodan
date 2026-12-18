# Model monorepo tasks with the project's own Nx and Turborepo, and Turborepo with a dry run

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

Nx infers targets through plugins, and Turborepo resolves task graphs from `turbo.json`. The project installs both
CLIs in `node_modules`. Turborepo offers `turbo query`, a GraphQL catalogue. On Modal, `turbo query` gave a different
schema between 2.10.12 and 2.11.7. It also listed scripts not configured in `turbo.json`, which `turbo run` refuses
(`web#preview`).

## Decision

- Both models come from the project's own CLI. It runs in Daodan's container, in the execution phase, after the
  shared Node restore, and no discovered target is ever run.
- **Nx.** `premap/nx.py` runs `nx_model.mjs`, which calls `./node_modules/.bin/nx graph --file=...`. On an older Nx it
  falls back to `nx show projects --json` and `nx show project <name> --json`. The environment is
  `NX_DAEMON=false NX_NO_CLOUD=true npm_config_offline=true`.
- **Turborepo.**
  - The task names come from the root `turbo.json` or `turbo.jsonc`, read with tree-sitter JSON
    (`command_nodes._turbo`).
  - They are resolved with `./node_modules/.bin/turbo run <tasks...> --dry=json` (`premap/turbo.py`), with
    `TURBO_TELEMETRY_DISABLED=1`.
- Declared targets keep the line where they are declared. Nx's inferred targets have `line: None`.

## Alternatives considered

- `turbo query`: rejected. Its schema changes between minor versions, and it lists scripts that `turbo run`
  refuses. The dry run works on both measured versions and drops `<NONEXISTENT>` tasks.

## Consequences

- No model without a successful Node restore.
- Turborepo's model holds only the tasks that `turbo.json` declares.
- Nx's inferred targets carry no line (`partial: true`).

## Evidence

- [Nx](../reference/build-tools/nx.md), [Turborepo](../reference/build-tools/turborepo.md)
- [JavaScript and Python on real projects](../../benchmarks/tool-coverage/javascript-and-python.md) and
  [Command nodes from the build tool](../../benchmarks/tool-coverage/native-command-sources.md);
  [`results/monorepo-turbo-query.json`](../../benchmarks/tool-coverage/results/monorepo-turbo-query.json),
  [`results/monorepo-turbo-verified.json`](../../benchmarks/tool-coverage/results/monorepo-turbo-verified.json),
  [`results/nx-real.json`](../../benchmarks/tool-coverage/results/nx-real.json)
- [`tests/test_codebase_map_premap_turbo.py`](../../tests/test_codebase_map_premap_turbo.py),
  [`tests/test_codebase_map_premap_nx_lerna.py`](../../tests/test_codebase_map_premap_nx_lerna.py)

## Related

- [Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers](2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
