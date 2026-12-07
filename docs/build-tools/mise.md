# Mise

Gestore di toolchain e task runner (`mise.toml`): Daodan lo usa **in due ruoli** — sia per elencare i task di progetto nei box comandi (Step 4), sia come installatore trasversale di versioni di runtime/compilatori (Node, Go, Java, Python, Rust, Zig, ecc.) nei container di tutta la pipeline.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Task runner completo (modello, fallback statico, box, esecuzione in Step 7)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore ✅ (toolchain) · Indice S6 — · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [mise.jdx.dev](https://mise.jdx.dev/) · [github.com/jdx/mise](https://github.com/jdx/mise) |
| **Versione fissata** | `2026.11.8` (binario Linux x64 con SHA-256) |
| **File trigger** | Task: le configurazioni condivise che mise legge in una cartella, `mise.toml`, `.mise.toml`, `mise/config.toml`, `.mise/config.toml`, `.config/mise.toml`, `.config/mise/mise.toml`, `.config/mise/config.toml` (sempre attivo). Toolchain: qualsiasi `toolchains` esatto in `premap.json` (anche letto da Renovate) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute` / `prepare`) | Elenca i task di `mise.toml` (`command_files`) e installa i toolchain dichiarati dal progetto per le sorgenti `model` | `command_files` (`mise run <task>`), binari in `/daodan/state/tools/bin` |
| **5 · `find_entry_points`** | Container (`prepare`) | Prepara la versione di Node richiesta dagli estrattori di route dei framework | Runtime Node isolato nel container |
| **6 · `link_calls`** | Container (`prepare`) | Installa le versioni dichiarate di CMake, Bazel, JDK (con vendor), .NET e Node per gli indicizzatori SCIP | Toolchain pronti per `scip-*` |
| **7 · `run_and_observe`** | Container (`prepare`, famiglia `mise` di `dynamic/runner.py`) + Host (box) | Prepara i toolchain per runner e observer; i box espongono `mise run <task>` come nodi citabili; il passo 7 esegue i task scelti, con i toolchain che la configurazione dichiara installati in preparazione | Ambiente coerente + nodi `NODES` / `CALL:` + app avviata |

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
- **Step 7 — Build e avvio** (famiglia `mise`, senza rete né installazioni):
  ```sh
  MISE_DATA_DIR=/daodan/state/tools/mise MISE_TRUSTED_CONFIG_PATHS=/work MISE_TASK_RUN_AUTO_INSTALL=false MISE_YES=1 mise run <task>
  ```
- **Fallback statico (host)**: `command_nodes._mise` (`tomllib` + tree-sitter `toml`) legge `[tasks]` (`run`, `depends`, `dir`) dal singolo file.

## File nel codice di Daodan

- [`daodan/core/premap/task_commands.py`](../../daodan/core/premap/task_commands.py): sorgente `mise` (`mise tasks ls`) e decoder `_mise`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): pin `MISE` `2026.11.8`, `MISE_HOSTS`, `JDK_VENDORS` e `toolchains()` usato da tutti gli step nel container.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_mise` per righe e fallback senza container.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["mise"]` e invocazione `preparation.toolchains()` per i tool `runs_on` e retry JDK Gradle.
- [`daodan/core/indexers/`](../../daodan/core/indexers/) e [`daodan/core/dynamic/`](../../daodan/core/dynamic/): usano `preparation.toolchains()` nella fase `prepare`; `dynamic/runner.py` ha la famiglia `mise` (`MISE_ENV`; i toolchain delle configurazioni e dei `.tool-versions` della cartella e di quelle superiori, per ogni tool la versione della più vicina, come mise le unisce).

## Limiti, sicurezza e gap noti

1. **Configurazioni lette**: le sette condivise della scheda, ognuna un elenco a sé (più configurazioni nella stessa cartella non danno task doppi). Restano fuori i `*.local.toml` personali, i frammenti `conf.d/*.toml` e i `mise.<env>.toml` di un ambiente che Daodan non sceglie. `mise config ls` è stato valutato: elenca i file della cartella di lavoro e di quelle superiori, mai le sottocartelle del progetto. I task globali o ereditati da cartelle superiori vengono scartati.
2. **Solo versioni esatte nei toolchain**: i range di versione e i vendor JDK non mappati (`ADOPTOPENJDK`, `APPLE`, `HEWLETT_PACKARD`) emettono gap `toolchain_unavailable`; una sola versione per tool a corsa.
3. **Rete regolata dal proxy**: `mise install` richiede accesso a `mise-versions.jdx.dev`, GitHub e agli host del vendor (`MISE_HOSTS`); nel passo 7 i task girano con `MISE_TASK_RUN_AUTO_INSTALL=false`, quindi un toolchain non installato in preparazione è un errore del task, non un download.

## Test e prove su Modal

- Test: [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container)): `alexrios/uuid` — il modello JSON trova `test` e `mise run test` esegue i test Zig del progetto; `atomfinger/brunost` — Zig 0.16.0 e Python installati da mise in preparazione, il passo 7 esegue `mise run build` e `mise run demo:start`, la porta 8765 risponde; `NeckBeardPrince/nes-outage-status-checker` — `mise run serve`, porta 8000. [Risultato](../../benchmarks/tool-coverage/results/task-runners.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-gDVXyRJ3yACQIioNW2r8rS)
