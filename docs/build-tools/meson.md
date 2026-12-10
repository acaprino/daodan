# Meson

Build system moderno per C/C++ (`meson.build`) basato su Ninja: Daodan esegue `meson setup` e `meson introspect --targets --projectinfo --tests` offline nel container per scoprire target, `command_files`, `starts`, `builds` e `tests` (Step 4), genera `compile_commands.json` per `scip-clang` (Step 6) e compila in Debug osservando i test sotto Valgrind Callgrind e avviando gli eseguibili (Step 7).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo (Step 4, 6, 7)** |
| **Capacità** | Lettura — · Modello container ✅ (`meson introspect --targets --projectinfo --tests`) · Comandi box ✅ (`meson compile` + `meson test`) · Restore — (wrap sempre offline) · Indice S6 ✅ (`scip-clang`) · Runtime/Test S7 ✅ (Debug + `meson test --wrapper=valgrind` Callgrind + famiglia `meson` in `runner.py`) |
| **Sito ufficiale** | [mesonbuild.com](https://mesonbuild.com/) |
| **Versione fissata** | Meson `1.12.1` + Ninja `1.13.2` (wheel PyPI con SHA-256) + `scip-clang` `v0.4.1` + Valgrind `3.22.0` |
| **File trigger** | `meson.build`, `meson.options` + cross-file `[host_machine]` (`*.txt`, `*.ini`, `*.cross`, `*.cfg`; sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Configura il progetto offline (`--wrap-mode nodownload`) e legge `meson introspect` (host e cross-file) per target, test, sorgenti e dipendenze | `units` (`meson-target`), `command_files`, `starts`, `builds`, `tests` (`runner="meson test"`) |
| **6 · `link_calls`** | Container (`indexers/clang.py`) | Esegue `meson setup` con Ninja per produrre `compile_commands.json` e indicizzare C/C++ con `scip-clang` | `compile_commands.json` → `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/clang.py`, `dynamic/runner.py`) | Configura `--buildtype=debug --wrap-mode nodownload`, compila con `meson compile` ed esegue `meson test --no-rebuild --timeout-multiplier=0 --wrapper=valgrind` (e avvia eseguibili tramite la famiglia `meson`) | Siti di chiamata C/C++ osservati via Callgrind + build/avvio eseguibili |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa (configurazione host, fallback statico, cross-file)** (offline, `phase="execute"`):
  ```sh
  b=$(mktemp -d) && meson setup --wrap-mode nodownload "$b" >&2 && meson introspect "$b" --targets --projectinfo --tests
  meson introspect meson.build --targets --projectinfo --tests            # fallback se setup fallisce (model_partial)
  b=$(mktemp -d) && meson setup --wrap-mode nodownload --cross-file "$1" "$b" >&2 && meson introspect "$b" --targets --projectinfo --tests
  ```
- **Step 6 — Generazione `compile_commands.json` per `scip-clang`**:
  ```sh
  PYTHONPATH=/tmp/daodan-clang/meson NINJA=/tmp/daodan-clang/ninja \
    python3 -m mesonbuild.mesonmain setup --wrap-mode nodownload <build>
  ```
- **Step 7 — Osservazione test sotto Callgrind (`dynamic/clang.py`)**:
  ```sh
  meson setup --buildtype=debug --wrap-mode nodownload <build> \
    && meson compile -C <build> -j "$(nproc)" \
    && meson test -C <build> --no-rebuild --timeout-multiplier=0 --wrapper="valgrind --tool=callgrind ..."
  ```

## File nel codice di Daodan

- [`daodan/core/premap/meson.py`](../../daodan/core/premap/meson.py): pin Meson `1.12.1` + Ninja `1.13.2`, sorgente `model` con `--tests`, `command_files`, `starts`, `builds`, `tests`.
- [`daodan/core/preparation/meson.py`](../../daodan/core/preparation/meson.py) (`NEED`, il `meson setup`) e [`container_runner.py`](../../daodan/core/container_runner.py) (`TOOLS["meson"]`).
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): `BUILDS["meson-target"] = "meson"` + `scip-clang`.
- [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py), [`callgrind_sites.py`](../../daodan/core/dynamic/callgrind_sites.py) e [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): osservazione Callgrind (`meson test`), normalizzazione path out-of-tree `..` in `_inside` e famiglia `meson`.

## Limiti, sicurezza e gap noti

1. **Wrap sempre offline**: `--wrap-mode nodownload` non scarica mai dipendenze esterne; se mancano, Step 4 ripiega su `meson introspect meson.build` con gap `model_partial`.
2. **Solo nel container e nessun lettore statico**: `meson.build` è codice (`EXECUTES["meson-target"]`).
3. **Cross-compilatori**: solo `arm-none-eabi-*` è installabile automaticamente (`preparation.COMPILERS`); altri cross-compiler emettono `model_failed`.
4. **Target non C/C++**: un `meson-target` senza sorgenti C/C++ resta `runner_not_observed` nell'osservatore C/C++.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_meson.py`](../../tests/test_codebase_map_premap_meson.py), [`tests/test_codebase_map_dynamic_clang.py`](../../tests/test_codebase_map_dynamic_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prove reali ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione), [`lotto3-compiled.json`](../../benchmarks/tool-coverage/results/lotto3-compiled.json)): `xiph/opus` (`82ac57d9`, con `package_version` dall'archivio ufficiale) — `meson introspect --tests` scopre **14 test e 30 nodi comando**; Step 7 osserva `test_unit_laplace` sotto Callgrind con **27 siti di chiamata C registrati** (`exit 0`).
