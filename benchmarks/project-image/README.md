# Costruzione dell'immagine del progetto con BuildKit rootless (`T3.B.24`)

Misura `moby/buildkit` rootless (`v0.34.2`, la versione che Daodan fissa già in `daodan/core/premap/dockerfile.py:31`) in un container affiancato a quello di Daodan sullo stesso motore Docker, senza container annidati e senza `--privileged`, con tutto il traffico (`FROM`, `# syntax`, token dei registri e passi `RUN`) dietro la rete `--internal` e il `PROXY_SCRIPT` di Daodan.

## Regola di decisione (scritta prima della misura)

Si adotta se costruisce i casi validi con i soli host canonici o approvati e senza `--privileged`; ogni opzione di sicurezza rilassata rispetto a `container.UNPRIVILEGED` (`--cap-drop ALL --user 65532:65532 --security-opt no-new-privileges`) va esplicitamente al proprietario prima di scrivere il codice di `T3.B.25`.

## Parametri e architettura

| Elemento | Valore |
|---|---|
| Comando | `PYTHONUTF8=1 PYTHONIOENCODING=utf-8 modal run benchmarks/project-image/modal_image.py --out benchmarks/project-image/results/buildkit-rootless.json` |
| Motore | Docker `29.10.0` (API `1.57`) in Modal VM Sandbox (`vm_runtime`, 4 CPU, 16 GiB RAM); AppArmor nel kernel della sandbox: disattivo (`false`) |
| BuildKit | `moby/buildkit:v0.34.2-rootless` (`moby/buildkit@sha256:c8252268760e1baba80780d63d738ef9f260fb7c7c0973c78494cb9ddd99eda1`, `364,32 MiB`, entrypoint `["rootlesskit", "buildkitd"]`, utente `1000:1000`) |
| Compose | `docker-compose v5.6.1` statico (`premap/compose.py:DOWNLOAD`, sha256 `47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0` verificato) |
| Isolamento | Rete `container.internal_network` (`--internal --ipv6=false` + `gateway_mode_ipv4=isolated`), zero `gateway_open`. Sia `buildkitd` sia il client `buildctl` (`container.UNPRIVILEGED`) stanno sulla sola rete `--internal`; l'unica uscita è `container.PROXY_SCRIPT` (`container.UNPRIVILEGED`) con `container.REGISTRIES` + approvazione `DAODAN_ASK`. `buildctl` porta `HTTP_PROXY`/`HTTPS_PROXY` verso il proxy (necessario perché BuildKit delega via gRPC `FetchToken` verso `auth.docker.io` al client) con `NO_PROXY=localhost,127.0.0.1,<ip-buildkitd>`, e trasmette `HTTP_PROXY`/`HTTPS_PROXY` come `build-arg` predefiniti ai passi `RUN`. L'output `type=docker` esce su stdout di `buildctl` ed entra direttamente in `docker load`. |
| Pulizia tra casi | Ogni costruzione gira in rete `--internal`, proxy e container `buildkitd` nuovi (cache vuota, tempi e memoria freddi). |

## Risultati misurati (30 novembre 2026)

Corsa Modal: `ap-pdENTRAmkJgDMUlF6Ymb03`, risultati completi in [`results/buildkit-rootless.json`](results/buildkit-rootless.json).

### 1. Scala delle opzioni di sicurezza oltre `container.UNPRIVILEGED`

Provata progressivamente su due sonde (`alpine:3.21` singolo UID e `debian:bookworm-slim` con `chown` + `su nobody` + `USER nobody`), mai con `--privileged`:

| Profilo | Opzioni oltre `container.UNPRIVILEGED` | `buildkitd` | Singolo UID | Multi-UID | Errore esatto |
|---|---|---|---|---|---|
| `unprivileged` | nessuna (solo `--oci-worker-no-process-sandbox`) | no | — | — | `rootlesskit`: `stat /tmp/bk: no such file or directory` (e prima, senza `TMPDIR`, `mkdir /home/user/.local/tmp/...: permission denied` su `65532:65532`) |
| `user1000-nnp` | `--user 1000:1000`, `--oci-worker-no-process-sandbox` | no | — | — | `failed to start the child: fork/exec /proc/self/exe: operation not permitted` (seccomp predefinito blocca `unshare(CLONE_NEWUSER)`) |
| `user1000-nnp-seccomp` | sopra + `--security-opt seccomp=unconfined` | no | — | — | `newuidmap 13 [0 1000 1 1 100000 65536] failed: fork/exec /usr/bin/newuidmap: operation not permitted` (`--cap-drop ALL` svuota `CapBnd`, quindi le file-cap di `newuidmap` non possono essere eseguite) |
| `user1000-nnp-setuid-seccomp-apparmor` | sopra + `--cap-add SETUID --cap-add SETGID` + `apparmor=unconfined` | no | — | — | `newuidmap: Could not set caps` (`no-new-privileges` impedisce le file-cap di `newuidmap`/`newgidmap` anche con `SETUID`/`SETGID` in `CapBnd`) |
| **`user1000-setuid-seccomp`** | `--user 1000:1000`, `--cap-add SETUID --cap-add SETGID`, **senza** `no-new-privileges`, `--security-opt seccomp=unconfined`, `--oci-worker-no-process-sandbox` | **sì** | **sì** | **sì** | — |

