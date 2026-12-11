# OpenTelemetry per le frontiere (`T3.B.18`)

Misura su container reale (Docker `29.10.0` in VM Sandbox di Modal) dell'auto-strumentazione ufficiale di OpenTelemetry contro i legami statici di Daodan (`flows.cached_links`, nodi `store:`, rotte di `find_entry_points`) e i registratori di chiamata già nel prodotto (`javascript_record.js`, `python_record.py`).

## Strumenti ufficiali misurati

- **Node.js:** `@opentelemetry/sdk-node` + `@opentelemetry/auto-instrumentations-node` (installati fuori dal progetto, precaricati con `NODE_OPTIONS="--require ..."`, esportatore su file JSONL, nessuna rete in esecuzione).
- **Python:** `opentelemetry-distro` + `opentelemetry-bootstrap -a install` + `opentelemetry-instrument` (`--traces_exporter file --metrics_exporter none --logs_exporter none`, esportatore su file JSONL via entry point `opentelemetry_traces_exporter`, nessuna rete in esecuzione).

## Regola di decisione (scritta prima della misura)

> **`[deciso, su delega]` (`T3.B.18`):** si adotta OpenTelemetry se dà, **su entrambe** le app primarie (`js-vue-pnpm` e `py-fastapi-compose`), frontiere (server HTTP con `http.route`, client HTTP, database con `db.system` e tabella, code) che i legami statici (`flows.cached_links`, nodi `store:`) non hanno, **ognuna legata a un sito dello snapshot** (file e riga/simbolo del progetto, senza indovinare).

## Soggetti misurati

### Coppia primaria (decide il cancello di `T3.B.18`)

1. **`js-vue-pnpm`** (`tests/fixtures/benchmarks/project-model/fixtures/js-vue-pnpm`) — app pnpm di `T3.B.11` (`pnpm run dev`, Vite + Vue 3).
2. **`py-fastapi-compose`** (`tests/fixtures/benchmarks/project-model/fixtures/py-fastapi-compose`) — app Python di `T3.B.13` (FastAPI + SQLAlchemy + Redis, `uvicorn app.main:app` con servizi `postgres:16` e `redis:7` accanto).

### Coppia diagnostica (frontiere attive a runtime)

Serve a distinguere un esito negativo dovuto alla semplicità delle fixture primarie da un limite strutturale dell'auto-strumentazione OpenTelemetry (assenza di siti dello snapshot, costo, conflitti con i registratori). Non sostituisce la regola primaria.

3. **`node-pg-pnpm`** (`benchmarks/frontiers/fixtures/node-pg-pnpm`) — Express + `pg` + `node:http` sotto `pnpm run dev` contro `postgres:16` reale: rotta parametrica `GET /orders/:id`, query SQL su `orders`, tabella composta a runtime (`["ord", "ers"].join("")`) e chiamata HTTP client locale verso `/health`.
4. **`py-fastapi-active`** (`benchmarks/frontiers/fixtures/py-fastapi-active`) — FastAPI + SQLAlchemy/psycopg + Redis + `httpx` sotto `opentelemetry-instrument uvicorn` contro `postgres:16` e `redis:7` reali: rotta parametrica `GET /orders/{order_id}`, `SELECT` su `orders`, tabella composta a runtime, comandi Redis `SET`/`GET` e chiamata HTTP client locale `httpx.get`.

## Parametri da provare

Per ogni soggetto:
- **Baseline statica (`flows.cached_links` dalla pipeline reale 1–6):** rotte offerte, rotte chiamate, rotte legate, nodi `store:`, servizi esterni, archi totali.
- **Registratore Daodan (`javascript_record.js` / `python_record.py`) in coesistenza con OTel:** siti esatti nel progetto, chiamate a librerie di frontiera (`pg`, `express`, `node:http`, `sqlalchemy`, `psycopg`, `redis`, `httpx`), eventuali conflitti di preload (`NODE_OPTIONS` / `PYTHONPATH` `sitecustomize.py`).
- **Span OpenTelemetry su file (zero rete):** span totali, frontiere classificate (`http_server` con `http.route`, `http_client`, `db` con `db.system` e tabella/statement, `messaging`), attributi di codice (`code.filepath`, `code.lineno`, `code.function`), frontiere assenti nei legami statici, frontiere legate a un sito dello snapshot.
- **Costo nel container:** peso dei pacchetti OTel su disco (MiB), tempo di installazione (s), tempo di esecuzione (s).

## Comando

