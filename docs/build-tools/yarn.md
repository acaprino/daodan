# Yarn

Package manager JavaScript/TypeScript in entrambe le generazioni (**Classic v1** e **Berry v2+** con `.yarnrc.yml`): Daodan verifica `yarn.lock` nel container con `@yarnpkg/parsers`, gestisce il restore via Corepack (con proxy e gestione PnP) e supporta `scip-typescript`, test osservati e avvio di app.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ (`@yarnpkg/parsers` + `.yarnrc.yml`) · Modello container ⚠️ (via `npm query` + lock check) · Comandi box ✅ (`yarn run`) · Restore ✅ (Classic & Berry) · Indice S6 ✅ (`scip-typescript`) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [yarnpkg.com](https://yarnpkg.com/) |
| **Versione fissata** | CLI gestita via Corepack (`corepack@>=0.31.0 <=0.36.0`) su Node `24.22.3`; parser lockfile `@yarnpkg/parsers@3.1.0` |
| **File trigger** | `yarn.lock` (letto da disco/copia, escluso dallo snapshot), `.yarnrc.yml`, `package.json` (`packageManager: "yarn@..."`); filtrato da Step 3 `build-tools.json` |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `yarn` e instrada Step 4 (`build-tools.json`) | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`npm_*`) + Container (`renovate`, `node_prepare`) | Legge registry da `yarn.lock`/`.yarnrc.yml`, valida `yarn.lock` con `@yarnpkg/parsers@3.1.0` (anti-escape `file:`/`link:`/`portal:`), legge cataloghi Yarn ed emette nodi `yarn run` | `packages` (cataloghi), `registries`, `command_files`/`starts`/`builds` (`runner="yarn"`), eventuali `local_dependency_refused` |
| **5 · `find_entry_points` / 6 · `link_calls`** | Container (`node_preparation`, `indexers/typescript.py`) | Ripristina Classic/Berry via Corepack; su Berry PnP forza `YARN_NODE_LINKER=node-modules` (`build_edited`) così `scip-typescript` risolve i tipi | `node_modules` + `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/javascript.py`, `runner.py`) | Ripristina i pacchetti, abilita lo shim Corepack `yarn` ed esegue build/avvii `yarn run ...` (test eseguiti via `npm run "$3"`) | Archi runtime, porte/UI osservate |

## Comandi eseguiti da Daodan

- **Step 4 — Controllo `yarn.lock` nel container (`premap/renovate.py`)**:
  ```sh
  node /tmp/daodan-yarn-locks.cjs ".../node_modules/@yarnpkg/parsers" <yarn.lock...>
  ```
- **Restore & rebuild (`RESTORES["yarn"]`, con `YARN_HTTPS_PROXY=$HTTPS_PROXY` e Corepack)**:
  ```sh
  # Locked:
  if [ -f .yarnrc.yml ]; then
    corepack yarn install --immutable --mode=skip-build
  else
    corepack yarn install --frozen-lockfile --ignore-scripts
  fi
  # Rebuild (timeout 600s; su Classic v1 ripiega su npm rebuild):
  if [ -f .yarnrc.yml ]; then corepack yarn rebuild; else npm rebuild; fi
  # Su progetti Berry PnP (in typescript.py): prefissa export YARN_NODE_LINKER=node-modules;
  ```
- **Step 7 — Shim Corepack e avvii app**:
  ```sh
  corepack enable --install-directory /daodan/state/tools/bin yarn && ( cd /work/<root> && yarn --version )
  yarn run build | yarn run dev | yarn run start | yarn exec electron . | yarn run tauri dev --no-watch
  ```

## File nel codice di Daodan

- [`daodan/core/premap/renovate.py`](../../daodan/core/premap/renovate.py): `YARN_PARSERS = "3.1.0"`, controllo anti-escape su `yarn.lock`, cataloghi `.yarnrc.yml` e CI `yarn`.
- [`daodan/core/premap/npm_lock.py`](../../daodan/core/premap/npm_lock.py), [`npm_start.py`](../../daodan/core/premap/npm_start.py), [`npm_tests.py`](../../daodan/core/premap/npm_tests.py), [`npm.py`](../../daodan/core/premap/npm.py): registry, `runner="yarn"` e nodi `yarn run`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `RESTORES["yarn"]`, `YARN_PROXY` (Yarn 2+ ignora `HTTPS_PROXY`), `refusals`.
- [`daodan/core/indexers/typescript.py`](../../daodan/core/indexers/typescript.py) e [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): override PnP `YARN_NODE_LINKER=node-modules` e shim Corepack.

## Limiti, sicurezza e gap noti

1. **Yarn 2+ PnP**: `typescript.node_modules()` forza `YARN_NODE_LINKER=node-modules` (gap `build_edited`) perché TypeScript e `npx --no ng` non leggono `.pnp.cjs`; poiché anche `dynamic/javascript.py` e `dynamic/runner.py` usano `typescript._prepared`, l'override si applica anche lì.
2. **Classic v1**: non possiede `yarn rebuild` e ripiega su `npm rebuild`.
3. **Egress e sicurezza**: richiede `repo.yarnpkg.com` per Corepack Berry; sempre `--mode=skip-build` / `--ignore-scripts` nel restore; `.lock` non entra nello snapshot (letto da disco/copia); `file:`/`link:`/`portal:` fuori confine bloccano il restore.
4. **Test runner**: `dynamic/javascript.py` lancia lo script di test con `npm run "$3"`, non `yarn run`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_local_deps.py`](../../tests/test_codebase_map_local_deps.py), [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_indexers_ts_py.py`](../../tests/test_codebase_map_indexers_ts_py.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `yarnpkg/example-yarn-package` — Yarn `1.22.22` ripristina dal lockfile e passa Jest.
