# Angular CLI

The Angular CLI (`ng`) builds, serves and tests the projects of an Angular workspace, declared in `angular.json`.
Family: [Node.js](families/node.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | Workspace and target discovery with the project's own `@angular-devkit/core`, command nodes, restore, template events with `@angular/compiler`, indexing, builds, `ng serve` and recorded `ng test` |
| Official site | [angular.dev](https://angular.dev/), [workspace configuration](https://angular.dev/reference/configs/workspace-config) |
| Pinned version | The project installs `@angular/cli`, `@angular-devkit/core` and `@angular/compiler`. Daodan's source is `angular-workspace`, `daodan/premap/v3` (`VERSION` in `daodan/core/premap/angular_workspace.py`) |
| Trigger files | `angular.json`, `.angular.json` (`FILES`); for step 6, the stack names `angular` and a `package.json` declares `@angular/core` or `@angular/compiler` |
| `build-tools.json` gate | none: the source is offered on every project and runs where a workspace file exists |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | container | `angular_workspace.mjs` calls `workspaces.readWorkspace` of the project's `@angular-devkit/core` after the family's restore | `angular-project` units, workspace membership, `starts`, `builds`, `tests`, `command_files` |
| 5 `link_calls` | container | as the [family](families/node.md#index-step-5-scip-typescript) | |
| 6 `find_entry_points` | container | `angular_templates.mjs` parses the templates with the project's `@angular/compiler` and asks its template type-checker which method a call reaches ([step 6](../../architecture/steps/06-find-entry-points.md)) | template events and what they call |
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

Step 6, per folder with templates:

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

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), not returned yet.

The tests only. The total comes from the runner the project's test target uses, one Angular project at a time:

- **Vitest.** [`ng test --reporters <path>`](https://angular.dev/cli/test) (documented from Angular 21) takes a reporter
  of [Vitest's](../languages.md#progress-of-the-tools-without-a-card). The unit is `files`. The option takes the place of
  the project's reporters, which must be named again.
- **Karma with Jasmine.** A [Jasmine reporter](https://jasmine.github.io/tutorials/custom_reporter) knows the specs
  defined and hears each one end. The unit is `tests`. It needs a Karma configuration of Daodan's that loads the project's.

`ng build` says nothing to a program: `--progress` draws on the console.

## Code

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
