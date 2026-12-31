# Architecture

[← Data model](../concepts/data-model.md) · [L3 · Architecture](../README.md#l3--architecture) · [List files →](steps/01-list-files.md)

The [shop example](../overview/what-is-daodan.md) crosses three parts of the analysis.
[Step 6](steps/06-find-entry-points.md) finds the handler for `POST /orders`.
[Step 5](steps/05-link-calls.md) identifies the HTTP client call in the web app.
[Step 8](steps/08-assemble-graph.md#mechanics) connects the two ends.

To study the whole analysis, start at [step 1](steps/01-list-files.md).
For a particular component, jump to the [steps](#steps), [shared services](#services) or
[graph algorithms](#graph-algorithms). Use the [pipeline catalog](../pipeline/index.html) for the tools
in each step. For a specific project, check [technology support](../technology-support.md),
[stack detection](../reference/stack-catalog.md) and [tested UI controls](services/ui-agent/lettori.md#copertura-per-interfaccia).

## The pipeline

```text
caller (command line, MCP server, App)
│
├─ snapshot.read_project                      on the host, nothing of the project runs
│    1 list_files          file_inventory.write      the inventory
│    2 read_code           snapshot.write_reading    the snapshot, manifest.sqlite
│
└─ pipeline.run, the seven steps of pipeline.STEPS in order, on that snapshot
     3 recognize_stack     host                      stack.json
     4 find_modules        container                 modules.json, premap.json, technologies.json, ui.json,
│                                                      runnable-box.json, compose-services-box.json
     5 link_calls          container                 engine-edges.sqlite
     6 find_entry_points   container                 entry-points.json, address-sites.json
     7 run_and_observe     container, unless off     commands-box.json, observed edges
     8 assemble_graph      host                      module edges, static links, gaps, graph.ready
     9 check_dependencies  host                      security.json
```

The [analysis service playbook](analysis-playbook.md) explains how to add a language, replace a service and
call the same API from Python or an AI tool. `pipeline.REGISTRY` holds all nine `Step` classes in order and
defines `pipeline.IDS`. `snapshot.read_project` runs `list_files` and `read_code`. Their snapshot supplies
`pipeline.INPUTS` to the seven services in `pipeline.STEPS`.

A caller may select a range of steps. Snapshot discovery runs steps 3, 4 and 6 and then 9
(`pipeline.run(discovery_only=True)`). The detached [engine pass](../concepts/glossary.md)
(`engine_pass.engine_command`, executed by `resolve_edges`) runs `pipeline.run` whole: steps 3, 4 and 6 are skipped while their records are fresh, and `link_calls`
runs one analyzer per technology of the plan (`engine_pass.pass_plan`).

What each step reads is its `INPUTS`, listed in the [pipeline contract](../specs/pipeline-contract.md#the-nine-steps).
Which sources and analyzers run inside a step is decided by the routers and the plan:
[Pipeline orchestration](services/pipeline-orchestration.md).

## Steps

| # | Id | Page | Owns | Runs project code |
|---|---|---|---|---|
| 1 | `list_files` | [01 · File inventory](steps/01-list-files.md) | The list of files | No |
| 2 | `read_code` | [02 · Code reader](steps/02-read-code.md) | The content of each file | No |
| 3 | `recognize_stack` | [03 · Stack recognition](steps/03-recognize-stack.md) | The stack, including the scanner's known service mentions | No |
| 4 | `find_modules` | [04 · Module discovery](steps/04-find-modules.md) | The build model | In the container |
| 5 | `link_calls` | [05 · Call resolution](steps/05-link-calls.md) | Where each call lands | In the container |
| 6 | `find_entry_points` | [06 · Entry points](steps/06-find-entry-points.md) | Entry points and candidate addresses, including unknown services | In the container for framework tools only |
| 7 | `run_and_observe` | [07 · Dynamic observation](steps/07-run-and-observe.md) | What is really called | In the container unless disabled before the run |
| 8 | `assemble_graph` | [08 · Graph assembly](steps/08-assemble-graph.md) | Static links, address evidence by function and coverage gaps | No |
| 9 | `check_dependencies` | [09 · Dependency security](steps/09-check-dependencies.md) | The dependency report and its coverage | No |

The last column is the step's `EXECUTES` (`no` or `container`). No step runs anything of the project on the host.

## Services

| Service | Page | Code |
|---|---|---|
| Pipeline orchestration: the runner, the plan, the journal, the routers that gate sources | [Pipeline orchestration](services/pipeline-orchestration.md) | `daodan/core/pipeline/`, `router.py`, `pipeline_tree.py` |
| Container isolation and egress firewall | [Container and egress](services/container-and-egress.md) | `daodan/core/container.py`, `kiri_linux.py`, `container_runner.py`, `preparation/`, `docker_build.py`, `egress.py`, `egress_proxy.py`, `network_guard.py` |
| Secrets and masking | [Secrets and masking](services/secrets-and-masking.md) | `daodan/secrets/`, `daodan/core/secret_mask.py`, `vault.py`, `sealing.py`, `review_guard.py` |
| Model calls, task contracts and checks | [AI touchpoints](services/ai-touchpoints.md) · [Task protocol](services/ai-task-protocol.md) | `daodan/core/engines.py`, `llm_orchestrator.py`, `delegated_tasks/`, `ui_context.py`, `graph_consolidation.py` |
| Views and the project file | [Views and project file](services/views-and-project-file.md) | `daodan/core/visual.py`, `app_view.py`, `view_cache.py`, `project_file.py`, `project_rows.py` |
| How filtered views preserve connections and their evidence | [Arrows through hidden nodes](services/hidden-node-projection.md) | `daodan/core/app_view.py`, `system_levels.py`, `graph_algorithms.py` |
| Desktop windows: from a Python start to the calls a click runs, with the reader of each toolkit | [Desktop windows](services/desktop-windows.md) | `daodan/core/script_discovery/launchers.py`, `preparation/display.py`, `dynamic/app.cjs`, `window_probe.py`, `window_reader.py`, `window_tk.py`, `python_record.py` |
| UI agent benchmark on Chromium, Tkinter and GTK | [UI agent](services/ui-agent/README.md) · [Private MCP tools](services/ui-agent/contratto-mcp.md) · [Adapters](services/ui-agent/adattatore.md) | [Session](../../benchmarks/ui-vision/ui_agent.py), [shared driver](../../benchmarks/ui-vision/agent_driver.cjs), [web](../../benchmarks/ui-vision/agent.cjs), [desktop](../../benchmarks/ui-vision/agent_desktop.cjs), [verdict](../../benchmarks/ui-vision/agent_probe.py) |
| Review | [Review](services/review.md) · [Maintainer playbook](review-playbook.md) | `daodan/review/`, `daodan/core/review_roster.py`, `review_guard.py`, `review_html.py`, `plugins/senior-review/` |

Standalone packages, each with its own README:

| Package | README | Used by |
|---|---|---|
| `daodan.formats`: the one register of the files step 1 collects, the format registry and the rules that tell apart languages sharing an extension | [`daodan/formats/README.md`](../../daodan/formats/README.md) | `list_files` |
| `daodan.secrets`: the classifier of environment files, and the secret rules with the engine that runs them | [`daodan/secrets/README.md`](../../daodan/secrets/README.md) | `list_files`, the container, `secret_mask` |
| `daodan.ui`: the detector of user interfaces and their targets | [`daodan/ui/README.md`](../../daodan/ui/README.md) | `find_modules` (`ui_context.ensure`) |
| `daodan.core.delegated_tasks`: the analysis tasks given to a configured model tool | [`daodan/core/delegated_tasks/README.md`](../../daodan/core/delegated_tasks/README.md) | `find_modules`, `run_and_observe` |

## Where the code departs from the contract

Each row is a place where the code does not do what the [pipeline contract](../specs/pipeline-contract.md) states.
The linked section gives the details.

| Area | The contract states | The code does | Details |
|---|---|---|---|
| `find_modules` | One owner per fact: a build tool is recognized by `recognize_stack` | Only the pre-map sources that `build-tools.json` names are gated by the stack. The others (CMake, Meson, Bazel, Make, autotools, sbt and .NET among them) look for their own files on every project | [04](steps/04-find-modules.md#contract-departures) |
| `find_modules` | A step knows no model engine | `ui_context.ensure` (`ui_context._runtime_engine`) and the questions of `FindModules.TASKS` (`delegated_tasks.ensure`) resolve their own engine inside the step | [04](steps/04-find-modules.md#contract-departures) · [AI touchpoints](services/ai-touchpoints.md#contract-departures) |
| `find_entry_points` | The step writes the routes and pages in `entry-points.json` | The tree-sitter entry readers of `entries.py` and the union of the sources (`entry_points.one_entry`, `flows._read_once`) run with the links, in `flows.link_facts`; their rows are kept in `entry-candidates.json` | [05](steps/06-find-entry-points.md#contract-departures) |
| `assemble_graph` | The step writes the static links | The links are `flow-links.json`, a cache that any reader of `flows.cached_links` writes first. Its key includes the link readers and strategies (`flows._links_reader_digest`) | [08](steps/08-assemble-graph.md#contract-departures) |
| `assemble_graph` | Registries are data: a new entry is a row, not a branch in the code | Tauri is named in the link code: `link_strategies.IpcCommandAdapter`, and the `tauri_event` branch of `flows.link_facts` | [08](steps/08-assemble-graph.md#contract-departures) |
| `run_and_observe` | A step knows no model engine; a `proposto` command runs only once confirmed | The step resolves the engine of the `commands` task itself, reads `ui.json` outside its declared inputs, and runs a ticked `proposto` command under `chosen` | [07](steps/07-run-and-observe.md#contract-departures) |
| `assemble_graph` | The step declares its inputs | The step also reads `premap.json`, which `INPUTS` does not name | [08](steps/08-assemble-graph.md#contract-departures) |
| `assemble_graph` | The step joins the facts of the other steps | `AssembleGraph.routes` also applies the link rules a model wrote, when `flow-rules.json` exists | [08](steps/08-assemble-graph.md#contract-departures) · [AI touchpoints](services/ai-touchpoints.md#contract-departures) |

Hardening gaps that contradict no statement of the contract are listed by their service page:
[Container and egress](services/container-and-egress.md), [Secrets and masking](services/secrets-and-masking.md),
[AI touchpoints](services/ai-touchpoints.md).

## Graph algorithms

Every traversal and metric of a graph has one named implementation in `daodan/core/graph_algorithms.py`; the full
list, with the variants kept beside their data and the reason, is in [Graph algorithms](algorithms.md#graph-algorithms).

## Syntax tree walks

Every walk of a syntax tree uses `descendants` or `nodes_of_types` of `daodan/core/languages/_treesitter.py`; the
users and the exceptions, with the reason, are in [Syntax tree walks](algorithms.md#syntax-tree-walks).

---

[Reading guide](../README.md#l3--architecture) · [Which files enter the analysis? →](steps/01-list-files.md)
