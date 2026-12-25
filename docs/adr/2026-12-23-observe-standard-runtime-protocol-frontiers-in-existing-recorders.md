# Observe standard runtime protocol frontiers in existing recorders

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

In [Reject OpenTelemetry auto-instrumentation for runtime frontiers](2026-12-01-reject-opentelemetry-for-runtime-frontiers.md),
OpenTelemetry auto-instrumentation was rejected because its spans carried no snapshot code location (`0/50` spans with
`code.filepath` or `code.lineno`), omitted `db.sql.table`, shadowed `python_record.py`'s `sitecustomize.py`, mutated
callees seen by `javascript_record.js`, and added 70.9 MiB of Node packages. That decision stated the requirement for any
future runtime frontier source: place every observation on a verified snapshot site and leave the call recorders intact.

Meanwhile, ORM queries built dynamically at run time (such as queryset builders or JPA/Hibernate repositories),
persistent application data files opened under the project directory, `Set-Cookie` headers emitted by server route
handlers, and dynamically keyed W3C `Storage` / `CookieStore` operations in the browser cannot be resolved from static
literal arguments alone.

## Decision

Extend Daodan's existing in-container recorders (`python_record.py`, `jvm_record/`, `app.cjs` and `explore.cjs`) to
capture four universal protocol boundaries without naming or special-casing any third-party framework or ORM:

1. **Runtime SQL skeletons (`store:sql/<table>`).**
   - In `python_record.py` (`sys.monitoring`), detect `execute`, `executemany` and `executescript` calls on objects that
     structurally satisfy PEP 249 DB-API 2.0 (`fetchall` + `fetchone`, or `commit` + `rollback`), walk the Python stack
     to the innermost non-test project frame under `DYN_ROOT`, ignore tableless transaction/session control statements
     (`SAVEPOINT`, `RELEASE`, `BEGIN`, `COMMIT`, `ROLLBACK`, `PRAGMA`), normalize PEP 249 `%s` and `%(name)s` parameter
     placeholders to `?`, and strip comments and all string, dollar-quoted and numeric literals in memory (`mask_sql`)
     before storing the deduplicated skeleton.
   - In `jvm_record/Agent.java` and `Recorder.java`, instrument concrete `prepareStatement`, `prepareCall`, `execute`,
     `executeQuery`, `executeUpdate`, `executeLargeUpdate` and `addBatch` methods taking a leading `String` on classes
     referencing `java/sql/`, attribute execution to the innermost loaded project class frame on the thread stack, and
     apply the same in-memory literal masking (`Recorder.maskSql`) before writing `{"sql":[...]}` lines.
   - On the host, `protocol_stores.py` parses each masked skeleton with `daodan.core.languages.sql.statement_tables`
     (`sqlglot`) and resolves multi-schema and multi-module DDL ownership identically to static SQL links.
2. **Runtime persistent data file opens (`store:files/<rel_path>`).**
   - In `python_record.py`, register a CPython PEP 578 `sys.addaudithook` listener for `"open"` events, attributing reads
     and writes inside `DYN_ROOT` to the innermost project frame while excluding `importlib` module loads, temporary and
     system directories, hidden/cache/build directories, compiled artifacts, test files and read-only opens of code
     files that are never written. A temporary directory containing the checkout does not make the project's
     own files temporary. See the [examples and SQL parsing rules](../concepts/flows-and-links.md#how-a-link-is-assembled-from-two-ends).
   - Internal map nodes owning a file or directory member also own matching `store:files/<rel_path>` keys in
     `system_map.py`.
3. **Browser cookies and W3C Web Storage keys (`store:cookies/<name>`, `store:localStorage/<key>`,
   `store:sessionStorage/<key>`).**
   - In `explore.cjs`, extract only RFC 6265 cookie names (before `=`) from `Set-Cookie` headers on app-origin HTTP
     responses during a control press and join them to uniquely matched declared server routes via `REST`.
   - Inject an in-page W3C `Storage`, `Document.prototype.cookie` setter and `CookieStore` key probe recording only
     `(store, link, key)` triples (never values) per pressed control, attributed to the control's resolved client
     handler.
4. **Static and runtime convergence.**
   - Observer runs persist snapshot-digest-bound protocol events in `observed-stores.json` beside `manifest.sqlite`
     (stamped in `flows._links_stamp`), while interval-recorded server apps attach `server_protocol` per pressed control
     in `observed-controls.json`.
   - When an observed access matches a confirmed static store link `(symbol, link, store, key)`, Daodan upgrades the
     existing link to `grades: ["confirmed", "observed"]` instead of duplicating it; otherwise it emits an edge with
     `origin: "osservato"` and `confidence: "observed"`.

## Alternatives considered

- OpenTelemetry auto-instrumentation: rejected in [Reject OpenTelemetry auto-instrumentation for runtime
  frontiers](2026-12-01-reject-opentelemetry-for-runtime-frontiers.md), for the measures in Context.

## Consequences

- ORM queries, persistent data file reads/writes, server `Set-Cookie` responses and browser storage touches exercised by
  `run_and_observe` produce verified `osservato` store links bound to exact snapshot symbols without framework-specific
  rules or extra container dependencies.
- Parameter values, SQL string/numeric literals, file contents, cookie values and Web Storage values are stripped in
  memory inside the container and never reach disk or `flow-links.json`.
- Code paths not executed during `run_and_observe` remain governed by static analysis and explicit gaps; absence of a
  runtime event never refutes a static link.

## Evidence

- [`daodan/core/dynamic/python_record.py`](../../daodan/core/dynamic/python_record.py),
  [`daodan/core/dynamic/jvm_record/Recorder.java`](../../daodan/core/dynamic/jvm_record/Recorder.java),
  [`daodan/core/protocol_stores.py`](../../daodan/core/protocol_stores.py)
- [`tests/test_codebase_map_dynamic_protocol_stores.py`](../../tests/test_codebase_map_dynamic_protocol_stores.py)
- [`docs/concepts/flows-and-links.md`](../concepts/flows-and-links.md#how-a-link-is-assembled-from-two-ends), «How a
  link is assembled from two ends»

## Related

- [Reject OpenTelemetry auto-instrumentation for runtime frontiers](2026-12-01-reject-opentelemetry-for-runtime-frontiers.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
- [Link standard protocol boundaries from HTML5 forms, SQL ASTs and standard-library SCIP tables](2026-12-23-link-standard-protocol-boundaries-from-html-sql-and-stdlib-scip-tables.md)
