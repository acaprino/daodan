# BuildKit (Dockerfile)

Motore e parser ufficiale dei `Dockerfile` di Docker/Moby: Daodan lo usa per leggere gli stage dei Dockerfile senza eseguirli (Step 4), riprodurre gli stage di build per gli indicizzatori C++/Go (Step 6) e costruire immagini rootless nel container per l'osservazione runtime (Step 7).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Modello + Indice stage + Build/Avvio immagini (Step 7 parziale)** |
| **Capacità** | Lettura ⚠️ (solo `FROM`) · Modello container ✅ · Comandi box ✅ (`build:<svc>`) · Restore — · Indice S6 ✅ (stage C++/Go) · Runtime/Test S7 ⚠️ (build+avvio, nessun test observer) |
| **Sito ufficiale** | [docs.docker.com/build/buildkit](https://docs.docker.com/build/buildkit/) · [github.com/moby/buildkit](https://github.com/moby/buildkit) |
| **Versione fissata** | `v0.34.2` (modulo Go `github.com/moby/buildkit@v0.34.2` + immagine rootless `docker.io/moby/buildkit@sha256:c8252268...`) |
| **File trigger** | `Dockerfile` (esatto) e qualsiasi Dockerfile referenziato da `compose.{yaml,yml}` / `docker-compose.{yaml,yml}` (sempre attivo) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`daodan-dockerfile`) | Usa il parser frontend BuildKit (espansione `ARG`/`ENV`, `.dockerignore`, multi-stage) senza eseguire istruzioni `RUN` | `docker_builds`, `starts` (`mode: "image"`), `command_files` (`build:<servizio>` con `owner_file`) |
| **6 · `link_calls`** | Container (`docker_build.py`) | Riproduce gli step di uno stage su immagine base fissata per digest quando CMake o Go compilano solo dentro un Dockerfile | `index.scip` con provenienza `docker` (percorsi riscritti al checkout) |
| **7 · `run_and_observe`** | Container (`buildkitd` + `buildctl`) | Costruisce e importa (`docker load`) l'immagine rootless dietro proxy per avviare l'app nel pod e rilevare le porte | Immagine temporanea `daodan-app-<token>` (rimossa a fine corsa) |

## Comandi eseguiti da Daodan

- **Step 4 — Compilazione helper** (`phase="prepare"`, Go `1.27.3`):
  ```sh
  go mod init daodan-dockerfile && GOFLAGS=-mod=mod go get github.com/moby/buildkit@v0.34.2 && CGO_ENABLED=0 GOFLAGS=-mod=mod go build -o /daodan/state/tools/bin/daodan-dockerfile .
  ```
- **Step 4 — Lettura Compose e Dockerfile isolati** (`phase="execute"`, offline):
  ```sh
  cd <folder> && exec daodan-dockerfile --compose <compose-basename>
  daodan-dockerfile <rel-dockerfile> '{}'
  ```
- **Step 7 — Build immagine rootless** (`buildkitd --addr tcp://0.0.0.0:1234 --oci-worker-no-process-sandbox` + `buildctl` piped in `docker load`):
  ```sh
  buildctl --addr tcp://<bk_host>:1234 build --progress=plain --frontend dockerfile.v0 \
    --local context=<ctx> --local dockerfile=<df_dir> --opt filename=<df_name> \
    --opt build-arg:HTTP_PROXY=<proxy> --opt build-arg:HTTPS_PROXY=<proxy> \
    [--opt target=<target>] [--opt build-arg:<k>=<v>] \
    --output type=docker,name=daodan-app-<token>
  ```

## File nel codice di Daodan

- [`daodan/core/premap/dockerfile.py`](../../daodan/core/premap/dockerfile.py) e [`dockerfile_stages.go`](../../daodan/core/premap/dockerfile_stages.go): sorgente `model` `buildkit`, helper Go, porte `EXPOSE`, piani `image` e nodi `build:<servizio>`.
- [`daodan/core/docker_build.py`](../../daodan/core/docker_build.py): pianificazione e riproduzione sicura degli stage Dockerfile per Step 6 (`indexers/clang.py`, `indexers/go.py`).
- [`daodan/core/container.py`](../../daodan/core/container.py): `build_image()` (sidecar rootless `buildkitd` + `buildctl` + `docker load` + pulizia `daodan-app-*`).
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py) e [`dynamic/app.py`](../../daodan/core/dynamic/app.py): build e avvio dei piani `mode: "image"`.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["daodan-dockerfile"]`.

## Limiti, sicurezza e gap noti

1. **Segreti `.env` protetti**: `daodan-dockerfile` usa i valori `.env` solo per risolvere percorsi `context`/`dockerfile` dentro `/work`; nei fatti esportati restano segnaposto `${NAME}`.
2. **Solo `Dockerfile` esatto da solo**: file tipo `app.Dockerfile` entrano solo se referenziati da un Compose.
3. **Limiti riproduzione Step 6 (`docker_build.py`)**: rifiuta (`not_reproduced`) `FROM scratch`, `ARG` non impostati, `USER` non-root, heredoc, `COPY --from`, `ADD` remoti/archivi, mount diversi da `cache`/`tmpfs` e stage il cui ultimo `RUN` non è `cmake` o `go build|install`.
4. **Rootless dietro proxy in Step 7**: `buildkitd` gira come `1000:1000` (senza `--privileged`, con `seccomp=unconfined` per rootlesskit) sulla rete `--internal`; i registry delle immagini base richiedono approvazione egress.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_dockerfile.py`](../../tests/test_codebase_map_premap_dockerfile.py), [`tests/test_codebase_map_docker_build.py`](../../tests/test_codebase_map_docker_build.py), [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container) · [otel-cart-grpc.json](../../benchmarks/box-context/results/otel-cart-grpc.json)): `awesome-compose/flask` (`target=builder`, porta 8000) e `otel-demo/cart` (stadio finale + probe gRPC `SERVING` su 7070).
