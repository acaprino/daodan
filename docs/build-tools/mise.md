# Mise

Gestore di toolchain e task runner (`mise.toml`): Daodan lo usa **in due ruoli** — sia per elencare i task di progetto nei box comandi (Step 4), sia come installatore trasversale di versioni di runtime/compilatori (Node, Go, Java, Python, Rust, Zig, ecc.) nei container di tutta la pipeline.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Modello + Preparazione toolchain (Steps 4–7)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore ✅ (toolchain) · Indice S6 — · Runtime/Test S7 ⚠️ (via toolchain) |
| **Sito ufficiale** | [mise.jdx.dev](https://mise.jdx.dev/) · [github.com/jdx/mise](https://github.com/jdx/mise) |
| **Versione fissata** | `2026.11.8` (binario Linux x64 con SHA-256) |
| **File trigger** | Task: `mise.toml`, `.mise.toml` (sempre attivo). Toolchain: qualsiasi `toolchains` esatto in `premap.json` (anche letto da Renovate) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute` / `prepare`) | Elenca i task di `mise.toml` (`command_files`) e installa i toolchain dichiarati dal progetto per le sorgenti `model` | `command_files` (`mise run <task>`), binari in `/daodan/state/tools/bin` |
| **5 · `find_entry_points`** | Container (`prepare`) | Prepara la versione di Node richiesta dagli estrattori di route dei framework | Runtime Node isolato nel container |
| **6 · `link_calls`** | Container (`prepare`) | Installa le versioni dichiarate di CMake, Bazel, JDK (con vendor), .NET e Node per gli indicizzatori SCIP | Toolchain pronti per `scip-*` |
| **7 · `run_and_observe`** | Container (`prepare`) + Host (box) | Prepara i toolchain per runner e observer; i box espongono `mise run <task>` come nodi citabili | Ambiente coerente + nodi `NODES` / `CALL:` |

## Comandi eseguiti da Daodan

- **Step 4 — Elenco task** (offline, `.env` mascherati, `MISE_TRUSTED_CONFIG_PATHS=/work MISE_YES=1`):
  ```sh
  mise tasks ls --json --hidden
  ```
- **Preparazione toolchain (Steps 4–7, `phase="prepare"`, dietro proxy)**:
  ```sh
  MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/in/mise install <tool>@<version>
  MISE_DATA_DIR=/daodan/state/tools/mise MISE_YES=1 /daodan/state/in/mise bin-paths <tool>@<version>
  ```
  Ogni eseguibile viene wrappato in `/daodan/state/tools/bin/<name>` con `mise x <tool>@<version> -- <name> "$@"`.
- **Fallback statico (host)**: `command_nodes._mise` (`tomllib` + tree-sitter `toml`) legge `[tasks]` (`run`, `depends`, `dir`) dal singolo file.

## File nel codice di Daodan

- [`daodan/core/premap/task_commands.py`](../../daodan/core/premap/task_commands.py): sorgente `mise` (`mise tasks ls`) e decoder `_mise`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): pin `MISE` `2026.11.8`, `MISE_HOSTS`, `JDK_VENDORS` e `toolchains()` usato da tutti gli step nel container.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_mise` per righe e fallback senza container.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["mise"]` e invocazione `preparation.toolchains()` per i tool `runs_on` e retry JDK Gradle.
- [`daodan/core/indexers/`](../../daodan/core/indexers/) e [`daodan/core/dynamic/`](../../daodan/core/dynamic/): usano `preparation.toolchains()` nella fase `prepare`.

## Limiti, sicurezza e gap noti

1. **Solo `mise.toml` / `.mise.toml` per i task**: `mise.local.toml` e `.config/mise/config.toml` non attivano l'elenco task; i task globali o ereditati da cartelle superiori vengono scartati.
2. **Solo versioni esatte nei toolchain**: i range di versione e i vendor JDK non mappati (`ADOPTOPENJDK`, `APPLE`, `HEWLETT_PACKARD`) emettono gap `toolchain_unavailable`; una sola versione per tool a corsa.
3. **Rete regolata dal proxy**: `mise install` richiede accesso a `mise-versions.jdx.dev`, GitHub e agli host del vendor (`MISE_HOSTS`); in esecuzione offline dei task serve `MISE_TASK_RUN_AUTO_INSTALL=false`.

## Test e prove su Modal

- Test: [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prova reale ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container)): `alexrios/uuid` — il modello JSON trova `test` e `mise run test` esegue i test Zig del progetto.
