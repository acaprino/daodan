# Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

With Kiri as the only engine ([Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)), Daodan had to start it on Linux with the isolation it has on
Windows and leave nothing behind. The planned sequence was `unshare --root` (a `chroot`) with the daemon at the root of
its cgroup namespace. A probe in Modal VMs measured it before any code, under a rule written first: each pair of root
mode (`chroot`, `pivot`) and cgroup layout (`plan`, `leaf`) runs twice in fresh VMs and passes only if the nine
measures (kernel, root, start, entry, a container, isolation, cgroup limits, cleanup after `SIGKILL`, ownership) pass
in both runs.

- `chroot`: the daemon does not start, since `pasta` cannot remount `/` under the `chroot`. Because `unshare --root` only
  changes root, the engine's mount namespace would also keep a copy of the host's mounts (expected by the rule; the
  isolation measure was skipped).
- `pivot` with `plan`: the daemon sits at the root of its cgroup namespace and containers run without their limits.
- `pivot` with `leaf`: every measure passed in two runs.

## Decision

`kiri_linux.start` (`daodan/core/kiri_linux.py`) starts the daemon as root:

- in a root of the pinned Alpine minirootfs, Kiri's binaries and `passt`, checked root-owned and not writable by group
  or others on every start (`check_ownership`);
- in private mount, PID, cgroup, UTS and IPC namespaces (`unshare --fork --kill-child`), with `pivot_root` into that
  root and a lazy unmount of the old one (`PIVOT`, `UNMOUNT_OLD_ROOT`), and in a network namespace of its own joined to
  the outside by `pasta` (`container.DAEMON`);
- in a `daemon` cgroup leaf with `cpu`, `memory` and `pids` enabled for its children (`LEAF`), so container limits apply;
- with a tmpfs `/dev` holding a fixed list of character devices and no block device (`DEVICES`);
- with the host's `/etc/resolv.conf` copied into the root on every start, since `pasta` resolves names from it;
- with the launcher's PID, start time and command line verified before every `nsenter` (`verify_daemon`).

A host it cannot vouch for is a gap: AppArmor enabled or SELinux enforcing (`check_lsm`), util-linux without
`--root` or `--kill-child` (`check_tools`), a kernel without cgroup v2 controllers, overlay or tun (`check_kernel`).

## Alternatives considered

- The planned `chroot` sequence: the daemon does not start, and the engine's namespace would keep the host's mounts.
- The daemon at the root of its cgroup namespace: containers do not get the requested limits.

## Consequences

- Measured on one host only (kernel 7.3.4, Debian 12, util-linux 2.38.1, no AppArmor or SELinux) with Kiri 0.3.0;
  other host setups stay gaps until measured. On the current pin only `RealEngineSmokeTest` has run.
- The daemon keeps every capability and no device cgroup applies: isolation from host files is measured for mounts, not
  for a device created with `mknod`.
- Rootless Linux remains a gap ([Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)).

## Evidence

- [`benchmarks/kiri-everywhere/README.md`](../../benchmarks/kiri-everywhere/README.md) (rule, measures, runs
  `pivot-leaf-2` and `pivot-leaf-3`)
- [`tests/modal_engine_pytest.py`](../../tests/modal_engine_pytest.py),
  [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py) (`RealEngineSmokeTest`, green in
  two separate Modal VMs)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
