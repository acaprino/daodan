# Zig

Compilatore e build system programmabile (`build.zig` + `build.zig.zon`): Daodan interroga `zig build --list-steps` nel container per scoprire i target dichiarati dal progetto e portarli nei box dei comandi.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura ⚠️ (`build.zig.zon`) · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — · Runtime/Test S7 — |
| **Sito ufficiale** | [ziglang.org](https://ziglang.org/) |
| **Versione fissata** | `0.16.0` (archivio Linux x86-64 con SHA-256; versioni dichiarate installabili via `mise`) |
| **File trigger** | `build.zig` (modello container), `build.zig.zon` (lettura statica `build_units`); sempre attivo, non filtrato da Step 3 |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`) + Container (`zig`) | `build.zig` è codice eseguibile: solo `zig build --list-steps` può elencare gli step di primo livello senza compilare il progetto | `units` (`zig-package`), `command_files` (`zig build <step>`) |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Fornisce gli step `zig build <step>` con descrizione e cartella proprietaria come nodi citabili | Nodi `NODES` / `CALL:` e nomi in `runnable` |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (offline, `NO_COLOR=1 ZIG_GLOBAL_CACHE_DIR=/daodan/state/zig-cache`, 4 GB RAM):
  ```sh
  zig version
  zig build --list-steps      # in ogni cartella che contiene build.zig
  ```
- **Invocazione emessa nei nodi**: `zig build <step_name>` (non crea `zig-out` né `.zig-cache` nel progetto).
- **Step 6 / Step 7**: nessun indicizzatore SCIP (`.zig` non è nei linguaggi dello snapshot → gap `no_analyzer`), nessun observer o `dynamic/runner` family.

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_zig`): lettura statica di `build.zig.zon` (`zig-package`, `.name`, dipendenze `.path`).
- [`daodan/core/premap/zig.py`](../../daodan/core/premap/zig.py): sorgente `model` (`COMMAND_NODES = True`), esegue `zig build --list-steps` e valida la tabella di uscita.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): pin `ZIG_VERSION = "0.16.0"`, `NEEDS["zig"]`, `TOOLS["zig"]`.
- [`daodan/core/boxes/module_commands.py`](../../daodan/core/boxes/module_commands.py), [`commands.py`](../../daodan/core/boxes/commands.py), [`runnable.py`](../../daodan/core/boxes/runnable.py): consumo dei nodi `zig`.

## Limiti, sicurezza e gap noti

1. **Solo nel container**: `zig build --list-steps` compila ed esegue il runner di `build.zig` (`EXECUTES["zig-package"]`).
2. **Solo provenienza a livello di file**: `--list-steps` non dà numeri di riga (`line: None`) né dipendenze fra step; nomi più larghi della colonna fissa (`28` caratteri) sono saltati con `model_partial`.
3. **Dipendenze `.zig.zon` remote**: se `build.zig.zon` scarica archivi da GitHub non approvati, `zig build --list-steps` fallisce offline (`model_failed`, es. `zls` in Corsa 7).
4. **Seccomp e `io_uring`**: eseguendo test reali sotto il profilo seccomp standard di Docker, i test `io_uring` falliscono con `PermissionDenied` (osservato su `libxev`).

## Test e prove su Modal

- Test: [`tests/test_zig_build_steps.py`](../../tests/test_zig_build_steps.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container) · [README.md §Prova Zig](../../benchmarks/tool-coverage/README.md#prova-zig)): `mitchellh/libxev` (elenca `test`, 37/37 test epoll passati; 35 falliti per `io_uring`) e `ziglibs/ini` in `tools/ini` (elenca `example` e `test`, 16/16 passati).
