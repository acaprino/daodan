# Just

Command runner moderno basato su `justfile`: Daodan lo interroga nel container per elencare ricette, moduli e dipendenze da offrire ai box dei comandi.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — · Runtime/Test S7 — |
| **Sito ufficiale** | [just.systems](https://just.systems/) · [github.com/casey/just](https://github.com/casey/just) |
| **Versione fissata** | `1.59.0` (binario statico musl Linux x86-64 con SHA-256) |
| **File trigger** | `justfile`, `Justfile`, `.justfile` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Risolve ricette, `import`, sottomoduli `mod` (`modulo::ricetta`), parametri e dipendenze col dump JSON ufficiale | `command_files` (`just <ricetta>`) |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Fornisce le ricette come nodi citabili (con fallback statico tree-sitter se il container non gira) | Nodi `NODES` / `CALL:` e nomi in `runnable` |

## Comandi eseguiti da Daodan

- **Step 4 — Dump JSON per ogni Justfile** (offline, nella cartella del file, `.env` mascherati):
  ```sh
  just --justfile <nome> --dump --dump-format json
  ```
- **Invocazione emessa nei nodi**: `just <ricetta>` (oppure `just --justfile <nome> <ricetta>` se nella stessa cartella convivono più Justfile).
- **Fallback statico (host, senza container)**: `command_nodes._just` usa tree-sitter (`just`) per leggere ricette, parametri, dipendenze e variabili senza eseguire i backtick.

## File nel codice di Daodan

- [`daodan/core/premap/task_commands.py`](../../daodan/core/premap/task_commands.py): pin `JUST` `1.59.0`, decoder `_just` dell'albero moduli JSON e sorgente `just`.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_just` (tree-sitter) per ricette e numeri di riga.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["just"]` (estrae il binario in `/daodan/state/tools/bin/just`).
- [`daodan/core/boxes/module_commands.py`](../../daodan/core/boxes/module_commands.py), [`commands.py`](../../daodan/core/boxes/commands.py), [`runnable.py`](../../daodan/core/boxes/runnable.py): consumo dei nodi `just`.

## Limiti, sicurezza e gap noti

1. **Solo nel container**: Just può valutare espressioni backtick; gira solo nel container con `.env` mascherati (`blind=True`).
2. **Righe degli `import` appiattite**: il dump JSON di Just appiattisce gli `import` senza file/riga d'origine; Daodan ripiega sul lettore statico ed emette `command_origin_missing` + `partial: true` se la riga manca.
3. **Nessun indice o runner dedicato**: Just non genera unità di build, non fa restore e non ha observer in Step 6/7.

## Test e prove su Modal

- Test: [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prova reale ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container)): `casey/just` — il dump JSON trova `quine` e `just quine` compila e confronta l'output.
