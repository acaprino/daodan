# Bazel

Build system multi-linguaggio basato su grafo ermetico (`MODULE.bazel` / `WORKSPACE` / `BUILD.bazel`): Daodan interroga `bazel query` e `bazel mod graph` nel container in Step 4 per target, `package_graphs` Bzlmod, `command_files`, `starts`, `builds` e `tests`, estrae le azioni `CppCompile` con `bazel aquery` per `scip-clang` in Step 6 e osserva i test C/C++ offline sotto Valgrind Callgrind dopo `bazel fetch` nella fase di preparazione (Step 7).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo (Step 4, 6, 7 C/C++)** |
| **Capacità** | Lettura — · Modello container ✅ (`bazel query` + `bazel mod graph`) · Comandi box ✅ (`bazel run`/`build`/`test` con righe `BUILD`) · Restore ✅ (`bazel fetch` in `prepare` su `$HOME/.cache/bazel-root`) · Indice S6 ✅ (C/C++ `aquery` + `scip-clang`) · Runtime/Test S7 ✅ (offline `--compilation_mode=dbg --nofetch --run_under=valgrind` + famiglia `bazel` in `runner.py`) |
| **Sito ufficiale** | [bazel.build](https://bazel.build/) |
| **Versione fissata** | `9.3.1` (binario Linux x86-64 con SHA-256; `.bazelversion` esatto installabile via `mise`) + `scip-clang` `v0.4.1` + Valgrind `3.22.0` |
| **File trigger** | `MODULE.bazel`, `WORKSPACE`, `WORKSPACE.bazel`, `BUILD`, `BUILD.bazel`, `.bazelversion` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`prepare`) | Valuta Starlark e Bzlmod per elencare target libreria/binario/test con righe `BUILD`, dipendenze interne e grafo dei moduli esterni | `units` (`bazel-target`, `bazel-module`), `workspace`, `package_graphs` (`bazel`), `command_files`, `starts`, `builds`, `tests` (`runner="bazel test"`) |
| **6 · `link_calls`** | Container (`indexers/clang.py`) | Estrae le azioni `CppCompile` con `bazel aquery` (senza compilare) e le converte in `compile_commands.json` per `scip-clang` | `aquery.json` → `compile_commands.json` → `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/clang.py`, `dynamic/runner.py`) | Esegue `bazel fetch` in `prepare` (su `$HOME/.cache/bazel-root` con `USER=daodan`), poi esegue offline in `execute` `--compilation_mode=dbg --copt=-fdebug-prefix-map=... --nofetch --strategy=TestRunner=local --test_env=VALGRIND_LIB --run_under=valgrind` (e la famiglia `bazel` per `build`/`run`) | Siti di chiamata C/C++ osservati via Callgrind + build/avvio binari |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (`phase="prepare"`, `USER=daodan`, 3 GB RAM):
  ```sh
  bazel --max_idle_secs=5 query 'kind(".*_(library|binary|test) rule", //...)' --output=streamed_jsonproto --keep_going
  bazel --max_idle_secs=5 mod graph --output=json      # se presente MODULE.bazel
  ```
- **Step 6 — Estrazione azioni di compilazione C/C++** (`phase="prepare"`, poi `scip-clang` in `execute`):
  ```sh
  bazel --max_idle_secs=5 aquery 'mnemonic("CppCompile", //...)' --output=jsonproto --include_artifacts=false --keep_going
  bazel --max_idle_secs=5 info output_base
  ```
- **Step 7 — Fetch in `prepare` + Test offline sotto Callgrind in `execute` (`dynamic/clang.py`)**:
  ```sh
  # prepare (con rete proxy):
  USER=daodan bazel --output_user_root=/daodan/state/home/.cache/bazel-root --batch fetch <targets>
  # execute (offline):
  USER=daodan bazel --output_user_root=/daodan/state/home/.cache/bazel-root --batch test \
    --compilation_mode=dbg --copt=-fdebug-prefix-map=/proc/self/cwd=/work --copt=-fdebug-prefix-map=$execroot=/work \
    --nofetch --strategy=TestRunner=local --test_env=VALGRIND_LIB --run_under="valgrind --tool=callgrind ..." <targets>
  ```

## File nel codice di Daodan

- [`daodan/core/premap/bazel.py`](../../daodan/core/premap/bazel.py): pin `9.3.1`, sorgente `model` con `package_graphs`, `command_files` (righe da `location`), `starts`, `builds`, `tests`.
- [`daodan/core/preparation/bazel.py`](../../daodan/core/preparation/bazel.py) (`NEED`, `ENV`, `ROOT`, il `fetch`) e [`container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["bazel"]` (3 GB RAM, `USER=daodan`, host BCR/GitHub).
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): `BUILDS["bazel-target"] = "bazel"`, `bazel aquery` → `compile_commands.json` → `scip-clang`.
- [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py) e [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): separazione `fetch`/`--nofetch`, `-fdebug-prefix-map`, `--test_env=VALGRIND_LIB`, Callgrind e famiglia `bazel`.

## Limiti, sicurezza e gap noti

1. **Approvazione egress richiesta**: oltre ai registry canonici (`bcr.bazel.build`, `mirror.bazel.build`), Bazel usa host GitHub (`github.com`, ecc.), quindi `egress.preflight` chiede approvazione utente prima di avviare.
2. **Ambito linguistico Step 6/7**: `aquery` e Callgrind coprono i target C/C++ (`cc_*` o sorgenti C/C++); target di altri linguaggi (Java, Go, Python) restano nei nodi comando e nel grafo Step 4.
3. **Caricamenti parziali**: codice uscita `3` con `--keep_going` conserva i target validi ed emette `model_partial`.
4. **Identità cache Bazel**: `USER=daodan` e `--output_user_root=/daodan/state/home/.cache/bazel-root` garantiscono che `prepare` e `execute` (entrambi sotto `NOBODY`) condividano la stessa cache senza errori `Permission denied`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_bazel.py`](../../tests/test_codebase_map_premap_bazel.py), [`tests/test_codebase_map_dynamic_clang.py`](../../tests/test_codebase_map_dynamic_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prove reali ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione), [`lotto3-compiled.json`](../../benchmarks/tool-coverage/results/lotto3-compiled.json)): `google/googletest` (`063de7e9`) — `bazel mod graph` emette **27 nodi Bzlmod** (`abseil-cpp`, ecc.) e `44` test; Step 7 fa `fetch` in `prepare` e osserva `//googletest/test:gtest_unittest` offline sotto Callgrind registrando **3.207 siti di chiamata C++** (`exit 0`).
