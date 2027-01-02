"""Daodan's own Kiri on Linux as root (Phase B1): isolated namespaces without host mounts.

Measured in `benchmarks/kiri-everywhere/README.md` (`pivot`/`leaf`, two clean runs):
- The engine root is the pinned Alpine minirootfs plus Kiri's binaries (`container.kiri_files`) and `passt` installed
  by `apk` against Alpine's own keys, verified root-owned (`uid == 0`, `mode & 0o022 == 0`) on every start.
- The daemon runs inside private mount, PID, cgroup, UTS, IPC and network namespaces (`unshare --fork --kill-child`),
  with `pivot_root` unmounting the host's root, a minimal tmpfs `/dev` without block devices, a `daemon` cgroup leaf
  so containers inherit `cpu`/`memory`/`pids` limits, and `/etc/resolv.conf` copied on every start so `pasta` resolves.
- Every entry through `nsenter` verifies the launcher's PID start time, command line and child PID first.
- Hosts with AppArmor enabled or SELinux enforcing stay a declared `Gap` until measured.

Standard library only; zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import shutil
import signal
import stat
import subprocess
import tarfile
import time
from pathlib import Path
from typing import Callable

from daodan.core import container

CGROUPS = Path("/sys/fs/cgroup")
CGROUP_NAME = "daodan-kiri"
CONTROLLERS = ("cpu", "memory", "pids")
OLD_ROOT = ".daodan-old-root"
DAEMON_RECORD = "daemon.json"
REQUIRED_BINARIES = ("kiri", "kiri-init", "docker", "pasta")
CLEAN_ENV = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "/root"}
READY_TIMEOUT = 90.0
CHILD_TIMEOUT = 10.0
LEAF_TIMEOUT = 30.0
CLEANUP_TIMEOUT = 15.0

PIVOT = (
    "set -e; mount --bind \"$1\" \"$1\"; cd \"$1\"; mkdir -p " + OLD_ROOT + "; "
    "pivot_root . " + OLD_ROOT + " || { echo 'daodan: pivot_root refused'; exit 8; }; "
    "cd /; exec /bin/sh -c \"$2\" daodan-kiri \"$3\""
)
UNMOUNT_OLD_ROOT = (
    "set -e; umount -l /" + OLD_ROOT + " || { echo 'daodan: the old root stayed'; exit 9; }; "
    "rmdir /" + OLD_ROOT + "; "
)
MOUNTS = (
    "mount -t proc -o nosuid,nodev,noexec proc /proc; "
    "mount -t sysfs -o nosuid,nodev,noexec sysfs /sys; "
    "mount -t cgroup2 -o nosuid,nodev,noexec cgroup2 /sys/fs/cgroup; "
)
LEAF = (
    "mkdir /sys/fs/cgroup/daemon; echo 0 > /sys/fs/cgroup/daemon/cgroup.procs; i=0; "
    "while [ -n \"$(cat /sys/fs/cgroup/cgroup.procs)\" ]; do i=$((i+1)); if [ $i -gt 300 ]; then "
    "echo 'daodan: the launcher stayed in the namespace root cgroup'; exit 6; fi; sleep 0.1; done; "
    "echo '+cpu +memory +pids' > /sys/fs/cgroup/cgroup.subtree_control "
    "|| { echo 'daodan: cgroup.subtree_control refused cpu, memory or pids'; exit 7; }; "
)
DEVICES = (
    "mount -t tmpfs -o nosuid,noexec,mode=0755,size=1m tmpfs /dev; "
    "mknod -m 0666 /dev/null c 1 3; mknod -m 0666 /dev/zero c 1 5; mknod -m 0666 /dev/full c 1 7; "
    "mknod -m 0666 /dev/random c 1 8; mknod -m 0666 /dev/urandom c 1 9; mknod -m 0666 /dev/tty c 5 0; "
    "mkdir -p /dev/pts /dev/net /dev/shm; "
    "mount -t devpts -o newinstance,nosuid,noexec,ptmxmode=0666,mode=0620 devpts /dev/pts; "
    "ln -s pts/ptmx /dev/ptmx; mknod -m 0666 /dev/net/tun c 10 200; "
    "mount -t tmpfs -o nosuid,nodev,noexec,mode=1777 shm /dev/shm; "
    "ln -s /proc/self/fd /dev/fd; ln -s /proc/self/fd/0 /dev/stdin; ln -s /proc/self/fd/1 /dev/stdout; "
    "ln -s /proc/self/fd/2 /dev/stderr; "
    "mkdir -p /run; mount -t tmpfs -o nosuid,nodev,mode=0755 tmpfs /run; "
    "exec /bin/sh -c \"$1\""
)
INNER = UNMOUNT_OLD_ROOT + MOUNTS + LEAF + DEVICES


def _read_text(path: str | Path) -> str:
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def pid_stat_fields(pid: int) -> list[str]:
    """`/proc/<pid>/stat` after the command's name: `[state, ppid, ..., starttime at 19]`; `[]` when gone."""
    text = _read_text(f"/proc/{pid}/stat")
    return text[text.rindex(")") + 2:].split() if ")" in text else []


