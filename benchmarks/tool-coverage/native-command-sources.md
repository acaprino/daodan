# Command nodes from the build tool

## Question

Can Daodan take the commands of a module (its builds, starts and tests) from the build tool's own model, attributed
to the manifest that owns them and with the folder they are called from?

## Component

The pre-map sources that publish `command_files`: `daodan/core/premap/ant.py`, `compose.py`, `clojure.py`, `nx.py`,
`turbo.py`, `npm.py`, `zig.py`, and the static fallback `daodan/core/premap/command_nodes.py`. The decision is in the
ADRs [Take command nodes from the build tool first](../../docs/adr/2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)
and [Model monorepo tasks with the project's own Nx and Turborepo](../../docs/adr/2026-12-11-model-monorepo-tasks-with-the-projects-own-nx-and-turborepo.md).

## Method

Each source runs its official tool in Daodan's container on Modal, on public repositories at pinned commits, and the
test compares the nodes with what the project declares.

| Tool | What Daodan asks the tool | Test |
| --- | --- | --- |
| Ant | the targets and tasks of each `build.xml`, with imports and includes | [`tests/test_ant_command_nodes.py`](../../tests/test_ant_command_nodes.py) |
| Compose | the resolved configuration, one command per service | [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py) |
| Clojure CLI | the aliases of `deps.edn`: `-M:alias` for a namespace, `-X:alias` for a qualified function ([reference](https://clojure.org/reference/clojure_cli)) | [`tests/test_clojure_aliases.py`](../../tests/test_clojure_aliases.py) |
| Nx | the project graph, with the targets plugins infer ([`nx show`](https://nx.dev/docs/reference/nx-commands#nx-show)) | [`tests/test_real_monorepo_build_tools.py`](../../tests/test_real_monorepo_build_tools.py) |
| Turborepo | `turbo run <tasks...> --dry=json` on the tasks `turbo.json` declares ([reference](https://turborepo.dev/docs/reference/run#--dry--dry-run)) | the same |
| npm with Webpack | the scripts of `package.json`; a script that calls `webpack` is a declared command | [`tests/test_webpack_commands.py`](../../tests/test_webpack_commands.py) |
| Zig | `zig build --list-steps` ([zig-build-steps.md](zig-build-steps.md)) | [`tests/test_zig_build_steps.py`](../../tests/test_zig_build_steps.py) |

```sh
modal run tests/modal_engine_pytest.py --smoke PREMAP --args "tests/test_webpack_commands.py -q"
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_clojure_aliases.py -q" --report benchmarks/tool-coverage/results/clojure-integration.json
```

## Decision rule

- A command is a candidate only with evidence from the tool or from the manifest of the module it belongs to.
- A start or a test is verified only by a run in the container.
- An adapter enters when it covers a gap reproduced on several projects, with the rule written before the measure.
- A Compose service keeps the identity of its module even when its command runs from a shared folder; the test of
  an adapter exercises that identity down to the run.

## Result

| Tool | Result | Provenance |
| --- | --- | --- |
| Clojure CLI | `cognitect-labs/test-runner`: `deps.edn` owned by the project, nodes `-M:test` and `-X:test`, 4 tests and 11 assertions. `clojure/tools.namespace`: `modules/namespace/deps.edn` owned by its module, node `-X:test`, 26 tests and 62 assertions. `clojure/tools.deps`: nodes `-M:cve`, `-M:lint`, `-M:outdated`; `:test`, which only changes the classpath, gives no node. | [`results/clojure-integration.json`](results/clojure-integration.json), [`results/clojure-cli.json`](results/clojure-cli.json), Modal `ap-1IKeEXuFQ9cFNIZrPJiheZ` |
| Clojure CLI, stack | The pinned Stack Analyser release emits no `clojure` id on the three projects: the source is triggered by `deps.edn`. | [`results/clojure-stack.json`](results/clojure-stack.json) |
| Nx | `nrwl/nx-recipes`: the inferred `vite:build` of `apps/demo` and `build` of `apps/inventory` are nodes owned by the project's `package.json`, called as `npx --no nx run <project>:<target>`. | [`results/nx-real.json`](results/nx-real.json), Modal `ap-b1MggZzvqcx8aoHO2Rsh9T` |
| Turborepo | `turbo query` lists `web#preview`, which `turbo run` refuses (turbo 2.10.12), and its schema lacks `command` on that version; the dry run gives `@minurl/api#build` depending on `@minurl/utils#build`. The dry run is the model. | [`results/monorepo-turbo-query.json`](results/monorepo-turbo-query.json), [`results/monorepo-turbo-verified.json`](results/monorepo-turbo-verified.json) |
| Ant, Compose, Maven, Zig together with Webpack and the task runners | 11 tests passed. | Modal `ap-i8CpjZHrVo5Y5B8Jp2UL1s`; no results file |
| npm with Webpack | 2 of 2 cases, Webpack `5.101.3` and webpack-cli `6.0.1`: npm gives the node of the root's `build` script and of the workspace's `bundle:node`; both bundles are built and both starts answer over HTTP. | Modal `ap-z6Rq6sA2P4pcuw2g5SKAn0`; no results file |

The results files record no date.

## Limits

- Gradle and Maven publish no command nodes: `daodan/core/premap/gradle.py` and `maven.py` write no `command_files`.
- For Clojure, `-T` tools, compositions of aliases and required arguments are outside the measure.
- `npm query` gives the units and the local dependencies; a script is a declared command, and running a Webpack
  build needs the project's dependencies and configuration in the container.
