"""Unit tests for Daodan's Linux root Kiri engine (`daodan.core.kiri_linux`, Phase B1).

All tests run without starting a real container or touching host namespaces/cgroups.
"""
from __future__ import annotations

import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import types
from pathlib import Path
from unittest import mock

import pytest

from daodan.core import container
from daodan.core import kiri_linux
from daodan.core import node_preparation


def _fake_stat(uid: int = 0, mode: int = stat.S_IFDIR | 0o755):
    return types.SimpleNamespace(st_uid=uid, st_gid=0, st_mode=mode)


def _alpine_tarball(path: Path) -> Path:
    with tarfile.open(path, "w:gz") as out:
        tmp_dir = tarfile.TarInfo("tmp")
        tmp_dir.type = tarfile.DIRTYPE
        tmp_dir.mode = 0o1777
        out.addfile(tmp_dir)
        for name, content in {
            "etc/alpine-release": b"3.24.4\n",
            "etc/apk/keys/alpine.rsa.pub": b"a key\n",
        }.items():
            info = tarfile.TarInfo(name)
            info.size = len(content)
            info.mode = 0o644
            out.addfile(info, io.BytesIO(content))
    return path


def test_check_lsm_refuses_apparmor_enabled_and_selinux_enforcing(tmp_path):
    aa = tmp_path / "apparmor"
    se = tmp_path / "selinux"
    # Absent: allowed
    kiri_linux.check_lsm(aa, se)
    # Disabled AppArmor + permissive SELinux: allowed
    aa.write_text("N\n", encoding="utf-8")
    se.write_text("0\n", encoding="utf-8")
    kiri_linux.check_lsm(aa, se)
    # AppArmor enabled: Gap
    aa.write_text("Y\n", encoding="utf-8")
    with pytest.raises(container.Gap, match="AppArmor"):
        kiri_linux.check_lsm(aa, se)
    # SELinux enforcing: Gap
    aa.write_text("N\n", encoding="utf-8")
    se.write_text("1\n", encoding="utf-8")
    with pytest.raises(container.Gap, match="SELinux"):
        kiri_linux.check_lsm(aa, se)


def test_check_tools_requires_unshare_nsenter_and_namespace_flags(monkeypatch):
    monkeypatch.setattr(kiri_linux, "host_tool", lambda name: None if name == "nsenter" else "/usr/bin/unshare")
    with pytest.raises(container.Gap, match="nsenter"):
        kiri_linux.check_tools()

    monkeypatch.setattr(kiri_linux, "host_tool", lambda name: f"/usr/bin/{name}")
    missing_flag = subprocess.CompletedProcess([], 0, b"Usage: unshare --root\n", b"")
    with mock.patch.object(kiri_linux.subprocess, "run", return_value=missing_flag):
        with pytest.raises(container.Gap, match="--kill-child"):
            kiri_linux.check_tools()

    ok_unshare = subprocess.CompletedProcess([], 0, b" --root --kill-child ", b"")
    ok_nsenter = subprocess.CompletedProcess([], 0, b" --root ", b"")
    with mock.patch.object(kiri_linux.subprocess, "run", side_effect=[ok_unshare, ok_nsenter]):
        assert kiri_linux.check_tools() == ("/usr/bin/unshare", "/usr/bin/nsenter")


def test_check_kernel_reports_missing_prerequisites(tmp_path):
    cgroups = tmp_path / "cgroup"
    cgroups.mkdir()
    mounts = tmp_path / "mounts"
    filesystems = tmp_path / "filesystems"
    misc = tmp_path / "misc"
    tun = tmp_path / "no-tun"
    resolv = tmp_path / "resolv.conf"

    mounts.write_text("proc /proc proc rw 0 0\n", encoding="utf-8")
    filesystems.write_text("nodev tmpfs\n", encoding="utf-8")
    misc.write_text("10 loop\n", encoding="utf-8")
    with pytest.raises(container.Gap) as caught:
        kiri_linux.check_kernel(cgroups, mounts, filesystems, misc, tun, resolv)
    for expected in ("cgroup2", "cgroup controllers", "overlay", "/dev/net/tun", str(resolv)):
        assert expected in caught.value.cause

    mounts.write_text(f"cgroup2 {cgroups} cgroup2 rw 0 0\n", encoding="utf-8")
    (cgroups / "cgroup.controllers").write_text("cpuset cpu io memory pids\n", encoding="utf-8")
    filesystems.write_text("nodev overlay\n", encoding="utf-8")
    misc.write_text("200 tun\n", encoding="utf-8")
    resolv.write_text("nameserver 1.1.1.1\n", encoding="utf-8")
    kiri_linux.check_kernel(cgroups, mounts, filesystems, misc, tun, resolv)


