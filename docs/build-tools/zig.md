# Zig

Compilatore e build system programmabile (`build.zig` + `build.zig.zon`): Daodan interroga `zig build --list-steps` nel container in fase `prepare` per scoprire target, facet `builds`/`starts`/`tests` e comandi citabili nei box, ed esegue target Zig offline in Step 7 tramite `dynamic/runner.py`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Lettura + Modello + Comandi box + Restore (prepare) + Step 7 (runner offline); manca l'indice Step 6** |
| **Capacità** | Lettura ⚠️ (`build.zig.zon`) · Modello container ✅ (`phase="prepare"`) · Comandi box ✅ · Restore ✅ (fetch `.zig.zon` in `prepare`) · Indice S6 — (`.zig` fuori dallo snapshot) · Runtime/Test S7 ✅ (famiglia `zig` offline in `dynamic/runner.py`) |
| **Sito ufficiale** | [ziglang.org](https://ziglang.org/) |
| **Versione fissata** | `0.16.0` (archivio Linux x86-64 con SHA-256; versioni dichiarate installabili via `mise`) |
| **File trigger** | `build.zig` (modello container), `build.zig.zon` (lettura statica `build_units`); sempre attivo, non filtrato da Step 3 |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`) + Container (`zig`, `phase="prepare"`) | `build.zig` è codice eseguibile: solo `zig build --list-steps` elenca gli step di primo livello (e scarica eventuali dipendenze `.zig.zon` nella fase `prepare`) | `units` (`zig-package`), `command_files` (`zig build <step>`), `builds` (`zig build`), `starts` (`zig build run` se dichiarato), `tests` (`zig build test` se dichiarato) |
| **6 · `link_calls`** | — | `.zig` non è tra i linguaggi con indicizzatore SCIP nello snapshot | Gap `no_analyzer` |
| **7 · `run_and_observe`** | Container (`dynamic/runner.py`) + Host (box) | I box espongono `zig build <step>`; la famiglia `zig` di `runner.py` prepara la cache in `prepare` (se `build.zig.zon` è presente) ed esegue lo step offline in `execute` con `ZIG_ENV` | Nodi `NODES` / `CALL:` in `runnable`; esecuzione offline di build/avvio/step |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (`phase="prepare"`, `NO_COLOR=1 ZIG_GLOBAL_CACHE_DIR=/daodan/state/zig-cache`, 4 GB RAM):
  ```sh
  zig version
  zig build --list-steps      # in ogni cartella che contiene build.zig
  ```
- **Step 7 — Runner** (`dynamic/runner.py` con `preparation/zig.py`, `ENV`):
  ```sh
  # prepare (se build.zig.zon è presente): zig build --list-steps
  # execute (offline): zig build <step_name>
  ```
- **Step 6**: nessun indicizzatore SCIP (`.zig` fuori dallo snapshot → gap `no_analyzer`).

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_zig`): lettura statica di `build.zig.zon` (`zig-package`, `.name`, dipendenze `.path`).
- [`daodan/core/premap/zig.py`](../../daodan/core/premap/zig.py): sorgente `model` (`COMMAND_NODES = True`, `MODEL_FACETS`), esegue `zig build --list-steps` in `prepare`, valida la tabella di uscita ed emette `builds`/`starts`/`tests`.
- [`daodan/core/preparation/zig.py`](../../daodan/core/preparation/zig.py) (pin `VERSION = "0.16.0"`, `NEED`, `ENV`, il restore di `build.zig.zon`) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py) (`TOOLS["zig"]`).
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): chiede a `preparation/zig.py` il restore in `prepare` e l'ambiente dell'esecuzione offline in `execute`.
- [`daodan/core/delegated_tasks/module_commands.py`](../../daodan/core/delegated_tasks/module_commands.py), [`commands.py`](../../daodan/core/delegated_tasks/commands.py), [`runnable.py`](../../daodan/core/delegated_tasks/runnable.py): consumo dei nodi `zig`.

## Limiti, sicurezza e gap noti

1. **Nessun indice Step 6 (limite esterno)**: `.zig` non dispone di un indicizzatore SCIP integrato (gap `no_analyzer`).
2. **Solo nel container**: `zig build --list-steps` compila ed esegue il runner di `build.zig` (`EXECUTES["zig-package"]`).
3. **Solo provenienza a livello di file**: `--list-steps` non dà numeri di riga (`line: None`) né dipendenze fra step; nomi più larghi della colonna fissa (`28` caratteri) sono saltati con `model_partial`.
4. **Dipendenze `.zig.zon` remote**: `phase="prepare"` apre il proxy, ma host esterni non canonici (es. GitHub in `zls`) richiedono comunque approvazione egress.
5. **Seccomp e `io_uring`**: eseguendo test reali sotto il profilo seccomp standard di Docker, i test `io_uring` falliscono con `PermissionDenied` (osservato su `libxev`).

## Test e prove su Modal

- Test: [`tests/test_zig_build_steps.py`](../../tests/test_zig_build_steps.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container) · [`lotto4-jvm-systems.json`](../../benchmarks/tool-coverage/results/lotto4-jvm-systems.json) · [README.md §Prova Zig](../../benchmarks/tool-coverage/README.md#prova-zig)): `ziglibs/ini` — `premap.zig` emette `builds=1, tests=1` e `dynamic/runner.py` (`family="zig"`) esegue `zig build example` offline (`rc=0`), oltre ai 16/16 test di `ini` e ai 37/37 test epoll di `mitchellh/libxev` (35 falliti per `io_uring`).
