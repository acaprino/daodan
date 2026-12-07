# Bun

Runtime JavaScript/TypeScript con package manager, bundler e test runner. Daodan instrada `bunsh` dallo Step 3, ripristina le dipendenze nel container e indicizza il codice con `scip-typescript`. **Supporto 5/5**. Lo Step 7 costruisce e avvia le app Bun e registra chiamate reali di `bun test` nei sorgenti.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Modello, indice, build, avvii e test osservati** |
| **Capacità** | Lettura ✅ (`bun.lock`, `bun.lockb`, `package.json`, `bunsh` in `build-tools.json`) · Modello container ⚠️ (via `npm query`) · Comandi box ✅ (`bun run`) · Restore ✅ (`bun.lock`, `bun.lockb`, `unlocked`) · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ✅ (`bun test` osservato tramite WebKit, app con versione esatta via `mise`) |
| **Sito ufficiale** | [bun.sh](https://bun.sh/) |
| **Versione fissata** | Fallback `bun@1.4.4` da npm nel container per il restore; se il progetto dichiara una versione esatta (`.bun-version`, `packageManager`, `engines`), `mise` `2026.11.8` installa esattamente quella per l'avvio app |
| **File trigger** | `bun.lock`, `bun.lockb`, `.bun-version`, `package.json` (`bun test` / `bun run` / `packageManager`); riconosciuto in Step 3 come `bunsh` (instradato in `build-tools.json`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `bunsh` nello stack e abilita `npm`, `npm-files`, `npm-tests`, `npm-start` (`build-tools.json`) | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`npm_start`, `npm_tests`, `npm_lock`) + Container (`npm`, `renovate`, `node_prepare`) | Rileva `runner="bun"`, `bun test`, `bun run <script>`, origini di `bun.lock`, toolchain Bun ed emette nodi `bun run <script>` | `toolchains` (`bun`), `command_files`/`starts`/`builds`/`tests` (`runner="bun"`) |
| **5 · `find_entry_points` / 6 · `link_calls`** | Container (`node_prepare`, `indexers/typescript.py`) | Ripristina `bun.lock` / `bun.lockb` (o `unlocked` con `packageManager`) nel volume del consumatore per gli strumenti framework e `scip-typescript` | `node_modules` + `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `runner.py`) | Esegue `bun test` tramite lo script dichiarato o un comando confermato. L'hook di caricamento Bun registra i riferimenti alle funzioni chiamate. Il registratore usa l'inspector WebKit e le source map per collocarle nei sorgenti senza pause del debugger. Build e server `bun run` usano la versione esatta dichiarata via `mise`. | Chiamate osservate nei sorgenti, build riuscite e avvii fino a `ready` |

## Comandi eseguiti da Daodan

- **Installazione fallback / esatta nel container**:
  ```sh
  # Fallback per il restore (se bun non è su PATH):
  npm install -g --prefix /daodan/state/tools/bun --no-audit --no-fund --loglevel=error bun@1.4.4
  # Versione esatta dichiarata (obbligatoria per gli avvii app in runner.py):
  MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/in/mise install bun@<version>
  ```
- **Restore (`RESTORES["bun"]`, nessun `rebuild`)**:
  ```sh
  bun install --frozen-lockfile --ignore-scripts   # con bun.lock o bun.lockb
  bun install --ignore-scripts                     # senza lockfile (packageManager: bun@...)
  ```
- **Step 7 — Avvii / build app**:
  ```sh
  bun run build | bun run dev | bun run start | bun x electron . | bun run tauri dev --no-watch
  ```

## File nel codice di Daodan

- [`daodan/data/build-tools.json`](../../daodan/data/build-tools.json): instrada `"bunsh"` su `["npm", "npm-files", "npm-tests", "npm-start"]`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`node_preparation.py`](../../daodan/core/node_preparation.py): `BUN = "1.4.4"`, `BUN_INSTALL`, `RESTORES["bun"]` (`bun.lock`, `bun.lockb`, `unlocked`), esclusione dal seed condiviso `clone-node`.
- [`daodan/core/premap/npm_start.py`](../../daodan/core/premap/npm_start.py), [`npm_tests.py`](../../daodan/core/premap/npm_tests.py), [`npm_lock.py`](../../daodan/core/premap/npm_lock.py), [`npm.py`](../../daodan/core/premap/npm.py), [`renovate.py`](../../daodan/core/premap/renovate.py): `runner="bun"`, `bun test`, `THROUGH` su `bun run`, origini `bun.lock`, toolchain Bun e nodi `bun run`.
- [`dynamic/javascript.py`](../../daodan/core/dynamic/javascript.py), [`javascript_record_bun.cjs`](../../daodan/core/dynamic/javascript_record_bun.cjs), [`javascript_record_bun.sh`](../../daodan/core/dynamic/javascript_record_bun.sh) — piano dello Step 7 e registrazione tramite socket Unix privato del container.
- [`daodan/core/secret_mask.py`](../../daodan/core/secret_mask.py): rimuove `BUN_*` e isola `cwd` per impedire che `bunfig.toml` esegua codice sull'host.

## Limiti, sicurezza e gap noti

1. **Modalità osservate.** Misurate con Bun `1.4.4`, anche con `--isolate`. Se il comando attiva più processi con `--parallel` o configura un proprio inspector, Daodan esegue i test e segnala `not_observed`. Moduli gestiti da hook personalizzati e bersagli che WebKit non risolve possono restare fuori dal grafo. [Hook di caricamento Bun](https://bun.com/docs/runtime/plugins#onload) · [Supporto dei socket Unix in Bun](https://bun.com/blog/release-notes/bun-v1.3.13#websocket-client-support-ws-unix-and-wss-unix)
2. **Script delle dipendenze.** Il restore usa `--ignore-scripts`. Le cartelle Bun con dipendenze riportano `lifecycle_scripts_not_run` perché il ripristino di Daodan non include `bun rebuild`.
3. **Versione esatta per gli avvii.** `dynamic/runner.py` avvia l'app Bun quando il progetto dichiara una versione esatta. `mise` la scarica da GitHub. Senza pin, Daodan segnala `start_runner_not_supported`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_premap_turbo.py`](../../tests/test_codebase_map_premap_turbo.py), [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python), [`lotto2-turbo-tsc-bun.json`](../../benchmarks/tool-coverage/results/lotto2-turbo-tsc-bun.json)):
  - `elysiajs/elysia` (`e212071a`): `bun run build` produce 120 file sotto `dist/` nel container (`60ms`).
  - `daodan/explore-fixtures/bun-dev`: `bunsh` instradato, `.bun-version` `1.4.4` installato via `mise`, `bun.lock` ripristinato e `bun run dev` raggiunge `ready` su `http://localhost:3000/`.
- Lo Step 7 registra 39 siti in Elysia e 47 in IDR Exchange Rates. Le chiamate a `getSchemaProperties` e `mapErrorToHttp` raggiungono le dichiarazioni TypeScript nei sorgenti. Entrambi i comandi escono con codice `0` con e senza registratore. [Prova riproducibile](../../benchmarks/tool-coverage/README.md#registrazione-senza-pause-su-due-progetti) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-SH7eemfT5cgvfhu5WZJcWw)
