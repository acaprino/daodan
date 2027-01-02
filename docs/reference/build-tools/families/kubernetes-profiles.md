# Kubernetes profiles family

A deployment profile is one way the project is deployed: a Helm chart with a values file, a Kustomize overlay, a
Skaffold profile. Daodan reads each profile offline, with the tool that owns its format, and records what the
profile would deploy. Nothing is deployed: no cluster is contacted, no image is built or pulled
([ADR](../../../adr/2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md)).

Tools: [Helm](../helm.md), [Kustomize](../kustomize.md), [Skaffold](../skaffold.md). Two container tools are
listed with this family and differ from it: [Docker Compose](../docker-compose.md) and
[BuildKit](../buildkit.md); see [Docker Compose and BuildKit](#docker-compose-and-buildkit).

The problems met with these tools, the rule that holds today and the tests to run when one changes are in the
[tool playbook](../../tool-playbook.md#images-compose-and-kubernetes).

## How the family is recognised

`recognize_stack` does not gate these tools. `daodan/data/build-tools.json` names no source of this family, and a
pre-map source it does not name runs on every project (`BUILD_TOOLS`, `_chosen` in `daodan/core/premap/__init__.py`).
Each tool is triggered by its own files in the inventory; the cards list them.

## How the model is read in step 4

One pre-map source, `profiles` (`daodan/core/premap/profiles.py`, rank `model`), describes every command of the
three tools; `find_modules` runs them in one container run ([step 4](../../../architecture/steps/04-find-modules.md)).

- **Tools.** `TOOLS["profiles"]` in `daodan/core/container_runner.py` installs the three pinned static Linux amd64
  binaries, each checked by its SHA-256, into the run's tool folder, so Skaffold finds `kustomize` and `helm` on
  `PATH`.
- **Isolation.** Every command has `phase: "execute"` and runs on a
  [pre-map copy](../../../architecture/services/secrets-and-masking.md#container-environment-protection-and-output-masking).
  Environment files use placeholders except for empty values, boolean words and numbers of up to five digits.
- **Output.** `_parse_k8s_manifests` reads the rendered YAML as data: PyYAML nodes, nothing tagged is constructed,
  and a text that expands past `MAX_YAML_NODES` (1,000,000 nodes) through aliases and merge keys reads as empty.
- **Facts.** Each successful command with content becomes one `profiles` fact
  `{profile, declared_in, tool, units, config}`. `units` are the workloads (`Deployment`, `StatefulSet`,
  `DaemonSet`, `Job`, `CronJob`, `Pod`). `config` holds, where present:

  | Key | Content |
  | --- | --- |
  | `images` | the container images of each workload |
  | `ports` | the `containerPort` numbers each workload declares |
  | `services` | the names of the `Service` objects |
  | `service_ports` | per Service, each `port` with its `targetPort` and name |
  | `service_targets` | per Service, the workloads whose pod labels hold its whole selector |
  | `configmaps` | the `data` of each `ConfigMap`, with the secrets Daodan's detector finds masked; a value it cannot mask in place, as an address with a password, is `<masked>` whole |
  | `env_from` | per workload, the ConfigMaps and Secrets its containers name in `envFrom` |
  | `env_keys` | per workload, the names of its `env` variables |
  | `artifacts` | Skaffold only: the images it builds ([card](../skaffold.md)) |

A second source, `profiles-files` (rank `reader`, same file), reads tracked Kubernetes YAML outside Kustomize and
Helm folders on the host, as data. Where the same `ConfigMap` name carries different `data` in two folders, each
folder becomes a profile fact with `tool: "kubernetes"` and the `file:line` of every key (`config_lines`).

## What a start takes from the manifests

Beside the profiles, the two sources state facts that the starts read and the map does not
([ADR](../../../adr/2026-12-24-give-a-start-what-its-kubernetes-manifests-declare-only-over-an-exact-image-link.md)):

- `workload_containers`: each container of a workload with its `image`, the `ports` it answers on, its literal `env`,
  the names left to the person (`manual`, `secret` or `cluster`), the paths of the `files` mounted from a Secret, a ConfigMap
  or a projected volume (a folder, with a final `/`, where nobody names its files), the `config_files` among them with
  nothing from a Secret, and the `unread` configurations that the project does not
  hold.
- `image_builds`: the name a project file gives to an image it builds, with its `context`, `dockerfile` and `target` or,
  for Jib, its `module`. Skaffold's artifacts and the Compose services with both `build` and `image` state them.

A container or a Skaffold artifact whose image is not a valid reference is left out, and a `model_partial` gap names the
container. `initContainers` are not read.

`daodan/core/dynamic/deployment.py` joins the two where the names are equal without tag and digest and the start builds
the same Dockerfile over the same context. A Jib module is a start of Maven or Gradle. An image start that declares no
port gets the one its containers answer on, and the variables become the profile `kubernetes` of `dynamic.variables_of`.
A value that not every linked container gets is offered (`partial`) and never preselected.

The values reach the container of the image alone. Those of a Jib module reach its process, which shares the container
with Daodan's tools as every process start does.

**Example.** The shop's `skaffold.yaml` builds `web` from `web/Dockerfile`, and a Deployment runs `web` behind a Service
whose `targetPort` is 8080. The list of commands shows port 8080 for `web/Dockerfile`, and `LOG_LEVEL=info` chosen from
«Kubernetes». `DB_PASSWORD` comes from a Secret: the list asks the person for it.

The files are named by the `items` of the volume, else by the keys of the Secret or of the ConfigMap that the project
holds, `binaryData` included. The person [supplies them](../../../adr/2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md)
from the App. Daodan never takes their content from a manifest.

**Example.** The same Deployment mounts a Secret in `/keys` with `items: [{key: jwt.pub, path: public.pem}]`. The list
shows `/keys/public.pem` with «Scegli il file». The chosen file is in the container when the app starts.

A Service's `targetPort` counts before `containerPort`, which Kubernetes treats as information. In a pod of several
containers a numeric target counts only for the container that declares it, and a target that none declares leaves the
port to verify. A Service of another namespace selects nothing where both state one.

## Dependencies, index and run

The family restores no dependency, has no language to index in step 5 and starts none of its workloads in step 7. Remote chart
repositories and remote Kustomize bases are not fetched; a profile that needs one fails to render.

## What a profile contributes to the map

`assemble_graph` reads the `profiles` facet of `premap.json` (`daodan/core/profile_flows.py`;
[step 8](../../../architecture/steps/08-assemble-graph.md)).

- **Deployments.** `summary` and `deployment` put each profile in the envelope with its workloads (images, ports),
  its Services (ports, selected workloads) and its artifacts. An artifact is tied to the module that holds its
  Dockerfile, else to the module with most files in its context; a workload is tied to the module whose artifact
  has the same image name. The App shows them per profile (`_deployments` in `daodan/core/app_view.py`).
- **Links per profile.** Where a call has several best handlers and the profiles choose among them by
  configuration (`configmaps`, `env`) or by active units, the call gets one edge per profile
  (`resolve_route_by_profiles`). An edge that touches a unit present in only some profiles of a tool is scoped to
  those profiles (`exclusive_unit_profiles`, `edge_exclusive_profiles`; tools in `FULL_STACK_TOOLS`).
- **Flow divergences.** `divergences` lists the points where the steps of a flow fork across profiles.

Meanings are in [the map model](../../../concepts/map-model.md) and
[flows and links](../../../concepts/flows-and-links.md).

## Shared gaps

| Gap | Cause |
| --- | --- |
| `model_failed` | a command of a tool exited non-zero; the gap names the file, the tool, the profile and the last 400 characters of its error (or the exit code) |
| `model_partial` | a tool has more commands than its cap (Kustomize `MAX_KUSTOMIZE`, Helm `MAX_HELM_VALUES`, both 30); the rest are skipped |
| `profile_mechanism_not_supported` | `profiles-files` found `*.tfvars`, `CMakePresets.json` or Spring `application-*.{yml,yaml,properties}` files, which are not evaluated as deployment profiles |

Gap kinds are listed in [the gap reference](../../gap-kinds.md).

## Docker Compose and BuildKit

| Mechanism of this page | Docker Compose | BuildKit |
| --- | --- | --- |
| Not gated by step 3, triggered by its files | applies | applies |
| Read offline in the step 4 container with the official tool | applies, with its own sources (`compose`, `buildkit`) and tool entries | applies, through Daodan's helper `daodan-dockerfile` |
| `profiles` facts and what they contribute in step 8 | applies to Compose profiles (`--profile`), with `only_in_profile` and `env` in `config`; no workloads, Services or artifacts | does not apply |
| Nothing is run or deployed | does not apply: services start in Daodan's pod from the resolved model | does not apply: images are built in step 7, and the stage a CI names is built as a test |
| CPU and memory below | step 4 as here; step 7 on its card | step 4 as here; step 7 on its card |

## CPU and memory in the container

The three tools render text; none starts workers by CPU count, so none receives the container's shape
(`container.shape`).

- **Memory.** The `profiles` run asks for 2 GB as its least (no `memory` in `TOOLS["profiles"]`, default in
  `container_runner.runner`). `container.run_in_container` raises that to what the host gives when the run starts
  (`granted`: up to 16 GB, less on a host with less free memory). Where the host has less than that least free, the
  run does not start and the source's gap (`model_not_run`) says the free memory
  ([ADR](../../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)).
- **CPU.** No `--cpus` limit is set: the commands see the machine's CPUs.
- **Time.** One run has 1800 seconds.
- **A process killed for memory.** The command's exit code is not zero, so the profile is a `model_failed` gap
  with the tool's last error lines or `exit 137`. A second `model_failed` gap on the command's folder, for exit
  137 or the first command without an exit status where the kill ended the run's shell, has the memory limit of
  its run in GB as its cause.

No version rule applies; the register is in
[Version rules: how they are maintained](../../../upstream-gaps.md#version-rules-how-they-are-maintained).
