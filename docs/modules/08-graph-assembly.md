# Module 08 · Graph assembly (`assemble_graph`) & post-pipeline persistence

> **Pipeline position:** Step 8 (`assemble_graph`, final step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-8-of-8--assemble_graph-join-modules-routes-and-gaps) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Derive inter-module `imports` and `calls` edges, join compiler-proven HTTP client calls to Step 5's offered routes, and reconcile runtime observations against static edges. Emit the complete blind-spot and seam ledger, then emit `graph.ready` so views, flows, semantic cards, and the `.daodan` project file can consume one coherent graph.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `assemble_graph` (`AssembleGraph` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | `snapshot`, `modules` (`modules.json`), `entry_points` (`entry-points.json`), `edges` (`engine-edges.sqlite`), `observed` (Step 7 results) |
| **Outputs** | Completed inter-module edges (`modules.ensure_graph`), cached static HTTP route links (`flows.cached_links`), gap events, `graph.ready` event, and `pipeline_complete: true` in `engine-report.json` |
| **Executes project code?** | Never (`EXECUTES = "no"`, host only) |
| **Failure policy** | Fatal at step boundary (`WITHOUT = None`), while individual sub-reports (one language's coverage read or static route link computation) catch and log errors without discarding the rest of the graph |
| **Freshness** | Always runs (`_fresh` does not skip `assemble_graph`), because `pipeline.runtime()` reads runtime gaps from the journal's latest `graph.ready` span |

## Source modules & data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) | `AssembleGraph` (`run`, `routes`, `observed`, `APART`), plus `pipeline.runtime()` runtime coverage aggregator | In `daodan/core/` |
| [`daodan/core/modules.py`](../../daodan/core/modules.py) | `ensure_graph`: computes inter-module `imports` and `calls` edges from snapshot symbols and proven call edges | In `daodan/core/` |
| [`daodan/core/flows.py`](../../daodan/core/flows.py), [`http_wrappers.py`](../../daodan/core/http_wrappers.py), [`link_types.py`](../../daodan/core/link_types.py) | Static HTTP-call-to-route joining (`cached_links`), compiler-proven HTTP wrapper detection, REST path schema matching, and rule-based flow tracing (`daodan/flow-rules/v1`): a breadth-first search from each entry handler to the stores it reads or writes, judged edge by edge (`flows._bfs_trace`, `flow_paths._bfs_steps`; see [Graph algorithms](README.md#graph-algorithms)) | In `daodan/core/` |
| `daodan/data/http-clients.json` | Table of known HTTP client functions as named by each language's compiler (used by `flows.py` without framework-specific code) | Data catalog |
| [`daodan/core/node_model.py`](../../daodan/core/node_model.py), [`visual.py`](../../daodan/core/visual.py), [`app_view.py`](../../daodan/core/app_view.py), [`system_levels.py`](../../daodan/core/system_levels.py) | Unified node taxonomy (24 closed `SPECIES`, 5 derived `natures`: `persone`, `logico`, `dati`, `codice`, `fisico`), technology nodes (`group:technologies`), on-demand drill-down view projection | In `daodan/core/` |
| [`daodan/core/project_file.py`](../../daodan/core/project_file.py), [`project_schema.sql`](../../daodan/core/project_schema.sql) | Strict SQLite `.daodan` project file (`application_id = 0x44414F44`, `user_version = 1`): versioned revisions, stable object ID reconciliation across renames, manual edits, 3-way conflict tracking, saved network answers, and commands | In `daodan/core/` |
| [`daodan/core/card_store.py`](../../daodan/core/card_store.py), [`engines.py`](../../daodan/core/engines.py) | Post-pipeline semantic cards (`cards.sqlite`, digest-checked freshness: `fresh`, `stale_body`, `stale_interface`, `stale_callee`, `orphan`, `uncovered`) and LLM adapter | In `daodan/core/` |

## Mechanics

1. `modules.ensure_graph` reads the module structure written in Step 4 and attaches inter-module `imports` and `calls` edges derived from the snapshot and proven engine edges.
2. `AssembleGraph.routes` (`flows.cached_links`) joins static HTTP calls to routes:
   - Loads routes bound in Step 5 (`entry-points.json`) and any project flow rules (`flow-rules.json`).
   - Finds calls that Step 6 resolved to `daodan/data/http-clients.json`, along with calls to project-local HTTP wrappers that `http_wrappers.py` proved through the compiler (including named keyword arguments resolved by the indexer).
   - Matches each caller and offered route by HTTP method and normalized REST path schema (`REST`). It picks the most literal route, marks ties as uncertain, and flags unmatched calls as `routes-not-joined`.
3. `AssembleGraph.observed` reconciles runtime results for every fresh language in `engine-edges.sqlite`:
   - Logs observed sites, edges, and closed static holes.
   - Emits `tests-not-run` for any test run whose state is not `ran`.
   - Emits `not-observed` with Step 7's exact reason when a language stayed static-only.
   - Emits `files-not-executed` for files containing calls that no test touched.
   - Emits `observed-conflict` when a runtime edge contradicts a static proven edge at the same call site, and keeps both edges so the defect stays visible.
4. `AssembleGraph` records blind spots and cross-language seams:
   - `files-missing`: summarizes files omitted from each SCIP index with top reasons.
   - `no-analyzer`: repeats snapshot languages with no analyzer.
   - `not-joined`: checks `AssembleGraph.APART`, the pairs of separately indexed languages that can call each other (`java/kotlin`, `go/c`, `python/c`, `python/cpp`, `java/c`, `java/cpp`), and warns that cross-boundary symbols may appear external.
5. `AssembleGraph` emits `graph.ready` with per-language states and Step 7's `ui_controls` / `ui_gaps`, and sets `pipeline_complete = true` in `engine-report.json`.

## Current state vs. target architecture

- **Implemented today:** inter-module `imports`/`calls` derivation, static HTTP route joining (`http-clients.json` + `http_wrappers.py`), full runtime/coverage/seam gap reporting, node model (`node_model.py`), technology nodes (`visual.py`), and `.daodan` versioned storage (`project_file.py`).
- **Still evolving (tracked in [`docs/specs/architettura.md`](../specs/architettura.md) & [`docs/plans/refactoring.md`](../plans/refactoring.md)):** full multi-protocol graph joining beyond HTTP (events, queues, database tables behind generic link adapters without framework-specific code) and unified drill-down + nature filtering across the entire graph at once.

## Handoffs

- **Upstream:** All previous steps ([02](02-code-reader.md), [04](04-module-discovery.md), [05](05-entry-points.md), [06](06-call-resolution.md), [07](07-dynamic-observation.md)).
- **Downstream consumers:**
  - Standalone App (`daodan app`, `viewer/app/`): reads `pipeline.plan.current` and `app_view.py`.
  - MCP Server (`daodan mcp`, `mcp_server.py` / `mcp_service.py`): exposes 27 JSON tools (`codebase_map_*`) to coding agents.
  - `senior-review` (`plugins/senior-review/`): queries the map and UI state-intent graph for evidence-bound defect audits.
