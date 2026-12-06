# Nx

Strumento di gestione monorepo e task runner con target inferiti da plugin (`nx.json` / `project.json`): Daodan interroga la CLI `nx show` offline nel container in Step 4 per esporre i target risolti (inclusi quelli inferiti dai plugin, es. `vite:build`) come nodi comando per i box LLM.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura ✅ (`project.json`) · Modello container ✅ (`nx show`) · Comandi box ✅ (`npx --no nx run`) · Restore ⚠️ (via Node restore) · Indice S6 ⚠️ (via `npm-package`) · Runtime/Test S7 — |
| **Sito ufficiale** | [nx.dev](https://nx.dev/) · [CLI `nx show`](https://nx.dev/docs/reference/nx-commands#nx-show) |
| **Versione fissata** | Installata dal progetto (`./node_modules/.bin/nx` dopo restore Node); adattatore `nx@daodan/premap/v1` |
| **File trigger** | `nx.json` (modello container, sempre attivo), `project.json` (lettore statico `build_units`); riconosciuto in Step 3 come `nxjs` |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `nxjs` nello stack | Metadati stack |
| **4 · `find_modules`** | Host (`build_units`) + Container (`nx_model.mjs`) | Interroga `nx show projects/project --json` offline per ottenere i target dichiarati e inferiti dai plugin e associarli al modulo proprietario (`project.json` o `package.json`) | `units` (`nx-project`), `command_files` (`npx --no nx run <proj>:<target>`), ownership `tsconfig*.json` in `premap/tsc.py` |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Fornisce i target Nx (con `root` del workspace) come nodi citabili nei box | Nodi `NODES` / `CALL:` e nomi in `runnable` |

## Comandi eseguiti da Daodan

- **Step 4 — Interrogazione Nx offline** (`phase="execute"`, dopo restore Node condiviso, `NX_DAEMON=false NX_NO_CLOUD=true npm_config_offline=true`, timeout 60s, max 8 MiB):
  ```sh
  node /daodan/state/tools/nx_model.mjs
  # esegue internamente via execFileSync:
  ./node_modules/.bin/nx show projects --json
  ./node_modules/.bin/nx show project <name> --json
  ```
- **Invocazione emessa nei nodi**:
  ```sh
  npx --no nx run <project>:<target>    # dalla cartella del workspace nx.json
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_nx_project`), [`premap/nx.py`](../../daodan/core/premap/nx.py) e [`nx_model.mjs`](../../daodan/core/premap/nx_model.mjs): lettore statico `project.json` e sorgente `model` (`COMMAND_NODES = True`).
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["nx"]` (Node + `nx_model.mjs`, restore Node condiviso, 3 GB RAM).
- [`daodan/core/premap/tsc.py`](../../daodan/core/premap/tsc.py): assegna i `tsconfig*.json` con priorità a `nx-project`.
- [`daodan/core/boxes/module_commands.py`](../../daodan/core/boxes/module_commands.py), [`commands.py`](../../daodan/core/boxes/commands.py), [`runnable.py`](../../daodan/core/boxes/runnable.py): consumo dei nodi Nx.

## Limiti, sicurezza e gap noti

1. **Nessun numero di riga (`partial: true`)**: `nx show` non riporta righe d'origine (`line: None`), quindi il listing resta `partial: true` per conservare accanto anche gli script statici di `package.json`.
2. **Solo `command_files`**: non emette direttamente `starts`, `builds` o `tests`; `nx-project` non è in `UNIT_KINDS` di `scip-typescript` (indicizzazione passa dai pacchetti `npm-package`).
3. **Sicurezza e validazione**: daemon e Nx Cloud spenti, esecuzione offline senza mai eseguire i target scoperti; nomi con prefisso `-` o percorsi fuori inventario vengono scartati (`model_partial` / `command_origin_missing`).

## Test e prove su Modal

- Test: [`tests/test_real_monorepo_build_tools.py`](../../tests/test_real_monorepo_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `nrwl/nx-recipes` (`npm-workspaces` → `@tuskdesign/demo:vite:build` inferito e compilato; `react-monorepo` → `@react-monorepo/inventory:build`).
