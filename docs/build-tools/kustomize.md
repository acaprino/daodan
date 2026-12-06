# Kustomize

Strumento nativo di personalizzazione Kubernetes tramite overlay (`kustomization.yaml`): Daodan lo esegue offline nel container per espandere basi e overlay in manifest concreti e come renderer su `PATH` per Skaffold.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura — · Modello container ✅ · Comandi box — · Restore — · Indice S6 — · Runtime/Test S7 — |
| **Sito ufficiale** | [kustomize.io](https://kustomize.io/) · [github.com/kubernetes-sigs/kustomize](https://github.com/kubernetes-sigs/kustomize) |
| **Versione fissata** | `5.8.3` (archivio statico Linux amd64 con SHA-256, sotto la sorgente `profiles@daodan/premap/v1`) |
| **File trigger** | `kustomization.yaml`, `kustomization.yml`, `Kustomization` (escluso `kind: Component`; sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Espande ogni overlay/base in YAML Kubernetes concreto e serve come renderer invocato da `skaffold render` | `profiles` (`tool: "kustomize"`, `units`, `images`, `services`, `configmaps`, `env_keys`) |
| **8 · `assemble_graph`** | Host (`profile_flows`, `flows`, `app_view`) | Scopa archi e route per profilo e segnala divergenze tra overlay (es. `dev` vs `prod`) | Filtri e divergenze di profilo nella mappa |

## Comandi eseguiti da Daodan

- **Step 4 — Build offline per ogni cartella con kustomization** (priorità alle cartelle `overlays/` prima di `base/`):
  ```sh
  kustomize build <folder>
  ```
- **Fallback statico**: nessuno per overlay Kustomize (`profiles-files` legge staticamente solo `ConfigMap` Kubernetes grezzi fuori da cartelle Kustomize/Helm).

## File nel codice di Daodan

- [`daodan/core/premap/profiles.py`](../../daodan/core/premap/profiles.py): pin `KUSTOMIZE` `5.8.3`, `_kustomize_commands`, parser dei manifest renderizzati e mascheramento segreti.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["profiles"]` (installa `kustomize` in `/daodan/state/tools/bin/kustomize` accanto a `helm` e `skaffold`).
- [`daodan/core/profile_flows.py`](../../daodan/core/profile_flows.py), [`flows.py`](../../daodan/core/flows.py), [`app_view.py`](../../daodan/core/app_view.py): consumo dei fatti `profiles` in Step 8.

## Limiti, sicurezza e gap noti

1. **Tetto 30 kustomization**: oltre `MAX_KUSTOMIZE = 30` emette `model_partial` (gli overlay hanno priorità sulle basi).
2. **`Kustomization` senza estensione**: è riconosciuto in `KUSTOMIZE_NAMES`, ma non è in `file-formats.json` `manifests` (entra solo se sotto una cartella `profiles/`).
3. **Risorse remote**: basi o manifest remoti falliscono offline (`model_failed`); `kind: Component` viene saltato.
4. **Sicurezza**: parsing YAML limitato a `1.000.000` nodi, chiavi sensibili in `ConfigMap` mascherate (`"<masked>"`), `.env` mascherati (`blind=True`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_profiles.py`](../../tests/test_codebase_map_premap_profiles.py), [`tests/test_codebase_map_profiles_flows.py`](../../tests/test_codebase_map_profiles_flows.py).
- Prova reale ([benchmarks/project-model/README.md](../../benchmarks/project-model/README.md#risultati-misurati-t2f2-1-dicembre-2026-corsa-modal-ap-kixjwhvtvhn3uys4tbqpch)): `bank-of-anthos` — 5 overlay (`frontend`, `accounts-db`, `ledgerwriter`, `iac`) renderizzati in 0,14–0,19 s ciascuno.
