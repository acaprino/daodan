# Kustomize

Strumento nativo di personalizzazione Kubernetes tramite overlay (`kustomization.yaml`): Daodan lo esegue offline nel container per espandere basi e overlay in manifest concreti, e come renderer su `PATH` per Skaffold; ne ricava workload, immagini, porte e Service, collegati ai moduli fino allo Step 8.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Profilo Kubernetes completo (rendering offline di basi e overlay, porte, workload, Service collegati fino allo Step 8)** |
| **Capacità** | Lettura — · Modello container ✅ · Comandi box — · Restore — · Indice S6 — · Runtime/Test S7 — · Step 8 ✅ (`profile_flows`/`app_view`) |
| **Sito ufficiale** | [kustomize.io](https://kustomize.io/) · [github.com/kubernetes-sigs/kustomize](https://github.com/kubernetes-sigs/kustomize) |
| **Versione fissata** | `5.8.3` (archivio statico Linux amd64 con SHA-256, sotto la sorgente `profiles@daodan/premap/v1`) |
| **File trigger** | `kustomization.yaml`, `kustomization.yml`, `Kustomization` (registrato in `file-formats.json` `manifests`; escluso `kind: Component`; sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Espande ogni overlay/base in YAML Kubernetes concreto e serve come renderer di `skaffold render` | `profiles` (`tool: "kustomize"`, `units`, `images`, `ports`, `services`, `service_ports`, `service_targets`, `configmaps`, `env_keys`) |
| **8 · `assemble_graph`** | Host (`profile_flows.summary`/`deployment`, `app_view`) | Separa archi e route per overlay; porta workload, porte e Service di ogni profilo nell'envelope | `profiles[].workloads/services`; `deployments` della vista con `profile` |

## Comandi eseguiti da Daodan

- **Step 4 — Build offline per ogni cartella con kustomization** (priorità alle cartelle `overlays/` prima di `base/`):
  ```sh
  kustomize build <folder>
  ```
- **Fallback statico**: nessuno per overlay Kustomize (`profiles-files` legge staticamente solo `ConfigMap` Kubernetes grezzi fuori da cartelle Kustomize/Helm).

## File nel codice di Daodan

- [`daodan/core/premap/profiles.py`](../../daodan/core/premap/profiles.py): pin `KUSTOMIZE` `5.8.3`, `_kustomize_commands`, parser dei manifest (`_parse_k8s_manifests`: porte dei container, porte dei Service, workload scelti dal `selector` secondo la regola di Kubernetes) e mascheramento segreti.
- [`daodan/formats/data/file-formats.json`](../../daodan/formats/data/file-formats.json): `Kustomization` fra i `manifests`.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["profiles"]` (installa `kustomize` accanto a `helm` e `skaffold`).
- [`daodan/core/profile_flows.py`](../../daodan/core/profile_flows.py), [`visual.py`](../../daodan/core/visual.py), [`app_view.py`](../../daodan/core/app_view.py): consumo in Step 8.

## Limiti, sicurezza e gap noti

1. **Tetto 30 kustomization**: oltre `MAX_KUSTOMIZE = 30` emette `model_partial` (gli overlay hanno priorità sulle basi); `bank-of-anthos` ne ha 52.
2. **File trattenuti come segreti**: un manifest che lo snapshot non legge perché contiene un valore generato (`source_files.is_forbidden`, es. `jwt-secret.yaml` con una chiave) manca nel container, e l'overlay che lo usa è `model_failed`.
3. **Risorse remote**: basi o manifest remoti falliscono offline (`model_failed`); `kind: Component` viene saltato.
4. **Porte dichiarate**: le porte dei container sono quelle che il manifest scrive (`containerPort`); un servizio che non le dichiara ha solo le porte del suo Service.
5. **Moduli**: Kustomize non dice quale modulo costruisce un'immagine; il collegamento arriva dagli artefatti Skaffold dello stesso profilo.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_profiles.py`](../../tests/test_codebase_map_premap_profiles.py), [`tests/test_codebase_map_profiles_flows.py`](../../tests/test_codebase_map_profiles_flows.py), [`tests/test_real_k8s_profiles.py`](../../tests/test_real_k8s_profiles.py).
- Prova reale ([benchmarks/project-model/README.md](../../benchmarks/project-model/README.md#profili-kubernetes-a-55-7-dicembre-2026)): `bank-of-anthos` (`db35fea9`) — 27 overlay renderizzati, 19 con i workload scelti dai Service, 6 anche con le porte dei container (es. `accounts-db` `development`: porta `5432`, Service `5432 → 5432` su `accounts-db`); gli overlay `iac/` che chiedono `jwt-secret.yaml` restano `model_failed`. [Risultato](../../benchmarks/tool-coverage/results/k8s-profiles.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-S9JXb71ExKwoFKS7ScbHeX)
