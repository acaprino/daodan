# Step 05 · `find_entry_points` — Entry points

> **Pipeline position:** Step 5 (`find_entry_points`, third step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../how-daodan-works.md#step-5-of-8--find_entry_points-find-routes-and-ui-entry-handlers) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Discover every external entry into the codebase (HTTP routes, server pages, and UI template events) using each framework's official introspector, OWASP Noir, and host tree-sitter queries. Bind each discovered entry deterministically to its exact handler function in the Step 2 snapshot.

Today the step runs the framework introspectors and Noir, and binds the routes of Noir and of `FRAMEWORK_SOURCES`. The host tree-sitter entry readers (`entries.py`) run when the links are made (see [Contract departures](#contract-departures)).

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `find_entry_points` (`FindEntryPoints` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 1 `inventory`, Step 2 `snapshot` (for binding), Step 3 `stack` (`found_ids` for framework gating), Step 4 `premap` (toolchains and restored packages) |
| **Outputs** | `entry-points.json` (`daodan/entry-points/v1`): `binding`, `inputs_digest`, `sources`, `noir_entries` (when Noir ran, even with no row) and `framework_entries` (only when a framework source stated rows), each row with its `sources`; `gaps`, `egress`, and `bound` (`{reading, rows, route_named}`) once the snapshot is read |
| **Executes project code** | Yes, only inside Daodan's container (`EXECUTES = "container"` for framework tools and OWASP Noir); the host tree-sitter entry readers (`entries.py`), which run when the links are made, execute nothing |
| **Failure policy** | Non-fatal (`WITHOUT = "the analysis goes on without routes; analyze again"`): Step 6 (`link_calls`) does not depend on entry points. The one exception is a snapshot that cannot be read: `_inventory_only` raises `StepFailed` and the run stops at this step. A source that raises never fails the step: it becomes a `source_failed` or `source_unavailable` gap (state `failed` or `unavailable`). A framework tool that exits non-zero, is ended by `timeout` or prints an unknown layout is a `model_failed` gap of a source that still ends `ran`, so that gap does not make the record stale. Noir exiting non-zero raises and is `source_failed`. No runner or no engine gives the state `not_run` with the gap `model_not_run` |
| **Freshness** | `FindEntryPoints.fresh` checks `entry_points.state` against `inventory_digest`, root, a digest of the pre-map it read (`_premap_inputs`: its `inputs_digest`, `packages`, `toolchains` and the restores it refuses), and `NAME@VERSION` of the chosen sources; with a runner (`premap.freshness`), the record is stale while a source is `failed`, `unavailable` or `not_run` (a `not_run` whose recorded cause is `DAODAN_CONTAINER=off`, still set, is kept) or after an egress answer changed; `bound` has its own stamp (`reading`) |

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/entry_points/__init__.py`](../../../daodan/core/entry_points/__init__.py) | Orchestrates `SOURCES`, gates framework adapters via `CatalogRouter` (`_chosen` against `registry_build.READERS`), runs via `premap` runner machinery, and writes `entry-points.json` | Package in `daodan/core/` |
| `daodan/core/entry_points/nextjs.py`, `react_router.py`, `nuxt.py`, `sveltekit.py` | Route/page introspectors (`FRAMEWORK_SOURCES`): `next typegen`, `react-router routes --json` / `remix routes --json`, `nuxt prepare` + `@nuxt/kit`, `svelte-kit sync` | Package in `daodan/core/` |
| `daodan/core/entry_points/angular.py`, `astro.py` | Template compiler introspectors (`TEMPLATE_SOURCES`): Angular `parseTemplate` + template type checker, Astro `@astrojs/compiler` | Package in `daodan/core/` |
| `daodan/core/entry_points/noir.py` | Universal backend route scanner (OWASP Noir `1.5.0` in the container, `noir scan /work -f json --no-log`; reads backend routes without executing the app) | Package in `daodan/core/` |
| [`daodan/core/binder.py`](../../../daodan/core/binder.py) | Deterministic binder (`bind`) linking discovered entries to exact Step 2 snapshot functions | In `daodan/core/` |
| [`daodan/core/entries.py`](../../../daodan/core/entries.py) + `daodan/data/entry-queries.json` | Host-side tree-sitter entry readers (`ARGUMENT`, `ATTRIBUTE`, `DECORATOR`, plus the `RESIDUAL` net on links) driven by grammar queries in `entry-queries.json`; the `MANIFEST` rows come from the pre-map (`entry_points/flow_entries.py`: Cargo bins, `project.*` entry points, workflow triggers, Compose services). The step's sources use this module only as a library (queries and parsing helpers); its readers run when the links are made | In `daodan/core/` + data |
| `daodan/core/entry_points/express.py` | Host tree reader of Express and Hono (`SECTIONS`), listed in `TREE_SOURCES`: that tuple only names its readers for `one_entry` and for the rules; no step calls `express.rows()`. The comment beside it gives the reason (Noir bound more routes on the measured corpus: 842 against 342 on Express, 103 against 47 on Hono; the benchmark READMEs it cites are not in the repository) | Package in `daodan/core/` (not run) |
| `daodan/core/entry_points/django_app.py`, `fastapi_app.py`, `flask_app.py` with their container scripts `django_routes.py`, `fastapi_routes.py`, `flask_routes.py` and `python_script.py` | Imported by nothing outside `tests/` (the tests and the benchmark plans of `tests/fixtures/benchmarks/`); `container_runner.TOOLS` still has a `flask` entry that unpacks `flask_routes.py`, for commands only `flask_app.py` makes. On the measured applications Noir gave the same routes (`daodan/core/pipeline_tree.py`: «Sulle app misurate Noir dava lo stesso»). The contract decides that Django, FastAPI and Flask have no dedicated source (routes come from Noir and the tree-sitter queries) | Package in `daodan/core/` (unwired) |

## Mechanics

1. `entry_points._chosen` gates frameworks via `CatalogRouter("entry_points.readers", catalog, _reader)` (`catalog` is built from `registry_build.READERS`), activating a framework source only when Step 3 found its registry ID (`nextjs`, `reactrouterdom`/`remixrun`, `nuxtjs`, `sveltekit`, `angular`, `astro`). `noir` is unmapped in `READERS` and runs universally. If Step 3 did not run (`found is None`), all `SOURCES` run. A second gate follows: a framework source runs only in the folders whose `package.json` declares its package (`frameworks.folders`), else it ends `not_needed`.
2. The sources run in `SOURCES` order (Noir first, then each gated framework source), and the record keeps every source's rows apart (`IDENTITY` joins nothing: no two rows are one fact):
   - The union with Noir is made later, when the links are made: `entry_points.one_entry` (called by `flows.link_facts`) drops Noir's route where a bound, gap-free framework row has the same path schema in the same file or on the same function with a compatible method, and keeps it otherwise.
   - No diagnostic records the dropped row or a conflict between the two sources: a Noir route with a method no framework row of that file and path carries stays a row of its own. The key has no mount or router. The contract asks for a key that includes context, mount or router where needed, and for conflicts kept in diagnostics (`docs/specs/architettura.md`, «Convivenza tra sorgente dedicata e Noir in `find_entry_points`»).
   - A successful introspection returning `0` entries is no failure: the source ends `ran`, never `failed`. Next.js, React Router and Nuxt then state a `model_partial` gap (no block, no route of the known layout).
   - Without a container, neither framework introspectors nor Noir run and a gap is recorded; the host tree-sitter readers still give UI event and decorator candidates when the links are made.
3. Once the snapshot is read, `entry_points.bound` binds the routes of Noir and of `FRAMEWORK_SOURCES` with `binder.py`, without guessing, via three exact forms:
   - Exports (`exports` / `methods`): resolves exported route handlers (e.g. `GET`, `POST`, `loader`, `action`) through the snapshot's export table (`resolver.exported_target`).
   - AST span (`span` + `site`): matches the unique snapshot function with that exact byte/line span (anonymous inline handlers receive their route label). Only the tree reader `express.py` gives a span, so no row of the step binds this way today.
   - Handler name and site (`handler` + `file:line`): the one function of that name whose lines hold the line. For Noir only, failing that, the one function that starts at the line when Noir's name agrees with it (`_agrees`: same name or qualified name, same last segment, the owning class, a factory; a function written with no name takes any).
   - Anything without a unique snapshot target carries an explicit `gap` string rather than an ambiguous link. The exception is an export the module does not make: it is no gap when another export of the row is bound or the row's exports are optional (`exports_optional`, a layout's data functions). A row whose exports are not optional and none of which is found is a gap.
   - The template events of Angular are bound when the links are made, by `angular.bind` in `entries.compiled`. Astro's rows always carry a gap and are bound to no function.

## Explicit gaps and edge cases

- Under `fast_scan=True` or without a container engine, container sources record `not_run` / container gap; the host readers still run when the links are made.
- Anonymous default exports (`ANONYMOUS_DEFAULT`) or ambiguous multi-function spans are reported as binding gaps instead of silently picking one handler.
- UI buttons wired dynamically (e.g. via complex client state) are complemented by Step 7's browser exploration (`observed-controls.json`).

## Contract departures

The contract gives `find_entry_points` «routes, pages and events, each bound to its function». Today part of that is done outside the step:

- **The host tree-sitter readers run with the links.** `FindEntryPoints.run` finds entries only through `entry_points.ensure`. The readers of `entries.py` run through `entries._cached_rows`, which `flows.link_facts` calls, and `entries.cached_syntax` for the candidates given outside the pipeline (`flow_questions`, `system_brief`, `mcp_service`, the command line of `flows`). Their rows are kept in `entry-candidates.json`, never in `entry-points.json`. They first run inside the pipeline in Step 8 (`AssembleGraph.routes` → `flows.cached_links` → `link_facts`), then whenever one of those callers finds the key of `entry-candidates.json` stale (`entries._stored_rows`).
- **The union of the sources is made with the links** (`entry_points.one_entry`, called by `flows.link_facts`), not in the record.
- **The static entries of a project are not in one file:** `entry-points.json` (the step), `entry-candidates.json` (the tree readers' cache) and, for the manifests' starts, the pre-map (`premap.json`, read by `flow_entries.evidence`).

## Handoffs

- **Upstream:** [01 · `list_files`](01-list-files.md), [02 · `read_code`](02-read-code.md), [03 · `recognize_stack`](03-recognize-stack.md), [04 · `find_modules`](04-find-modules.md), [Pipeline orchestration](../services/pipeline-orchestration.md).
- **Downstream:**
  - [07 · `run_and_observe`](07-run-and-observe.md) knows which pages/routes exist to explore.
  - [08 · `assemble_graph`](08-assemble-graph.md) joins Step 6's HTTP client calls against Step 5's bound routes (`flows.cached_links`).
