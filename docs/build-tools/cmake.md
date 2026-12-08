# CMake (e Ninja)

Meta-build system standard per C e C++ (`CMakeLists.txt` + `CMakePresets.json`), affiancato in Daodan dal generatore **Ninja** (`1.13.2`): Daodan usa la CMake File API per modellare i target (Step 4), genera `compile_commands.json` per `scip-clang` (Step 6) e osserva i test CTest sotto Callgrind (Step 7).

> **Nota su Ninja**: Ninja (`1.13.2`, wheel PyPI con SHA-256) non ha una scheda autonoma perché Daodan non legge `build.ninja` da solo, ma lo include sempre nei container di CMake e Meson (`/daodan/state/tools/bin/ninja`) come backend di compilazione veloce.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Modello + Comandi + Indice + Test osservati + Avvio eseguibili** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ (target `EXECUTABLE` e test CTest) · Restore ✅ (via vcpkg/Conan) · Indice S6 ✅ · Runtime/Test S7 ✅ (CTest osservati, eseguibili avviati) |
| **Sito ufficiale** | [cmake.org](https://cmake.org/) · [ninja-build.org](https://ninja-build.org/) |
| **Versione fissata** | Premap CMake `4.4.5` + Ninja `1.13.2`; Step 6/7 CMake `3.28.3` (aggiornato via `mise` se `cmake_minimum_required` è maggiore) + `scip-clang` `v0.4.1` + Valgrind `3.22.0` |
| **File trigger** | `CMakeLists.txt`, `CMakePresets.json`, `*.cmake` (+ eventuali `vcpkg.json` / `conanfile.*` accanto; sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`) + Container (`cmake`) | Interroga la File API (`codemodel-v2`, `cache-v2`) su radici, preset e profili Conan per ottenere target, sorgenti, include, define e standard C/C++; `ctest --show-only=json-v1` elenca i test che il configure del progetto registra | `units` (`cmake-target`), `toolchains` (`cmake`, `c`, `c++`), `command_files` (un nodo per target `EXECUTABLE` e per test CTest, alla riga di `add_executable`/`add_test`), `starts` e `builds` degli eseguibili, `tests` (`ctest` con `count`) |
| **6 · `link_calls`** | Container (`indexers/clang.py`) | Genera `compile_commands.json` con `CMAKE_EXPORT_COMPILE_COMMANDS=ON` (e fallback da stage Dockerfile) per indicizzare C/C++ con `scip-clang` | `compile_commands.json` → `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/clang.py`, `dynamic/runner.py`) | Compila in `Debug` con `-DBUILD_TESTING=ON` ed esegue `ctest` sotto Callgrind per osservare chiamate C/C++ reali (salta una radice dove CTest registra zero test); avvia un eseguibile del progetto: configure in preparazione, `cmake --build`, poi l'artefatto | `calls.json` → archi runtime (`dynamic-callgrind-clang`); esito dell'avvio |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa File API** (offline, con eventuale `-C /daodan/state/prep/<key>/init.cmake` di vcpkg/Conan e `--preset`):
  ```sh
  cmake [-C "$i"] -S . -B "$b" [--preset "$p"]    # con query .cmake/api/v1/query/codemodel-v2 e cache-v2
  ctest --test-dir "$b" --show-only=json-v1        # i test registrati, con la riga di add_test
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
- **Step 7 — Avvio di un eseguibile** (`runner` `cmake`, CMake `3.28.3` di `preparation.CMAKE`):
  ```sh
  cmake -S . -B /daodan/state/build/cmake-<key> -DCMAKE_BUILD_TYPE=Debug   # in preparazione, registri aperti
  cmake --build /daodan/state/build/cmake-<key>                            # in esecuzione
  /daodan/state/build/cmake-<key>/<artefatto>
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_cmake`) e [`daodan/core/premap/cmake.py`](../../daodan/core/premap/cmake.py): lettura statica e modello File API (`codemodel-v2`), preset, vcpkg/Conan.
- [`daodan/core/premap/meson.py`](../../daodan/core/premap/meson.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): pin Ninja `1.13.2` e `TOOLS["cmake"]`.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): `compile_commands.json`, dependency provider `FetchContent` e `scip-clang`.
- [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py) e [`callgrind.py`](../../daodan/core/dynamic/callgrind.py): osservatore CTest sotto Callgrind (`dynamic-callgrind-clang`).
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py) (famiglia `cmake`) e [`daodan/core/preparation.py`](../../daodan/core/preparation.py) (`CMAKE`, `NEEDS["cmake"]`): avvio degli eseguibili.

## Limiti, sicurezza e gap noti

1. **Solo nel container**: `cmake` esegue script del progetto (`EXECUTES["cmake-target"]`).
2. **`FetchContent` bloccato di default**: in Step 6 gira con `-DFETCHCONTENT_FULLY_DISCONNECTED=ON`, registra gli URL richiesti e riprova solo dopo approvazione egress dell'utente; `file(DOWNLOAD)`, `ExternalProject` e URL git SCP (`git@`) non sono intercettati.
3. **`scip-clang v0.4.1`**: solo x86-64 Linux e senza nomi simboli `extern "C"` (`EXTERN_C` resta non risolto).
4. **Test wrappati**: i test che CTest avvia tramite shell o interpreti vengono saltati da Callgrind.
5. **Programma di un test**: dopo il solo configure CTest elenca i test ma non il loro programma (`command` manca finché l'eseguibile non esiste), quindi ogni target `EXECUTABLE` è anche un avvio possibile, test compresi. Su zlib Daodan ha scelto `example`, un programma di test; la scelta tra gli avvii resta alla lista dei comandi.
6. **Avvio senza porta**: un programma che finisce subito risulta `app_not_started` con «exited with code 0»: è la prova che è stato costruito e avviato, non un servizio pronto.
7. **Conteggio con le opzioni di default**: il conteggio dei test viene dal configure del progetto così com'è (niente `-DBUILD_TESTING=ON`); dove è zero il passo 7 non lancia CTest e il gap `no_tests` nomina le opzioni `BOOL` lasciate a OFF (`cache-v2`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_cmake.py`](../../tests/test_codebase_map_premap_cmake.py), [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py), [`tests/test_codebase_map_dynamic_clang.py`](../../tests/test_codebase_map_dynamic_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `xiph/ogg` — File API, configure/build con generatore Ninja ed eseguibili `test_bitwise` e `test_framing` passati.
- Prova reale degli eseguibili: `madler/zlib` v1.3.1 — CTest elenca 2 test (`example`, `example64`), sei nodi di comando e quattro avvii; il passo 7 configura in preparazione, costruisce e avvia `example`, che esce con codice 0. [cmake-executables.json](../../benchmarks/tool-coverage/results/cmake-executables.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-7d1XqWSVi2urZnJa7fGWeo)
