# Profile mechanisms on the corpus

## Question

Which mechanisms do real projects use to declare how the system is installed or started in more than one way
(profiles, overlays, several files), and which of them deserve a reader in Daodan?

## Component

- `daodan/core/premap/profiles.py`: the profiles of Skaffold, Kustomize and Helm, the `ConfigMap` overrides across
  Kubernetes folders, and the `profile_mechanism_not_supported` gap for the mechanisms left out.
- `daodan/core/premap/compose.py`: several Compose files and Compose profiles.

The decision is in the ADR
[Read deployment profiles offline with their official tools](../../docs/adr/2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md).

## Method

- **Corpus:** the 66 public repositories that `examples/*/source.json` pinned at the time of the measure, each at its
  commit, and the 45 synthetic fixtures of `tests/fixtures/benchmarks/project-model/fixtures/`.
- **Script:** [`modal_profiles.py`](modal_profiles.py) `--mode corpus` clones the repositories in parallel on Modal
  and counts the mechanisms from the files. It reads manifests as data (`daodan.core.premap.compose.file_services`,
  PyYAML `SafeLoader`, `xml.etree.ElementTree`, `tomllib`, `json`), with no regular expression on a manifest.
- **Rerun:**

  ```sh
  modal run benchmarks/project-model/modal_profiles.py --mode corpus \
      --out benchmarks/project-model/results/profile-mechanisms.json
  ```

- **Check in the repository:** [`test_profile_mechanisms.py`](test_profile_mechanisms.py) reads the results file and
  asserts the counts and the rule below.

## Decision rule

- Kubernetes manifests, Kustomize and Skaffold always enter: they are the acceptance case of following a flow across
  groups ([map model](../../docs/concepts/map-model.md#following-a-flow-across-groups)), Bank of Anthos.
- Any other mechanism that installs or starts the system enters when at least 3 real projects of the corpus declare
  it.
- A mechanism under 3 stays a declared gap, with its count.
- A mechanism of the build or of the configuration inside one app is outside the scope of deployment profiles,
  whatever its count.

## Result

Modal run `ap-I7IPyTk0p7CxQWExfBYyTs`, measured on 2026-12-01 (the date is not in the results file),
[`results/profile-mechanisms.json`](results/profile-mechanisms.json): 66 of 66 repositories and 45 of 45 fixtures
scanned, no error.

| Mechanism | Real projects (of 66) | Fixtures (of 45) | Outcome | Examples |
| --- | --- | --- | --- | --- |
| `compose_multi_files` (several Compose files in one folder) | 13 | 0 | Enters (at least 3) | `full-stack-fastapi`, `hoppscotch`, `mealie`, `otel-demo`, `polar`, `voting-app` |
| `k8s_any_manifests` | 8 | 0 | Enters (always) | `bank-of-anthos`, `quarkus-super-heroes`, `robot-shop`, `gin-vue-admin` |
| `k8s_multi_dir_manifests` | 4 | 0 | Enters (at least 3) | `bank-of-anthos`, `gin-vue-admin`, `quarkus-super-heroes`, `robot-shop` |
| `compose_profiles` (`services.*.profiles`) | 4 | 0 | Enters (at least 3) | `hoppscotch` (8 profiles), `polar` (`monitoring`, `sqs`), `umami` (`clickhouse`, `postgres`), `voting-app` (`seed`) |
| `helm_chart` (`Chart.yaml`) | 4 | 0 | Enters (at least 3) | `kuvasz`, `opengist`, `quarkus-super-heroes` (39 charts), `robot-shop` |
| `helm_overlay_values` (`values-*.yaml`) | 1 | 0 | Counted with `helm_chart` | `quarkus-super-heroes` (72 files) |
| `kustomize` (`kustomization.yaml`) | 2 | 0 | Enters (always) | `bank-of-anthos` (73 files), `tududi` (1 file) |
| `skaffold`, `skaffold_profiles` | 1, 1 | 0 | Enters (always) | `bank-of-anthos` (13 files) |
| `terraform_tfvars` (`*.tfvars`) | 1 | 0 | Declared gap (under 3) | `bank-of-anthos` |
| `cmake_presets` (`CMakePresets.json`) | 0 | 1 | Declared gap (under 3) | none |
| `cargo_features` | 7 | 1 | Outside the scope | `atuin`, `hoppscotch`, `lldap` |
| `spring_profiles` | 5 | 0 | Outside the scope, declared gap | `jhipster-sample`, `spring-petclinic`, `mall` |
| `maven_profiles` | 4 | 1 | Outside the scope | `jhipster-sample`, `quarkus-super-heroes`, `spring-petclinic` |

## Limits

- The corpus of `examples/` has grown since the measure: the counts are those of the 66 repositories of the results
  file, not of the corpus as it is.
- The count says that a project declares a mechanism, not that the mechanism works: that is
  [profile-tools.md](profile-tools.md).