Note di sicurezza per l'approvazione del proprietario prima di `T3.B.25`:
- Mai `--privileged` e mai `systempaths=unconfined`: `--oci-worker-no-process-sandbox` basta.
- Le 12 capability rimanenti del set Docker predefinito restano rimosse (`--cap-drop ALL`); `SETUID` e `SETGID` restano solo nel bounding set per le file-capability di `newuidmap`/`newgidmap`, mentre il processo gira come `uid 1000` (`CapEff=0`).
- Il client `buildctl` gira con `container.UNPRIVILEGED` integrale (`65532:65532`, `--cap-drop ALL`, `no-new-privileges`).
- Nella VM sandbox Modal AppArmor è spento (`apparmor_enabled_in_sandbox: false`): su host Linux/WSL con AppArmor attivo la documentazione ufficiale di BuildKit rootless richiede anche `--security-opt apparmor=unconfined` (da verificare su host con AppArmor prima di `T3.B.25`).

### 2. Sonda di isolamento di rete dei passi `RUN`

| Verifica (`egress_probe`, 4/4 verdi) | Esito | Evidenza |
|---|---|---|
| `direct_tcp_blocked` (`RUN` senza proxy verso `1.1.1.1:443`) | bloccata | `OSError: [Errno 101] Network is unreachable` |
| `direct_dns_blocked` (`RUN` senza proxy `getaddrinfo('example.com')`) | bloccata | `socket.gaierror: [Errno -3] Temporary failure in name resolution` |
| `proxy_denied_host_403` (`RUN` via proxy verso `https://example.com`, negato via `DAODAN_ASK`) | bloccata | `Tunnel connection failed: 403 Forbidden`, registrato in `@@daodan-refused` (`example.com:443`) |
| `proxy_canonical_allowed` (`RUN` via proxy verso `https://pypi.org/simple/`) | permessa | HTTP `200`, `canonical_used: ["pypi.org"]` |

### 3. Costruzione dei progetti e risoluzione Compose

Risoluzione `docker-compose v5.6.1 config --format json`:
- `py-fastapi-compose/docker-compose.yml`: 1 servizio `build:` (`api`, `Dockerfile`, porta `8000`).
- `mix-infra-compose/docker-compose.yml`: 2 servizi `build:` (`api`, `worker`, `Dockerfile`, `target: runtime`).
- `jvm-spring-boot-managed/compose.yaml`: **0 servizi `build:`** (dichiara solo `postgres: image: postgres:16`).
- `real-svc-voting-app/docker-compose.yml`: 3 servizi `build:` reali (`result`, `vote` con `target: dev`, `worker` multi-stadio .NET).

