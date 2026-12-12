# Kubernetes profiles down to the modules

## Question

Do the profiles rendered by Skaffold, Kustomize and Helm in Daodan's container reach the modules: the artifacts tied
to the module that builds them, the workloads to the module they run, with ports and Services?

## Component

`daodan/core/premap/profiles.py` (source `profiles`), with the binaries of `TOOLS["profiles"]` in
`daodan/core/container_runner.py` and the modules of `module_derive.derive` (`daodan/core/module_derive.py`) on the
same snapshot. The tools and their gaps are described in the
[Kubernetes profiles family](../../docs/reference/build-tools/families/kubernetes-profiles.md); the decision is in the
ADR [Read deployment profiles offline with their official tools](../../docs/adr/2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md).

## Method

- **Tools:** Helm 4.3.2, Kustomize 5.8.3, Skaffold 2.25.0, offline, in Daodan's container.
- **Projects:** `GoogleCloudPlatform/bank-of-anthos` (`db35fea9`), `GoogleContainerTools/skaffold` `v2.25.0`
  (`examples/getting-started`), `linkerd/linkerd2` `stable-2.14.10` (`charts/`, `viz/charts/`),
  `elastic/cloud-on-k8s` `v2.16.0` (`deploy/`).
- **Test:** [`tests/test_real_k8s_profiles.py`](../../tests/test_real_k8s_profiles.py), five tests.
- **Rerun:**

  ```sh
  modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_k8s_profiles.py -q" \
      --report benchmarks/tool-coverage/results/k8s-profiles.json
  ```

## Decision rule

The measure passes when all of these hold:

- Skaffold renders the base without `-p` and every profile, and on `bank-of-anthos` ties to at least the modules
  `contacts`, `frontend` and `userservice` the artifacts that have a Dockerfile and the workloads that run them, in
  `production` and `staging`.
- A `skaffold.yaml` without `profiles:` gives the profile `default` with its artifact.
- Kustomize gives on `bank-of-anthos` at least 10 overlays with the workloads their Services select, and at least 3
  with container ports.
- Helm builds `file://` subcharts offline and renders the values files, with container and Service ports.

## Result

Modal run `ap-S9JXb71ExKwoFKS7ScbHeX`, measured on 2026-12-07 (the date is not in the results file),
[`../tool-coverage/results/k8s-profiles.json`](../tool-coverage/results/k8s-profiles.json): 5 of 5 tests pass.

| Tool | Project | Outcome |
| --- | --- | --- |
| Skaffold | `bank-of-anthos` | The base and 7 profiles. In `production` the artifacts and the workloads of `contacts`, `frontend` and `userservice` are tied to the modules of the same name; 6 Services with the workloads they select. `development` is `model_failed`: it asks for a `jwt-secret.yaml` under `iac/` that the snapshot does not hold. |
| Skaffold | `skaffold`, `examples/getting-started` | No `profiles:`: the base is rendered (unit `getting-started`) and the artifact `skaffold-example` is tied to the module of its Dockerfile. |
| Kustomize | `bank-of-anthos` | 27 overlays rendered, 19 with the workloads their Services select, 6 of them also with container ports (`accounts-db`: `5432`). |
| Helm | `linkerd2` | `file://` subcharts built offline; `linkerd-viz` rendered with its default values and with the `ha` values file, `linkerd2-cni` with its default; container ports of `linkerd-viz`. |
| Helm | `cloud-on-k8s` | `eck-operator`: container port `9443`; Service `elastic-operator-webhook` `443` to `9443`, which selects `elastic-operator`. |

## Limits

- Daodan renders at most 30 kustomizations of a project (`MAX_KUSTOMIZE`); the rest is a gap with the count.
- On `bank-of-anthos` only the artifacts `contacts`, `frontend`, `userservice` and `e2e-tests` are tied to a module in
  `production`; the other artifacts of the profile are tied to none.
- `helm dependency build` for remote chart repositories is not used: every host would need an approval and the
  render would not be offline. A chart with remote dependencies stays `model_failed`.
- A file the snapshot withholds can make a profile fail (`development` above).