def pid_starttime(pid: int) -> str | None:
    fields = pid_stat_fields(pid)
    return fields[19] if len(fields) > 19 else None


def pid_cmdline(pid: int) -> list[str]:
    try:
        raw = Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return []
    return [part.decode("utf-8", "replace") for part in raw.split(b"\0")[:-1]]


def _find_child(parent_pid: int) -> int | None:
    """First process whose parent is `parent_pid`."""
    try:
        entries = list(Path("/proc").iterdir())
    except OSError:
        return None
    target = str(parent_pid)
    for entry in entries:
        if entry.name.isdigit() and pid_stat_fields(int(entry.name))[1:2] == [target]:
            return int(entry.name)
    return None


def own_cgroup_path(cgroups: Path = CGROUPS) -> Path:
    """The current process's cgroup v2 folder under `cgroups`."""
    for line in _read_text("/proc/self/cgroup").splitlines():
        if line.startswith("0::"):
            return cgroups / line[3:].lstrip("/")
    return cgroups


def cgroup_tree(top: Path) -> list[Path]:
    """Every cgroup under `top`, `top` first, parents before children."""
    tree: list[Path] = []
    for folder, children, _files in os.walk(top):
        tree.append(Path(folder))
        children.sort()
    return tree


def host_tool(name: str) -> str | None:
    """Absolute path of host tool `name` from absolute PATH entries only (never the analyzed project)."""
    return container.program(name)


def check_lsm(apparmor_path: Path = Path("/sys/module/apparmor/parameters/enabled"),
              selinux_path: Path = Path("/sys/fs/selinux/enforce")) -> None:
    """Refuse hosts with AppArmor enabled or SELinux enforcing until measured (B1 decision rule point 5)."""
    apparmor = _read_text(apparmor_path).strip().lower()
    if apparmor in ("y", "1", "true"):
        raise container.Gap(
            "AppArmor is enabled on this Linux host, which Daodan's Kiri has not measured yet",
            "run on a Linux host without AppArmor enabled, or on Windows with WSL 2",
        )
    if _read_text(selinux_path).strip() == "1":
        raise container.Gap(
            "SELinux is enforcing on this Linux host, which Daodan's Kiri has not measured yet",
            "run on a Linux host without SELinux enforcing, or on Windows with WSL 2",
        )


