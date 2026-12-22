# Cross-cutting · Pipeline orchestration, plan and routers

[← Services](../README.md#services) · [L3 · Run an analysis](../../README.md#shared-services) · [Container and egress →](container-and-egress.md)

> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md) · **Guide:**
> [How Daodan works](../../overview/how-daodan-works.md#between-step-3-and-step-4-dynamic-subgraph-composition) ·
> **Index:** [Architecture](../README.md)

## Responsibility

Run the seven pipeline steps in order on one snapshot, record what each does in the event journal, and decide which
adapters run: the sources of steps 4 and 6 from the technologies step 3 recognized, the analyzers of step 5 and the
observers of step 7 from the snapshot's languages. The same modules compute the plan that the App, MCP and the
command line show.

| Module | Role |
|---|---|
| [`daodan/core/analysis.py`](../../../daodan/core/analysis.py) | Stepwise calls through `Session`, schemas through `contracts()` and installed services through `components()`. See the [service playbook](../analysis-playbook.md). |
| [`daodan/core/pipeline/contracts.py`](../../../daodan/core/pipeline/contracts.py) | `Step`, `Product`, `SnapshotContext` and `Registry` for all nine services |
| [`daodan/core/analysis_services.py`](../../../daodan/core/analysis_services.py) | Fact sources, native commands and results, index reports, observer plans and runtime evidence |
| [`daodan/core/pipeline/__init__.py`](../../../daodan/core/pipeline/__init__.py) | The runner: `STEPS`, `IDS`, `Context`, `StepFailed`, `run`, `_fresh`, `follow`, `runtime` |
| [`daodan/core/pipeline/plan.py`](../../../daodan/core/pipeline/plan.py) | The adapter graph (`plan`, `parse_nodes`, `need`, `blocked`) and the shared plan (`current`) |
| [`daodan/core/pipeline/events.py`](../../../daodan/core/pipeline/events.py) | The event bus and its journal (`Bus`, `read`, `close_open`, `JOURNAL`) |
| [`daodan/core/router.py`](../../../daodan/core/router.py) | `Router`, a keyed registry, and `CatalogRouter`, which gates sources against a catalog |
| [`daodan/core/pipeline_tree.py`](../../../daodan/core/pipeline_tree.py) | A development tool: `build` writes the data of the [pipeline page](../../pipeline/index.html) (`viewer/pipeline/data.ts`) from the code's declarations, `check` lists where the two disagree |

## Contract

The step contract, the order, the failure table, the freshness rules, the event fields and the keys of the plan are
normative in the [pipeline contract](../../specs/pipeline-contract.md)
([ADR](../../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)); this page describes how
the code meets it.

- **Reads:** the snapshot `manifest.sqlite` that `list_files` and `read_code` wrote before the pipeline
  ([data model](../../concepts/data-model.md)), the records of the steps, the journal, and for the plan the egress
  state ([Container and egress](container-and-egress.md#network-egress-with-approval)).
- **Writes:** the journal `pipeline-events.jsonl` beside the snapshot, one line per event. When the run holds the
  pass report of `link_calls` and an `assemble_graph` result without `failed`, `run` adds `failed_steps`,
  `module_graph`, `assembly`, `complete` and `pipeline_complete` to that report and writes it again. The plan has no
  file ([Compute the plan on each call and share it across surfaces](../../adr/2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)).
- **Guarantees:**
  - a `start` or `stop` that names no step of `STEPS` is refused with `ValueError` before any event;
  - `Bus.emit` refuses an unknown event kind or level, and a `warning` or `error` without both `cause` and `remedy`;
  - a listener that fails, or a journal that cannot be written, becomes an `error` event and stops nothing;
  - each event is one line written in one unbuffered append; `read` skips a broken line and leaves a last line
    without its newline for the next read;
  - a step cut by an interruption (`BaseException`) says `step.failed` before the interruption propagates.

### Contract departures

- **`fast_scan`.** `Context.fast_scan` is not in the contract. With it the run has no container runner
  (`Context.runner` is `None`): a source of step 4 or 6 that has commands ends `not_run` with the gap `model_not_run`.
  The App, MCP run creation, snapshot refresh and default CLI write share
  `pipeline.initial_map`. The engine pass can then run the whole pipeline
  with a runner. A standalone CLI write (`--no-engine`) keeps the build
  and route commands in discovery.
- **Other step names.** `events.read` also accepts the six names of `events.LEGACY` (`stack`, `scan`, `parse`,
  `analyze`, `dynamic`, `union`) in a journal and returns the step id for each.
- **Closing open steps.** `events.close_open` closes every step and analyzer the journal shows started and not ended,
  also those of an analysis running beside the caller; its callers are the ones that know the pass is over.
- **Gating by catalog is partial in step 4.** See [04 · `find_modules`](../steps/04-find-modules.md#contract-departures).

## Mechanics

### Running the steps

`pipeline.run(manifest, listeners, start, stop, report_path, fast_scan, run_commands, discovery_only)`:

1. Opens two scopes for the whole analysis: `node_preparation.analysis()`, which keeps the shared Node restore volumes,
   and `egress.analysis(project)`, so the answers `once` and `no` last for this analysis and end with it. The project
   name is `egress.project_of(manifest)`; a store that cannot be read skips the egress scope and the first step says
   why.
2. Builds the `Context`: the journal's `Bus`, the listeners, and the container runner `_runner(manifest)` for steps 4
   and 6. The runner asks `container.find_engine` once per analysis; when there is none, every model source gets the
   same `container.Gap`.
3. For each step of the chosen slice, calls `prepare` then `_fresh(step, context)`. Only `RecognizeStack`,
   `FindModules` and `FindEntryPoints` override `fresh`. An unreadable record or a cached projection
   that fails validation is stale.
4. Otherwise emits `step.started` and calls `step.run(context)`. Both paths use `Step.checked` before
   accepting the report in `context.results`. The journal lists the products present in the validated
   view in `context.views`. A result that says `skipped` ends with `step.skipped`, with that cause and its remedy.
5. Applies the failure policy. `StepFailed` ends the run with the result `{failed, remedy}`. Any other exception is
   re-raised after `step.failed` when the step's `WITHOUT` is `None`; otherwise it is logged as an error with
   `WITHOUT` as remedy, the result is `{failed}`, and `step.finished` carries `failed`.

Resuming at steps 5, 6 or 7 requires a current `premap.json`, even when step 6 has cached entries.
A missing, stale or corrupt record causes `step.failed` with the remedy to
[restart at step 4](../steps/04-find-modules.md#pre-map-ownership-and-recovery). The runner keeps the
requested bounds. Step 8 can assemble a graph that never used a pre-map. If an existing graph depends on
a missing or invalid record, assembly reports the gap and preserves the graph. Step 9 reports `unavailable`.

After a blocking failure at steps 5–8, `_run_steps` keeps `check_dependencies` when selected.
After a failure of `link_calls` it also keeps a selected `find_entry_points` before that check.
Each independent service runs at most once. The stepwise session uses the same ordered
`AFTER_FAILURE` list. Cancellation ends the run without starting any further checks.

Snapshot writes, refreshes and `mcp_service` pass `discovery_only=True`. This selects steps 3, 4, 6 and 9.
The detached pass (`resolve_edges --pass`) runs every step. Both finish with the same
[dependency check](../steps/09-check-dependencies.md), even after a module cache hit.
`engine_pass.pass_state` reads `pipeline_complete` so a pass that reached the end is not started again, and
`engine_pass._close_steps` calls `events.close_open` when a pass is stopped, when a new snapshot replaces the one being
analyzed, and before a new pass starts.
`follow` reads the journal from a cursor for a listener in another process. `runtime` reads what the last
`assemble_graph` said of the observation: the gaps of `RUNTIME_GAPS` and the per-language coverage.

### Gating the sources of steps 4 and 6 (`CatalogRouter`)

`CatalogRouter(name, catalog, key_of).select(sources, detected)` keeps the order of `sources` and applies three rules:

1. A source the catalog names runs only when one of the ids that own it is in `detected`.
2. A source no catalog entry names always runs.
3. With `detected` `None` (no stack record for this inventory, or the recognizer did not run), every source runs.

| Step | Caller | Catalog | Key of a source |
|---|---|---|---|
| 4 | `premap._chosen` | [`daodan/data/build-tools.json`](../../../daodan/data/build-tools.json) (`premap.BUILD_TOOLS`): registry id of a build tool to the names of the sources it gates | `source.NAME` |
| 6 | `entry_points._chosen` | `registry_build.READERS`: registry id of a framework to the module of its reader | the source's module path under `daodan/core/` |

`READERS` also names three stylesheet readers under `indexers/`; they are not step 6 sources, so they gate nothing
there. `Router` is the plain keyed registry; `link_strategies.LinkRouter` uses it for the boundary link strategies.
`analyzer_strategy.build_analyzer_router` builds a `Router` from language to analyzer adapter, but only a test calls
it: the analyzers of a pass are chosen by `plan.plan`, below.

### The adapter graph of steps 2, 5 and 7 (`plan.plan`)

`plan(rows)` takes `(path, {language, status, files})` rows. `plan.stored(store)` gives them: the parse status per
language (`sem_coverage`) once the snapshot is read, else the inventory. The result is `{nodes, gaps}`.

- **Node.** `{id, step, adapter, [version], on, container, needs}`; `id` is `<step>:<adapter>`. `on` holds
  `languages` and a count of `files`, never paths, and for an analyzer also `unit_kinds`. Files with no language form
  the node `read_code:file-level`. Rows with status `excluded` enter no node.
- **Who resolves a language.** The first analyzer that lists it, in the order of `engine_pass.ENGINES`:
  `indexers.analyzers()` sorted by `(MIN_FREE, NAME)`
  ([Run analyzers lightest first and stop the heavier ones after an out-of-memory](../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)).
- **Analyzers that read other languages' files.** An analyzer with `SNAPSHOT_LANGUAGES` (the stylesheet analyzer:
  `css`, `markup`, `vue`, `svelte`, `astro`) is planned when the snapshot holds a file of one of them, and needs no
  reading node.
- **Observers.** One node per observer of `dynamic.observers()` with at least one resolved language; always in the
  container; it needs the analyzer of each of its languages.
- **Blocking.** `need(node, language)` names the node a language waits for; `blocked(node, failed)` returns the
  languages whose need failed, with the cause. `engine_pass.pass_plan` drops those languages from a stage
  (`engine_pass.unparsed` lists the languages with no parsed file), and `dynamic.run` does the same for observers.

The executors run these nodes and nothing else: `snapshot.write_reading` (`parse_nodes`), `engine_pass.pass_plan` and
`dynamic.run`.

### The shared plan (`plan.current`)

`current(manifest)` returns `{steps, policy, actions, gaps}` as the [contract](../../specs/pipeline-contract.md#the-plan)
defines them. It is read by `mcp_service` for `codebase_map_status` (which the App's state carries as `run.plan`) and
by `daodan snapshot plan`.

- **Steps** (`_steps`). `list_files` and `read_code` come from the store's header (`reading`); the others take the
  state of their last `step.*` event. An event older than the last event of an earlier step belongs to a previous
  analysis, and the step is `pending`.
- **Actions.** One per node of `plan(stored(store))`. Steps 3, 4 and 6 give one per tool or source of their fresh records
  (`_found`), else one for the step; steps 8 and 9 give one each. Each app of a fresh record gives an `explore` action. The state
  comes from the `analyzer.*` events after the step began, and from `egress` (`_asked`): `awaiting_approval` with the
  waiting hosts, or `not_possible` with `host_denied`.
- **Policy** (`_policy`). `egress.load`, `container.unavailable`, `commands.memory_gb` and `dynamic.runner.automatic`.
- **Alternatives.** Read from what the last run of step 7 wrote (`dynamic.offered_of`); the plan computes none.
- An unreadable store gives a plan with no node and `list_files` `failed` with the cause.

## Gaps

| Gap | Emitted by | Cause |
|---|---|---|
| `no-analyzer` | `plan.plan` | A language of the snapshot that no analyzer lists. Not stated for a language a `SNAPSHOT_LANGUAGES` analyzer serves when the snapshot read no code of it |
| `no-observer` | `plan.plan` | A resolved language that no observer lists: its graph holds no observed edge |
| `download_size_unknown` | `plan.current` | Stated by every plan: no source gives the size of a download before it runs |

The runner states no gap of its own: it forwards each step's gaps as `gap` events. The gaps of `assemble_graph` are
in [08 · `assemble_graph`](../steps/08-assemble-graph.md); the gap record is defined in [Gaps](../../concepts/gaps.md).

## Handoffs

- **Steps** read `context.results` of the steps before them: [03](../steps/03-recognize-stack.md),
  [04](../steps/04-find-modules.md), [05](../steps/05-link-calls.md), [06](../steps/06-find-entry-points.md),
  [07](../steps/07-run-and-observe.md), [08](../steps/08-assemble-graph.md), [09](../steps/09-check-dependencies.md).
- **Surfaces** read the plan and follow the journal ([Surfaces](../../overview/surfaces.md)).
- **Container and network.** `_runner` and the plan's policy rest on
  [Container isolation and egress firewall](container-and-egress.md).
- **Reports.** `system_brief` and `daodan snapshot runtime` read `pipeline.runtime` for the runtime coverage of a
  report.