def test_check_ownership_rejects_non_root_group_writable_symlinks_and_sudo_e(tmp_path, monkeypatch):
    home = tmp_path / "root" / ".cache" / "daodan" / "engines" / "kiri" / container.KIRI_VERSION
    home.mkdir(parents=True)

    # All root-owned 0o755: passes
    monkeypatch.setattr(kiri_linux.os, "stat", lambda _p: _fake_stat(0, stat.S_IFDIR | 0o755))
    monkeypatch.setattr(kiri_linux.os, "lstat", lambda _p: _fake_stat(0, stat.S_IFDIR | 0o755))
    kiri_linux.check_ownership(home)

    # User-owned ancestor (sudo -E keeping user's XDG_CACHE_HOME): fails
    user_dir = tmp_path / "root"
    monkeypatch.setattr(kiri_linux.os, "stat", lambda p: _fake_stat(1000 if Path(p) == user_dir else 0))
    with pytest.raises(container.Gap, match="not exclusively root-owned") as caught:
        kiri_linux.check_ownership(home)
    assert str(user_dir) in caught.value.cause
    assert "sudo -E" in caught.value.remedy

    # Group-writable home: fails
    monkeypatch.setattr(kiri_linux.os, "stat", lambda _p: _fake_stat(0, stat.S_IFDIR | 0o755))
    monkeypatch.setattr(
        kiri_linux.os,
        "lstat",
        lambda p: _fake_stat(0, stat.S_IFDIR | (0o775 if Path(p) == home else 0o755)),
    )
    with pytest.raises(container.Gap, match="not exclusively root-owned"):
        kiri_linux.check_ownership(home)

    # Symlink on home: fails
    monkeypatch.setattr(
        kiri_linux.os,
        "lstat",
        lambda p: _fake_stat(0, (stat.S_IFLNK | 0o777) if Path(p) == home else (stat.S_IFDIR | 0o755)),
    )
    with pytest.raises(container.Gap, match="not exclusively root-owned"):
        kiri_linux.check_ownership(home)


@pytest.mark.skipif(os.name == "nt", reason="POSIX symlinks and permissions")
def test_check_ownership_accepts_in_root_pasta_symlink_and_rejects_escape(tmp_path, monkeypatch):
    home = tmp_path / "home"
    root = home / "root-abc" / "root"
    usr_bin = root / "usr" / "bin"
    (home / "bin").mkdir(parents=True)
    usr_bin.mkdir(parents=True)
    for name in container.KIRI_FILES.values():
        (home / "bin" / name).write_bytes(b"bin")
        (usr_bin / name).write_bytes(b"bin")
    passt = usr_bin / "passt"
    passt.write_bytes(b"passt")
    passt.chmod(0o755)
    pasta = usr_bin / "pasta"
    pasta.symlink_to("passt")

    real_lstat = os.lstat

    def root_lstat(p):
        info = real_lstat(p)
        mode = stat.S_IFLNK | 0o777 if stat.S_ISLNK(info.st_mode) else (stat.S_IFMT(info.st_mode) | 0o755)
        return _fake_stat(0, mode)

    monkeypatch.setattr(kiri_linux.os, "stat", lambda _p: _fake_stat(0, stat.S_IFDIR | 0o755))
    monkeypatch.setattr(kiri_linux.os, "lstat", root_lstat)
    kiri_linux.check_ownership(home, root)

    # Symlink escaping `root` must be rejected
    outside = tmp_path / "outside"
    outside.write_bytes(b"evil")
    pasta.unlink()
    pasta.symlink_to(outside)
    with pytest.raises(container.Gap, match="pasta"):
        kiri_linux.check_ownership(home, root)


