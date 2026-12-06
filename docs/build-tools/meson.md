# Meson

Build system moderno per C/C++ (`meson.build`) basato su Ninja: Daodan esegue `meson setup` e `meson introspect` offline nel container per scoprire i target (Step 4) e generare `compile_commands.json` per `scip-clang` (Step 6).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Modello + Indice (Step 6)** |
| **Capacità** | Lettura — · Modello container ✅ · Comandi box — · Restore — · Indice S6 ✅ · Runtime/Test S7 — (`runner_not_observed`) |
| **Sito ufficiale** | [mesonbuild.com](https://mesonbuild.com/) |
| **Versione fissata** | Meson `1.12.1` + Ninja `1.13.2` (wheel PyPI con SHA-256) + `scip-clang` `v0.4.1` |
| **File trigger** | `meson.build`, `meson.options` + cross-file `[host_machine]` (`*.txt`, `*.ini`, `*.cross`, `*.cfg`; sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Configura il progetto offline (`--wrap-mode nodownload`) e legge `meson introspect` (host e cross-file) per target, sorgenti e dipendenze | `units` (`meson-target`, sorgenti, include, `cross_files`) |
| **6 · `link_calls`** | Container (`indexers/clang.py`) | Esegue `meson setup` con Ninja per produrre `compile_commands.json` e indicizzare C/C++ con `scip-clang` | `compile_commands.json` → `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/clang.py`) | Non osserva test Meson: emette esplicitamente la lacuna `runner_not_observed` | Gap `runner_not_observed` |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa (configurazione host, fallback statico, cross-file)** (offline, `phase="execute"`):
  ```sh
  b=$(mktemp -d) && meson setup --wrap-mode nodownload "$b" >&2 && meson introspect "$b" --targets --projectinfo
  meson introspect meson.build --targets --projectinfo                  # fallback se setup fallisce (model_partial)
  b=$(mktemp -d) && meson setup --wrap-mode nodownload --cross-file "$1" "$b" >&2 && meson introspect "$b" --targets --projectinfo
  ```
- **Step 6 — Generazione `compile_commands.json` per `scip-clang`**:
  ```sh
  PYTHONPATH=/tmp/daodan-clang/meson NINJA=/tmp/daodan-clang/ninja \
    python3 -m mesonbuild.mesonmain setup --wrap-mode nodownload <build>
  ```

## File nel codice di Daodan

- [`daodan/core/premap/meson.py`](../../daodan/core/premap/meson.py): pin Meson `1.12.1` + Ninja `1.13.2`, sorgente `model` host + cross-file + fallback `introspect`.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["meson"]` (scompatta `meson.whl` e `ninja.whl` in `/daodan/state/tools/bin`).
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): `BUILDS["meson-target"] = "meson"` + `scip-clang`.
- [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py): segnala `runner_not_observed` per `meson-target`.

## Limiti, sicurezza e gap noti

1. **Wrap sempre offline**: `--wrap-mode nodownload` non scarica mai dipendenze esterne; se mancano, Step 4 ripiega su `meson introspect meson.build` con gap `model_partial` (dipendenze e rami condizionali ignoti).
2. **Solo nel container e nessun lettore statico**: `meson.build` è codice (`EXECUTES["meson-target"]`) e non ha un lettore in `build_units.py` senza container.
3. **Cross-compilatori**: solo `arm-none-eabi-*` è installabile automaticamente (`preparation.COMPILERS`); altri cross-compiler emettono `model_failed`.
4. **Nessuna osservazione Step 7**: `dynamic/clang.py` esegue test solo per CMake; nessun `command_files` emesso.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_meson.py`](../../tests/test_codebase_map_premap_meson.py), [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `xiph/opus` (con `package_version` dall'archivio ufficiale) — introspezione, `meson setup` con Ninja `1.13.2` e `test_opus_api` passati (`1/1 OK`).
