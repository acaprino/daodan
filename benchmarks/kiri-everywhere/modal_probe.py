"""B1 of the plan «Kiri di Daodan come unico motore»: Daodan's pinned Kiri started on Linux as root, in namespaces of
its own, measured in a Modal VM Sandbox (`README.md`: the question, the parameters, M1 to M9 and the decision rule).

The probe runs only inside the sandbox, as root: the local entrypoint creates the sandbox, starts this same file in
it (`inside`) and writes the JSON it prints. Nothing of the probe runs on the machine that launches it. The pins, the
download, the rpm reader and the daemon's script are Daodan's own (`daodan.core.container`, copied into the image);
the host's side uses the official tools: util-linux (`unshare`, `nsenter`), iproute2 (`ip -j`) and nftables (`nft -j`).

    modal run benchmarks/kiri-everywhere/modal_probe.py --out benchmarks/kiri-everywhere/results/<file>.json
    modal run benchmarks/kiri-everywhere/modal_probe.py --cgroup plan \
        --out benchmarks/kiri-everywhere/results/<file>.json

Standard library plus modal.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

try:
    import modal
except ImportError:  # inside the sandbox, where only the probe runs
    modal = None

VARIANTS = ("leaf", "plan")  # `--cgroup`, README «Parametri»
ROOT_MODES = ("pivot", "chroot")  # `--root-mode`, README «Parametri»
OLD_ROOT = ".daodan-old-root"  # where `pivot_root` puts the host's root, unmounted at once
MARKER = "DAODAN_KIRI_PROBE"  # set only by the entrypoint's exec in the sandbox
PROBE_PATH = "/repo/kiri_probe.py"
CUT = 4000  # characters of a command's output kept in the result
LOG_CUT = 64 * 1024  # bytes of daemon.log kept
CGROUPS = Path("/sys/fs/cgroup")
OWN_CGROUP = "daodan-kiri-probe"  # the launcher's cgroup, in place of a user's session scope
CONTROLLERS = ("cpu", "memory", "pids")
CLEAN_ENV = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "/root"}
NETWORK = "daodan-probe-internal"
LIMITED = "daodan-probe-limits"
DURING = "daodan-probe-during"  # a container kept on NETWORK while M6 takes the host's snapshot
GATEWAY_PORT, HOST_PORT = 18099, 18098
WORD = "daodan-kiri-probe-word"
MEMORY, PIDS, CPU_MAX = 64 * 2**20, 32, "50000 100000"  # `--memory 64m --pids-limit 32 --cpus 0.5`
TIMEOUT_READY = 90

# The engine's first process, inside the root, in the new namespaces: proc, sysfs and cgroup2; a tmpfs /dev with only
# the devices the engine needs, made with mknod at the kernel's fixed numbers (after `--root` the host's /dev is out of
# sight, and a bind mount from outside would stay on the host); a tmpfs /run; then `DAEMON` unchanged, given as $1.
MOUNTS = ("set -e; "
          "mount -t proc -o nosuid,nodev,noexec proc /proc; "
          "mount -t sysfs -o nosuid,nodev,noexec sysfs /sys; "
          "mount -t cgroup2 -o nosuid,nodev,noexec cgroup2 /sys/fs/cgroup; ")
LEAF = ("mkdir /sys/fs/cgroup/daemon; echo 0 > /sys/fs/cgroup/daemon/cgroup.procs; i=0; "
        "while [ -n \"$(cat /sys/fs/cgroup/cgroup.procs)\" ]; do i=$((i+1)); if [ $i -gt 300 ]; then "
        "echo 'daodan-probe: the launcher stayed in the namespace root cgroup'; exit 6; fi; sleep 0.1; done; "
        "echo '+cpu +memory +pids' > /sys/fs/cgroup/cgroup.subtree_control "
        "|| { echo 'daodan-probe: cgroup.subtree_control refused cpu, memory or pids'; exit 7; }; ")
DEVICES = ("mount -t tmpfs -o nosuid,noexec,mode=0755,size=1m tmpfs /dev; "
           "mknod -m 0666 /dev/null c 1 3; mknod -m 0666 /dev/zero c 1 5; mknod -m 0666 /dev/full c 1 7; "
           "mknod -m 0666 /dev/random c 1 8; mknod -m 0666 /dev/urandom c 1 9; mknod -m 0666 /dev/tty c 5 0; "
           "mkdir -p /dev/pts /dev/net /dev/shm; "
           "mount -t devpts -o newinstance,nosuid,noexec,ptmxmode=0666,mode=0620 devpts /dev/pts; "
           "ln -s pts/ptmx /dev/ptmx; mknod -m 0666 /dev/net/tun c 10 200; "
           "mount -t tmpfs -o nosuid,nodev,noexec,mode=1777 shm /dev/shm; "
           "ln -s /proc/self/fd /dev/fd; ln -s /proc/self/fd/0 /dev/stdin; ln -s /proc/self/fd/1 /dev/stdout; "
           "ln -s /proc/self/fd/2 /dev/stderr; "
           "mkdir -p /run; mount -t tmpfs -o nosuid,nodev,mode=0755 tmpfs /run; "
           "echo 'daodan-probe: mounts in place'; exec /bin/sh -c \"$1\"")
# `--root-mode pivot`: the host's root leaves the engine's mount namespace before anything of the engine runs. The
# host's sh and util-linux bind the root folder on itself (`pivot_root` wants a mount point), make it `/`, and exec the
# root's sh, which unmounts the old root lazily and removes its folder; $1 is the root folder, $2 the script, $3 DAEMON.
PIVOT = ("set -e; mount --bind \"$1\" \"$1\"; cd \"$1\"; mkdir -p " + OLD_ROOT + "; "
         "pivot_root . " + OLD_ROOT + " || { echo 'daodan-probe: pivot_root refused'; exit 8; }; "
         "cd /; exec /bin/sh -c \"$2\" daodan-probe \"$3\"")
UNMOUNT_OLD_ROOT = ("set -e; umount -l /" + OLD_ROOT + " || { echo 'daodan-probe: the old root stayed'; exit 9; }; "
                    "rmdir /" + OLD_ROOT + "; ")
# A TCP listener that says what it hears, one line per connection (M6).
LISTEN = ("import socket, sys\n"
          "s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n"
          "s.bind(('0.0.0.0', int(sys.argv[1]))); s.listen(); print('listening', flush=True)\n"
          "while True:\n"
          "    c, a = s.accept(); print('heard', a[0], c.recv(64), flush=True); c.close()\n")
# TCP to each [label, address, port] of argv[1] (an empty address: the .1 of the caller's own subnet, the bridge's
# usual gateway), then DNS; one JSON line, `open` or `blocked: <error>` per label (M6).
REACH = ("import json, socket, sys\n"
         "def gateway():\n"
         "    try:\n"
         "        return '.'.join(socket.gethostbyname(socket.gethostname()).split('.')[:3] + ['1'])\n"
         "    except OSError:\n"
         "        return '127.0.0.1'\n"
         "def tcp(address, port):\n"
         "    try:\n"
         "        c = socket.create_connection((address or gateway(), port), timeout=3); c.sendall(b'hit'); c.close()\n"
         "        return 'open'\n"
         "    except OSError as error:\n"
         "        return 'blocked: ' + type(error).__name__\n"
         "def name():\n"
         "    try:\n"
         "        return 'open: ' + socket.getaddrinfo('example.com', 443)[0][4][0]\n"
         "    except OSError as error:\n"
         "        return 'blocked: ' + type(error).__name__\n"
         "found = {label: tcp(address, port) for label, address, port in json.loads(sys.argv[1])}\n"
         "found['dns'] = name()\n"
         "print(json.dumps(found))\n")


def cut(text: str, limit: int = CUT) -> str:
    if len(text) <= limit:
        return text
    head = limit // 4
    return f"{text[:head]}\n[... {len(text) - limit} characters cut ...]\n{text[-(limit - head):]}"


def read(path: str | Path) -> str:
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def tool(name: str) -> str:
    return shutil.which(name, path=CLEAN_ENV["PATH"]) or name


UNSHARE, NSENTER, NFT, IP = tool("unshare"), tool("nsenter"), tool("nft"), tool("ip")


def stat_fields(pid: int) -> list[str]:
    """`/proc/<pid>/stat` after the command's name: [state, ppid, ..., starttime at 19]; [] when the pid is gone."""
    text = read(f"/proc/{pid}/stat")
    return text[text.rindex(")") + 2:].split() if ")" in text else []