| Progetto / bersaglio | Costruito | Tempo (build+load / tot) | Memoria picco (cgroup / stats) | Download basi (`buildctl`) | Cache `buildkit du` / Immagine caricata | Host canonici usati | Host fuori lista chiesti |
|---|---|---|---|---|---|---|---|
| `py-fastapi-compose` (`Dockerfile` / `compose:api`) | **sì** | `15,74 s` / `19,06 s` | `477,0 MiB` / `174,9 MiB` | `41,25 MiB` (`python:3.12-slim`) | `315,0 MB` / `300,4 MiB` | `pypi.org`, `files.pythonhosted.org` | `registry-1.docker.io`, `auth.docker.io`, `production.cloudfront.docker.com` |
| `mix-infra-compose` (`Dockerfile` 2 stadi, `target: runtime`, fixture intatta) | **no** | `2,20 s` / `4,83 s` | `83,6 MiB` / `39,6 MiB` | `11,43 MiB` (`docker/dockerfile:1.7`) | `35,8 MB` / — | nessuno | `registry-1.docker.io`, `auth.docker.io`, `production.cloudfront.docker.com` |
| `real-bank-of-anthos` (`src/frontend/Dockerfile`, multi-stadio `uv` + `python:3.14.7-slim`) | **sì** | `11,11 s` / `13,12 s` | `575,8 MiB` / `98,3 MiB` | `63,21 MiB` (`python:3.14.7-slim`, `ghcr.io/astral-sh/uv:latest`) | `494,0 MB` / `306,1 MiB` | `files.pythonhosted.org` | `ghcr.io`, `pkg-containers.githubusercontent.com`, `registry-1.docker.io`, `auth.docker.io`, `production.cloudfront.docker.com` |
| `jvm-spring-boot-managed` (`compose.yaml`) | n/a (0 `build:`) | — | — | — | — | — | — |
| `real-svc-voting-app` (`compose:result`, `node:18-slim`) | **sì** | `12,13 s` / `15,08 s` | `499,2 MiB` / `175,0 MiB` | `65,03 MiB` (`node:18-slim`) | `322,8 MB` / `306,7 MiB` | `http://deb.debian.org`, `registry.npmjs.org` | `registry-1.docker.io`, `auth.docker.io`, `production.cloudfront.docker.com` |
| `real-svc-voting-app` (`compose:vote`, multi-stadio `target: dev`) | **sì** | `12,40 s` / `14,99 s` | `392,2 MiB` / `136,9 MiB` | `43,49 MiB` (`python:3.11-slim`) | `245,7 MB` / `233,5 MiB` | `http://deb.debian.org`, `pypi.org`, `files.pythonhosted.org` | `registry-1.docker.io`, `auth.docker.io`, `production.cloudfront.docker.com` |
| `real-svc-voting-app` (`compose:worker`, multi-stadio `.NET 7.0`) | **sì** | `12,86 s` / `15,02 s` | `1490,5 MiB` / `209,9 MiB` | `294,60 MiB` (`dotnet/sdk:7.0`, `dotnet/runtime:7.0`) | `1,23 GB` / `274,3 MiB` | `api.nuget.org` | `mcr.microsoft.com`, `centralus.data.mcr.microsoft.com`, `dc.services.visualstudio.com` |

Osservazioni dai dati:
1. **`mix-infra-compose` intatta:** BuildKit risolve `# syntax=docker/dockerfile:1.7` tramite il proxy e poi si ferma subito sul vero errore della fixture sintetica (`"/package-lock.json": not found` alla riga `COPY package.json package-lock.json ./`: la fixture non committa `package-lock.json`). È la forma attesa della futura lacuna `image_build_failed` di `T3.B.25`. I Dockerfile multi-stadio reali sono stati verificati con successo su `real-bank-of-anthos` (`uv` + `builder` + `runtime`) e `real-svc-voting-app` (`vote` con `target: dev` e `worker` `sdk:7.0` → `runtime:7.0`).
2. **`jvm-spring-boot-managed`:** il suo `compose.yaml` dichiara solo il servizio `postgres:16` senza `build:`; il percorso `docker-compose config` → BuildKit è stato quindi verificato sui servizi con `build:` reali di `real-svc-voting-app` (`result`, `vote`, `worker`) e `py-fastapi-compose` (`api`).
3. **Host dei registri container e telemetria:** i registri di immagini (`registry-1.docker.io`, `auth.docker.io`, `production.cloudfront.docker.com`, `ghcr.io`, `pkg-containers.githubusercontent.com`, `mcr.microsoft.com`, `centralus.data.mcr.microsoft.com`) non sono in `container.REGISTRIES` e passano dal flusso di approvazione `egress` (come voluto: i registri container restano fuori dalla lista canonica). In `real-svc-voting-app/worker`, l'SDK .NET ha chiesto anche `dc.services.visualstudio.com` (telemetria) dentro `RUN`: passare `build-arg:DOTNET_CLI_TELEMETRY_OPTOUT=1` o lasciare che `egress` lo rifiuti evita il traffico non necessario.
4. **Esito sulla regola di decisione:** BuildKit rootless affiancato funziona in `11–16 s` per immagine (`0,4–1,5 GiB` picco cgroup, zero `--privileged`, `4/4` isolamento di rete). **Blocco aperto prima di `T3.B.25`:** richiede l'approvazione del proprietario sulle opzioni oltre `container.UNPRIVILEGED` (`--user 1000:1000`, `--cap-add SETUID --cap-add SETGID`, rimozione di `no-new-privileges`, `--security-opt seccomp=unconfined`, più `--security-opt apparmor=unconfined` su host AppArmor, e `--oci-worker-no-process-sandbox`).
