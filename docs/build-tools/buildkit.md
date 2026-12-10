# BuildKit (Dockerfile)

Motore e parser ufficiale dei `Dockerfile` di Docker/Moby: Daodan lo usa per leggere gli stage dei Dockerfile senza eseguirli (Step 4), riprodurre gli stage di build per gli indicizzatori C++/Go (Step 6) e costruire immagini rootless nel container per l'osservazione runtime (Step 7).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Modello + Indice stage + Build/Avvio immagini nel pod** |
| **Capacità** | Lettura ⚠️ (solo `FROM`) · Modello container ✅ · Comandi box ✅ (`build:<svc>`) · Restore — · Indice S6 ✅ (stage C++/Go) · Runtime/Test S7 ✅ (build+avvio di ogni Dockerfile; lo stage che la CI costruisce per nome, costruito come i suoi test) |
| **Sito ufficiale** | [docs.docker.com/build/buildkit](https://docs.docker.com/build/buildkit/) · [github.com/moby/buildkit](https://github.com/moby/buildkit) |
| **Versione fissata** | Helper: modulo Go `github.com/moby/buildkit@v0.35.1` + `github.com/docker/buildx@v0.39.1` (che chiede BuildKit `v0.35.1`); Step 7: immagine rootless `docker.io/moby/buildkit:v0.34.2-rootless@sha256:c8252268...` |
| **File trigger** | Ogni file che Linguist chiama Dockerfile (`Dockerfile`, `Containerfile`, `*.Dockerfile`, `*.containerfile`) e qualsiasi Dockerfile referenziato da `compose.{yaml,yml}` / `docker-compose.{yaml,yml}` (sempre attivo) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`daodan-dockerfile`) | Usa il parser frontend BuildKit (espansione `ARG`/`ENV`, `.dockerignore`, multi-stage) senza eseguire istruzioni `RUN` | `docker_builds`, `starts` (`mode: "image"`), `command_files` (`build:<servizio>` con `owner_file`), `tests` (runner `buildkit`: lo stage che uno step di CI costruisce con `--target`, letto dal comando `build` di Buildx) |
| **6 · `link_calls`** | Container (`docker_build.py`) | Riproduce gli step di uno stage su immagine base fissata per digest quando CMake o Go compilano solo dentro un Dockerfile | `index.scip` con provenienza `docker` (percorsi riscritti al checkout) |
| **7 · `run_and_observe`** | Container (`buildkitd` + `buildctl`) | Costruisce e importa (`docker load`) l'immagine rootless dietro proxy per avviare l'app nel pod e rilevare le porte; costruisce lo stage che la CI costruisce per nome (`runner.stage_tests`) | Immagine temporanea `daodan-app-<token>` (rimossa a fine corsa); `dynamic-runs/stages/stages.json` (`passed`, `failed` alla riga del `RUN`, `not_started`) |

## Comandi eseguiti da Daodan

- **Step 4 — Compilazione helper** (`phase="execute"`, senza rete, Go `1.27.3`): i moduli Go dell'helper li scarica
  Daodan fuori dal container, una volta, da `proxy.golang.org` (`preparation/go_modules.py`: ogni file che nomina il
  `go.sum` accanto al sorgente, `daodan/core/premap/go.sum`), e li porta dentro in un solo archivio; Go li controlla
  contro `go.sum`. Il container non chiede nessun host.
  ```sh
  tar -xf /daodan/state/in/go-modules.tar -C /daodan/state/dockerfile-modules && CGO_ENABLED=0 GOFLAGS=-mod=readonly GOTOOLCHAIN=local GOPROXY=file:///daodan/state/dockerfile-modules go build -o /daodan/state/tools/bin/daodan-dockerfile .
  ```
  Per cambiare versione di BuildKit o Buildx: `go get github.com/moby/buildkit@<v> github.com/docker/buildx@<v> && go mod tidy`
  in `daodan/core/premap/`, con `VERSION` e `BUILDX` di `premap/dockerfile.py` uguali (un test li confronta).
