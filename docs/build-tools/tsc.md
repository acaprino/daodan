# TypeScript (`tsc` e `scip-typescript`)

Compilatore e type-checker ufficiale di TypeScript (`tsconfig*.json`): Daodan esegue `tsc --showConfig` nel container per risolvere `extends`, `references` e alias `paths` (Step 4) e usa `scip-typescript` + `typescript_unbound.js` per il grafo semantico delle chiamate JS/TS/Vue/Svelte (Step 6).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Modello configurazione + Indice semantico completo (Step 6)** |
| **Capacità** | Lettura ✅ (tree-sitter TS) · Modello container ✅ (`tsc --showConfig`) · Comandi box — · Restore ⚠️ (via Node restore) · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ⚠️ (source map TS in `dynamic/javascript.py`) |
| **Sito ufficiale** | [typescriptlang.org](https://www.typescriptlang.org/) |
| **Versione fissata** | `typescript@6.0.3` in Step 4; `@sourcegraph/scip-typescript@0.6.2` (TS 6) + `@vue/language-core@3.3.14` in Step 6 |
| **File trigger** | `tsconfig*.json` (Step 4, filtrato da Step 3 `build-tools.json`: `"typescript": ["tsc"]`); `.ts`/`.tsx`/`.mts`/`.cts` (Step 2/6; `.ts` XML Qt esclusi da `ts.xml-document`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `typescript` e abilita `premap/tsc.py` | Instradamento Step 4 |
| **4 · `find_modules`** | Container (`premap/tsc.py`) | Risolve catene `extends` (anche dentro `node_modules` o file generati), project `references` e `compilerOptions.paths` senza compilare | `units[].config.tsconfig` e `config.paths` |
| **6 · `link_calls`** | Container (`indexers/typescript.py`) | Installa `@types/*` mancanti, esegue eventuali generatori (`.svelte-kit`), indicizza JS/TS/Vue/Svelte con `scip-typescript` e classifica i membri non risolti con `getTypeChecker()` | `scip-typescript-0.scip`, `unbound.jsonl` |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa `tsconfig*.json`** (`phase="execute"`, dopo restore Node condiviso, 3 GB RAM):
  ```sh
  tsc --showConfig -p <filename>
  ```
- **Step 6 — Preparazione `@types/*` e generatori (`phase="prepare"`)**:
  ```sh
  npm install -g --prefix /daodan/state/tools/npm --ignore-scripts --no-audit --no-fund --loglevel=error @sourcegraph/scip-typescript@0.6.2
  python3 /daodan/state/scip-typescript/typescript_types.py /work <node_major> /daodan/state/types <roots...>
  npx --no -- svelte-kit sync    # solo se un tsconfig estende .svelte-kit/...
  ```
- **Step 6 — Indicizzazione SCIP e analisi `unbound` (`phase="execute"`)**:
  ```sh
  NODE_OPTIONS=--max-old-space-size=<heap> node .../scip-typescript index --cwd /work --output /daodan/out/index.scip --no-progress-bar
  NODE_OPTIONS=--max-old-space-size=<heap> node /daodan/state/scip-typescript/typescript_unbound.js /work .../scip-typescript > /daodan/out/unbound.jsonl
  ```

## File nel codice di Daodan

- [`daodan/core/premap/tsc.py`](../../daodan/core/premap/tsc.py) e [`container_runner.py`](../../daodan/core/container_runner.py): modello `tsc@6.0.3` (`TOOLS["tsc"]`, restore Node, 3 GB RAM).
- [`daodan/core/languages/typescript.py`](../../daodan/core/languages/typescript.py): lettore tree-sitter host in Step 2.
- [`daodan/core/indexers/typescript.py`](../../daodan/core/indexers/typescript.py), [`typescript_types.py`](../../daodan/core/indexers/typescript_types.py), [`typescript_unbound.js`](../../daodan/core/indexers/typescript_unbound.js), [`components.py`](../../daodan/core/indexers/components.py): indicizzazione `scip-typescript@0.6.2`, `@types/*` e bridge Volar/Svelte.
- [`daodan/core/premap/npm_start.py`](../../daodan/core/premap/npm_start.py): esclude `tsc`/`vue-tsc` dagli avvii (`NOT_STARTS`).

## Limiti, sicurezza e gap noti

1. **Dipende dal restore Node**: `tsc --showConfig` non esegue codice del progetto ma richiede `node_modules` ripristinati (3 GB RAM) per risolvere `extends`.
2. **Conflitti alias e file estesi mancanti**: alias contrastanti fra unità emettono `alias_ambiguous`; file estesi generati non presenti (`TS5083`) emettono `config_not_generated` (solo `.svelte-kit` è rigenerato automaticamente).
3. **TS 6 `types: []` e `.d.ts` fratelli**: Daodan inietta `/// <reference types="node" />` nel `tsconfig.json` sintetico di Step 6; file `.d.ts` accanto a `.ts`/`.tsx` sono saltati da TS e spiegati in `missing()`.
4. **Sicurezza**: ogni `npm install` usa `--ignore-scripts` nel container dietro proxy.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_tsc.py`](../../tests/test_codebase_map_premap_tsc.py), [`tests/test_codebase_map_indexers_ts_py.py`](../../tests/test_codebase_map_indexers_ts_py.py), [`tests/test_codebase_map_components.py`](../../tests/test_codebase_map_components.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `pmndrs/zustand` — `tsc --showConfig` (`6.0.3`) e `tsc --noEmit` riusciti alla radice.