def started(pid: int) -> str | None:
    fields = stat_fields(pid)
    return fields[19] if len(fields) > 19 else None


def cmdline(pid: int) -> list[str]:
    try:
        raw = Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return []
    return [part.decode("utf-8", "replace") for part in raw.split(b"\0")[:-1]]


def processes() -> list[tuple[int, str, list[str], dict]]:
    """Every process: pid, command name, argv and its namespaces (`net`, `mnt`)."""
    found = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            spaces = {kind: os.readlink(entry / "ns" / kind) for kind in ("net", "mnt")}
        except OSError:
            continue
        found.append((int(entry.name), read(entry / "comm").strip(), cmdline(int(entry.name)), spaces))
    return found


def cgroup_tree(top: Path) -> list[Path]:
    """Every cgroup under `top`, `top` first, parents before children."""
    tree = []
    for folder, children, _files in os.walk(top):
        tree.append(Path(folder))
        children.sort()
    return tree


def own_cgroup_path() -> Path:
    """The cgroup this process is in, as a folder of the host's hierarchy (cgroup v2: `0::/path`)."""
    for line in read("/proc/self/cgroup").splitlines():
        if line.startswith("0::"):
            return CGROUPS / line[3:].lstrip("/")
    return CGROUPS


class EngineLost(Exception):
    """A recorded pid is no longer the engine's, or an entry timed out: never the failure of the command entered."""


def json_of(argv: list[str]):
    """A tool's JSON answer, or the reason it gave none as a string."""
    try:
        done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=60, env=CLEAN_ENV)
        if done.returncode != 0:
            return f"error {done.returncode}: {done.stderr.decode('utf-8', 'replace').strip()[-300:]}"
        return json.loads(done.stdout or b"null")
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        return f"{type(error).__name__}: {error}"


def last_json(text: str) -> dict:
    """The JSON object on the last line of `text` (REACH's answer), {} without one."""
    lines = text.strip().splitlines()
    try:
        found = json.loads(lines[-1]) if lines else {}
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def addresses(argv: list[str]) -> list[str]:
    """The global IPv4 addresses `ip -j -4 addr show` lists."""
    answer = json_of(argv)
    links = answer if isinstance(answer, list) else []
    return [info["local"] for link in links for info in link.get("addr_info", [])
            if info.get("scope") == "global" and "local" in info]


def listening_ports(pid: int) -> list[int]:
    """The TCP ports listening in `pid`'s network namespace, from proc(5) `/proc/<pid>/net/tcp` and `tcp6`: a kernel
    table of fixed columns (`ss` gives no JSON), `local_address` as hex `address:port`, state `0A` LISTEN."""
    ports = set()
    for table in ("tcp", "tcp6"):
        for line in read(f"/proc/{pid}/net/{table}").splitlines()[1:]:
            fields = line.split()
            if len(fields) > 3 and fields[3] == "0A":
                ports.add(int(fields[1].rsplit(":", 1)[1], 16))
    return sorted(ports)


def routes(argv: list[str]):
    """`ip -j route` without `expires`, which counts down on its own (IPv6)."""
    answer = json_of(argv)
    if not isinstance(answer, list):
        return answer
    return [{key: value for key, value in route.items() if key != "expires"} for route in answer]


def snapshot() -> dict:
    """What the host holds, which the engine must leave as it was (M6, M8): its namespaces, the host-wide bridge
    settings (`net.bridge`, there once br_netfilter is loaded) and the loaded kernel modules (`differences` leaves
    `modules` out: they are recorded, `loaded`)."""
    ruleset = json_of([NFT, "-j", "-s", "list", "ruleset"])  # -s: no counters or quotas, which move with traffic
    if isinstance(ruleset, dict):
        ruleset = [item for item in ruleset.get("nftables", []) if "metainfo" not in item]
    links = json_of([IP, "-j", "link", "show"])
    if isinstance(links, list):
        links = [{key: link.get(key) for key in ("ifname", "link_type", "address", "mtu", "flags")} for link in links]
    mounts = []
    for line in read("/proc/self/mountinfo").splitlines():  # proc(5): fields, " - ", fstype, source, options
        before, _, after = line.partition(" - ")
        fields, rest = before.split(), after.split()
        mounts.append(" ".join([fields[4], *rest[:2]]))
    bridge = Path("/proc/sys/net/bridge")
    return {"nft": ruleset, "links": links,
            "routes": routes([IP, "-j", "route", "show", "table", "all"]),
            "routes6": routes([IP, "-j", "-6", "route", "show", "table", "all"]),
            "forwarding": [read("/proc/sys/net/ipv4/ip_forward").strip(),
                           read("/proc/sys/net/ipv6/conf/all/forwarding").strip()],
            "mounts": sorted(mounts),
            "cgroups": sorted(str(path.relative_to(CGROUPS)) for path in cgroup_tree(CGROUPS)),
            "root_subtree_control": read(CGROUPS / "cgroup.subtree_control").split(),
            "bridge_settings": {path.name: read(path).strip() for path in sorted(bridge.iterdir())}
            if bridge.is_dir() else {},
            "modules": sorted(line.split()[0] for line in read("/proc/modules").splitlines() if line.split())}


def loaded(before: dict, now: dict) -> list[str]:
    """The kernel modules loaded since `before`: the host's kernel loads them for anyone who makes a bridge or a
    table, and they stay; what they change in the host's behaviour is in `bridge_settings`, which counts."""
    return sorted(set(now["modules"]) - set(before["modules"]))


def differences(before: dict, now: dict, own: bool) -> dict:
    """The keys that differ, `modules` aside (`loaded`); with `own`, the launcher's cgroup and what is under it do not
    count."""
    def kept(state: dict) -> dict:
        if not own:
            return state
        return {**state, "cgroups": [name for name in state["cgroups"]
                                     if name != OWN_CGROUP and not name.startswith(OWN_CGROUP + "/")]}
    first, second = kept(before), kept(now)
    return {key: {"before": cut(json.dumps(first[key])), "now": cut(json.dumps(second[key]))}
            for key in first if key != "modules" and first[key] != second[key]}