def check_tools() -> tuple[str, str]:
    """Locate `unshare` and `nsenter` on absolute PATH entries and verify `--root` and `--kill-child`."""
    unshare, nsenter = host_tool("unshare"), host_tool("nsenter")
    missing = [name for name, found in (("unshare", unshare), ("nsenter", nsenter)) if not found]
    if missing:
        raise container.Gap(
            f"util-linux tool missing from PATH: {', '.join(missing)}",
            "install util-linux (unshare and nsenter) on an absolute PATH directory",
        )
    helps: dict[str, str] = {}
    for name, binary in (("unshare", unshare), ("nsenter", nsenter)):
        try:
            done = subprocess.run([binary, "--help"], stdin=subprocess.DEVNULL, capture_output=True,
                                  timeout=15, env=CLEAN_ENV, cwd="/")
        except (OSError, subprocess.SubprocessError) as error:
            raise container.Gap(f"{name} did not answer: {error}", "install util-linux (unshare and nsenter)") from error
        helps[name] = (done.stdout + done.stderr).decode("utf-8", "replace")
    lacks = [flag for flag in ("--root", "--kill-child") if flag not in helps["unshare"]]
    if "--root" not in helps["nsenter"]:
        lacks.append("nsenter --root")
    if lacks:
        raise container.Gap(
            f"util-linux lacks required flags: {', '.join(lacks)}",
            "upgrade util-linux so unshare supports --root/--kill-child and nsenter supports --root",
        )
    assert unshare is not None and nsenter is not None
    return unshare, nsenter


def check_kernel(cgroups: Path = CGROUPS, mounts_path: Path = Path("/proc/mounts"),
                 filesystems_path: Path = Path("/proc/filesystems"), misc_path: Path = Path("/proc/misc"),
                 tun_path: Path = Path("/dev/net/tun"), resolv_path: Path = Path("/etc/resolv.conf")) -> None:
    """Verify host kernel primitives required by B1: cgroup2 with cpu/memory/pids, overlayfs, tun and resolv.conf."""
    missing: list[str] = []
    target = str(cgroups)
    has_cgroup2 = any(len(parts) >= 3 and parts[1] == target and parts[2] == "cgroup2"
                      for line in _read_text(mounts_path).splitlines() if (parts := line.split()))
    if not has_cgroup2:
        missing.append(f"cgroup2 at {target}")
    controllers = set(_read_text(cgroups / "cgroup.controllers").split())
    if not set(CONTROLLERS) <= controllers:
        missing.append("cgroup controllers (" + ", ".join(sorted(set(CONTROLLERS) - controllers)) + ")")
    has_overlay = any(parts[-1] == "overlay" for line in _read_text(filesystems_path).splitlines()
                      if (parts := line.split()))
    if not has_overlay:
        missing.append("overlay filesystem")
    try:
        has_tun = stat.S_ISCHR(os.stat(tun_path).st_mode)
    except OSError:
        has_tun = False
    if not has_tun and "tun" not in _read_text(misc_path).split():
        missing.append("/dev/net/tun")
    if not resolv_path.is_file():
        missing.append(str(resolv_path))
    if missing:
        raise container.Gap(
            f"Linux host lacks Kiri prerequisites: {', '.join(missing)}",
            "run on a Linux host with cgroup v2 (cpu, memory, pids), overlayfs, /dev/net/tun and /etc/resolv.conf",
        )


def unsafe_paths(paths: list[Path], *, strict_links: frozenset[Path] = frozenset()) -> list[str]:
    """Paths not owned by root (uid 0) or writable by group/others (`0o022`); rejects symlinks for `strict_links`."""
    bad: list[str] = []
    seen: set[str] = set()
    for path in paths:
        key = str(path)
        if key in seen:
            continue
        seen.add(key)
        try:
            info = os.lstat(path) if path in strict_links else os.stat(path)
        except OSError:
            bad.append(key)
            continue
        if (path in strict_links and stat.S_ISLNK(info.st_mode)) or info.st_uid != 0 or stat.S_IMODE(info.st_mode) & 0o022:
            bad.append(key)
    return bad


def _unsafe_root_binary(root: Path, binary: Path) -> bool:
    """True when `binary` (allowing Alpine's in-root `pasta -> passt` symlink) is not root-owned, escapes `root`,
    or resolves to a group/other-writable file."""
    try:
        link_info = os.lstat(binary)
    except OSError:
        return True
    if link_info.st_uid != 0:
        return True
    if stat.S_ISLNK(link_info.st_mode):
        try:
            target = binary.resolve(strict=True)
            target.relative_to(root.resolve(strict=True))
            target_info = os.lstat(target)
        except (OSError, ValueError):
            return True
        return (stat.S_ISLNK(target_info.st_mode) or target_info.st_uid != 0
                or bool(stat.S_IMODE(target_info.st_mode) & 0o022))
    return bool(stat.S_IMODE(link_info.st_mode) & 0o022)


