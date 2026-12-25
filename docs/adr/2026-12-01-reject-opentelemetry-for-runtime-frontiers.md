# Reject OpenTelemetry auto-instrumentation for runtime frontiers

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

The static links meet on routes and `store:` nodes, and the call recorders see every call inside the project. Neither
says which table a query touched or which route a client reached when the key is computed at run time. OpenTelemetry's
official auto-instrumentation records exactly these frontiers (HTTP server and client, database, cache, queue), so it
was measured as a possible source before writing any code for it.

The rule, written before the measurement: adopt OpenTelemetry only if, on **both** primary apps (`js-vue-pnpm` and
`py-fastapi-compose`), it gives frontiers the static links do not have, **each bound to a site of the snapshot**
(project file and line or symbol, without guessing).

## Decision

- Daodan does not run OpenTelemetry. Runtime calls come only from the exact recorders (`*_record.*`) of
  `run_and_observe`.
- When an explored app runs beside non-HTTP services (configured or declared), `dynamic.app.observe` reports the gap
  `frontiers_not_observed` (`app.FRONTIERS_GAP`) naming those services; database, cache, queue and server-side client
  links rest on the static links and the call recorders.

## Alternatives considered

- OpenTelemetry auto-instrumentation (`@opentelemetry/sdk-node` with `@opentelemetry/auto-instrumentations-node`;
  `opentelemetry-distro` with `opentelemetry-instrument`), file exporter, no network: measured on a real container
  and rejected:
  - primary apps 0/2: no span on the Vite app, and on FastAPI one frontier the static links already had;
  - on two diagnostic apps with live Postgres, Redis and HTTP clients, 0 of 50 spans carried `code.filepath`,
    `code.lineno` or `code.function`, so no new frontier could be placed on the snapshot;
  - `db.sql.table` was empty on every SQL span, and Redis keys were redacted;
  - it shadowed `python_record.py` (its `sitecustomize.py` comes first on `PYTHONPATH`) and changed the callees
    `javascript_record.js` records (monkey-patching);
  - 70.9 MiB of packages on Node.

## Consequences

- A frontier that neither the static links nor the recorders'
  [protocol observations](2026-12-23-observe-standard-runtime-protocol-frontiers-in-existing-recorders.md) read (a
  cache or queue key computed at run time) stays a gap with its cause, and an explored app beside non-HTTP services
  carries `frontiers_not_observed`; nothing guesses a target.
- A new runtime source for frontiers must place each one on a snapshot site and leave the recorders intact.

## Evidence

- [`benchmarks/frontiers/README.md`](../../benchmarks/frontiers/README.md) and its `results/frontiers.json`
- [`daodan/core/dynamic/__init__.py`](../../daodan/core/dynamic/__init__.py) module docstring;
  [`daodan/core/dynamic/app.py`](../../daodan/core/dynamic/app.py) (`FRONTIERS_GAP`)
- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)

## Related

- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
