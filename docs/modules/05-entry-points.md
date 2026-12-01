# Module 05 · Entry points (`find_entry_points`)

> **Pipeline position:** Step 5 (`find_entry_points`, third step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-5-of-8--find_entry_points-find-routes-and-ui-entry-handlers) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Discover every external entry into the codebase (HTTP routes, server pages, and UI template events) using each framework's official introspector, OWASP Noir, and host tree-sitter queries. Bind each discovered entry deterministically to its exact handler function in the Step 2 snapshot.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `find_entry_points` (`FindEntryPoints` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 1 `inventory`, Step 2 `snapshot` (for binding), Step 3 `stack` (`found_ids` for framework gating), Step 4 `premap` (toolchains and restored packages) |
| **Outputs** | `entry-points.json` (`daodan/entry-points/v1`) containing `noir_entries`, `framework_entries`, `bound` handler links, `sources`, and `gaps` |
| **Executes project code?** | Yes, only inside Daodan's container (`EXECUTES = "container"` for framework tools and OWASP Noir); host tree-sitter entry queries (`entries.py`) execute nothing |
| **Failure policy** | Non-fatal (`WITHOUT = "the analysis goes on without routes; analyze again"`): Step 6 (`link_calls`) does not depend on entry points |
| **Freshness** | `FindEntryPoints.fresh` checks `entry_points.state` against `inventory_digest`, `premap` `inputs_digest`, active runner, and source versions |

## Source modules and data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/entry_points/__init__.py`](../../daodan/core/entry_points/__init__.py) | Orchestrates `SOURCES`, gates framework adapters via `CatalogRouter` (`_chosen` against `registry_build.READERS`), runs via `premap` runner machinery, and writes `entry-points.json` | Package in `daodan/core/` |
| `daodan/core/entry_points/nextjs.py`, `react_router.py`, `nuxt.py`, `sveltekit.py` | Route/page introspectors (`FRAMEWORK_SOURCES`): `next typegen`, `react-router routes --json` / `remix routes --json`, `nuxt prepare` + `@nuxt/kit`, `svelte-kit sync` | Package in `daodan/core/` |
| `daodan/core/entry_points/angular.py`, `astro.py` | Template compiler introspectors (`TEMPLATE_SOURCES`): Angular `parseTemplate` + template type checker, Astro `@astrojs/compiler` | Package in `daodan/core/` |
| `daodan/core/entry_points/noir.py` | Universal backend route scanner (OWASP Noir in the container; reads backend routes without executing the app) | Package in `daodan/core/` |
| [`daodan/core/binder.py`](../../daodan/core/binder.py) | Deterministic binder (`bind`) linking discovered entries to exact Step 2 snapshot functions | In `daodan/core/` |
| [`daodan/core/entries.py`](../../daodan/core/entries.py) + `daodan/data/entry-queries.json` | Host-side tree-sitter entry readers (`ARGUMENT`, `ATTRIBUTE`, `DECORATOR`, `MANIFEST`, plus `RESIDUAL` net on links) driven by grammar queries in `entry-queries.json` | In `daodan/core/` + data |
| `daodan/core/entry_points/express.py`, `django_app.py`, `fastapi_app.py`, `flask_app.py` | Implemented but intentionally not wired into `SOURCES` (measured on corpus: OWASP Noir already matches or exceeds their route bindings, e.g. 842 vs 342 on Express, 103 vs 47 on Hono) | Package in `daodan/core/` (unwired) |

## Mechanics

1. `entry_points._chosen` gates frameworks via `CatalogRouter("entry_points.readers", READERS, _reader)`, activating a framework source only when Step 3 found its registry ID (`nextjs`, `reactrouterdom`/`remixrun`, `nuxtjs`, `sveltekit`, `angular`, `astro`). `noir` is unmapped in `READERS` and runs universally. If Step 3 did not run (`found is None`), all `SOURCES` run.
2. Dedicated introspectors and OWASP Noir run side by side:
   - When the container is available and a framework's official introspector succeeds, that introspector is the primary source; Noir is a static complement and fallback with explicit provenance, merged and deduplicated by route/mount/router key (keeping conflicts in diagnostics).
   - A successful introspection returning `0` entries is valid and never treated as an error.
   - Without a container, neither framework introspectors nor Noir run; a gap is recorded, and host-side tree-sitter queries (`entries.py` + `entry-queries.json`) still provide UI event/decorator candidates.
3. `binder.py` binds entries to Step 2 snapshot functions without guessing, via three exact forms:
   - Exports (`exports` / `methods`): resolves exported route handlers (e.g. `GET`, `POST`, `loader`, `action`) through the snapshot's export table (`resolver.exported_target`).
   - AST span (`span` + `site`): matches the unique snapshot function with that exact byte/line span (anonymous inline handlers receive their route label).
   - Handler name and site (`handler` + `file:line`): requires *both* the function name and its enclosing line range to agree (never binding by line alone or name alone).
   - Anything without a unique snapshot target carries an explicit `gap` string rather than an ambiguous link.

## Explicit gaps and edge cases

- Under `fast_scan=True` or without a container engine, container sources record `not_run` / container gap; host queries remain available after the pipeline.
- Anonymous default exports (`ANONYMOUS_DEFAULT`) or ambiguous multi-function spans are reported as binding gaps instead of silently picking one handler.
- UI buttons wired dynamically (e.g. via complex client state) are complemented by Step 7's browser exploration (`observed-controls.json`).

## Handoffs

- **Upstream:** [01 · File Inventory](01-file-inventory.md), [02 · Code Reader](02-code-reader.md), [03 · Stack Recognition](03-stack-recognition.md), [04 · Module Discovery](04-module-discovery.md), [Dynamic Planner & Router](dynamic-planner.md).
- **Downstream:**
  - [07 · Dynamic Observation](07-dynamic-observation.md) knows which pages/routes exist to explore.
  - [08 · Graph Assembly](08-graph-assembly.md) joins Step 6's HTTP client calls against Step 5's bound routes (`flows.cached_links`).
