# vcpkg

Package manager C/C++ di Microsoft (`vcpkg.json`): Daodan lo usa nella fase di preparazione dei container per ripristinare le librerie C/C++ dichiarate accanto a un `CMakeLists.txt` e generare un file `init.cmake` riutilizzato in Step 4, Step 6 e Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Restore C/C++ per CMake (Steps 4, 6, 7)** |
| **Capacità** | Lettura — · Modello container ⚠️ (via CMake) · Comandi box — · Restore ✅ (solo CMake) · Indice S6 ⚠️ (via CMake) · Runtime/Test S7 ⚠️ (via CMake/CTest) |
| **Sito ufficiale** | [vcpkg.io](https://vcpkg.io/) · [github.com/microsoft/vcpkg](https://github.com/microsoft/vcpkg) |
| **Versione fissata** | Binario `vcpkg-glibc` `2026-10-29` (SHA-256) + clone shallow del registro `microsoft/vcpkg` (baseline fissata dal `vcpkg.json` del progetto) |
| **File trigger** | `vcpkg.json` accanto a un `CMakeLists.txt` principale (attivato da `premap/cmake.py`, `indexers/clang.py`, `dynamic/clang.py`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`prepare` di `premap/cmake.py`) | Ripristina i pacchetti prima di `cmake` File API così `find_package()` risolve target e header | `/daodan/state/prep/<key>/vcpkg_installed` + `init.cmake` |
| **6 · `link_calls`** | Container (`prepare` di `indexers/clang.py`) | Riusa lo stesso ripristino prima di generare `compile_commands.json` per `scip-clang` | Header e dipendenze risolte per `scip-clang` |
| **7 · `run_and_observe`** | Container (`prepare` di `dynamic/clang.py`) | Ripristina le librerie prima della build Debug e dei test CTest sotto Callgrind | Dipendenze pronte per `ctest` |

## Comandi eseguiti da Daodan

- **Setup strumento** (`preparation.py`, `NEEDS["vcpkg"]`, `VCPKG_DISABLE_METRICS=1 VCPKG_BINARY_SOURCES=clear`):
  ```sh
  git clone -q --filter=blob:none https://github.com/microsoft/vcpkg /daodan/state/tools/vcpkg \
    && cp /daodan/state/in/vcpkg /daodan/state/tools/vcpkg/vcpkg \
    && chmod 755 /daodan/state/tools/vcpkg/vcpkg \
    && touch /daodan/state/tools/vcpkg/.vcpkg-root \
    && ln -sf /daodan/state/tools/vcpkg/vcpkg /daodan/state/tools/bin/vcpkg
  ```
- **Restore pacchetti (Steps 4, 6, 7)** — installa fuori dal checkout e genera `init.cmake` (`CMAKE_TOOLCHAIN_FILE=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake`, `VCPKG_MANIFEST_INSTALL=OFF`):
  ```sh
  vcpkg install --x-manifest-root=. --x-install-root="/daodan/state/prep/$1/vcpkg_installed" --triplet=x64-linux >&2
  ```

## File nel codice di Daodan

- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `NEEDS["vcpkg"]` (`2026-10-29`, variabili `VCPKG_ROOT`, `VCPKG_DISABLE_METRICS=1`, `VCPKG_BINARY_SOURCES=clear`).
- [`daodan/core/premap/cmake.py`](../../daodan/core/premap/cmake.py): rileva `vcpkg.json`, gestisce precedenza vcpkg vs Conan ed esegue lo script `VCPKG`.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py): richiamano `restores()` in Step 6 e Step 7 passando `-C init.cmake`.

## Limiti, sicurezza e gap noti

1. **Solo accanto a CMake**: progetti vcpkg usati con Meson o MSBuild senza `CMakeLists.txt` non vengono ripristinati; triplet fisso `x64-linux`.
2. **Approvazione egress necessaria**: `NEEDS["vcpkg"]` richiede host GitHub (non canonici) più eventuali host sorgente dei singoli port.
3. **Conflitto con Conan**: se convivono `vcpkg.json` e `conanfile.*`, vince chi è citato in `CMakePresets.json` (`CMAKE_TOOLCHAIN_FILE`), altrimenti vince vcpkg con gap `choice`.
4. **Checkout intatto**: installa in `/daodan/state/prep/<key>/vcpkg_installed` e imposta `VCPKG_MANIFEST_INSTALL=OFF` così i successivi `cmake` offline non ritentano la rete; un errore emette `restore_failed`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_cmake.py`](../../tests/test_codebase_map_premap_cmake.py), [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `MicrosoftDocs/vcpkg-docs` (`manifest-mode-cmake`) — ripristina `fmt`, `cxxopts`, `range-v3`, modella `fibo`, compila con Ninja e stampa `fib(10) = 55`.
