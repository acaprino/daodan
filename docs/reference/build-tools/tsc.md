# TypeScript (`tsc`)

`tsc` is TypeScript's official compiler and type checker, configured by `tsconfig*.json`.
Family: [Node.js](families/node.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | [5/5](README.md#support-scale) |
| Capabilities | each `tsconfig*.json` resolved by `tsc --showConfig` in the container; command nodes `build`, `typecheck`, `compile`; `builds` for project references; restore as the family; step 5 index with scip-typescript; step 7 through the family's recorder |
| Official site | [typescriptlang.org](https://www.typescriptlang.org/), [`tsc` CLI options](https://www.typescriptlang.org/docs/handbook/compiler-options.html) |
| Pinned version | the project's own `node_modules/.bin/tsc` first; fallback `typescript@6.0.3` (`VERSION` in `daodan/core/premap/tsc.py`, which `TOOLS["tsc"]` in `daodan/core/container_runner.py` installs). The index is `@sourcegraph/scip-typescript` `0.6.2` (`VERSION` in `daodan/core/indexers/typescript.py`) |
| Trigger files | every `tsconfig*.json` of the snapshot |
| `build-tools.json` gate | `typescript` enables `tsc` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | container | `tsc --showConfig` per tsconfig, after the family's restore and lifecycle scripts, so an `extends` into `node_modules` or into a generated file resolves; TypeScript's `getPathsBasePath` for every tsconfig in one `node -e` (`BASES`) | per unit `config.tsconfig`, `config.paths`, `config.references`; `builds`; `command_files` |
| 5 `link_calls` | container | as the [family](families/node.md#index-step-5-scip-typescript), with what the model states | `scip-typescript-0.scip`, `.unbound.jsonl` |
| 7 `run_and_observe` | container | a `builds` entry is a module's build; tests and starts as the [family](families/node.md#tests-and-apps-step-7) | build logs |

What the model states:

- A tsconfig belongs to the unit of its nearest folder that holds a `project.json` (`nx-project`), a `deno.json`
  or `deno.jsonc` (`deno-project`) or a `package.json` (`npm-package`).
- `config.tsconfig` lists the unit's files: the folder's `tsconfig.json`, then the references it names, then the
  others. `config.references` holds references outside the unit.
- `config.paths` merges the aliases; a target is resolved against the folder TypeScript itself resolves them from
  (`getPathsBasePath`): `baseUrl`, else the folder of the tsconfig whose `paths` TypeScript keeps along `extends`, also
  one the snapshot does not hold (a later entry of an array overrides an earlier one, the file itself all).
- A `tsconfig.json` with references gives a `builds` entry `npx --no -- tsc -b`.
- Each shown tsconfig is one command node: `build` where it has references; else `typecheck` where `noEmit` is
  set, else `compile`. A file other than `tsconfig.json` adds its name (`build:tsconfig.app.json`).

What the index takes from it (`typescript.structure`): the roots to restore, the tsconfig a root without one
extends, each unit's aliases, and the folder of each package another reaches by name.

## Commands Daodan runs

Step 4, one per tsconfig, in its folder (container least memory 3 GB). `tsc` is Daodan's wrapper
`/daodan/state/tools/bin/tsc` (`TSC_WRAPPER`): it runs the first `node_modules/.bin/tsc` found from the folder up
to `/work`, else the fallback. Then one `node -e` from the root, over every tsconfig, loads the same TypeScript
(the first `typescript` found from the tsconfig's folder up, else the fallback) and prints, for each, the folder
`getPathsBasePath` gives, reading no file list.

```sh
npm install -g --prefix /daodan/state/tools/npm --ignore-scripts --no-audit --no-fund --loglevel=error typescript@6.0.3
tsc --showConfig -p <tsconfig file name>
node -e <BASES> <tsconfig path>...
```

Command nodes and builds the model emits:

```sh
npx --no -- tsc -b
npx --no -- tsc -b <name>
npx --no -- tsc --noEmit -p <name>
npx --no -- tsc -p <name>
```

Step 5, beside the family's commands, where a tsconfig extends a file under `.svelte-kit` or `.nuxt` (`GENERATORS`),
in that folder and for at most 600 s:

```sh
npx --no -- svelte-kit sync
npx --no -- nuxt prepare
```

Before the indexer, `typescript_config.js` reads the run's configuration with the TypeScript scip-typescript runs on.
scip-typescript `0.6.2` indexes no file when the configuration has any error, where `tsc` reports it and reads on. With
an error, the script prints it and writes the configuration as TypeScript could read it (the function behind
`tsc --showConfig`). Without one, the configuration is left as it is.

**Example.** The shop's `tsconfig.json` extends `./.nuxt/tsconfig.json`, which git does not hold. Daodan runs
`nuxt prepare` after the install, and the file is there. Where Nuxt cannot run, the shop is still indexed without that
file. TypeScript is `partial`, and `config_not_generated` names the file and the command.

**Example.** A tsconfig of the shop has an option of a newer TypeScript. Every file is indexed without that option, and
`manifest_unreadable` gives TypeScript's own error.

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

`tsc` says nothing for each file, and the lines of
[`tsc -b --verbose`](https://www.typescriptlang.org/docs/handbook/project-references.html) are messages for people.

## Code

- `daodan/core/premap/tsc.py`: `commands`, `read`, `BASES`, `tsconfig_extends` (the index's `_extending`), `CLI`.
- `daodan/core/container_runner.py`: `TOOLS["tsc"]`, `TSC_WRAPPER`.
- `daodan/core/indexers/typescript.py`: `structure`, `_tsconfig`, `_aliases`, `_extending`, `generator`,
  `_unread`, `missing`.
- `daodan/core/indexers/typescript_types.py`, `typescript_config.js`, `typescript_unbound.js`, `components.py`: type
  packages, the configuration as TypeScript reads it, the checker's pass, Vue and Svelte components.
- `daodan/core/premap/npm_start.py`: `NOT_STARTS` (a script that only runs `tsc` or `vue-tsc` is no start).

## Limits and known gaps

- `model_failed`: `tsc --showConfig` refused a tsconfig (for example an `extends` no restore brought).
- `model_partial`: TypeScript gave no folder for a tsconfig's `paths` (its error, if any, in the detail): its aliases
  are not stated.
- `config_outside_units`: no `package.json`, `deno.json` or `project.json` above the tsconfig.
- `alias_ambiguous`: two units give one alias different targets; the one program keeps all, and an import resolves
  to the first target that holds the file.
- `config_not_generated`: a tsconfig extends a file TypeScript could not read in the index (`TS5083`) and no
  install step wrote. Daodan runs the generators of `.svelte-kit` and `.nuxt` only.
- `manifest_unreadable`: any other error TypeScript finds in the configuration. The index holds every file without
  what that part states. Both gaps keep the language `partial`.
- The index generates its own `tsconfig.json`: every JS/TS file in one program with `allowJs`, `checkJs` off,
  `noEmit`, `skipLibCheck`. Node's types are named in a `references.d.ts` the generated tsconfig includes, and
  `@types/<package>` is added for a declared package that ships no types.
- A `.d.ts` beside a `.ts` or `.tsx` of the same name has no document: TypeScript keeps the latter.

## Tests

- `tests/test_codebase_map_premap_tsc.py`, `tests/test_codebase_map_container_runner.py`.
- `tests/test_codebase_map_premap.py` replays TypeScript's answers for `tsc_alias`
  (`tests/fixtures/premap/outputs/tsc_alias.json`), and fails on a recording at another `VERSION`. When the commands
  or `VERSION` change, run `tests/fixtures/premap/outputs/record.py tsc tsc_alias` in a container (its image
  waits for its [conversion](../../backlog.md#8-prove-che-aspettano-la-conversione-da-modal)): `container_runner.TOOLS["tsc"]` installs `VERSION` itself.
- `tests/test_codebase_map_indexers_ts_py.py`, `tests/test_codebase_map_components.py`.
- `tests/test_real_package_build_tools.py`.
- Measures on real projects: [`benchmarks/tool-coverage`](../../../benchmarks/tool-coverage/javascript-and-python.md).
