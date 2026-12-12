# Official profile tools in the container

## Question

Can the official tools that resolve profiles (`docker-compose`, `kustomize`, `skaffold`, `helm`) run in a closed
container, without a cluster and without running project code, and give output Daodan can read as data?

## Component

- `daodan/core/container_runner.py`: `TOOLS["compose"]` and `TOOLS["profiles"]`, the pinned binaries the container
  receives.
- `daodan/core/premap/profiles.py` (`KUSTOMIZE`, `SKAFFOLD`, `HELM`: URL and SHA-256 of each release) and
  `daodan/core/premap/compose.py` (`DOWNLOAD`).

The decision is in the ADR
[Read deployment profiles offline with their official tools](../../docs/adr/2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md).

## Method

- **Tools:** the official static Linux x86-64 binaries, verified by SHA-256: `docker-compose` 5.6.1, `kustomize`
  5.8.3, `skaffold` 2.25.0, `helm` 4.3.2.
- **Projects:** `bank-of-anthos` (`db35fea9`), `voting-app`, `umami`, `hoppscotch`, `kuvasz`,
  `quarkus-super-heroes`, each at the commit pinned in `examples/`.
- **Script:** [`modal_profiles.py`](modal_profiles.py) `--mode tools` with
  [`profile_tools_driver.py`](profile_tools_driver.py). Each of the 24 probes runs one tool in a Docker container
  inside a Modal Sandbox VM: `buildpack-deps:noble`, `--network none`, `--cap-drop ALL`,
  `--security-opt no-new-privileges`, `--user 65534:65534`, `--memory 1g`, the repository mounted read-only.
- **Rerun:**

  ```sh
  modal run benchmarks/project-model/modal_profiles.py --mode tools \
      --out benchmarks/project-model/results/profile-tools-probe.json
  ```

## Decision rule

A tool is adopted when both hold:

1. its official static binary runs in the container with no external host, in at most 60 s and 1 GB of memory for a
   project;
2. its output is YAML or JSON that PyYAML or `json` reads, and it gives, for each profile, the workloads or
   services, the images and the configuration (`env`, `ConfigMap`). On Bank of Anthos it must cover the Skaffold and
   Kustomize profiles and the difference between `kubernetes-manifests/` and `src/ledgermonolith/config.yaml`.

A tool that fails without the network, needs a live Kubernetes cluster, or runs a plugin or code of the project stays
a declared gap.

## Result

Modal run `ap-KiXjWHVTvhn3uyS4TBQPCH`, measured on 2026-12-01 (the date is not in the results file),
[`results/profile-tools-probe.json`](results/profile-tools-probe.json). All four tools are adopted. Of the 24 probes
20 exit with 0; the 4 that fail name their cause on standard error. No probe takes more than 0.65 s.

| Tool | Download / binary | Probes | Exit codes | Time | What the output gives |
| --- | --- | --- | --- | --- | --- |
| `docker-compose` 5.6.1 | 31.16 / 31.16 MB | `voting-app`: base and `--profile seed` | 0, 0 | 0.17 to 0.18 s | 5 services, then 6 with `seed` |
| | | `umami`: base, `clickhouse`, `postgres` | 0, 0, 0 | 0.16 to 0.18 s | 1 service, then 3 and 2, with their `env` keys |
| | | `hoppscotch`: base, `default`, `default-no-db` | 0, 1, 1 | 0.17 to 0.19 s | base: 0 services; the two profiles fail with `env file /work/.env not found` |
| `kustomize` 5.8.3 | 4.83 / 12.82 MB | `bank-of-anthos`: 5 `kustomize build` (two `frontend` overlays, `accounts-db`, `ledgerwriter` base, one `iac` overlay) | 0 on 5 of 5 | 0.14 to 0.19 s | 2 to 7 YAML documents each: `Deployment` or `StatefulSet`, `Service`, `ConfigMap`, `envFrom` |
| `skaffold` 2.25.0 | 121.81 / 121.81 MB | `bank-of-anthos`: `diagnose --yaml-only` for the base, `development`, `production` | 0 on 3 of 3 | 0.21 to 0.65 s | 13 Skaffold modules, the artifacts and images of each profile |
| | | `bank-of-anthos`: `render --verbosity=error --offline=true --digest-source=none --output=<file>` for the base, `development`, `production` | 0 on 3 of 3 | 0.24 to 0.47 s | base: 0 documents; `development`: 59 documents, 9 workloads, `service-api-config`; `production`: 18 documents, 6 workloads, 5 of them with the `cloud-sql-proxy` sidecar |
| `helm` 4.3.2 | 19.43 / 63.24 MB | `kuvasz`: `helm template` | 0 | 0.17 s | 8 documents, 2 workloads, 1 `ConfigMap` |
| | | `quarkus-super-heroes/rest-heroes`: `-f values-native.yaml`, `-f values-java25.yaml` | 0, 0 | 0.18 to 0.19 s | 8 documents each; images `:native-latest` and `:java25-latest` |
| | | `quarkus-super-heroes`: the umbrella chart; `rest-heroes` without a values file | 1, 1 | 0.17 s | the umbrella chart misses its dependencies offline; `rest-heroes` needs a values file (`nil pointer evaluating interface {}.ports`) |

`skaffold render` needs `kustomize` on the `PATH` and writes to `--output`.

**Bank of Anthos, standard and monolith (`boa_configs` in the results file).** `kubernetes-manifests/config.yaml` and
`src/ledgermonolith/config.yaml` both declare the `ConfigMap` `service-api-config`, with different values for
`TRANSACTIONS_API_ADDR`, `BALANCES_API_ADDR` and `HISTORY_API_ADDR`: `ledgerwriter:8080`, `balancereader:8080` and
`transactionhistory:8080` against `ledgermonolith-service.c.[PROJECT_ID].internal:8080`. No profile tool gives this
difference: Daodan reads same-named `ConfigMap` documents in distinct Kubernetes folders as data
(`FILES_READER` of `daodan/core/premap/profiles.py`).

## Limits

- The probes mount the whole repository. In the product the snapshot can withhold a file a profile needs
  ([kubernetes-profiles.md](kubernetes-profiles.md), `development` of Bank of Anthos).
- A failing probe is a `model_failed` gap in the product; the probe itself records only the exit code and the message.
- A Helm chart with remote dependencies renders nothing offline.
