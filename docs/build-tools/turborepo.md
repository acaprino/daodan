# Turborepo

Build system e task orchestrator con cache per monorepo JavaScript/TypeScript (`turbo.json` / `turbo.jsonc`): Daodan legge staticamente `turbo.json`/`turbo.jsonc` con tree-sitter JSON, esegue `./node_modules/.bin/turbo run <tasks...> --dry=json` nel container per scoprire il grafo dei task (`command_files`, `builds`, `starts`, `tests`) ed esegue test e avvii in Step 7 con `TURBO_ENV_MODE=loose`, `TURBO_FORCE=true` e `TURBO_TELEMETRY_DISABLED=1`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo (Step 4, 6, 7)** |
| **Capacità** | Lettura ✅ (`command_nodes._turbo`, tree-sitter JSON/JSONC) · Modello container ✅ (`turbo run ... --dry=json`) · Comandi box ✅ (`turbo.json` + `<pkg>/package.json` con `needs`) · Restore ✅ (via Node restore condiviso) · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ✅ (`turbo-run` + `TURBO_ENV_MODE=loose` + `TURBO_FORCE=true`) |
| **Sito ufficiale** | [turborepo.com](https://turborepo.com/) · [CLI `run --dry`](https://turborepo.dev/docs/reference/run#--dry--dry-run) |
| **Versione fissata** | Installata dal progetto (`./node_modules/.bin/turbo`; `TURBO_ENV_MODE=loose` supportato da Turborepo `>= 2.1.0`) |
| **File trigger** | `turbo.json` e `turbo.jsonc` radice (salta le configurazioni di pacchetto con `"extends": ["//"]`; sempre attivo, `STACK_INDEPENDENT_MODELS`), oltre agli script `turbo ... test` in `package.json` (`npm_tests.py`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `turborepo` nello stack | Metadati stack |
| **4 · `find_modules`** | Host (`command_nodes._turbo`, `npm_tests.py`) + Container (`premap/turbo.py`) | Legge i task da `turbo.json`/`turbo.jsonc` con tree-sitter JSON e interroga `turbo run <tasks...> --dry=json` per risolvere comandi, dipendenze, `persistent` e cartelle senza usare l'instabile `turbo query` | `command_files` (su `turbo.json` e `<pkg>/package.json` con `needs`), `builds`, `starts`, `tests` (`runner="turbo-run"` e `"turbo"`) |
| **6 · `link_calls`** | Container (`indexers/typescript.py`) | Indicizza i pacchetti del monorepo tramite restore Node condiviso e `scip-typescript` | `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `dynamic/runner.py`) | Esporta `TURBO_ENV_MODE=loose TURBO_FORCE=true TURBO_TELEMETRY_DISABLED=1` così Turbo esegue dal vivo i test (incluse le dipendenze `^build`) sotto `javascript_record.js` | Archi runtime JS/TS osservati + build/avvio app |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (`phase="execute"`, dopo restore Node condiviso, 3 GB RAM, `TURBO_TELEMETRY_DISABLED=1`):
  ```sh
  ./node_modules/.bin/turbo run <tasks...> --dry=json
  ```
- **Step 7 — Osservazione test (`dynamic/javascript.py`) e avvii/build (`dynamic/runner.py`)**:
  ```sh
  export DYN_ROOT=/work DYN_BABEL=.../@babel/core TURBO_ENV_MODE=loose TURBO_FORCE=true TURBO_TELEMETRY_DISABLED=1
  NODE_OPTIONS="--require /daodan/state/in/javascript_record.js" sh -c 'exec npx --no turbo run <taskId>'
  ```

## File nel codice di Daodan

- [`daodan/core/premap/turbo.py`](../../daodan/core/premap/turbo.py) e [`container_runner.py`](../../daodan/core/container_runner.py): adattatore `model` (`turbo@daodan/premap/v1`, `TOOLS["turbo"]` con `PATH` che include `corepack/bin` e `TURBO_TELEMETRY_DISABLED=1`).
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_turbo` (tree-sitter `json`, `tasks` v2 e `pipeline` v1, `dependsOn` → `needs`).
- [`daodan/core/premap/npm_tests.py`](../../daodan/core/premap/npm_tests.py) e [`daodan/core/test_runners.py`](../../daodan/core/test_runners.py): script `turbo ... test` (`runner="turbo"`) e `turbo watch` in `ENDLESS`.
- [`daodan/core/dynamic/javascript.py`](../../daodan/core/dynamic/javascript.py) e [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): `TURBO_ENV_MODE=loose`, `TURBO_FORCE=true`, `TURBO_TELEMETRY_DISABLED=1`, `UNREACHED["turbo"]`.

## Limiti, sicurezza e gap noti

1. **Perché `--dry=json` e non `turbo query`**: provato su Modal (`REPORT.md`), `turbo query` cambia schema GraphQL tra versioni minor (`2.10.12` vs `2.11.7`) e include script non dichiarati in `turbo.json` che `turbo run` rifiuta (`web#preview`). Leggere i task dichiarati da `turbo.json`/`turbo.jsonc` e risolverli con `turbo run <tasks...> --dry=json` funziona su entrambe le versioni e filtra `<NONEXISTENT>`.
2. **Modalità `strict` e vecchie versioni**: se uno script forza `--env-mode=strict` o usa Turbo `< 2.1.0`, Turbo elimina le variabili `DYN_*` → gap `nothing_recorded` (`UNREACHED["turbo"]`).
3. **Dipende dal restore Node**: il binario `./node_modules/.bin/turbo` viene ripristinato dal package manager del monorepo (`npm`/`pnpm`/`yarn`/`bun`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_turbo.py`](../../tests/test_codebase_map_premap_turbo.py), [`tests/test_codebase_map_dynamic_javascript.py`](../../tests/test_codebase_map_dynamic_javascript.py), [`tests/test_real_monorepo_build_tools.py`](../../tests/test_real_monorepo_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python), [`lotto2-turbo-tsc-bun.json`](../../benchmarks/tool-coverage/results/lotto2-turbo-tsc-bun.json)):
  - `PallabDev/Monorepo-Setup` (`42bba63e`, Turbo `2.11.7`): `premap.turbo` rileva 3 `builds`, 2 `starts` e `command_files` con `needs`; `npx --no turbo run @minurl/api#build` compila dipendenza e API (`2 successful`).
  - `vercel/turborepo` (`adcc3e4b`, `examples/with-vitest`, Turbo `2.10.12`): `premap.turbo` rileva 4 `builds`, 2 `starts` e 3 `tests`; Step 7 osserva `npx --no turbo run docs#test` con **6 siti di chiamata registrati** (`exit 0`).
