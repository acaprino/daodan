# Kustomize

Kustomize is the Kubernetes tool that builds manifests from bases and overlays (`kustomization.yaml`). Family:
[Kubernetes profiles](families/kubernetes-profiles.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | container model in step 4; profiles in step 8. No static reading, command nodes, restore, step 5 index or step 7 run |
| Official site | [kustomize.io](https://kustomize.io/) · [github.com/kubernetes-sigs/kustomize](https://github.com/kubernetes-sigs/kustomize) |
| Pinned version | `5.8.3`, static Linux amd64 archive with its SHA-256: `KUSTOMIZE` in `daodan/core/premap/profiles.py` |
| Trigger files | `kustomization.yaml`, `kustomization.yml`, `Kustomization` (`KUSTOMIZE_NAMES`); a file whose first document is `kind: Component` is skipped |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | container, `phase: "execute"` | builds each folder that holds a kustomization; also the renderer Skaffold calls from `PATH` | `profiles` facts with `tool: "kustomize"`, profile the folder's name (`default` at the root); `config` as the family |
| 8 `assemble_graph` | host | as the [family](families/kubernetes-profiles.md#what-a-profile-contributes-to-the-map) | as the family |

## Commands Daodan runs

Step 4, from the root of the copy, once per folder; folders with `overlays` in their path come first:

```sh
kustomize build <folder>
```

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

`kustomize build` writes its result at the end and has no option that reports progress. Its page lists no options: this
comes from the
[source of `5.8.3`](https://raw.githubusercontent.com/kubernetes-sigs/kustomize/kustomize/v5.8.3/kustomize/commands/build/build.go).

## Code

- [`daodan/core/premap/profiles.py`](../../../daodan/core/premap/profiles.py): `KUSTOMIZE`, `KUSTOMIZE_NAMES`,
  `_kustomize_commands`, `MAX_KUSTOMIZE`.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["profiles"]`.
- `PROJECT_FILES` of [`daodan/core/premap/profiles.py`](../../../daodan/core/premap/profiles.py): step 1 collects
  `Kustomization`, a name without extension.
- [`daodan/core/profile_flows.py`](../../../daodan/core/profile_flows.py),
  [`daodan/core/app_view.py`](../../../daodan/core/app_view.py): step 8.

## Limits and known gaps

- **Cap.** At most `MAX_KUSTOMIZE` (30) kustomizations per project; beyond it, one `model_partial` gap gives the
  number skipped. Overlays are kept before bases.
- **Remote resources.** A base or a manifest that is not in the copy fails the build: `model_failed`.
- **Ports.** A workload's ports are the `containerPort` values its manifest writes; a workload that declares none
  has only the ports of its Service.
- **Images and modules.** Kustomize does not say which module builds an image; see [Skaffold](skaffold.md).
- **No static reading of overlays.** `profiles-files` skips every folder that holds a kustomization.

## Tests

- [`tests/test_codebase_map_premap_profiles.py`](../../../tests/test_codebase_map_premap_profiles.py),
  [`tests/test_codebase_map_profiles_flows.py`](../../../tests/test_codebase_map_profiles_flows.py),
  [`tests/test_real_k8s_profiles.py`](../../../tests/test_real_k8s_profiles.py).
- Real-project measure: [`benchmarks/project-model/`](../../../benchmarks/project-model/kubernetes-profiles.md), result
  [`k8s-profiles.json`](../../../benchmarks/tool-coverage/results/k8s-profiles.json).
