# TypeScript (`tsc` e `scip-typescript`)

Compilatore e type-checker ufficiale di TypeScript (`tsconfig*.json`): Daodan legge `tsconfig*.json` con tree-sitter JSON (commenti JSONC e `extends` array TS 5+), esegue `tsc --showConfig` nel container preferendo il `node_modules/.bin/tsc` del progetto per risolvere `extends`, `references`, alias `paths`, `builds` (`tsc -b`) e `command_files` (Step 4), e usa `scip-typescript` + `typescript_unbound.js` (Step 6) e il recorder con source map inline (Step 7).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo (Step 4, 6, 7)** |
| **Capacità** | Lettura ✅ (tree-sitter TS + tree-sitter JSON/JSONC su `tsconfig*.json`) · Modello container ✅ (`tsc --showConfig` via `node_modules/.bin/tsc` o fallback `6.0.3`) · Comandi box ✅ (`build` / `typecheck` / `compile` su `tsconfig*.json`) · Restore ✅ (via Node restore condiviso) · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ✅ (`builds` `tsc -b` + source map TS in `dynamic/javascript.py`) |
| **Sito ufficiale** | [typescriptlang.org](https://www.typescriptlang.org/) |
| **Versione fissata** | `node_modules/.bin/tsc` del progetto con fallback `typescript@6.0.3` in Step 4; `@sourcegraph/scip-typescript@0.6.2` + `@vue/language-core@3.3.14` in Step 6 |
| **File trigger** | `tsconfig*.json` (Step 4, filtrato da Step 3 `build-tools.json`: `"typescript": ["tsc"]`); `.ts`/`.tsx`/`.mts`/`.cts` (Step 2/6; `.ts` XML Qt esclusi da `ts.xml-document`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `typescript` e abilita `premap/tsc.py` | Instradamento Step 4 |
| **4 · `find_modules`** | Host (tree-sitter `json`) + Container (`premap/tsc.py`) | Esegue `tsc --showConfig` col `tsc` locale del progetto (fallback `6.0.3`) per risolvere `extends` (anche array TS 5+ e file in `node_modules`/generati), project `references` e alias `paths` senza compilare | `units[].config.{tsconfig,paths,references}`, `builds` (`npx --no tsc -b` su compositi), `command_files` (`build`/`typecheck`/`compile`) |
| **6 · `link_calls`** | Container (`indexers/typescript.py`) | Installa `@types/*` mancanti, esegue generatori (`.svelte-kit`), indicizza JS/TS/Vue/Svelte con `scip-typescript` e classifica i membri non risolti con `getTypeChecker()` | `scip-typescript-0.scip`, `unbound.jsonl` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `dynamic/runner.py`) | Compila progetti compositi con `tsc -b` quando richiesto dagli avvii e registra chiamate TS tramite source map inline e type-stripping Node | Archi runtime TS osservati + build compositi |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa `tsconfig*.json`** (`phase="execute"`, dopo restore Node condiviso, 3 GB RAM; wrapper `/daodan/state/tools/bin/tsc` preferisce `node_modules/.bin/tsc` risalendo fino a `/work`, fallback `typescript@6.0.3`):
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

- [`daodan/core/premap/tsc.py`](../../daodan/core/premap/tsc.py) e [`container_runner.py`](../../daodan/core/container_runner.py): modello `tsc` (`tsconfig_info` tree-sitter, `command_files`, `builds` `tsc -b`, `config.references`, `TSC_WRAPPER` in `TOOLS["tsc"]`).
- [`daodan/core/languages/typescript.py`](../../daodan/core/languages/typescript.py): lettore tree-sitter host in Step 2.
- [`daodan/core/indexers/typescript.py`](../../daodan/core/indexers/typescript.py), [`typescript_types.py`](../../daodan/core/indexers/typescript_types.py), [`typescript_unbound.js`](../../daodan/core/indexers/typescript_unbound.js), [`components.py`](../../daodan/core/indexers/components.py): indicizzazione `scip-typescript@0.6.2`, `@types/*`, `_extending` (riusa `tsc.tsconfig_info`) e bridge Volar/Svelte.
- [`daodan/core/premap/npm_start.py`](../../daodan/core/premap/npm_start.py): esclude `tsc`/`vue-tsc` dagli avvii (`NOT_STARTS`).

## Limiti, sicurezza e gap noti

1. **Dipende dal restore Node**: `tsc --showConfig` non esegue codice del progetto ma richiede `node_modules` ripristinati (3 GB RAM) per risolvere `extends` e preferire il `tsc` del progetto.
2. **Conflitti alias e file estesi mancanti**: alias contrastanti fra unità emettono `alias_ambiguous`; file estesi generati non presenti (`TS5083`) emettono `config_not_generated` (solo `.svelte-kit` è rigenerato automaticamente).
3. **TS 6 `types: []` e `.d.ts` fratelli**: Daodan inietta `/// <reference types="node" />` nel `tsconfig.json` sintetico di Step 6; file `.d.ts` accanto a `.ts`/`.tsx` sono saltati da TS e spiegati in `missing()`.
4. **Sicurezza**: ogni `npm install` usa `--ignore-scripts` nel container dietro proxy.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_tsc.py`](../../tests/test_codebase_map_premap_tsc.py), [`tests/test_codebase_map_indexers_ts_py.py`](../../tests/test_codebase_map_indexers_ts_py.py), [`tests/test_codebase_map_components.py`](../../tests/test_codebase_map_components.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prove reali ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python), [`lotto2-turbo-tsc-bun.json`](../../benchmarks/tool-coverage/results/lotto2-turbo-tsc-bun.json)):
  - `pmndrs/zustand` (`5d66d53b`): `tsc --showConfig` (`6.0.3`) e `tsc --noEmit` riusciti alla radice.
  - `PallabDev/Monorepo-Setup` (`42bba63e`): il wrapper `{T}/bin/tsc` seleziona il binario locale `node_modules/.bin/tsc` (`Version 7.0.2`, diverso dal fallback `6.0.3`) ed emette `command_files` con linee per tutti i 3 `tsconfig.json`.
