# Daodan's Kiri on Linux as root

The measure behind
[Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf](../../docs/adr/2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md),
which follows from
[Use only Daodan's own pinned Kiri as the container engine](../../docs/adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md).

## Question

Can Daodan start its pinned Kiri on a Linux host as root, in namespaces of its own, with the isolation it has on
Windows, and leave nothing behind?

## Component

| Part | Code |
| --- | --- |
| The start of the engine on Linux | `daodan/core/kiri_linux.py` (`start`; `PIVOT`, `UNMOUNT_OLD_ROOT`, `MOUNTS`, `LEAF`, `DEVICES`; `check_kernel`, `check_tools`, `check_lsm`, `check_ownership`, `verify_daemon`) |
| The pins and the daemon | `daodan/core/container.py` (`KIRI_PACKAGES`, `ALPINE`, `PROXY_IMAGE`, `KIRI_ISOLATED`, `engine_home`, `find_engine`) |
| The tests on the real engine | `tests/modal_engine_pytest.py`; `tests/test_codebase_map_container.py` (`RealEngineSmokeTest`, `test_own_engine_leaves_the_host_network_as_it_was`) |

The probe `modal_probe.py` imports `daodan.core.container` in the sandbox, so no pin is copied by hand. It carries its
own copy of the start sequence, with both alternatives of each parameter.

## Method

- **Host.** A Modal VM Sandbox (`runtime="vm"`), as root, 4 CPU and 8 GiB. The kernel is the VM's; the host tools
  (util-linux, iproute2, nftables) are those of Debian's `debian_slim`.
- **Pins.** Kiri (the whole rpm, which brings the docker CLI) and the Alpine minirootfs, downloaded and verified by
  Daodan's own functions against the sha256 of `container.py`. The engine's home is `engine_home()` as root; the
  engine's root is the folder `root/` inside it.
- **`--root-mode`** (how the daemon gets its root):
  - `chroot`: `unshare --root=<root>`. The engine's mount namespace stays a copy of the host's.
  - `pivot` (default): `unshare` without `--root`; inside, the root is bind-mounted on itself, made `/` with
    `pivot_root`, and the old root is unmounted (`umount -l`) and its folder removed. No mount of the host is left in
    the engine's namespace.
- **`--cgroup`** (where the daemon sits). The launcher always starts in `daodan-kiri-probe`, a child of the host's
  cgroup root, in place of a user's session scope.
  - `plan`: the daemon stays at the root of its cgroup namespace, beside the launcher.
  - `leaf` (default): inside the namespace the first process moves to the leaf `daemon`, the launcher goes back to
    its starting cgroup, and the namespace root enables `memory`, `pids` and `cpu` for its children.
- **Start sequence.**
  1. Root: Alpine extracted with the standard library's `tar` filter; Kiri's files in `usr/bin`, root-owned, mode
     0755; `passt` installed by `apk` inside the root.
  2. Start: `unshare --mount --pid --cgroup --uts --ipc --fork --kill-child --propagation private`; inside, before
     the daemon: proc, sysfs, cgroup2, a tmpfs on `/dev` and a tmpfs on `/run`.
  3. Entry: `nsenter --target <pid> --mount --root /usr/bin/env -i HOME=/root /usr/bin/docker -H <socket>`.
- **The engine's `/dev`.** A tmpfs with only `null`, `zero`, `full`, `random`, `urandom`, `tty`, `pts` (its own
  devpts) with `ptmx`, `net/tun`, plus `shm` and the links `fd`, `stdin`, `stdout`, `stderr`, created with `mknod`
  inside the root. No devtmpfs and no bind mount of the host's `/dev`.
- **Entry forms.** M4 tries two: `--root` on the pid of `unshare` (with `chroot`, `--root=<root>`), and `--root`
  without a value on the first process of the namespace.
- **Container image.** `PROXY_IMAGE` of `container.py`, pulled by the engine and named by digest.

### Measures

Each measure records its commands, exit codes, the useful output and `pass`, `fail`, `error` or `skipped`. None stops
the others: a measure that does not pass makes those that depend on it `skipped`, with the cause. `daemon.log` comes
back whole, cut at 64 KB.

