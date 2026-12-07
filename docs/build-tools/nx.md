# Nx

Strumento di gestione monorepo e task runner con target inferiti da plugin (`nx.json` / `project.json`): Daodan esegue `nx graph --file` (con fallback a `nx show`) offline nel container in Step 4 per raccogliere workspace, unità con `depends_on`, target (dichiarati e inferiti), configurazioni, `starts`, `builds` e `tests`, indicizza sia `npm-package` sia `nx-project` in Step 6 e osserva i test e gli avvii in Step 7 con `NX_DAEMON=false NX_NO_CLOUD=true NX_SKIP_NX_CACHE=true`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ (`project.json`) · Modello container ✅ (`nx graph --file` + fallback `nx show`) · Comandi box ✅ (`npx --no nx run`, incluse configurazioni e `needs`) · Restore ✅ (via Node restore) · Indice S6 ✅ (`npm-package` + `nx-project` in `scip-typescript`) · Runtime/Test S7 ✅ (test osservati con `javascript_record.js`, `NX_SKIP_NX_CACHE=true`, `CI=true` + avvii `serve`/`dev`) |
| **Sito ufficiale** | [nx.dev](https://nx.dev/) · [CLI `nx graph` / `nx show`](https://nx.dev/docs/reference/nx-commands) |
| **Versione fissata** | Installata dal progetto (`./node_modules/.bin/nx` dopo restore Node); adattatore `nx@daodan/premap/v2` |
| **File trigger** | `nx.json` (modello container, sempre attivo), `project.json` (lettore statico `build_units`); riconosciuto in Step 3 come `nxjs` |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `nxjs` nello stack | Metadati stack |
| **4 · `find_modules`** | Host (`build_units`) + Container (`nx_model.mjs`) | Interroga `nx graph --file` (fallback `nx show`) offline per ottenere grafo dipendenze tra progetti, tipi (`application`/`library`), target dichiarati/inferiti, configurazioni, porte e righe di dichiarazione da `project.json`/`package.json` | `workspace` (`tool: "nx"`), `units` (`nx-project` / `npm-package` con `depends_on`), `starts`, `builds`, `tests`, `command_files` |
| **6 · `link_calls`** | Container (`indexers/typescript.py`) | `scip-typescript` include `nx-project` in `UNIT_KINDS` e `"nx"` in `WORKSPACES` | `engine-edges.sqlite` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `dynamic/runner.py`) | Esegue i target `test` (`npx --no nx run <proj>:test`) con `NX_DAEMON=false NX_NO_CLOUD=true NX_SKIP_NX_CACHE=true CI=true` sotto `javascript_record.js`, e avvia `serve`/`dev` | Siti osservati, log e controlli UI |

## Comandi eseguiti da Daodan

- **Step 4 — Interrogazione Nx offline** (`phase="execute"`, dopo restore Node condiviso, `NX_DAEMON=false NX_NO_CLOUD=true npm_config_offline=true`, timeout 60s, max 16 MiB):
  ```sh
  node /daodan/state/tools/nx_model.mjs
  # esegue internamente via execFileSync:
  ./node_modules/.bin/nx graph --file=/tmp/daodan-nx-graph-<pid>.json
  # fallback su Nx più vecchi:
  ./node_modules/.bin/nx show projects --json
  ./node_modules/.bin/nx show project <name> --json
  ```
- **Invocazioni emesse nei nodi, `builds`, `starts` e `tests`**:
  ```sh
  npx --no nx run <project>:<target>[:<configuration>]
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_nx_project`), [`premap/nx.py`](../../daodan/core/premap/nx.py) e [`nx_model.mjs`](../../daodan/core/premap/nx_model.mjs): lettore statico `project.json` e sorgente `model` (`COMMAND_NODES = True`, `MODEL_FACETS`).
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["nx"]` (Node + `nx_model.mjs`, restore Node condiviso, 3 GB RAM).
- [`daodan/core/indexers/typescript.py`](../../daodan/core/indexers/typescript.py): `UNIT_KINDS` include `"nx-project"` e `WORKSPACES` include `"nx"`.
- [`daodan/core/dynamic/javascript.py`](../../daodan/core/dynamic/javascript.py) e [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): esportano `NX_DAEMON=false NX_NO_CLOUD=true` (+ `NX_SKIP_NX_CACHE=true` e `CI=true` sui test Nx).

## Limiti, sicurezza e gap noti

1. **Target inferiti senza riga (`line: None`)**: i target generati da plugin Nx non hanno una chiave statica in `project.json`/`package.json`; i target dichiarati mantengono la riga esatta (`command_nodes.json_lines`), mentre gli inferiti restano `line: None` (`partial: true`).
2. **Sicurezza e validazione**: daemon, Nx Cloud e cache di replay spenti in esecuzione; Step 4 non esegue mai target scoperti; nomi con prefisso `-` o percorsi fuori inventario vengono scartati (`model_partial` / `command_origin_missing`).

## Test e prove su Modal

- Test unitari: [`tests/test_codebase_map_premap_nx_lerna.py`](../../tests/test_codebase_map_premap_nx_lerna.py), [`tests/test_codebase_map_modules.py`](../../tests/test_codebase_map_modules.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python) · [nx-lerna-real.json](../../benchmarks/tool-coverage/results/nx-lerna-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-PX5mhuAMnNLo1IjDpfFeWE)): `nrwl/nx-recipes` (`npm-workspaces` → `@tuskdesign/demo:vite:build` inferito e compilato; `react-monorepo` → `nx graph` con 7 unità, 2 avvii, 5 test e osservazione di `@react-monorepo/orders:test` con **6 siti registrati**).
