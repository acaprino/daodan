# Docker Compose

Orchestratore multi-container (`compose.yaml` / `docker-compose.yml`): Daodan interroga la CLI `docker-compose config` senza daemon per risolvere servizi, override, dipendenze, profili e comandi per servizio, e usa il modello risolto per avviare servizi e app nel proprio pod.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Modello + Box + build/avvio automatici nel pod (orchestratore: nessun indice di linguaggio)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — (non è un compilatore) · Runtime/Test S7 ✅ (build + avvio con `depends_on`, servizi accanto ai test) |
| **Sito ufficiale** | [docs.docker.com/compose](https://docs.docker.com/compose/) · [CLI `compose config`](https://docs.docker.com/reference/cli/docker/compose/config/) |
| **Versione fissata** | `5.6.1` (binario statico `docker-compose-linux-x86_64` con SHA-256) |
| **File trigger** | `compose.{yaml,yml}`, `docker-compose.{yaml,yml}` + override (`*.override.*`) + varianti `compose[.-_]*` + invocazioni CI/npm lette da Renovate (sempre attivo) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`module_graph`) + Container (`compose`) | Risolve file+override, dipendenze, `build:`, profili Compose, servizi CI e lista comandi (`command_files`) | `configured_services`, `services`, `starts` (`mode: "image"`), `profiles`, `command_files` (`docker compose up <svc>`) |
| **5 · `find_entry_points`** | Host (`flow_entries`) | Trasforma i servizi dichiarati in punti d'ingresso di processo | Righe `compose.services` |
| **7 · `run_and_observe`** | Container (pod interno) + Host (box) | Avvia nel pod i servizi CI/sibling e le app buildate con BuildKit; i box espongono `docker compose up/build <svc>` legati al modulo proprietario | Servizi pronti nel pod, porte osservate, nodi `NODES` / `CALL:` |
| **8 · `assemble_graph`** | Host (`profile_flows`, `app_view`) | Usa i profili Compose (`only_in_profile`, `env`) per distinguere flussi e servizi per profilo | Divergenze e filtri profilo nella mappa |

## Comandi eseguiti da Daodan

- **Step 4 — `env_file` mancante con un solo esempio accanto** (nella copia del container, prima di `config`):
  ```sh
  cp <dir>/.env.example <dir>/.env
  ```
- **Step 4 — File principali + eventuale override** (offline, senza daemon Docker, `.env` mascherati tranne i valori che le maschere non nascondono mai: porte, booleani, vuoti):
  ```sh
  docker-compose -f <primary> [-f <override>] config --format json
  ```
- **Step 4 — Profili Compose dichiarati**:
  ```sh
  docker-compose -f <file> --profile <prof> config --format json
  ```
- **Step 4 — Passi Compose da CI o script npm**:
  ```sh
  docker-compose <flag-f/project> config --format json <services...>
  ```
- **Step 4 — Fallback nomi servizi (quando `config` fallisce per `.env` / variabili mancanti)**:
  ```sh
  docker-compose -f <primary> [-f <override>] config --services --no-interpolate --no-normalize --no-consistency --no-env-resolution
  ```
- **Fallback statico (host)**: `compose.file_services()` e `command_nodes._compose()` (PyYAML `yaml.compose` con supporto merge `<<`).

## File nel codice di Daodan

- [`daodan/core/premap/compose.py`](../../daodan/core/premap/compose.py): sorgente `model` (`docker-compose config`, fallback `--services`, profili, servizi CI e `starts` `mode: "image"`).
- [`daodan/core/premap/dockerfile.py`](../../daodan/core/premap/dockerfile.py) e [`dockerfile_stages.go`](../../daodan/core/premap/dockerfile_stages.go): usano `docker-compose config` per legare `build:<servizio>` al Dockerfile e al modulo proprietario.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py) e [`module_graph.py`](../../daodan/core/premap/module_graph.py): lettore statico `_compose`, `configured_services` e pacchetti `docker`.
- [`daodan/core/premap/renovate.py`](../../daodan/core/premap/renovate.py): estrae le invocazioni Compose da GitHub Actions e script npm.
- [`daodan/core/dynamic/__init__.py`](../../daodan/core/dynamic/__init__.py), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py), [`container.py`](../../daodan/core/container.py): avvio dei servizi nel pod Daodan senza lanciare Compose a runtime.
- [`daodan/core/profile_flows.py`](../../daodan/core/profile_flows.py) e [`app_view.py`](../../daodan/core/app_view.py): profili Compose in Step 8.

## Limiti, sicurezza e gap noti

1. **Valori `.env` nel modello**: nella copia del container ogni valore diventa un segnaposto (`container.named`), tranne quelli che le maschere non nascondono mai (`UNMASKED`: un numero fino a cinque cifre, un booleano) e quelli vuoti. Compose legge così le porte (`ports:`) e fallisce su `${NAME:?}` come sul file del progetto; nei fatti restano `${NAME}` e il file di origine (`dotenv`).
2. **`env_file` assente**: se accanto c'è un solo esempio pubblicato (`daodan.secrets.is_env_example`: `.env.example`, `.env.sample`, `template.env`, …), la copia lo usa al suo posto e il modello lo dice (`model_partial`). Con due esempi, o con una variabile obbligatoria che l'esempio lascia vuota (`tududi`), resta `model_failed` e scatta il fallback `--services`.
3. **Avvio dal modello**: un servizio con `build:` parte nel pod con i fratelli di `depends_on` e le loro condizioni (`service_started`, `service_healthy`); immagini, variabili e sorgenti dei bind mount scritti nel `.env` si risolvono solo nella corsa (`container.filled`), il record tiene il nome e il solo digest. Dockerfile e contesto scritti nel `.env` vengono dalla lettura di BuildKit della stessa build (`docker_builds`).
4. **Bind mount fuori dal progetto** (`/`, socket Docker): diventano cartelle vuote; un fratello che ne ha bisogno può fallire (`otel-collector` su otel-demo) senza fermare chi lo attende con `service_started`.
5. **Invocazioni non lette (`compose_not_read`)**: comandi dinamici con `$`/backtick, script con `cd`/`pushd`, target `make` che lanciano Compose, GitLab CI e test `docker compose run|exec`.
6. **Test**: Compose avvia i servizi accanto ai test; i test li osserva lo strumento del modulo (su otel-demo `dotnet test` di cart, 3/3).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_dynamic_services.py`](../../tests/test_codebase_map_dynamic_services.py), [`tests/test_codebase_map_premap_profiles.py`](../../tests/test_codebase_map_premap_profiles.py), [`tests/test_native_command_nodes.py`](../../tests/test_native_command_nodes.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container) · [compose-runtime.json](../../benchmarks/tool-coverage/results/compose-runtime.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-cM7Tz1H8wtDcInLMxexVpk)): `docker/awesome-compose` (`flask`, build + avvio + porta 8000); modello completo su `otel-demo` (porte da `.env`) e `linkding` (`.env.sample` al posto di `.env`); fallback `--services` su `tududi`; `cart` di `otel-demo` costruito e avviato dal solo piano di Daodan con flagd e valkey-cart, probe gRPC `SERVING` su 7070, e i suoi test .NET 3/3.