class Measure:
    """One measurement: its commands with their exit codes and output, its facts, and how it ended."""

    def __init__(self, key: str, title: str):
        self.key, self.title = key, title
        self.status, self.cause = "error", "not run"
        self.steps: list[dict] = []
        self.facts: dict = {}

    def record(self, argv: list[str], code, out: str, began: float) -> None:
        self.steps.append({"cmd": argv, "code": code, "seconds": round(time.monotonic() - began, 1), "out": cut(out)})

    def run(self, argv: list, timeout: float = 120) -> tuple[int | None, str]:
        """A host command, stdout and stderr together; code None when it timed out or could not start."""
        argv, began = [str(part) for part in argv], time.monotonic()
        try:
            done = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  timeout=timeout, env=CLEAN_ENV)
            code, out = done.returncode, done.stdout.decode("utf-8", "replace")
        except subprocess.TimeoutExpired as expired:
            code, out = None, f"timed out after {timeout} s\n" + (expired.stdout or b"").decode("utf-8", "replace")
        except OSError as error:
            code, out = None, f"{type(error).__name__}: {error}"
        self.record(argv, code, out, began)
        return code, out

    def enter(self, state: dict, argv: list[str], timeout: float = 120) -> subprocess.CompletedProcess:
        """A command entered into the engine's namespaces, after the check that the recorded pids are still the
        engine's (critique point 6): stdout and stderr apart, as `container.cli` gives them."""
        alive(state)
        began = time.monotonic()
        try:
            done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout, env=CLEAN_ENV)
        except subprocess.TimeoutExpired as expired:
            self.record(argv, None, f"timed out after {timeout} s", began)
            raise EngineLost(f"{' '.join(argv[-3:])} timed out after {timeout} s") from expired
        self.record(argv, done.returncode, (done.stdout + done.stderr).decode("utf-8", "replace"), began)
        return done

    def docker(self, state: dict, *args: str, timeout: float = 120, form: str | None = None):
        return self.enter(state, [*entries(state)[form or state["form"]], *args], timeout)

    def result(self) -> dict:
        return {"title": self.title, "status": self.status, "cause": self.cause, "facts": self.facts,
                "steps": self.steps}


def measure(results: dict, key: str, title: str, needs: tuple[str, ...], body) -> None:
    """Run `body(m)`, which returns (passed, cause); a measurement whose `needs` did not pass is `skipped`."""
    m = Measure(key, title)
    missing = [need for need in needs if results.get(need, {}).get("status") != "pass"]
    if missing:
        m.status = "skipped"
        m.cause = "; ".join(f"{need} did not pass ({results.get(need, {}).get('status', 'not run')})"
                            for need in missing)
    else:
        try:
            passed, m.cause = body(m)
            m.status = "pass" if passed else "fail"
        except Exception as error:  # noqa: BLE001 - one measurement's failure leaves the others running
            m.status, m.cause = "error", f"{type(error).__name__}: {error}"
            m.facts["traceback"] = cut(traceback.format_exc())
    results[key] = m.result()
    print(f"{key} {m.status}: {m.cause}", flush=True)


def entries(state: dict) -> dict[str, list[str]]:
    """The two ways into the engine (README «Forme d'ingresso»): the plan's, with the root folder as `nsenter` opens
    it before it enters, and the root of the engine's first process as that process sees it. After `pivot_root` the
    launcher's own root is the root folder (pivot_root(2) moves it), so the plan's form takes `--root` without a value."""
    docker = ["/usr/bin/env", "-i", "HOME=/root", "/usr/bin/docker", "-H", state["container"].SOCKET]
    root = "--root" if state["root_mode"] == "pivot" else f"--root={state['root']}"
    return {"plan": [NSENTER, "--target", str(state["daemon"].pid), "--mount", root, *docker],
            "target-root": [NSENTER, "--target", str(state["child"]), "--mount", "--root", *docker]}


def alive(state: dict) -> None:
    """The launcher's pid has the start time and argv it had at the start, and the engine's first process is still
    its child with its own start time: never an entry into a pid the system gave to another process."""
    pid = state["daemon"].pid
    if started(pid) != state["start"] or cmdline(pid) != state["argv"]:
        raise EngineLost(f"pid {pid} is no longer the launcher Daodan started")
    child = state["child"]
    fields = stat_fields(child)
    if not fields or fields[19] != state["child_start"] or fields[1] != str(pid):
        raise EngineLost(f"pid {child} is no longer the engine's first process")


def monitor_failure(state: dict) -> str | None:
    """Why `nft monitor` no longer watches the host, None while it runs: an empty events file proves nothing then."""
    code = state["monitor"].poll()
    if code is None:
        return None
    return f"nft monitor not running (exit {code}): {read(state['monitor_err']).strip()[-300:]}"


def unsafe(paths: list[Path]) -> tuple[list[dict], list[str]]:
    """Owner and mode of each path, and those not root's or writable by group or others (M9)."""
    rows = []
    for path in paths:
        info = os.stat(path)
        rows.append({"path": str(path), "uid": info.st_uid, "gid": info.st_gid,
                     "mode": oct(stat.S_IMODE(info.st_mode))})
    return rows, [row["path"] for row in rows if row["uid"] != 0 or int(row["mode"], 8) & 0o022]


def daemon_log_tail(state: dict) -> str:
    lines = read(state["home"] / "daemon.log").strip().splitlines() if "home" in state else []
    return lines[-1] if lines else "no output"


# M1 ------------------------------------------------------------------------------------------------------------------
def kernel(m: Measure, state: dict):
    f = m.facts
    f["uname"] = m.run(["uname", "-srm"])[1].strip()
    f["os"] = next((line.split("=", 1)[1].strip('"') for line in read("/etc/os-release").splitlines()
                    if line.startswith("PRETTY_NAME=")), None)
    f["cgroup2"] = m.run(["stat", "-fc", "%T", str(CGROUPS)])[1].strip() == "cgroup2fs"
    f["controllers"] = read(CGROUPS / "cgroup.controllers").split()
    f["root_subtree_control"] = read(CGROUPS / "cgroup.subtree_control").split()
    f["own_cgroup"] = read("/proc/self/cgroup").strip()
    f["processes_in_cgroup_root"] = len(read(CGROUPS / "cgroup.procs").split())
    f["nf_tables"] = m.run([NFT, "-j", "list", "ruleset"])[0] == 0
    m.run(["/bin/sh", "-c", "grep -E '^(nf_tables|overlay|veth|tun) ' /proc/modules; true"])
    f["overlay"] = any(line.split()[-1] == "overlay" for line in read("/proc/filesystems").splitlines() if line.split())
    try:
        f["tun_device"] = stat.S_ISCHR(os.stat("/dev/net/tun").st_mode)
    except OSError:
        f["tun_device"] = False
    # the engine makes its own /dev/net/tun (`DEVICES`): what counts is that the kernel has the device (proc(5), misc)
    f["tun"] = "tun" in read("/proc/misc").split() or f["tun_device"]
    veth = [UNSHARE, "--net", IP, "link", "add", "daodanp0", "type", "veth", "peer", "name", "daodanp1"]
    f["veth"] = m.run(veth)[0] == 0  # in a network namespace of its own, gone when the command ends
    f["max_user_namespaces"] = read("/proc/sys/user/max_user_namespaces").strip()
    f["user_namespace"] = m.run([UNSHARE, "--user", "true"])[0] == 0
    f["apparmor"] = read("/sys/module/apparmor/parameters/enabled").strip() or "absent"
    f["selinux"] = {"1": "enforcing", "0": "permissive"}.get(read("/sys/fs/selinux/enforce").strip(), "absent")
    helps = {}
    for name, program in (("unshare", UNSHARE), ("nsenter", NSENTER)):
        f[f"{name}_version"] = m.run([program, "--version"])[1].strip()
        helps[name] = m.run([program, "--help"])[1]
    f["util_linux"] = f["unshare_version"].rsplit(" ", 1)[-1]
    f["unshare_root"] = "--root" in helps["unshare"]
    f["unshare_kill_child"] = "--kill-child" in helps["unshare"]
    f["nsenter_root"] = "--root" in helps["nsenter"]
    f["controllers_present"] = set(CONTROLLERS) <= set(f["controllers"])
    state["util_linux"] = f["util_linux"]
    needed = ("cgroup2", "controllers_present", "nf_tables", "overlay", "tun", "veth", "unshare_root",
              "unshare_kill_child", "nsenter_root")
    missing = [name for name in needed if not f[name]]
    said = f"kernel {f['uname']}, AppArmor {f['apparmor']}, SELinux {f['selinux']}"
    return not missing, (f"missing: {', '.join(missing)}; " if missing else "all present; ") + said


