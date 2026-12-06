# Bun

Runtime JavaScript/TypeScript all-in-one (package manager, bundler e test runner, `bun.lock`): Daodan riconosce i comandi `bun run`, ripristina le dipendenze nel container (`bun install --frozen-lockfile --ignore-scripts`) per `scip-typescript` e avvia build/app se il progetto dichiara una versione esatta di Bun, mentre `bun test` non è ancora osservabile.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Modello script + Restore + Indice (Step 6) / Avvio condizionato** |
| **Capacità** | Lettura ✅ (`bun.lock`, `package.json`) · Modello container ⚠️ (via `npm query`) · Comandi box ✅ (`bun run`) · Restore ✅ (`bun.lock`) · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ⚠️ (avvio solo con pin esatto `mise`; `bun test` → `runner_not_observed`) |
| **Sito ufficiale** | [bun.sh](https://bun.sh/) |
| **Versione fissata** | Fallback `bun@1.4.4` da npm nel container; se il progetto dichiara una versione esatta (`.bun-version`, `packageManager`, `engines`), `mise` `2026.11.8` installa quella |
| **File trigger** | `bun.lock` (restore e `npm_start`), `bun.lockb` (solo `npm_start`), `.bun-version`, `package.json` (`bun test` / `packageManager`); riconosciuto in Step 3 come `bunsh` (non in `build-tools.json`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`npm_start`, `npm_tests`) + Container (`npm`, `renovate`, `node_prepare`) | Rileva `runner="bun"`, `bun test`, toolchain Bun ed emette nodi `bun run <script>` | `toolchains` (`bun`), `command_files`/`starts`/`builds`/`tests` (`runner="bun"`) |
| **5 · `find_entry_points` / 6 · `link_calls`** | Container (`node_prepare`, `indexers/typescript.py`) | Ripristina `bun.lock` nel volume del consumatore (senza seed condiviso `clone-node`) per gli strumenti framework e `scip-typescript` | `node_modules` + `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `runner.py`) | Blocca `bun test` (`runner_not_observed`); esegue `bun run` in `runner.py` solo se c'è un pin esatto Bun via `mise` (senza recorder server JS) | Build/avvio condizionato; gap espliciti dove non osservabile |

## Comandi eseguiti da Daodan

- **Installazione fallback / esatta nel container**:
  ```sh
  # Fallback (se bun non è su PATH):
  npm install -g --prefix /daodan/state/tools/bun --no-audit --no-fund --loglevel=error bun@1.4.4
  # Versione esatta dichiarata:
  MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/in/mise install bun@<version>
  ```
- **Restore (`RESTORES["bun"]`, nessun `rebuild`)**:
  ```sh
  bun install --frozen-lockfile --ignore-scripts
  ```
- **Step 7 — Avvii / build app**:
  ```sh
  bun run build | bun run dev | bun run start | bun x electron . | bun run tauri dev --no-watch
  ```

## File nel codice di Daodan

- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`node_preparation.py`](../../daodan/core/node_preparation.py): `BUN = "1.4.4"`, `BUN_INSTALL`, `RESTORES["bun"]`, esclusione dal seed condiviso `clone-node`.
- [`daodan/core/premap/npm_start.py`](../../daodan/core/premap/npm_start.py), [`npm_tests.py`](../../daodan/core/premap/npm_tests.py), [`npm.py`](../../daodan/core/premap/npm.py), [`renovate.py`](../../daodan/core/premap/renovate.py): `runner="bun"`, `bun test`, toolchain Bun e nodi `bun run`.
- [`daodan/core/dynamic/javascript.py`](../../daodan/core/dynamic/javascript.py), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py), [`dynamic/app.py`](../../daodan/core/dynamic/app.py): blocco `bun test`, requisito pin `mise` per avvii e salto del recorder JS.
- [`daodan/core/secret_mask.py`](../../daodan/core/secret_mask.py): rimuove `BUN_*` e isola `cwd` per impedire che `bunfig.toml` esegua codice sull'host.

## Limiti, sicurezza e gap noti

1. **Solo `bun.lock` testuale per il restore**: `bun.lockb` binario è riconosciuto in `npm_start` ma non in `RESTORES["bun"]`, e non esiste variante `--unlocked`.
2. **Nessun `bun rebuild`**: emette sempre gap `lifecycle_scripts_not_run` sulle cartelle Bun con dipendenze.
3. **`bun test` non osservato**: JavaScriptCore non supporta il preload Node / inspector V8 → gap `runner_not_observed`; anche `dynamic/app.py` salta il recorder JS quando `runner == "bun"`.
4. **Avvio app e instradamento**: `dynamic/runner.py` richiede una versione esatta Bun via `mise` (altrimenti `start_runner_not_supported`); `bunsh` non è ancora in `daodan/data/build-tools.json`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_dynamic_javascript.py`](../../tests/test_codebase_map_dynamic_javascript.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `elysiajs/elysia` — `bun run build` produce 120 file sotto `dist/` nel container.
