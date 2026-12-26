# Nx

Nx is a monorepo task runner whose plugins infer targets (`build`, `test`, `serve`) that no file declares.
Family: [JavaScript monorepo task runners](families/js-monorepos.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | static read of `project.json`; model in the container (`nx graph`, else `nx show`); command nodes with configurations and `needs`; restore as the [Node family](families/node.md); step 5 index; step 7 recorded tests, builds and starts |
| Official site | [nx.dev](https://nx.dev/), [`nx graph` and `nx show`](https://nx.dev/docs/reference/nx-commands) |
| Pinned version | none: the project's own `./node_modules/.bin/nx` (`cli` in `daodan/core/premap/nx_model.mjs`) |
| Trigger files | `nx.json` (model, `nx.WORKSPACE`); `project.json` (static reader) |
| `build-tools.json` gate | none: the source is offered on every project and runs where `nx.json` exists |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host | `build_units._nx_project` reads a named `project.json` only outside folders governed by `nx.json` | a standalone `nx-project` with its declared `implicitDependencies` |
| 4 `find_modules` | container | `nx_model.mjs` asks the project's Nx for projects, targets and the project graph | `units` (`npm-package` where the project has a `package.json`, else `nx-project`, with `depends_on`), `workspace` (`tool: "nx"`), `command_files`, `builds`, `starts`, `tests` |
| 5 `link_calls` | container | as the [family](families/js-monorepos.md#indexing) | |
| 7 `run_and_observe` | container | recorded tests as the [family](families/js-monorepos.md#recorded-tests-run-live-never-from-the-cache), with `CI=true` before the command; builds and starts with `NX_ENV` | observed call sites, run logs |

What the model states from each project:

- a command node `<project>:<target>` for every target, with `needs` from the target's `dependsOn`, and a node
  `<project>:<target>:<configuration>` for every configuration;
- the node's file is the project's `project.json`, else its `package.json`. Its line is the key `targets.<target>`
  of `project.json`, or `scripts.<target>` or `nx.targets.<target>` of `package.json`;
- `builds`: the target `build`, else `vite:build`;
- `starts`: the target `serve`, else `dev` on a project of type `application`, mode `dev`, with `options.port` where
  it is an integer;
- `tests`: the target `test`, runner `nx`, where it has a `dependsOn` (Nx runs those targets first) or no earlier
  source states a test for the project: where `npm-tests` reads its `test` script and the target depends on nothing,
  the suite runs once, through that script;
- a `tests_run_elsewhere` gap on the project's `test` script where the target has a `dependsOn` and Nx's answer is
  that the target runs the script (`nx:run-script`, `script: test`): step 7 runs the suite once, through
  `nx run <project>:test`, unless the script starts Playwright or Bun
  ([JavaScript monorepos](families/js-monorepos.md)). A target of another executor runs beside the script, which
  `npm test` still runs;
- a target whose executor is `nx:noop` is neither a build, a start nor a test.

## Commands Daodan runs

Step 4, one per `nx.json`, in its folder, with `NX_DAEMON=false NX_NO_CLOUD=true npm_config_offline=true`:

```sh
node /daodan/state/tools/nx_model.mjs
```

The script runs the project's Nx, each call limited to 60 s and 16 MiB of output:

```sh
./node_modules/.bin/nx graph --file=<tmp>/daodan-nx-graph-<pid>.json
# where that fails:
./node_modules/.bin/nx show projects --json
./node_modules/.bin/nx show project <name> --json
```

Calls recorded in nodes, `builds`, `starts` and `tests`:

```sh
npx --no nx run <project>:<target>[:<configuration>]
```

Step 7, a recorded test:

```sh
NODE_OPTIONS="--require /daodan/state/in/javascript_record.js" sh -c 'CI=true exec npx --no nx run <project>:test'
```

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

Nx writes a percentage of the finished tasks only from its own terminal interface, and Daodan's runs have no terminal.
None of the [output styles](https://nx.dev/docs/reference/nx-commands) is for programs.

## Code

- [`daodan/core/premap/nx.py`](../../../daodan/core/premap/nx.py) (`nx@daodan/premap/v5`) and
  [`nx_model.mjs`](../../../daodan/core/premap/nx_model.mjs).
- [`daodan/core/build_units.py`](../../../daodan/core/build_units.py): `_nx_project`.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["nx"]`.
- [`daodan/core/dynamic/javascript.py`](../../../daodan/core/dynamic/javascript.py): the `CI=true` prefix.

## Limits and known gaps

- `model_failed`: Nx returned no project list. The detail carries the status and the end of the output.
- `model_partial`: the `nx show` path could not read one project, or Nx listed an invalid project name (empty, or
  starting with `-`).
- `command_origin_missing`: a project whose root leaves the workspace, or that has neither `project.json` nor
  `package.json` in the inventory. It gets no unit and no node.
- An inferred target has no declaring key: its node has `line: None` and the listing is `partial`.
- The `nx show` fallback leaves a `model_partial` gap for missing project edges.

## Tests

- [`tests/test_codebase_map_premap_nx_lerna.py`](../../../tests/test_codebase_map_premap_nx_lerna.py),
  [`tests/test_codebase_map_modules.py`](../../../tests/test_codebase_map_modules.py).
- With the real tools, in a [real proof](../../development.md#real-proofs):
  [`tests/test_real_monorepo_build_tools.py`](../../../tests/test_real_monorepo_build_tools.py).
- Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/javascript-and-python.md)
  (`results/nx-lerna-real.json`, `results/nx-real.json`).