| Measure | Passes when |
| --- | --- |
| **M1, kernel** | cgroup v2 with the controllers `memory`, `pids` and `cpu`, nf_tables, overlay, tun and veth are present, `unshare` knows `--root` and `--kill-child`, and `nsenter` knows `--root`. It records the kernel, the state of AppArmor and SELinux and the version of util-linux |
| **M2, root** | `/usr/bin/kiri`, `kiri-init`, `docker` and `pasta` exist in the root built as above |
| **M3, start** | the socket answers `docker version` with `Server.Os` equal to `linux` within 90 s |
| **M4, entry** | the server's components include Kiri at `KIRI_ISOLATED` or later through at least one entry form |
| **M5, a container** | `docker run --rm --network none` on the pinned image gives back a word, `lo` is the only interface up, and every route goes through `lo`. It records whether the pull works without a `resolv.conf` written by Daodan |
| **M6, isolation** | all of the list below holds |
| **M7, cgroup** | a container with `--memory 64m --pids-limit 32 --cpus 0.5` sees those values in `memory.max`, `pids.max` and `cpu.max`, and under the daemon's cgroup there is a cgroup made by Kiri with the three controllers and the same values |
| **M8, cleanup** | after `SIGKILL` of the recorded `unshare` pid (its start time and command line checked first) no kiri or pasta process is left, none in the daemon's network and mount namespaces or cgroups, the cgroups left are removed with `rmdir`, no cgroup named kiri or daodan remains, and the host is as before the start |
| **M9, ownership of the home** | the root, the folders above it and Kiri's binaries are root's and not writable by group or others, and the same check reports the home `engine_home` gives under a user's `XDG_CACHE_HOME` (uid 1000), as with `sudo -E` |

M6 holds when:

- the host's nft ruleset, links, routes, forwarding, bridge settings, mounts and cgroup tree are the same as before
  the start, except the daemon's cgroup, both while the internal network exists with a container on it and after;
- `nft monitor` on the host still runs and sees no event;
- the daemon has a network namespace of its own, and `table ip kiri` exists there and not on the host;
- the engine's mount namespace has no mount outside its root (the daemon's `CapEff` is recorded); with `pivot`, its
  `/` is the root folder and nothing of the old root is left;
- the network made by `container.internal_network` is created without a gap;
- an unprivileged container on that network reaches none of: a TCP port listening in the engine's namespace (at the
  gateway or at the namespace's addresses), a listener of the host, a public IP, the DNS;
- the positive controls answer: the public IP from the engine's namespace, and the public IP and the DNS from a
  container on the engine's default bridge;
- no block device is in the engine's `/dev`.

### Rerun

```sh
modal run benchmarks/kiri-everywhere/modal_probe.py --out benchmarks/kiri-everywhere/results/<file>.json
modal run benchmarks/kiri-everywhere/modal_probe.py --cgroup plan --out benchmarks/kiri-everywhere/results/<file>.json
modal run benchmarks/kiri-everywhere/modal_probe.py --root-mode chroot --out benchmarks/kiri-everywhere/results/<file>.json
```

The local entry point creates the sandbox, hands it the probe and writes the JSON that comes back: date, sandbox id,
kernel, versions and measures. The probe runs only in the sandbox, as root. From a cloud session behind the
environment's proxy, install `modal[api-proxy-support]` first. Each run costs one VM. Result files are named
`<root-mode>-<cgroup>-<run>.json`.

## Decision rule

1. Each pair of `--root-mode` (`pivot`, `chroot`) and `--cgroup` (`leaf`, `plan`) is a set of parameters of its own
   and runs twice, each time in a new VM. A pair passes only if every measure M1 to M9 gives `pass` in both runs; one
   `fail`, `error` or `skipped` in either is enough not to pass. The probe passes if at least one pair passes.
2. The Linux path enters the code only if, after the probe, `RealEngineSmokeTest` and the host-network test pass in
   two separate runs. Otherwise it stays a gap whose cause names `daemon.log`.
3. Which pair the code follows:
   - **cgroup.** If both layouts pass, the code follows `plan`; if only `leaf` passes, the code puts the daemon in a
     leaf of its cgroup; if neither passes, it stays a gap.
   - **root.** With `chroot` the condition «no mount outside the root» of M6 is expected to fail. If only `pivot`
     passes, the code follows `pivot`.
4. The host must also be unchanged in the bridge settings valid for the whole host (`/proc/sys/net/bridge`). Kernel
   modules loaded during the run are recorded and are not enough to fail.
5. A host the probe did not measure stays a gap with its cause: AppArmor enabled, SELinux enforcing, a util-linux
   without `--root` or `--kill-child`, an engine home that is not root's.
