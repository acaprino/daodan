# Skaffold

Strumento di build e deploy continuo per applicazioni Kubernetes con profili multi-ambiente (`skaffold.yaml`): Daodan lo esegue offline nel container per renderizzare la configurazione base e ogni profilo senza costruire immagini né collegarsi a un cluster, e per leggere gli artefatti che Skaffold risolve, legati ai moduli che li costruiscono fino allo Step 8.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Profilo Kubernetes completo (base e profili renderizzati offline, artefatti, workload, porte collegati ai moduli fino allo Step 8)** |
| **Capacità** | Lettura ⚠️ (solo nomi profili) · Modello container ✅ · Comandi box — · Restore — · Indice S6 — · Runtime/Test S7 — · Step 8 ✅ (`profile_flows`/`app_view`) |
| **Sito ufficiale** | [skaffold.dev](https://skaffold.dev/) · [github.com/GoogleContainerTools/skaffold](https://github.com/GoogleContainerTools/skaffold) |
| **Versione fissata** | `2.25.0` (binario statico Linux amd64 con SHA-256, sotto la sorgente `profiles@daodan/premap/v1`) |
| **File trigger** | File `skaffold*.{yaml,yml}` con `apiVersion: skaffold/...`, con o senza `profiles:` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Renderizza la base (profilo `default`, senza `-p`) e ogni profilo, con Kustomize/Helm su `PATH`; `skaffold diagnose --yaml-only` dà la configurazione effettiva con gli artefatti | `profiles` (`tool: "skaffold"`, `units`, `images`, `ports`, `services`, `service_ports`, `service_targets`, `configmaps`, `env_keys`, `artifacts` con `image`, `context`, `dockerfile`) |
| **8 · `assemble_graph`** | Host (`profile_flows.summary`/`deployment`, `app_view`) | Lega ogni artefatto al modulo che contiene il suo Dockerfile (altrimenti a quello con più file nel contesto) e ogni workload al modulo che costruisce la sua immagine | `profiles[].artifacts/workloads/services`; `deployments` della vista con `profile` |

## Comandi eseguiti da Daodan

- **Step 4 — Base e ogni profilo** (offline, `SKAFFOLD_UPDATE_CHECK=false SKAFFOLD_COLLECT_METRICS=false`, `.env` mascherati; `-p <prof>` assente per la base):
  ```sh
  skaffold render --verbosity=error --offline=true --digest-source=none \
    -f <fname> [-p <prof>] --output=/tmp/daodan-skaffold.yaml >/dev/null \
    && cat /tmp/daodan-skaffold.yaml \
    && { printf '\036skaffold-diagnose\n' && skaffold diagnose --yaml-only -f <fname> [-p <prof>] 2>/dev/null || true; }
  ```
  L'uscita del render passa da `--output` per scartare il banner di Skaffold; la riga `\x1eskaffold-diagnose` (`DIAGNOSED`) separa il render dalla configurazione effettiva, i cui contesti assoluti (`/work/...`) diventano relativi alla radice. Un `diagnose` che fallisce lascia valido il render.
- **Fallback statico**: nessuno (PyYAML legge i file `skaffold*.yaml` solo per verificare `apiVersion` e raccogliere i nomi dei profili).

## File nel codice di Daodan

- [`daodan/core/premap/profiles.py`](../../daodan/core/premap/profiles.py): pin `SKAFFOLD` `2.25.0`, `_skaffold_commands`, `DIAGNOSED`, `_artifacts`, parser dei manifest e mascheramento segreti.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["profiles"]` (installa `skaffold`, `kustomize` e `helm` sullo stesso `PATH`).
- [`daodan/core/profile_flows.py`](../../daodan/core/profile_flows.py) (`deployment`, `_module_of`, `image_name`), [`visual.py`](../../daodan/core/visual.py), [`app_view.py`](../../daodan/core/app_view.py): consumo in Step 8.

## Limiti, sicurezza e gap noti

1. **Artefatti alla radice senza Dockerfile**: un artefatto Jib o Buildpacks con contesto alla radice del progetto non si lega a nessun modulo (la radice è il progetto intero); in `bank-of-anthos` restano così `balancereader`, `ledgerwriter`, `transactionhistory`.
2. **File trattenuti come segreti**: un profilo che chiede un file che lo snapshot non legge perché contiene un valore generato (`source_files.is_forbidden`, es. `jwt-secret.yaml`) è `model_failed` (in `bank-of-anthos`: `development`).
3. **Dipendenze remote**: profili che richiamano chart Helm o basi Kustomize remoti falliscono offline (`model_failed`).
4. **Un solo entry file**: configurazioni multi-modulo sono aggregate e renderizzate dal `skaffold.yaml` principale (preferendo la radice).
5. **Sicurezza**: telemetria e update-check spenti, parsing YAML con limite `1.000.000` nodi, chiavi sensibili in `ConfigMap` sostituite con `"<masked>"`, nessun `command_files` o `starts` emesso.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_profiles.py`](../../tests/test_codebase_map_premap_profiles.py), [`tests/test_codebase_map_profiles_flows.py`](../../tests/test_codebase_map_profiles_flows.py), [`tests/test_real_k8s_profiles.py`](../../tests/test_real_k8s_profiles.py).
- Prove reali ([benchmarks/project-model/README.md](../../benchmarks/project-model/README.md#profili-kubernetes-a-55-7-dicembre-2026)): `bank-of-anthos` (`db35fea9`) — base e 7 profili renderizzati; in `production` e `staging` gli artefatti `contacts`, `frontend`, `userservice` e i loro workload sono legati ai moduli omonimi, con 6 Service e i workload che scelgono; `development` resta `model_failed` (`jwt-secret.yaml`). `GoogleContainerTools/skaffold` `v2.25.0` `examples/getting-started` — nessun `profiles:`: la base si renderizza (Pod `getting-started`) e l'artefatto `skaffold-example` si lega al modulo del Dockerfile. [Risultato](../../benchmarks/tool-coverage/results/k8s-profiles.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-S9JXb71ExKwoFKS7ScbHeX)
