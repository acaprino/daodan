# Lerna

Strumento per monorepo JavaScript/TypeScript (`lerna.json`): Daodan legge i pacchetti del workspace in Step 4, distingue automaticamente Lerna legacy (`< 7`, con `lerna bootstrap`) da Lerna moderno (`>= 7`, basato sui workspace del package manager) durante il restore e mappa i membri nei `paths` di `scip-typescript`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Lettura workspace + Restore legacy + Indice (Step 6)** |
| **Capacità** | Lettura ✅ (`lerna.json`) · Modello container — · Comandi box ⚠️ (via `package.json`) · Restore ✅ (`lerna bootstrap` per `< 7`) · Indice S6 ✅ (mapping workspace in `scip-typescript`) · Runtime/Test S7 ⚠️ (via restore + `npm`/`jest`) |
| **Sito ufficiale** | [lerna.js.org](https://lerna.js.org/) |
| **Versione fissata** | Installata dal progetto (`node_modules/.bin/lerna`); `lerna_major()` legge la major da lockfile/`package.json` |
| **File trigger** | `lerna.json` (sempre attivo in `build_units.py` e `preparation.py`; non presente in `service-registry.json` o `build-tools.json`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`, `module_graph`) + Container (`node_prepare`) | Legge i glob `packages` di `lerna.json` e gestisce il bootstrap per i tool Node della pre-mappa | `workspace` (`tool: "lerna"`, `members`) |
| **5 · `find_entry_points` / 6 · `link_calls`** | Container (`node_preparation`, `indexers/typescript.py`) | Su Lerna `< 7` collega i pacchetti locali con `lerna bootstrap --ignore-scripts`; `scip-typescript` usa `lerna.json` per mappare gli import tra membri | `node_modules` collegati + `index.scip` |
| **7 · `run_and_observe`** | Container (`node_prepare`, `dynamic/javascript.py`, `runner.py`) | Ripristina il monorepo prima di eseguire i test/avvii dei pacchetti membri | Dipendenze pronte per Step 7 |

## Comandi eseguiti da Daodan

- **Restore — Lerna legacy `< 7`** (`RESTORES["lerna"]`, eseguito dopo il restore della radice, sostituisce l'install dei membri gestiti ma conserva i loro `rebuild`):
  ```sh
  node_modules/.bin/lerna bootstrap --ignore-scripts
  ```
- **Lerna moderno `>= 7`**: `bootstrap` è stato rimosso da Lerna 7 — Daodan non esegue Lerna e si affida ai workspace del package manager (i membri fuori dai `workspaces` della radice emettono gap `restore_failed`).

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_lerna`) e [`premap/module_graph.py`](../../daodan/core/premap/module_graph.py): lettura `lerna.json` → `workspace` (`tool: "lerna"`).
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `RESTORES["lerna"]`, `_lerna()`, `lerna_major()`, `_lerna_bootstraps()`, integrazione in `node_prepare()`.
- [`daodan/core/indexers/typescript.py`](../../daodan/core/indexers/typescript.py): include `"lerna"` in `WORKSPACES` per restore e mapping `paths`.

## Limiti, sicurezza e gap noti

1. **Legacy `< 7` vs moderno `>= 7`**: se `lerna_major` è `>= 7` e mancano i `workspaces` nel `package.json`, i membri restano `restore_failed`; con range aperti senza lockfile (`>=6`, `*`, `latest`) i membri con lockfile proprio restano indipendenti.
2. **Guardie conservative (`_lerna_bootstraps`)**: se `useWorkspaces` è true, il `npmClient` differisce, o `scope`/`ignore` usano caratteri multimatch complessi, il membro mantiene il proprio restore.
3. **Sicurezza e native addon**: `lerna bootstrap` gira sempre con `--ignore-scripts` (i rebuild avvengono nella fase successiva); addon nativi incompatibili con Node 24 (es. `deasync`) emergono come `generation_failed`.
4. **Nessuna sorgente pre-mappa dedicata**: non esiste `premap/lerna.py`, né riconoscimento in Step 3 (`service-registry.json`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_real_extra_build_tools.py`](../../tests/test_real_extra_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `lerna/getting-started-example` (Lerna 5, Jest passato in `packages/header`) e `bitflower/stencil-lerna` (Lerna 3, Stencil produce `lib/index.js`).
