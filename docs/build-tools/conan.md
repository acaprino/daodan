# Conan

Package manager C/C++ basato su ricette e profili (`conanfile.txt` / `conanfile.py` / `conan.lock`): Daodan ne legge i requisiti, ripristina i pacchetti nel container accanto a `CMakeLists.txt`, registra il grafo che Conan risolve e riusa `conan_toolchain.cmake` / `init.cmake` in Step 4, Step 6 e Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Package manager C/C++ completo (manifest, `packages`/`package_graphs`, restore isolato per Steps 4, 6, 7 con Debug in Step 7)** |
| **Capacità** | Lettura ✅ (Renovate, profili `profiles/`) · Modello container ✅ (`conan graph info`) · Comandi box — · Restore ✅ (solo CMake) · Indice S6 ✅ (via CMake) · Runtime/Test S7 ✅ (Debug, avvio e CTest) |
| **Sito ufficiale** | [conan.io](https://conan.io/) · [github.com/conan-io/conan](https://github.com/conan-io/conan) |
| **Versione fissata** | `2.34.0` (installata da PyPI nel container tramite `uv` `0.11.28`) |
| **File trigger** | `conanfile.txt`, `conanfile.py` (+ opzionali `conan.lock` e profili `[settings]` in `profiles/`); il restore accanto a un `CMakeLists.txt` principale |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** (lettura) | Container (Renovate, manager `conan`) | Legge i `requires` di `conanfile.txt` / `conanfile.py` | `packages` (ecosistema `conan`) |
| **4 · `find_modules`** (restore) | Container (`prepare` di `premap/cmake.py`) | Ripristina dipendenze (default e per ogni profilo in `profiles/`) prima di `cmake` File API, poi chiede a Conan il grafo alle stesse impostazioni (`conan.lock` compreso) | `conan_toolchain.cmake` + `init.cmake`; `package_graphs` (progetto → requisiti diretti, `context: build` per i tool); tag `config.conan_profiles` |
| **6 · `link_calls`** | Container (`prepare` di `indexers/clang.py`) | Ripristina il profilo di default prima di generare `compile_commands.json` per `scip-clang` | Dipendenze e header risolti per `scip-clang` |
| **7 · `run_and_observe`** | Container (`prepare` di `dynamic/clang.py` e `dynamic/runner.py`) | Ripristina il progetto Debug sulle dipendenze Release prima della configure Debug: dei test CTest sotto Callgrind e dell'avvio dei programmi CMake | Dipendenze pronte per `ctest` e per il programma avviato |

## Comandi eseguiti da Daodan

- **Setup strumento** (`preparation.py`, `NEEDS["conan"]`, `CONAN_HOME=/daodan/state/conan-home`):
  ```sh
  uv venv -q --python python3 /daodan/state/tools/conan \
    && uv pip install -q --python /daodan/state/tools/conan conan==2.34.0 \
    && ln -sf /daodan/state/tools/conan/bin/conan /daodan/state/tools/bin/conan
  ```
- **Restore di default (Steps 4, 6)** — rispetta `conan.lock` e non scrive preset nel progetto:
  ```sh
  conan profile detect --force >&2 \
    && conan install . $([ -f conan.lock ] && echo --lockfile=conan.lock) \
       --output-folder="/daodan/state/prep/$1/conan" --build=missing -s build_type=Release \
       -c tools.cmake.cmaketoolchain:user_presets="" >&2
  ```
- **Restore del passo 7** — lo stesso, con il progetto Debug (`&:`, il pattern di Conan per il consumatore): CMakeDeps scrive i file delle dipendenze per il Debug, sui loro binari Release, e `init.cmake` porta `CMAKE_BUILD_TYPE=Debug`:
  ```sh
  conan install . ... -s build_type=Release -s "&:build_type=Debug" ...
  ```
- **Grafo (Step 4, dopo il restore)** — la sua mancanza lascia il restore valido e dà `model_partial`:
  ```sh
  conan graph info . $([ -f conan.lock ] && echo --lockfile=conan.lock) -s build_type=Release --format=json
  ```
- **Restore per profilo di progetto (solo Step 4)**:
  ```sh
  conan profile show -pr:h "$2" -pr:b default --format=json
  conan install . [--lockfile=conan.lock] -pr:h "$2" -pr:b default \
    --output-folder="/daodan/state/prep/$1/conan" --build=missing \
    -c tools.cmake.cmaketoolchain:user_presets="" >&2
  ```

## File nel codice di Daodan

- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `NEEDS["conan"]` (`2.34.0`, `center2.conan.io`, `CONAN_HOME`) e `COMPILERS` per cross-compiler nei profili.
- [`daodan/core/premap/cmake.py`](../../daodan/core/premap/cmake.py): rileva `conanfile.*`, esegue `conan(consumer)`, `CONAN_PROFILE` e `GRAPHS["conan"]`, scrive `init.cmake`, legge il grafo (`_conan`) e tagga `config.conan_profiles`.
- [`daodan/core/premap/renovate.py`](../../daodan/core/premap/renovate.py): il manager `conan` di Renovate dà i `packages` di ecosistema `conan`.
- [`daodan/core/source_files.py`](../../daodan/core/source_files.py) e [`daodan/formats/data/file-formats.json`](../../daodan/formats/data/file-formats.json): inventaria i file senza estensione dentro `profiles/`.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py): `restores(..., consumer)`, condiviso da Step 6 (Release), dall'observer `dynamic/clang.py` e dalle app CMake di `dynamic/runner.py` (Debug).

## Limiti, sicurezza e gap noti

1. **Restore solo accanto a CMake**: richiede `CMakeToolchain` (`conan_toolchain.cmake`) accanto a un `CMakeLists.txt`.
2. **Egress**: `center2.conan.io` è canonico (i binari ConanCenter passano senza approvazione), ma `--build=missing` che scarica sorgenti da host non canonici (es. GitHub) fallisce finché l'host non viene approvato; per questo le dipendenze restano Release anche nel passo 7.
3. **Profili solo in Step 4**: Step 6 e Step 7 eseguono solo il restore di default, non i profili in `profiles/`.
4. **Checkout pulito**: `-c tools.cmake.cmaketoolchain:user_presets=""` impedisce di scrivere `CMakeUserPresets.json` nel checkout; se convivono `vcpkg.json` e Conan senza preset esplicito, vince vcpkg con gap `choice`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_cmake.py`](../../tests/test_codebase_map_premap_cmake.py), [`tests/test_codebase_map_premap.py`](../../tests/test_codebase_map_premap.py), [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py), [`tests/test_codebase_map_dynamic_clang.py`](../../tests/test_codebase_map_dynamic_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prove reali ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `conan-io/examples2` (`simple_cmake_project`) — ripristina `zlib 1.3.1`, compila `compressor` e comprime 207 byte in 149 byte; `conan graph info` collega il progetto a `zlib 1.3.1`; il passo 7 ripristina il progetto Debug su zlib Release, configura Debug, compila e avvia `compressor`, che esce con 0. [Risultato](../../benchmarks/tool-coverage/results/cpp-packages.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-ndQZ0aW3gctIQ79WfWo2oF)
