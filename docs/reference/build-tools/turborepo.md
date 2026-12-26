# Turborepo

Turborepo is a task runner with a cache for JavaScript and TypeScript monorepos: `turbo.json` declares tasks, and
each task runs the package script of the same name.
Family: [JavaScript monorepo task runners](families/js-monorepos.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | static read of `turbo.json` and `turbo.jsonc`; model in the container (`turbo run --dry=json`); command nodes with `needs`; restore as the [Node family](families/node.md); step 5 index; step 7 recorded tests, builds and starts |
| Official site | [turborepo.com](https://turborepo.com/), [`run --dry`](https://turborepo.dev/docs/reference/run#--dry--dry-run) |
| Pinned version | none: the project's own `./node_modules/.bin/turbo` (`commands` in `daodan/core/premap/turbo.py`) |
| Trigger files | `turbo.json`, `turbo.jsonc` (`command_nodes.TURBOFILES`); a package script that runs `turbo … test` (`premap/npm_tests.py`) |
| `build-tools.json` gate | none: the source is offered on every project and runs where a root configuration exists |

A root configuration is a `turbo.json` or `turbo.jsonc` that does not extend `//` and declares at least one task.
`turbo.json` wins over `turbo.jsonc` in the same folder.

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host | `command_nodes._turbo` reads the task names, lines and `dependsOn` of `tasks` (v2) or `pipeline` (v1) with the tree-sitter `json` grammar | static command nodes `npx --no turbo run <task>` |
| 4 `find_modules` | host | `npm_tests.py` finds package scripts that run a `turbo … test` | `tests` with runner `turbo`; `turbo watch` counts as a run that never ends |
| 4 `find_modules` | container | `premap/turbo.py` asks Turborepo to resolve the declared tasks without running them | `command_files`, `builds`, `starts`, `tests` |
| 5 `link_calls` | container | as the [family](families/js-monorepos.md#indexing) | |
| 7 `run_and_observe` | container | recorded tests as the [family](families/js-monorepos.md#recorded-tests-run-live-never-from-the-cache); builds and starts with `TURBO_ENV` | observed call sites, run logs |

What the model states from the dry run:

- a node per declared task on the root configuration, at the task's line;
- a node `turbo:<taskId>` on the `package.json` of each package that has the task, at the line of
  `scripts.<task>`, with `needs` from the task's resolved `dependencies`;
- `builds`: a `build` task that is not persistent;
- `starts`: a persistent `dev`, `start` or `serve` task whose script starts a process (`npm_start._is_start`),
  mode `dev` for `dev` and `serve`, `start` for `start`, with the port the script names;
- `tests`: a `test` task that is not persistent, runner `turbo-run`, where it depends on other tasks (`^build`: Turbo
  builds them first) or no earlier source states its package's `test` script: where `npm-tests` reads that script and
  the task depends on nothing, the suite runs once, through that script;
- a `tests_run_elsewhere` gap on each command whose suites those runs run, which step 7 does not run again unless
  it starts Playwright or Bun ([JavaScript monorepos](families/js-monorepos.md)): the
  package's `test` script where `turbo-run` runs it, and a root script whose only command is a Turborepo run
  (`npm-tests` runner `turbo`, no `pre` or `post` script) where Turborepo's dry run of that command lists only `test`
  tasks the dry run of the declared tasks lists, each of which then runs on its own, and the tasks they depend on
  (followed through a `<NONEXISTENT>` task, whose dependencies Turborepo still runs), and gives them no arguments
  (`cliArguments`). A root script that runs anything beside them (`turbo run test && playwright test`, `turbo run test
  test:integration`), or whose tasks Turborepo gives the arguments after its `--` (`turbo run test -- --coverage`),
  runs as written: the tasks' own runs do not get them;
- a task whose command is empty or `<NONEXISTENT>`, or whose directory leaves the workspace, is skipped.

The source states no `units` and no `workspace`: those come from the package manager
([Node family](families/node.md)).

## Commands Daodan runs

Step 4, one per root configuration, in its folder, with `TURBO_TELEMETRY_DISABLED=1 npm_config_offline=true`, and
one per stated script of that folder whose only command is a Turborepo run, with that run's words and `--dry=json`
before their `--` (Turborepo hands what follows to the tasks, and lists it as their `cliArguments`); where Turborepo
gives no answer to it, the script is a `model_failed` gap and runs as written:

```sh
./node_modules/.bin/turbo run <task>... --dry=json
./node_modules/.bin/turbo <the script's words after turbo, up to --> --dry=json [-- <what it passes to the tasks>]
```

Calls recorded in nodes, `builds`, `starts` and `tests`:

```sh
npx --no turbo run <task>      # root configuration
npx --no turbo run <taskId>    # a package's task, e.g. web#build
```

Step 7, a recorded test of runner `turbo-run`:

```sh
NODE_OPTIONS="--require /daodan/state/in/javascript_record.js" sh -c 'exec npx --no turbo run <taskId>'
```

A recorded test of runner `turbo` is the package's script: `npm run <script>`.

## Progress

[`events`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[`--json`](https://turborepo.dev/docs/reference/run) (Turborepo 2.9, experimental) says which task writes a line, and never
that one has finished. The tasks to run are in `--dry=json`, which step 4 already reads.

## Code

- [`daodan/core/premap/turbo.py`](../../../daodan/core/premap/turbo.py) (`turbo@daodan/premap/v6`).
- [`daodan/core/premap/command_nodes.py`](../../../daodan/core/premap/command_nodes.py): `_turbo`, `TURBOFILES`.
- [`daodan/core/premap/npm_tests.py`](../../../daodan/core/premap/npm_tests.py) checks runner `turbo` and its watch mode.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["turbo"]`, whose `PATH`
  includes Corepack's folder.
- [`daodan/core/preparation/node.py`](../../../daodan/core/preparation/node.py): `TURBO_ENV`.
- [`daodan/core/dynamic/javascript.py`](../../../daodan/core/dynamic/javascript.py): `UNREACHED["turbo"]`.

## Limits and known gaps

- `model_failed`: `turbo run --dry=json` exited non-zero or printed no task list. The detail carries the status and
  the end of the output.
- `nothing_recorded`: Turborepo before 2.1.0 does not read `TURBO_ENV_MODE=loose`, and a script may pass
  `--env-mode=strict`; either keeps the recorder's variables from the tests. A run of runner `turbo` says so
  (`UNREACHED["turbo"]`); a run of runner `turbo-run` carries the generic cause.
- A package task with no `scripts.<task>` key has `line: None`, and that `package.json` listing is `partial`.
- The model reads only tasks the root configuration declares. Reason for the dry run in place of `turbo query`:
  [Model monorepo tasks with the project's own Nx and Turborepo](../../adr/2026-12-11-model-monorepo-tasks-with-the-projects-own-nx-and-turborepo.md).

## Tests

- [`tests/test_codebase_map_premap_turbo.py`](../../../tests/test_codebase_map_premap_turbo.py),
  [`tests/test_codebase_map_dynamic_javascript.py`](../../../tests/test_codebase_map_dynamic_javascript.py),
  [`tests/test_codebase_map_preparation.py`](../../../tests/test_codebase_map_preparation.py).
- With the real tools, in a [real proof](../../development.md#real-proofs):
  [`tests/test_real_monorepo_build_tools.py`](../../../tests/test_real_monorepo_build_tools.py).
- Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/javascript-and-python.md)
  (`results/lotto2-turbo-tsc-bun.json`, `results/monorepo-turbo-verified.json`).
