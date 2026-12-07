# Lerna

Strumento per monorepo JavaScript/TypeScript (`lerna.json`): Daodan interroga `lerna list --all --json` e `lerna list --all --graph` nel container in Step 4, distingue Lerna legacy (`< 7`, con `lerna bootstrap`) da Lerna moderno (`>= 7`, sui workspace del package manager) su `package-lock.json`, `yarn.lock` e `pnpm-lock.yaml`, mappa i membri in `scip-typescript` e osserva i test in Step 7 con cache Nx disabilitata.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ (`lerna.json`, default `packages/*`) · Modello container ✅ (`lerna list --all --json` + `--graph`) · Comandi box ✅ (`npx --no lerna run <script>` + `package.json`) · Restore ✅ (`lerna bootstrap` per `< 7`, `lerna_major()` su npm/Yarn/pnpm) · Indice S6 ✅ (`"lerna"` in `scip-typescript`) · Runtime/Test S7 ✅ (test osservati con `javascript_record.js` + `NX_SKIP_NX_CACHE=true` per Lerna 6+) |
| **Sito ufficiale** | [lerna.js.org](https://lerna.js.org/) |
| **Versione fissata** | Installata dal progetto (`./node_modules/.bin/lerna`); `lerna_major()` legge la major da `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml` o `package.json` |
| **File trigger** | `lerna.json` (sempre attivo in `build_units.py`, `premap/lerna.py` e `preparation.py`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`, `module_graph`, `npm_tests`) + Container (`premap/lerna.py`) | Esegue `lerna list --all --json` e `--graph` offline dopo il restore Node per risolvere i pacchetti membri, il grafo interno `depends_on` e i nodi comando `lerna run <script>` | `workspace` (`tool: "lerna"`), `units` (`npm-package` con `depends_on`), `command_files` (`lerna.json`), runner `lerna` in `tests` |
| **5 · `find_entry_points` / 6 · `link_calls`** | Container (`node_preparation`, `indexers/typescript.py`) | Su Lerna `< 7` collega i pacchetti locali con `lerna bootstrap --ignore-scripts`; `scip-typescript` usa `lerna` nei `WORKSPACES` per risolvere gli import tra membri | `node_modules` collegati + `index.scip` |
| **7 · `run_and_observe`** | Container (`node_prepare`, `dynamic/javascript.py`, `runner.py`) | Ripristina il monorepo ed esegue i test sotto `javascript_record.js` con `NX_DAEMON=false NX_NO_CLOUD=true NX_SKIP_NX_CACHE=true` (evitando replay da cache su Lerna 6–8) | Siti di chiamata osservati + log |

## Comandi eseguiti da Daodan

- **Step 4 — Modello nativo Lerna** (`premap/lerna.py`, `phase="execute"`, `NX_DAEMON=false NX_NO_CLOUD=true npm_config_offline=true`):
  ```sh
  ./node_modules/.bin/lerna list --all --json
  ./node_modules/.bin/lerna list --all --graph
  ```
- **Restore — Lerna legacy `< 7`** (`RESTORES["lerna"]`, eseguito dopo il restore della radice):
  ```sh
  node_modules/.bin/lerna bootstrap --ignore-scripts
  ```
- **Lerna moderno `>= 7`**: `bootstrap` è stato rimosso da Lerna 7 — Daodan si affida ai workspace del package manager.

## File nel codice di Daodan

- [`daodan/core/premap/lerna.py`](../../daodan/core/premap/lerna.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py) (`TOOLS["lerna"]`): sorgente `model` (`COMMAND_NODES = True`, `MODEL_FACETS`).
- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_lerna`, con default `packages/*`) e [`premap/module_graph.py`](../../daodan/core/premap/module_graph.py): lettore statico di `lerna.json`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `RESTORES["lerna"]`, `_lerna()`, `lerna_major()` (npm/Yarn/pnpm), `_lerna_bootstraps()`, integrazione in `node_prepare()`.
- [`daodan/core/premap/npm_tests.py`](../../daodan/core/premap/npm_tests.py), [`daodan/core/test_runners.py`](../../daodan/core/test_runners.py), [`daodan/core/dynamic/javascript.py`](../../daodan/core/dynamic/javascript.py), [`daodan/core/indexers/typescript.py`](../../daodan/core/indexers/typescript.py): riconoscimento runner `lerna`, bypass cache Nx e mapping `WORKSPACES`.

## Limiti, sicurezza e gap noti

1. **Legacy `< 7` vs moderno `>= 7`**: se `lerna_major` è `>= 7` e mancano i `workspaces` nel `package.json`, i membri restano `restore_failed`; con range aperti senza lockfile (`>=6`, `*`, `latest`) i membri con lockfile proprio restano indipendenti.
2. **Guardie conservative (`_lerna_bootstraps`)**: se `useWorkspaces` è true, il `npmClient` differisce, o `scope`/`ignore` usano caratteri multimatch complessi, il membro mantiene il proprio restore.
3. **Sicurezza e native addon**: `lerna bootstrap` gira sempre con `--ignore-scripts`; addon nativi incompatibili con Node 24 (es. `deasync`) emergono come `generation_failed`.

## Test e prove su Modal

- Test unitari: [`tests/test_codebase_map_premap_nx_lerna.py`](../../tests/test_codebase_map_premap_nx_lerna.py), [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python) · [nx-lerna-real.json](../../benchmarks/tool-coverage/results/nx-lerna-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-PX5mhuAMnNLo1IjDpfFeWE)): `lerna/getting-started-example` (modello nativo: 3 membri, grafo `remixapp -> footer, header`, nodi `lerna.json` + Jest osservato in `packages/header` con **5 siti registrati**) e `bitflower/stencil-lerna` (Lerna 3, Stencil produce `lib/index.js`).
