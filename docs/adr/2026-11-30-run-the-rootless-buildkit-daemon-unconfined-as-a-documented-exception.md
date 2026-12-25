# Run the rootless BuildKit daemon unconfined, as a documented exception

- **Status:** Accepted
- **Date:** 2026-11-30

## Context

On 28 November 2026 the owner decided that Daodan builds and starts the project's own image (a Dockerfile, a Compose
service with `build:`) with BuildKit, the official tool, behind the egress proxy. BuildKit runs in a container of its
own beside Daodan's, on the same engine, never nested inside it. Every other container Daodan starts runs with
`container.UNPRIVILEGED` (no capabilities, uid `65532`, `no-new-privileges`) or a measured capability set. Rootless
BuildKit builds its own user namespace through rootlesskit and `newuidmap`/`newgidmap`, which those profiles forbid.

The rule written before the measurement: adopt BuildKit if it builds the sample projects with canonical or approved
hosts only and without `--privileged`; any security option below `UNPRIVILEGED` goes to the owner before the code. The
measurement on a real engine built and loaded five images of three projects without `--privileged`, with direct TCP,
direct DNS and unapproved hosts blocked on the internal network, and listed the options `buildkitd` needs.

## Decision

The owner accepted that profile for the BuildKit daemon alone. `container.build_image` starts it from
`moby/buildkit:v0.34.2-rootless`, pinned by digest (`container.BUILDKIT_IMAGE`), with `container.BUILDKIT_FLAGS` and
`container.BUILDKIT_ARGS`:

- uid `1000:1000`; every capability dropped except `SETUID` and `SETGID`, kept in the bounding set only for the file
  capabilities of `newuidmap`/`newgidmap` (effective set empty);
- no `no-new-privileges`;
- seccomp and AppArmor `unconfined`, for rootlesskit's user namespace;
- `--oci-worker-no-process-sandbox`;
- never `--privileged`.

The client `buildctl` runs with the full `UNPRIVILEGED` profile. Both sit only on the run's `--internal` network,
whose one exit is the egress proxy. The copy the build reads carries the `.env` placeholders of [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md); a build
argument that names a tracked `.env` variable receives its value.

## Alternatives considered

- `--privileged` BuildKit: refused by the rule written before the measurement.
- BuildKit nested inside Daodan's container: no nested containers.
- Shaping Daodan's own image like the project's, as the stage replay does for analyzers: it does not cover
  multi-stage Dockerfiles with `COPY --from`, and an alpine or distroless image lacks what the browser needs.

## Consequences

- The daemon is the one container below Daodan's hardening baseline: the engine applies no seccomp or AppArmor
  profile to it, and without a process sandbox a `RUN` step shares the daemon's process namespace. The isolation that
  bounds it is the perimeter's: no host mount, a disposable copy, the internal network and the proxy.
- It is listed as a low-severity accepted gap, reopened only on a concrete case ([Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)).
- `apparmor=unconfined` is not measured on a host where AppArmor is active; such Linux hosts are a gap for Kiri until
  measured ([Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)).
- The BuildKit image is pulled by the engine outside the proxy, like other images (a listed gap); base-image
  registries asked by a build go through the normal network approval.
- Any option beyond this set goes to the owner before the code, the rule this exception was decided under.

## Evidence

- [Isolation gaps and limits](../architecture/services/container-and-egress.md#isolation-gaps-and-limits)
- `benchmarks/project-image/` README and `results/buildkit-rootless.json` (removed from the tree; in git history),
  summarised in `docs/plans/refactoring.md` (removed from the tree; `git show d83d58e78:docs/plans/refactoring.md`),
  the BuildKit measurement of 30 November 2026
- [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
- [Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf](2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
