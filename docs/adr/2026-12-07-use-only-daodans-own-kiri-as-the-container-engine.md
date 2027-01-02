# Use only Daodan's own pinned Kiri as the container engine

- **Status:** Accepted
- **Date:** 2026-12-07

## Context

Running project code only in a container ([Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)) needs an engine whose isolation Daodan can state. Until this decision
Daodan started its own Kiri only on Windows, in a WSL 2 distribution of its own, and elsewhere used the engine the user
had. The egress proxy relies on an internal network whose bridge gives the container no way to the host's listeners,
a bridge option (`gateway_mode_ipv4=isolated`) that older Docker, Podman and Kiri before 0.3.0 lack. With the user's
engine, isolation depended on the version and configuration the user had installed.

## Decision

On every system the engine is always and only Daodan's own Kiri at a pinned version (`container.KIRI_VERSION`, packages
pinned by sha256 in `container.KIRI_PACKAGES`), never through Kiri's own app or installer, and never the user's Docker,
Podman or Kiri, nor any other engine. `container.find_engine` (`daodan/core/container.py`), which starts
`container.own_engine` and shares it within an analysis, is the only way to an engine.

- **Windows:** Kiri in a WSL 2 distribution of Daodan's own (automount and interop off, `WSL_CONF`), its daemon in a
  network namespace of its own joined to the outside by `pasta`, so it changes nothing of the shared WSL namespace and
  starts beside another Kiri.
- **Linux as root:** Kiri in isolated namespaces of its own (`daodan/core/kiri_linux.py`; how it starts is
  [Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf](2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)).
- **Linux without root and macOS:** no engine is looked for or started. `container.unavailable` returns the gap
  (`NO_KIRI_LINUX_USER`, `NO_KIRI_HERE`), which every step that runs project code reports and the plan shows before a
  run.
- `container.internal_network` admits only Kiri 0.3.0 or later (`KIRI_ISOLATED`); any other server is the gap
  `gateway_open` before project code starts.

## Alternatives considered

- The user's Docker, Podman or Kiri where found (the behaviour before the decision): rejected by the owner; with it,
  the run's isolation depended on the engine the user had (`gateway_open` on engines without the bridge option).

## Consequences

- On macOS and rootless Linux an analysis is static only until Kiri runs there; the gap names cause and remedy.
- Linux hosts with AppArmor enabled or SELinux enforcing are a gap until measured (`kiri_linux.check_lsm`).
- The pin moves only with Daodan (`container.KIRI_VERSION`). Kiri's own check for a newer release is off (`container.DAEMON`).
- Image pulls go through the engine, outside the proxy: an open isolation gap.
- Kiri's licence for redistribution is still to be verified.

## Evidence

- [`benchmarks/kiri-everywhere/README.md`](../../benchmarks/kiri-everywhere/README.md)
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)
- [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py) (`RealEngineSmokeTest`)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf](2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)
- [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
- [Let a person turn Daodan's Linux machine on and off by hand](2026-12-25-let-a-person-turn-the-linux-machine-on-and-off-by-hand.md)
