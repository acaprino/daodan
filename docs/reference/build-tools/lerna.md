# Lerna

Lerna is a tool for JavaScript and TypeScript monorepos: `lerna.json` names the packages, and `lerna run` runs a
script in each of them.
Family: [JavaScript monorepo task runners](families/js-monorepos.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | static read of `lerna.json`; model in the container (`lerna list`); command nodes; restore with `lerna bootstrap` for Lerna before 7, else as the [Node family](families/node.md); step 6 index; step 7 recorded tests |
| Official site | [lerna.js.org](https://lerna.js.org/) |
| Pinned version | none: the project's own `./node_modules/.bin/lerna` (`commands` in `daodan/core/premap/lerna.py`). `preparation.lerna_major` reads the major the project has |
| Trigger files | `lerna.json` (`lerna.WORKSPACE`, `RESTORES["lerna"]["marks"]`); a package script that runs `lerna run test` (`premap/npm_tests.py`) |
| `build-tools.json` gate | none: the source is offered on every project and runs where `lerna.json` exists |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host | `build_units._lerna` reads `packages` of `lerna.json` (default `packages/*`) | a unit `lerna-workspace` with its member patterns |
| 4 `find_modules` | host | `npm_tests.py` finds package scripts that run `lerna … run … test` | `tests` with runner `lerna`; `--watch` counts as a run that never ends |
| 4 `find_modules` | container | `premap/lerna.py` asks Lerna for its packages and their graph | `workspace` (`tool: "lerna"`), `units` (`npm-package` with `depends_on` among members), `command_files` on `lerna.json` |
| 4 to 7, every Node restore | container | where Lerna is before 7, `lerna bootstrap` installs and links the members the root's restore does not cover | linked `node_modules` |
| 6 `link_calls` | container | as the [family](families/js-monorepos.md#indexing) | |
| 7 `run_and_observe` | container | recorded tests as the [family](families/js-monorepos.md#recorded-tests-run-live-never-from-the-cache): the package script, `npm run <script>` | observed call sites, run logs |

What the model states:

- a member is a listed package whose `package.json` is in the inventory; `depends_on` keeps only the graph's edges
  to other members;
- one node `run:<script>` on `lerna.json` for every script name any member declares, with the call
  `npx --no lerna run <script>`. These nodes have `line: None` and the listing is `partial`;
- no `builds`, `starts` or `tests`: those come from the packages' scripts ([Node family](families/node.md)).

### Bootstrap or workspaces

`preparation.lerna_major` takes the version from the root's lockfile (`package-lock.json`, `npm-shrinkwrap.json`,
`pnpm-lock.yaml`, `yarn.lock`), else from the range the root `package.json` declares.

| Major | A member folder with its own restore | A member folder with no restore |
| --- | --- | --- |
| below 7 | handed to the bootstrap, if the guards hold | handed to the bootstrap, if the guards hold |
| 7 or later | keeps its own restore | `restore_failed`, unless the package manager's workspaces name it |
| not readable (`*`, `latest`, `>=6` with no lockfile) | keeps its own restore | handed to the bootstrap, if the guards hold |

The guards (`_lerna_bootstraps`): `useWorkspaces` is not set, the member's package manager is the `npmClient` of
`lerna.json` (default `npm`), and the member's name passes `scope` and `ignore`. A `scope` or `ignore` pattern with
any of `[ ] { } ! \ ( )` fails the guard. Options under `command.bootstrap` override the top-level ones.

## Commands Daodan runs

Step 4, in each folder that holds `lerna.json`, with `NX_DAEMON=false NX_NO_CLOUD=true npm_config_offline=true`:

```sh
./node_modules/.bin/lerna list --all --json
./node_modules/.bin/lerna list --all --graph
```

Restore, Lerna before 7, after the other restore lines (`RESTORES["lerna"]["line"]`):

```sh
node_modules/.bin/lerna bootstrap --ignore-scripts
```

Calls recorded in nodes:

```sh
npx --no lerna run <script>
```

## Code

- [`daodan/core/premap/lerna.py`](../../../daodan/core/premap/lerna.py) (`lerna@daodan/premap/v1`).
- [`daodan/core/build_units.py`](../../../daodan/core/build_units.py): `_lerna`.
- [`daodan/core/preparation/node.py`](../../../daodan/core/preparation/node.py): `RESTORES["lerna"]`, `_lerna`,
  `lerna_major`, `_lerna_bootstraps`, `node_prepare`.
- [`daodan/core/premap/npm_tests.py`](../../../daodan/core/premap/npm_tests.py): runner `lerna`, `ENDLESS["lerna"]`.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["lerna"]`.

## Limits and known gaps

- `model_failed`: `lerna list --all --json` exited non-zero or printed no list. A failed `--graph` call is not a
  gap: the members have no `depends_on`.
- `restore_failed`: a member's packages are not installed. The detail says which case: the bootstrap at the Lerna
  root does not cover the folder, or Lerna 7 or later has no bootstrap and the package manager's workspaces do not
  name it.
- The bootstrap runs with `--ignore-scripts`, and `RESTORES["lerna"]` has no `rebuild` line of its own. How
  lifecycle scripts run after a restore: [Node family](families/node.md).
- A listed package outside `/work`, or with no `package.json` in the inventory, is left out without a gap.

## Tests

- [`tests/test_codebase_map_premap_nx_lerna.py`](../../../tests/test_codebase_map_premap_nx_lerna.py),
  [`tests/test_codebase_map_preparation.py`](../../../tests/test_codebase_map_preparation.py).
- Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/javascript-and-python.md)
  (`results/nx-lerna-real.json`).