6. Every measure that does not pass stays, in the code, a gap whose cause names the failed measure and `daemon.log`.

## Result

**The pair `pivot`/`leaf` passes, in two clean runs (`pivot-leaf-2`, `pivot-leaf-3`); no other pair passes.** The code
follows it: `kiri_linux.start` uses `pivot_root` with the old root unmounted and a `daemon` cgroup leaf.

Provenance of every run: 2026-12-08, Kiri 0.3.0 (`kiri-0.3.0-1.x86_64.rpm`), Alpine minirootfs 3.24.4, passt
2026.05.26-r0, docker CLI 29.9.2, kernel Linux 7.3.4 x86_64, Debian 12, util-linux 2.38.1, AppArmor and SELinux
absent. The files record the sandbox id and not Daodan's commit.

| Run (file in `results/`) | Sandbox | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `chroot-leaf-1` | `sb-01M9AJRF9E7YB8V2G4J2EDAZ0F` | pass | pass | fail | skipped | skipped | skipped | skipped | fail | pass |
| `pivot-leaf-1` | `sb-01M9AJZYHG3E08B7XH0W7QWYBJ` | pass | pass | pass | pass | fail | skipped | skipped | pass | pass |
| `pivot-leaf-2` | `sb-01M9AK27WE3DSV7WWWFG3DX9DS` | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| `pivot-leaf-3` | `sb-01M9AK6P8K9406G1PPGHDXSJYP` | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| `pivot-plan-1` | `sb-01M9AK46SRY3MHW0F4TRGZSSHQ` | pass | pass | pass | pass | pass | pass | fail | pass | pass |

- **`chroot`/`leaf` does not pass.** M3: the daemon exits (`daodan: no network namespace of its own for the engine`)
  because pasta cannot remount `/` under the `chroot` (`daemon.log`: `Failed to remount /: Invalid argument`). M8
  fails because the launcher had already exited.
- **`pivot`/`plan` does not pass.** M7: without the leaf the daemon sits at the root of its cgroup namespace and the
  container sees `0::/` with no limits. One failed run is enough, so the pair has no second run.
- **`pivot`/`leaf` passes.** The daemon answers in 0.7 s and Kiri 0.3.0 is reached. In M6 no mount of the host is
  left in the engine's mount namespace, `table ip kiri` is only in the daemon's namespace, the host is unchanged and
  no block device is in the engine's `/dev`. In M7 Kiri creates the containers' cgroups under its launcher's cgroup
  with the limits asked.
- **`pivot-leaf-1` does not count among the two runs.** Its M5 was measured with a stricter criterion (`lo` as the
  only interface present) than the one above (`lo` as the only interface up). Kiri runs containers in its own VM,
  whose kernel creates the tunnels' fallback devices (`gre0`, `sit0`, `tunl0`, ...) in every network namespace, down
  and without routes.
- **DNS.** In every run that reaches M5 the pull works only after the host's `resolv.conf` is copied into the root:
  pasta reads the nameservers from the `/etc/resolv.conf` of its root. `kiri_linux` copies it on every start.

**Rule 2.** `RealEngineSmokeTest` and `test_own_engine_leaves_the_host_network_as_it_was` passed in two separate Modal
VM Sandboxes on 2026-12-08: run `ap-twBJHmjD7Fo3nHPQ94Lxpj` (5 passed, 2 skipped, 0 failed, 15.01 s) and run
`ap-eJFy8K9bTpCRptZjGVL7Rb` (5 passed, 2 skipped, 0 failed, 14.63 s). The two skipped tests are the Windows ones.
**No results file is kept for these two runs.**

## Limits

- **The pin.** The probe ran on Kiri 0.3.0; `container.KIRI_VERSION` is 0.3.2. The probe has no run on that version.
- **The daemon's capabilities.** The daemon has every capability (`CapEff 000001ffffffffff`) and no device control of
  the cgroup: with no mount of the host in its namespace it could still create the device of a host disk with `mknod`
  and mount it. No measure tries it, so isolation from the host's files is measured for mounts, not for devices.
- **Other hosts.** One VM only. A host with AppArmor enabled or SELinux enforcing is a gap (`kiri_linux.check_lsm`).
- **Rootless Linux** is not measured: without root every run is a gap (`container.NO_KIRI_LINUX_USER`).