def check_ownership(home: Path, root: Path | None = None) -> None:
    """Verify `home`, its existing ancestors, and (when built) `root` and binaries are root-owned with `0o022` clear."""
    ancestors = [path for path in home.parents if os.path.lexists(path)]
    strict: list[Path] = []
    if os.path.lexists(home):
        strict.append(home)
    if root is not None:
        strict.extend([root.parent, root, home / "bin"])
        strict.extend(home / "bin" / name for name in container.KIRI_FILES.values())
        strict.extend(root / "usr" / "bin" / name for name in container.KIRI_FILES.values())
    bad = unsafe_paths([*strict, *ancestors], strict_links=frozenset(strict))
    if root is not None:
        pasta = root / "usr" / "bin" / "pasta"
        if _unsafe_root_binary(root, pasta) and str(pasta) not in bad:
            bad.append(str(pasta))
    if bad:
        raise container.Gap(
            f"Daodan's engine path is not exclusively root-owned (uid 0, mode & 0o022 == 0): {', '.join(bad)}",
            "run as root with a root-owned cache directory (unset XDG_CACHE_HOME and DAODAN_SHARED_DIR; avoid sudo -E)",
        )


def _mkdir_root_owned(target: Path) -> None:
    """Create missing directories up to `target` with explicit `0o755` mode so a permissive umask leaves `0o022` clear."""
    missing = [path for path in reversed((target, *target.parents)) if not path.exists()]
    for folder in missing:
        folder.mkdir(mode=0o755, exist_ok=True)
        folder.chmod(0o755)


def _sync_resolv_conf(root: Path, source: Path = Path("/etc/resolv.conf")) -> None:
    """Copy host `/etc/resolv.conf` into `root/etc/resolv.conf` so `apk` and `pasta` resolve names."""
    target = root / "etc" / "resolv.conf"
    try:
        data = source.read_bytes()
        target.parent.mkdir(parents=True, exist_ok=True)
        if os.path.lexists(target):
            target.unlink()
        target.write_bytes(data)
        target.chmod(0o644)
    except OSError as error:
        raise container.Gap(
            f"could not copy {source} into Daodan's engine root: {error}",
            f"ensure {source} is readable on the host",
        ) from error


def _pasta_version(said: str) -> str | None:
    """Extract installed `passt` version from apk output without regular expressions."""
    marker = "Installing passt ("
    index = said.find(marker)
    if index < 0:
        return None
    rest = said[index + len(marker):]
    end = rest.find(")")
    if end <= 0:
        return None
    version = rest[:end].strip()
    return version if version and not any(ch.isspace() for ch in version) else None


def _install_pasta_in_root(unshare: str, root: Path) -> str:
    """Install `passt` inside `root` via Alpine's `apk` and return the version apk reports."""
    try:
        answer = subprocess.run([unshare, "--mount", "--fork", f"--root={root}", *container.INSTALL_PASTA],
                                stdin=subprocess.DEVNULL, capture_output=True, timeout=300, env=CLEAN_ENV, cwd="/")
    except subprocess.TimeoutExpired:
        answer = None
    except OSError as error:
        raise container.Gap(f"apk could not run in Daodan's engine root: {error}",
                            "check util-linux unshare and retry") from error
    said = " ".join((answer.stdout + answer.stderr).decode("utf-8", "replace").split()) if answer else ""
    version = _pasta_version(said) if answer and answer.returncode == 0 else None
    if version:
        return version
    if "UNTRUSTED" in said:
        remedy = "retry on another connection; Alpine's index must verify against the keys of Daodan's Alpine base"
    elif not answer or "fetching" in said:
        remedy = "check the connection to dl-cdn.alpinelinux.org and retry"
    else:
        remedy = "update Daodan: the repositories of its Alpine release did not give passt"
    raise container.Gap(f"apk did not install pasta into Daodan's engine root: {said or 'no answer within 300 s'}", remedy)


