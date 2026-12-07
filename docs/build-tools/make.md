# GNU Make

Build tool classico basato su regole target/dipendenze in `Makefile`: Daodan lo usa nel container per estrarre target di build e comandi invocabili, per catturare i comandi di compilazione C/C++ con Bear e, nel passo 7, per eseguire i target scelti e i test delle cartelle C/C++ sotto Callgrind.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Task runner completo (modello, fallback statico, box, esecuzione in Step 7)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 ✅ (C/C++) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [gnu.org/software/make](https://www.gnu.org/software/make/) |
| **Versione fissata** | `4.3` (preinstallata nell'immagine base `buildpack-deps:noble`); Bear `3.1.3-1build4` in Step 6 |
| **File trigger** | `GNUmakefile`, `makefile`, `Makefile`, oppure `Makefile.in` + `configure` non-Autotools (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Risolve variabili, include, `$(shell ...)` e target reali con il database interno di Make | `units` (`make-target`), `command_files` (`make <target>`) |
| **6 · `link_calls`** | Container (`execute`) | Genera `compile_commands.json` per C/C++ (`make-target` e `autotools-project`) tramite Bear | `compile_commands.json` → `index.scip` (`scip-clang`) |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Fornisce i target `make <target>` come nodi citabili (con fallback statico tree-sitter se il container non gira) | Nodi `NODES` / `CALL:` per scegliere avvii e test |
| **7 · `run_and_observe`** | Container (famiglia `make` di `dynamic/runner.py`; `dynamic/clang.py`) | Costruisce e avvia i target che i box scelgono; nelle cartelle `make-target` con sorgenti C/C++ esegue `check` (o `test`) sotto Callgrind | App avviata sulla porta; siti di chiamata dei test |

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
- **Step 7 — Build e avvio** (famiglia `make`, `make` dell'immagine; il `configure` del progetto in preparazione quando la cartella ha `Makefile.in` e `configure` senza `configure.ac`, `premap.make.own_configure`):
  ```sh
  make <obiettivo-di-build> && make <obiettivo-di-avvio>
  ```
- **Step 7 — Test sotto Callgrind** (`dynamic/clang.py`, `CFLAGS=-g CXXFLAGS=-g`; `make` trovato prima in `/tmp/daodan-make`, così un `$(MAKE)` ricorsivo resta tracciato; un `configure` o un `all` che fallisce è `tests_not_started`):
  ```sh
  ./configure ; make all ; valgrind --tool=callgrind --trace-children=yes --trace-children-skip=/usr/*,<strumenti>/* make check
  ```
- **Fallback statico (host, senza container)**: `command_nodes._make` usa tree-sitter (`make`) per leggere target, prerequisiti, ricette e variabili senza eseguire nulla.

## File nel codice di Daodan

- [`daodan/core/premap/make.py`](../../daodan/core/premap/make.py): sorgente `model` (`make -pnk`), parser del database interno ed emissione di `units` e `command_files`.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_make` (tree-sitter) per ricette e numeri di riga.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): build sotto Bear `3.1.3` per `make-target` e `autotools-project`.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): specifica `TOOLS["make"]` (usa Make dell'immagine base).
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py) (famiglia `make`, `configure` in preparazione) e [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py) (`make check` sotto Callgrind).
- [`daodan/core/premap/python_tests.py`](../../daodan/core/premap/python_tests.py) e [`compose.py`](../../daodan/core/premap/compose.py): ispezione statica dei Makefile per `python -m unittest` e chiamate `docker compose` (`compose_not_read`).

## Limiti, sicurezza e gap noti

1. **Solo nel container**: `make -pnk` valuta comunque `$(shell ...)` e `!=`, quindi non gira mai sull'host.
2. **Dialetti non GNU**: `Makefile.win`, `*.mak`, `*.mms` e `descrip.mms` restano gap `not_executed`.
3. **Target generati**: un `Makefile` scritto da un `configure` del progetto (non Autotools) è citato nel suo `Makefile.in`, per nome o, se una variabile calcola il nome (`$(STATICLIB)`), alla regola che sta alla stessa riga; un obiettivo che il `configure` aggiunge senza riga nel template resta `command_origin_missing`.
4. **Callgrind non traccia i programmi di sistema**: le ricette che girano programmi sotto `/usr` (compilatori, interpreti) non danno siti; una corsa che esce con 0 senza siti nella sua cartella è la lacuna `not_observed`. Una cartella Make con un proprio `CMakeLists.txt` dentro un progetto CMake di primo livello è osservata dal suo `ctest`; una senza è di Make.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_make.py`](../../tests/test_codebase_map_premap_make.py), [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container)): `antirez/kilo` — `make -pnk` trova `kilo` e `make kilo` compila l'eseguibile; `cesanta/mongoose` (`tutorials/http/http-restful-server`) — il passo 7 costruisce con `make example`, avvia con `make all` e la porta 8000 risponde; `madler/zlib` v1.3.1 — `check` citato in `Makefile.in:80`, nessun `command_origin_missing`, `./configure` poi `make check` sotto Callgrind esce con 0 e dà 309 siti di chiamata. [Risultato](../../benchmarks/tool-coverage/results/task-runners.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-gDVXyRJ3yACQIioNW2r8rS)