# M2 ------------------------------------------------------------------------------------------------------------------
def root_folder(m: Measure, state: dict):
    container, f = state["container"], m.facts
    home = container.engine_home()
    home.mkdir(parents=True, exist_ok=True)
    state["home"] = home
    arch = container.architecture()
    url, digest = container.ALPINE[arch]
    f["alpine"], f["kiri_package"] = url, container.KIRI_PACKAGES[arch][0]
    base = container.download(url, home / Path(url).name, sha256=digest)
    binaries = container.kiri_files(home)  # the rpm by its sha256, unpacked by `rpm_extract`
    root = home / "root"
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir()
    with tarfile.open(base, "r:gz") as alpine:
        # The stdlib's `tar` filter refuses unsafe paths and links; its member mode is put back, which the filter
        # would strip of the sticky, setuid and group/other write bits (/tmp 1777), as `ensure_distro` keeps them.
        alpine.extractall(root, filter=lambda member, path: tarfile.tar_filter(member, path).replace(
            mode=member.mode, deep=False))
    f["modes"] = {name: oct(stat.S_IMODE(os.stat(root / name).st_mode)) for name in ("tmp", "var/tmp")
                  if (root / name).is_dir()}
    for name in container.KIRI_FILES.values():
        target = root / "usr" / "bin" / name
        shutil.copyfile(binaries / name, target)
        os.chown(target, 0, 0)
        target.chmod(0o755)
    state["root"] = root
    f["root"], f["filesystem"] = str(root), m.run(["stat", "-fc", "%T", str(root)])[1].strip()
    resolv = root / "etc" / "resolv.conf"
    f["resolv_conf_in_base"] = (f"link to {os.readlink(resolv)}" if resolv.is_symlink()
                                else read(resolv) if resolv.exists() else None)
    f["host_resolv_conf"] = read("/etc/resolv.conf")
    install = [UNSHARE, "--mount", "--fork", f"--root={root}", *container.INSTALL_PASTA]
    code, said = m.run(install, timeout=300)
    f["dns_for_apk"] = "the base's" if code == 0 else "failed with the base's"
    # apk's output is text without a grammar: its first ERROR or WARNING line is the cause, and only one of those
    # lines that names a fetch or a name that did not resolve is a reason to give apk the host's resolv.conf (a plain
    # `fetch <url>` progress line is no error).
    errors = [line for line in said.splitlines() if line.startswith(("ERROR", "WARNING"))]
    f["apk_first_error"] = errors[0] if errors else None
    fetch = any(re.search(r"(?i)fetch|dns|resolv|network|temporary error", line) for line in errors)
    if code != 0 and fetch and not os.path.lexists(resolv):
        shutil.copyfile("/etc/resolv.conf", resolv)
        code, said = m.run(install, timeout=300)
        resolv.unlink()  # back to the base: M5 measures Kiri's DNS without a file of Daodan's
        f["dns_for_apk"] = ("the host's resolv.conf, copied for apk and removed after: "
                            + ("worked" if code == 0 else "failed"))
    # apk's progress line is text without a grammar; the same words `container.install_pasta` reads.
    installed = re.search(r"Installing passt \(([^)\s]+)\)", said)
    state["pasta"] = f["pasta"] = installed[1] if installed else None
    in_root = [UNSHARE, "--mount", "--fork", f"--root={root}"]
    f["pasta_says"] = m.run([*in_root, "/usr/bin/pasta", "--version"])[1].strip()[:200]
    f["docker_cli"] = m.run([*in_root, "/usr/bin/docker", "--version"])[1].strip()[:200]
    wanted = ("kiri", "kiri-init", "docker", "pasta")
    absent = [name for name in wanted if not (root / "usr" / "bin" / name).is_file()]
    return not absent, f"missing in /usr/bin: {', '.join(absent)}" if absent else f"root built, passt {f['pasta']}"


# M9 ------------------------------------------------------------------------------------------------------------------
def ownership(m: Measure, state: dict):
    """The home of a root login, and a control: the home `engine_home` gives when `sudo -E` keeps a user's
    XDG_CACHE_HOME (critique point 4), which the same check must report."""
    container, root, home = state["container"], state["root"], state["home"]
    paths = [*(root / "usr" / "bin" / name for name in ("kiri", "kiri-init", "docker")),
             *(home / "bin" / name for name in container.KIRI_FILES.values()), root, *root.parents]
    m.facts["paths"], bad = unsafe(paths)
    user = Path("/home/daodan-probe-user")
    (user / ".cache").mkdir(parents=True, exist_ok=True)
    for folder in (user, user / ".cache"):
        os.chown(folder, 1000, 1000)
    kept = os.environ.get("XDG_CACHE_HOME")
    os.environ["XDG_CACHE_HOME"] = str(user / ".cache")
    try:
        sudo_e = container.engine_home()
    finally:
        if kept is None:
            os.environ.pop("XDG_CACHE_HOME")
        else:
            os.environ["XDG_CACHE_HOME"] = kept
    _rows, flagged = unsafe([path for path in sudo_e.parents if path.exists()])
    m.facts["sudo_e_home"], m.facts["sudo_e_flagged"] = str(sudo_e), flagged
    if not flagged:
        return False, f"the check is blind: the sudo -E home {sudo_e} under a user's folder was not reported"
    if bad:
        return False, f"not root's or writable by group or others: {', '.join(bad)}"
    return True, f"all root's, 0o022 clear; the sudo -E home is reported ({', '.join(flagged)})"


# M3 ------------------------------------------------------------------------------------------------------------------
def prepare_host(state: dict) -> None:
    """The launcher's side of the host, done before the `before` snapshot so that M6 and M8 compare only what the
    engine leaves: the launcher's cgroup gets cpu, memory and pids only from its parent, the root, which enables
    those it lacks (recorded in M3)."""
    present = read(CGROUPS / "cgroup.subtree_control").split()
    setup = {"root_subtree_control": present}
    lacking = [name for name in CONTROLLERS if name not in present]
    if lacking:
        try:
            (CGROUPS / "cgroup.subtree_control").write_text(" ".join("+" + name for name in lacking))
            setup["enabled_by_probe"] = lacking
        except OSError as error:
            setup["enabled_by_probe"] = f"refused: {error}"
    state["host_setup"] = setup


