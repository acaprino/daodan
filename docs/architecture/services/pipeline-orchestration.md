# Cross-cutting · Pipeline orchestration, planner and router

> **Role:** Composes the downstream adapter subgraph from Steps 1–3 discoveries and orchestrates `pipeline.STEPS` with one shared plan across App, MCP, and CLI.  
> **Contract:** [`architettura.md`](../../specs/architettura.md#il-piano-completo-nei-vincoli-incrementale-nelle-azioni) · **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#between-step-3-and-step-4-dynamic-subgraph-composition) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Turn the languages, build tools, and frameworks discovered in Steps 1–3 into the exact subgraph of adapters, dependency edges, freshness skips, live statuses, and explicit gaps for Steps 4–8, rather than running a fixed analysis workflow.

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/pipeline/__init__.py`](../../../daodan/core/pipeline/__init__.py) | Orchestrator (`run`, `_run`, `STEPS`, `IDS`, `Context`, `StepFailed`, `_fresh`, `follow`, `runtime`) | Package in `daodan/core/` |
| [`daodan/core/pipeline/plan.py`](../../../daodan/core/pipeline/plan.py) | Dynamic DAG composer (`plan()`, `parse_nodes()`, `need()`, `blocked()`) and live unified plan (`current(manifest)`) | Package in `daodan/core/` |
| [`daodan/core/pipeline/events.py`](../../../daodan/core/pipeline/events.py) | Append-only event journal (`Bus`, `read`, `JOURNAL`) with backward compatibility for legacy step names (`LEGACY`) | Package in `daodan/core/` |
| [`daodan/core/router.py`](../../../daodan/core/router.py) | Generic data-driven `Router` and `CatalogRouter` (zero regexes) gating Step 4 and Step 5 sources against their catalogs | In `daodan/core/` |
| [`daodan/core/pipeline_tree.py`](../../../daodan/core/pipeline_tree.py) | Introspects all adapter declarations, versions, and rules (`declared()`, `tree()`) to generate and verify [`docs/pipeline/`](../../pipeline/index.html) (`viewer/pipeline/data.ts`) | In `daodan/core/` |

## Dynamic subgraph composition

Two mechanisms decide which adapters enter the execution graph, and one query function exposes the live plan across surfaces:

### 1. Tool and framework gating (`CatalogRouter`)

`CatalogRouter(name, catalog, key_of).select(sources, detected)` filters an ordered tuple of candidate adapters using a catalog mapping:

- **Step 4 (`find_modules`):** [`daodan/data/build-tools.json`](../../../daodan/data/build-tools.json) (`premap.BUILD_TOOLS`) maps recognized build-tool IDs from Step 3 (`cargo`, `golang`, `gradle`, `maven`, `bunsh`/`nodejs`/`npm`/`pnpm`/`yarn`, `pip`/`poetry`/`python`/`uv`, `typescript`) to the names (`NAME`) of the pre-map sources they gate ([04 · `find_modules`](../steps/04-find-modules.md)).
- **Step 5 (`find_entry_points`):** `registry_build.READERS` maps recognized framework IDs (`nextjs`, `nuxtjs`, `sveltekit`, `reactrouterdom`, `remixrun`, `angular`, `astro`) to their entry-point introspectors; its other IDs (`sveltejs`, `tailwind`, `vue`) name CSS readers and gate nothing in Step 5 ([05 · `find_entry_points`](../steps/05-find-entry-points.md)).

Routing rules:
1. Any source claimed by the catalog runs only if at least one of its owning IDs is in `detected`.
2. Any unmapped universal source (e.g. `noir`, `compose`, `buildkit`, `renovate`, `gitmodules`, plus currently ungated Step 4 build sources) always passes through in its original order.
3. If the upstream recognizer did not run (`detected is None`), every candidate passes through as a safe fallback.

### 2. Language-to-adapter dependency DAG (`pipeline.plan`)

`pipeline.plan.plan(rows)` reads `(path, {language, status, files})` from the snapshot (`plan.stored(store)` reads `sem_coverage` once parsed, else the Step 1 inventory) and builds `{"nodes": [...], "gaps": [...]}`:

```mermaid
flowchart LR
  RC["read_code:&lt;lang&gt;<br>(host, no needs)"] --> LC["link_calls:&lt;analyzer&gt;<br>(needs: parser nodes,<br>sorted by MIN_FREE)"]
  LC --> RO["run_and_observe:&lt;observer&gt;<br>(container, needs: resolver nodes)"]
```

- **Node schema:** `{id, step, adapter, [version], on: {languages, files, [unit_kinds]}, container, needs}`.
- **Resolver ownership:** the first analyzer in `indexers.analyzers()` (sorted by `(MIN_FREE, NAME)`) that lists a language owns it; analyzers declaring `SNAPSHOT_LANGUAGES` (such as `stylesheet` reading `.vue`/`.svelte`/`.astro`/`.html`) activate whenever the snapshot holds a file of one of those languages (`css`, `markup`, `vue`, `svelte`, `astro`).
- **Dependency blocking (`plan.blocked`):** if a parser failed (`engine_pass.unparsed`) or a resolver failed, a downstream node does not start for the languages waiting on it (while still running for its others) and reports the exact blocking node and cause.
- **Explicit gaps:** any snapshot language with no owning resolver produces `no-analyzer` (unless a `SNAPSHOT_LANGUAGES` analyzer serves it and the snapshot read no code of it with a status in `semantic_store.READ`); any resolved language with no runtime observer produces `no-observer`.

### 3. One live plan across every surface (`pipeline.plan.current`)

The plan is a function, never a pipeline step or a mutable file. Every call to `plan.current(manifest)` computes `{steps, policy, actions, gaps}` directly from the snapshot, event journal, and egress state:

- **Consumed identically by:** the App (`run.plan` via `viewer/app/plan.ts`), MCP (`codebase_map_status`), and CLI (`daodan snapshot plan`).
- **Action kinds (`ACTIONS`):** `read`, `recognize`, `model`, `entries`, `resolve`, `observe`, `explore`, `assemble`.
- **Action states (`ACTION_STATES`):** `pending`, `running`, `done`, `failed`, `skipped`, `not_possible`, `awaiting_approval` (carries waiting `hosts` from `egress`). Download size is unknown ahead of time, so every plan carries the gap `download_size_unknown`.
- **Incremental detail:** steps and policy are complete before execution starts; concrete actions expand as Steps 3–5 write their records. `observe` `alternatives` come from `dynamic-runs/offered.json` (`dynamic.offered_of`); `explore` takes the starts among them, else the starts of `premap.json`.

## Orchestration and freshness rules

`pipeline.run` enforces the step order and error policy:

1. Opens shared analysis scopes: `node_preparation.analysis()` and `egress.analysis(project)` (so `"once"` / `"no"` network decisions last for the analysis and end cleanly afterward).
2. Runs `STEPS` in strict order (`recognize_stack`, `find_modules`, `find_entry_points`, `link_calls`, `run_and_observe`, `assemble_graph`), or a requested `[start..stop]` slice.
3. Checks `_fresh(step, context)` before executing Steps 3–5: when records are fresh, emits `step.skipped` (`reason: "inputs unchanged"`) and reuses their summary. Steps 6–7 skip per analyzer/slot; Step 8 always runs.
4. Enforces each step's `WITHOUT` policy: a `StepFailed` always ends the run (`step.failed`, `{failed, remedy}`); any other exception reaches the caller when `WITHOUT` is `None`, else is logged with `WITHOUT` as remedy (`step.finished` carries `failed`) and the run continues.
5. When the run holds the pass report of `link_calls` (its `pass` marker) and an `assemble_graph` result without `failed`, that report is marked `pipeline_complete` and written again.
6. Every `warning` or `error` event must carry both `cause` and `remedy` (`Bus.emit` refuses one lacking either). An interruption (`BaseException`) records `step.failed` before propagating; steps left open by a killed process are closed by `events.close_open` (`engine_pass._close_steps`) on stop, snapshot replacement, or next pass start.
