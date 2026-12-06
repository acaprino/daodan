# GNU Make

Build tool classico basato su regole target/dipendenze in `Makefile`: Daodan lo usa nel container per estrarre target di build e comandi invocabili e per catturare i comandi di compilazione C/C++ con Bear.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Modello + Indice (Step 6)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 ✅ (C/C++) · Runtime/Test S7 — |
| **Sito ufficiale** | [gnu.org/software/make](https://www.gnu.org/software/make/) |
| **Versione fissata** | `4.3` (preinstallata nell'immagine base `buildpack-deps:noble`); Bear `3.1.3-1build4` in Step 6 |
| **File trigger** | `GNUmakefile`, `makefile`, `Makefile`, oppure `Makefile.in` + `configure` non-Autotools (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Risolve variabili, include, `$(shell ...)` e target reali con il database interno di Make | `units` (`make-target`), `command_files` (`make <target>`) |
| **6 · `link_calls`** | Container (`execute`) | Genera `compile_commands.json` per C/C++ (`make-target` e `autotools-project`) tramite Bear | `compile_commands.json` → `index.scip` (`scip-clang`) |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Fornisce i target `make <target>` come nodi citabili (con fallback statico tree-sitter se il container non gira) | Nodi `NODES` / `CALL:` per scegliere avvii e test |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa standard** (`LC_ALL=C`, offline, `.env` mascherati):
  ```sh
  make -pnk --no-print-directory
  ```
- **Step 4 — `Makefile.in` + `configure` non-Autotools**:
  ```sh
  { if [ -x ./configure ]; then ./configure; else sh ./configure; fi ; } > /tmp/daodan-configure.log 2>&1 || { tail -n 20 /tmp/daodan-configure.log >&2; exit 3; }; exec make -pnk --no-print-directory
  ```
- **Step 6 — Indicizzazione C/C++** (`make-target`, eventuale retry con `--append` se Bear perde la compilazione):
  ```sh
  bear --output <out> -- make -B -k -j<jobs> <targets...>
  bear --append --output <out> -- make -k -j<jobs> <targets...>
  ```
- **Fallback statico (host, senza container)**: `command_nodes._make` usa tree-sitter (`make`) per leggere target, prerequisiti, ricette e variabili senza eseguire nulla.

## File nel codice di Daodan

- [`daodan/core/premap/make.py`](../../daodan/core/premap/make.py): sorgente `model` (`make -pnk`), parser del database interno ed emissione di `units` e `command_files`.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_make` (tree-sitter) per ricette e numeri di riga.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): build sotto Bear `3.1.3` per `make-target` e `autotools-project`.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): specifica `TOOLS["make"]` (usa Make dell'immagine base).
- [`daodan/core/premap/python_tests.py`](../../daodan/core/premap/python_tests.py) e [`compose.py`](../../daodan/core/premap/compose.py): ispezione statica dei Makefile per `python -m unittest` e chiamate `docker compose` (`compose_not_read`).

## Limiti, sicurezza e gap noti

1. **Solo nel container**: `make -pnk` valuta comunque `$(shell ...)` e `!=`, quindi non gira mai sull'host.
2. **Dialetti non GNU**: `Makefile.win`, `*.mak`, `*.mms` e `descrip.mms` restano gap `not_executed`.
3. **Target generati**: i `Makefile` creati da `./configure` emettono `command_origin_missing` perché le righe non esistono nello snapshot.
4. **Nessun test observer in Step 7**: `dynamic/clang.py` osserva solo progetti CMake/CTest; i target Make restano disponibili ai box comandi.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_make.py`](../../tests/test_codebase_map_premap_make.py), [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prova reale ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container)): `antirez/kilo` — `make -pnk` trova `kilo` e `make kilo` compila l'eseguibile.