def _extract_alpine(base: Path, root: Path, binaries: Path) -> None:
    """Extract the pinned Alpine minirootfs preserving member modes (`/tmp` 1777) and place Kiri binaries."""
    with tarfile.open(base, "r:gz") as alpine:
        alpine.extractall(root, filter=lambda member, path: tarfile.tar_filter(member, path).replace(
            mode=member.mode, deep=False))
    usr_bin = root / "usr" / "bin"
    usr_bin.mkdir(parents=True, exist_ok=True)
    for name in container.KIRI_FILES.values():
        target = usr_bin / name
        shutil.copyfile(binaries / name, target)
        target.chmod(0o755)


def ensure_root(home: Path, unshare: str, *, resolv_source: Path = Path("/etc/resolv.conf")) -> tuple[Path, str]:
    """Build or reuse Daodan's Alpine + Kiri + pasta root under `home`; returns `(root_path, pasta_version)`."""
    arch = container.architecture()
    made_from = json.dumps([container.ALPINE[arch], container.INSTALL_PASTA, container.KIRI_PACKAGES[arch]]).encode("utf-8")
    folder = home / f"root-{hashlib.sha256(made_from).hexdigest()[:12]}"
    root, record = folder / "root", folder / container.PASTA_RECORD
    if root.is_dir() and record.is_file() and all((root / "usr" / "bin" / name).is_file() for name in REQUIRED_BINARIES):
        check_ownership(home, root)
        return root, record.read_text(encoding="utf-8").strip()
    url, digest = container.ALPINE[arch]
    base = home / Path(url).name
    try:
        if not base.is_file():
            container.download(url, base, sha256=digest)
    except (OSError, ValueError) as error:
        raise container.Gap(f"the Alpine base could not be downloaded: {error}",
                            "check the connection to dl-cdn.alpinelinux.org and retry") from error
    binaries = container.kiri_files(home)
    binaries.chmod(0o755)
    for name in container.KIRI_FILES.values():
        (binaries / name).chmod(0o755)
    partial = home / f".{folder.name}.partial"
    shutil.rmtree(partial, ignore_errors=True)
    partial_root = partial / "root"
    try:
        _mkdir_root_owned(partial_root)
        _extract_alpine(base, partial_root, binaries)
        _sync_resolv_conf(partial_root, source=resolv_source)
        version = _install_pasta_in_root(unshare, partial_root)
        absent = [name for name in REQUIRED_BINARIES if not (partial_root / "usr" / "bin" / name).is_file()]
        if absent:
            raise container.Gap(f"Daodan's engine root lacks {', '.join(absent)}",
                                "retry root installation or update Daodan")
        (partial / container.PASTA_RECORD).write_text(version, encoding="utf-8")
        shutil.rmtree(folder, ignore_errors=True)
        os.replace(partial, folder)
    except BaseException:
        shutil.rmtree(partial, ignore_errors=True)
        raise
    check_ownership(home, root)
    return root, version


def entry_argv(nsenter: str, pid: int) -> tuple[str, ...]:
    """Fixed `nsenter` prefix into the pivoted Kiri engine's mount namespace and root."""
    return (nsenter, "--target", str(pid), "--mount", "--root",
            "/usr/bin/env", "-i", "HOME=/root", container.DOCKER, "-H", container.SOCKET)


def verify_daemon(pid: int, start_time: str, argv: list[str], child: int, child_start: str,
                  log_path: Path | None = None) -> None:
    """Confirm the launcher PID and namespace init child are still the exact processes Daodan started."""
    note = f"; see {log_path}" if log_path else ""
    if pid_starttime(pid) != start_time or pid_cmdline(pid) != argv:
        raise RuntimeError(f"Daodan's Kiri launcher (pid {pid}) is no longer running{note}")
    fields = pid_stat_fields(child)
    if len(fields) <= 19 or fields[19] != child_start or fields[1] != str(pid):
        raise RuntimeError(f"Daodan's Kiri daemon (pid {child}) is no longer running{note}")


def _make_check(pid: int, start_time: str, argv: list[str], child: int, child_start: str,
                log_path: Path | None = None) -> Callable[[], None]:
    return lambda: verify_daemon(pid, start_time, argv, child, child_start, log_path)


