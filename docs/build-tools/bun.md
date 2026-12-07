# Bun

Runtime JavaScript/TypeScript all-in-one (package manager, bundler e test runner, `bun.lock` / `bun.lockb`): Daodan instrada `bunsh` da Step 3, riconosce `bun run` (anche attraverso `npm_tests.THROUGH`), ripristina le dipendenze nel container (`bun.lock`, `bun.lockb` e variante `unlocked` via `packageManager`), indicizza con `scip-typescript` in Step 6 e avvia build e server Bun quando il progetto dichiara una versione esatta di Bun. **Limite esterno (tetto 4/5)**: `bun test` gira su JavaScriptCore, non su V8, quindi il recorder di chiamate Node/V8 non è applicabile (`runner_not_observed`).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Tetto esterno JavaScriptCore (Step 4, 6 e avvii/build Step 7 completi; `bun test` non osservabile su JSC)** |
| **Capacità** | Lettura ✅ (`bun.lock`, `bun.lockb`, `package.json`, `bunsh` in `build-tools.json`) · Modello container ⚠️ (via `npm query`) · Comandi box ✅ (`bun run`) · Restore ✅ (`bun.lock`, `bun.lockb`, `unlocked`) · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ⚠️ (build e avvio app su versione esatta via `mise`; `bun test` → `runner_not_observed` su JSC) |
| **Sito ufficiale** | [bun.sh](https://bun.sh/) |
| **Versione fissata** | Fallback `bun@1.4.4` da npm nel container per il restore; se il progetto dichiara una versione esatta (`.bun-version`, `packageManager`, `engines`), `mise` `2026.11.8` installa esattamente quella per l'avvio app |
| **File trigger** | `bun.lock`, `bun.lockb`, `.bun-version`, `package.json` (`bun test` / `bun run` / `packageManager`); riconosciuto in Step 3 come `bunsh` (instradato in `build-tools.json`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `bunsh` nello stack e abilita `npm`, `npm-files`, `npm-tests`, `npm-start` (`build-tools.json`) | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`npm_start`, `npm_tests`, `npm_lock`) + Container (`npm`, `renovate`, `node_prepare`) | Rileva `runner="bun"`, `bun test`, `bun run <script>`, origini di `bun.lock`, toolchain Bun ed emette nodi `bun run <script>` | `toolchains` (`bun`), `command_files`/`starts`/`builds`/`tests` (`runner="bun"`) |
| **5 · `find_entry_points` / 6 · `link_calls`** | Container (`node_prepare`, `indexers/typescript.py`) | Ripristina `bun.lock` / `bun.lockb` (o `unlocked` con `packageManager`) nel volume del consumatore per gli strumenti framework e `scip-typescript` | `node_modules` + `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `runner.py`) | Avvia build e server `bun run` sulla versione esatta dichiarata (via `mise`); segue script `bun run` che lanciano runner Node (Vitest/Jest); segnala `runner_not_observed` su `bun test` (JavaScriptCore) | Build e avvii verificati fino a `ready`; gap espliciti su `bun test` |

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
- [`daodan/core/dynamic/javascript.py`](../../daodan/core/dynamic/javascript.py), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py), [`dynamic/app.py`](../../daodan/core/dynamic/app.py): blocco `bun test`, requisito pin `mise` per avvii e salto del recorder V8.
- [`daodan/core/secret_mask.py`](../../daodan/core/secret_mask.py): rimuove `BUN_*` e isola `cwd` per impedire che `bunfig.toml` esegua codice sull'host.

## Limiti, sicurezza e gap noti

1. **`bun test` non osservabile (tetto 4/5)**: Bun esegue i test su JavaScriptCore, dove `NODE_OPTIONS=--require` e l'inspector V8 non esistono → gap `runner_not_observed` (`NOT_OBSERVED["bun"]`). Anche `dynamic/app.py` salta il recorder V8 quando `runner == "bun"`.
2. **Nessun `bun rebuild`**: emette sempre gap `lifecycle_scripts_not_run` sulle cartelle Bun con dipendenze.
3. **Versione esatta per gli avvii**: `dynamic/runner.py` (`MISE = ("bun",)`) avvia un'app Bun solo quando il progetto dichiara una versione esatta (altrimenti `start_runner_not_supported`); `mise` scarica da GitHub (`egress` richiede approvazione utente).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_premap_turbo.py`](../../tests/test_codebase_map_premap_turbo.py), [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python), [`lotto2-turbo-tsc-bun.json`](../../benchmarks/tool-coverage/results/lotto2-turbo-tsc-bun.json)):
  - `elysiajs/elysia` (`e212071a`): `bun run build` produce 120 file sotto `dist/` nel container (`60ms`).
  - `daodan/explore-fixtures/bun-dev`: `bunsh` instradato, `.bun-version` `1.4.4` installato via `mise`, `bun.lock` ripristinato e `bun run dev` raggiunge `ready` su `http://localhost:3000/`.
