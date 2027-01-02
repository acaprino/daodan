# npm

npm is the package manager and script runner that ships with Node.js (`package.json`, `package-lock.json`).
Family: [Node.js](families/node.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | static read of `package.json`; model in the container (`npm query`); command nodes for the scripts npm confirms; restore and `npm rebuild`; step 5 index; step 7 recorded tests, builds and starts |
| Official site | [npmjs.com](https://www.npmjs.com/), [`npm query`](https://docs.npmjs.com/cli/commands/npm-query) |
| Project version | `packageManager` or `engines.npm`; otherwise the npm bundled with a project-declared Node release, or the latest stable npm when Node itself is unconstrained. The answering version labels the facts (`npm --version`). Daodan keeps its bundled npm for internal tools. |
| Trigger files | `package.json`; `package-lock.json`, `npm-shrinkwrap.json` (`NPM_LOCKS`) |
| `build-tools.json` gate | `nodejs`, `npm`, `pnpm`, `yarn`, `bunsh` each enable `npm`, `npm-files`, `npm-installed`, `npm-tests`, `npm-start` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host | the readers of the [family](families/node.md#model-step-4) | `packages`, `node_declarations`, `starts`, `builds`, `tests` |
| 4 `find_modules` | container | `npm query` once for each workspace root among the folders that hold a `package.json`; it installs nothing, runs no script and reaches no registry | `units` (`npm-package`, with `depends_on` and `config.entry_files`), `workspace` (`tool: "npm"`), `command_files` |
| 4 `find_modules` | container | `npm-installed` reads the restored tree with Arborist and looks up eligible direct tags separately | `node_installations` with versions and workspace roots |
| 5 `link_calls` | container | as the [family](families/node.md#index-step-5-scip-typescript) | |
| 6 `find_entry_points` | container | the restore, for the framework extractors, as the [family](families/node.md#shared-seed-volumes) | restored packages |
| 7 `run_and_observe` | container | [Recorded scripts](families/node.md#tests-and-apps-step-7) in packages restored with npm use `npm run` | observed call sites, run logs |
| 9 `check_dependencies` | host | checks lock selections, observed installations and tag targets separately | [Dependency report](../../architecture/steps/09-check-dependencies.md) |

During [npm preparation](../../architecture/services/security.md#before-an-npm-restore), a public lock selection
matching a malware advisory can prevent an install and rebuild. When both locks exist, npm 5 to 11 gives
`npm-shrinkwrap.json` precedence over `package-lock.json`. npm 12 reads only the second.

**Example.** The shop holds an `npm-shrinkwrap.json` and says nothing about npm. Daodan installs it with npm 11, which
reads that file. If the shop asks for npm 12, the file is not read and the gap `lock_format_unsupported` proposes to
rename it.

What the model states:

- npm answers from the lockfile first (`--package-lock-only`), else from the manifests.
- Hosted Git shorthand is resolved by npm's bundled `npm-package-arg` in the container. The pre-map stores the
  host alone. Explicit URLs supply their origin through the URL parser.
- The `workspace` fact, its members and the edges between units come from the lockfile's answer only. A `file:`
  dependency that links a folder of the project is an edge too (`npm query ":link"`).
- `config.entry_files` are the files `main`, `module`, `browser`, `bin` and `exports` name.
- A script is a command node only when npm reports it with the text the manifest declares; its line comes from the
  manifest.

## Commands Daodan runs

Step 4, with `npm_config_update_notifier=false`:

```sh
npm --version
npm query ':root, .workspace' --package-lock-only
npm query ':root, .workspace'
npm query ':link' --package-lock-only
```

One `node -e` process (`npm.MODEL`) takes the folders with a `package.json`, parents first. For each folder, npm's own
config (`@npmcli/config`'s `loadLocalPrefix`, with `@npmcli/map-workspaces`) names the workspace root npm would answer
it from. The three queries run in the first folder of each root; each other folder of that root prints that folder,
since npm answers a member from its root's tree. A member that the root's answer does not list, as without npm's
lockfile, has the `model_failed` gap its own query would give, with the root's errors. Each query's exit code is the
one the runner's shell records for a command: 128 plus the number of the signal that ended it, 127 when it did not
start. A query the run's memory limit killed (137) has the second `model_failed` gap of a killed Step 4 command
([Node.js](families/node.md)), with the run's limit in GB, on the root and on each folder that has the root's answer.

In folders with a possible Git shorthand, `node -e` calls `npm-package-arg.resolve` on dependency entries. The
script reads the manifest as JSON and returns the domains of hosted repositories.

Restore and lifecycle scripts (`RESTORES["npm"]`):

```sh
if [ -f package-lock.json ] || [ -f npm-shrinkwrap.json ]; then npm ci --ignore-scripts --no-audit --no-fund; else npm install --ignore-scripts --no-audit --no-fund; fi
timeout 600 sh -c 'npm rebuild'
```

Step 7:

```sh
npm run <script>                    # a recorded test script, under the recorder's NODE_OPTIONS
npm run build
npm run dev
npm run start
npm exec electron .                 # an Electron app
npm run tauri -- dev --no-watch     # a Tauri app
```

Daodan also installs its own pinned tools with npm, never the project's (`container_runner._npm`):

```sh
npm install -g --prefix /daodan/state/tools/npm --ignore-scripts --no-audit --no-fund --loglevel=error <package>@<version>
```

## Progress

[`undocumented`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

Inside its own process npm counts the packages unpacked, for a script loaded in it. npm does not document those counts for
its users, and their total is 100 more than the packages. What `npm ci` prints is for people.

## Code

- `daodan/core/premap/npm.py`: the `npm query` model and its script nodes.
- `daodan/core/premap/npm_lock.py`, `npm_start.py`, `npm_tests.py`: the readers.
- `daodan/core/premap/command_nodes.py`: the lines of the scripts in `package.json`.
- `daodan/core/preparation/node.py`: `RESTORES["npm"]`, `NPM_LOCKS`, `NPM_LINES`.
- `daodan/core/container_runner.py`: `TOOLS["npm"]` and `_npm`.

## Limits and known gaps

- `override_unresolved` and `override_inactive`: a rule of `overrides` with no release linked to it, and one that npm does
  not apply ([rules and limits](../../upstream-gaps.md#node-override-selectors)).
- `model_failed`: neither query answered in a folder, or the `node -e` process that runs them did not answer.
- `model_partial` covers missing lockfile information for a workspace or local link, an unavailable
  `npm query :link` result or a failed Git host query.
- `not_executed`: the install scripts of the manifest (`preinstall`, `install`, `postinstall`, `prepare`) and of
  the dependencies the lockfile marks `hasInstallScript` are not run by the model.
- A wrapper before a command (`cross-env NODE_ENV=x next start`) hides the command's port and its `needs_build`.
- A script that runs another script is not followed by `npm-start`; `npm-tests` follows it up to three levels.
- Bundlers such as Vite and webpack have no source of their own: they run through the scripts that call them.

## Tests

- `tests/test_codebase_map_premap_npm.py`, `tests/test_codebase_map_premap_npm_start.py`,
  `tests/test_codebase_map_premap.py`, `tests/test_command_nodes.py`.
- `tests/test_webpack_commands.py`, `tests/test_real_package_build_tools.py`.
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md).
