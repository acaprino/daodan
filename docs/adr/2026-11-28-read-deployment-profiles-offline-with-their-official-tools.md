# Read deployment profiles offline with their official tools

- **Status:** Accepted
- **Date:** 2026-11-28 (tools adopted 2026-12-01; remote Helm dependencies rejected 2026-12-07)

## Context

The same project can deploy in several shapes: Compose profiles, Kustomize overlays, Skaffold profiles, Helm values
files. Bank of Anthos, the acceptance case, points one ConfigMap at different addresses in its standard and its
monolithic deployment, so a flow differs by profile. The owner decided that the graph shows every possible profile,
read by the official tools as a source of the build model. Reading these formats by hand would reimplement each tool's
merging and templating.

## Decision

- Profiles are rendered by the official tools, as static Linux binaries pinned by version and SHA-256, inside Daodan's
  container with no network (`phase: "execute"`), and never run project code: `docker-compose` 5.6.1
  (`--profile <p> config --format json`), `kustomize` 5.8.3, `skaffold` 2.25.0 (`render --offline=true`), `helm`
  4.3.2 (`template`). The source is `premap/profiles.py` (rank `model`) and `premap/compose.py`; each output becomes
  `profiles` facts `{profile, declared_in, tool, units, config}`.
- A tool's failure is a `model_failed` gap; nothing is read in its place.
- Kubernetes/Kustomize and Skaffold always enter (the acceptance case). Any other mechanism enters only when at least
  three real corpus projects declare it; below that it is a `profile_mechanism_not_supported` gap with the count
  (`*.tfvars`, `CMakePresets.json`, Spring's `application-<profile>` files). Maven profiles and Cargo features are
  build or application configuration, not deployment.
- Same-named ConfigMaps in distinct Kubernetes folders are read as data (PyYAML nodes, rank `reader`) and recorded as
  `tool: "kubernetes"` profiles.
- Helm builds only local `file://` subcharts, offline (`helm dependency build --skip-refresh`). Chart dependencies from
  remote repositories are not fetched and stay `model_failed`.
- Kustomize overlays and Helm chart/value combinations are capped at 30 each (`MAX_KUSTOMIZE`, `MAX_HELM_VALUES`); the
  rest is a gap with the count.

## Alternatives considered

- `helm dependency build` for remote chart repositories: rejected; every chart host would need an approval and the
  render would no longer be offline.
- Hand-written readers of the formats: rejected by the golden rule.

## Consequences

- An umbrella chart with remote dependencies renders nothing; the person sees the gap.
- A file the snapshot withholds as a secret can make a profile fail (`development` of Bank of Anthos).
- A new mechanism needs a corpus count first, then a measurement of its official tool in the container.

## Evidence

- [`benchmarks/project-model/`](../../benchmarks/project-model/README.md): [profile mechanisms on the corpus](../../benchmarks/project-model/profile-mechanisms.md),
  [official profile tools in the container](../../benchmarks/project-model/profile-tools.md),
  [Kubernetes profiles down to the modules](../../benchmarks/project-model/kubernetes-profiles.md)
- [`daodan/core/premap/profiles.py`](../../daodan/core/premap/profiles.py) module docstring
- [`docs/reference/build-tools/helm.md`](../reference/build-tools/helm.md), [`docs/reference/build-tools/skaffold.md`](../reference/build-tools/skaffold.md),
  [`docs/reference/build-tools/docker-compose.md`](../reference/build-tools/docker-compose.md)
- [`tests/test_real_k8s_profiles.py`](../../tests/test_real_k8s_profiles.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Carry flows as references to map entities, one per entry point, and leave grouping by outcome to a model](2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md)
