# npm

Package manager e runner di script standard di Node.js (`package.json` / `package-lock.json`): in Daodan è coperto **end-to-end**, dal modello `npm query` con nodi di comando verificati al restore condiviso nel container (`--ignore-scripts` + `npm rebuild`), fino a `scip-typescript`, test osservati e avvio di app web/Electron/Tauri (inclusi script che invocano **Vite** e **Webpack**).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ · Modello container ✅ (`npm query`) · Comandi box ✅ · Restore ✅ · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [npmjs.com](https://www.npmjs.com/) |
| **Versione fissata** | Inclusa in Node `24.22.3` nel container (SHA-256); Node `v22.23.4` sull'host per strumenti interni senza codice progetto |
| **File trigger** | `package.json`, `package-lock.json`, `npm-shrinkwrap.json` (filtrato da Step 3 `build-tools.json`: `"nodejs"`, `"npm"`, `"pnpm"`, `"yarn"`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `npm`/`nodejs` e attiva `npm`, `npm-files`, `npm-tests`, `npm-start` in Step 4 | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`build_units`, `npm_*`) + Container (`npm query`) | Modella pacchetti, workspace, archi `:link`, `entry_files`, `starts`, `builds`, `tests` e nodi comando verificati; ripristina `node_modules` per `tsc`, `nx`, `angular-workspace` | `units` (`npm-package`), `workspace`, `command_files`, `starts`, `builds`, `tests`, `targets` (Tauri) |
| **5 · `find_entry_points`** | Container (`node_preparation`) | Ripristina `node_modules` in volumi seed condivisi per gli estrattori di route JS (`next`, `nuxt`, `sveltekit`, `react-router`, `angular`, `astro`) | Dipendenze pronte per Step 5 |
| **6 · `link_calls`** | Container (`indexers/typescript.py`) | Ripristina `node_modules` e installa `@sourcegraph/scip-typescript@0.6.2`, `@types/*` e `@vue/language-core@3.3.14` | `index.scip` + `unbound.jsonl` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `runner.py`) + Host (box) | Installa `@babel/core`/`playwright-core`, esegue i test (`npm run "$3"`) sotto `javascript_record.js` e avvia build/dev/start/Electron/Tauri | Archi runtime, porte/UI osservate, nodi `NODES` / `CALL:` |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (`npm_config_update_notifier=false`, offline):
  ```sh
  npm --version
  npm query ':root, .workspace' --package-lock-only
  npm query ':root, .workspace'
  npm query ':link' --package-lock-only
  ```
- **Restore & rebuild condivisi (`RESTORES["npm"]`, volumi seed `node_preparation.py`)**:
  ```sh
  if [ -f package-lock.json ] || [ -f npm-shrinkwrap.json ]; then
    npm ci --ignore-scripts --no-audit --no-fund
  else
    npm install --ignore-scripts --no-audit --no-fund
  fi
  npm rebuild    # fase separata di generazione, timeout 600s dietro proxy
  ```
- **Step 7 — Test osservati e avvii**:
  ```sh
  NODE_OPTIONS="--require /daodan/state/in/javascript_record.js" npm run "$3"
  npm run build | npm run dev | npm run start | npm exec electron . | npm run tauri -- dev --no-watch
  ```
- **Fallback statico (host)**: `command_nodes._npm` (tree-sitter `json`) fornisce gli script e le righe esatte di `package.json`.

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py), [`premap/npm.py`](../../daodan/core/premap/npm.py), [`npm_lock.py`](../../daodan/core/premap/npm_lock.py), [`npm_start.py`](../../daodan/core/premap/npm_start.py), [`npm_tests.py`](../../daodan/core/premap/npm_tests.py), [`command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettori statici e modello `npm query`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`node_preparation.py`](../../daodan/core/node_preparation.py): `RESTORES["npm"]`, restore + `npm rebuild` e caching su volumi seed RO (`clone-node`).
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["npm"]` e `_npm()` per installare tool pin (`typescript`, `renovate`).
- [`daodan/core/indexers/typescript.py`](../../daodan/core/indexers/typescript.py), [`dynamic/javascript.py`](../../daodan/core/dynamic/javascript.py), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): indicizzazione e osservazione runtime.

## Limiti, sicurezza e gap noti

1. **Sicurezza rigorosa**: `.npmrc` è vietato (`forbidden`, mai letto/copiato); i restore usano sempre `--ignore-scripts` prima di `npm rebuild`; dipendenze locali `file:`/`link:` che escono dal checkout bloccano il restore (`local_dependency_refused`).
2. **Senza `package-lock.json`**: `npm query` legge solo i manifest e non collega workspace o `:link` (`model_partial`).
3. **Script di installazione e watch**: `npm_lock.py` segnala `preinstall`/`install`/`postinstall`/`prepare` (`not_executed`); `npm_tests.py` salta gli script solo-watch (`ENDLESS`) e segue rimandi `npm run` fino a profondità 3.
4. **Vite e Webpack**: non hanno adattatori dedicati, girano tramite gli script dichiarati in `package.json` (`npm_start.py` marca `vite preview` con `needs_build=True`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_npm.py`](../../tests/test_codebase_map_premap_npm.py), [`tests/test_codebase_map_premap_npm_start.py`](../../tests/test_codebase_map_premap_npm_start.py), [`tests/test_codebase_map_shared_node.py`](../../tests/test_codebase_map_shared_node.py), [`tests/test_webpack_commands.py`](../../tests/test_webpack_commands.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `nicolargo/glances` (Webpack via npm, porta 61209) e `test_webpack_commands.py` (2/2 casi root + workspace verdi).
