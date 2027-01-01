# Helm

Helm is the package manager and template engine for Kubernetes (`Chart.yaml` with values files). Family:
[Kubernetes profiles](families/kubernetes-profiles.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | container model in step 4; profiles in step 8. No static reading, command nodes, restore, step 5 index or step 7 run |
| Official site | [helm.sh](https://helm.sh/) · [github.com/helm/helm](https://github.com/helm/helm) |
| Pinned version | `4.3.2`, static Linux amd64 archive with its SHA-256: `HELM` in `daodan/core/premap/profiles.py` |
| Trigger files | every `Chart.yaml`. Values files: `values-*.{yaml,yml}` beside the chart, and every `.yaml` or `.yml` directly in the chart's `values/`, `env/` or `environments/` folder (`VALUES_FOLDERS`) |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | container, `phase: "execute"` | renders each chart with its defaults and once per values file; subcharts taken from the project are packed first | `profiles` facts with `tool: "helm"`, profile `<chart folder>:default` or `<chart folder>:<values name>`; `config` as the family |
| 8 `assemble_graph` | host | as the [family](families/kubernetes-profiles.md#what-a-profile-contributes-to-the-map) | as the family |

## Commands Daodan runs

All in step 4, from the root of the copy.

- A chart with its defaults, and with one values file:

  ```sh
  helm template daodan <chart_dir>
  helm template daodan <chart_dir> -f <values_file>
  ```

- A chart whose dependencies all have `repository: file://` (in `Chart.yaml`, or in `requirements.yaml` beside
  it): the chart and those subcharts are copied, layout kept, to `/tmp/daodan-helm` (`HELM_COPY`), so the copy of
  the project stays as it is:

  ```sh
  rm -rf /tmp/daodan-helm && mkdir -p <parent> && cp -r <path> /tmp/daodan-helm/<path> [&& ...] \
    && helm dependency build --skip-refresh /tmp/daodan-helm/<chart_dir> >&2 \
    && helm template daodan /tmp/daodan-helm/<chart_dir> [-f <values_file>]
  ```

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[`helm template`](https://helm.sh/docs/helm/helm_template/) writes its result at the end, and
[`helm dependency build`](https://helm.sh/docs/helm/helm_dependency_build/) prints messages for people.

## Code

- [`daodan/core/premap/profiles.py`](../../../daodan/core/premap/profiles.py): `HELM`, `_helm_commands`,
  `_local_dependencies`, `_helm_template`, `VALUES_FOLDERS`, `MAX_HELM_VALUES`.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["profiles"]`.
- [`daodan/core/profile_flows.py`](../../../daodan/core/profile_flows.py),
  [`daodan/core/app_view.py`](../../../daodan/core/app_view.py): step 8.

## Limits and known gaps

- **Remote dependencies.** A chart with at least one dependency that is not `file://` is rendered as it is, with
  no `helm dependency build`. If Helm refuses it, the profile is `model_failed`.
- **Required values.** A chart that requires a value with no default is `model_failed` with Helm's error.
- **Cap.** At most `MAX_HELM_VALUES` (30) chart and values combinations per project; beyond it, one
  `model_partial` gap gives the number skipped.
- **Images and modules.** A chart does not say which module builds an image. A workload is tied to a module only
  through a Skaffold artifact of the same profile fact ([Skaffold](skaffold.md)).
- **Templates are not read statically.** `profiles-files` skips chart folders and every `templates/` folder.

## Tests

- [`tests/test_codebase_map_premap_profiles.py`](../../../tests/test_codebase_map_premap_profiles.py),
  [`tests/test_codebase_map_profiles_flows.py`](../../../tests/test_codebase_map_profiles_flows.py),
  [`tests/test_real_k8s_profiles.py`](../../../tests/test_real_k8s_profiles.py).
- Real-project measure: [`benchmarks/project-model/`](../../../benchmarks/project-model/kubernetes-profiles.md), result
  [`k8s-profiles.json`](../../../benchmarks/tool-coverage/results/k8s-profiles.json).
