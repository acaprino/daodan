# OpenTelemetry auto-instrumentation for runtime frontiers

## Status

Stopped. The measure is closed by
[Reject OpenTelemetry auto-instrumentation for runtime frontiers](../../docs/adr/2026-12-01-reject-opentelemetry-for-runtime-frontiers.md):
the decision rule below gave `reject`. `modal_frontiers.py` exits before it creates a sandbox (`STOPPED`), because the
measure ran on Docker 29.10.0 and Docker is not Daodan's engine
([Use only Daodan's own pinned Kiri as the container engine](../../docs/adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)).

It last measured four apps (two primary, two diagnostic) under the official auto-instrumentation for Node.js and
Python. The product contains no OpenTelemetry code: an explored app that runs beside non-HTTP services gets the gap
`frontiers_not_observed` (`daodan/core/dynamic/app.py`, `FRONTIERS_GAP`), described in
[step 7](../../docs/architecture/steps/07-run-and-observe.md#explicit-gaps-and-edge-cases).

## Question

Does OpenTelemetry's official auto-instrumentation give runtime frontiers (an HTTP server with its route, an HTTP
client, a database with its system and table, a queue) that Daodan's static links do not have, each bound to a site
of the snapshot, and can it run beside Daodan's call recorders?

## Component

| Part | Code |
| --- | --- |
| The static links it is compared with | `daodan/core/flows.py` (`cached_links`: routes, `store:` nodes, external services) |
| The call recorders it runs beside | `daodan/core/dynamic/javascript_record.js`, `daodan/core/dynamic/python_record.py` |
| The gap that stands in its place | `daodan/core/dynamic/app.py` (`FRONTIERS_GAP`) |

## Method

- **Tools measured.**
  - Node.js: `@opentelemetry/sdk-node` 0.301.2 and `@opentelemetry/auto-instrumentations-node` 0.83.1, installed
    outside the project and preloaded with `NODE_OPTIONS="--require ..."` (`otel_node.cjs`).
  - Python: `opentelemetry-distro` 0.66b2, `opentelemetry-bootstrap -a install` and `opentelemetry-instrument`
    (`--traces_exporter file --metrics_exporter none --logs_exporter none`, `otel_file_exporter.py`).
  - Both export spans to a JSONL file; no network during the execution.
- **Corpus.**

  | Case | Role | What it is |
  | --- | --- | --- |
  | `js-vue-pnpm` (`tests/fixtures/benchmarks/project-model/fixtures/`) | primary | Vite and Vue 3 under `pnpm run dev` |
  | `py-fastapi-compose` (same folder) | primary | FastAPI, SQLAlchemy and Redis under `uvicorn`, beside `postgres:16` and `redis:7` |
  | `node-pg-pnpm` (`fixtures/`) | diagnostic | Express, `pg` and `node:http` beside `postgres:16`: a parametric route, SQL on `orders`, a table name composed at run time, a local HTTP client call |
  | `py-fastapi-active` (`fixtures/`) | diagnostic | FastAPI, SQLAlchemy with psycopg, Redis and `httpx` beside `postgres:16` and `redis:7`: the same frontiers, plus Redis `SET` and `GET` |

  The diagnostic pair tells a negative result caused by the simplicity of the primary apps from a limit of the
  instrumentation itself. It does not replace the rule.
- **Measured for each case** (`driver.py`):
  - static baseline from the pipeline's steps 1 to 6: routes offered, called and linked, `store:` nodes, external
    services, edges;
  - the Daodan recorder running with OpenTelemetry: sites in the project, calls into frontier libraries, preload
    conflicts (`NODE_OPTIONS`, `sitecustomize.py` on `PYTHONPATH`);
  - spans: total, frontiers by class, code attributes (`code.filepath`, `code.lineno`, `code.function`), frontiers
    absent from the static links, frontiers bound to a snapshot site;
  - cost: size of the OpenTelemetry packages on disk and install time.
- **Rerun.** Not possible while `STOPPED` stands. The command was
  `PYTHONUTF8=1 PYTHONIOENCODING=utf-8 modal run benchmarks/frontiers/modal_frontiers.py`, with `--cases` to name a
  subset and `--out` for the results file.

## Decision rule

Adopt OpenTelemetry only if, on both primary apps (`js-vue-pnpm` and `py-fastapi-compose`), it gives frontiers the
static links do not have, each bound to a site of the snapshot (a project file and line or symbol, without guessing).

## Result

**`reject`: 0 of 2 primary apps pass.**

Provenance: Docker 29.10.0 in a Modal VM Sandbox, 261.5 s in all; file
[`results/frontiers.json`](results/frontiers.json) (`decision`, `primary_rule_checks`, `cases`). The run id
`ap-urBkoEXkE43SBNwNqOYPqN` and the date 2026-12-01 are not in that file, which records neither Daodan's commit
nor the Docker version.

| Case | Static links | Recorder sites | Spans | Frontiers | New against static | Bound to a snapshot site | Packages on disk |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `js-vue-pnpm` | 0 routes, 0 stores, 4 external | 4 | 0 | 0 | 0 | 0 | 70.9 MiB |
| `py-fastapi-compose` | 1 route (`GET /health`), 0 stores, 7 external | 10, recorder alone | 3 | 1 (`GET /health`) | 0 | 0 | 5.4 MiB |
| `node-pg-pnpm` | 3 routes, 0 stores, 3 external | 23 | 28 | 12 (4 HTTP server, 1 HTTP client, 7 `pg`) | 8 | 0 | 70.9 MiB |
| `py-fastapi-active` | 3 routes, 0 stores, 6 external | 52, recorder alone | 22 | 14 (4 HTTP server, 1 `httpx`, 7 psycopg, 2 Redis) | 10 | 0 | 5.5 MiB |

- **Primary pair.** The Vite app answers `200` and the preload emits no span. The FastAPI app emits one frontier,
  which the static links already offer.
- **No snapshot site.** None of the 50 spans of the diagnostic pair (28 and 22) carries `code.filepath`,
  `code.lineno` or `code.function`: every frontier has `snapshot_site: null`.
- **Tables and keys.** The table is `null` on every SQL frontier of `pg` and psycopg, which carry only the raw
  statement; the Redis statements have their keys replaced (`SET ? ?`, `GET ?`).
- **Conflict with the recorders.** Under `opentelemetry-instrument` the Python recorder records nothing
  (`recorder_shadowed: true` on both Python cases; its site counts come from a run of the recorder alone). On Node
  the recorder's callees become OpenTelemetry's wrappers (`outgoingGetRequest` in place of `http.get`).

## Limits

- Four small apps, one run; the diagnostic pair was written for this measure.
- Only auto-instrumentation with a file exporter was measured: no manual spans, no collector, no other language.
- The run used Docker, not Daodan's Kiri.
