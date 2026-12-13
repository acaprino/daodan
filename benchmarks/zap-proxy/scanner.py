"""Private scanner process for the fixed Z1 fixture, inside the Modal VM."""
import json
import os
import secrets
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import modal_probe as probe

ZAP = Path("/opt") / ("ZAP_" + probe.ZAP_VERSION) / "zap.sh"
ALPINE = Path("/opt/z1-alpine") if os.environ.get("Z1_ALPINE") == "1" else None
UID = 65532
FAILURE = []
UNSHARE = ["unshare", "--net", "--mount", "--ipc", "--pid", "--fork", "--kill-child", "--mount-proc"]


def available(runtime):
    return (runtime == "vm" and ZAP.is_file() and os.access(ZAP, os.X_OK)
            and all(shutil.which(tool) for tool in ("java", "unshare", "ip", "setpriv", "prlimit", "nft", "ss", "mount"))
            and shutil.disk_usage("/tmp").free >= 512 * 2**20)


def preflight():
    if available("linux") or not available(os.environ.get("Z1_RUNTIME")):
        raise RuntimeError("no VM")
    with socket.create_server(("127.0.0.1", 0)) as control:
        assert listening(control.getsockname()[1])
    assert not listening(probe.ZAP_PORT)
    worker = trial("preflight", None)
    return {"java": worker["java"],
            "zap": probe.ZAP_VERSION, "zip_sha256": probe.SHA256["crossplatform"], "linux_only": available("linux")}


def listening(port):
    return bool(subprocess.check_output(["ss", "-Hlnt", "sport", "=", str(port)]))


def counters():
    table = json.loads(subprocess.check_output(["nft", "-j", "list", "table", "inet", "z1"]))
    return {entry["counter"]["name"]: entry["counter"]["packets"]
            for entry in table["nftables"] if "counter" in entry}


def alpine_worker():
    # Bind the private PID view and tmpfs only after unshare. Never expose the engine's root or socket.
    for path in ("/proc", "/tmp", "/dev/null", "/dev/random", "/dev/urandom", "/dev/zero", str(ZAP.parent)):
        target = ALPINE / path.lstrip("/")
        if not target.exists():
            if Path(path).is_dir():
                target.mkdir()
            else:
                target.touch()
        subprocess.run(["mount", "--bind", path, target], check=True)
    return ["chroot", str(ALPINE)]


def namespace(case):
    """PID 1 in the guest's private namespaces. Only this supervisor configures mounts and counters."""
    if os.getpid() != 1 or os.geteuid() != 0:
        raise RuntimeError("expected private namespaces")
    subprocess.run(["ip", "link", "set", "lo", "up"], check=True)
    for path in ("/repo", "/root", "/home", "/mnt", "/media", "/run", "/dev/shm", "/var/tmp"):
        if Path(path).is_dir():
            subprocess.run(["mount", "-t", "tmpfs", "-o", "ro,mode=000", "tmpfs", path], check=True)
    subprocess.run(["mount", "-t", "tmpfs", "-o", "size=512m,nosuid,nodev,mode=1777", "tmpfs", "/tmp"],
                   check=True)
    if case != "preflight":
        # cwd still refers to the original, locked guest directory under the private mount.
        for path in Path(".").glob("*.har"):
            copied = shutil.copyfile(path, Path("/tmp") / path.name)
            copied.chmod(0o400)
            os.chown(copied, UID, UID)
    os.chdir("/tmp")
    subprocess.run(["nft", "-f", "-"], input=b"""
table inet z1 {
    counter outside {}
    counter local {}
    chain out {
        type filter hook output priority 0; policy drop;
        ip daddr 127.0.0.1 counter name local accept
        counter name outside drop
    }
}
""", check=True)
    # 127.0.0.2 is in this private loopback too. The denied packet never leaves the namespace.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as control:
        try:
            control.sendto(b"control", ("127.0.0.2", 9999))
        except PermissionError:
            pass  # Some kernels report the local drop synchronously. Check the nft counter either way.
    before = counters()["outside"]
    assert before == 1

    def report_traffic():
        counts = counters()
        assert counts["outside"] == before and (case == "preflight" or counts["local"] > 0)
        print("traffic", before, counts["outside"] - before, counts["local"], flush=True)

    prefix = alpine_worker() if ALPINE else []
    command = [*prefix, "setpriv", "--reuid", str(UID), "--regid", str(UID), "--clear-groups", "--no-new-privs",
               "--bounding-set=-all", "/usr/bin/python3" if ALPINE else sys.executable, "-B", __file__, "worker", case]
    env = {"PATH": os.environ["PATH"], "HOME": "/tmp", "Z1_RUNTIME": os.environ["Z1_RUNTIME"],
           "JAVA_TOOL_OPTIONS": "-Xmx768m -XX:ActiveProcessorCount=2 -Duser.home=/tmp"}
    with subprocess.Popen(command, stdout=subprocess.PIPE, env=env) as worker_process:
        for event in worker_process.stdout:
            if event == b"cancel\n":
                report_traffic()
            print(event.decode().strip(), flush=True)
        assert worker_process.wait() == 0
    report_traffic()
    print("isolated", flush=True)