def start(m: Measure, state: dict):
    container, f, variant, mode = state["container"], m.facts, state["variant"], state["root_mode"]
    own = CGROUPS / OWN_CGROUP
    f["variant"], f["root_mode"], f["host_setup"] = variant, mode, state["host_setup"]
    own.mkdir()
    f["own_cgroup_controllers"] = read(own / "cgroup.controllers").split()
    origin = own_cgroup_path()
    script = MOUNTS + (LEAF if variant == "leaf" else "") + DEVICES
    spaces = [UNSHARE, "--mount", "--pid", "--cgroup", "--uts", "--ipc", "--fork", "--kill-child", "--propagation",
              "private"]
    argv = ([*spaces, "/bin/sh", "-c", PIVOT, "daodan-probe", str(state["root"]), UNMOUNT_OLD_ROOT + script,
             container.DAEMON] if mode == "pivot"
            else [*spaces, f"--root={state['root']}", "/bin/sh", "-c", script, "daodan-probe", container.DAEMON])

    def into_own_cgroup() -> None:  # in the child before exec: `unshare` starts in the launcher's cgroup
        (own / "cgroup.procs").write_text("0")

    log = (state["home"] / "daemon.log").open("wb")
    began = time.monotonic()
    daemon = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=CLEAN_ENV,
                              preexec_fn=into_own_cgroup, start_new_session=True)
    log.close()
    state.update(daemon=daemon, argv=argv, start=started(daemon.pid))
    f["argv"], f["pid"], f["start_time"] = argv, daemon.pid, state["start"]
    child = None
    while child is None and time.monotonic() - began < 10 and daemon.poll() is None:
        child = next((pid for pid, *_ in processes() if stat_fields(pid)[1:2] == [str(daemon.pid)]), None)
        time.sleep(0.1)
    if child is None:
        return False, f"no first process in the namespaces (exit {daemon.poll()}); daemon.log: {daemon_log_tail(state)}"
    state.update(child=child, child_start=started(child))
    f["child"], f["child_start_time"] = child, state["child_start"]
    if variant == "leaf":
        while not read(own / "daemon" / "cgroup.procs").strip() and time.monotonic() - began < 30:
            time.sleep(0.1)
        try:
            (origin / "cgroup.procs").write_text(str(daemon.pid))  # the launcher out: the namespace root stays empty
            f["launcher_moved_to"] = str(origin)
        except OSError as error:
            f["launcher_moved_to"] = f"refused: {error}"
    answered, last = None, None
    while answered is None and time.monotonic() - began < TIMEOUT_READY and daemon.poll() is None:
        for form, prefix in entries(state).items():
            try:
                alive(state)
                last = subprocess.run([*prefix, "version", "--format", "{{.Server.Os}}"], stdin=subprocess.DEVNULL,
                                      capture_output=True, timeout=30, env=CLEAN_ENV)
            except (EngineLost, subprocess.TimeoutExpired) as error:
                last = error
                continue
            if last.returncode == 0 and last.stdout.strip() == b"linux":
                answered = form
                break
        if answered is None:
            time.sleep(0.5)
    f["last_answer"] = (cut((last.stdout + last.stderr).decode("utf-8", "replace"))
                        if isinstance(last, subprocess.CompletedProcess) else str(last))
    f["exit_code"] = daemon.poll()
    f["seconds"] = round(time.monotonic() - began, 1)
    f["own_cgroup_tree"] = [{"cgroup": str(path.relative_to(CGROUPS)),
                             "procs": len(read(path / "cgroup.procs").split()),
                             "subtree_control": read(path / "cgroup.subtree_control").split()}
                            for path in cgroup_tree(own)][:40]
    if daemon.poll() is None:
        # Daodan's socket, and the one Kiri's own Linux test uses, which the plan asks to look for («Socket»).
        sockets = (container.SOCKET.removeprefix("unix://"), "/root/.kiri/run/docker.sock")
        try:
            alive(state)
            m.run([NSENTER, "--target", str(child), "--mount", "--root", "/bin/sh", "-c",
                   " ".join(f"if [ -S {path} ]; then echo socket {path}; fi;" for path in sockets)])
        except EngineLost as error:
            f["socket_check"] = str(error)
    if answered is None:
        return False, f"no answer on {container.SOCKET} within {TIMEOUT_READY} s; daemon.log: {daemon_log_tail(state)}"
    return True, f"answered after {f['seconds']} s through the {answered} entry"


# M4 ------------------------------------------------------------------------------------------------------------------
def enter_engine(m: Measure, state: dict):
    container, f = state["container"], m.facts
    works, components = {}, {}
    for form in ("plan", "target-root"):
        try:
            done = m.docker(state, "version", "--format", "{{json .Server}}", timeout=60, form=form)
        except EngineLost as error:  # recorded in the steps; the other form is still tried
            f[f"{form}_lost"], works[form] = str(error), False
            continue
        works[form] = done.returncode == 0
        if works[form] and not components:
            server = json.loads(done.stdout or b"null") or {}
            components = {item.get("Name"): item.get("Version") for item in server.get("Components") or ()}
            f["api"], f["engine_version"] = server.get("ApiVersion"), server.get("Version")
    f["forms"], f["components"] = works, components
    form = "plan" if works["plan"] else "target-root" if works["target-root"] else None
    state["form"] = f["form"] = form
    kiri = str(components.get("Kiri") or "")
    state["kiri"] = kiri
    numbers = kiri.split("+", 1)[0].split(".")
    current = (tuple(map(int, numbers)) if len(numbers) == 3 and all(part.isdigit() for part in numbers) else None)
    if form is None:
        return False, f"neither entry answered; daemon.log: {daemon_log_tail(state)}"
    if current is None or current < container.KIRI_ISOLATED:
        return False, f"server components {components}: no Kiri >= {container.KIRI_ISOLATED}"
    plan = "the plan's entry works" if works["plan"] else "the plan's --root=<root> entry failed"
    return True, f"Kiri {kiri} through the {form} entry; {plan}"


# M5 ------------------------------------------------------------------------------------------------------------------
def one_container(m: Measure, state: dict):
    container, f, root = state["container"], m.facts, state["root"]
    resolv = root / "etc" / "resolv.conf"
    f["resolv_conf"] = read(resolv) if os.path.lexists(resolv) else None

    def run(*args: str, timeout: float = 300):
        return m.docker(state, *args, timeout=timeout)

    try:
        pinned = container.pin(run, container.PROXY_IMAGE, 600)
        f["dns"] = ("pulled with the base's resolv.conf" if f["resolv_conf"] is not None
                    else "pulled with no resolv.conf")
    except RuntimeError as error:  # `checked`'s own message; EngineLost is no pull failure and goes up
        if not str(error).startswith("pull of "):
            raise
        f["pull_without_resolv_conf"] = str(error)
        if os.path.lexists(resolv):
            return False, f"pull failed: {error}; daemon.log: {daemon_log_tail(state)}"
        shutil.copyfile("/etc/resolv.conf", resolv)  # kept for the rest of the run
        f["dns"] = "pulled only after the host's resolv.conf was copied into the root"
        pinned = container.pin(run, container.PROXY_IMAGE, 600)
    state["image"] = f["image"] = pinned
    # Each interface with its flags (IFF_UP is bit 0, netdevice(7)), then the IPv4 and IPv6 routes, whose device is
    # the first and the last column of /proc/net/route and /proc/net/ipv6_route (proc(5)): kernel tables, no grammar.
    listing = (f"echo {WORD}; for d in /sys/class/net/*; do [ -f \"$d/flags\" ] && echo \"${{d##*/}} $(cat $d/flags)\"; "
               "done; echo ROUTES; tail -n +2 /proc/net/route; echo ROUTES6; cat /proc/net/ipv6_route")
    done = m.docker(state, "run", "--rm", "--network", "none", pinned, "sh", "-c", listing, timeout=300)
    lines = done.stdout.decode("utf-8", "replace").splitlines()
    if done.returncode != 0 or lines[:1] != [WORD] or "ROUTES" not in lines or "ROUTES6" not in lines:
        return False, f"run gave {done.returncode} {lines[-20:]!r}, not the word and the listing; daemon.log: " \
                      f"{daemon_log_tail(state)}"
    four, six = lines.index("ROUTES"), lines.index("ROUTES6")
    flags = {name: int(value, 16) for name, value in (line.split() for line in lines[1:four])}
    f["interfaces"] = {name: hex(value) for name, value in flags.items()}
    up = sorted(name for name, value in flags.items() if value & 1)
    routes = [line.split()[0] for line in lines[four + 1:six] if line.split()]
    routes += [line.split()[-1] for line in lines[six + 1:] if line.split()]
    f["interfaces_up"], f["route_devices"] = up, sorted(set(routes))
    if up != ["lo"] or any(device != "lo" for device in routes):
        return False, f"up {up}, routes through {f['route_devices']}: not lo alone; daemon.log: {daemon_log_tail(state)}"
    return True, f"{WORD} came back, only lo up and routed in the container; {f['dns']}"


