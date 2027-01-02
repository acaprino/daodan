# Docker Compose

Docker Compose describes a set of containers that run together (`compose.yaml`, `docker-compose.yml`). Family:
[Kubernetes profiles](families/kubernetes-profiles.md#docker-compose-and-buildkit), from which it differs: its
services start in Daodan's pod.

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static reading; container model in step 4; command nodes; step 7 start of services and built images; profiles in step 8. No restore and no step 5 index |
| Official site | [docs.docker.com/compose](https://docs.docker.com/compose/) · [`compose config`](https://docs.docker.com/reference/cli/docker/compose/config/) |
| Pinned version | `5.6.1`, static binary `docker-compose-linux-x86_64` with its SHA-256: `VERSION` and `DOWNLOAD` in `daodan/core/premap/compose.py` |
| Trigger files | `compose.{yaml,yml}`, `docker-compose.{yaml,yml}` (`COMPOSE_FILES`, one primary per folder in Compose's order); the override beside it (`OVERRIDE_FILES`); any other file `is_compose_file` accepts (`compose.`, `compose-`, `compose_` and the same with `docker-compose`); a `docker compose up` in a GitHub workflow step or an npm test script |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 `find_modules` | host (`compose.file_services`, `command_nodes._compose`: YAML read as data) and container (`TOOLS["compose"]`, `phase: "execute"`, no container engine inside) | Compose itself merges files and overrides, interpolates variables and resolves dependencies, builds and profiles | `packages` (each service's image as Compose resolves it, at the line that declares it; a value of an environment file stays its variable and gives none), `services` (what a CI step's `up` starts), `starts` with `mode: "image"` for each service with `build:`, `units` (one per service, with what it runs: `image`, `build`, `entrypoint`, `command`), `profiles` (one per `--profile`, with `only_in_profile` and `env`), `command_files` (a node `docker compose up <service>` per service) |
| 6 `find_entry_points` | host | each configured service is a declared process start | rows `compose.services` (`flow_entries.py`) |
| 7 `run_and_observe` | host for published examples, container for the run | Compose reads environment files. Daodan [starts services in its pod](../../adr/2026-12-22-run-ci-and-compose-services-with-their-consuming-modules.md) beside the tests and the app | environment choices, service rows in the run's record and started apps |
| 8 `assemble_graph` | host | Compose profiles scope edges and flows, as the [family](families/kubernetes-profiles.md#what-a-profile-contributes-to-the-map) | as the family, without workloads, Services or artifacts |

When a CI step invokes a script without a shell suffix, the Bash grammar reads the interpreter line.
A single invocation can name the shell directly or through `env` and `env -S`. Compound or nested
commands on that line leave the interpreter unknown.

Each service in a resolved primary Compose model is a module. A `depends_on` declaration gives one
dependency within that stack. Both ends show the same declaration, outgoing on the consumer and incoming
on its dependency. Reading the model runs no service.

Compose does not say which module of the project a service starts. With an AI profile, step 4
[asks a model](../../architecture/steps/04-find-modules.md#which-module-each-compose-service-starts-compose_services) and the map
draws the relation runs on (`on`) from the module to the service.

How step 7 starts them (`container.start_pod`, `container.start_services`):

- A pod container (`daodan-pod-<token>`) holds the network namespace on the run's internal network, with a host
  entry at 127.0.0.1 for each service name and alias.
- Each service is a container `daodan-svc-<token>-<n>` that joins the pod. Services start in dependency order
  with the conditions of `depends_on` (`service_started`, `service_healthy`, `service_completed_successfully`); a
  failed dependency blocks startup unless Compose marks it optional (`required: false`).
- A service is ready once running, once healthy where it has a health check, or once its ports accept a
  connection (`wait: "ports"`); it fails after `SERVICE_WAIT` (600 seconds).
- Bind mounts inside the project are copied into the service from the copy of the project.
- [BuildKit](buildkit.md) builds local images for CI services and the selected app's direct and transitive
  dependencies. A dependency can run without a published port. An app selected for exploration starts as
  `daodan-app-<n>` under its Compose alias and waits for its port for `READY` (90 seconds). When another
  service needs that app it uses the same container.
- A value a tracked environment file gives is put in place only in the run (`container.filled`); the record keeps
  the name ([ADR](../../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)).

## Commands Daodan runs

All in step 4, in the folder of the Compose file (or of the CI step); the copy of an example runs from the root of
the copy.

- Where a service requires an `env_file` the project does not hold and exactly one published example lies beside
  it, in the copy only:

  ```sh
  cp <example> <env_file>
  ```

- Each primary file with its override, each declared profile, each `up` of a CI step or npm test script, and each
  secondary file alone and after its primary, with its profiles in both forms; Daodan keeps the profiles of the
  form it keeps for the file:

  ```sh
  docker-compose -f <primary> [-f <override>] config --format json
  docker-compose -f <file> [-f <override>] --profile <profile> config --format json
  docker-compose <the step's options> config --format json [<services>]
  docker-compose -f <secondary> config --format json
  docker-compose -f <primary> -f <secondary> config --format json
  docker-compose -f <secondary> --profile <profile> config --format json
  docker-compose -f <primary> -f <secondary> --profile <profile> config --format json
  ```

  The services of a CI step's `up` are those of the file Compose reads first for it: the first `-f`, `-fX`, `-f=X`,
  `--file X` or `--file=X` of its options, else the first of `COMPOSE_FILE` in the step's environment, split on
  `COMPOSE_PATH_SEPARATOR`. A `COMPOSE_FILE` that the project's `.env` sets is not read. A CI script's shell
  scripts are followed three levels deep, each once; a script reached past no script that changes folder is read
  where the step runs, whatever other way also reaches it.

- The service names of each primary file, with nothing resolved. Its answer gives partial command nodes where the
  full `config` failed:

  ```sh
  docker-compose -f <primary> [-f <override>] config --services --no-interpolate --no-normalize \
    --no-consistency --no-env-resolution
  ```

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

Daodan runs only `config`, which prints a model at once.

## Code

- [`daodan/core/premap/compose.py`](../../../daodan/core/premap/compose.py): the `compose` source.
- [`daodan/core/premap/mercury_ci.py`](../../../daodan/core/premap/mercury_ci.py): the `compose` facet, each
  `docker compose up` of a workflow step.
- [`daodan/core/premap/command_nodes.py`](../../../daodan/core/premap/command_nodes.py),
  [`module_graph.py`](../../../daodan/core/premap/module_graph.py): the static reading and `configured_services`.
- [`daodan/core/premap/dockerfile.py`](../../../daodan/core/premap/dockerfile.py): each service's build, with a
  `build:<service>` node.
- [`daodan/core/dynamic/__init__.py`](../../../daodan/core/dynamic/__init__.py) (`services`),
  [`dynamic/runner.py`](../../../daodan/core/dynamic/runner.py),
  [`container.py`](../../../daodan/core/container.py) (`beside`, `start_pod`, `start_services`, `filled`).
- [`daodan/core/profile_flows.py`](../../../daodan/core/profile_flows.py): step 8.

## Limits and known gaps

- **`model_failed`.** Compose does not read the files (a missing `env_file`, a required variable that is empty).
  The service names still give partial command nodes.
- **`model_partial`.** An example environment file stood in for a missing one; the only example beside a missing
  one is withheld by the secret check, which names the example and never its text, so Compose reads no copy; or
  Compose interpolated a variable it did not find as blank. A service whose `image` is not a valid reference, such as
  `user:password@registry.example.com/shop/web`, keeps the rest and has no image
  ([example](../tool-playbook.md#images-compose-and-kubernetes)).
- **`compose_not_read`.** Invalid Compose YAML; an `up` whose words the shell computes (`$`, a backtick); a script
  that changes folder and then runs Compose; a `make` target that reaches Compose; a GitLab job that runs Compose;
  an `up` behind a wrapper's options, `env`'s variables or Docker's global options (`sudo -E docker compose`,
  `env CI=1 docker compose`, `docker --context ci compose`).
  The Bash syntax tree distinguishes commands from quoted examples and comments. For CI invocations of Make,
  the Make syntax tree supplies recipe locations, prerequisites and single literal variable definitions for this
  diagnostic. A computed recipe program or an unread include can leave the command unknown. A literal
  `docker compose up` in a GitHub Actions step lets the Compose model inspect the services.
- **`command_origin_missing`.** A service Compose resolves has no declaration in the selected files.
- **`service_unavailable`, `service_incomplete`.** A service that cannot start as declared, or starts without
  part of it (a port mapped to another, volumes, bind mounts outside the project, keys no option applies).
  A failed local build, a required dependency that could not start or an unresolved image name each leave
  a `service_unavailable` gap with the cause.
- **Values of environment files.** The [isolated reader](../../architecture/services/secrets-and-masking.md#container-environment-protection-and-output-masking)
  uses Compose's `env_file` resolution. In the step 4 copy each value is a placeholder, except a boolean word, a
  number of at most five digits and an empty value (`UNMASKED`), which Compose needs to read `ports:` and
  `${NAME:?}`. Facts keep `${NAME}` and, in `dotenv`, the file of each name. This includes indexed keys
  such as `SERVERS[0]` and Unicode names. Only markers with a recorded source file get a value at launch.
  At step 7, a service receives its own declared references. The app's process settings go only to its
  selected service. For an image start, each [selected file](../configuration.md#project-settings-in-kiri)
  needs a bind mount. Kiri stops the start if it cannot isolate those inputs from earlier steps.

### CPU and memory

- **Step 4.** As the [family](families/kubernetes-profiles.md#cpu-and-memory-in-the-container): 2 GB least for
  `TOOLS["compose"]`, raised to what the host gives; no CPU limit.
- **Step 7.** The pod container has 64 MB and 16 processes. Each service container gets the memory and process
  limit of the run it starts beside, and no CPU limit. No parameter of a service receives `container.shape`: the
  images are the project's and Daodan does not change their commands.
- **A service killed for memory.** It stops, so it fails with the cause the engine gives
  (`start_services`); no gap kind of its own names the memory limit.

## Tests

- [`tests/test_codebase_map_dynamic_services.py`](../../../tests/test_codebase_map_dynamic_services.py),
  [`tests/test_codebase_map_stack_compose.py`](../../../tests/test_codebase_map_stack_compose.py),
  [`tests/test_codebase_map_premap_profiles.py`](../../../tests/test_codebase_map_premap_profiles.py),
  [`tests/test_native_command_nodes.py`](../../../tests/test_native_command_nodes.py),
  [`tests/test_real_native_task_tools.py`](../../../tests/test_real_native_task_tools.py).
- Real-project measure: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/task-runners-and-containers.md), result
  [`compose-runtime.json`](../../../benchmarks/tool-coverage/results/compose-runtime.json).