def test_ensure_root_builds_alpine_copies_resolv_installs_pasta_and_reuses_cache(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    served = tmp_path / "served"
    served.mkdir()
    binaries = tmp_path / "bin"
    binaries.mkdir()
    arch = container.architecture()
    _alpine_tarball(served / Path(container.ALPINE[arch][0]).name)
    for name in container.KIRI_FILES.values():
        (binaries / name).write_bytes(name.encode())
    resolv = tmp_path / "host-resolv.conf"
    resolv.write_text("nameserver 1.1.1.1\n", encoding="utf-8")

    fetched: list[tuple[str, str | None]] = []
    apk_calls: list[list[str]] = []

    def fake_download(url, target, *, sha256=None):
        fetched.append((url, sha256))
        return Path(shutil.copyfile(served / Path(url).name, target))

    def fake_run(argv, **kwargs):
        apk_calls.append(argv)
        root_arg = next(part.removeprefix("--root=") for part in argv if part.startswith("--root="))
        root_path = Path(root_arg)
        # Host resolv.conf must already be copied before apk runs
        assert (root_path / "etc" / "resolv.conf").read_text(encoding="utf-8") == "nameserver 1.1.1.1\n"
        pasta_bin = root_path / "usr" / "bin" / "pasta"
        pasta_bin.write_bytes(b"pasta")
        pasta_bin.chmod(0o755)
        return subprocess.CompletedProcess(
            argv, 0, b"(1/1) Installing passt (2026.05.26-r0)\nOK: 8784 KiB in 17 packages\n", b""
        )

    monkeypatch.setattr(container, "download", fake_download)
    monkeypatch.setattr(container, "kiri_files", lambda _home: binaries)
    monkeypatch.setattr(kiri_linux, "check_ownership", lambda *_a, **_kw: None)
    monkeypatch.setattr(kiri_linux.subprocess, "run", fake_run)

    root, pasta = kiri_linux.ensure_root(home, "/usr/bin/unshare", resolv_source=resolv)
    assert pasta == "2026.05.26-r0"
    assert fetched == [container.ALPINE[arch]]
    assert len(apk_calls) == 1
    assert apk_calls[0][-len(container.INSTALL_PASTA):] == list(container.INSTALL_PASTA)
    assert all((root / "usr" / "bin" / name).is_file() for name in kiri_linux.REQUIRED_BINARIES)
    if os.name != "nt":
        assert stat.S_IMODE(os.stat(root / "tmp").st_mode) == 0o1777

    # Second call reuses cached root without downloading or running apk
    root2, pasta2 = kiri_linux.ensure_root(home, "/usr/bin/unshare", resolv_source=resolv)
    assert (root2, pasta2) == (root, pasta)
    assert len(apk_calls) == 1

    # Pin change triggers fresh build in a new folder
    monkeypatch.setattr(container, "INSTALL_PASTA", (*container.INSTALL_PASTA, "ca-certificates"))
    root3, _ = kiri_linux.ensure_root(home, "/usr/bin/unshare", resolv_source=resolv)
    assert root3 != root
    assert len(apk_calls) == 2


def test_ensure_root_cleans_partial_and_classifies_apk_failures(tmp_path, monkeypatch):
    served = tmp_path / "served"
    served.mkdir()
    binaries = tmp_path / "bin"
    binaries.mkdir()
    arch = container.architecture()
    _alpine_tarball(served / Path(container.ALPINE[arch][0]).name)
    for name in container.KIRI_FILES.values():
        (binaries / name).write_bytes(name.encode())
    resolv = tmp_path / "host-resolv.conf"
    resolv.write_text("nameserver 1.1.1.1\n", encoding="utf-8")

    monkeypatch.setattr(container, "download", lambda url, target, sha256=None: Path(shutil.copyfile(served / Path(url).name, target)))
    monkeypatch.setattr(container, "kiri_files", lambda _home: binaries)
    monkeypatch.setattr(kiri_linux, "check_ownership", lambda *_a, **_kw: None)

    fetching = "WARNING: fetching https://dl-cdn.alpinelinux.org/alpine/v3.24/main/x86_64/APKINDEX.tar.gz: "
    unselected = "ERROR: unable to select packages:\n  passt (no such package)\n"
    cases = (
        (subprocess.CompletedProcess([], 1, b"", f"{fetching}DNS transient error\n{unselected}".encode()), "DNS", "connection"),
        (subprocess.CompletedProcess([], 1, b"", f"{fetching}UNTRUSTED signature\n{unselected}".encode()), "UNTRUSTED", "keys"),
        (subprocess.CompletedProcess([], 1, b"", unselected.encode()), "no such package", "update Daodan"),
        (subprocess.TimeoutExpired("unshare", 300), "300 s", "connection"),
    )
    for idx, (outcome, expected_cause, expected_remedy) in enumerate(cases):
        home = tmp_path / f"home-{idx}"
        home.mkdir()
        if isinstance(outcome, BaseException):
            monkeypatch.setattr(kiri_linux.subprocess, "run", mock.Mock(side_effect=outcome))
        else:
            monkeypatch.setattr(kiri_linux.subprocess, "run", mock.Mock(return_value=outcome))
        with pytest.raises(container.Gap) as caught:
            kiri_linux.ensure_root(home, "/usr/bin/unshare", resolv_source=resolv)
        assert expected_cause in caught.value.cause
        assert expected_remedy in caught.value.remedy
        assert not list(home.glob("*.partial"))
        assert not list(home.glob("root-*"))


def test_start_launches_pivot_leaf_guards_cli_and_cleans_up_on_stop(tmp_path, monkeypatch):
    home = tmp_path / "home"
    root = home / "root-abc" / "root"
    (root / "etc").mkdir(parents=True)
    cgroups = tmp_path / "cgroup"
    origin = cgroups / "session.scope"
    origin.mkdir(parents=True)
    (cgroups / "cgroup.subtree_control").write_text("cpu memory pids\n", encoding="utf-8")
    (origin / "cgroup.procs").write_text("", encoding="utf-8")

    events: list[tuple] = []
    state = {"launcher_alive": True, "launcher_start": "1001", "child_start": "1005", "unshare_argv": []}

    class FakePopen:
        pid = 4242

        def __init__(self, argv, **kwargs):
            events.append(("popen", list(argv), kwargs.get("cwd")))
            # Simulate `/bin/sh -c 'echo $$ > "$1" && shift && exec "$@"' daodan-cgroup <procs> <unshare>...`
            state["unshare_argv"] = list(argv[5:])
            own = cgroups / kiri_linux.CGROUP_NAME
            (own / "cgroup.controllers").write_text("cpu memory pids\n", encoding="utf-8")
            (own / "daemon").mkdir(exist_ok=True)
            (own / "daemon" / "cgroup.procs").write_text("4243\n", encoding="utf-8")

        def poll(self):
            return None if state["launcher_alive"] else -9

        def wait(self, timeout=None):
            state["launcher_alive"] = False
            return -9

    class FakeLock:
        def close(self):
            events.append(("unlock",))

    def fake_prepare_cgroup(_cgroups, own, _log):
        own.mkdir()
        (own / "cgroup.controllers").write_text("cpu memory pids\n", encoding="utf-8")
        (own / "cgroup.procs").write_text("", encoding="utf-8")

    def fake_kill(pid, sig):
        events.append(("kill", pid, sig))
        state["launcher_alive"] = False
        leaf = cgroups / kiri_linux.CGROUP_NAME / "daemon" / "cgroup.procs"
        if leaf.exists():
            leaf.write_text("", encoding="utf-8")

    # On real cgroupfs, kernel pseudo-files (`cgroup.*`) do not block `rmdir()`; emulate that on ext4 `tmp_path`.
    real_rmdir = Path.rmdir
    removed_cgroups: list[Path] = []

    def fake_cgroup_rmdir(self: Path) -> None:
        if cgroups in self.parents:
            for item in list(self.iterdir()):
                if item.is_file() and item.name.startswith("cgroup."):
                    item.unlink()
            removed_cgroups.append(self)
        real_rmdir(self)

    monkeypatch.setattr(Path, "rmdir", fake_cgroup_rmdir)

    def fake_stat_fields(pid):
        if not state["launcher_alive"]:
            return []
        if pid == 4242:
            return ["S", "1", *(["0"] * 17), state["launcher_start"]]
        if pid == 4243:
            return ["S", "4242", *(["0"] * 17), state["child_start"]]
        return []

    monkeypatch.setattr(kiri_linux.os, "geteuid", lambda: 0, raising=False)
    monkeypatch.setattr(kiri_linux, "CGROUPS", cgroups)
    monkeypatch.setattr(kiri_linux, "check_lsm", lambda: None)
    monkeypatch.setattr(kiri_linux, "check_tools", lambda: ("/usr/bin/unshare", "/usr/bin/nsenter"))
    monkeypatch.setattr(kiri_linux, "check_kernel", lambda: None)
    monkeypatch.setattr(kiri_linux, "check_ownership", lambda *_a, **_kw: None)
    monkeypatch.setattr(kiri_linux, "ensure_root", lambda _h, _u: (root, "2026.05.26-r0"))
    monkeypatch.setattr(kiri_linux, "_acquire_lock", lambda _h: FakeLock())
    monkeypatch.setattr(kiri_linux, "_release_lock", lambda lock: lock.close())
    monkeypatch.setattr(kiri_linux, "_prepare_cgroup", fake_prepare_cgroup)
    monkeypatch.setattr(kiri_linux, "own_cgroup_path", lambda _cg=cgroups: origin)
    monkeypatch.setattr(kiri_linux, "_sync_resolv_conf", lambda r: events.append(("resolv", str(r))))
    monkeypatch.setattr(kiri_linux, "_find_child", lambda ppid: 4243 if ppid == 4242 else None)
    monkeypatch.setattr(kiri_linux, "pid_stat_fields", fake_stat_fields)
    monkeypatch.setattr(kiri_linux, "pid_cmdline", lambda pid: list(state["unshare_argv"]) if pid == 4242 and state["launcher_alive"] else [])
    monkeypatch.setattr(kiri_linux.subprocess, "Popen", FakePopen)
    monkeypatch.setattr(kiri_linux.os, "kill", fake_kill)
    monkeypatch.setattr(container, "engine_home", lambda: home)
    monkeypatch.setattr(container.shutil, "disk_usage", lambda _p: types.SimpleNamespace(free=10 * 2**30))

    cli_calls: list[tuple] = []

    def fake_run(argv, **kwargs):
        cli_calls.append(tuple(argv))
        return subprocess.CompletedProcess(argv, 0, b"linux\n", b"")

    monkeypatch.setattr(container.subprocess, "run", fake_run)

    engine = kiri_linux.start()
    assert engine.name == f"daodan-kiri@{container.KIRI_VERSION}+pasta@2026.05.26-r0"
    assert engine.argv == (
        "/usr/bin/nsenter", "--target", "4242", "--mount", "--root",
        "/usr/bin/env", "-i", "HOME=/root", "/usr/bin/docker", "-H", container.SOCKET,
    )
    assert ("resolv", str(root)) in events
    assert (origin / "cgroup.procs").read_text(encoding="ascii") == "4242"
    assert (home / kiri_linux.DAEMON_RECORD).is_file()
    # Unshare invocation uses pivot_root + leaf + DEVICES + container.DAEMON with cwd="/"
    popen_event = next(e for e in events if e[0] == "popen")
    assert popen_event[2] == "/"
    assert "pivot_root" in " ".join(state["unshare_argv"])
    assert kiri_linux.LEAF in state["unshare_argv"] or any(kiri_linux.LEAF in part for part in state["unshare_argv"])
    assert container.DAEMON in state["unshare_argv"]

    # Verified CLI works while launcher+child identity holds
    assert container.cli(engine, "info").returncode == 0
    calls_before = len(cli_calls)

    # PID reuse / start_time change blocks `container.cli` BEFORE running nsenter
    state["launcher_start"] = "9999"
    with pytest.raises(RuntimeError, match="no longer running"):
        container.cli(engine, "info")
    assert len(cli_calls) == calls_before

    # Restore start_time so verified stop kills the launcher and cleans cgroups + record + lock
    state["launcher_start"] = "1001"
    engine.stop()
    assert removed_cgroups == [cgroups / kiri_linux.CGROUP_NAME / "daemon", cgroups / kiri_linux.CGROUP_NAME]
    assert not (cgroups / kiri_linux.CGROUP_NAME).exists()
    assert not (home / kiri_linux.DAEMON_RECORD).exists()
    assert ("unlock",) in events


def test_a_daodan_on_another_kiri_holds_the_one_engine_too(tmp_path):
    """Two versions have two homes and one cgroup: whoever works first turns the other away, in both directions, also
    one on Kiri 0.3.2, which asks only for the lock of its own home and may not have made that file yet."""
    import fcntl
    old, new = tmp_path / "0.3.2", tmp_path / "0.4.0"
    new.mkdir()
    old.mkdir()
    working = kiri_linux._acquire_lock(new)
    with (old / "engine.lock").open("a+b") as released, pytest.raises(BlockingIOError):
        fcntl.flock(released.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    working.close()
    working = kiri_linux._acquire_lock(old)
    with pytest.raises(container.Gap, match="busy"):
        kiri_linux._acquire_lock(new)
    working.close()
    working = kiri_linux._acquire_lock(new)
    with pytest.raises(container.Gap, match="busy"):
        kiri_linux._acquire_lock(old)
    working.close()
    kiri_linux._acquire_lock(old).close()


def test_start_checks_free_disk_before_downloading(tmp_path, monkeypatch):
    home = tmp_path / "home"
    monkeypatch.setattr(kiri_linux.os, "geteuid", lambda: 0, raising=False)
    monkeypatch.setattr(kiri_linux, "check_lsm", lambda: None)
    monkeypatch.setattr(kiri_linux, "check_tools", lambda: ("/usr/bin/unshare", "/usr/bin/nsenter"))
    monkeypatch.setattr(kiri_linux, "check_kernel", lambda: None)
    monkeypatch.setattr(kiri_linux, "check_ownership", lambda *_a, **_kw: None)
    monkeypatch.setattr(container, "engine_home", lambda: home)
    monkeypatch.setattr(kiri_linux.shutil, "disk_usage", lambda _p: types.SimpleNamespace(free=100 * 2**20))
    fetched = mock.Mock()
    monkeypatch.setattr(container, "download", fetched)

    with pytest.raises(container.Gap, match="free"):
        kiri_linux.start()
    fetched.assert_not_called()


def test_linux_node_preparation_handoff_reconstructs_nsenter_and_guards_pid(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    argv = ["/usr/bin/unshare", "--mount", "--pid"]
    (home / kiri_linux.DAEMON_RECORD).write_text(
        json.dumps({"pid": 5555, "start": "2001", "argv": argv, "child": 5556, "child_start": "2002"}),
        encoding="utf-8",
    )
    alive = {"ok": True}

    def fake_stat_fields(pid):
        if not alive["ok"]:
            return []
        if pid == 5555:
            return ["S", "1", *(["0"] * 17), "2001"]
        if pid == 5556:
            return ["S", "5555", *(["0"] * 17), "2002"]
        return []

    monkeypatch.setattr(container, "engine_home", lambda: home)
    monkeypatch.setattr(kiri_linux, "check_ownership", lambda *_a, **_kw: None)
    monkeypatch.setattr(kiri_linux, "host_tool", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(kiri_linux, "pid_stat_fields", fake_stat_fields)
    monkeypatch.setattr(kiri_linux, "pid_cmdline", lambda pid: argv if pid == 5555 and alive["ok"] else [])
    monkeypatch.setattr(node_preparation.sys, "platform", "linux")

    stopped: list[bool] = []
    owned = container.Engine(
        "daodan-kiri@0.3.0+pasta@2026.05.26-r0",
        kiri_linux.entry_argv("/usr/bin/nsenter", 5555),
        lambda: stopped.append(True),
        lambda: kiri_linux.verify_daemon(5555, "2001", argv, 5556, "2002"),
    )
    with node_preparation.analysis():
        borrowed = node_preparation.windows_engine(lambda: owned)
        borrowed.stop()
        assert not stopped
        with monkeypatch.context() as child:
            child.setenv(node_preparation.CHILD_ENV, node_preparation.child_environment()[node_preparation.CHILD_ENV])
            child.setattr(node_preparation, "SESSION", type(node_preparation.SESSION)("child", default=None))
            child.setattr(node_preparation, "OWNED_ENGINE", type(node_preparation.OWNED_ENGINE)("child_engine", default=None))
            remote = node_preparation.windows_engine(lambda: pytest.fail("child tried to reacquire daemon"))
            assert remote.name == owned.name
            assert remote.argv == owned.argv
            remote.check()
            alive["ok"] = False
            with pytest.raises(RuntimeError, match="no longer running"):
                remote.check()
            remote.stop()
        assert not stopped
    assert stopped == [True]
