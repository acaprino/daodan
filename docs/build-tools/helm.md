# Helm

Package manager e motore di template per Kubernetes (`Chart.yaml` + file values): Daodan lo esegue offline nel container per renderizzare i manifest di ogni chart (default e per ogni file values), subchart locali compresi, e ricavarne workload, immagini, porte, Service e `ConfigMap`, collegati ai moduli del grafo fino allo Step 8.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Profilo Kubernetes completo (rendering offline di values e subchart locali, porte, workload, immagini collegati ai moduli fino allo Step 8)** |
| **Capacità** | Lettura — · Modello container ✅ · Comandi box — · Restore — · Indice S6 — · Runtime/Test S7 — · Step 8 ✅ (`profile_flows`/`app_view`) |
| **Sito ufficiale** | [helm.sh](https://helm.sh/) · [github.com/helm/helm](https://github.com/helm/helm) |
| **Versione fissata** | `4.3.2` (archivio statico Linux amd64 con SHA-256, sotto la sorgente `profiles@daodan/premap/v1`) |
| **File trigger** | Ogni `Chart.yaml`; overlay: `values-*.{yaml,yml}` accanto al chart e ogni `*.{yaml,yml}` in `values/`, `env/`, `environments/` del chart (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Renderizza i template Go del chart (default e per ogni file values) senza cluster né rete; i subchart `file://` si impacchettano offline | `profiles` (`tool: "helm"`, `units`, `images`, `ports`, `services`, `service_ports`, `service_targets`, `configmaps`, `env_keys`) |
| **8 · `assemble_graph`** | Host (`profile_flows.summary`/`deployment`, `app_view`) | Lega ogni workload al modulo che costruisce la sua immagine; separa archi e flussi per profilo | `profiles[].workloads/services` nell'envelope; `deployments` della vista con `profile` |

## Comandi eseguiti da Daodan

- **Step 4 — Rendering chart di default** (offline, nella radice del checkout, `.env` mascherati):
  ```sh
  helm template daodan <chart_dir>
  ```
- **Step 4 — Rendering per ogni file values**:
  ```sh
  helm template daodan <chart_dir> -f <values_rel>
  ```
- **Step 4 — Chart con subchart locali** (ogni dipendenza `repository: file://`, in `Chart.yaml` o, per un chart `apiVersion: v1`, in `requirements.yaml`): il chart e i subchart si copiano in `/tmp/daodan-helm` con la loro disposizione (il checkout resta intatto), poi:
  ```sh
  helm dependency build --skip-refresh /tmp/daodan-helm/<chart_dir> >&2 \
    && helm template daodan /tmp/daodan-helm/<chart_dir> [-f <values_rel>]
  ```
- **Fallback statico**: nessuno (i template Go non si leggono come YAML; `profiles-files` salta le cartelle Helm e `templates/`).

## File nel codice di Daodan

- [`daodan/core/premap/profiles.py`](../../daodan/core/premap/profiles.py): pin `HELM` `4.3.2`, `_helm_commands`, `VALUES_FOLDERS`, `_local_dependencies` e `_helm_template`; parser dei manifest (`_parse_k8s_manifests`: porte dei container, porte dei Service, workload scelti dal `selector`) e mascheramento segreti.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["profiles"]` (installa `helm`, `kustomize` e `skaffold` nello stesso container).
- [`daodan/core/profile_flows.py`](../../daodan/core/profile_flows.py) (`summary`, `deployment`, `image_name`), [`visual.py`](../../daodan/core/visual.py), [`app_view.py`](../../daodan/core/app_view.py) (`_deployments`): consumo in Step 8.

## Limiti, sicurezza e gap noti

1. **Dipendenze remote**: `helm dependency build` in prepare è stato valutato e non adottato per i repository di chart remoti: ogni host andrebbe approvato a mano e il render non sarebbe più offline. Un chart con anche una sola dipendenza remota si renderizza com'è: senza i subchart già in `charts/` è `model_failed`.
2. **Valori obbligatori**: un chart che pretende un valore senza default (es. il certificato di `linkerd-control-plane`) dà `model_failed` con l'errore di Helm.
3. **Tetto 30 combinazioni**: al massimo `MAX_HELM_VALUES = 30` coppie chart/values per repository (l'eccesso emette `model_partial`).
4. **Workload senza immagine costruita**: si legano a un modulo solo le immagini di un artefatto Skaffold dello stesso profilo; un chart da solo non dice quale modulo costruisce l'immagine.
5. **Sicurezza YAML e segreti**: parsing safe limitato a `1.000.000` nodi; le chiavi di `ConfigMap` con `password`/`secret`/`token`/`apikey` diventano `"<masked>"`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_profiles.py`](../../tests/test_codebase_map_premap_profiles.py), [`tests/test_codebase_map_profiles_flows.py`](../../tests/test_codebase_map_profiles_flows.py), [`tests/test_real_k8s_profiles.py`](../../tests/test_real_k8s_profiles.py).
- Prove reali ([benchmarks/project-model/README.md](../../benchmarks/project-model/README.md#profili-kubernetes-a-55-7-dicembre-2026)): `linkerd/linkerd2` `stable-2.14.10` — i subchart `file://../partials` (in `Chart.yaml` e in `requirements.yaml`) si costruiscono offline; `linkerd-viz` si renderizza col default e con `values-ha.yaml`, con le porte di `metrics-api`, `prometheus`, `tap`, `tap-injector`, `web`; `elastic/cloud-on-k8s` `v2.16.0` — `eck-operator`: porta `9443`, Service `elastic-operator-webhook` `443 → 9443` che sceglie `elastic-operator`. [Risultato](../../benchmarks/tool-coverage/results/k8s-profiles.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-S9JXb71ExKwoFKS7ScbHeX)
- Prova precedente (`T2.F.2`): `kuvasz` e `quarkus-super-heroes/rest-heroes` (`values-native.yaml` vs `values-java25.yaml`).
