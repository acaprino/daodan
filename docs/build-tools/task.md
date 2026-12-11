# Task (go-task)

Task runner YAML (`Taskfile.yml`) scritto in Go: Daodan lo esegue nel container per risolvere namespace `includes:`, variabili dinamiche e righe esatte dei task nei box comandi, ed esegue nel passo 7 i task che i box scelgono.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Task runner completo (modello, fallback statico, box, esecuzione in Step 7)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [taskfile.dev](https://taskfile.dev/) · [github.com/go-task/task](https://github.com/go-task/task) |
| **Versione fissata** | `3.55.0` (archivio Linux amd64 con SHA-256) |
| **File trigger** | I nomi che Task legge, nel suo ordine: `Taskfile.yml`, `taskfile.yml`, `Taskfile.yaml`, `taskfile.yaml`, `Taskfile.dist.yml`, `taskfile.dist.yml`, `Taskfile.dist.yaml`, `taskfile.dist.yaml` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Risolve `includes:` qualificati (es. `sleepit:run`), variabili e file/riga esatti tramite la CLI ufficiale | `command_files` (`task <nome>`) |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Espone i task come nodi citabili (con fallback statico PyYAML se il container non gira) | Nodi `NODES` / `CALL:` e nomi in `runnable` |
| **7 · `run_and_observe`** | Container (famiglia `task` di `dynamic/runner.py`) | Esegue i task di build e avvio scelti, con Task al pin di `preparation.NEEDS` | App avviata sulla porta |

## Comandi eseguiti da Daodan

- **Step 4 — Elenco JSON per ogni Taskfile** (offline, nella cartella del file, `.env` mascherati):
  ```sh
  task --taskfile <nome> --list-all --json
  ```
- **Step 7 — Build e avvio** (famiglia `task`): `task <nome>`, Task estratto in `/daodan/state/tools/bin` in preparazione.
- **Invocazione emessa nei nodi**: `task <nome>` (oppure `task --taskfile <nome> <nome>` se nella stessa cartella ci sono sia `Taskfile.yml` sia `Taskfile.yaml`).
- **Fallback statico (host, senza container)**: `command_nodes._taskfile` (PyYAML `yaml.compose` con guardia anti-cicli sugli alias) legge `tasks`, `cmds`, `deps`, `dir` e marca le variabili `{{...}}`.

## File nel codice di Daodan

- [`daodan/core/premap/task_commands.py`](../../daodan/core/premap/task_commands.py): decoder `_task` e sorgente `task`.
- [`daodan/core/preparation/`](../../daodan/core/preparation/): pin `TASK` `3.55.0` e `NEEDS["task"]`, condivisi da pre-map e passo 7.
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): famiglia `task` (`TASK_RUNNERS`).
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_taskfile` (fornisce anche `cmds`/`deps` che il JSON di Task non espone).
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["task"]` (estrae `task` in `/daodan/state/tools/bin/task`).
- [`daodan/core/delegated_tasks/module_commands.py`](../../daodan/core/delegated_tasks/module_commands.py), [`commands.py`](../../daodan/core/delegated_tasks/commands.py), [`runnable.py`](../../daodan/core/delegated_tasks/runnable.py): consumo dei nodi `task`.

## Limiti, sicurezza e gap noti

1. **Solo nel container**: le variabili `sh:` in un Taskfile possono eseguire shell; gira solo nel container con `.env` mascherati (`blind=True`).
2. **Più Taskfile nella stessa cartella**: ognuno è elencato con `--taskfile <nome>`; Task, senza opzione, legge solo il primo nel suo ordine.
3. **Repository enormi**: con centinaia di Taskfile lo script supera 8.192 byte e passa dallo staging verificato SHA-256 (`SCRIPT_VERIFY`, es. `go-task/task` con 207 Taskfile).
4. **Nessun indice né restore**: non genera unità di build e non ripristina dipendenze; nel passo 7 esegue solo i task scelti dai box.

## Test e prove su Modal

- Test: [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container)): `go-task/task` (risolve `sleepit:run` fra 207 Taskfile ed esegue `sleepit version`) e `CircleCI-Public/chunk-cli` (`task build` compila `dist/chunk`); `RemyVim/ink-if-story-template` — il passo 7 esegue `task serve` nella famiglia `task` e la porta 8000 risponde; `koaning/arxiv-frontpage` — un `taskfile.yml` minuscolo, `index` citato a `taskfile.yml:4`. [Risultato](../../benchmarks/tool-coverage/results/task-runners.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-gDVXyRJ3yACQIioNW2r8rS)