- **Step 4 — Lettura Compose e Dockerfile isolati** (`phase="execute"`, offline):
  ```sh
  cd <folder> && exec daodan-dockerfile --compose <compose-basename>
  daodan-dockerfile <rel-dockerfile> '{}'
  daodan-dockerfile --cli docker build --target test .   # un comando di uno step di CI, nella sua cartella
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
- [`daodan/formats/data/file-formats.json`](../../daodan/formats/data/file-formats.json): lo snapshot registra ogni file che Linguist chiama Dockerfile (`Containerfile` tra i `manifests`, `.dockerfile` e `.containerfile` tra i `documents`); senza, il lettore non lo vedeva mai.

## Limiti, sicurezza e gap noti

1. **Segreti `.env` protetti**: `daodan-dockerfile` usa i valori `.env` solo per risolvere percorsi `context`/`dockerfile` dentro `/work`; nei fatti esportati restano segnaposto `${NAME}`.
2. **Fuori dal catalogo di Linguist solo via Compose**: `Dockerfile.dev` e simili (che Linguist non chiama Dockerfile) entrano solo se un Compose li referenzia.
3. **Limiti riproduzione Step 6 (`docker_build.py`)**: rifiuta (`not_reproduced`) `FROM scratch`, `ARG` non impostati, `USER` non-root, heredoc, `COPY --from`, `ADD` remoti/archivi, mount diversi da `cache`/`tmpfs` e stage il cui ultimo `RUN` non è il build dell'indicizzatore. Valutato (6 dicembre 2026): `plan()` è già generico, perché lo schema del build lo passa il chiamante; `cmake` e `go build|install` sono i soli due indicizzatori che lo chiamano (`indexers/clang.py`, `indexers/go.py`). Estenderlo non tocca l'isolamento, che resta nel container, ma senza un indicizzatore che legga il risultato non darebbe un indice: si estende con il primo indicizzatore che ne ha bisogno.
4. **Stage di test dichiarati**: 7 progetti su 10 dichiarano lo stage che esegue i test come target di build (3 Compose `build.target`, 2 `docker/build-push-action`, 2 `docker build --target` in CI; [misura e regola](../../benchmarks/tool-coverage/results/buildkit-test-stages.json)). Un `build.target` di Compose lo Step 7 lo costruisce con l'avvio. Un comando `docker` di uno step di CI lo legge il comando `build` di Buildx (i suoi flag e gli alias che dichiara), e un `docker/build-push-action` vale il `docker buildx build` che esegue: uno stage con `--target` è una voce `tests` che lo Step 7 costruisce, e un `RUN` che fallisce è un gap `tests_failed` alla sua riga. Lo stage esegue i test senza recorder, quindi dà un esito ma nessuna chiamata osservata: le chiamate restano dell'observer del linguaggio del modulo. Non si leggono: un comando con una parola calcolata dalla shell o dalla CI (`$VAR`, `${{ }}`), opzioni globali di `docker` prima del comando (`docker --context x build`) e un contesto che non è una cartella della copia (URL, `-`). Misurati su Modal (6 dicembre 2026): lo stage `test` di `oetiker/znapzend` scarica da CPAN in HTTP sulla porta 80, che il proxy apre solo agli archivi apt (`host_denied` www.cpan.org); quello di `baloise/gitopscli` monta `.git` in un `RUN`, che la copia di Daodan non porta (`"/.git": not found`).
5. **Rootless dietro proxy in Step 7**: `buildkitd` gira come `1000:1000` (senza `--privileged`, con `seccomp=unconfined` per rootlesskit) sulla rete `--internal`; i registry delle immagini base richiedono approvazione egress.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_dockerfile.py`](../../tests/test_codebase_map_premap_dockerfile.py), [`tests/test_codebase_map_docker_build.py`](../../tests/test_codebase_map_docker_build.py), [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py), [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py).
- Prove reali ([REPORT.md §1](../../benchmarks/tool-coverage/REPORT.md#1-task-e-container) · [otel-cart-grpc.json](../../benchmarks/box-context/results/otel-cart-grpc.json) · [buildkit-containerfile.json](../../benchmarks/tool-coverage/results/buildkit-containerfile.json)): `awesome-compose/flask` (`target=builder`, porta 8000), `otel-demo/cart` (stadio finale + probe gRPC `SERVING` su 7070) e `jelmer/xandikos` (un `Containerfile` da solo, senza Compose: costruito, importato e avviato dal piano, porta 8000).
- Stage di test dichiarati dalla CI ([buildkit-ci-stages.json](../../benchmarks/tool-coverage/results/buildkit-ci-stages.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-CcXxRNK3cWfect0BLP5KoZ)): `mrc-ide/covid-sim` (`docker build --target test .` in un passo `run`, stage costruito in 21 minuti, `RUN` passati) e `BretFisher/docker-ci-automation` (`docker/build-push-action` con `target: test`, `RUN` passati); gli host richiesti sono approvati una volta, solo su quel checkout.
