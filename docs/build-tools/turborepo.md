# Turborepo

Build system e task orchestrator con cache per monorepo JavaScript/TypeScript (`turbo.json`): Daodan riconosce gli script di test che invocano `turbo` e abilita `TURBO_ENV_MODE=loose` in Step 7 per osservare le chiamate nei sottoprocessi, mantenendo deliberatamente il percorso tramite gli script dichiarati in `package.json` anziché un catalogo `turbo query`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Riconoscimento script + supporto osservazione Step 7** |
| **Capacità** | Lettura ⚠️ (solo script in `package.json`, non `turbo.json`) · Modello container — · Comandi box ⚠️ (via `package.json`) · Restore ⚠️ (via npm/pnpm/yarn) · Indice S6 — · Runtime/Test S7 ⚠️ (`TURBO_ENV_MODE=loose` sui test via `npm run`) |
| **Sito ufficiale** | [turborepo.com](https://turborepo.com/) · [CLI `run --dry`](https://turborepo.dev/docs/reference/run#--dry--dry-run) |
| **Versione fissata** | Installata dal progetto (`TURBO_ENV_MODE=loose` supportato da Turborepo `>= 2.1.0`) |
| **File trigger** | Script in `package.json` che invocano `turbo ... test` (`npm_tests.py`); riconosciuto in Step 3 come `turborepo` (non in `build-tools.json`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `turborepo` nello stack | Metadati stack |
| **4 · `find_modules`** | Host (`premap/npm_tests.py`) | Rileva gli script `turbo ... test` come test runner (`runner="turbo"`) e scarta gli script `turbo watch` | `tests` (`runner="turbo"`), eventuale `tests_not_declared` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`) | Esporta `TURBO_ENV_MODE=loose` così i sottoprocessi lanciati da Turbo non perdono le variabili `DYN_*` del recorder JS | Archi runtime JS/TS osservati (o diagnosi mirata `UNREACHED["turbo"]`) |

## Comandi eseguiti da Daodan

- **Pipeline di produzione**: Daodan **non invoca direttamente il binario `turbo`**. Esegue lo script `package.json` che chiama `turbo` attraverso `npm run "$3"` (`dynamic/javascript.py`) o `[<manager>, "run", ...]` (`dynamic/runner.py`) con:
  ```sh
  export DYN_ROOT=/work DYN_BABEL=.../@babel/core TURBO_ENV_MODE=loose
  NODE_OPTIONS="--require /daodan/state/in/javascript_record.js" npm run "$3"
  ```
- **Comandi esplorati solo nelle prove su Modal (`test_real_monorepo_build_tools.py`)**: `./node_modules/.bin/turbo run build --dry=json` e `./node_modules/.bin/turbo query ...` (non inseriti in produzione — vedi sotto).

## File nel codice di Daodan

- [`daodan/core/premap/npm_tests.py`](../../daodan/core/premap/npm_tests.py): classifica gli script `turbo ... test` (`runner="turbo"`) e marca `turbo watch` in `ENDLESS`.
- [`daodan/core/test_runners.py`](../../daodan/core/test_runners.py): elenca `"turbo"` in `JAVASCRIPT_RUNNERS`.
- [`daodan/core/dynamic/javascript.py`](../../daodan/core/dynamic/javascript.py): imposta `TURBO_ENV_MODE=loose` e gestisce la diagnosi `UNREACHED["turbo"]`.
- [`daodan/core/premap/npm.py`](../../daodan/core/premap/npm.py), [`npm_start.py`](../../daodan/core/premap/npm_start.py), [`command_nodes.py`](../../daodan/core/premap/command_nodes.py): leggono gli script `package.json` che chiamano `turbo`.

## Limiti, sicurezza e gap noti

1. **Perché manca un catalogo automatico `turbo`**: provato su Modal (`REPORT.md`), `turbo query` cambia schema GraphQL tra versioni minor (`2.10.12` non ha `RepositoryTask.command`, presente in `2.11.7`) e suggerisce script che poi `turbo run --dry=json` rifiuta (`web#preview`).
2. **Modalità `strict` e vecchie versioni**: se uno script forza `--env-mode=strict` o usa Turbo `< 2.1.0`, Turbo elimina le variabili `DYN_*` → gap `nothing_recorded` (`UNREACHED["turbo"]`).
3. **Nessun lettore di `turbo.json`**: workspace e restore dipendono dal package manager sottostante (`npm`/`pnpm`/`yarn`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_dynamic_javascript.py`](../../tests/test_codebase_map_dynamic_javascript.py), [`tests/test_real_monorepo_build_tools.py`](../../tests/test_real_monorepo_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `vercel/turborepo` (`examples/with-vite`, 2.10.12) e `PallabDev/Monorepo-Setup` (MinURL, 2.11.7 — build API + libreria dipendente verdi).
