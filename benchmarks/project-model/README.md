# Project Model Benchmarks

## Esplorazione dell'app avviata (`T3.B.21`)

Misura su container Docker reale (`docker 29.10.0` dentro una VM Sandbox di Modal, `experimental_options={"vm_runtime": True}`) attraverso l'intera pipeline di Daodan (`snapshot.read_project`, step 3–8 con `pipeline.run(..., run_commands="preselected")` e `container.find_engine()`, poi `visual.build_envelope`, `visual.validate_envelope` e `app_view.graph`).

### Parametri e comando

- **Driver:** [`modal_engine.py`](modal_engine.py) + [`engine_explore_driver.py`](engine_explore_driver.py)
- **Politica di rete:** durante i passi 3–6 e la fase di preparazione di `run_and_observe`, gli host di toolchain/installazione (`github.com`, `codeload.github.com`, `objects.githubusercontent.com`, `release-assets.githubusercontent.com`, `nodejs.org`, `mise.jdx.dev`, ecc.) ricevono risposta `"once"` via protocollo App (`DAODAN_ANSWERS=app`); gli host applicativi esterni chiesti dall'app ricevono `"no"`, così compaiono esplicitamente nelle lacune senza aprire la rete verso le API esterne.
- **Comandi di riproduzione:**
  ```powershell
  modal run benchmarks/project-model/modal_engine.py --case sveltekit-realworld \
      --out benchmarks/project-model/results/explore/sveltekit-realworld.json

  modal run benchmarks/project-model/modal_engine.py --case sveltekit-realworld \
      --commit ce36ca4f4c2484781514393de06d12502c4afd71 \
      --out benchmarks/project-model/results/explore/sveltekit-realworld-ce36ca4f.json
  ```

### Risultati misurati (`sveltekit-realworld`, `pnpm@10.20.0`, 1 dicembre 2026)

