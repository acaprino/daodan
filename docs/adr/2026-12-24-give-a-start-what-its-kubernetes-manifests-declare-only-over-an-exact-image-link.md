# Give a start what its Kubernetes manifests declare, only over an exact image link

- **Status:** Accepted
- **Date:** 2026-12-24

## Context

A manifest can be the only place that says on which port a service answers and which variables it needs. In the
[first measure of the start recipe](../../benchmarks/start-recipe/README.md#result) the missing port stopped five image
starts. All five are in Bank of Anthos, and three of them have their port in the manifests alone.

Daodan already read the manifests with Skaffold, Kustomize and Helm, for the map. Three things were lost: the values of
the variables, the artifacts of a Skaffold profile whose rendering fails, and every ConfigMap of a project as soon as one
of them held a connection address with a password.

The map ties a workload to a module by the last word of its image name. That is enough to draw a line. It is not enough
to hand a program a port and an environment.

## Decision

The owner's direction of 23 and 24 December 2026: Kubernetes is a general source, with no exception for one project, and
a secret is always supplied by the person.

### The link

A container of a manifest belongs to a start when the project itself declares, for one build, both the image name and
what is built:

- **Skaffold**: an artifact of `skaffold diagnose`, with its Dockerfile and context, or, for a Jib build, its module,
  which a Maven or Gradle start runs.
- **Docker Compose**: a service with both `build` and `image`.

The name in the manifest, without its tag or digest, must equal the declared one. Part of a name proves nothing. A
name built from two places, or a Dockerfile one file builds under two names, links nothing. One Dockerfile over two
contexts is two builds.

**Example.** The shop's `skaffold.yaml` builds the image `web` from `web/Dockerfile`, and a Deployment runs `web`. The
start of `web/Dockerfile` gets that container's port. A second Deployment runs `registry.example.com/shop/web`: nothing
in the project says that this is the same image, so Daodan takes nothing from it.

### The port

An image start that declares no port takes the one its containers answer on: the target of the Services that select the
workload, else the only `containerPort`. A target that no container declares, in a pod of several, says nothing. All linked containers must agree on one. The order is: the person, the start's
own declaration, Kubernetes, what the built image exposes.

**Example.** The shop's `web/Dockerfile` has no `EXPOSE`, and its Service sends traffic to `targetPort: 8080`. Daodan
plans the start on 8080 and shows it before the approval. If a second profile said 9090, the port would stay to verify.

### The variables

They are a third profile beside the CI and the example files, and the default only where neither gives a value. A name
with one value in every linked container is preselected. One with several is left to the person, with each value and
where it comes from, and so is one that a linked container does not get, or gets from a Secret. The values go into the
container of the image, never into the one where Daodan's tools run. A Compose start takes no variables from Kubernetes: its own file describes its surroundings.

A `configMapKeyRef` or `envFrom` is followed to the ConfigMap of the same rendering, else to the one of that name in the
project's manifests, when those agree on the value.

**Example.** The shop's Deployment sets `LOG_LEVEL=info` in one profile and `debug` in another, and `PORT=8080` in both.
`PORT` arrives chosen. `LOG_LEVEL` waits for the person, with the two values to choose from.

### What stays manual

- Everything a `Secret` gives.
- A value in clear that is a credential (`secret_mask.credential`): Daodan's detector finds it or cannot check it, it is
  an address with a password, or the last word of its variable's name, or of the name of a setting inside it, is one for
  credentials. An empty value, `true` and `false` are not credentials. The recipe holds the name alone.
- What only a cluster or an environment file knows: a pod's address, a value that comes from a tracked `.env` file, a
  ConfigMap that is not in the project or that differs between manifests.
- A file mounted from a Secret or a ConfigMap. The recipe says that it is missing, and the person can
  [supply it](2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md).

**Example.** The shop's ConfigMap holds `POSTGRES_PASSWORD: shop`. The value is weak, and the detector looks for strong
ones. The name ends in `PASSWORD`, so Daodan asks the person for it and puts the name alone in the start. The map keeps
showing the ConfigMap by the rule of [10 December](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md):
a weak value goes there as the project wrote it.

### Why a rule on names

The detector recognises the shape of a credential. The benchmark that keeps it precise makes it leave out short words,
which are common in ConfigMaps. In the reference corpus (`environment` of `examples/*/commands.json`, 14,474 entries,
2,325 marked `secret`):

| Rule | Secrets withheld | Others withheld |
| --- | --- | --- |
| The detector, on a strong invented value after each name | 278 | 70 distinct names |
| Last word of the name | 1,788 | 98 (0.8%) |
| Any word of the name | 1,874 | 331 (2.7%) |

A value withheld by mistake costs the person one field. The last word is the better trade: `TOKEN_EXPIRY_SECONDS` and
`PUB_KEY_PATH` stay readable. The field `secret` of the references judged the rule and is read by no product code.

### The measure, and what each outcome decides

Written on 24 December 2026, before any run. The projects of `examples/` with Kubernetes manifests are read by the
pre-map in Daodan's container, and each figure counts distinct projects.

1. A linked port or value that the reference of the project contradicts, even once: the link is wrong and is corrected
   before the merge.
2. A value the reference marks `secret` that is offered in clear: the same.
3. Links in Bank of Anthos alone: the reader stays, as the owner chose, and no further way to declare an image name is
   added. Names that differ only in their registry stay unlinked.
4. A start that ran before and stops with the new variables: they are offered and no longer preselected.

## Alternatives considered

- **The last word of the image name**, as the map does: `shop/web` and `other/web` would be one program.
- **A label, a folder or a workload with the module's name**: a convention, not a declaration.
- **A workload as a start of its own**: a start needs something Daodan can build. The build is already a start.
- **The image names a CI step pushes** (`docker/build-push-action`): a declaration too. It enters only if the measure
  finds projects that link in no other way.
- **Values from Kubernetes for a Compose start**: the addresses of a cluster would replace those of the services that
  Compose starts beside it.

## Consequences

- An address of another service, such as `ledger:8080`, does not answer in the container of a start. The start gets the
  value because a program often stops without it. It can still fail later.
- A project whose names do not match exactly gains nothing. The port stays to verify, as before.
- The recorded facts now hold the literal values of the manifests that pass the check, as they hold those of the CI.

## Evidence

- [`daodan/core/dynamic/deployment.py`](../../daodan/core/dynamic/deployment.py) (`containers`, `port`, `manual`),
  [`daodan/core/premap/profiles.py`](../../daodan/core/premap/profiles.py)
- [`tests/test_kubernetes_start.py`](../../tests/test_kubernetes_start.py)
- [`benchmarks/start-recipe`](../../benchmarks/start-recipe/README.md#result)

## Related

- [Build a start recipe before every start](2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md)
- [Read deployment profiles offline with their official tools](2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md)
- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
