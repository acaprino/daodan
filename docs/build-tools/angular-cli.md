# Angular CLI (`angular.json`)

CLI e workspace architect ufficiale di Angular (`angular.json` / `.angular.json`): Daodan usa `@angular-devkit/core` nel container per leggere i target `serve`/`build` e le porte (Step 4), `@angular/compiler` per i template (Step 5) e `npx --no ng` per compilare e avviare l'app in Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Modello + Comandi box + Entry point + Indice + Build/Avvio/Test osservati** |
| **Capacità** | Lettura ✅ (`angular.json`) · Modello container ✅ (`workspaces.readWorkspace`) · Comandi box ✅ (ogni target e configurazione, `ng run`) · Restore ⚠️ (via Node restore) · Indice S6 ✅ (via `scip-typescript`) · Runtime/Test S7 ✅ (build, `ng serve` e siti di `ng test --watch=false` ricondotti ai sorgenti) |
| **Sito ufficiale** | [angular.dev](https://angular.dev/) · [Workspace config](https://angular.dev/reference/configs/workspace-config#optimization-configuration) |
| **Versione fissata** | Installata dal progetto (`@angular/cli`, `@angular-devkit/core`, `@angular/compiler`); adattatori `angular-workspace@daodan/premap/v2` e `angular@daodan/premap/v2` |
| **File trigger** | Step 4: `angular.json`, `.angular.json` (sempre attivo). Step 5: `@angular/core` o `@angular/compiler` + `@Component` (filtrato da Step 3 `READERS["angular"]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `angular` e abilita l'estrattore template in Step 5 | Instradamento Step 5 |
| **4 · `find_modules`** | Host (`build_units`) + Container (`angular_workspace.mjs`) | Usa `workspaces.readWorkspace` (in sola lettura) del progetto per estrarre progetti e target `serve`/`build` con eventuale `options.port` | `units` (`angular-project`), `workspace` (`tool: "angular"`), `starts` (`ng serve`), `builds` (`ng build`), `tests` (`ng test`), `command_files` (`ng run <progetto>:<target>[:<configurazione>]` alla riga della chiave) |
| **5 · `find_entry_points`** | Container (`angular_templates.mjs`) | Usa `@angular/compiler` (`parseTemplate` + `R3TargetBinder`) e `@angular/compiler-cli` (`getTemplateTypeChecker`) sui template | `framework_entries` (eventi e binding template) |
| **7 · `run_and_observe`** | Container (`dynamic/runner.py`, `app.py`, `dynamic/javascript.py`) | Esegue build e avvio dell'app. Lancia `ng test --watch=false` dalla cartella del workspace sotto il registratore JS, per tutti i progetti con un target `test`. | Build, avvio HTTP e siti di chiamata dei test sui sorgenti |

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
  npx --no ng test --watch=false   # un workspace con un target `test`, nella sua cartella
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_angular`), [`premap/angular_workspace.py`](../../daodan/core/premap/angular_workspace.py) e [`angular_workspace.mjs`](../../daodan/core/premap/angular_workspace.mjs): lettore statico e modello workspace read-only.
- [`daodan/core/entry_points/angular.py`](../../daodan/core/entry_points/angular.py) e [`angular_templates.mjs`](../../daodan/core/entry_points/angular_templates.mjs): parser e type-checker dei template Angular in Step 5.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["angular-workspace"]` e `TOOLS["angular"]` (restore Node condiviso, 3 GB RAM).
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): esegue `npx --no ng` tramite `family="node"`.

## Limiti, sicurezza e gap noti

1. **Mappe dei test Vitest**. Nei container di test dedicati il registratore apre l'inspector Node sul loopback con una porta effimera. Vitest può così allegare le mappe inline ai chunk. Nei pod che condividono la rete con servizi CI, il registratore usa la sessione interna e le mappe tenute separate da Vitest possono lasciare un gap `not_observed`.
2. **Build di produzione offline**: l'ottimizzazione font di Angular prova a scaricare Google Fonts e viene bloccata dal proxy; `--configuration development` compila offline.
3. **Yarn PnP**: senza `node_modules/.bin`, `npx --no ng` fallisce (`app_not_started`).
4. **Sicurezza**: `WorkspaceHost` in `angular_workspace.mjs` è rigorosamente read-only (`writeFile` lancia errore) e `npx --no` impedisce download non autorizzati.
5. **Comandi dichiarati**. La porta di avvio viene dal workspace. Uno script `test` di `package.json` che lancia `ng test` resta una seconda esecuzione `npm` (`npm_tests`).

## Test e prove su Modal

- Test: [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py) (`json_lines`), [`tests/test_codebase_map_premap_angular.py`](../../tests/test_codebase_map_premap_angular.py), [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `gothinkster/angular-realworld-example-app` (`angular-conduit`) — build `development` offline e `ng serve` pronto su porta 4200.
- Su `ionic-team/ionic-conference-app@bfc8592`, Angular 22 con Vitest su jsdom produce 9 nodi comando. La build esce con codice `0`, `ng serve` risponde sulla porta 4200 e il comando standard `ng test --watch=false` registra 1.817 siti in 36 file. Di questi, 195 raggiungono una funzione collocata nei sorgenti TypeScript del progetto. [Risultato](../../benchmarks/tool-coverage/results/vitest-standard-tests.json)
