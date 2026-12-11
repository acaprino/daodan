# Step 08 · `assemble_graph` — Graph assembly

> **Pipeline position:** Step 8 (`assemble_graph`, final step inside `pipeline.STEPS`; followed by post-pipeline `.daodan` persistence and views)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-8-of-8--assemble_graph-join-modules-routes-and-gaps) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Derive inter-module `imports` and `calls` edges, join compiler-proven HTTP client calls to Step 5's offered routes, and reconcile runtime observations against static edges. Emit the complete blind-spot and seam ledger, then emit `graph.ready` (`graph.failed` when the module graph is not fresh) so views, flows, semantic cards, and the `.daodan` project file can consume one coherent graph.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `assemble_graph` (`AssembleGraph` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | `snapshot`, `modules` (`modules.json`), `entry_points` (`entry-points.json`), `edges` (`engine-edges.sqlite`), `observed` (Step 7 results) |
| **Outputs** | Completed inter-module edges in `modules.json` (`modules.ensure_graph`), the static links (`flows.cached_links`, cached in `flow-links.json`) with their route counts (`offered`, `called`, `linked`, `observed`) in the step's result, gap events, and the `graph.ready` or `graph.failed` event. `pipeline._run` then writes into `engine-report.json` the step's `assembly` (verdict and gaps), `module_graph`, `failed_steps`, `complete` and `pipeline_complete: true` when `link_calls` returned its pass report and `assemble_graph` returned. A `graph.failed` verdict is written too, with `complete` false |
| **Executes project code** | Never (`EXECUTES = "no"`, host only) |
| **Failure policy** | Fatal at step boundary (`WITHOUT = None`), while individual sub-reports (one language's coverage read or static route link computation) catch errors and record them as gaps (`unreadable-language-report`, `routes-unavailable`) without discarding the rest of the graph; a module graph that is not fresh after `ensure_graph` is the gap `module-graph-unavailable`: the step goes on and ends with `graph.failed` |
| **Freshness** | Always runs (`_fresh` does not skip `assemble_graph`), because `pipeline.runtime()` reads runtime gaps from the journal's latest `graph.ready` or `graph.failed` span |

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/pipeline/__init__.py`](../../../daodan/core/pipeline/__init__.py) | `AssembleGraph` (`run`, `routes`, `observed`, `APART`), plus `pipeline.runtime()` runtime coverage aggregator | In `daodan/core/` |
| [`daodan/core/modules.py`](../../../daodan/core/modules.py) | `ensure_graph`: computes inter-module `imports`, `calls`, and `uses` edges from snapshot symbols and proven call edges | In `daodan/core/` |
| [`daodan/core/flows.py`](../../../daodan/core/flows.py), [`http_wrappers.py`](../../../daodan/core/http_wrappers.py), [`link_types.py`](../../../daodan/core/link_types.py), [`link_strategies.py`](../../../daodan/core/link_strategies.py), [`profile_flows.py`](../../../daodan/core/profile_flows.py) | Static HTTP-call-to-route joining (`link_facts`, cached by `cached_links` in `flow-links.json`, schema `flows.LINKS_SCHEMA`), compiler-proven HTTP wrapper detection, REST path schema matching, and rule-based flow tracing (`daodan/flow-rules/v1`): a breadth-first search from each entry handler to the stores it reads or writes, judged edge by edge (`flows._bfs_trace`, `flow_paths._bfs_steps`; see [Graph algorithms](../README.md#graph-algorithms)) | In `daodan/core/` |
| `daodan/data/http-clients.json` | Table of known HTTP client functions as each language's indexer names them (today `fetch` for JavaScript and TypeScript, `requests` for Python); loaded by `http_wrappers.CLIENTS`, so the link code names no client | Data catalog |
| [`daodan/core/node_model.py`](../../../daodan/core/node_model.py), [`visual.py`](../../../daodan/core/visual.py), [`app_view.py`](../../../daodan/core/app_view.py), [`system_levels.py`](../../../daodan/core/system_levels.py) | Unified node taxonomy (24 closed `SPECIES`, 5 derived `natures`: `persone`, `logico`, `dati`, `codice`, `fisico`), technology nodes (`group:technologies`), optional `runnable-box.json` classification overlay (`visual.build_envelope`), and on-demand drill-down view projection | In `daodan/core/` |
| [`daodan/core/project_file.py`](../../../daodan/core/project_file.py), [`project_schema.sql`](../../../daodan/core/project_schema.sql) | Strict SQLite `.daodan` project file (`application_id = 0x44414F44`, `user_version = 1`): versioned revisions, stable object ID reconciliation across renames, manual edits, 3-way conflict tracking, saved network answers, and commands | In `daodan/core/` |
| [`daodan/core/card_store.py`](../../../daodan/core/card_store.py), [`semantic_store.py`](../../../daodan/core/semantic_store.py), [`engines.py`](../../../daodan/core/engines.py) | Post-pipeline semantic cards: `card_store` stores and validates them (`cards.sqlite`); `semantic_store` decides their freshness when they are read, by digest (`CARD_FRESHNESS`, plus `uncovered` for a symbol with no card); and LLM adapter | In `daodan/core/` |

## Mechanics

1. `modules.ensure_graph` reads the module structure written in Step 4 and attaches inter-module `imports`, `calls`, and `uses` edges derived from the snapshot and proven engine edges. The call is not the step's alone: Step 7's commands box and some readers of the module graph make it too (`visual`, `flows`, `system_map`, `system_brief`, `mcp_service`), and the first one completes the file.
2. `AssembleGraph.routes` (`flows.cached_links`) joins static HTTP calls to routes:
   - Loads routes bound in Step 5 (`entry-points.json`) and any project flow rules (`flow-rules.json`); a route only an API specification declares is offered too (`flows._spec_routes`). On a cache miss `flows.link_facts` reads the candidates of the host tree-sitter entry readers of `entries.py` (`entries._cached_rows`; see [05 · `find_entry_points`](05-find-entry-points.md)). The readers run only when their own cache, `entry-candidates.json`, is missing or stale, so another reader of the entries (`entries.candidates`, `entries.cached_syntax`) may have run them first.
   - Finds calls that Step 6 resolved to `daodan/data/http-clients.json`, along with calls to project-local HTTP wrappers that `http_wrappers.py` proved through the compiler (including named keyword arguments resolved by the indexer).
   - Matches each caller and offered route by service, HTTP method and normalized REST path schema (`REST`; an offered route may stand for any service or any method, `ANY_SERVICE`, `ANY_METHOD`). It picks the best route: exact service first, then explicit method, then the most literal segments. None or several best leave no edge and a gap inside the links (`no handler`, `several handlers`), unless the pre-map's deployment profiles choose among several: then one edge per profile (`profile_flows.resolve_route_by_profiles`).
   - The same pass also joins Tauri IPC (`invoke` to `#[tauri::command]`) through the link router of `link_strategies.py`, not only HTTP.
   - Of all this the step keeps the four counts (`offered`, `called`, `linked`, `observed`) and emits one `routes-not-joined` gap with the number of calls linked to no route (`called - linked`). `linked` counts edges, so a call the profiles link several times can hide an unlinked one. The per-call gaps stay in `flow-links.json`.
3. `AssembleGraph.observed` reconciles runtime results for every fresh language in `engine-edges.sqlite`:
   - For a language with observed edges, logs observed sites, edges, and closed static holes.
   - Emits `tests-not-run` for any test run whose state is not `ran`.
   - Emits `not-observed` with Step 7's exact reason when a language stayed static-only.
   - For a language with observed edges, emits `files-not-executed` for files containing calls that no test touched (the gap lists the first 60) and `observed-conflict` when a runtime edge contradicts a static proven edge at the same call site, keeping both edges so the defect stays visible.
4. `AssembleGraph` records blind spots and cross-language seams:
   - `files-missing`: summarizes files omitted from each language's index with top reasons.
   - `no-analyzer`: repeats snapshot languages with no analyzer.
   - `not-joined`: checks `AssembleGraph.APART`, the pairs of separately indexed languages that can call each other (`java/kotlin`, `go/c`, `python/c`, `python/cpp`, `java/c`, `java/cpp`), and warns that cross-boundary symbols may appear external.
5. `AssembleGraph` emits `graph.ready` (its `assembly.state` is `partial` when Step 7 reported `ui_gaps` or a gap of the step remains, a `not-observed` gap not counting while Step 7 did not run or was skipped; else `ready`), or `graph.failed` when the module graph is not fresh, with per-language `{state, engine}` and Step 7's `ui_controls` / `ui_gaps`.
6. `pipeline._run` then sets `pipeline_complete = true` in `engine-report.json` when `link_calls` returned its pass report and `assemble_graph` returned, a `graph.failed` verdict included.

## Reference corpus `.daodan` generation and L1–L4 verification

The 238 reference cases under `examples/<case>/` (`{source,system,graph,commands,expected}.json` + `<case>.daodan`) enforce the module taxonomy from [04 · `find_modules`](04-find-modules.md#canonical-module-taxonomy-module_taxonomypy) and the `.daodan` SQLite format from [`architettura.md`](../../specs/architettura.md#file-di-progetto).

### Technologies vs external services and species coherence

- **Technologies (`group:technologies` → `technology:<id>`):** only [`daodan/data/service-registry.json`](../../../daodan/data/service-registry.json) entries with `category in {"framework", "tool"}`. Libraries (`category == "library"`) stay in the module stack, never as graph nodes. Known aliases (`TECH_ALIASES`: `github-actions` → `github.actions`, `tailwindcss` → `tailwind`, `junit4`/`junit5` → `junit`) always resolve to their canonical `catalog_id`.
- **External services (`external:<id>`):** only external systems, SaaS/cloud services, hosted registries/APIs, infrastructure, or runtime daemons contacted or launched at runtime (`category == "service"`, hosted daemon/runtime, or external host outside the catalog). Frameworks, libraries, and purely local build/test/lint tools are forbidden in `externals`.
- **External `species` coherence:** every external node in `system.json` and `graph.json["externals"]` uses a valid external species (`attore`, `dispositivo`, `filesystem`, `servizio o API`, `gateway`, `database`, `coda`, `autenticazione`, `applicazione`, `altro` — never `schermata`, `funzionalità`, `entità`, `lavoro a orario`, or out-of-catalog values), and any `registry` shared between `system.json` and `graph.json` must carry the exact same species.

### Reference generation protocol (`tests/references/project_files.py --strict`)

1. **`system.json` invariants** (also binding for `system-mapper.md`): exactly **one internal root** (`inside: null`, never an example/tutorial name) whose `name` (or explicit `title`) sets `project.name`; every `store:<id>` member exists in `graph.json["stores"]`; every external node with `registry` (excluding `attore`/`dispositivo`/`filesystem`) exists in `graph.json["externals"]` with the same valid external species; every `inside`, `on`, `entries`, `effects`, and `arrows` ref resolves via `system_map.key()`; no citation points to an empty/out-of-range line or an uncommitted secret `.env` file.
2. **Strict `.daodan` generation (`project_files.py --strict`):** zero silent drops across modules, `module_edges`, routes (including `static` without `handler` and entries without `caller`), stores, externals, external calls, quoted paths with spaces (`parse_place`), and system members (unresolved/ambiguous refs raise `ValueError`); each module uses `ref = f"module:{unit_key}"` and propagates `category`, `kind`, `surfaces`, `runnable` (`module_category`, `module_kind`, `surfaces`, `runnable` in `visual.py`/`project_rows.py`/`app_view.py`); files under `.` outside submodules receive `member` edges to the `.` module so `app_view.view()` reports `unassigned.count == 0`; system flow steps project onto visible nodes via `member`/`step_edges` so `app_view.flow()` stays navigable; `write_from_tree` reads file trees and `git_committed_at` strictly read-only without executing project code.
3. **Derived corpus index:** after regenerating `.daodan` files, `tests/references/case_pages.py` regenerates `docs/real-cases/README.md` (linking each case to `examples/<case>/`); per-case Markdown pages (`case_pages.py --out <dir>`) and the commands register (`real_references.py registry [OUT]`) are generated on demand outside tracked `docs/real-cases/`.

### 4-layer read-only verification (`tests/references/verify_corpus.py`)

| Layer | Target | Blocking checks |
|---|---|---|
| **L1 — SQLite integrity & sync** | `<case>.daodan` | `project_file.open_project`, `project_file.check` = 0 errors, `user_version = 1`, `application_id = 0x44414F44`, valid `project_rows.to_envelope()`, exact sync with `project_files.rows_of(..., strict=True)` |
| **L2 — Cross-file coherence & views** | `source` + `system` + `graph` + `commands` + `expected` + `.daodan` | `module_taxonomy.validate_module_classification` and `duplicate_unit_identities`; `module_edges.kind in MODULE_EDGE_KINDS` and zero self-loops; zero ambiguous `unit` in `commands.json`; no `workspace` with own non-`whole_system` `starts`; zero frameworks/libraries in `externals`; `store:*` parity, `sys_ext_regs <= graph_ext_regs`, and matching valid external species; single internal root / `project.name`; `app_view.view()` with `unassigned.count == 0`; navigable `app_view.flow()`; zero spurious isolated steps |
| **L3 — Manifest completeness** | `graph.json` + `expected.json` vs Git tree | Every `manifest` is a real blob (never `tree`); real manifest coverage (including workspace-root `Cargo.toml`) or declared gap; all `TECH_ALIASES` resolved; `expected.json` `units` aligned with `graph.json` |
| **L4 — Source veracity** | Citations in `system`, `graph`, `commands`, `.daodan` vs GitHub commit | Read-only check (GraphQL batched blobs with automatic raw fallback when `len(text.encode()) < byteSize` for blobs > 512 KB): every path exists at the exact commit, every cited line is in range and **non-empty**, every `has` text matches within ±3 lines, and every symbol/route literal exists in the blob; zero execution of analyzed project code |

**Acceptance gate:** 0 errors across L1–L4 on all 238 cases, green `Verify` on GitHub Actions (`tests/test_module_taxonomy.py`, `tests/references/test_*.py`, `viewer/`), and green core suite on Modal.

## Explicit gaps and edge cases

- **Implemented today:** inter-module `imports`/`calls`/`uses` derivation, static HTTP route joining (`http-clients.json` + `http_wrappers.py`), full runtime/coverage/seam gap reporting, node model (`node_model.py`), technology nodes (`visual.py`), and `.daodan` versioned storage (`project_file.py`).
- **Still evolving (tracked in [`docs/specs/architettura.md`](../../specs/architettura.md) and [`docs/plans/refactoring.md`](../../plans/refactoring.md)):** full multi-protocol graph joining beyond HTTP (events, queues, database tables behind generic link adapters without framework-specific code) and unified drill-down + nature filtering across the entire graph at once.

## Contract departures

- **The step has no file of its own.** The join the contract gives to `assemble_graph` is `flows.link_facts`, kept in `flow-links.json` as a cache any reader can write first (`system_brief`, `system_map`, `flow_paths`, `visual`, `mcp_service`); the step counts it, and its verdict goes into `engine-report.json`, the report of `link_calls`. The cache key (`flows._links_reader_digest`) hashes a hand-written list of code files that omits `link_strategies.py`, which `link_facts` calls, so a change there does not invalidate the cache.
- **A framework is named in the link code.** The contract asks for one adapter per kind of link, with no framework named in the code of the links ([`architettura.md`](../../specs/architettura.md), «Chiamate HTTP e punti di connessione»). `link_strategies.IpcCommandAdapter` is the Tauri `invoke` adapter, and `flows.link_facts` pairs Tauri events itself (`tauri_event`). `tests/test_codebase_map_link_types.py` reads `link_types.py` and the `LINK_FUNCTIONS` of `flows.py`, not `link_strategies.py`.
- **Model-written rules participate in the route union.** `AssembleGraph.routes` loads `flow-rules.json` when present (see [AI touchpoints](../services/ai-touchpoints.md#recorded-link-rules-in-the-route-union)), whereas `pipeline/__init__.py`'s docstring states it counts routes «with no rule of the model».

## Handoffs

- **Upstream:** [02 · `read_code`](02-read-code.md), [04 · `find_modules`](04-find-modules.md), [05 · `find_entry_points`](05-find-entry-points.md), [06 · `link_calls`](06-link-calls.md), [07 · `run_and_observe`](07-run-and-observe.md).
- **Downstream consumers:**
  - Standalone App (`daodan app`, `viewer/app/`): reads `pipeline.plan.current` and `app_view.py`.
  - MCP Server (`daodan mcp`, `mcp_server.py` / `mcp_service.py`): exposes the `codebase_map_*` tools registered in `mcp_server.py` and the resource `daodan://project/live` to coding agents.
  - `senior-review` (`plugins/senior-review/`): queries the map and UI state-intent graph for evidence-bound defect audits.