# M6 ------------------------------------------------------------------------------------------------------------------
def isolation(m: Measure, state: dict):
    container, f, home, child = state["container"], m.facts, state["home"], state["child"]
    failures = []
    alive(state)
    host_net, ours = os.readlink("/proc/self/ns/net"), os.readlink(f"/proc/{child}/ns/net")
    f["daemon_netns"], f["host_netns"] = ours, host_net
    if ours == host_net:
        failures.append("the daemon is in the host's network namespace")
    # The host's files. With `chroot` the launcher shares the engine's mount namespace but keeps the host's root, so
    # its mountinfo lists every mount of that namespace (proc(5); a chrooted process's own list hides those outside
    # its root). With `pivot` the old root was unmounted, and the launcher's root is the engine's: the namespace's `/`
    # must be the root folder bound on itself (its root within the filesystem is not `/`), and nothing of the old root
    # may stay.
    launcher, root = state["daemon"].pid, str(state["root"])
    rows = [line.split() for line in read(f"/proc/{launcher}/mountinfo").splitlines() if len(line.split()) > 4]
    points = [row[4] for row in rows]
    if state["root_mode"] == "pivot":
        top = [row[3] for row in rows if row[4] == "/"]
        f["namespace_root"] = top
        outside = [point for point in points if point.startswith("/" + OLD_ROOT)]
        if len(top) != 1 or top[0] == "/" or not root.endswith(top[0]):
            outside.append(f"/ is {top or 'absent'}, not the root folder {root}")
    else:
        outside = [point for point in points if point != root and not point.startswith(root + "/")]
    f["mount_namespaces"] = {"launcher": os.readlink(f"/proc/{launcher}/ns/mnt"),
                             "engine": os.readlink(f"/proc/{child}/ns/mnt"),
                             "host": os.readlink("/proc/self/ns/mnt")}
    f["mounts_outside_the_root"] = {"count": len(outside), "first": outside[:30]}
    f["daemon_capabilities"] = next((line.split()[1] for line in read(f"/proc/{child}/status").splitlines()
                                     if line.startswith("CapEff:")), None)
    if outside:
        failures.append(f"the engine's mount namespace holds {len(outside)} mounts outside its root, the host's "
                        f"among them, and the daemon has CapEff {f['daemon_capabilities']}")
    engine = container.Engine("daodan-kiri-probe", tuple(entries(state)[state["form"]]))
    alive(state)
    try:
        container.internal_network(engine, NETWORK)  # three entries of `container.cli`, between two `alive` checks
        f["internal_network"] = "created"
    except (container.Gap, RuntimeError) as error:
        f["internal_network"] = f"{type(error).__name__}: {getattr(error, 'cause', error)}"
        failures.append(f"internal network: {f['internal_network']}")
    alive(state)
    if f["internal_network"] == "created":
        gateway = m.docker(state, "network", "inspect", "--format", "{{range .IPAM.Config}}{{.Gateway}}{{end}}",
                           NETWORK).stdout.decode().strip()
        heard = {"netns": home / "listener-netns.txt", "host": home / "listener-host.txt"}
        alive(state)
        argvs = {"netns": [NSENTER, "--target", str(child), "--net", sys.executable, "-c", LISTEN,
                           str(GATEWAY_PORT)],
                 "host": [sys.executable, "-c", LISTEN, str(HOST_PORT)]}
        listeners, offsets = {}, {}
        for name, argv in argvs.items():
            with heard[name].open("wb") as out:
                listeners[name] = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=out,
                                                   stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline and not all("listening" in read(path) for path in heard.values()):
                time.sleep(0.1)
            f["listeners_ready"] = {name: "listening" in read(path) for name, path in heard.items()}
            # Every TCP port listening in the engine's namespace (Kiri's routers, the probe's listener), at the
            # bridge's gateway and at each of that namespace's own addresses (pasta's copy of the host's, the bridges');
            # the host's listener at each of the host's addresses; a public IP; DNS.
            ports = listening_ports(child)
            mine = addresses([NSENTER, "--target", str(child), "--net", IP, "-j", "-4", "addr", "show"])
            hosts = addresses([IP, "-j", "-4", "addr", "show"])
            f["gateway"], f["ports_in_netns"], f["netns_addresses"], f["host_addresses"] = gateway, ports, mine, hosts
            targets = [*([f"gateway:{port}", gateway, port] for port in ports),
                       *([f"engine {address}:{port}", address, port] for address in mine for port in ports),
                       *([f"host {address}:{HOST_PORT}", address, HOST_PORT] for address in hosts),
                       ["public", "1.1.1.1", 443]]
            payload = json.dumps(targets)
            # Positive controls: from the engine's namespace itself, and from a container on the engine's default
            # bridge, the public IP answers; without them a `blocked` below could mean only that nothing works.
            alive(state)
            f["from_netns"] = last_json(m.run([NSENTER, "--target", str(child), "--net", sys.executable, "-c", REACH,
                                               payload], timeout=300)[1])
            f["host_reachable_from_netns"] = {label: said for label, said in f["from_netns"].items()
                                              if label.startswith("host ")}
            if f["from_netns"].get("public") != "open":
                failures.append(f"control: the engine's namespace does not reach the public IP ({f['from_netns']})")
            control = m.docker(state, "run", "--rm", *container.UNPRIVILEGED, state["image"], "python3", "-c", REACH,
                               json.dumps([["public", "1.1.1.1", 443]]), timeout=120)
            f["from_default_bridge"] = last_json(control.stdout.decode("utf-8", "replace"))
            if f["from_default_bridge"].get("public") != "open" or \
                    not f["from_default_bridge"].get("dns", "").startswith("open"):
                failures.append(f"control: a container on the default bridge reaches neither the public IP nor DNS "
                                f"({f['from_default_bridge'] or control.stderr.decode('utf-8', 'replace')[-300:]})")
            # The host while the network and a container on it exist: Kiri's bridge and veths stay in its namespace.
            during = m.docker(state, "run", "-d", "--name", DURING, "--network", NETWORK, *container.UNPRIVILEGED,
                              state["image"], "sleep", "600")
            f["during_container"] = during.returncode == 0
            f["differences_during"] = differences(state["before"], snapshot(), own=True)
            if not f["during_container"]:
                failures.append("the container kept on the internal network did not start")
            if f["differences_during"]:
                failures.append(f"the host changed while the network existed: {', '.join(f['differences_during'])}")
            # What the listeners heard from the control in the engine's namespace is not the container's.
            offsets = {name: len(read(path)) for name, path in heard.items()}
            f["heard_from_netns"] = {name: read(path).replace("listening", "").strip() for name, path in heard.items()}
            done = m.docker(state, "run", "--rm", "--network", NETWORK, *container.UNPRIVILEGED, state["image"],
                            "python3", "-c", REACH, payload, timeout=300)
            reached = last_json(done.stdout.decode("utf-8", "replace")) if done.returncode == 0 else {}
            f["reached"] = reached or done.stderr.decode("utf-8", "replace")[-300:]
            if not reached or not hosts:
                failures.append(f"the probe container did not answer (host addresses {hosts})")
            failures += [f"{what} {said}" for what, said in reached.items() if not said.startswith("blocked")]
            time.sleep(1)
        finally:
            for listener in listeners.values():
                listener.kill()
                listener.wait(timeout=10)
            m.docker(state, "rm", "-f", DURING)
        f["heard"] = {name: read(path)[offsets.get(name, 0):].replace("listening", "").strip()
                      for name, path in heard.items()}
        if not all(f["listeners_ready"].values()):
            failures.append(f"a listener did not start: {f['listeners_ready']}")
        failures += [f"the {name} listener heard {said!r}" for name, said in f["heard"].items() if said]
        m.docker(state, "network", "rm", NETWORK)
    alive(state)
    tables = json_of([NSENTER, "--target", str(child), "--net", NFT, "-j", "list", "tables"])
    host_tables = json_of([NFT, "-j", "list", "tables"])

    def named(answer) -> list[str]:
        items = answer.get("nftables", []) if isinstance(answer, dict) else []
        return [f"{item['table']['family']} {item['table']['name']}" for item in items if "table" in item]
    f["tables_in_netns"], f["tables_on_host"] = named(tables), named(host_tables)
    if "ip kiri" not in f["tables_in_netns"]:
        failures.append(f"no table ip kiri in the daemon's namespace: {f['tables_in_netns'] or tables}")
    if any(name.endswith(" kiri") for name in f["tables_on_host"]):
        failures.append("a kiri table on the host")
    alive(state)
    blocks = m.run([NSENTER, "--target", str(child), "--mount", "--root", "/bin/sh", "-c", "find /dev -type b"])
    f["block_devices_in_engine"] = blocks[1].split() if blocks[0] == 0 else f"find failed: {blocks[1][-200:]}"
    f["block_devices_on_host"] = len(m.run(["find", "/dev", "-type", "b"])[1].split())
    if f["block_devices_in_engine"]:
        failures.append(f"block devices in the engine's /dev: {f['block_devices_in_engine']}")
    after = snapshot()
    f["differences"] = differences(state["before"], after, own=True)
    f["modules_loaded"] = loaded(state["before"], after)
    if f["differences"]:
        failures.append(f"the host changed: {', '.join(f['differences'])}")
    stopped = monitor_failure(state)
    failures += [stopped] if stopped else []
    f["events"] = cut(read(state["events"]).strip())
    if f["events"]:
        failures.append("nft monitor saw events on the host")
    return not failures, "; ".join(failures) or "host unchanged, table ip kiri only in NETNS, every way out blocked"


