# Module 08 · Graph assembly (`assemble_graph`) & post-pipeline persistence

> **Pipeline position:** Step 8 (`assemble_graph`, final step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-8-of-8--assemble_graph-join-modules-routes-and-gaps) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Complete the module graph with inter-module `imports`, `calls` and `uses` edges, count how many compiler-proven HTTP client calls the static links join to offered routes, and reconcile runtime observations against static edges. Emit the complete blind-spot and seam ledger, then emit `graph.ready` so views, flows, semantic cards, and the `.daodan` project file can consume one coherent graph.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `assemble_graph` (`AssembleGraph` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | `snapshot`, `modules` (`modules.json`), `entry_points` (`entry-points.json`), `edges` (`engine-edges.sqlite`), `observed` (Step 7 results) |
| **Outputs** | Completed inter-module edges in `modules.json` (`modules.ensure_graph`), the route counts (`offered`, `called`, `linked`, `observed`) of `flows.cached_links`, whose links stay in its cache `flow-links.json`, gap events, and the `graph.ready` event. The step has no record of its own (see «Known defects»). `pipeline._run` then writes `pipeline_complete: true` in `engine-report.json` when `link_calls` passed and `assemble_graph` did not fail |
| **Executes project code?** | Never (`EXECUTES = "no"`, host only) |
| **Failure policy** | Fatal at step boundary (`WITHOUT = None`), while individual sub-reports (one language's coverage read or static route link computation) catch and log errors without discarding the rest of the graph; a module graph that is not fresh after `ensure_graph` is logged and the step continues |
| **Freshness** | Always runs (`_fresh` does not skip `assemble_graph`), because `pipeline.runtime()` reads runtime gaps from the journal's latest `graph.ready` span |

## Source modules & data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) | `AssembleGraph` (`run`, `routes`, `observed`, `APART`), plus `pipeline.runtime()` runtime coverage aggregator | In `daodan/core/` |
| [`daodan/core/modules.py`](../../daodan/core/modules.py) | `ensure_graph`: completes `modules.json` with inter-module `imports`, `calls` and `uses` edges; `calls` come from the edge view (the lexical resolver overridden by the engine edge store, `module_derive._call_edges`) | In `daodan/core/` |
| [`daodan/core/flows.py`](../../daodan/core/flows.py), [`http_wrappers.py`](../../daodan/core/http_wrappers.py), [`link_types.py`](../../daodan/core/link_types.py), [`link_strategies.py`](../../daodan/core/link_strategies.py), [`profile_flows.py`](../../daodan/core/profile_flows.py) | The join of entries, HTTP calls, routes and stores (`link_facts`, cached by `cached_links` in `flow-links.json`, schema `daodan/flow-links/v4`), compiler-proven HTTP wrapper detection, REST path schema matching, and rule-based flow tracing (`daodan/flow-rules/v1`) | In `daodan/core/` |
| `daodan/data/http-clients.json` | Table of known HTTP client functions of JavaScript, TypeScript and Python (11 today), as their indexers name them (used by `flows.py` without framework-specific code) | Data catalog |
| [`daodan/core/node_model.py`](../../daodan/core/node_model.py), [`visual.py`](../../daodan/core/visual.py), [`app_view.py`](../../daodan/core/app_view.py), [`system_levels.py`](../../daodan/core/system_levels.py) | Unified node taxonomy (24 closed `SPECIES`, 5 derived `natures`: `persone`, `logico`, `dati`, `codice`, `fisico`), technology nodes (`group:technologies`), on-demand drill-down view projection | In `daodan/core/` |
| [`daodan/core/project_file.py`](../../daodan/core/project_file.py), [`project_schema.sql`](../../daodan/core/project_schema.sql) | Strict SQLite `.daodan` project file (`application_id = 0x44414F44`, `user_version = 1`): versioned revisions, stable object ID reconciliation across renames, manual edits, 3-way conflict tracking, saved network answers, and commands | In `daodan/core/` |
| [`daodan/core/card_store.py`](../../daodan/core/card_store.py), [`engines.py`](../../daodan/core/engines.py) | Post-pipeline semantic cards (`cards.sqlite`, digest-checked freshness: the five states of `semantic_store.CARD_FRESHNESS`, plus `uncovered` for a symbol with no card) and LLM adapter | In `daodan/core/` |

## Mechanics

1. `modules.ensure_graph` reads the module structure written in Step 4 and attaches inter-module `imports`, `calls` and `uses` edges. `calls` are derived only when a declared or proposed module exists (else the gap `calls_unavailable`), from the edge view as it is at that moment. The call is not the step's alone: any reader of the module graph makes it too (`visual`, `flows`, `system_map`, `system_brief`, MCP), and the first one completes the file.
2. `AssembleGraph.routes` (`flows.cached_links`) joins static HTTP calls to routes:
   - Offered routes are the routes bound in Step 5 (`entry-points.json`), the `offre` entries of the project's flow rules (`flow-rules.json`) and the routes of API specifications. On a cache miss this is also where the host tree-sitter entry readers of `entries.py` first run ([05 · Entry Points](05-entry-points.md)).
   - Finds calls that Step 6 resolved to `daodan/data/http-clients.json`, along with calls to project-local HTTP wrappers that `http_wrappers.py` proved through the compiler (including named keyword arguments resolved by the indexer).
   - Joins a call to the one offered route with the same service, method and number of path segments that ranks best (`REST`: exact service first, then explicit method, then literal segments). None or several best leave no edge and a gap inside the links (`no handler`, `several handlers`), unless the pre-map's deployment profiles choose among several: then one edge per profile.
   - The link router also joins Tauri IPC (`invoke` to `#[tauri::command]`, `link_strategies.py`), not only HTTP.
   - Of all this the step keeps the four counts and emits one `routes-not-joined` gap with the number of calls linked to no route (`called - linked`; `linked` counts edges, so a call the profiles link several times can hide an unlinked one). The per-call gaps stay in `flow-links.json`.
3. `AssembleGraph.observed` reconciles runtime results for every fresh language in `engine-edges.sqlite`:
   - Logs observed sites, edges, and closed static holes.
   - Emits `tests-not-run` for any test run whose state is not `ran`.
   - Emits `not-observed` with Step 7's exact reason when a language stayed static-only.
   - For a language with observed edges, emits `files-not-executed` for files containing calls that no test touched (the first 60 files) and `observed-conflict` when a runtime edge contradicts a static proven edge at the same call site, keeping both edges so the defect stays visible; a language with none gets only `not-observed`.
4. `AssembleGraph` records blind spots and cross-language seams:
   - `files-missing`: summarizes files omitted from each SCIP index with top reasons.
   - `no-analyzer`: repeats snapshot languages with no analyzer.
   - `not-joined`: checks `AssembleGraph.APART`, the pairs of separately indexed languages that can call each other (`java/kotlin`, `go/c`, `python/c`, `python/cpp`, `java/c`, `java/cpp`), and warns that cross-boundary symbols may appear external.
5. `AssembleGraph` emits `graph.ready` with per-language `{state, engine}` and Step 7's `ui_controls` / `ui_gaps`.

## Current state vs. target architecture

- **Implemented today:** inter-module `imports`/`calls`/`uses` derivation, static HTTP route joining (`http-clients.json` + `http_wrappers.py`), full runtime/coverage/seam gap reporting, node model (`node_model.py`), technology nodes (`visual.py`), and `.daodan` versioned storage (`project_file.py`).
- **Still evolving (tracked in [`docs/specs/architettura.md`](../specs/architettura.md) & [`docs/plans/refactoring.md`](../plans/refactoring.md)):** full multi-protocol graph joining beyond HTTP (events, queues, database tables behind generic link adapters without framework-specific code) and unified drill-down + nature filtering across the entire graph at once.

## Known defects

Read in the code on 7 December 2026; no test reproduces them yet.

- **The `calls` edges of `modules.json` are those of its first completion.** The freshness of the module graph (`modules.graph_state`, `_inputs_digest`) looks at the inventory digest, the proposals ledger and the logical digest, never at `engine-edges.sqlite`. A reader that completes the file before `link_calls` ends (the App opens the map while the detached pass runs) leaves lexical-only edges there; the step then finds the graph fresh, and a later observed run does not update it either.
- **The step has no artifact of its own.** The join the contract gives to `assemble_graph` is `flows.link_facts`, kept in `flow-links.json` as a cache any reader can write first; the step counts it. Its cache key hashes a hand-written list of code files that omits `link_strategies.py`, which `link_facts` calls, so a change there does not invalidate the cache.
- **A framework is named in the generic link code.** The contract asks for «one adapter per kind of link, with no framework named in the code of the links»; `link_strategies.py` holds the Tauri `invoke` adapter.

## Handoffs

- **Upstream:** All previous steps ([02](02-code-reader.md), [04](04-module-discovery.md), [05](05-entry-points.md), [06](06-call-resolution.md), [07](07-dynamic-observation.md)).
- **Downstream consumers:**
  - Standalone App (`daodan app`, `viewer/app/`): reads `pipeline.plan.current` and `app_view.py`.
  - MCP Server (`daodan mcp`, `mcp_server.py` / `mcp_service.py`): exposes 28 tools (`codebase_map_*`) and the resource `daodan://project/live` to coding agents.
  - `senior-review` (`plugins/senior-review/`): queries the map and UI state-intent graph for evidence-bound defect audits.
