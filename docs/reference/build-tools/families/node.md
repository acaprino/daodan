# Node.js family

> **Level:** L4 reference. **Read first:** [Build tools](../README.md), [How Daodan works](../../../overview/how-daodan-works.md).

This page states once what the Node.js tools share: [npm](../npm.md), [pnpm](../pnpm.md), [Yarn](../yarn.md),
[Bun](../bun.md), [TypeScript (`tsc`)](../tsc.md) and [Angular CLI](../angular-cli.md). Each card holds only its
tool's differences. The task runners of a JavaScript monorepo (Nx, Turborepo, Lerna) have their own page:
[JavaScript monorepos](js-monorepos.md).

Every command of the project named here runs in Daodan's container, never on the host
([Container and egress](../../../architecture/services/container-and-egress.md)). Gap identifiers are explained in
[Gap kinds](../../gap-kinds.md).

The problems met with these tools, the rule that holds today and the tests to run when one changes are in the
[tool playbook](../../tool-playbook.md#node-and-its-package-managers).

## Recognition (step 3)

[Step 3](../../../architecture/steps/03-recognize-stack.md) names the build tools of the project. The file
`daodan/data/build-tools.json` maps each name to the step 4 sources that model it:

| Stack name | Step 4 sources it enables |
|---|---|
| `nodejs`, `npm`, `pnpm`, `yarn`, `bunsh` | `npm`, `npm-files`, `npm-tests`, `npm-start` |
| `typescript` | `tsc` |

Step 3 also reads, on the host, the releases of `pnpm-lock.yaml`, `yarn.lock`, `bun.lock` and the lockfiles of npm 6
([`lockfiles`](../../../architecture/steps/03-recognize-stack.md#lockfiles)). pnpm's and npm's say who needs each package,
Yarn's and Bun's do not. For npm 7 and later Mercury gives the releases, and `npm-files` who needs them.

A source this file names runs only when the stack found one of its tools. A source it does not name is offered on
every project: `angular-workspace` (which asks for a command only where a workspace file is), `mercury-manifests`,
`mercury-yarn` and the static module graph are such sources (`daodan/core/premap/__init__.py`, `BUILD_TOOLS` and `_chosen`).

## Model (step 4)

[Step 4](../../../architecture/steps/04-find-modules.md) builds the model from these sources. "Host" means the
source reads files and runs nothing of the project.

| Source | Where | What it states |
|---|---|---|
| module graph (`daodan/core/build_units.py`) | host | pnpm workspace declarations and named standalone Nx projects outside an Nx workspace |
| `npm` (`premap/npm.py`) | container | the selected manager's package units, membership, edges and entry files. npm can also confirm script nodes |
| `npm-files` (`premap/npm_lock.py`) | host | dependency names and version declarations, catalogs, descriptions, file links, registry URLs and install script warnings |
| `npm-tests` (`premap/npm_tests.py`) | host | the `tests` entries: the `test` script and the runner it names |
| `npm-start` (`premap/npm_start.py`) | host | the `starts` and `builds` entries of the `dev`, `start` and `build` scripts, Electron and Tauri apps |
| `tsc` (`premap/tsc.py`) | container | each `tsconfig*.json` as TypeScript resolves it ([tsc](../tsc.md)) |
| `angular-workspace` (`premap/angular_workspace.py`) | container | the projects and targets of an Angular workspace ([Angular CLI](../angular-cli.md)) |
| `mercury-manifests` (`premap/mercury_manifests.py`) | host | the stated toolchains (Node, Bun, `packageManager`) |
| `mercury-yarn` (`premap/mercury_yarn.py`) | container | the `yarn.lock` check ([Yarn](../yarn.md)) |

**Fast scan.** The map opens with package declarations and scripts. Package units, npm links, Lerna membership,
Nx workspace projects and Angular projects wait for their tools in the container. A `model_not_run` gap identifies
each pending source. The `node_declarations` facet stores descriptions, local dependency paths, the manager of the lockfile and registry
origins by folder. When a model supplies the package, its unit receives the folder's metadata.

**Workspace evidence.** The model asks each root's manager once. [Yarn](../yarn.md),
[pnpm](../pnpm.md) and [Bun](../bun.md) supply their own membership and local link evidence.
A `workspace:` request stays local even if no target is proven. Missing or ambiguous evidence
leaves a gap. Preparation still needs candidate restore roots before any model can run.
A glob in a restore plan cannot establish membership.
An [independent package](../../../concepts/modules.md) outside the returned membership can still
be a technical module. Its unit records `config.independent` and the model gap remains visible.
For pnpm only the project's lock document supplies links. The optional environment document
installs the manager and its configuration.

**Runner of a script.** `npm_start.runner` gives each package the manager that runs its scripts: the one of the
nearest lockfile in the folder or above it (`pnpm-lock.yaml`, `yarn.lock`, `bun.lock`, `bun.lockb`,
`package-lock.json`, `npm-shrinkwrap.json`, which [npm 12 no longer reads](../npm.md)), then a pnpm workspace declaration, then the nearest `packageManager` field. Plain packages default to npm. The
command is `<runner> run <script>`.

**Scripts are read from their syntax tree.** `npm-start` and `npm-tests` read Bash commands and their arguments
with tree-sitter (`premap/shell.py`). A missing grammar or syntax error leaves a gap at the script. Quoted
arguments stay whole. `npm-start` takes a port only from a literal (`--port N`, `--port=N`, `-p N`, `PORT=N`). It sets
`needs_build` for `next start`, `nuxt start`, `vite preview`, `astro preview`, and for `node` run on a file the
snapshot does not hold. Gaps: `no_start_command`, `build_command_missing`, `shell_grammar_unavailable`.

**Test scripts.** `npm-tests` recognises Jest, Vitest, Mocha, `node --test`, `bun test`, Turborepo, Lerna and
Playwright in the `test` script, and follows a script that runs another script of the package up to three levels.
A runner that only the package's other scripts start is one more entry, from the script that does not watch; where
every such script watches, none is proposed. A script watches only by an explicit flag (`--watch`, `--watchAll`,
Vitest's `-w` or `--ui`, `--inspect-brk`): the observer runs with `CI=true`, under which bare `vitest`, `vitest watch`
and `react-scripts test` run once. Gaps: `tests_not_declared`, `test_script_placeholder`.

## Node choice and pin

Daodan's own Node is pinned in `daodan/core/preparation/node.py`: `VERSION = "24.22.3"`, downloaded from
`nodejs.org` and verified by SHA-256 (`NODE`), unpacked to `/daodan/state/tools/node`. npm and npx are the ones
this Node ships for Daodan's own tools.

For project commands, mise installs Node, Bun and npm as needed. Each tool gets the release allowed by the
nearest declaration, or the latest stable release if there is none. npm is resolved separately when the project
declares `packageManager` or `engines.npm`, or when Node itself has no declaration; when the project constrains
Node without stating an npm version, Daodan keeps the npm shipped with that declared Node release
([ADR](../../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)):

- A whole or partial version and a name (`lts`, `lts/iron`, `latest`) go to mise as written. nvm's `node`, `stable`
  and `lts/*` become mise's `latest`, `latest` and `lts` (`NVM`). `current` of `actions/setup-node` is `latest` too.
- A range (`engines` `>=20`, `^1.1`, `20.x`) becomes the newest release of `mise ls-remote <tool>` that npm's own
  `semver` admits, judged on Daodan's Node in the container (`newest`); mise installs that release. A version or a name
  of the same tool beside the range is installed instead, and [must satisfy it](../mise.md#project-toolchains).

- `toolchains_at` takes, for each folder, the nearest declaration of each tool; at the same depth a native file
  wins over a Dockerfile.
- `plan_runtime` builds, for step 7's builds, tests and starts, one scope per folder: the `bin` directory of the
  versions, names and ranges it states (`/daodan/state/tools/node-env/<n>/bin`, one per distinct set of them), the
  manager that restores it, the pnpm version, and the declarations to verify. An image tag that names
  no release produces a gap. It never authorizes selecting another release.
- `verify` is the check a restore passes before it installs, and a module before its build, tests and start: no failed
  restore, each required tool installed, each declared range satisfied (judged by npm's own `semver`), and `lts` or
  `lts/<name>` matched against `process.release.lts`. A second version or name of one tool for one folder fails the
  check. A failed check is `restore_failed` in a restore and `module_environment_failed` in a module. In a restore it says
  which request is not met, the files that state it and the folder.
  A name that the choice passed over for a number is not asked for. **Example.** The shop's workflows ask for Node 20 and
  its `.nvmrc` for `lts/hydrogen`, which is Node 18. Daodan installs Node 20 and restores the packages.
- A request mise cannot install, and a range no release satisfies, is a `toolchain_unavailable` gap.

**Example.** Cedar prepares stock data with Bun before the shop starts. A second folder
uses a different Bun release. Each selected CI step sees the tools of its own folder.

The app runner gives each CI shell the [prepared tools](../../../../benchmarks/module-runtime/README.md#the-ci-shell-in-the-module-environment)
for the exact working directory of that step. A missing scope, a conflicting toolchain
or an explicit step setting for `PATH`, `COREPACK_HOME` or `COREPACK_DEFAULT_TO_LATEST`
leaves the shell unchanged. A step in the repository root cannot borrow a child folder's tools.

scip-typescript runs on Daodan's Node. The TypeScript analyzer uses the prepared project runtime for
restores and reads the selected Node major for `@types/node` when the declaration leaves it open.

## Corepack

pnpm and Yarn run through Corepack (`COREPACK_MANAGERS`). The preparation installs it once
(`COREPACK_INSTALL`) and sets `COREPACK_ENABLE_DOWNLOAD_PROMPT=0` (`COREPACK`):

```sh
npm install -g --prefix /daodan/state/tools/corepack --engine-strict --no-audit --no-fund --loglevel=error "corepack@>=0.31.0 <=0.36.0"
```

Corepack reads the manager's version from `packageManager` (or `devEngines.packageManager`) of the folder or a
folder above it. For step 7, `corepack_prepare` puts the managers on the path and probes each in its folder:

```sh
corepack enable --install-directory /daodan/state/tools/bin <pnpm|yarn ...>
( cd /work/<root> && <manager> --version )
```

Without a nearest Corepack declaration naming that manager, the [pnpm](../pnpm.md) and [Yarn](../yarn.md)
specialists honor an exact `engines.pnpm` / `engines.yarn`. Unversioned pnpm uses `pnpm@9` when
`pnpm-lock.yaml` is in format 6.0, which pnpm 10 and later refuse, and `pnpm@latest` otherwise. Unversioned
Yarn uses `yarn@1` when `yarn.lock` carries Yarn Classic's `# yarn lockfile v1` header without `.yarnrc.yml`,
and `yarn@latest` otherwise. An independent nested folder whose manager differs from an ancestor's
`packageManager` runs in its own `COREPACK_HOME` with `COREPACK_ENABLE_STRICT=0`.

## Restore, then lifecycle scripts

Dependencies are restored in the preparation, without the packages' lifecycle scripts; the scripts run afterwards
in a phase of their own, with the manager's own `rebuild`
([ADR: install without lifecycle scripts](../../../adr/2026-11-28-install-node-packages-without-lifecycle-scripts-then-rebuild.md),
[ADR: restore in the preparation](../../../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)).
The commands are the `RESTORES` table of `preparation/node.py`; each card quotes its row.

**Where a restore runs** (`node_prepare`):

1. A restore root is a folder with a `package.json` that has no other such folder above it, or that has a
   lockfile of its own, unless a workspace root above it names it.
2. The manager is the one of the folder's lockfile. Without a lockfile it is the one `packageManager` names, run
   unlocked, else npm.
3. A folder with a local dependency that leaves the copy (`file:`, `link:`, `portal:`, a path) is not restored:
   `local_dependency_refused`. Daodan reads these from `package.json`, `package-lock.json` and `pnpm-lock.yaml`
   (`local_entries`), and from `yarn.lock` in the container ([Yarn](../yarn.md)).
4. A folder with declared dependencies that no restore and no workspace covers is a `restore_failed` gap
   ("no workspace above names this folder").

**Lifecycle scripts.** `rebuild_line` runs the manager's `rebuild` in each restored folder under
`timeout 600` (`base.LIMIT`). A script that downloads gets no proxy setting: it reaches the run's proxy like any
program ([example](../../../architecture/services/container-and-egress.md#forwarding-rules)).

**Network.** The preparation reaches `registry.npmjs.org` and `registry.yarnpkg.com` (`NODE_REGISTRIES`), the hosts
a manager's row names, and mise's hosts for a stated toolchain.

**Gaps of the restore.**

| Gap | Cause |
|---|---|
| `restore_failed` | the install command ended with an error (the log's error lines are the detail), or no restore covers the folder |
| `generation_failed` | a lifecycle script failed, or outlasted its limit: then the detail starts with "stopped after 600 s" |
| `toolchain_unavailable` | Node, Corepack, a manager's version or a tool could not be installed |
| `local_dependency_refused` | a local dependency outside the copy |
| `lifecycle_scripts_not_run` | Bun only ([Bun](../bun.md)) |
| `host_unreachable` | steps 5 and 7: the failed restore's detail names a host the project declares |

## Shared seed volumes

Within one analysis the Node restore runs once and every consumer copies it (`daodan/core/node_preparation.py`):

- The pipeline opens the session (`node_preparation.analysis`, from `daodan/core/pipeline/__init__.py`).
- `options` turns a planned restore into a `node_restore` request: Node's install, the restore script, the
  lifecycle script, the inputs and the hosts.
- `clone` keys the request by a SHA-256 of the project path, the digest of the copied checkout, the engine, the
  image, the request and the visibility. The first consumer with that key runs `_seed` under a lock.
- `_seed` creates two engine volumes, `daodan-work-<token>` and `daodan-state-<token>`, behind its own proxy, and
  runs the phases `own`, `tools`, `node-restore` and, when the restore succeeded, `node-generate`. The last three
  write `node-restore.log`. The seed is marked ready only when the phases left no gap.
- Each consumer then runs the phase `clone-node` with no network: it mounts the two volumes read-only and copies the
  checkout and the state (all but `tools` and `in`) into its own volumes. Each consumer installs its own tools at
  their pinned versions.
- The session's end removes the volumes.

The restore is not shared, and runs in the consumer's own preparation, when there is nothing to restore, outside an
analysis session, when a Bun restore is planned, or when the run has CI variables, or CI services with steps,
beside it.

Consumers are the step 4 tools with `"restores": "node"` in `container_runner.TOOLS` (`tsc`, `angular-workspace`,
`nx`, `lerna`, `turbo`), the step 6 extractors (`next`, `react-router`, `nuxt`, `sveltekit`, `angular`, `astro`),
the scip-typescript index, the JavaScript recorder, and step 7's builds and starts.

## Workspaces

- npm and Yarn: the `workspaces` field of `package.json` (a list, or its `packages` list). pnpm: the `packages`
  list of `pnpm-workspace.yaml` (`_workspaces`). A pattern starting with `!` excludes.
- A member a root names is installed by the root's restore; it is not a restore root of its own.
- The `npm` source states a `workspace` fact only from a lockfile ([npm](../npm.md)).
- For the index, each member of a workspace whose tool is `npm`, `pnpm`, `yarn`, `lerna` or `nx`, and each unit
  another depends on, is mapped by its package name to its folder in the generated `paths`.
- Lerna's bootstrap and the Nx and Turborepo environments are on [JavaScript monorepos](js-monorepos.md).

## Index (step 5): scip-typescript

[Step 5](../../../architecture/steps/05-link-calls.md) indexes JavaScript, TypeScript, Vue and Svelte with
`@sourcegraph/scip-typescript`, pinned as `VERSION = "0.6.2"` in `daodan/core/indexers/typescript.py`
(`NEEDS_CONTAINER = True`; unit kinds `npm-package` and `nx-project`).

Preparation (limit 3600 s), in order: Daodan's Node; the indexer and the Vue tool, both on that Node; the stated Node;
the project's restore and lifecycle scripts; the framework generators; the missing type packages.

```sh
npm install -g --prefix /daodan/state/tools/npm --ignore-scripts --no-audit --no-fund --loglevel=error @sourcegraph/scip-typescript@0.6.2
python3 /daodan/state/scip-typescript/typescript_types.py /work <node major> /daodan/state/types <roots...>
```

Execution (limit 3 hours), behind the run's proxy:

```sh
/daodan/state/tools/node/bin/node /daodan/state/scip-typescript/typescript_config.js /work <scip-typescript>
NODE_OPTIONS=--max-old-space-size=<heap> /daodan/state/tools/node/bin/node <scip-typescript> index --cwd /work --output /daodan/out.part/index.scip --no-progress-bar
mv /daodan/out.part/index.scip /daodan/out/index.scip   # only after exit code 0
NODE_OPTIONS=--max-old-space-size=<heap> timeout -k 30 900 /daodan/state/tools/node/bin/node /daodan/state/scip-typescript/typescript_unbound.js /work <scip-typescript> > /daodan/out/unbound.jsonl
```

- One program holds every JS/TS file of the project. A generated `tsconfig.json` replaces the project's root one,
  which is renamed `tsconfig.project.json` and extended. What TypeScript cannot read of it costs that part, not the
  index ([tsc](../tsc.md)).
- A Yarn Plug'n'Play folder is laid out in `node_modules` for the index only ([Yarn](../yarn.md)).
- Vue components go through `@vue/language-core`: the project's own, else Daodan's pin
  `@vue/language-core@3.3.14` (`components.PIN`). Svelte components are turned by scip-typescript itself.
- Outputs: `scip-typescript-0.scip` and, beside it, the checker's pass `.unbound.jsonl`.
- The index is read when scip-typescript ended with code 0, also when the container was cut later, in the checker's
  pass: that pass is then `checker_not_run`.
- Gaps of its own: `alias_ambiguous`, `config_not_generated`, `manifest_unreadable`, `checker_not_run`, `build_edited`,
  plus the restore's.

Details of the generated tsconfig, type packages and generators are on the [tsc](../tsc.md) card. Versions in use
are owned by [Languages and tools](../../languages.md).

## Tests and apps (step 7)

[Step 7](../../../architecture/steps/07-run-and-observe.md) runs the project's own commands
([ADR: exact recorders](../../../adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)).

**The JavaScript recorder** (`daodan/core/dynamic/javascript.py`, observer `dynamic-record-javascript`):

- Daodan's script `javascript_record.js` is preloaded through `NODE_OPTIONS`, so it starts before any project code
  in every process and thread. It prints code with `@babel/core@7.29.7` (`BABEL`), installed from npm without
  install scripts.
- It runs the `tests` entries whose runner is one of `jest`, `mocha`, `node:test`, `npm`, `vitest`, `turbo`,
  `lerna`, `playwright`, `bun` (`test_runners.JAVASCRIPT_RUNNERS`). The recorder uses the
  [manager of the restore](../../../adr/2026-12-22-run-recorded-package-tests-with-the-restore-manager.md)
  for that package. A workspace member inherits its owner's manager. Explicit commands retain their arguments.
  For a Node script the third argument is the manager and the fourth is the script name.

```sh
NODE_OPTIONS="--require /daodan/state/in/javascript_record.js" timeout -k 30 3600 "$3" run "$4"
```

- A script of Vitest, Jest, Playwright or Node's test runner also loads the
  [reader of its count](../../languages.md#progress-of-the-tools-without-a-card).
- The execution exports `TURBO_ENV_MODE=loose TURBO_FORCE=true TURBO_TELEMETRY_DISABLED=1 NX_DAEMON=false
  NX_NO_CLOUD=true NX_SKIP_NX_CACHE=true`, with `CI=true`.
- `DYN_TEST_INSPECTOR=1` makes the recorder open Node's inspector on a loopback port in each test process; it is
  `0` where CI services run beside the tests.
- Gaps: `no_test_command`, `runner_not_observed`, `tests_not_started`, `tests_failed`, `tests_timeout`,
  `tests_killed`, `no_tests`, `nothing_recorded`, `not_observed`, `processes_killed`, `callee_unplaced`,
  `services_unreachable`.

**Builds and starts** (`daodan/core/dynamic/runner.py`, `app.py`): a Node module restores through the same
`node_prepare`, keeping the project's own linker. A build runs under `timeout -k 30 900`; a start has 90 s to become
ready. A start on Node that is not run by Bun and has no pilot (Electron, Tauri) is wrapped by the same recorder
(`app._recorded`). A runner with no
preparation is the `start_runner_not_supported` gap.

## CPU and memory in the container

Sizes follow one rule: a container of the project's commands has the shape of a CI runner, or less where the host
has less memory free
([ADR](../../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)).
`container.shape` gives 4 CPUs and 16 GB, or as many CPUs as the free memory carries at 2.5 GB each.

| Where | CPUs | Memory | Parameter that receives the shape |
|---|---|---|---|
| Tests under the recorder | the shape's, pinned with `taskset -c` | the shape's, exact | `cpus` of `javascript.scripts`; `memory` with `memory_exact` |
| Builds, module tests, starts | the shape's, or 4 with the memory the person set | the shape's, or the person's setting | the variable `DAODAN_CPUS` (`runner.CPUS_ENV`), applied with `taskset -cp`; `memory` with `memory_exact` |
| scip-typescript | not pinned | at least 3 GB (`MIN_FREE`), more where the host gives it | none for the shape; Node's heap is `--max-old-space-size`, four fifths of the analyzer's `memory` argument (3 GB by default), in MB |
| Step 4 and 6 tools | not pinned | at least the tool's `memory` in `container_runner.TOOLS` (3 GB for the tools that restore, 2 GB for `npm`) | none: these commands read a model and are given no shape |
| Restore and `rebuild` | the consumer's | the consumer's limit | none |

Node counts its parallelism by the CPU affinity, so a pinned process starts as many workers as the step is given.
A tool that counts the machine's CPUs instead needs a version rule.
A script's default heap follows the container's memory limit where it is below the machine's
(`uv_get_constrained_memory` in `src/api/environment.cc` of Node 24.22.3), so it needs no parameter.

**Version rules.** `VERSION_RULES` in `preparation/node.py` holds rows `(package, range, variable, value)`. Before
a module's build, tests and start, `module_lines` resolves the package's version from the module's folder, judges
the range with npm's `semver`, and exports the variable when it matches. The one row:

| Package | Range | Variable | Value |
|---|---|---|---|
| `next` | `<16.5.0` | `CIRCLE_NODE_TOTAL` | `$(( DAODAN_CPUS + 1 ))` |

The register that owns the rows, and how they are maintained, is
[Version rules: how they are maintained](../../../upstream-gaps.md#version-rules-how-they-are-maintained).

**How a process killed for memory reaches the person.**

| Where | What Daodan reads | What the person sees |
|---|---|---|
| Tests under the recorder | the run's exit code 137 before its time limit (`dynamic.stopped`) | `tests_killed`, with the log's tail; what ran until then is observed. A process that ended with no exit handler is `processes_killed` |
| Builds, module tests, starts | the kernel's `oom_kill` count in `/sys/fs/cgroup/memory.events`, printed before and after each step (`module_runtime`) | `memory_limit_reached`, with the limit in GB, the CPUs the step had against those the machine shows, and the remedy |
| scip-typescript | the run's exit code, the log's words for an exhausted memory (`engine_pass.MEMORY_EXHAUSTED`) and `memory.peak`, printed as `DAODAN_PEAK` | the languages are `failed` with "scip-typescript wrote no index (exit code …)"; the stage says the engine ran out of memory, with the remedy, and no heavier analyzer starts ([ADR](../../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)); the run's record holds `peak_mb` |
| Step 4 tools | the command's exit code and output; the answer carries the run's `memory` limit | `model_failed` on the file or folder the command read; for exit 137, or the first command without an exit status where the kill ended the run's shell, a second one on the command's folder whose cause names that limit in GB |
| Step 6 extractors under their own `timeout` (`react-router`, `nuxt`, `sveltekit`, `astro`, the `angular` type-check) | exit 124, `timeout`'s end of the command; 137, its kill or the run's memory limit, which the code does not tell apart | `model_failed` on the folder, naming the seconds; for 137 both causes, with the run's memory limit in GB |
| Restore and `rebuild` | the command's failure | `restore_failed` or `generation_failed`, with the log's tail |

Before any run starts, a host with less free memory than the container's least is a gap that says the memory that
is free, with the remedy to close programs.

## Code

- `daodan/core/preparation/node.py`: the pins, `RESTORES`, Corepack, scopes, `VERSION_RULES`, `node_prepare`.
- `daodan/core/preparation/node_runtime.py`: the names step 7 uses for the scope helpers of `node.py`.
- `daodan/core/preparation/base.py`, `__init__.py`: restore and rebuild lines, `toolchains` (mise), gap parsers.
- `daodan/core/node_preparation.py`: the shared seed volumes.
- `daodan/core/premap/npm.py`, `npm_lock.py`, `npm_start.py`, `npm_tests.py`, `tsc.py`, `angular_workspace.py`,
  `mercury_manifests.py`, `mercury_yarn.py`, and `daodan/core/build_units.py`: the model.
- `daodan/core/container_runner.py`: `TOOLS`, the container setup of each step 4 and 6 tool.
- `daodan/core/indexers/typescript.py`, `components.py`: the index.
- `daodan/core/dynamic/javascript.py`, `runner.py`, `app.py`, `module_runtime.py`: tests, builds and starts.

## Tests

- `tests/test_codebase_map_preparation.py`: restores, Corepack, pnpm versions, version rules.
- `tests/test_codebase_map_local_deps.py`: local dependencies outside the copy.
- `tests/test_codebase_map_shared_node.py`: the shared seed volumes.
- `tests/test_codebase_map_indexers_ts_py.py`, `tests/test_codebase_map_components.py`: the index.
- `tests/test_codebase_map_dynamic_javascript.py`: the recorder's plan, scripts and outcomes.
- `tests/test_codebase_map_dynamic_app.py`: builds, starts and the `memory_limit_reached` gap.
- `tests/test_real_package_build_tools.py`, `tests/test_real_extra_build_tools.py`: pinned upstream projects in
  Daodan's engine.
- Measures: [`benchmarks/tool-coverage`](../../../../benchmarks/tool-coverage/README.md),
  [`benchmarks/module-runtime`](../../../../benchmarks/module-runtime/README.md).
