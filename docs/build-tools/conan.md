# Conan

Package manager C/C++ basato su ricette e profili (`conanfile.txt` / `conanfile.py` / `conan.lock`): Daodan lo usa nella fase `prepare` dei container accanto a `CMakeLists.txt` per ripristinare pacchetti e generare `conan_toolchain.cmake` / `init.cmake` per Step 4, Step 6 e Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Restore C/C++ per CMake (Steps 4, 6, 7)** |
| **Capacità** | Lettura ⚠️ (profili `profiles/`) · Modello container ⚠️ (via CMake) · Comandi box — · Restore ✅ (solo CMake) · Indice S6 ⚠️ (via CMake) · Runtime/Test S7 ⚠️ (via CMake/CTest) |
| **Sito ufficiale** | [conan.io](https://conan.io/) · [github.com/conan-io/conan](https://github.com/conan-io/conan) |
| **Versione fissata** | `2.34.0` (installata da PyPI nel container tramite `uv` `0.11.28`) |
| **File trigger** | `conanfile.txt`, `conanfile.py` (+ opzionali `conan.lock` e profili `[settings]` in `profiles/`) accanto a un `CMakeLists.txt` principale |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`prepare` di `premap/cmake.py`) | Ripristina dipendenze (default e per ogni profilo in `profiles/`) prima di `cmake` File API | `conan_toolchain.cmake` + `init.cmake`; tag `config.conan_profiles` sui target CMake |
| **6 · `link_calls`** | Container (`prepare` di `indexers/clang.py`) | Ripristina il profilo di default prima di generare `compile_commands.json` per `scip-clang` | Dipendenze e header risolti per `scip-clang` |
| **7 · `run_and_observe`** | Container (`prepare` di `dynamic/clang.py`) | Ripristina i pacchetti prima della build Debug e dei test CTest sotto Callgrind | Dipendenze pronte per `ctest` |

## Comandi eseguiti da Daodan

- **Setup strumento** (`preparation.py`, `NEEDS["conan"]`, `CONAN_HOME=/daodan/state/conan-home`):
  ```sh
  uv venv -q --python python3 /daodan/state/tools/conan \
    && uv pip install -q --python /daodan/state/tools/conan conan==2.34.0 \
    && ln -sf /daodan/state/tools/conan/bin/conan /daodan/state/tools/bin/conan
  ```
- **Restore di default (Steps 4, 6, 7)** — rispetta `conan.lock` e non scrive preset nel progetto:
  ```sh
  conan profile detect --force >&2 \
    && conan install . $([ -f conan.lock ] && echo --lockfile=conan.lock) \
       --output-folder="/daodan/state/prep/$1/conan" --build=missing -s build_type=Release \
       -c tools.cmake.cmaketoolchain:user_presets="" >&2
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
- [`daodan/core/premap/cmake.py`](../../daodan/core/premap/cmake.py): rileva `conanfile.*`, esegue `CONAN` e `CONAN_PROFILE`, scrive `init.cmake` e tagga `config.conan_profiles`.
- [`daodan/core/source_files.py`](../../daodan/core/source_files.py) e [`daodan/formats/data/file-formats.json`](../../daodan/formats/data/file-formats.json): inventaria i file senza estensione dentro `profiles/`.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py): riusano il restore di default `CONAN` in Step 6 e Step 7.

## Limiti, sicurezza e gap noti

1. **Solo accanto a CMake**: richiede `CMakeToolchain` (`conan_toolchain.cmake`) accanto a un `CMakeLists.txt`.
2. **Egress**: `center2.conan.io` è canonico (i binari ConanCenter passano senza approvazione), ma `--build=missing` che scarica sorgenti da host non canonici (es. GitHub) fallisce finché l'host non viene approvato.
3. **Profili solo in Step 4**: Step 6 e Step 7 eseguono solo il restore di default (`-s build_type=Release`), non i profili in `profiles/`.
4. **Checkout pulito**: `-c tools.cmake.cmaketoolchain:user_presets=""` impedisce di scrivere `CMakeUserPresets.json` nel checkout; se convivono `vcpkg.json` e Conan senza preset esplicito, vince vcpkg con gap `choice`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_cmake.py`](../../tests/test_codebase_map_premap_cmake.py), [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `conan-io/examples2` (`simple_cmake_project`) — ripristina `zlib 1.3.1`, compila `compressor` con Ninja e comprime 207 byte in 149 byte.
