# Skaffold

Strumento di build e deploy continuo per applicazioni Kubernetes con profili multi-ambiente (`skaffold.yaml`): Daodan lo esegue offline nel container per renderizzare i manifest di ogni profilo dichiarato senza costruire immagini né collegarsi a un cluster.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura ⚠️ (solo nomi profili) · Modello container ✅ · Comandi box — · Restore — · Indice S6 — · Runtime/Test S7 — |
| **Sito ufficiale** | [skaffold.dev](https://skaffold.dev/) · [github.com/GoogleContainerTools/skaffold](https://github.com/GoogleContainerTools/skaffold) |
| **Versione fissata** | `2.25.0` (binario statico Linux amd64 con SHA-256, sotto la sorgente `profiles@daodan/premap/v1`) |
| **File trigger** | File `skaffold*.{yaml,yml}` con `apiVersion: skaffold/...` e almeno una voce in `profiles:` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Renderizza ogni profilo Skaffold offline (usando Kustomize/Helm presenti su `PATH`) per sapere quali servizi, immagini e config esistono per profilo | `profiles` (`tool: "skaffold"`, `units`, `images`, `services`, `configmaps`, `env_keys`) |
| **8 · `assemble_graph`** | Host (`profile_flows`, `flows`, `app_view`) | Confronta i profili (es. `development` vs `production`) per scopare archi esclusivi e divergenze di flusso | Filtri e divergenze di profilo nella mappa |

## Comandi eseguiti da Daodan

- **Step 4 — Rendering per ogni profilo dichiarato** (offline, `SKAFFOLD_UPDATE_CHECK=false SKAFFOLD_COLLECT_METRICS=false`, `.env` mascherati):
  ```sh
  skaffold render --verbosity=error --offline=true --digest-source=none \
    -f <fname> -p <prof> --output=/tmp/daodan-skaffold.yaml >/dev/null \
    && cat /tmp/daodan-skaffold.yaml
  ```
  (L'uscita passa da `--output` su file temporaneo per scartare il banner stdout di Skaffold.)
- **Fallback statico**: nessuno (PyYAML legge i file `skaffold*.yaml` solo per verificare `apiVersion` e raccogliere i nomi dei profili).

## File nel codice di Daodan

- [`daodan/core/premap/profiles.py`](../../daodan/core/premap/profiles.py): pin `SKAFFOLD` `2.25.0`, `_skaffold_commands`, parser manifest Kubernetes e mascheramento segreti.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["profiles"]` (installa `skaffold`, `kustomize` e `helm` sullo stesso `PATH`).
- [`daodan/core/profile_flows.py`](../../daodan/core/profile_flows.py), [`flows.py`](../../daodan/core/flows.py), [`app_view.py`](../../daodan/core/app_view.py): consumo dei fatti `profiles` in Step 8.

## Limiti, sicurezza e gap noti

1. **Richiede `profiles:` espliciti**: un `skaffold.yaml` senza sezione `profiles:` non lancia nessun comando.
2. **Dipendenze remote**: profili che richiamano chart Helm o basi Kustomize remoti falliscono offline (`model_failed`).
3. **Un solo entry file**: configurazioni multi-modulo vengono aggregate e renderizzate dal `skaffold.yaml` principale (preferendo la radice).
4. **Sicurezza**: telemetria e update-check spenti, parsing YAML con limite `1.000.000` nodi, chiavi sensibili in `ConfigMap` sostituite con `"<masked>"`, nessun `command_files` o `starts` emesso.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_profiles.py`](../../tests/test_codebase_map_premap_profiles.py), [`tests/test_codebase_map_profiles_flows.py`](../../tests/test_codebase_map_profiles_flows.py).
- Prova reale ([benchmarks/project-model/README.md](../../benchmarks/project-model/README.md#risultati-misurati-t2f2-1-dicembre-2026-corsa-modal-ap-kixjwhvtvhn3uys4tbqpch)): `bank-of-anthos` — profili `development` (59 doc, 9 workload) e `production` (18 doc, 6 workload) renderizzati in 0,46–0,47 s.
