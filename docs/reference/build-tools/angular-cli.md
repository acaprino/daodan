# Angular CLI

The Angular CLI (`ng`) builds, serves and tests the projects of an Angular workspace, declared in `angular.json`.
Family: [Node.js](families/node.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | static read of `angular.json`; model in the container with the project's own `@angular-devkit/core`; command nodes for every target and configuration; restore as the family; step 5 template events with the project's `@angular/compiler`; step 6 index as the family; step 7 builds, `ng serve` and recorded `ng test` |
| Official site | [angular.dev](https://angular.dev/), [workspace configuration](https://angular.dev/reference/configs/workspace-config) |
| Pinned version | none: the packages the project installs (`@angular/cli`, `@angular-devkit/core`, `@angular/compiler`). Daodan's source is `angular-workspace`, `daodan/premap/v2` (`VERSION` in `daodan/core/premap/angular_workspace.py`) |
| Trigger files | `angular.json`, `.angular.json` (`FILES`); for step 5, the stack names `angular` and a `package.json` declares `@angular/core` or `@angular/compiler` |
| `build-tools.json` gate | none: the source is offered on every project and runs where a workspace file exists |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host | `build_units._angular` reads the workspace file | units `angular-workspace` and `angular-project` |
| 4 `find_modules` | container | `angular_workspace.mjs` calls `workspaces.readWorkspace` of the project's `@angular-devkit/core`, over a host object that reads files and refuses every write, after the family's restore | `starts`, `builds`, `tests`, `command_files` |
| 5 `find_entry_points` | container | `angular_templates.mjs` parses the templates with the project's `@angular/compiler` and asks its template type-checker which method a call reaches ([step 5](../../architecture/steps/05-find-entry-points.md)) | template events and what they call |
| 6 `link_calls` | container | as the [family](families/node.md#index-step-6-scip-typescript) | |
| 7 `run_and_observe` | container | the emitted commands run as Node commands (`npx`); `ng test` runs as written under the family's recorder | build and start outcomes, observed call sites |

What the model states, per project of the workspace:

- `starts`: the `serve` target, mode `dev`, with `options.port` where the workspace writes an integer.
- `builds`: the `build` target.
- `tests`: one entry per workspace that has a `test` target in any project, runner `ng`, run in the workspace's
  folder. The CLI runs the target in every project that has it.
- `command_files`: a node `<project>:<target>` per target and `<project>:<target>:<configuration>` per
  configuration, at the line of its key under `architect` or `targets`.

## Commands Daodan runs

Step 4, one per workspace folder (container least memory 3 GB):

```sh
daodan-angular-workspace        # exec node /daodan/state/tools/angular_workspace.mjs
```

Step 5, per folder with templates:

```sh
daodan-angular /daodan/state/in/angular-jobs-<n>.json
timeout --kill-after=10 <seconds> daodan-angular --types /daodan/state/in/angular-jobs-<n>.json
```

Commands the model emits (`npx --no` installs nothing: the CLI is the one the project installed):

```sh
npx --no ng serve --project <name>
npx --no ng build --project <name>
npx --no ng test --watch=false
npx --no ng run <project>:<target>
npx --no ng run <project>:<target>:<configuration>
```

## Code

- `daodan/core/build_units.py`: `_angular`.
- `daodan/core/premap/angular_workspace.py`, `angular_workspace.mjs`: the workspace model.
- `daodan/core/entry_points/angular.py`, `angular_templates.mjs`: the templates.
- `daodan/core/container_runner.py`: `TOOLS["angular-workspace"]`, `TOOLS["angular"]`.
- `daodan/core/dynamic/javascript.py`, `runner.py`: the recorded `ng test`, builds and starts.

## Limits and known gaps

- `model_failed`: the script's answer is not its JSON. Its exit code says why: 3, `@angular-devkit/core` resolves
  neither from the folder nor through its `@angular/cli`; 4, the installed one exports no
  `workspaces.readWorkspace`; 5, the reader refused the workspace.
- The start's port is the one the workspace writes, never the CLI's default.
- A workspace on Yarn's Plug'n'Play has no `node_modules/.bin`, so `npx --no ng` finds no CLI: the start is an
  `app_not_started` gap with the log.
- A `test` script of `package.json` that calls `ng test` is a second `tests` entry, from `npm-tests`.

## Tests

- `tests/test_codebase_map_premap_angular.py`, `tests/test_codebase_map_container_runner.py`.
- `tests/test_codebase_map_dynamic_app.py`.
- `tests/test_real_package_build_tools.py`.
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md).
