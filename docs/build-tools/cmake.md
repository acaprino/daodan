# CMake (e Ninja)

Meta-build system standard per C e C++ (`CMakeLists.txt` + `CMakePresets.json`), affiancato in Daodan dal generatore **Ninja** (`1.13.2`): Daodan usa la CMake File API per modellare i target (Step 4), genera `compile_commands.json` per `scip-clang` (Step 6) e osserva i test CTest sotto Callgrind (Step 7).

> **Nota su Ninja**: Ninja (`1.13.2`, wheel PyPI con SHA-256) non ha una scheda autonoma perché Daodan non legge `build.ninja` da solo, ma lo include sempre nei container di CMake e Meson (`/daodan/state/tools/bin/ninja`) come backend di compilazione veloce.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Modello + Indice + Test osservati (Step 7 parziale)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box — · Restore ✅ (via vcpkg/Conan) · Indice S6 ✅ · Runtime/Test S7 ⚠️ (CTest osservati, nessun app runner) |
| **Sito ufficiale** | [cmake.org](https://cmake.org/) · [ninja-build.org](https://ninja-build.org/) |
| **Versione fissata** | Premap CMake `4.4.5` + Ninja `1.13.2`; Step 6/7 CMake `3.28.3` (aggiornato via `mise` se `cmake_minimum_required` è maggiore) + `scip-clang` `v0.4.1` + Valgrind `3.22.0` |
| **File trigger** | `CMakeLists.txt`, `CMakePresets.json`, `*.cmake` (+ eventuali `vcpkg.json` / `conanfile.*` accanto; sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`) + Container (`cmake`) | Interroga la File API (`codemodel-v2`) su radici, preset e profili Conan per ottenere target, sorgenti, include, define e standard C/C++ | `units` (`cmake-target`), `toolchains` (`cmake`, `c`, `c++`) |
| **6 · `link_calls`** | Container (`indexers/clang.py`) | Genera `compile_commands.json` con `CMAKE_EXPORT_COMPILE_COMMANDS=ON` (e fallback da stage Dockerfile) per indicizzare C/C++ con `scip-clang` | `compile_commands.json` → `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/clang.py`) | Compila in `Debug` con `-DBUILD_TESTING=ON` ed esegue `ctest` sotto Callgrind per osservare chiamate C/C++ reali | `calls.json` → archi runtime (`dynamic-callgrind-clang`) |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa File API** (offline, con eventuale `-C /daodan/state/prep/<key>/init.cmake` di vcpkg/Conan e `--preset`):
  ```sh
  cmake [-C "$i"] -S . -B "$b" [--preset "$p"]    # con query .cmake/api/v1/query/codemodel-v2
  ```
- **Step 6 — Generazione compilation database + SCIP**:
  ```sh
  cmake [-C "$i"] -S /work/<root> -B <build> \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    -DCMAKE_PROJECT_TOP_LEVEL_INCLUDES=/tmp/daodan-clang/provider.cmake \
    -DDAODAN_FETCH_LOG=<log>
  scip-clang --compdb-path=<given> --package-map-path=<packages> --jobs=<cpus> --show-compiler-diagnostics
  ```
- **Step 7 — Build Debug e test osservati sotto Callgrind**:
  ```sh
  cmake [-C "$i"] -S . -B /daodan/state/build/<key> -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON \
    && cmake --build /daodan/state/build/<key> -j "$(nproc)" \
    && cd /daodan/state/build/<key> && valgrind -q --tool=callgrind ... ctest --output-on-failure --timeout 1800
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_cmake`) e [`daodan/core/premap/cmake.py`](../../daodan/core/premap/cmake.py): lettura statica e modello File API (`codemodel-v2`), preset, vcpkg/Conan.
- [`daodan/core/premap/meson.py`](../../daodan/core/premap/meson.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): pin Ninja `1.13.2` e `TOOLS["cmake"]`.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): `compile_commands.json`, dependency provider `FetchContent` e `scip-clang`.
- [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py) e [`callgrind.py`](../../daodan/core/dynamic/callgrind.py): osservatore CTest sotto Callgrind (`dynamic-callgrind-clang`).

## Limiti, sicurezza e gap noti

1. **Solo nel container**: `cmake` esegue script del progetto (`EXECUTES["cmake-target"]`).
2. **`FetchContent` bloccato di default**: in Step 6 gira con `-DFETCHCONTENT_FULLY_DISCONNECTED=ON`, registra gli URL richiesti e riprova solo dopo approvazione egress dell'utente; `file(DOWNLOAD)`, `ExternalProject` e URL git SCP (`git@`) non sono intercettati.
3. **`scip-clang v0.4.1`**: solo x86-64 Linux e senza nomi simboli `extern "C"` (`EXTERN_C` resta non risolto).
4. **Step 7 solo CTest**: nessun `command_files` e nessun avvio app in `dynamic/runner.py`; i test wrappati da shell/interpreti vengono saltati da Callgrind.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_cmake.py`](../../tests/test_codebase_map_premap_cmake.py), [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py), [`tests/test_codebase_map_dynamic_clang.py`](../../tests/test_codebase_map_dynamic_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `xiph/ogg` — File API, configure/build con generatore Ninja ed eseguibili `test_bitwise` e `test_framing` passati.
