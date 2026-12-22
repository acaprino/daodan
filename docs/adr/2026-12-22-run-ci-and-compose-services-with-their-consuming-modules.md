# Run CI and Compose services with their consuming modules

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

Many projects declare their services and apps in Compose files, and their tests or their app need those services
running. Running `docker compose up` would need a container engine inside the run, which would let the project
start any container on any network, beyond the isolation Daodan gives project code ([Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)); Daodan nests no
containers. Until 2026-11-28 Daodan only took ports and commands
from a Dockerfile or Compose and did not build the project's images; the owner decided that Daodan builds and starts
the project's image.

Jobs in one checkout can use different versions of a service with the
same name. An unrelated start can spend its time waiting for either
one and receive variables from the wrong job.

## Decision

- Associate each service with the test folders bound to its CI job. Resolve
  a Compose step to its enclosing job first. A job with no bound test
  belongs to the root. Keep explicitly declared image siblings together.
- Resolve job variables, service name conflicts and diagnostic locations
  after filtering by folder. Group suite runs by preparation context,
  separating folders that require services. Include the scoped services
  in the observation cache identity. Resolve starts independently before
  sharing a run. Different configurations and private choices require
  separate copies. Equivalent nonprivate setups can share a container.

- Compose is read, never run: `docker-compose config --format json` (5.6.1, pinned by SHA-256) resolves files,
  overrides, profiles, `depends_on` and commands in the container, offline and without a daemon (`premap/compose.py`).
- Daodan starts what the resolved model describes itself, in its own pod: `container.beside` puts the services beside
  the affected test or app, `container.start_pod` holds their network namespace on the run's
  internal network (whose only way out is the run's proxy), and `container.start_services` creates and starts them in
  `depends_on` order with their conditions (`service_started`, `service_healthy`, completed with exit code 0), waiting
  for health checks and exposed ports as a CI runner does.
- A service with `build:` is built by the rootless BuildKit sidecar ([Run the rootless BuildKit daemon unconfined, as a documented exception](2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)) and started in the pod with its siblings.
- `.env` values are placeholders in the model; images, variables and bind-mount sources written in `.env` are resolved
  only within the run (`container.filled`), and the record keeps the name and the digest alone.
- A service that fails, or a dependency that fails, is a gap with its cause (`service_unavailable`); it does not stop
  services that wait only for `service_started`.

## Alternatives considered

- A single global service list gives unrelated modules a startup dependency and collapses distinct versions.

- Run `docker compose up` in the container: rejected; it would need a container engine inside the run, which lets the
  project start any container on any network.
- Take only ports and commands, and never build the project's image: the earlier behavior, reversed by the owner.

## Consequences

- Bind mounts outside the project (`/`, the Docker socket) become empty folders; a service that needs one may fail.
- Compose invocations Daodan cannot read (dynamic arguments, `cd` in scripts, `make` targets, `docker compose
  run|exec` in tests) are `compose_not_read`.
- The tests that run beside the services are observed by the module's own observer, not by Compose.

## Evidence

- [Folder selection, job variables and Compose](../../tests/test_findings_selection.py)
- [Benchmark test selection](../../tests/test_module_commands.py)

- [`docs/reference/build-tools/docker-compose.md`](../reference/build-tools/docker-compose.md)
- [`daodan/core/container.py`](../../daodan/core/container.py) (`beside`, `start_pod`, `start_services`, `filled`)
- [`benchmarks/tool-coverage/task-runners-and-containers.md`](../../benchmarks/tool-coverage/task-runners-and-containers.md) and
  `results/compose-runtime.json`
- [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py) (`start_pod`, `start_services`)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Run the rootless BuildKit daemon unconfined, as a documented exception](2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
