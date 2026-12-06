# Angular CLI (`angular.json`)

CLI e workspace architect ufficiale di Angular (`angular.json` / `.angular.json`): Daodan usa `@angular-devkit/core` nel container per leggere i target `serve`/`build` e le porte (Step 4), `@angular/compiler` per i template (Step 5) e `npx --no ng` per compilare e avviare l'app in Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Modello + Entry point + Build/Avvio app (Step 7 parziale)** |
| **Capacità** | Lettura ✅ (`angular.json`) · Modello container ✅ (`workspaces.readWorkspace`) · Comandi box ⚠️ (`FOUND` starts/builds) · Restore ⚠️ (via Node restore) · Indice S6 ✅ (via `scip-typescript`) · Runtime/Test S7 ⚠️ (build+`ng serve`, nessun observer Angular dedicato) |
| **Sito ufficiale** | [angular.dev](https://angular.dev/) · [Workspace config](https://angular.dev/reference/configs/workspace-config#optimization-configuration) |
| **Versione fissata** | Installata dal progetto (`@angular/cli`, `@angular-devkit/core`, `@angular/compiler`); adattatori `angular-workspace@daodan/premap/v1` e `angular@daodan/premap/v2` |
| **File trigger** | Step 4: `angular.json`, `.angular.json` (sempre attivo). Step 5: `@angular/core` o `@angular/compiler` + `@Component` (filtrato da Step 3 `READERS["angular"]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `angular` e abilita l'estrattore template in Step 5 | Instradamento Step 5 |
| **4 · `find_modules`** | Host (`build_units`) + Container (`angular_workspace.mjs`) | Usa `workspaces.readWorkspace` (in sola lettura) del progetto per estrarre progetti e target `serve`/`build` con eventuale `options.port` | `units` (`angular-project`), `workspace` (`tool: "angular"`), `starts` (`ng serve`), `builds` (`ng build`) |
| **5 · `find_entry_points`** | Container (`angular_templates.mjs`) | Usa `@angular/compiler` (`parseTemplate` + `R3TargetBinder`) e `@angular/compiler-cli` (`getTemplateTypeChecker`) sui template | `framework_entries` (eventi e binding template) |
| **7 · `run_and_observe`** | Container (`dynamic/runner.py`, `app.py`) | Esegue `npx --no ng build` / `ng serve --project <name>` per osservare l'app live nel browser | Build + avvio HTTP osservato |

## Comandi eseguiti da Daodan

- **Step 4 — Lettura workspace nel container** (`phase="execute"`, dopo restore Node condiviso, 3 GB RAM):
  ```sh
  daodan-angular-workspace    # esegue: node /daodan/state/tools/angular_workspace.mjs
  ```
- **Step 5 — Analisi template (ruolo compiler)**:
  ```sh
  daodan-angular /daodan/state/in/angular-jobs-<n>.json
  timeout --kill-after=10 <sec> daodan-angular --types /daodan/state/in/angular-jobs-<n>.json
  ```
- **Step 7 — Build e avvio emessi (`runner="npx"`, mai scarica pacchetti grazie a `--no`)**:
  ```sh
  npx --no ng build --project <name>
  npx --no ng serve --project <name>
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_angular`), [`premap/angular_workspace.py`](../../daodan/core/premap/angular_workspace.py) e [`angular_workspace.mjs`](../../daodan/core/premap/angular_workspace.mjs): lettore statico e modello workspace read-only.
- [`daodan/core/entry_points/angular.py`](../../daodan/core/entry_points/angular.py) e [`angular_templates.mjs`](../../daodan/core/entry_points/angular_templates.mjs): parser e type-checker dei template Angular in Step 5.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["angular-workspace"]` e `TOOLS["angular"]` (restore Node condiviso, 3 GB RAM).
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): esegue `npx --no ng` tramite `family="node"`.

## Limiti, sicurezza e gap noti

1. **Solo `serve` e `build`**: non emette `command_files` per altri target Architect, non legge le `configurations` di `serve` e non indovina la porta 4200 se non è dichiarata.
2. **Build di produzione offline**: l'ottimizzazione font di Angular prova a scaricare Google Fonts e viene bloccata dal proxy; `--configuration development` compila offline.
3. **Yarn PnP**: senza `node_modules/.bin`, `npx --no ng` fallisce (`app_not_started`).
4. **Sicurezza**: `WorkspaceHost` in `angular_workspace.mjs` è rigorosamente read-only (`writeFile` lancia errore) e `npx --no` impedisce download non autorizzati.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_angular.py`](../../tests/test_codebase_map_premap_angular.py), [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `gothinkster/angular-realworld-example-app` (`angular-conduit`) — build `development` offline e `ng serve` pronto su porta 4200.
