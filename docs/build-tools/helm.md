# Helm

Package manager e motore di template per Kubernetes (`Chart.yaml` + `values-*.yaml`): Daodan lo esegue offline nel container per renderizzare i manifest Kubernetes e ricavare profili, immagini, servizi e `ConfigMap` del progetto.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura — · Modello container ✅ · Comandi box — · Restore — · Indice S6 — · Runtime/Test S7 — |
| **Sito ufficiale** | [helm.sh](https://helm.sh/) · [github.com/helm/helm](https://github.com/helm/helm) |
| **Versione fissata** | `4.3.2` (archivio statico Linux amd64 con SHA-256, sotto la sorgente `profiles@daodan/premap/v1`) |
| **File trigger** | Ogni `Chart.yaml` + file fratelli `values-*.yaml` / `values-*.yml` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Renderizza i template Go del chart (default e per ogni `values-*`) senza cluster Kubernetes né rete | `profiles` (`tool: "helm"`, `units`, `images`, `services`, `configmaps`, `env_keys`) |
| **8 · `assemble_graph`** | Host (`profile_flows`, `flows`, `app_view`) | Usa i profili renderizzati per distinguere route, archi esclusivi di un profilo e divergenze tra ambienti | Filtri e divergenze di profilo nella mappa |

## Comandi eseguiti da Daodan

- **Step 4 — Rendering chart di default** (offline, nella radice del checkout, `.env` mascherati):
  ```sh
  helm template daodan <chart_dir>
  ```
- **Step 4 — Rendering per ogni overlay `values-*.{yaml,yml}`**:
  ```sh
  helm template daodan <chart_dir> -f <overlay_rel>
  ```
- **Fallback statico**: nessuno (i template Go non si leggono come YAML; `profiles-files` salta esplicitamente le cartelle Helm e `templates/`).

## File nel codice di Daodan

- [`daodan/core/premap/profiles.py`](../../daodan/core/premap/profiles.py): pin `HELM` `4.3.2`, `_helm_commands`, parser sicuro dei manifest Kubernetes (`_parse_k8s_manifests`) e mascheramento segreti (`_sanitize_value`).
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["profiles"]` (installa `helm`, `kustomize` e `skaffold` nello stesso container).
- [`daodan/core/profile_flows.py`](../../daodan/core/profile_flows.py), [`flows.py`](../../daodan/core/flows.py), [`app_view.py`](../../daodan/core/app_view.py): consumo dei fatti `profiles` in Step 8.

## Limiti, sicurezza e gap noti

1. **Tetto 30 combinazioni**: al massimo `MAX_HELM_VALUES = 30` coppie chart/values per repository (l'eccesso emette `model_partial`).
2. **Solo `values-*` fratelli**: i file values in sottocartelle annidate non vengono scoperti.
3. **Chart ombrello con dipendenze remote**: senza rete `helm template` fallisce (`model_failed`) se mancano i subchart già scaricati.
4. **Sicurezza YAML e segreti**: parsing safe limitato a `1.000.000` nodi contro alias bomb; le chiavi di `ConfigMap` con `password`/`secret`/`token`/`apikey` vengono sostituite con `"<masked>"`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_profiles.py`](../../tests/test_codebase_map_premap_profiles.py), [`tests/test_codebase_map_profiles_flows.py`](../../tests/test_codebase_map_profiles_flows.py).
- Prova reale ([benchmarks/project-model/README.md](../../benchmarks/project-model/README.md#risultati-misurati-t2f2-1-dicembre-2026-corsa-modal-ap-kixjwhvtvhn3uys4tbqpch)): `kuvasz` e `quarkus-super-heroes/rest-heroes` (`values-native.yaml` vs `values-java25.yaml`).