def worker(case):
    os.chdir("/tmp")
    status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines() if ":" in line)
    assert os.geteuid() == UID and int(status["CapEff"], 16) == 0 and int(status["NoNewPrivs"]) == 1
    links = json.loads(subprocess.check_output(["ip", "-j", "link"]))
    assert [link["ifname"] for link in links if "UP" in link["flags"]] == ["lo"]
    assert not json.loads(subprocess.check_output(["ip", "-j", "route"]))
    assert not any(os.access(path, os.R_OK) for path in ("/repo", "/root", "/mnt", "/run", "/var/tmp"))
    if case == "preflight":
        version = subprocess.check_output(["java", "--version"], timeout=10).splitlines()[0]
        assert version.startswith(b"openjdk 17.")
        print(version.decode(), flush=True)
        return
    probe.KEY = secrets.token_hex(32)
    config = Path("/tmp/api.properties")
    config.write_text("api.key=" + probe.KEY + "\n")
    Path("/tmp/session").mkdir(mode=0o700)
    with Path("/tmp/zap.log").open("wb") as log:
        zap = subprocess.Popen([ZAP, "-daemon", "-silent", "-host", "127.0.0.1", "-port", str(probe.ZAP_PORT),
                                "-dir", "/tmp/session", "-configfile", str(config)], stdout=log, stderr=log)
        until = time.monotonic() + probe.READY
        while time.monotonic() < until and zap.poll() is None:
            if probe.api("core/view/version").get("json", {}).get("version") == probe.ZAP_VERSION:
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("startup")
        assert listening(probe.ZAP_PORT)
        assert probe.api("core/view/version", key=False)["status"] != 200
        print("ready", os.geteuid(), flush=True)
        for path in sorted(Path.cwd().glob("*.har")):
            reply = probe.api("exim/action/importHar", filePath=str(path), sendRequests="false")
            assert reply["status"] == 200 and reply["json"]["Result"] == "OK"
            if case == "import":
                print("cancel", flush=True)
                time.sleep(180)
        empty = 0
        until = time.monotonic() + probe.SCAN
        while empty < 2 and time.monotonic() < until:
            left = int(probe.api("pscan/view/recordsToScan")["json"]["recordsToScan"])
            if case == "queue":
                print("pending", left, flush=True)
                print("cancel", flush=True)
                time.sleep(180)
            empty = 0 if left else empty + 1
            if empty < 2:
                time.sleep(1)
        assert empty == 2
        history = probe.api("core/view/messages")["json"]["messages"]
        imported = [int(r["type"]) for r in history if int(r["type"])]
        assert imported == [15] * 5
        probe.api("core/action/shutdown")
        zap.wait(timeout=20)
        assert not listening(probe.ZAP_PORT)
        print("imported", len(imported), flush=True)