| Caso | Commit | Corsa Modal | Durata | `starts` (`pnpm`) | `entry_points` | Pagine / Controlli premuti | `assemble_graph.routes.observed` | Frecce `observed` (`app_view`) | Lacune principali |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `sveltekit-realworld` (commit pinnato in `examples/sveltekit-realworld/source.json`) | `df79670804` | `ap-wR4UreMwWuSZMSrJ9vKBR7` | 119,7 s | `pnpm run dev` (`package.json#scripts.dev`) | `noir: 17`, `sveltekit`: `model_failed` | 0 / 0 | 0 | 0 | `restore_failed` (`ERR_PNPM_BROKEN_LOCKFILE`, chiave duplicata `devalue@5.8.1:` a riga 656:3 nel lockfile upstream introdotta da Dependabot PR #205 `ec8552fee0`), `app_not_started` (`vite: not found`), `file_withheld` (`.npmrc`) |
| `sveltekit-realworld` (ultimo commit con `pnpm-lock.yaml` integro, 16 s prima del PR #205) | `ce36ca4f4c` | `ap-eiV5LEHWAkpq5PLEXXrQ53` | 150,8 s | `pnpm run dev` (`package.json#scripts.dev`) | `noir: 17`, `sveltekit: 12` (`svelte-kit sync` verde) | 3 (`/`, `/login`, `/register`) / 16 premuti (21 totali, 0 falliti) | **2** (`* POST /login`, `* POST /register`) | **2** (`directory:src/routes -> directory:src/routes/login observed`, `directory:src/routes -> directory:src/routes/register observed`) | `approval_required` (`code.ionicframework.com:80`, `fonts.googleapis.com:80`, `demo.productionready.io:80`), API esterna `https://api.realworld.show/api` irraggiungibile (`[500]` `TypeError: fetch failed` in `src/lib/api.js:17`), `login_not_passed` (2/3 pagine), `calls_unmapped` (7 script Svelte), `file_withheld` (`.npmrc`) |

### Catena verificata su `ce36ca4f4c` (`results/explore/sveltekit-realworld-ce36ca4f.json`)

1. **Riconoscimento e pre-mappa (`recognize_stack`, `find_modules`):** 9 tecnologie, 5 tool (`nodejs`, `pnpm`, `prettier`, `typescript`, `vite`); 1 unità (`realworld.svelte.dev`), toolchain `node 20` (`.nvmrc`) e `pnpm 10.20.0` (`package.json`); comando di avvio dichiarato `["pnpm", "run", "dev"]` in `package.json#scripts.dev`.
2. **Ingressi e chiamate statiche (`find_entry_points`, `link_calls`):** `svelte-kit sync` nel container (con `node 20.20.2` via `mise` e `pnpm 10.20.0` via `corepack`) estrae 12 rotte SvelteKit accanto alle 17 di Noir; `stylesheet` indicizza 43/43 file, `scip-typescript` (`svelte2tsx@0.7.64`) indicizza 18/18 JS e 24/24 Svelte in 8,8 s.
3. **Esplorazione dell'app (`run_and_observe`):** `pnpm run dev` risponde su `http://localhost:5173/`; Playwright visita `/`, `/login` e `/register`, compila i form e preme `"Sign in"` (`POST /login`) e `"Sign up"` (`POST /register`).
4. **Arco osservato in `assemble_graph` e nell'involucro (`visual.build_envelope`, `app_view.graph`):**
   - `links["routes"] == {"offered": 0, "called": 0, "linked": 0, "observed": 2}`.
   - Entrambi gli archi (`* POST /login` -> `src/routes/login/+page.server.js::load`, `* POST /register` -> `src/routes/register/+page.server.js::load`) portano `origin: "osservato"`, `confidence: "observed"`, `grades: ["observed"]`, controllo e richiesta sanitizzata.
   - `visual.validate_envelope` supera la convalida (`120` entità, `107` relazioni, `10` flussi); `app_view.graph` disegna 2 frecce `status: "observed"` tra `directory:src/routes` e `directory:src/routes/login` / `directory:src/routes/register`.

### Limiti emersi dalla misura

- **Lockfile upstream corrotto su `df79670804`:** il commit fissato in `examples/sveltekit-realworld/source.json` contiene `devalue@5.8.1:` duplicato alle righe 653 e 656 di `pnpm-lock.yaml`; Daodan mantiene correttamente `--frozen-lockfile` e segnala `restore_failed` con la causa esatta di `pnpm`.
- **Source map Svelte / sorgente del clic:** Vite dev serve 7 script `.svelte` senza source map (`calls_unmapped`); dopo il `500` provocato dall'API esterna irraggiungibile, il primo file con source map eseguito nel clic è `src/routes/+error.svelte`, che diventa l'estremo `from` dei due archi osservati.
- **Copertura lato server su Vite ESM SSR:** il registratore risponde ai segnali `SIGUSR2` (nessuna lacuna `call_tree_not_recorded`), ma `server_sites` resta `0` sotto Vite ESM SSR (limite già misurato in `T3.B.18`).
- **API esterna (`api.realworld.show`):** su Node 20 `undici` fallisce la connessione al DNS bloccato dal container (`TypeError: fetch failed` in `app-0.log`, `src/lib/api.js:17`), mentre le risorse HTTP del browser su `code.ionicframework.com`, `fonts.googleapis.com` e `demo.productionready.io` producono la lacuna strutturata `approval_required`.

## Electron su un workspace: `actual` (`T3.B.16.1`, 5 dicembre 2026)

```powershell
modal run benchmarks/project-model/modal_engine.py --fixture examples/actual --pilot electron \
    --out benchmarks/project-model/results/explore/engine-electron-actual.json
```

Corsa `ap-PZJYM78YGb6i2VjulvhNxk`, 426,3 s, [`results/explore/engine-electron-actual.json`](results/explore/engine-electron-actual.json): l'app di `packages/desktop-electron` resta `not_started`, con `build_failed`. `yarn run build` in quella cartella esce con 1: `index.ts(15,38): error TS6305`, i tipi di `packages/loot-core` non sono costruiti. L'esplorazione costruisce la sola cartella dell'avvio (`dynamic/app.py`, `builds.get(root)`), non i pacchetti del workspace da cui dipende. Nessuna correzione è scritta: è un caso solo, e la misura sul banco qui sotto dice quanti progetti hanno la stessa causa.

## L'avvio di ogni progetto del banco (non ancora misurato)

```powershell
modal run benchmarks/project-model/modal_engine.py --corpus --parallel 8 \
    --out benchmarks/project-model/results/explore/corpus-starts.json
```

Ogni progetto di `examples/` passa dal prodotto come con `--case`, in una VM sua (4 CPU, 16 GB, al più 60 minuti); `--only a,b` ne sceglie alcuni. Parametri da provare: `--parallel`. La regola di decisione su che cosa conta come «parte» fuori da `web` e `webview` è del proprietario e non è ancora scritta; nessuna corsa è stata fatta.

## Meccanismi di profilo sul corpus (`T2.F.1`, 1 dicembre 2026)

Scansione parallela su Modal (`ap-I7IPyTk0p7CxQWExfBYyTs`, driver [`modal_profiles.py`](modal_profiles.py) `--mode corpus`) di tutti i **66** repository pubblici in `examples/*/source.json` (al commit pinnato) e delle **45** fixture sintetiche in `tests/fixtures/benchmarks/project-model/fixtures/`, usando `daodan.core.premap.compose.file_services` e parser dati (`PyYAML SafeLoader`, `xml.etree.ElementTree`, `tomllib`, `json`; nessuna regex sui manifest).

- **Comando di riproduzione:**
  ```powershell
  modal run benchmarks/project-model/modal_profiles.py --mode corpus \
      --out benchmarks/project-model/results/profile-mechanisms.json
  ```
- **Regola di decisione (`T1.C.14` + `docs/specs/architettura.md`, «Seguire un flusso attraverso i gruppi»):**
  - Entrano sempre (caso di accettazione Bank of Anthos): **Kubernetes/Kustomize** e **Skaffold**.
  - Ogni altro meccanismo di installazione/avvio del sistema entra se dichiarato da almeno **3** progetti reali del corpus (`examples/`); gli altri restano lacune dichiarate con il conteggio.

| Meccanismo | Progetti reali (`examples/`, su 66) | Fixture (su 45) | Esito per `T2.F.2`–`T2.F.3` | Progetti rappresentativi |
| --- | --- | --- | --- | --- |
| `compose_multi_files` (più file Compose nella stessa cartella) | **13** | 0 | **Entra** (`>= 3`, `docker-compose config`) | `full-stack-fastapi`, `hoppscotch`, `mealie`, `otel-demo`, `polar`, `voting-app` |
| `k8s_any_manifests` / `k8s_multi_dir_manifests` | **8** / **4** | 0 | **Entra** (spec + `>= 3`) | `bank-of-anthos` (`kubernetes-manifests/`, `src/ledgermonolith/`, `extras/`), `quarkus-super-heroes`, `robot-shop`, `gin-vue-admin` |
| `compose_profiles` (`services.*.profiles`) | **4** | 0 | **Entra** (`>= 3`, `docker-compose --profile <p> config`) | `hoppscotch` (8 profili), `polar` (`monitoring`, `sqs`), `umami` (`clickhouse`, `postgres`), `voting-app` (`seed`) |
| `helm_chart` (`Chart.yaml`; `values-*.yaml`: 1) | **4** (1 con overlay `values-*.yaml`) | 0 | **Entra in `T2.F.2`** (`>= 3` chart; si decide dopo misura `helm template`) | `kuvasz`, `opengist`, `quarkus-super-heroes` (39 chart, 72 `values-*.yaml`), `robot-shop` |
| `kustomize` (`kustomization.yaml`) | **2** | 0 | **Entra** (spec) | `bank-of-anthos` (73 file), `tududi` (1 file) |
| `skaffold` / `skaffold_profiles` | **1** / **1** | 0 | **Entra** (spec) | `bank-of-anthos` (13 file; `development`, `staging`, `production`, `production-fwi`, `production-fwi-ingress`, `init-db-*`) |
| `terraform_tfvars` (`*.tfvars`) | **1** | 0 | **Lacuna dichiarata** (`< 3`) | `bank-of-anthos` |
| `cmake_presets` (`CMakePresets.json`) | **0** | 1 | **Lacuna dichiarata** (`< 3`) | — |
| `cargo_features` / `spring_profiles` / `maven_profiles` | **7** / **5** / **4** | 1 / 0 / 1 | **Fuori ambito distribuzione / lacuna** (build o configurazione interna all'app; `maven_profiles` già segnalato da `build_units.py:401`) | `jhipster-sample`, `spring-petclinic`, `quarkus-super-heroes`, `atuin` |

- **Prova nel repository:** [`test_profile_mechanisms.py`](test_profile_mechanisms.py) verifica [`results/profile-mechanisms.json`](results/profile-mechanisms.json).

## Strumenti ufficiali dei profili nel container (`T2.F.2`)

### Regola di decisione (scritta prima della misura)

Ogni strumento ufficiale (`docker-compose` `v5.6.1` già fissato, `kustomize`, `skaffold`, `helm`) gira in un container Docker reale dentro VM Sandbox Modal (`modal_profiles.py --mode tools`), senza eseguire codice del progetto, dietro proxy chiuso (zero rete necessaria in fase `execute`, salvo verifica esplicita se lo strumento la chiede):
- **Si adotta** in `T2.F.3` se: (1) il binario ufficiale statico linux-x64 gira nel container di Daodan con **0 host esterni richiesti** (o soli host già canonici) in `<= 60 s` e `<= 1 GB` RAM per progetto; (2) produce output strutturato YAML/JSON leggibile con `PyYAML`/`json` che espone i carichi (`units`/servizi), le immagini e la configurazione (`env` / `ConfigMap`) di ciascun profilo, coprendo su Bank of Anthos (`db35fea9`) sia i profili Skaffold/Kustomize sia il confronto fra `kubernetes-manifests/` e `src/ledgermonolith/config.yaml`.
- **Resta lacuna dichiarata** qualunque strumento che fallisca in container senza rete, richieda un cluster Kubernetes vivo o esecuzione di plugin/codice del progetto.

### Risultati misurati (`T2.F.2`, 1 dicembre 2026, corsa Modal `ap-KiXjWHVTvhn3uyS4TBQPCH`)

Tutte le 24 prove girano in container Docker reale (`buildpack-deps:noble`, `--network none`, `--cap-drop ALL`, `--security-opt no-new-privileges`, `--user 65534:65534`, `--memory 1g`, repo montato `:ro`), con i 4 binari ufficiali statici verificati per SHA-256 e **0 richieste di rete**.

| Strumento (versione) | Peso download / binario | Progetto / comando | Esito (`rc`) | Tempo | Output estratto | Decisione |
| --- | --- | --- | --- | --- | --- | --- |
| `docker-compose` `5.6.1` | 31,16 / 31,16 MB | `voting-app` base vs `--profile seed` | `0` / `0` | 0,17 / 0,18 s | 5 → 6 servizi (`seed` aggiunto) | **Adottato** (già in `TOOLS["compose"]`) |
| `docker-compose` `5.6.1` | 31,16 / 31,16 MB | `umami` base vs `clickhouse` / `postgres` | `0` / `0` / `0` | 0,17–0,18 s | 1 → 3 (`clickhouse`) / 2 (`postgres`) servizi e `env` | **Adottato** |
| `docker-compose` `5.6.1` | 31,16 / 31,16 MB | `hoppscotch` `--profile default` | `1` | 0,18 s | `env file /work/.env not found` → lacuna `model_failed` | **Adottato** (lacuna pulita) |
| `kustomize` `5.8.3` | 4,83 / 12,82 MB | `bank-of-anthos` (5 overlay `frontend`, `accounts-db`, `ledgerwriter`, `iac`) | `0` (5/5) | 0,14–0,19 s | 2–7 doc YAML per overlay, `Deployment`/`StatefulSet`, `Service`, `ConfigMap`, `envFrom` | **Adottato** |
| `skaffold` `2.25.0` | 121,81 / 121,81 MB | `bank-of-anthos` `diagnose --yaml-only` (`default`, `development`, `production`) | `0` (3/3) | 0,21–0,65 s | 13 moduli Skaffold, lista artefatti/immagini per profilo | **Adottato** |
| `skaffold` `2.25.0` (+ `kustomize` in `PATH`) | 121,81 MB | `bank-of-anthos` `render --verbosity=error --offline=true --digest-source=none --output=<tmp>` (`development` / `production`) | `0` / `0` | 0,47 / 0,46 s | `development`: 59 doc, 9 workload (`accounts-db`, `ledger-db`, `loadgenerator`, 6 servizi) + `service-api-config`; `production`: 18 doc, 6 workload con sidecar `cloud-sql-proxy` | **Adottato** (richiede `kustomize` in `PATH` e `--output`) |
| `helm` `4.3.2` | 19,43 / 63,24 MB | `kuvasz` (`helm template`), `quarkus-super-heroes/rest-heroes` (`-f values-native.yaml` vs `values-java25.yaml`) | `0` (3/3); `1` su chart umbrella con dipendenze esterne | 0,17–0,19 s | 8 doc YAML, immagini distinte (`:native-latest` vs `:java25-latest`), `ConfigMap` e `env`; dipendenze mancanti offline → lacuna `model_failed` | **Adottato** |

- **Divergenza Kubernetes standard vs monolitico di Bank of Anthos (`boa_configs` in `results/profile-tools-probe.json`):** `kubernetes-manifests/config.yaml` e `src/ledgermonolith/config.yaml` dichiarano entrambi il `ConfigMap` `service-api-config` con indirizzi diversi per `TRANSACTIONS_API_ADDR`, `BALANCES_API_ADDR` e `HISTORY_API_ADDR` (`ledgerwriter:8080` / `balancereader:8080` / `transactionhistory:8080` vs `ledgermonolith-service.c.[PROJECT_ID].internal:8080`). Riconoscere i `ConfigMap` omonimi in cartelle Kubernetes distinte è una regola generica del modello Kubernetes (`k8s_multi_dir_manifests`: 4/66 progetti).
- **Artefatto completo:** [`results/profile-tools-probe.json`](results/profile-tools-probe.json) (prodotto da [`profile_tools_driver.py`](profile_tools_driver.py)).



## Profili Kubernetes a 5/5 (7 dicembre 2026)

### Parametri e regola di decisione (scritta prima della misura)

- **Parametri:** Helm `4.3.2`, Kustomize `5.8.3`, Skaffold `2.25.0` nel container di Daodan (`TOOLS["profiles"]`), offline; i moduli sono quelli di `module_derive.derive` sullo stesso snapshot.
- **Passa** se: Skaffold renderizza la base senza `-p` e ogni profilo, e lega ad almeno i moduli `contacts`, `frontend`, `userservice` di `bank-of-anthos` gli artefatti con Dockerfile e i workload che li eseguono (`production` e `staging`); un `skaffold.yaml` senza `profiles:` dà il profilo `default` col suo artefatto; Kustomize dà su `bank-of-anthos` almeno 10 overlay con i workload scelti dai Service e almeno 3 con le porte dei container; Helm costruisce offline i subchart `file://` e renderizza i file values, con porte di container e Service.
- **Comando:** `modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_k8s_profiles.py -q" --report benchmarks/tool-coverage/results/k8s-profiles.json`.

### Risultati misurati (corsa Modal `ap-S9JXb71ExKwoFKS7ScbHeX`, 5/5 prove)

| Strumento | Progetto | Esito |
| --- | --- | --- |
| Skaffold | `bank-of-anthos` `db35fea9` | base e 7 profili; in `production`/`staging` gli artefatti e i workload `contacts`, `frontend`, `userservice` legati ai moduli omonimi, 6 Service con i workload scelti. `development` è `model_failed`: chiede `iac/.../jwt-secret.yaml`, che lo snapshot trattiene come segreto (in `T2.F.2`, col repository montato intero, rendeva 59 doc). Gli artefatti Jib con contesto alla radice (`balancereader`, `ledgerwriter`, `transactionhistory`) non si legano a un modulo. |
| Skaffold | `GoogleContainerTools/skaffold` `v2.25.0`, `examples/getting-started` | senza `profiles:`: base renderizzata (Pod `getting-started`), artefatto `skaffold-example` legato al modulo del Dockerfile. |
| Kustomize | `bank-of-anthos` `db35fea9` | 27 overlay renderizzati (tetto 30 su 52), 19 con i workload scelti dai Service, 6 anche con le porte dei container (es. `accounts-db`: `5432`). |
| Helm | `linkerd/linkerd2` `stable-2.14.10` (`charts/`, `viz/charts/`) | subchart `file://../partials` costruiti offline (`Chart.yaml` e `requirements.yaml`); `linkerd-viz` col default e con `values-ha.yaml`; `linkerd-control-plane` resta `model_failed` per il certificato che il chart pretende. |
| Helm | `elastic/cloud-on-k8s` `v2.16.0` (`deploy/`) | `eck-operator`: porta `9443`, Service `elastic-operator-webhook` `443 → 9443` che sceglie `elastic-operator`. |

- **Valutato, non adottato:** `helm dependency build` per i repository di chart remoti (ogni host andrebbe approvato; il render non sarebbe più offline). Le dipendenze remote restano `model_failed`.
- **Artefatto:** [`../tool-coverage/results/k8s-profiles.json`](../tool-coverage/results/k8s-profiles.json), prova [`tests/test_real_k8s_profiles.py`](../../tests/test_real_k8s_profiles.py).
