# Just

Command runner moderno basato su `justfile`: Daodan lo interroga nel container per elencare ricette, moduli e dipendenze da offrire ai box dei comandi, ed esegue nel passo 7 le ricette che i box scelgono.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Task runner completo (modello, fallback statico, box, esecuzione in Step 7)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [just.systems](https://just.systems/) · [github.com/casey/just](https://github.com/casey/just) |
| **Versione fissata** | `1.59.0` (binario statico musl Linux x86-64 con SHA-256) |
| **File trigger** | `justfile`, `Justfile`, `.justfile` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Risolve ricette, `import`, sottomoduli `mod` (`modulo::ricetta`), parametri e dipendenze col dump JSON ufficiale | `command_files` (`just <ricetta>`) |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Fornisce le ricette come nodi citabili (con fallback statico tree-sitter se il container non gira) | Nodi `NODES` / `CALL:` e nomi in `runnable` |
| **7 · `run_and_observe`** | Container (famiglia `just` di `dynamic/runner.py`) | Esegue le ricette di build e avvio scelte, con Just al pin di `preparation.NEEDS` | App avviata sulla porta |

## Comandi eseguiti da Daodan

- **Step 4 — Dump JSON per ogni Justfile** (offline, nella cartella del file, `.env` mascherati):
  ```sh
  just --justfile <nome> --dump --dump-format json
  ```
- **Step 7 — Build e avvio** (famiglia `just`): `just <ricetta>`, Just estratto in `/daodan/state/tools/bin` in preparazione.
- **Invocazione emessa nei nodi**: `just <ricetta>` (oppure `just --justfile <nome> <ricetta>` se nella stessa cartella convivono più Justfile).
- **Fallback statico (host, senza container)**: `command_nodes._just` usa tree-sitter (`just`) per leggere ricette, parametri, dipendenze e variabili senza eseguire i backtick.

## File nel codice di Daodan

- [`daodan/core/premap/task_commands.py`](../../daodan/core/premap/task_commands.py): decoder `_just` dell'albero moduli JSON, sorgente `just` e `_declaring` (cerca in ampiezza fra gli `import` il file che dichiara una ricetta appiattita).
- [`daodan/core/preparation/`](../../daodan/core/preparation/): pin `JUST` `1.59.0` e `NEEDS["just"]`, condivisi da pre-map e passo 7.
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): famiglia `just` (`TASK_RUNNERS`).
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_just` (tree-sitter) per ricette e numeri di riga, `just_imports` per i file che un justfile importa.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["just"]` (estrae il binario in `/daodan/state/tools/bin/just`).
- [`daodan/core/delegated_tasks/module_commands.py`](../../daodan/core/delegated_tasks/module_commands.py), [`commands.py`](../../daodan/core/delegated_tasks/commands.py), [`runnable.py`](../../daodan/core/delegated_tasks/runnable.py): consumo dei nodi `just`.

## Limiti, sicurezza e gap noti

1. **Solo nel container**: Just può valutare espressioni backtick; gira solo nel container con `.env` mascherati (`blind=True`).
2. **Ricette importate**: il dump JSON di Just appiattisce gli `import` senza file/riga d'origine; Daodan cerca la ricetta nei file importati (in ampiezza, anche `../`) e la cita dove è dichiarata. Restano `command_origin_missing` + `partial: true` le ricette di un file in una cartella nascosta che lo snapshot non legge (es. `.just/`) e quelle di un file che la grammatica tree-sitter di Just (di `tree-sitter-language-pack` 1.13.5) non legge: un attributo sopra un'assegnazione (`[private]` su una variabile) ne interrompe la lettura.
3. **Nessun indice né restore**: Just non genera unità di build e non ripristina dipendenze; nel passo 7 esegue solo le ricette scelte dai box.

## Test e prove su Modal

- Test: [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container)): `casey/just` — il dump JSON trova `quine` e `just quine` compila e confronta l'output; `pivoshenko/catppuccin-startpage` — il passo 7 esegue `just run-dev-server` nella famiglia `just` e la porta 8000 risponde; `thechangelog/pipely` — `fly.io/cdn-2025-12-06/justfile` importa `../../just/fly.just`: le sue 16 ricette sono citate lì (`deploy` a `just/fly.just:5`); le 2 di `flyctl.just` e `op.just`, che usano `[private]` su variabili, restano `command_origin_missing` (lacuna della grammatica). [Risultato](../../benchmarks/tool-coverage/results/task-runners.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-gDVXyRJ3yACQIioNW2r8rS)