def trial(case, source):
    """Enforce limits outside Kiri. Cancelling the scope also stops grandchildren of zap.sh."""
    with tempfile.TemporaryDirectory(dir="/var/tmp") as tmp:
        folder = Path(tmp)
        group = Path("/sys/fs/cgroup") / ("z1-" + folder.name)
        group.mkdir()
        try:
            for limit, value in (("memory.max", 1536 * 2**20), ("cpu.max", "200000 100000"), ("pids.max", 256)):
                (group / limit).write_text(str(value))
            args = ["sh", "-ec", 'echo $$ > "$1/cgroup.procs"; shift; exec "$@"', "z1", str(group),
                    *UNSHARE, sys.executable, "-B", __file__, "namespace", case]
            with subprocess.Popen(args, cwd=source or folder, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0,
                                  env={"PATH": "/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
                                       "Z1_RUNTIME": os.environ["Z1_RUNTIME"], "Z1_ALPINE": str(int(bool(ALPINE)))}) as process:
                try:
                    def event():
                        if not select.select([process.stdout], [], [], 100)[0]:
                            raise TimeoutError
                        return process.stdout.readline().strip()

                    result = {}
                    if case == "preflight":
                        result["java"] = event().decode()
                        assert result["java"].startswith("openjdk 17.")
                    else:
                        ready, uid = event().split()
                        result.update(uid=int(uid), guest_listener=listening(probe.ZAP_PORT))
                        assert ready == b"ready" and result["uid"] == UID and not result["guest_listener"]
                    if case == "complete":
                        kind, count = event().split()
                        assert kind == b"imported"
                        result["imported"] = int(count)
                    if case == "queue":
                        kind, count = event().split()
                        assert kind == b"pending"
                        result["pending"] = int(count)
                    label, control, outside, local = event().split()
                    assert label == b"traffic"
                    result.update(blocked_control=int(control), nonlocal_packets=int(outside), local_packets=int(local))
                    if case in ("import", "queue"):
                        assert event() == b"cancel"
                        (group / "cgroup.kill").write_text("1")
                        assert process.wait(timeout=10) != 0
                    else:
                        assert event() == b"isolated" and process.wait(timeout=10) == 0
                except BaseException:
                    (group / "cgroup.kill").write_text("1")
                    process.kill()
                    process.wait(timeout=10)
                    # Preserve failing source locations only.
                    lines = process.stderr.read().decode(errors="replace").splitlines()
                    for line in lines:
                        if 'scanner.py", line ' in line:
                            FAILURE.append(int(line.split('scanner.py", line ')[1].split(",")[0]))
                        elif "Permission denied" in line:
                            FAILURE.append("permission")
                        elif "syntax error" in line:
                            FAILURE.append("syntax")
                    raise
        finally:
            (group / "cgroup.kill").write_text("1")
            for _ in range(100):
                if "populated 0" in (group / "cgroup.events").read_text():
                    break
                time.sleep(0.05)
            assert "populated 0" in (group / "cgroup.events").read_text()
            group.rmdir()
    assert not folder.exists() and not listening(probe.ZAP_PORT)
    result["scope_removed"] = not group.exists()
    return result


def measure(source, report):
    for case in ("complete", "import", "queue"):
        report["scanner_phase"] = case
        report.setdefault("scanner", {})[case] = trial(case, source)
    del report["scanner_phase"]


if __name__ == "__main__":
    if (not __debug__ or os.environ.get("Z1_RUNTIME") != "vm" or Path(__file__).parent != Path("/opt/probe")
            or len(sys.argv) != 3 or sys.argv[1] not in ("namespace", "worker")
            or sys.argv[2] not in ("preflight", "complete", "import", "queue")):
        raise SystemExit("use modal_handoff.py")
    os.umask(0o077)
    if sys.argv[1] == "namespace":
        namespace(sys.argv[2])
    else:
        worker(sys.argv[2])