# M7 ------------------------------------------------------------------------------------------------------------------
def cgroups(m: Measure, state: dict):
    f, own = m.facts, CGROUPS / OWN_CGROUP
    limits = ("--memory", str(MEMORY), "--pids-limit", str(PIDS), "--cpus", "0.5")
    done = m.docker(state, "run", "--rm", "--network", "none", *limits, state["image"], "sh", "-c",
                    "cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/pids.max /sys/fs/cgroup/cpu.max /proc/self/cgroup",
                    timeout=120)
    lines = done.stdout.decode("utf-8", "replace").strip().splitlines()
    f["inside"] = lines
    wanted = [str(MEMORY), str(PIDS), CPU_MAX]
    inside = done.returncode == 0 and lines[:3] == wanted
    f["daemon_cgroup"] = read(f"/proc/{state['child']}/cgroup").strip()
    m.docker(state, "run", "-d", "--name", LIMITED, "--network", "none", *limits, state["image"], "sleep", "120")
    try:
        deadline, found = time.monotonic() + 20, []
        while not found and time.monotonic() < deadline:
            tree = [{"cgroup": str(path.relative_to(CGROUPS)),
                     "controllers": read(path / "cgroup.controllers").split(),
                     "subtree_control": read(path / "cgroup.subtree_control").split(),
                     "memory.max": read(path / "memory.max").strip(), "pids.max": read(path / "pids.max").strip(),
                     "cpu.max": read(path / "cpu.max").strip(), "procs": len(read(path / "cgroup.procs").split())}
                    for path in cgroup_tree(own)]
            found = [row for row in tree if [row["memory.max"], row["pids.max"], row["cpu.max"]] == wanted
                     and set(CONTROLLERS) <= set(row["controllers"])]
            time.sleep(0.5)
        f["tree"], f["container_cgroup"] = tree[:60], found
    finally:
        m.docker(state, "rm", "-f", LIMITED)
    if not inside:
        return False, f"inside the container: {lines[:3]} instead of {wanted}; daemon.log: {daemon_log_tail(state)}"
    if not found:
        return False, f"no cgroup under {OWN_CGROUP} with {', '.join(CONTROLLERS)} and the limits asked"
    return True, f"limits in effect in {found[0]['cgroup']}"


