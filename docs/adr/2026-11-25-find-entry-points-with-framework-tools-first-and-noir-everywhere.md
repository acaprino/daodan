# Find entry points with each framework's own tool first and Noir on every project

- **Status:** Accepted
- **Date:** 2026-11-25 (pipeline contract; binding and source gating settled 2026-11-27)

## Context

`find_entry_points` must say where a user or a request enters the code: HTTP routes, server pages and template events,
each bound to the function that handles it. Two kinds of official tool give routes. A framework's own introspection
(Next.js's own list of pages, `react-router routes`, `nuxt prepare`, `svelte-kit sync`, the Angular and Astro compilers) knows
pages and template events, but exists only for some frameworks and needs the project loaded. OWASP Noir scans backend
routes of many frameworks statically, without executing the application, but misses what only the framework knows.
Both run only in Daodan's container (`EXECUTES = "container"`, [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)), Noir without executing the application. A guessed handler would put a false
edge in every flow that starts there.

## Decision

- Noir runs on every project; a framework's source runs only where `recognize_stack` found its registry id
  (`entry_points._chosen` with `CatalogRouter` over `registry_build.READERS`, failing open when the stack did not run)
  and only in the folders whose `package.json` declares its package (`frameworks.folders`). Sources: `entry_points.SOURCES`
  in `daodan/core/entry_points/__init__.py`.
- The record `entry-points.json` keeps every source's rows apart: no two rows are one fact.
- One route is one entry: where a bound, gap-free row of a framework source has the same path schema in the same file
  or on the same function with a compatible method, Noir's row is dropped; otherwise both stay
  (`entry_points.one_entry`, called by `flows.link_facts` when the links are made). The syntax readers and the link
  rules follow the same principle, for controls too (`flows._read_once`): the row that says less is dropped, a route
  without a path where a tool declares one with its path on the same function, and a rule's row where a reader has the
  same function at the same place.
- Binding is deterministic and never guesses (`entry_points.bound`, `binder.bind`): through the snapshot's export table,
  or by handler name and site. A row without exactly one target carries an explicit gap, never an ambiguous link.
- A source that fails is a gap of that source (`source_failed`, `model_failed`), never a failed step. An
  introspection that succeeds with zero entries is no failure. Without a container neither the framework tools nor Noir
  run: the host tree-sitter queries (`daodan/data/entry-queries.json`, `entries.py`) still give UI event and decorator
  candidates, and the gap says why.

## Alternatives considered

- Noir alone: rejected; it does not give pages or template events, which only the framework's tool states.
- Hand-written route readers for frameworks without a usable tool: removed after measurement
  ([decision of 2026-12-09](2026-12-09-take-express-hono-django-fastapi-and-flask-routes-from-noir-only.md)).

- Keep a rule's row beside the tool's: rejected; the model is asked twice about one start and can record one path
  under two names. On two measured projects 39 of 106 and 29 of 155 entries were such copies.

## Consequences

- The syntax readers and the rules give no path to compare. Where a tool finds only one of the two routes of a function,
  the other adds no entry; the function and its flow stay.
- The union is made with the links, not in the step's record, so the static entries of a project live in
  `entry-points.json`, `entry-candidates.json` (the host readers' cache) and the pre-map's manifest entries.
- Anonymous default exports and ambiguous multi-function spans stay binding gaps; Step 7's exploration can prove the
  handler of a control that the static pass leaves open.
- The union key has no mount or router context, and no diagnostic records a dropped Noir row or a conflict between the
  two sources; the contract (`docs/architecture/steps/06-find-entry-points.md`, «Route sources») asks for both, so this is an open departure.

## Evidence

- [Step 06 · `find_entry_points`](../architecture/steps/06-find-entry-points.md)
- [`benchmarks/blind-discovery`](../../benchmarks/blind-discovery/README.md#what-the-two-runs-lost)
- [`tests/test_codebase_map_flows_declared_routes.py`](../../tests/test_codebase_map_flows_declared_routes.py),
  [`tests/test_codebase_map_flows_noir_binding.py`](../../tests/test_codebase_map_flows_noir_binding.py)
- [`tests/test_codebase_map_entry_binder.py`](../../tests/test_codebase_map_entry_binder.py),
  [`tests/test_codebase_map_entry_sources.py`](../../tests/test_codebase_map_entry_sources.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
