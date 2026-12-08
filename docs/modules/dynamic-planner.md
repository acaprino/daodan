# Cross-cutting module · Dynamic planner, router & orchestrator

> **Role:** Composes the downstream subgraph from Steps 1–3 discoveries and orchestrates `pipeline.STEPS` with one shared plan across App, MCP, and CLI.  
> **Guide:** [How Daodan Works](../how-daodan-works.md#between-step-3-and-step-4-dynamic-subgraph-composition) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Three small, data-driven components turn the languages, build tools, and frameworks discovered in Steps 1–3 into the exact subgraph of adapters, dependency edges, freshness skips, live statuses, and explicit gaps for Steps 4–8, rather than running a fixed analysis workflow.

## Source modules

| File | Role | Status |
|---|---|---|
| [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) | Orchestrator (`run`, `_run`, `STEPS`, `IDS`, `Context`, `StepFailed`, `_fresh`, `follow`, `runtime`) | Package in `daodan/core/` |
| [`daodan/core/pipeline/plan.py`](../../daodan/core/pipeline/plan.py) | Dynamic DAG composer (`plan()`, `parse_nodes()`, `need()`, `blocked()`) and live unified plan (`current(manifest)`) | Package in `daodan/core/` |
| [`daodan/core/pipeline/events.py`](../../daodan/core/pipeline/events.py) | Append-only event journal (`Bus`, `read`, `JOURNAL`) with backward compatibility for legacy step names (`LEGACY`) | Package in `daodan/core/` |
| [`daodan/core/router.py`](../../daodan/core/router.py) | Generic data-driven `Router` and `CatalogRouter` (zero regexes) gating Step 4 and Step 5 sources against their catalogs | In `daodan/core/` |
| [`daodan/core/pipeline_tree.py`](../../daodan/core/pipeline_tree.py) | Introspects all adapter declarations, versions, and rules (`declared()`, `tree()`) to generate and verify [`docs/pipeline/`](../pipeline/index.html) (`viewer/pipeline/data.ts`) | In `daodan/core/` |

## How dynamic subgraph composition works

Two mechanisms decide which adapters enter the execution graph, and one query function exposes the live plan across surfaces:

### 1. Tool & framework gating (`CatalogRouter`)

`CatalogRouter(name, catalog, key_of).select(sources, detected)` filters an ordered tuple of candidate adapters using a catalog mapping:

- **Step 4 (`find_modules`):** `daodan/data/build-tools.json` (`premap.BUILD_TOOLS`) maps recognized build-tool IDs from Step 3 (`cargo`, `golang`, `gradle`, `maven`, `bunsh`/`nodejs`/`npm`/`pnpm`/`yarn`, `pip`/`poetry`/`python`/`uv`, `typescript`) to the names (`NAME`) of the pre-map sources they gate.
- **Step 5 (`find_entry_points`):** `registry_build.READERS` maps recognized framework IDs (`nextjs`, `nuxtjs`, `sveltekit`, `reactrouterdom`, `remixrun`, `angular`, `astro`) to their entry-point introspectors; its other ids (`sveltejs`, `tailwind`, `vue`) name CSS readers and gate nothing in Step 5.

Routing rules:
1. Any source claimed by the catalog runs only if at least one of its owning IDs is in `detected`.
2. Any unmapped universal source (e.g. `noir`, `compose`, `buildkit`, `renovate`, `gitmodules`) always passes through in its original order.
3. If the upstream recognizer did not run (`detected is None`), every candidate passes through as a safe fallback.

### 2. Language-to-adapter dependency DAG (`pipeline.plan`)

`pipeline.plan.plan(rows)` reads `(path, {language, status, files})` from the snapshot (`plan.stored(store)` reads `sem_coverage` once parsed, else the Step 1 inventory) and builds `{"nodes": [...], "gaps": [...]}`:

```mermaid
flowchart LR
  RC["read_code:&lt;lang&gt;<br>(host, no needs)"] --> LC["link_calls:&lt;analyzer&gt;<br>(needs: parser nodes,<br>sorted by MIN_FREE)"]
  LC --> RO["run_and_observe:&lt;observer&gt;<br>(container, needs: resolver nodes)"]
```

- **Node schema:** `{id, step, adapter, [version], on: {languages, files, [unit_kinds]}, container, needs}`.
- **Resolver ownership:** the first analyzer in `indexers.analyzers()` (sorted by `(MIN_FREE, NAME)`) that lists a language owns it; analyzers declaring `SNAPSHOT_LANGUAGES` (like `stylesheet` reading `.vue`/`.svelte`/`.astro`/`.html`) activate whenever the snapshot holds a file of one of those languages (`css`, `markup`, `vue`, `svelte`, `astro`).
- **Dependency blocking (`plan.blocked`):** if a parser failed (`engine_pass.unparsed`) or a resolver failed, a downstream node does not start for the languages that wait on it (it still runs for its others), and reports the exact blocking node and cause.
- **Explicit gaps:** any snapshot language with no owning resolver produces `no-analyzer`, unless a `SNAPSHOT_LANGUAGES` analyzer serves it and the snapshot read no code of it (no file with a status of `semantic_store.READ`); any resolved language with no runtime observer produces `no-observer`.

### 3. One live plan across every surface (`pipeline.plan.current`)

The plan is a function, never a pipeline step or a separate mutable file. Every call to `plan.current(manifest)` computes `{steps, policy, actions, gaps}` directly from the snapshot, event journal, and egress state:

- **Consumed identically by:** the App (`run.plan` via `viewer/app/plan.ts`), MCP (`codebase_map_status`), and CLI (`daodan snapshot plan`).
- **Action kinds (closed list `ACTIONS`):** `read`, `recognize`, `model`, `entries`, `resolve`, `observe`, `explore`, `assemble`.
- **Action states (`ACTION_STATES`):** `pending`, `running`, `done`, `failed`, `skipped`, `not_possible`, `awaiting_approval` (carries the waiting `hosts` from `egress`). The size of what a run downloads is not known in advance: every plan carries the gap `download_size_unknown`.
- **Incremental detail:** steps and policy are complete before execution starts; concrete actions expand as Steps 3–5 write their records (the stack's tool, the pre-map's and the entry points' sources, the apps to explore). The `alternatives` of an `observe` action are those the last run of `run_and_observe` wrote in `offered.json` (`dynamic.offered_of`). An `explore` action takes the starts among them, else the starts of the pre-map.

## Orchestration & freshness rules (`pipeline.run`)

1. Opens shared analysis scopes: `node_preparation.analysis()` and `egress.analysis(project)` (so `"once"` / `"no"` network decisions last for the entire analysis and end cleanly afterward).
2. Runs `STEPS` in strict order (`recognize_stack`, `find_modules`, `find_entry_points`, `link_calls`, `run_and_observe`, `assemble_graph`), or a requested `[start..stop]` slice.
3. Checks `_fresh(step, context)` before executing Steps 3–5: when records are fresh, emits `step.skipped` (`reason: "inputs unchanged"`) and reuses their summary. Steps 6–7 skip per analyzer/slot; Step 8 always runs.
4. Enforces each step's `WITHOUT` policy: a `StepFailed` always ends the run, whatever the step (`step.failed`, result `{failed, remedy}`); any other exception reaches the caller when `WITHOUT` is `None` (after its `step.failed`), else it is logged with `WITHOUT` as its remedy (`step.finished` carries `failed`) and the run goes on.
5. After the steps, when the run holds the pass report of `link_calls` (its `pass` marker) and a result of `assemble_graph` without `failed`, that report is marked `pipeline_complete` and written again.

A `warning` or `error` event must carry both `cause` and `remedy`. `Bus.emit` refuses one that lacks either.

An interruption (`BaseException`) records `step.failed` before it propagates. A step that a killed process leaves open stays open in the journal until a caller that knows the analysis is over closes it with `events.close_open` (`engine_pass._close_steps`: a stop, a replaced snapshot, or the next start of the pass).