def _kill_verified(pid: int, start_time: str, argv: list[str]) -> bool:
    if pid_starttime(pid) != start_time or pid_cmdline(pid) != argv:
        return False
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        return False
    return True


def _clear_cgroup(own: Path, timeout: float = CLEANUP_TIMEOUT) -> None:
    """Terminate any lingering process inside Daodan's dedicated cgroup and remove the cgroup tree bottom-up."""
    if not own.is_dir():
        return
    kill_file = own / "cgroup.kill"
    if any(_read_text(path / "cgroup.procs").strip() for path in cgroup_tree(own)):
        try:
            kill_file.write_text("1", encoding="ascii")
        except OSError:
            me = os.getpid()
            for path in cgroup_tree(own):
                for raw in _read_text(path / "cgroup.procs").split():
                    if raw.isdigit() and int(raw) != me:
                        try:
                            os.kill(int(raw), signal.SIGKILL)
                        except OSError:
                            pass
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and any(_read_text(path / "cgroup.procs").strip() for path in cgroup_tree(own)):
        time.sleep(0.1)
    for path in reversed(cgroup_tree(own)):
        try:
            path.rmdir()
        except OSError:
            pass


def _cleanup_previous(home: Path, own: Path) -> None:
    """Clean up a crashed earlier run's launcher and cgroup while holding `engine.lock`."""
    record_path = home / DAEMON_RECORD
    if record_path.is_file():
        try:
            data = json.loads(record_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        if (isinstance(data.get("pid"), int) and isinstance(data.get("start"), str)
                and isinstance(data.get("argv"), list)):
            _kill_verified(data["pid"], data["start"], data["argv"])
        record_path.unlink(missing_ok=True)
    _clear_cgroup(own)


def _prepare_cgroup(cgroups: Path, own: Path, log_path: Path) -> None:
    """Ensure `cpu`, `memory` and `pids` are delegated on `cgroups` and create `own`."""
    present = _read_text(cgroups / "cgroup.subtree_control").split()
    lacking = [name for name in CONTROLLERS if name not in present]
    if lacking:
        try:
            (cgroups / "cgroup.subtree_control").write_text(" ".join("+" + name for name in lacking), encoding="ascii")
        except OSError as error:
            raise container.Gap(
                f"cgroup.subtree_control refused {', '.join(lacking)}: {error}",
                f"enable cpu, memory and pids controllers on {cgroups}; see {log_path}",
            ) from error
    try:
        own.mkdir()
    except OSError as error:
        raise container.Gap(f"could not create engine cgroup {own}: {error}", f"see {log_path}") from error
    controllers = set(_read_text(own / "cgroup.controllers").split())
    if not set(CONTROLLERS) <= controllers:
        _clear_cgroup(own)
        raise container.Gap(
            f"engine cgroup {own} lacks controllers {', '.join(sorted(set(CONTROLLERS) - controllers))}",
            f"enable cpu, memory and pids on {cgroups}; see {log_path}",
        )


def _daemon_log_tail(home: Path) -> str:
    lines = _read_text(home / "daemon.log").strip().splitlines()
    return lines[-1] if lines else "no output"


def _write_daemon_record(home: Path, record: dict) -> None:
    target = home / DAEMON_RECORD
    tmp = home / f".{DAEMON_RECORD}.tmp"
    tmp.write_text(json.dumps(record), encoding="utf-8")
    tmp.chmod(0o600)
    os.replace(tmp, target)


def _wait_for_child(daemon: subprocess.Popen, expected_argv: list[str],
                    timeout: float = CHILD_TIMEOUT) -> tuple[int, str] | None:
    """Wait until `/bin/sh` execs `unshare` and forks the namespace's PID 1 child."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and daemon.poll() is None:
        if pid_cmdline(daemon.pid) == expected_argv:
            child = _find_child(daemon.pid)
            if child is not None:
                child_start = pid_starttime(child)
                if child_start is not None:
                    return child, child_start
        time.sleep(0.05)
    return None


def _wait_for_leaf(daemon: subprocess.Popen, own: Path, timeout: float = LEAF_TIMEOUT) -> bool:
    """Wait until the inner script moves itself into `own/daemon`."""
    deadline = time.monotonic() + timeout
    leaf_procs = own / "daemon" / "cgroup.procs"
    while time.monotonic() < deadline and daemon.poll() is None:
        if _read_text(leaf_procs).strip():
            return True
        time.sleep(0.05)
    return False


def _acquire_lock(home: Path) -> contextlib.ExitStack:
    """The locks of the engine (`container.engine_locks`), all or none."""
    import fcntl
    with contextlib.ExitStack() as held:
        for path in container.engine_locks(home):
            lock = path.open("a+b")
            held.callback(_release_lock, lock)
            try:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as error:
                raise container.Gap("Daodan's container engine is busy with another operation",
                                    "wait until it ends and retry") from error
        return held.pop_all()


def _release_lock(lock) -> None:
    import fcntl
    try:
        fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
    except OSError:
        pass
    lock.close()


def _terminate_launcher(daemon: subprocess.Popen, start_time: str, allowed_argvs: tuple[list[str], ...]) -> None:
    if daemon.poll() is None and start_time and pid_starttime(daemon.pid) == start_time:
        if pid_cmdline(daemon.pid) in allowed_argvs:
            try:
                os.kill(daemon.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    try:
        daemon.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass


def _launch_and_handoff(unshare: str, root: Path, own: Path, home: Path,
                        origin: Path) -> tuple[subprocess.Popen, str, list[str], int, str]:
    """Start `unshare` inside `own`, move the launcher back to `origin`, and return verified PIDs."""
    unshare_argv = [
        unshare, "--mount", "--pid", "--cgroup", "--uts", "--ipc", "--fork",
        "--kill-child", "--propagation", "private",
        "/bin/sh", "-c", PIVOT, "daodan-kiri", str(root), INNER, container.DAEMON,
    ]
    launch_argv = [
        "/bin/sh", "-c", 'echo $$ > "$1" && shift && exec "$@"',
        "daodan-cgroup", str(own / "cgroup.procs"), *unshare_argv,
    ]
    with (home / "daemon.log").open("wb") as log:
        daemon = subprocess.Popen(launch_argv, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                  env=CLEAN_ENV, cwd="/", start_new_session=True)
    launcher_start = pid_starttime(daemon.pid) or ""
    allowed = (unshare_argv, launch_argv)
    found = _wait_for_child(daemon, unshare_argv)
    if found is None or not launcher_start:
        _terminate_launcher(daemon, launcher_start, allowed)
        raise container.Gap(f"Daodan's Kiri did not start: {_daemon_log_tail(home)}", f"see {home / 'daemon.log'}")
    child, child_start = found
    _write_daemon_record(home, {"pid": daemon.pid, "start": launcher_start, "argv": unshare_argv,
                                "child": child, "child_start": child_start, "cgroup": str(own)})
    if not _wait_for_leaf(daemon, own):
        _terminate_launcher(daemon, launcher_start, (unshare_argv,))
        raise container.Gap(f"Daodan's Kiri did not enter its cgroup leaf: {_daemon_log_tail(home)}",
                            f"see {home / 'daemon.log'}")
    try:
        (origin / "cgroup.procs").write_text(str(daemon.pid), encoding="ascii")
    except OSError as error:
        _terminate_launcher(daemon, launcher_start, (unshare_argv,))
        raise container.Gap(f"could not move launcher out of engine cgroup: {error}",
                            f"see {home / 'daemon.log'}") from error
    return daemon, launcher_start, unshare_argv, child, child_start


def _wait_until_ready(engine: container.Engine, daemon: subprocess.Popen, home: Path) -> container.Engine:
    """Poll Kiri's socket until `docker version` answers `linux` or `READY_TIMEOUT` elapses."""
    deadline = time.monotonic() + READY_TIMEOUT
    while time.monotonic() < deadline and daemon.poll() is None:
        try:
            answer = container.cli(engine, "version", "--format", "{{.Server.Os}}", timeout=30)
        except RuntimeError:
            break
        except subprocess.TimeoutExpired:
            continue
        if answer.returncode == 0 and answer.stdout.strip() == b"linux":
            return engine
        time.sleep(0.5)
    engine.stop()
    raise container.Gap(f"Daodan's Kiri did not start: {_daemon_log_tail(home)}", f"see {home / 'daemon.log'}")


def start() -> container.Engine:
    """Start Daodan's Kiri on Linux as root in isolated namespaces (`pivot_root` + `daemon` cgroup leaf)."""
    if getattr(os, "geteuid", lambda: -1)() != 0:
        raise container.Gap(*container.NO_KIRI_LINUX_USER)
    check_lsm()
    unshare, nsenter = check_tools()
    check_kernel()
    home = container.engine_home()
    check_ownership(home)
    _mkdir_root_owned(home)
    free = shutil.disk_usage(home).free
    if free < container.ENGINE_DISK_MIN:
        raise container.Gap(
            f"{free / 2**20:.0f} MB free on the disk of {home}; "
            f"Daodan's engine needs {container.ENGINE_DISK_MIN / 2**30:.0f} GB",
            f"free space on {home.anchor or home}",
        )
    lock = _acquire_lock(home)
    own = CGROUPS / CGROUP_NAME
    log_path = home / "daemon.log"
    daemon = None
    launcher_start, unshare_argv = "", []
    try:
        root, pasta = ensure_root(home, unshare)
        _cleanup_previous(home, own)
        _prepare_cgroup(CGROUPS, own, log_path)
        _sync_resolv_conf(root)
        daemon, launcher_start, unshare_argv, child, child_start = _launch_and_handoff(
            unshare, root, own, home, own_cgroup_path(CGROUPS))
    except BaseException:
        if daemon is not None:
            _terminate_launcher(daemon, launcher_start, (unshare_argv,))
        _clear_cgroup(own)
        (home / DAEMON_RECORD).unlink(missing_ok=True)
        lock.close()
        raise

    stopped = False

    def stop() -> None:
        nonlocal stopped
        if stopped:
            return
        stopped = True
        _terminate_launcher(daemon, launcher_start, (unshare_argv,))
        _clear_cgroup(own)
        (home / DAEMON_RECORD).unlink(missing_ok=True)
        lock.close()

    check = _make_check(daemon.pid, launcher_start, unshare_argv, child, child_start, log_path)
    engine = container.Engine(f"daodan-kiri@{container.KIRI_VERSION}+pasta@{pasta}",
                              entry_argv(nsenter, daemon.pid), stop, check)
    return _wait_until_ready(engine, daemon, home)


def is_linux_engine(engine: container.Engine) -> bool:
    """Whether `engine` is a Linux Kiri daemon entered via `nsenter`."""
    return len(engine.argv) >= 5 and os.path.basename(engine.argv[0]) == "nsenter" and engine.argv[1] == "--target"


def handoff_engine(name: str) -> container.Engine:
    """Reconstruct a borrowed Linux Kiri `Engine` in a child process from root-owned `daemon.json` only."""
    home = container.engine_home()
    check_ownership(home)
    nsenter = host_tool("nsenter")
    if not nsenter:
        raise container.Gap("util-linux nsenter is not installed on PATH", "install util-linux")
    record_path = home / DAEMON_RECORD
    try:
        data = json.loads(record_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise container.Gap(f"Daodan's Kiri daemon record is unavailable: {error}",
                            f"see {home / 'daemon.log'}") from error
    pid, start_time, argv = data.get("pid"), data.get("start"), data.get("argv")
    child, child_start = data.get("child"), data.get("child_start")
    if not (isinstance(pid, int) and isinstance(start_time, str) and isinstance(argv, list)
            and isinstance(child, int) and isinstance(child_start, str)):
        raise container.Gap("Daodan's Kiri daemon record is malformed", f"see {home / 'daemon.log'}")
    log_path = home / "daemon.log"
    check = _make_check(pid, start_time, argv, child, child_start, log_path)
    try:
        check()
    except RuntimeError as error:
        raise container.Gap(str(error), f"see {log_path}") from error
    return container.Engine(name, entry_argv(nsenter, pid), check=check)
