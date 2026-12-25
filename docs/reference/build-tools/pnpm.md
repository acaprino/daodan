# pnpm

pnpm is a Node.js package manager with a content-addressable store and its own workspace file
(`pnpm-workspace.yaml`, `pnpm-lock.yaml`).
Family: [Node.js](families/node.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | static read of `pnpm-workspace.yaml`; model through pnpm's own project list; command nodes `pnpm run <script>`; restore and `pnpm rebuild` through Corepack; step 5 index; step 7 recorded tests, builds and starts |
| Official site | [pnpm.io](https://pnpm.io/) |
| Pinned version | none of Daodan's: the project's, through Corepack `corepack@>=0.31.0 <=0.36.0` (`COREPACK_INSTALL` in `daodan/core/preparation/node.py`), or the latest stable pnpm if there is no version request |
| Trigger files | `pnpm-lock.yaml`, `pnpm-workspace.yaml`, a `packageManager` field that names `pnpm` |
| `build-tools.json` gate | `pnpm` enables `npm`, `npm-files`, `npm-tests`, `npm-start` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host | `build_units._pnpm_workspace` reads the `packages` list; `npm-files` reads the origins in `pnpm-lock.yaml`, and the range or the origin that a catalog gives to a `catalog:` request; `npm-start` names the runner | a unit `pnpm-workspace` with its `members`; `registries`; `starts` and `builds` with `runner: "pnpm"` |
| 4 `find_modules` | container | Corepack runs `pnpm --recursive list --depth -1 --json`. The workspace's lockfile importers supply the resolved local links | [Package units, membership and local links](families/node.md#model-step-4) |
| 5, 6 | container | as the [family](families/node.md#restore-then-lifecycle-scripts) | |
| 7 `run_and_observe` | container | builds, starts and [recorded test scripts](families/node.md#tests-and-apps-step-7) run with `pnpm` | observed call sites, run logs |

**Which pnpm runs in a folder** (`node.pnpm`,
[ADR](../../adr/2026-12-23-use-pnpm-declarations-and-keep-lockfile-formats-separate.md)):

1. Where a manifest of the folder or above declares `packageManager` (or `devEngines.packageManager`), Corepack
   reads it and Daodan chooses nothing.
2. Else the nearest `engines.pnpm`, when it is an exact version.
3. Without a declaration, use `pnpm@latest`. The lockfile format alone does not declare a version.

A version chosen by rule 2 or 3 is installed with `corepack install -g pnpm@<version>`. In step 7 each folder's
commands run with its own `COREPACK_HOME` (`/daodan/state/home/corepack/pnpm-<version>`) and
`COREPACK_DEFAULT_TO_LATEST=0` (`prefix`, `restore_scoped`). In the other steps one restore serves the whole project:
the version is installed only when every locked pnpm folder without a Corepack declaration asks for the same one.

## Commands Daodan runs

Restore and lifecycle scripts (`RESTORES["pnpm"]`), after the family's Corepack setup:

```sh
CI=true corepack pnpm install --frozen-lockfile --ignore-scripts --config.strict-dep-builds=false
CI=true corepack pnpm install --no-frozen-lockfile --ignore-scripts --config.strict-dep-builds=false   # no lockfile
timeout 600 sh -c 'corepack pnpm rebuild --config.strict-dep-builds=false'
```

The restore carries the `CI=true` of the runs that follow. Before `pnpm run` and `pnpm exec`, pnpm 11 compares the
settings recorded in `node_modules/.pnpm-workspace-state-v1.json` with its own and installs again when they differ
([`verifyDepsBeforeRun`](https://pnpm.io/settings/build#verifydepsbeforerun)). From 11.5.3 to 11.28.0 a restore without
`CI` differs from a run with it, a regression in the [register](../../upstream-gaps.md#register-of-forks-and-gaps).

Step 7, after the family's [Corepack](families/node.md#corepack) lines:

```sh
pnpm run build
pnpm run dev
pnpm run start
pnpm exec electron .
pnpm run tauri dev --no-watch
```

## Progress

[`undocumented`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[`--reporter=ndjson`](https://pnpm.io/cli/install) writes JSON lines with packages resolved, fetched and added, and the
bytes of large archives. The page documents the option and not the fields, and the moment the number of packages is known
changed in pnpm 12.

## Code

- `daodan/core/build_units.py`: `_pnpm_workspace`.
- `daodan/core/preparation/node.py`: `RESTORES["pnpm"]`, `pnpm`, `pnpm_lock_version`,
  `corepack_names`, `prefix`, `restore_scoped`, `_workspaces`, `local_entries`.
- `daodan/core/premap/npm_lock.py`, `npm_start.py`: registries and the runner.
- `daodan/core/premap/renovate.py`: catalogs (`pnpm.catalog.<name>`) as shared version tables.

## Limits and known gaps

- `restore_failed`: a folder with dependencies that neither a restore nor `pnpm-workspace.yaml` covers.
- `local_dependency_refused`: a `link:` or `file:` importer entry, or a package with a `directory` resolution, that
  leaves the copy (`pnpm-lock.yaml`).
- `toolchain_unavailable`: Corepack, or the chosen `pnpm@<version>`, could not be installed.
- An incompatible lockfile produces a restore error. Daodan leaves the file intact.
- pnpm's strict `node_modules` hoists no dependency of a dependency. The Angular workspace script resolves
  `@angular-devkit/core` through `@angular/cli` for that layout ([Angular CLI](angular-cli.md)).

## Tests

- `tests/test_codebase_map_preparation.py`, `tests/test_codebase_map_local_deps.py`,
  `tests/test_codebase_map_dynamic_app.py`.
- `tests/test_real_package_build_tools.py`.
- Measures: [`benchmarks/pnpm-version`](../../../benchmarks/pnpm-version/README.md),
  [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md).
