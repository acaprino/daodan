# Link standard protocol boundaries from HTML5 forms, SQL ASTs and standard-library SCIP tables

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

Static flow assembly (`flows.link_facts` with `rules=[]`) missed four recurring, language-independent protocol boundaries
even when every fact was already present in the snapshot, the SCIP index or `premap.json`:

1. HTML templates submitting HTTP `GET` or `POST` requests via WHATWG HTML5 `<form action method>` and submit
   `<button|input formaction formmethod>` controls.
2. Client-side W3C Web Storage (`localStorage`, `sessionStorage`), W3C `CookieStore` and standard-library RFC 6265 HTTP
   cookie reads and writes.
3. ANSI/vendor-neutral SQL DDL and DML in `.sql` files and in literal queries passed to standard-library database
   execution interfaces (Python PEP 249 `sqlite3`, Java JDBC `java.sql`, Go `database/sql`), plus map ownership linking
   a `CREATE TABLE` / `CREATE VIEW` file to the resulting table store.
4. HTTP route URLs assembled from constant template interpolations, `+` concatenations of constant strings,
   single-assignment string-keyed entries on a resolved project object (`obj.settings["URI"] = ...`), or unanimous URL
   constants declared in `premap.json` profiles (`configmaps` / `environment`).

In addition, `entries._call` and `entries._arguments` did not unwrap C# `argument` (`name_colon`) or Kotlin
`call_suffix` / `value_arguments` nodes when reading call arguments across grammars.

## Decision

- `daodan/data/protocol-stores.json` lists official platform and language-standard protocol symbols keyed by SCIP
  `(manager, package, descriptors)` (normalized through `code_graph.descriptors` so overload disambiguators such as
  `prepareStatement(+1).` share one signature): W3C DOM `Storage` and `CookieStore` (`lib.dom.d.ts`), Python
  `python-stdlib` (`sqlite3`, `http.cookies`, `os`), Java JDK (`java.sql`, `java.lang.System`) and Go stdlib
  (`database/sql`, `net/http`, `os`). Third-party framework and ORM APIs are excluded from this table.
- `daodan/core/languages/markup.py` (`form_submissions`) reads HTML5 `<form action method>` and submit
  `<button|input formaction formmethod>` attributes from the `tree-sitter-html` syntax tree without regular expressions.
  `daodan/core/protocol_stores.py` (`_collect_forms`) skips `<form method="dialog">`, empty, fragment (`#`), query-only
  (`?`) and non-HTTP schemes, converts value interpolations (`{{ ... }}`, `<%= ... %>`, `${...}`) to `${}`, records
  server-template statement tags (`{% ... %}`, `<% ... %>`, `<? ... ?>`) as explicit gaps rather than letting
  `REST.key` fold `{...}` into `/{}`, and feeds valid `GET`/`POST` keys into `route_calls`.
- `daodan/core/languages/sql.py` (`statement_tables`) parses SQL statements with `sqlglot` ASTs, excluding `WITH` CTE
  aliases (`exp.CTE`), DDL foreign-key `REFERENCES` constraints (`exp.Reference`, `exp.ForeignKey`) and non-table
  `CREATE INDEX` targets. Unquoted `${...}` value holes become a sentinel token accepted in expressions and rejected as
  an explicit gap (`sql: table name is not a literal`) whenever it appears in a table, schema or catalog identifier.
  `protocol_stores.collect` emits `scrive` and `legge` accesses on `store:sql/<table>` (disambiguating schema or
  declaring module only when multiple schemas or modules declare the same table name), sets `"sql": "database"` in
  `store_types`, and records DDL declarations (`CREATE TABLE` / `CREATE VIEW`) in `store_declarations` so
  `system_map._owns` and `system_map._effect_store_proved` connect an internal `database` or `entità` node owning the
  DDL file to `store:sql/<table>`.
- For W3C Web Storage and cookie operations in `protocol-stores.json`, `protocol_stores.collect` extracts only literal
  or constant-folded keys (`store:localStorage/<key>`, `store:sessionStorage/<key>`, `store:cookies/<key>`), never
  reading or persisting values, and records explicit gaps when a key is computed or a `Storage` receiver is neither
  `localStorage` nor `sessionStorage`.
- `flows.Facts.literal` folds constant template holes, binary `+` of two constant strings, single-assignment
  string-keyed map entries whose base resolves lexically or via SCIP (`binding_id` / `value_id`) to a specific project
  declaration without non-literal key writes, and standard-library environment calls whose key has one unanimous value
  or URL path across `premap.json` profiles (`profile_flows.config_constants`). `entries._call`, `entries._arguments`
  and `flows._named` unwrap C# `argument` and Kotlin `value_arguments` nodes.

## Alternatives considered

- Hardcoding third-party web framework or ORM methods (`Response.set_cookie`, `RestTemplate`, SQLAlchemy, Django ORM,
  htmx attributes) in code or unmeasured tables: rejected; violates the zero-overfitting rule and the three-project
  recorded-SCIP threshold of the HTTP client table ADR.
- Matching dictionary reads `d["url"]` by key name alone across the repository without binding the receiver `d` to a
  resolved project declaration: rejected; an unrelated parameter such as `payload["url"]` would falsely match a
  configuration constant of the same key.
- Passing raw server-template tags such as `{% url 'login' %}` to `REST.key`: rejected; `link_types._PATH_PARAMETER`
  treats `{...}` without `/` as a single path parameter `{}` and would falsely match unrelated single-segment routes.

## Consequences

- HTML5 forms, W3C Web Storage, standard-library cookies, `.sql` schemas/seeds, standard-library SQL queries and
  config-backed HTTP URLs produce deterministic `analysis`-generated flow links and verified `system_map` database
  effects with `rules=[]`.
- `tests/test_codebase_map_link_types.py` parses `daodan/core/protocol_stores.py` alongside `flows.py`, `link_types.py`
  and `memory_stores.py` to enforce zero framework, library or tool identifiers in Python link code, and
  `tests/test_codebase_map_patterns.py` enforces zero regular expressions in `protocol_stores.py` and `markup.py`.
- Queries built by dynamic table concatenation, server-template URL helpers (`{% url ... %}`) and third-party ORM or
  cookie wrappers remain explicit gaps or await runtime observation (`run_and_observe`) / project rules.

## Evidence

- [`docs/concepts/flows-and-links.md`](../concepts/flows-and-links.md#how-a-link-is-assembled-from-two-ends),
  «How a link is assembled from two ends»
- [`docs/concepts/map-model.md`](../concepts/map-model.md#what-verified-means), «Evidence for the effects»
- [`daodan/data/protocol-stores.json`](../../daodan/data/protocol-stores.json),
  [`daodan/core/protocol_stores.py`](../../daodan/core/protocol_stores.py),
  [`daodan/core/languages/markup.py`](../../daodan/core/languages/markup.py),
  [`daodan/core/languages/sql.py`](../../daodan/core/languages/sql.py),
  [`daodan/core/flows.py`](../../daodan/core/flows.py),
  [`daodan/core/system_map.py`](../../daodan/core/system_map.py)

## Related

- [Deduce shared in-memory stores from non-local SCIP project values](2026-12-23-deduce-shared-in-memory-stores-from-non-local-scip-project-values.md)
- [List HTTP client functions in a data table keyed by the analyzer's symbol](2026-11-27-list-http-client-functions-in-a-data-table.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
- [Read deployment profiles offline with their official tools](2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md)
