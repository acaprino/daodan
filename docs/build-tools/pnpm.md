# pnpm

Package manager JavaScript/TypeScript basato su content-addressable store e workspace (`pnpm-workspace.yaml` / `pnpm-lock.yaml`): Daodan lo gestisce via Corepack dal restore dei workspace in Steps 4–7 fino a `scip-typescript`, test osservati e avvio di app.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ (`pnpm-workspace.yaml`, `pnpm-lock.yaml`, cataloghi) · Modello container ⚠️ (via `npm query`) · Comandi box ✅ (`pnpm run`) · Restore ✅ (Corepack) · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [pnpm.io](https://pnpm.io/) |
| **Versione fissata** | Gestita via Corepack (`corepack@>=0.31.0 <=0.36.0`) su Node `24.22.3`, secondo il campo `packageManager` del progetto |
| **File trigger** | `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `package.json` (`packageManager: "pnpm@..."`); filtrato da Step 3 `build-tools.json`: `"pnpm": ["npm", "npm-files", "npm-tests", "npm-start"]` |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `pnpm` e instrada Step 4 (`build-tools.json`) | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`build_units`, `npm_*`) + Container (`renovate`, `node_prepare`) | Legge `pnpm-workspace.yaml`, i cataloghi (`catalog:`) e i registry da `pnpm-lock.yaml`; emette nodi `pnpm run` e ripristina i pacchetti per `tsc`/`nx`/`angular-workspace` | `workspace` (`tool: "pnpm"`), `packages` (cataloghi), `command_files`/`starts`/`builds` con `runner="pnpm"` |
| **5 · `find_entry_points` / 6 · `link_calls`** | Container (`node_preparation`, `indexers/typescript.py`) | Ripristina il workspace pnpm nei volumi seed condivisi e mappa i membri del workspace nei `paths` di `scip-typescript` | `node_modules` isolato + `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `runner.py`) | Ripristina le dipendenze, abilita lo shim Corepack `pnpm` ed esegue build/avvii `pnpm run ...` (test eseguiti via `npm run "$3"`) | Archi runtime, porte/UI osservate |

## Comandi eseguiti da Daodan

- **Bootstrap Corepack** (`COREPACK_ENABLE_DOWNLOAD_PROMPT=0 NODE_USE_ENV_PROXY=1`):
  ```sh
  npm install -g --prefix /daodan/state/tools/corepack --engine-strict --no-audit --no-fund --loglevel=error "corepack@>=0.31.0 <=0.36.0"
  ```
- **Restore & rebuild (`RESTORES["pnpm"]`)**:
  ```sh
  corepack pnpm install --frozen-lockfile --ignore-scripts --config.strict-dep-builds=false
  # senza lockfile (solo packageManager pnpm@...): --no-frozen-lockfile
  corepack pnpm rebuild --config.strict-dep-builds=false    # timeout 600s
  ```
- **Step 7 — Shim Corepack e avvii app**:
  ```sh
  corepack enable --install-directory /daodan/state/tools/bin pnpm && ( cd /work/<root> && pnpm --version )
  pnpm run build | pnpm run dev | pnpm run start | pnpm exec electron . | pnpm run tauri dev --no-watch
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_pnpm_workspace`), [`premap/npm_lock.py`](../../daodan/core/premap/npm_lock.py), [`npm_start.py`](../../daodan/core/premap/npm_start.py), [`renovate.py`](../../daodan/core/premap/renovate.py): workspace, registry, `runner="pnpm"` e cataloghi pnpm.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`node_preparation.py`](../../daodan/core/node_preparation.py): `RESTORES["pnpm"]`, Corepack, controllo copertura `pnpm-workspace.yaml` e dipendenze locali `link:`/`file:`.
- [`daodan/core/indexers/typescript.py`](../../daodan/core/indexers/typescript.py) e [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): mapping membri workspace e shim Corepack in Step 6/7.

## Limiti, sicurezza e gap noti

1. **`--config.strict-dep-builds=false`**: necessario su pnpm 11+ perché `--ignore-scripts` nella fase restore è intenzionale (`rebuild` gira dopo dietro proxy).
2. **Nessuna query nativa pnpm in Step 4**: `premap/npm.py` esegue `npm query` (che non legge `pnpm-lock.yaml`); i test in `dynamic/javascript.py` vengono lanciati con `npm run "$3"`.
3. **Cartelle fuori workspace e sicurezza**: pacchetti non coperti da `pnpm-workspace.yaml` emettono `restore_failed`; `link:`/`file:`/`directory` che escono dal checkout bloccano il restore (`local_dependency_refused`); `.npmrc` è escluso.
4. **Hoisting stretto**: `node_modules` non solleva dipendenze transitive (es. `angular_workspace.mjs` ha un fallback esplicito via `@angular/cli/package.json`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_local_deps.py`](../../tests/test_codebase_map_local_deps.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py), [`tests/test_real_extra_build_tools.py`](../../tests/test_real_extra_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `pmndrs/zustand` (**289 test Vitest** verdi), `mutoe/vue3-realworld-example-app` (Vite build + `pnpm run dev` su porta 4173) e SvelteKit RealWorld.
