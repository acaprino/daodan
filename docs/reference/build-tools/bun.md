# Bun

Bun is a JavaScript and TypeScript runtime with its own package manager, bundler and test runner (`bun.lock`,
`bun.lockb`).
Family: [Node.js](families/node.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | model through Bun's workspace model; command nodes `bun run <script>`; restore with `bun install` (no rebuild); step 5 index; step 7 `bun test` recorded through Bun's inspector, builds and starts on the Bun the project states |
| Official site | [bun.sh](https://bun.sh/) |
| Project version | The release selected from the folder's declaration, otherwise the latest stable Bun |
| Trigger files | `bun.lock`, `bun.lockb`, a `packageManager` field that names `bun`, a `test` script that runs `bun test` |
| `build-tools.json` gate | `bunsh` (the stack's name for Bun) enables `npm`, `npm-files`, `npm-tests`, `npm-start` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host | `npm-start` names the runner from `bun.lock` or `bun.lockb`; `npm-tests` recognises `bun test`; `npm-files` reads the origins in `bun.lock`, and the range or the origin that a catalog of `package.json` gives to a `catalog:` request | `starts`, `builds` with `runner: "bun"`; `tests` with runner `bun`; `registries` |
| 4 `find_modules` | container | Bun exports its lock with `--lockfile-only --ignore-scripts --save-text-lockfile`. Its JSONC reader gives the workspace paths and links | [Package units, membership and local links](families/node.md#model-step-4) |
| 5, 6 | container | the restore runs in each consumer's own preparation: a Bun restore is not taken from the [shared seed volumes](families/node.md#shared-seed-volumes), because the restore itself installs the fallback Bun | restored packages |
| 7 `run_and_observe` | container | `bun test` runs under Bun's own recorder; builds and starts run with the stated Bun | observed call sites (runtime callees belong to the package `bun` at the version that ran), run logs |

**Recorded tests.** The launcher `javascript_record_bun.sh` puts a `bun` shim first on the path. When the script
reaches `bun test`, the shim starts the recorder `javascript_record_bun.cjs`, which uses Bun's JavaScriptCore
inspector over a private Unix socket and a Bun loading hook. The shim steps aside, and the tests run unrecorded,
when the command enables parallel workers (`--parallel`), configures its own inspector, or the socket folder cannot
be made.

**Starts and builds.** A command that uses Bun requests it in its own folder. mise installs the declared release
or the latest stable release. npm's semver selects the newest release that satisfies a range.
The JavaScript recorder does not wrap Bun starts.

## Commands Daodan runs

Install of the fallback (`BUN_INSTALL`) and of a stated version (`preparation.toolchains`):

```sh
export PATH=$PATH:/daodan/state/tools/bun/bin; command -v bun > /dev/null || npm install -g --prefix /daodan/state/tools/bun --no-audit --no-fund --loglevel=error bun@latest
MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/tools/bin/mise install bun@<version>
```

Restore (`RESTORES["bun"]`; its `rebuild` is `true`, a command that does nothing):

```sh
bun install --frozen-lockfile --ignore-scripts   # with bun.lock or bun.lockb
bun install --ignore-scripts                     # no lockfile, packageManager names bun
```

Step 7:

```sh
sh /daodan/state/in/javascript_record_bun.sh sh -c 'exec bun run <script>'   # a recorded test script in a Bun package
bun run build
bun run dev
bun run start
bun x electron .
bun run tauri dev --no-watch
```

## Progress

[`events`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), not returned yet.

- **Tests.** `bun test` tells a debugger, through the
  [`TestReporter`](https://bun.com/docs/test/reporters) messages of its inspector, when it finds a test, starts it and
  ends it. The page promises no total before the tests run.
- **Install.** [`bun install`](https://bun.com/docs/pm/cli/install) draws a bar for people and has no JSON output.

## Code

- `daodan/core/preparation/node.py`: `BUN`, `BUN_INSTALL`, `RESTORES["bun"]`, `MISE_RUNNERS`, `unprepared`.
- `daodan/core/node_preparation.py`: `options` keeps a Bun restore out of the shared seed.
- `daodan/core/premap/npm_start.py` (`LOCKFILES`, `EXEC`), `npm_tests.py` (`RUNNERS`, `ENDLESS`), `npm_lock.py`.
- `daodan/core/dynamic/javascript.py`, `javascript_record_bun.cjs`, `javascript_record_bun.sh`: the recorder.
- `daodan/core/preparation/node.py` prepares Bun in the command's scope.

## Limits and known gaps

- `lifecycle_scripts_not_run`: Bun has no rebuild, so the packages' lifecycle scripts are not run in a Bun folder
  that has dependencies.
- `toolchain_unavailable` reports a failed resolution or installation.
- `not_observed`: the Bun recorder was skipped (parallel workers, an inspector of the command's own, no socket
  folder).
- `bun_inspection_incomplete`: the inspector reached its time limit, stopped with an error, or the process exited
  before the inspection finished; some calls are not placed.
- `nothing_recorded`: the run reached no Bun test process with the recording preload.
- A script other than `test` that runs `bun test --watch` is never proposed as a test command (`ENDLESS["bun"]`).

## Tests

- `tests/test_codebase_map_preparation.py`, `tests/test_codebase_map_premap_npm_start.py`,
  `tests/test_codebase_map_premap_turbo.py`.
- `tests/test_codebase_map_dynamic_javascript.py`, `tests/test_codebase_map_dynamic_app.py`.
- `tests/test_real_package_build_tools.py`.
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md).
