# Bazel

Build system multi-linguaggio basato su grafo ermetico (`MODULE.bazel` / `WORKSPACE` / `BUILD.bazel`): Daodan interroga `bazel query` e `bazel mod graph` nel container in Step 4 per i target e `bazel aquery` in Step 6 per estrarre le azioni di compilazione C/C++ verso `scip-clang`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Modello + Indice (Step 6 C/C++)** |
| **Capacità** | Lettura — · Modello container ✅ · Comandi box — · Restore ⚠️ (fetch Bzlmod/repo rules) · Indice S6 ✅ (C/C++) · Runtime/Test S7 — (`runner_not_observed`) |
| **Sito ufficiale** | [bazel.build](https://bazel.build/) |
| **Versione fissata** | `9.3.1` (binario Linux x86-64 con SHA-256; `.bazelversion` esatto installabile via `mise` in Step 6) |
| **File trigger** | `MODULE.bazel`, `WORKSPACE`, `WORKSPACE.bazel`, `BUILD`, `BUILD.bazel`, `.bazelversion` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`prepare`) | Valuta Starlark e regole Bzlmod/repository per elencare target libreria/binario/test, sorgenti, define e dipendenze | `units` (`bazel-target`, `bazel-module`), `workspace` (`tool: "bazel"`) |
| **6 · `link_calls`** | Container (`indexers/clang.py`) | Estrae le azioni `CppCompile` con `bazel aquery` (senza compilare) e le converte in `compile_commands.json` per `scip-clang` | `aquery.json` → `compile_commands.json` → `index.scip` |
| **7 · `run_and_observe`** | Container (`dynamic/clang.py`) | Non osserva test Bazel: emette esplicitamente la lacuna `runner_not_observed` | Gap `runner_not_observed` |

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

## File nel codice di Daodan

- [`daodan/core/premap/bazel.py`](../../daodan/core/premap/bazel.py): pin `9.3.1`, sorgente `model` (`bazel query` + `bazel mod graph`).
- [`daodan/core/premap/renovate.py`](../../daodan/core/premap/renovate.py): estrae `.bazelversion` (`bazelisk`) nei toolchain.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["bazel"]` (3 GB RAM, `USER=daodan`, lista host BCR/GitHub).
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): `BUILDS["bazel-target"] = "bazel"`, `bazel aquery` → `compile_commands.json` → `scip-clang`.
- [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py): segnala `runner_not_observed`.

## Limiti, sicurezza e gap noti

1. **Approvazione egress richiesta**: oltre ai registry canonici (`bcr.bazel.build`, `mirror.bazel.build`), `TOOLS["bazel"]` dichiara host GitHub (`github.com`, ecc.), quindi `egress.preflight` chiede approvazione utente prima di avviare.
2. **Solo C/C++ in Step 6 e nessun Step 7**: `aquery` estrae solo `CppCompile`; nessun `command_files` né osservatore test.
3. **Caricamenti parziali**: codice uscita `3` con `--keep_going` conserva i target validi ed emette `model_partial`.
4. **Identità cache Bazel**: `USER=daodan` serve perché Bazel fallisce su UID numerico `65532`; `fetch` e `test` devono condividere la stessa identità utente nel container per non incorrere in `Permission denied` sulla cache `_bazel_daodan`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_bazel.py`](../../tests/test_codebase_map_premap_bazel.py), [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `google/googletest` — `query` + `mod graph` risolvono `//googletest/test:gtest_unittest` e `bazel --batch fetch` + `test` passano `1/1`.
