# JavaScript monorepo task runners

Nx, Turborepo and Lerna are task runners that sit on top of a Node package manager: they know the packages of a
workspace, the tasks each package has and the order the tasks run in. This page states once what Daodan does the same
way for the three. Everything about Node itself (restoring `node_modules`, Corepack, the Node toolchain, the
`scip-typescript` index, the test recorder) belongs to the [Node family](node.md).

Cards: [Nx](../nx.md), [Turborepo](../turborepo.md), [Lerna](../lerna.md).

The problems met with these tools, the rule that holds today and the tests to run when one changes are in the
[tool playbook](../../tool-playbook.md#node-and-its-package-managers).

## How the family is recognised

- None of the three is gated by step 3: `daodan/data/build-tools.json` names no source of theirs, so the pre-map
  sources `nx`, `turbo` and `lerna` are offered on every project (`premap._chosen`).
- Each source asks for a command only where its own file is in the inventory: `nx.json`, a root `turbo.json` or
  `turbo.jsonc`, `lerna.json`. Without the file the source runs nothing and states no gap.

## The runner is the project's own

Daodan pins no version of a monorepo runner and downloads none. The binary is the one the project's restore puts in
`node_modules/.bin/`:

- the container setup of each of the three (`container_runner.TOOLS`) unpacks Daodan's Node and restores the
  project's Node packages first (`"restores": "node"`, with the package registries open), as described in the
  [Node family](node.md);
- the model command then calls `./node_modules/.bin/<runner>` in the folder of the runner's file;
- the commands Daodan records for later steps call the same binary through `npx --no <runner>`: `--no` keeps `npx`
  from fetching a runner the project did not install.

A project whose restore did not install the runner has no binary: the model command fails and the source states
`model_failed`. Reasons:
[Model monorepo tasks with the project's own Nx and Turborepo](../../../adr/2026-12-11-model-monorepo-tasks-with-the-projects-own-nx-and-turborepo.md).

## The task graph as command nodes

A command node is one thing a command file lets a person run: its name, the file and line that declare it, the `call`
(the argv that runs it), and `needs`, the nodes it depends on. Step 4 writes them in the pre-map facet
`command_files`, one listing per file.

- The three sources are model sources with `COMMAND_NODES = True`: their nodes are made with
  `command_nodes.tool_node` and carry `by: "tool"`. A node a static reader made for the same id is replaced by the
  tool's.
- A node's `call` is always `npx --no <runner> run <name>`, and its `root` is the folder of the workspace file.
- The line comes from the declaring JSON file, read with the tree-sitter `json` grammar
  (`command_nodes.json_lines`). A task the runner knows and no file declares has `line: None`, and its listing is
  marked `partial`.
- The model command only lists: no source runs a task it discovers.

Beside the nodes, a source may state how a package builds, starts and is tested (`builds`, `starts`, `tests`), and
the workspace and its units (`workspace`, `units` with `depends_on`). Which facets each runner states is on its card.
Reason for tool-first nodes:
[Take command nodes from the build tool first](../../../adr/2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md).
How step 4 joins the facets: [step 4](../../../architecture/steps/04-find-modules.md).

## Shared environment

| Where | Variables | Effect |
| --- | --- | --- |
| Step 4, every model command | `npm_config_offline=true` | npm inside the runner does not reach the registry |
| Step 4, Nx and Lerna | `NX_DAEMON=false NX_NO_CLOUD=true` | no background daemon, no Nx Cloud |
| Step 4, Turborepo | `TURBO_TELEMETRY_DISABLED=1` | no telemetry |
| Step 7, recorded tests | see the next section | tests run live |
| Step 7, builds, starts and verified suites whose argv names `nx` | `NX_DAEMON=false NX_NO_CLOUD=true` (`preparation.NX_ENV`) | as above |
| Step 7, the same whose argv names `turbo` | `TURBO_TELEMETRY_DISABLED=1 TURBO_ENV_MODE=loose` (`preparation.TURBO_ENV`) | a task keeps the run's variables: `HOME`, the `PATH` of the installed tools, the test recorder's |

## Recorded tests run live, never from the cache

In step 7 the JavaScript observer (`daodan/core/dynamic/javascript.py`) runs the project's tests under Daodan's
recorder, which is preloaded through `NODE_OPTIONS` (see the [Node family](node.md)). A task a runner replays from
its cache starts no process, so nothing would be recorded. The execution script of every recorded run therefore
exports, whatever the runner:

```sh
export DYN_ROOT=/work DYN_BABEL=<@babel/core> TURBO_ENV_MODE=loose TURBO_FORCE=true TURBO_TELEMETRY_DISABLED=1 \
  NX_DAEMON=false NX_NO_CLOUD=true NX_SKIP_NX_CACHE=true DYN_TEST_INSPECTOR=<0|1>
```

- `TURBO_FORCE=true` and `NX_SKIP_NX_CACHE=true` make the runner execute the task and the tasks it depends on.
- `TURBO_ENV_MODE=loose` lets Turborepo pass the recorder's `DYN_*` variables to its tasks.
- The `NX_*` variables are also what keeps a Lerna 6 or later test run live.

A test entry reaches the observer in one of two ways:

| Entry | Runner name | How it runs |
| --- | --- | --- |
| a package script that starts the runner (`turbo run test`, `lerna run test`), found by `premap/npm_tests.py` | `turbo`, `lerna` | `npm run <script>` in the package's folder |
| a task the runner's own model names (`premap/nx.py`, `premap/turbo.py`), where it depends on other tasks or `premap/npm_tests.py` reads no `test` script of that package (Turborepo) or no test of that project (Nx) | `nx`, `turbo-run` | the entry's argv as written, `sh -c 'exec npx --no <runner> run <task>'` (`dynamic.scripted`) |

With Turborepo, each suite runs once: a package script whose suites those tasks run (the package's `test` script
where a task with dependencies runs it, a root script whose only command is a Turborepo run where Turborepo's answer
to that command lists only those tasks and what they depend on, and gives them no arguments (`cliArguments`)) is a
`tests_run_elsewhere` gap of the model, and the
observer does not run it. So is a project's `test`
script that an Nx `test` target with a `dependsOn` runs (`nx:run-script`). A script that starts Playwright or Bun
still runs beside the task: the observer installs the browsers and gives the controls, or installs Bun, for the
script alone, so the suite may run twice and none is lost. A root `nx run-many`, `nx affected` or
`lerna run test` script runs as written, so the suites of the projects it selects run there again: the projects an
Nx command's flags select are Nx's answer to that command, which no source asks for.

Only recorded tests switch the cache off. Builds and starts of step 7 (`daodan/core/dynamic/runner.py`) keep the
runner's cache. Reason:
[Run recorded monorepo tests live, never from the task runner's cache](../../../adr/2026-12-11-run-recorded-monorepo-tests-live-never-from-the-runners-cache.md).

## Indexing

Step 5 has nothing of the runners' own: `scip-typescript` indexes the members as packages
([Node family](node.md)). The analyzer takes its folders from the pre-map: units of kind `npm-package` or
`nx-project`, and workspaces whose tool is `npm`, `pnpm`, `yarn`, `lerna` or `nx`
(`indexers/typescript.py`: `UNIT_KINDS`, `WORKSPACES`).

## CPU and memory in the container

Daodan passes no parallelism option to a monorepo runner (no `--parallel`, `--concurrency` or runner variable). The
runner and the tools it starts are bounded from outside, by the CPUs the process may use and the container's memory
limit.

| Run | Memory limit | CPUs | A process killed for memory |
| --- | --- | --- | --- |
| Step 4 model command | what the host gives (`container.granted`), never under 3 GiB (`TOOLS[...]["memory"]`) | no limit set; the command only lists and starts no task | the command's non-zero status: `model_failed`, with the status and the end of the output; for exit 137, or the first command without a status where the kill ended the run's shell, a second one whose cause names the run's memory limit in GB |
| Step 7 recorded tests | `container.shape` of the free memory: 16 GiB, or 2.5 GiB for each CPU that fits | 4, or as many as fit; each run is started with `taskset -c` on that many CPUs (`javascript.pinned`) | exit 137 of the run: `tests_killed`; a process that ended without its last write: `processes_killed` |
| Step 7 builds, starts and verified suites | the memory the person set for the project with 4 CPUs, else `container.shape` (`runner.shape`) | `DAODAN_CPUS`: the script pins itself with `taskset -cp` before the first step | the kernel's `oom_kill` count read after each step: `memory_limit_reached`, with the limit and, where the machine shows more CPUs than the step had, both numbers |

- The CPU bound is the affinity. A runner or a test tool that sizes its workers by the CPUs it is allowed to use
  follows it; one that counts the machine's CPUs does not, and is the case `memory_limit_reached` names.
- Where not even one worker's memory (2.5 GiB) is free, the recorded tests do not run: the run is a gap that says
  the free memory.
- `VERSION_RULES` of the Node specialist (`preparation/node.py`) holds no row for Nx, Turborepo or Lerna. The
  register is in [Version rules: how they are maintained](../../../upstream-gaps.md#version-rules-how-they-are-maintained).
- The memory a person sets is described in [configuration](../../configuration.md). Reason for the shape:
  [Size project containers like a CI runner](../../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md).

## Shared gaps

| Gap | When |
| --- | --- |
| `model_failed` | the runner's model command exited non-zero or printed no readable JSON (binary missing, restore failed, runner error) |
| `nothing_recorded` | a recorded run ended and the recorder saw no call |
| `tests_killed`, `processes_killed`, `memory_limit_reached` | see the table above |

The restore's own gaps (`restore_failed`, `local_dependency_refused`, lifecycle scripts) are the
[Node family](node.md)'s. All gap kinds: [gap kinds](../../gap-kinds.md).

## Code

- [`daodan/core/premap/nx.py`](../../../../daodan/core/premap/nx.py),
  [`turbo.py`](../../../../daodan/core/premap/turbo.py), [`lerna.py`](../../../../daodan/core/premap/lerna.py): the
  three model sources.
- [`daodan/core/premap/command_nodes.py`](../../../../daodan/core/premap/command_nodes.py): `tool_node`,
  `json_lines`.
- [`daodan/core/container_runner.py`](../../../../daodan/core/container_runner.py): `TOOLS["nx"]`, `TOOLS["turbo"]`,
  `TOOLS["lerna"]`.
- [`daodan/core/preparation/node.py`](../../../../daodan/core/preparation/node.py): `NX_ENV`, `TURBO_ENV`,
  `execute_lines`.
- [`daodan/core/dynamic/javascript.py`](../../../../daodan/core/dynamic/javascript.py) and
  [`daodan/core/dynamic/runner.py`](../../../../daodan/core/dynamic/runner.py): recorded tests; builds and starts.
