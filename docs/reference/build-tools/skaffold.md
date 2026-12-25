# Skaffold

Skaffold builds and deploys Kubernetes applications from one file with named profiles (`skaffold.yaml`). Family:
[Kubernetes profiles](families/kubernetes-profiles.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static reading of profile names only; container model in step 4; profiles in step 8. No command nodes, restore, step 5 index or step 7 run |
| Official site | [skaffold.dev](https://skaffold.dev/) · [github.com/GoogleContainerTools/skaffold](https://github.com/GoogleContainerTools/skaffold) |
| Pinned version | `2.25.0`, static Linux amd64 binary with its SHA-256: `SKAFFOLD` in `daodan/core/premap/profiles.py` |
| Trigger files | a file named `skaffold*.yaml` or `skaffold*.yml` with a document whose `apiVersion` starts with `skaffold/`, with or without `profiles:` |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | container, `phase: "execute"` | renders the base configuration (profile `default`, no `-p`) and each named profile, then asks Skaffold for the effective configuration | `profiles` facts with `tool: "skaffold"`; `config` as the family, plus `artifacts`: each image Skaffold builds with its `context` and, for a Docker build, its `dockerfile`, both from the project's root |
| 8 `assemble_graph` | host | ties each artifact, and each workload that runs its image, to a module | as the [family](families/kubernetes-profiles.md#what-a-profile-contributes-to-the-map) |

## Commands Daodan runs

Step 4, in the folder of the entry file, with `SKAFFOLD_UPDATE_CHECK=false` and `SKAFFOLD_COLLECT_METRICS=false`,
once without `-p` and once per profile name:

```sh
skaffold render --verbosity=error --offline=true --digest-source=none \
  -f <file> [-p <profile>] --output=/tmp/daodan-skaffold.yaml >/dev/null \
  && cat /tmp/daodan-skaffold.yaml; code=$?
printf '\036skaffold-diagnose\n'
skaffold diagnose --yaml-only -f <file> [-p <profile>] 2>/dev/null
exit $code
```

The render goes through `--output` so that Skaffold's banner on stdout is dropped. The line `DIAGNOSED` separates
the render from the effective configuration. A `diagnose` that fails leaves the render valid, and a render that fails
leaves what the profile builds: its artifacts still enter `image_builds`
([what a start takes](families/kubernetes-profiles.md#what-a-start-takes-from-the-manifests)). An artifact whose
context lies outside the container's checkout (`/work`) is left out.

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

The [event API](https://skaffold.dev/docs/design/api/) is for `skaffold dev` and `skaffold debug`: its page lists `render`,
which Daodan runs, as not applicable. `diagnose` only prints the configuration.

## Code

- [`daodan/core/premap/profiles.py`](../../../daodan/core/premap/profiles.py): `SKAFFOLD`, `_skaffold_commands`,
  `DIAGNOSED`, `_artifacts`.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["profiles"]`.
- [`daodan/core/profile_flows.py`](../../../daodan/core/profile_flows.py): `_module_of`, `deployment`,
  `image_name`.

## Limits and known gaps

- **One entry file.** Profile names are collected from every Skaffold file, but all are rendered from one: the
  root `skaffold.yaml`, else the first Skaffold file at the root, else the first found.
- **Artifacts with no module.** An artifact with no Dockerfile whose context is the project's root (a Jib or
  Buildpacks build) is tied to no module on the map. `image_builds` keeps the module `jib.project` names, as a path.
- **Missing files and remote sources.** A profile that needs a file the copy does not hold, or a remote chart or
  base, is `model_failed`.
- **No commands, no starts.** The source states no command node and no start.

## Tests

- [`tests/test_codebase_map_premap_profiles.py`](../../../tests/test_codebase_map_premap_profiles.py),
  [`tests/test_codebase_map_profiles_flows.py`](../../../tests/test_codebase_map_profiles_flows.py),
  [`tests/test_real_k8s_profiles.py`](../../../tests/test_real_k8s_profiles.py).
- Real-project measure: [`benchmarks/project-model/`](../../../benchmarks/project-model/kubernetes-profiles.md), result
  [`k8s-profiles.json`](../../../benchmarks/tool-coverage/results/k8s-profiles.json).
