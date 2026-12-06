# Task (go-task)

Task runner YAML (`Taskfile.yml`) scritto in Go: Daodan lo esegue nel container per risolvere namespace `includes:`, variabili dinamiche e righe esatte dei task nei box comandi.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — · Runtime/Test S7 — |
| **Sito ufficiale** | [taskfile.dev](https://taskfile.dev/) · [github.com/go-task/task](https://github.com/go-task/task) |
| **Versione fissata** | `3.55.0` (archivio Linux amd64 con SHA-256) |
| **File trigger** | `Taskfile.yml`, `Taskfile.yaml` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Risolve `includes:` qualificati (es. `sleepit:run`), variabili e file/riga esatti tramite la CLI ufficiale | `command_files` (`task <nome>`) |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Espone i task come nodi citabili (con fallback statico PyYAML se il container non gira) | Nodi `NODES` / `CALL:` e nomi in `runnable` |

## Comandi eseguiti da Daodan

- **Step 4 — Elenco JSON per ogni Taskfile** (offline, nella cartella del file, `.env` mascherati):
  ```sh
  task --taskfile <nome> --list-all --json
  ```
- **Invocazione emessa nei nodi**: `task <nome>` (oppure `task --taskfile <nome> <nome>` se nella stessa cartella ci sono sia `Taskfile.yml` sia `Taskfile.yaml`).
- **Fallback statico (host, senza container)**: `command_nodes._taskfile` (PyYAML `yaml.compose` con guardia anti-cicli sugli alias) legge `tasks`, `cmds`, `deps`, `dir` e marca le variabili `{{...}}`.

## File nel codice di Daodan

- [`daodan/core/premap/task_commands.py`](../../daodan/core/premap/task_commands.py): pin `TASK` `3.55.0`, decoder `_task` e sorgente `task`.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_taskfile` (fornisce anche `cmds`/`deps` che il JSON di Task non espone).
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["task"]` (estrae `task` in `/daodan/state/tools/bin/task`).
- [`daodan/core/boxes/module_commands.py`](../../daodan/core/boxes/module_commands.py), [`commands.py`](../../daodan/core/boxes/commands.py), [`runnable.py`](../../daodan/core/boxes/runnable.py): consumo dei nodi `task`.

## Limiti, sicurezza e gap noti

1. **Solo nel container**: le variabili `sh:` in un Taskfile possono eseguire shell; gira solo nel container con `.env` mascherati (`blind=True`).
2. **Nomi file stretti**: attiva solo `Taskfile.yml` e `Taskfile.yaml` (non `taskfile.yml` minuscolo o `Taskfile.dist.yml`).
3. **Repository enormi**: con centinaia di Taskfile lo script supera 8.192 byte e passa dallo staging verificato SHA-256 (`SCRIPT_VERIFY`, es. `go-task/task` con 207 Taskfile).
4. **Nessun indice o runner dedicato**: non genera unità di build né ha observer in Step 6/7.

## Test e prove su Modal

- Test: [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container)): `go-task/task` (risolve `sleepit:run` fra 207 Taskfile ed esegue `sleepit version`) e `CircleCI-Public/chunk-cli` (`task build` compila `dist/chunk`).