# M8 ------------------------------------------------------------------------------------------------------------------
def cleanup(m: Measure, state: dict):
    f, own, daemon = m.facts, CGROUPS / OWN_CGROUP, state["daemon"]
    failures = []
    child = state.get("child")
    spaces = {}
    if child and started(child) == state.get("child_start"):
        spaces = {kind: os.readlink(f"/proc/{child}/ns/{kind}") for kind in ("net", "mnt")}
    f["daemon_namespaces"] = spaces
    if started(daemon.pid) != state["start"] or cmdline(daemon.pid) != state["argv"]:
        f["killed"] = False
        failures.append(f"pid {daemon.pid} is no longer the launcher: not killed (exit {daemon.poll()})")
    else:
        os.kill(daemon.pid, signal.SIGKILL)
        f["killed"] = True
    try:
        daemon.wait(timeout=30)
    except subprocess.TimeoutExpired:
        failures.append("the launcher did not end within 30 s of SIGKILL")
    deadline, left = time.monotonic() + 15, None
    while time.monotonic() < deadline:
        left = [{"pid": pid, "comm": comm, "argv": argv[:6]} for pid, comm, argv, kinds in processes()
                if pid != os.getpid() and (comm.startswith(("kiri", "pasta", "passt"))
                                           or any(kinds.get(kind) == space for kind, space in spaces.items()))]
        in_cgroups = [path for path in cgroup_tree(own) if read(path / "cgroup.procs").strip()] if own.is_dir() else []
        if not left and not in_cgroups:
            break
        time.sleep(0.5)
    f["processes_left"] = left
    f["cgroups_with_processes"] = [str(path.relative_to(CGROUPS)) for path in in_cgroups]
    failures += [f"processes left: {left}"] if left else []
    failures += [f"processes left in {f['cgroups_with_processes']}"] if in_cgroups else []
    leftovers = [str(path.relative_to(CGROUPS)) for path in cgroup_tree(own)] if own.is_dir() else []
    f["cgroups_left_before_rmdir"] = leftovers[:60]
    refused = []
    for name in reversed(leftovers):  # children before parents: what the launcher's `stop` would remove
        try:
            (CGROUPS / name).rmdir()
        except OSError as error:
            refused.append(f"{name}: {error}")
    f["rmdir_refused"] = refused
    failures += [f"rmdir refused: {refused}"] if refused else []
    after = snapshot()
    named = [name for name in after["cgroups"] if "kiri" in name or "daodan" in name]
    f["kiri_or_daodan_cgroups"] = named
    failures += [f"cgroups named kiri or daodan: {named}"] if named else []
    stray = [line for line in after["mounts"] if str(state["root"]) in line or line.split()[1:2] == ["nsfs"]]
    f["mounts_of_the_engine"] = stray
    f["differences"] = differences(state["before"], after, own=False)
    f["modules_loaded"] = loaded(state["before"], after)
    failures += [f"the host changed: {', '.join(f['differences'])}"] if f["differences"] else []
    stopped = monitor_failure(state)
    failures += [stopped] if stopped else []
    state["monitor"].terminate()
    state["monitor"].wait(timeout=10)
    f["events"] = cut(read(state["events"]).strip())
    failures += ["nft monitor saw events on the host"] if f["events"] else []
    return not failures, "; ".join(failures) or "nothing of the engine left on the host"


def inside(variant: str, root_mode: str) -> dict:
    # The marker alone is a variable anyone can set: the file must also be where only the image puts it.
    if (os.environ.get(MARKER) != "sandbox" or Path(__file__).resolve() != Path(PROBE_PATH) or sys.platform != "linux"
            or os.geteuid() != 0 or variant not in VARIANTS or root_mode not in ROOT_MODES):
        raise SystemExit("the probe runs only as root inside the Modal VM Sandbox that modal_probe.py creates")
    from daodan.core import container
    state, results = {"container": container, "variant": variant, "root_mode": root_mode}, {}
    measure(results, "M1", "kernel", (), lambda m: kernel(m, state))
    measure(results, "M2", "root", (), lambda m: root_folder(m, state))
    measure(results, "M9", "home ownership", ("M2",), lambda m: ownership(m, state))
    prepare_host(state)
    state["before"] = snapshot()
    state["events"], state["monitor_err"] = Path("/tmp/daodan-probe-nft-events.txt"), Path("/tmp/daodan-probe-nft.err")
    with state["events"].open("wb") as events, state["monitor_err"].open("wb") as errors:
        state["monitor"] = subprocess.Popen([tool("stdbuf"), "-oL", NFT, "monitor"], stdin=subprocess.DEVNULL,
                                            stdout=events, stderr=errors)
    measure(results, "M3", "start", ("M2",), lambda m: start(m, state))
    measure(results, "M4", "enter", ("M3",), lambda m: enter_engine(m, state))
    measure(results, "M5", "a container", ("M4",), lambda m: one_container(m, state))
    measure(results, "M6", "isolation", ("M5",), lambda m: isolation(m, state))
    measure(results, "M7", "cgroups", ("M5",), lambda m: cgroups(m, state))
    if "daemon" in state:
        measure(results, "M8", "cleanup after SIGKILL", (), lambda m: cleanup(m, state))
    else:
        measure(results, "M8", "cleanup after SIGKILL", ("M3",), lambda m: (False, ""))
    if state["monitor"].poll() is None:
        state["monitor"].terminate()
    log = state["home"] / "daemon.log" if "home" in state else None
    raw = log.read_bytes() if log and log.is_file() else b""
    return {"date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "variant": variant,
            "root_mode": root_mode,
            "kernel": results["M1"]["facts"].get("uname"),
            "versions": {"kiri": {"pinned": container.KIRI_VERSION, "server": state.get("kiri")},
                         "kiri_package": results["M2"]["facts"].get("kiri_package"),
                         "alpine": results["M2"]["facts"].get("alpine"), "pasta": state.get("pasta"),
                         "docker_cli": results["M2"]["facts"].get("docker_cli"),
                         "util_linux": state.get("util_linux"), "python": sys.version.split()[0],
                         "os": results["M1"]["facts"].get("os")},
            "measurements": {key: results[key] for key in sorted(results)},
            "daemon_log": raw[-LOG_CUT:].decode("utf-8", "replace")}


if modal is not None and __name__ != "__main__":
    import inspect

    HERE = Path(__file__).resolve().parent
    REPO = HERE.parents[1]
    image = (modal.Image.debian_slim(python_version="3.13")
             .apt_install("ca-certificates", "coreutils", "findutils", "iproute2", "nftables", "procps", "kmod",
                          "util-linux")
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
             .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True,
                            ignore=["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"])
             .add_local_file(Path(__file__).resolve(), PROBE_PATH, copy=True))
    app = modal.App("daodan-kiri-everywhere", image=image)

    @app.local_entrypoint()
    def main(out: str, cgroup: str = "leaf", root_mode: str = "pivot"):
        if cgroup not in VARIANTS:
            raise SystemExit(f"--cgroup is one of {', '.join(VARIANTS)}")
        if root_mode not in ROOT_MODES:
            raise SystemExit(f"--root-mode is one of {', '.join(ROOT_MODES)}")
        boxes = modal.App.lookup("daodan-kiri-everywhere-boxes", create_if_missing=True)
        vm = ({"runtime": "vm"} if "runtime" in inspect.signature(modal.Sandbox.create).parameters
              else {"experimental_options": {"vm_runtime": True}})
        box = modal.Sandbox.create(image=image, app=boxes, cpu=4, memory=8192, timeout=3600, **vm)
        result, code, pending, said = None, None, "", ""
        try:
            process = box.exec("env", "-u", "DAODAN_SHARED_DIR", "-u", "XDG_CACHE_HOME", "HOME=/root",
                               "PYTHONPATH=/repo", f"{MARKER}=sandbox", "python", "-B", PROBE_PATH, "inside", cgroup, root_mode,
                               workdir="/repo", timeout=3000)
            for chunk in process.stdout:
                *lines, pending = (pending + chunk).split("\n")
                for line in lines:
                    if line.startswith("RESULT "):
                        result = json.loads(line.removeprefix("RESULT "))
                    else:
                        print(line, flush=True)
            if pending.startswith("RESULT "):
                result = json.loads(pending.removeprefix("RESULT "))
            code = process.wait()
            said = process.stderr.read()[-3000:]
        finally:
            box.terminate()
        if result is None:
            raise SystemExit(f"the probe gave no result (exit {code}): {said}")
        result = {"sandbox": box.object_id, **result}
        target = Path(out)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        for key, row in result["measurements"].items():
            print(f"{key} {row['status']}: {row['cause'][:300]}", flush=True)
        print("WROTE", out, flush=True)


if __name__ == "__main__" and sys.argv[1:2] == ["inside"]:
    measured = inside(sys.argv[2] if len(sys.argv) > 2 else "leaf", sys.argv[3] if len(sys.argv) > 3 else "pivot")
    print("RESULT " + json.dumps(measured, ensure_ascii=False), flush=True)
