# Install Node packages without their lifecycle scripts, then run the scripts in a phase of their own

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

npm, pnpm, Yarn and Bun run the packages' lifecycle scripts (`preinstall`, `install`, `postinstall`, `prepare`)
during the install. These scripts are code of the project and of its dependencies. Some of them generate files
that the compiler reads, for example SvelteKit's `.svelte-kit/tsconfig.json` and Nuxt's `.nuxt`. Without them the
index misses those files. Before 28 November 2026 the Node restore installed with the scripts on, so the restore
and the scripts ran as one step.

## Decision

- Every Node restore installs without the lifecycle scripts (`preparation/node.py` `RESTORES`):
  - npm: `npm ci` or `npm install`, with `--ignore-scripts`.
  - pnpm: `pnpm install --ignore-scripts`.
  - Yarn Classic: `--ignore-scripts`. Yarn Berry: `--mode=skip-build`.
  - Bun: `bun install --ignore-scripts`.
  - Lerna: `lerna bootstrap --ignore-scripts`.
- After the preparation, the manager's own rebuild runs the scripts in a phase of its own
  (`preparation.rebuild`, `base.rebuild_line`, `container.run_in_container(generate=...)`). The phase runs as the
  preparation's user, behind the run's proxy, with at most `base.LIMIT` (600 s) per folder. The commands are
  `npm rebuild`, `pnpm rebuild`, `yarn rebuild` on Berry, and `npm rebuild` on Yarn Classic, which has no rebuild.
- pnpm gets `--config.strict-dep-builds=false` on the install and on the rebuild. pnpm 11 and later fail an install
  whose dependency builds were skipped, and here the skip is intended.
- A script that fails is a `generation_failed` gap (`preparation.generation_gaps`). Bun has no rebuild, so its
  packages' scripts do not run, and the gap `lifecycle_scripts_not_run` says so. On 29 November 2026 it was decided,
  on delegation, that Bun's scripts stay off like the other managers'.

## Alternatives considered

- Install with the scripts, in one step: replaced on 2026-11-28.
- The same rebuild with `--network none`: this was the first form on 2026-11-28. It was replaced the same day,
  when every phase went behind the proxy ([Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)).
- Skip the scripts altogether: not chosen. The files they generate are what the compiler reads, as in a CI's install.

## Consequences

- The output of the rebuild goes to `prepare.log`. A failure there does not stop the restore of the other folders.
- Daodan's own installs on the host also use `--ignore-scripts`, and they install only Daodan's pinned packages
  ([Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)).

## Evidence

- [npm](../reference/build-tools/npm.md), [pnpm](../reference/build-tools/pnpm.md), [Yarn](../reference/build-tools/yarn.md),
  [Bun](../reference/build-tools/bun.md)
- [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py),
  [`tests/test_codebase_map_indexers_ts_py.py`](../../tests/test_codebase_map_indexers_ts_py.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