```powershell
PYTHONUTF8=1 PYTHONIOENCODING=utf-8 modal run benchmarks/frontiers/modal_frontiers.py
```

## Risultati misurati

Corsa su container reale (Docker `29.10.0` in Modal VM Sandbox, `ap-urBkoEXkE43SBNwNqOYPqN`, 1 dicembre 2026, 261,5 s totali, dati completi in [`results/frontiers.json`](results/frontiers.json)).

| Caso | Ruolo | Legami statici (`flows.cached_links`) | Registratore Daodan | Span OTel | Frontiere OTel | Nuove vs statici | Legate a sito snapshot (`code.*`) | Costo pacchetti OTel |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| `js-vue-pnpm` | Primario (`T3.B.11`) | 0 rotte, 0 store, 4 esterni (`nodejs`, `typescript`, `vite`, `vue`) | 4 siti (`vite.config.ts`) | 0 | 0 | 0 | 0 | 70,9 MiB (189 pkg, 3 s) |
| `py-fastapi-compose` | Primario (`T3.B.13`) | 1 rotta (`GET /health`), 0 store, 7 esterni | 10 siti (solo; **oscurato in combinata**) | 3 | 1 (`GET /health`) | 0 | 0 | 5,4 MiB (22 pkg, 1 s) |
| `node-pg-pnpm` | Diagnostico | 3 rotte, 0 store, 3 esterni | 23 siti (callee `http.get`/`.on` inquinati da OTel) | 28 | 12 (4 HTTP server, 1 HTTP client, 7 pg) | 8 | 0 | 70,9 MiB (189 pkg, 4 s) |
| `py-fastapi-active` | Diagnostico | 3 rotte, 0 store, 6 esterni | 52 siti (solo; **oscurato in combinata**) | 22 | 14 (4 HTTP server, 1 httpx, 7 psycopg, 2 redis) | 10 | 0 | 5,5 MiB (23 pkg, 0 s) |

### Esito della regola: **RIFIUTATA (`reject`)**

OpenTelemetry auto-instrumentation (`@opentelemetry/sdk-node@0.301.2` + `@opentelemetry/auto-instrumentations-node@0.83.1`; `opentelemetry-distro==0.66b2` + `opentelemetry-bootstrap`) **non supera la regola di decisione**:

1. **Coppia primaria (`0/2`):**
   - `js-vue-pnpm`: Vite (ESM puro su Node 24) risponde `200 OK` su `/` e `/src/main.ts`, ma il preload `--require` di OTel emette **0 span** (0 frontiere nuove, 0 siti).
   - `py-fastapi-compose`: OTel emette 1 sola frontiera (`GET /health`), già presente nei legami statici (`routes.offered = 1`); **0 frontiere nuove**, 0 siti dello snapshot.
2. **Limite strutturale confermato sulla coppia diagnostica (`0/50` span con sito dello snapshot):**
   - Anche con query Postgres (inclusa tabella dinamica `orders`), Redis e client HTTP attivi, **nessuno dei 50 span totali** (`28` Node + `22` Python) porta `code.filepath`, `code.lineno` o `code.function`: ogni frontiera nuova ha `snapshot_site: null` e non è collocabile nello snapshot senza euristiche.
   - `db.sql.table` è `null` su tutte le query SQL di `pg` e `psycopg` (solo `db.statement` grezzo, insieme a 4 span `connect` vuoti su Node e 4 query di handshake SQLAlchemy su Python); `redis` oscura le chiavi (`SET ? ?`, `GET ?`).
3. **Conflitto diretto con i registratori di Daodan (`T3.B.17`):**
   - In Python `opentelemetry-instrument` antepone il proprio `sitecustomize.py` a `PYTHONPATH` senza concatenare quello ombreggiato, **disattivando `python_record.py`** (`recorder_shadowed: true`).
   - In Node il monkey-patching di `@opentelemetry/instrumentation-http` e `@opentelemetry/context-async-hooks` **inquina i callee registrati da `javascript_record.js`** (`http.get` diventa `@opentelemetry/instrumentation-http::outgoingGetRequest`).
4. **Costo:** 70,9 MiB (189 pacchetti npm) per Node; 5,5 MiB (22–23 pacchetti PyPI pre-release `0.66b2`) per Python.

Conseguenza: chiusura negativa documentata nel docstring di `daodan/core/dynamic/__init__.py` e in `docs/architecture/steps/07-run-and-observe.md` («Explicit gaps and edge cases»), con lacuna esplicita `frontiers_not_observed` dove una frontiera resta non osservata.
