# vcpkg

Package manager C/C++ di Microsoft (`vcpkg.json`): Daodan legge il manifest, ripristina nel container le librerie dichiarate accanto a un `CMakeLists.txt`, ne registra il grafo installato e riusa lo stesso `init.cmake` in Step 4, Step 6 e Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Package manager C/C++ completo (manifest, `packages`/`package_graphs`, restore isolato per Steps 4, 6, 7 con Debug in Step 7)** |
| **Capacità** | Lettura ✅ · Modello container ✅ (grafo installato) · Comandi box — · Restore ✅ (solo CMake) · Indice S6 ✅ (via CMake) · Runtime/Test S7 ✅ (Debug, avvio e CTest) |
| **Sito ufficiale** | [vcpkg.io](https://vcpkg.io/) · [github.com/microsoft/vcpkg](https://github.com/microsoft/vcpkg) |
| **Versione fissata** | Binario `vcpkg-glibc` `2026-10-29` (SHA-256) + clone shallow del registro `microsoft/vcpkg` (baseline fissata dal `vcpkg.json` del progetto) |
| **File trigger** | `vcpkg.json` (lettura, ovunque); accanto a un `CMakeLists.txt` principale per il restore (`premap/cmake.py`, `indexers/clang.py`, `dynamic/clang.py`, `dynamic/runner.py`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** (lettura) | Host (`premap/vcpkg.py`) | Legge `vcpkg.json` come JSON: ogni dipendenza con la versione che il manifest scrive (`overrides`, poi `version>=`) | `packages` (ecosistema `vcpkg`) |
| **4 · `find_modules`** (restore) | Container (`prepare` di `premap/cmake.py`) | Ripristina i pacchetti prima di `cmake` File API così `find_package()` risolve target e header; poi stampa l'albero installato | `vcpkg_installed` + `init.cmake`; `package_graphs` (progetto → porte, porta → dipendenze) |
| **6 · `link_calls`** | Container (`prepare` di `indexers/clang.py`) | Riusa lo stesso ripristino prima di generare `compile_commands.json` per `scip-clang` | Header e dipendenze risolte per `scip-clang` |
| **7 · `run_and_observe`** | Container (`prepare` di `dynamic/clang.py` e `dynamic/runner.py`) | Ripristina le librerie prima della configure Debug: dei test CTest sotto Callgrind e dell'avvio dei programmi CMake | Dipendenze pronte per `ctest` e per il programma avviato |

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
- **Grafo installato (Step 4, dopo il restore)** — la sua mancanza lascia il restore valido e dà `model_partial`:
  ```sh
  vcpkg list --x-json --x-manifest-root=. --x-install-root=...
  vcpkg x-package-info --x-installed --x-json --x-manifest-root=. --x-install-root=... <porta:triplet>...
  ```

## File nel codice di Daodan

- [`daodan/core/premap/vcpkg.py`](../../daodan/core/premap/vcpkg.py): lettore di `vcpkg.json` (`packages`); Renovate non ha un manager vcpkg.
- [`daodan/core/premap/cmake.py`](../../daodan/core/premap/cmake.py): rileva `vcpkg.json`, gestisce precedenza vcpkg vs Conan, esegue `VCPKG` e `GRAPHS["vcpkg"]`, legge il grafo (`_vcpkg`).
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `NEEDS["vcpkg"]` (`2026-10-29`, `VCPKG_ROOT`, `VCPKG_DISABLE_METRICS=1`, `VCPKG_BINARY_SOURCES=clear`).
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py): `restores()`, condiviso da Step 6, dall'observer `dynamic/clang.py` e dalle app CMake di `dynamic/runner.py` (`-C init.cmake`).

## Limiti, sicurezza e gap noti

1. **Restore solo accanto a CMake**: triplet fisso `x64-linux`. Valutato il collegamento con Meson via pkg-config: vcpkg installa i `.pc` in `vcpkg_installed/<triplet>/lib/pkgconfig`, che Meson troverebbe con `PKG_CONFIG_PATH`; non entra finché un progetto Meson con `vcpkg.json` non è misurato su più progetti (regola «niente overfitting»). Un `vcpkg.json` senza CMake dà solo i `packages` del manifest.
2. **Approvazione egress necessaria**: `NEEDS["vcpkg"]` richiede host GitHub (non canonici) più eventuali host sorgente dei singoli port.
3. **Conflitto con Conan**: se convivono `vcpkg.json` e `conanfile.*`, vince chi è citato in `CMakePresets.json` (`CMAKE_TOOLCHAIN_FILE`), altrimenti vince vcpkg con gap `choice`.
4. **Checkout intatto**: installa in `/daodan/state/prep/<key>/vcpkg_installed` e imposta `VCPKG_MANIFEST_INSTALL=OFF` così i successivi `cmake` offline non ritentano la rete; un errore emette `restore_failed`.
5. **Versioni**: quelle del manifest sono ciò che il progetto scrive; quelle risolte dalla baseline stanno solo nel grafo installato.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_vcpkg.py`](../../tests/test_codebase_map_premap_vcpkg.py), [`tests/test_codebase_map_premap_cmake.py`](../../tests/test_codebase_map_premap_cmake.py), [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py), [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prove reali ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `MicrosoftDocs/vcpkg-docs` (`manifest-mode-cmake`) — ripristina `fmt`, `cxxopts`, `range-v3`, modella `fibo`, compila e stampa `fib(10) = 55`; il grafo installato collega il progetto a `cxxopts 3.3.1#1`, `fmt 12.2.1`, `range-v3 0.12.0#5` (5 pacchetti); il passo 7 ripristina, configura Debug, compila e avvia `fibo`, che esce con 0. [Risultato](../../benchmarks/tool-coverage/results/cpp-packages.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-ndQZ0aW3gctIQ79WfWo2oF)
