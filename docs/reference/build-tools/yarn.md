# Yarn

Yarn is a Node.js package manager in two generations: Classic (1.x) and Berry (2 and later, with `.yarnrc.yml` and
Plug'n'Play).
Family: [Node.js](families/node.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | `yarn.lock` checked in the container with Yarn's own parser; model through Yarn's workspace commands; command nodes `yarn run <script>`; restore and rebuild for Classic and Berry through Corepack; step 5 index; step 7 recorded tests, builds and starts |
| Official site | [yarnpkg.com](https://yarnpkg.com/) |
| Pinned version | the CLI is the project's, through Corepack `corepack@>=0.31.0 <=0.36.0` (`COREPACK_INSTALL` in `daodan/core/preparation/node.py`); the lockfile parser is `@yarnpkg/parsers` `3.1.0` (`YARN_PARSERS` in `daodan/core/premap/mercury_readers.py`), the one in Mercury's archive |
| Trigger files | `yarn.lock`, `.yarnrc.yml`, a `packageManager` field that names `yarn` |
| `build-tools.json` gate | `yarn` enables `npm`, `npm-files`, `npm-tests`, `npm-start` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host | `npm-files` reads `npmRegistryServer` in the YAML root and scopes of `.yarnrc.yml`, and the range or the origin that its catalogs give to a `catalog:` request. `npm-start` names the runner | `registries`, `starts` and `builds` with `runner: "yarn"` |
| 4 `find_modules` | container | Yarn's parser from Mercury's archive reads `resolved` and `resolution` URLs and folder descriptors (`file:`, `link:`, `portal:`) | registry origins and `local_dependency_refused` gaps |
| 4 `find_modules` | container | Corepack runs Classic's `workspaces info` or Berry's `workspaces list --verbose --json` | [Package units, membership and local links](families/node.md#model-step-4) |
| 5 `link_calls` | container | as the family; a Plug'n'Play folder is laid out in `node_modules` | `build_edited` gap per folder |
| 6 `find_entry_points` | container | as the [family](families/node.md#restore-then-lifecycle-scripts) | |
| 7 `run_and_observe` | container | builds, starts and [recorded test scripts](families/node.md#tests-and-apps-step-7) run with `yarn` on the project's own linker | observed call sites, run logs |

**Classic or Berry.** The restore tells them apart by the version of the Yarn Corepack runs in the folder
(`corepack yarn --version`), from `packageManager`, an exact `engines.yarn`, or—when neither declares Yarn—`yarn@1`
for a Classic `# yarn lockfile v1` lockfile without `.yarnrc.yml` and `yarn@latest` otherwise: a Berry project
needs no `.yarnrc.yml`. When an ancestor's `packageManager` names another manager (such as `pnpm`), an independent
nested Yarn folder runs in its own `COREPACK_HOME` with `COREPACK_ENABLE_STRICT=0`.

**Plug'n'Play.** A Berry folder whose `.yarnrc.yml` sets no `nodeLinker` of `node-modules` or `pnpm` is on
Plug'n'Play, and so is one with no `.yarnrc.yml` whose own `packageManager` names Yarn 2 or later. TypeScript's resolver reads no `.pnp.cjs`, so the index's restore and rebuild lines are prefixed with
`export YARN_NODE_LINKER=node-modules;`, in the container's copy only
(`typescript.node_modules`,
[ADR](../../adr/2026-12-10-lay-out-yarn-plug-n-play-in-node-modules-only-for-the-index.md)).

## Commands Daodan runs

Step 4, the lockfile check (the script is written to `/tmp/daodan-yarn-locks.cjs` in the container; it stops if
that parser is not `3.1.0`):

```sh
node /tmp/daodan-yarn-locks.cjs "$DAODAN_MERCURY/node_modules/@yarnpkg/parsers" <yarn.lock ...>
```

Restore and lifecycle scripts (`RESTORES["yarn"]`), after the family's Corepack setup:

```sh
# with a lockfile
case $(corepack yarn --version) in 1.*) corepack yarn install --frozen-lockfile --ignore-scripts ;; *) corepack yarn install --immutable --mode=skip-build ;; esac
# without a lockfile
case $(corepack yarn --version) in 1.*) corepack yarn install --ignore-scripts ;; *) corepack yarn install --mode=skip-build ;; esac
# lifecycle scripts
timeout 600 sh -c 'case $(corepack yarn --version) in 1.*) npm rebuild ;; *) corepack yarn rebuild ;; esac'
```

Step 7, after the family's [Corepack](families/node.md#corepack) lines:

```sh
yarn run build
yarn run dev
yarn run start
yarn exec electron .
yarn run tauri dev --no-watch
```

## Progress

[`undocumented`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

- **Berry.** [`yarn install --json`](https://yarnpkg.com/cli/install) writes its messages for people as JSON lines, the
  start and the end of each phase among them. No page describes the fields, and Yarn leaves out its own count of packages.
- **Classic.** `--json` writes the packages fetched of the total, in fields no page describes.

## Code

- `daodan/core/premap/mercury_readers.py`: `YARN_PARSERS`, `YARN_READ`, `YARN_LOCKS`.
- `daodan/core/premap/mercury_yarn.py`: `_yarn_locks`, `_yarn_refused`.
- `daodan/core/preparation/node.py`: `RESTORES["yarn"]`.
- `daodan/core/indexers/typescript.py`: `node_modules` (the Plug'n'Play layout).
- `daodan/core/premap/npm_lock.py`, `npm_start.py`: registries and the runner.

## Limits and known gaps

- `local_dependency_refused`: a `yarn.lock` descriptor whose path leaves the copy; the folder is not restored.
- `model_failed` (path `.`, detail `yarn.lock: …`): the lockfile check did not run or the parser is not the
  pinned one.
- `build_edited`: the index ran on a `node_modules` layout the project does not declare.
- Classic has no `rebuild`: its lifecycle scripts run with `npm rebuild`.
- Corepack fetches Berry from `repo.yarnpkg.com`, the one extra host of the row.
- On Plug'n'Play there is no `node_modules/.bin`: `npx --no ng` finds no CLI in step 7
  ([Angular CLI](angular-cli.md)).

## Tests

- `tests/test_codebase_map_local_deps.py`, `tests/test_codebase_map_preparation.py`,
  `tests/test_codebase_map_indexers_ts_py.py`, `tests/test_codebase_map_container_runner.py`.
- `tests/test_real_package_build_tools.py`.
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md).
