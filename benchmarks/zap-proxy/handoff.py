"""Z1 synthetic fixture for a disposable guest VM. The original launcher is retired."""
import contextlib
import fcntl
import json
import os
import shutil
import signal
import socket
import subprocess
import tarfile
import tempfile
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

from daodan.core import container, egress, kiri_linux, preparation
from daodan.core.dynamic import app

import modal_probe as probe
import scanner

HERE = Path(__file__).parent
DRIVERS = Path("/repo/daodan/core/dynamic")
IMAGE = "mcr.microsoft.com/playwright@sha256:2f05f8a734509a7b3f26a912639488ee08f58a7b292d14d62271bcff9038768f"
PRIVATE = "/tmp/z1-recordings"
CAP = 4 * 2**20
FILES = ("1.har", "2.har", "3.har")
MARKER = b"Z1-HAR-PRIVATE"

# Only HTTP crosses from this synthetic project to the browser. The first file exists when a press runs.
SERVER = """
import http.server
class Pages(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = b'''<button onclick="fetch('/one')">One</button><button onclick="fetch('/two')">Two</button>'''
        if self.path != '/':
            body = b'ok'
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Test', 'Z1-HAR-' + 'PRIVATE')
        if self.path in ('/one', '/two'):
            denied = 0
            for mode in ('rb', 'wb'):
                try:
                    with open('/tmp/z1-recordings/1.har', mode): pass
                except (FileNotFoundError, PermissionError):
                    denied += 1
            self.send_header('X-Denied', str(denied))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args): pass
http.server.ThreadingHTTPServer(('127.0.0.1', 3000), Pages).serve_forever()
"""


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


@contextlib.contextmanager
def private_staging(pool, report):
    """Observe the same path from the guest's original mount namespace with the same privileges."""
    pool.mkdir(mode=0o700)
    control = pool / "control.har"
    control.write_bytes(MARKER)
    parent, child = socket.socketpair()
    pid = os.fork()
    if not pid:
        parent.close()
        try:
            while child.recv(1):
                entries = list(pool.iterdir())
                seen = entries == [control] and control.read_bytes() == MARKER
                child.sendall(b"+" if seen else b"!" if entries else b"-")
        except OSError:
            os._exit(1)
        os._exit(0)
    child.close()
    parent.settimeout(5)

    def observe(phase):
        parent.sendall(b"?")
        require(parent.recv(1) == (b"+" if phase == "control" else b"-"), "staging visibility")
        report.setdefault("guest_path_checks", []).append(phase)

    try:
        observe("control")
        control.unlink()
        os.unshare(os.CLONE_NEWNS)
        subprocess.run(["mount", "--make-rprivate", "/"], check=True)
        subprocess.run(["mount", "-t", "tmpfs", "-o", "size=12m,mode=0700,nosuid,nodev,noexec",
                        "tmpfs", pool], check=True)
        try:
            yield observe
        finally:
            subprocess.run(["umount", pool], check=True)
        observe("unmounted")
    finally:
        parent.close()
        require(os.waitpid(pid, 0)[1] == 0, "observer")


@contextlib.contextmanager
def locked(directory, flags):
    fd = os.open(directory, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | flags)
        yield
    finally:
        os.close(fd)


@contextlib.contextmanager
def private_run(pool):
    # Serialize creation with recovery until the new run holds its own lock.
    with contextlib.ExitStack() as stack:
        with locked(pool, 0):
            folder = Path(tempfile.mkdtemp(dir=pool, prefix="run-"))
            stack.enter_context(locked(folder, 0))
            stack.callback(shutil.rmtree, folder)
        yield folder


def recover(pool):
    with locked(pool, 0):
        for folder in pool.glob("run-*"):
            if folder.is_symlink() or not folder.is_dir():
                continue
            try:
                with locked(folder, fcntl.LOCK_NB):
                    shutil.rmtree(folder)
            except BlockingIOError:
                continue


def abrupt_stop(pool):
    pid = os.fork()
    if not pid:
        with private_run(pool) as orphan:
            (orphan / "1.har").write_bytes(MARKER)
            os.kill(os.getpid(), signal.SIGKILL)
        os._exit(1)
    require(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]) == -signal.SIGKILL, "child")
    orphan, = pool.glob("run-*/1.har")
    require(orphan.read_bytes() == MARKER, "orphan")
    with private_run(pool) as active:
        (active / "1.har").write_bytes(MARKER)
        recover(pool)
        require(not orphan.parent.exists() and (active / "1.har").read_bytes() == MARKER, "recovery")
    require(not list(pool.iterdir()), "pool")


def receive(stream, folder, cancel=False):
    """Read the fixed directory from the stopped, private browser container. Never extract paths."""
    seen = set()
    if not 0 < stream.seek(0, os.SEEK_END) < CAP:
        raise ValueError("archive size")
    stream.seek(0)
    with tarfile.open(fileobj=stream, mode="r:", tarinfo=container.Header) as archive:
        for item in archive:
            if item.isdir() and item.name == "z1-recordings" and not item.size:
                continue
            name = item.name.removeprefix("z1-recordings/")
            if (item.type not in (tarfile.REGTYPE, tarfile.AREGTYPE) or item.issparse() or name not in FILES or name in seen
                    or item.name != "z1-recordings/" + name or not 0 < item.size <= CAP):
                raise ValueError("unexpected member")
            seen.add(name)
            with archive.extractfile(item) as source, (folder / name).open("xb") as target:
                shutil.copyfileobj(source, target)
            if cancel:
                raise InterruptedError
        stream.seek(archive.offset)
        end = stream.read()
        if len(end) < 2 * tarfile.BLOCKSIZE or end.strip(b"\0"):
            raise tarfile.ReadError("incomplete or concatenated archive")
    require(seen == set(FILES), "missing recording")


def guest_engine(engine):
    # On Windows the engine's stdout belongs to wsl.exe. It cannot carry this tar.
    argv = engine.argv
    require(os.environ.get("Z1_RUNTIME") == "vm" and len(argv) >= 3 and argv[2].isdecimal()
            and argv == kiri_linux.entry_argv(kiri_linux.host_tool("nsenter"), int(argv[2])),
            "expected VM-local Kiri")
    engine.check()


def transfer(engine, box, folder, cancel):
    guest_engine(engine)
    # This file descriptor and both ends of the transfer live in the guest. Bound the raw tar too.
    with tempfile.TemporaryFile(dir=folder) as stream:
        result = subprocess.run(["prlimit", f"--fsize={CAP}", "--", *engine.argv, "cp", box + ":" + PRIVATE, "-"],
                                stdout=stream, stderr=subprocess.DEVNULL, timeout=30)
        require(result.returncode == 0, "transfer")
        receive(stream, folder, cancel)


def check_recordings(folder):
    paths = []
    denied = 0
    for name in FILES:
        entries = json.loads((folder / name).read_bytes())["log"]["entries"]
        require(entries, "empty capture")
        for entry in entries:
            url = entry["request"]["url"]
            require(url in ("http://localhost:3000/", "http://localhost:3000/one", "http://localhost:3000/two"),
                    "unexpected origin or path")
            path = urlsplit(url).path.removeprefix("/")
            headers = {h["name"].lower(): h["value"] for h in entry["response"]["headers"]}
            require(headers.get("x-test") == MARKER.decode(), "missing marker")
            if path:
                require(headers.get("x-denied") == "2", "service access")
                denied += int(headers["x-denied"])
            paths.append(path)
    require(sorted(paths) == ["", "", "", "one", "two"], "capture count")
    return {"responses": len(paths), "service_denials": denied}


def clean_outputs(root):
    return all(file.suffix != ".har" and MARKER not in file.read_bytes()
               for file in root.rglob("*") if file.is_file())


def capture(engine, project, folder, out, case, report):
    attached, fetch = container.attached, container.fetch
    box_ids = []
    events = []

    def stopped(engine, box, *args, **kwargs):
        code = attached(engine, box, *args, **kwargs)
        box_ids.append(box)
        inspect = container.cli(engine, "inspect", "--format", "{{.State.Status}}", box)
        require(inspect.stdout.strip() == b"exited", "container still running")
        events.append("exit")
        if code == 0:
            try:
                transfer(engine, box, folder, case == "transfer")
                events.append("handoff")
            except InterruptedError:
                events.append("cancelled")
        return code

    def ordinary(engine, box, path, *args):
        require(path == "/daodan/out" and box in box_ids, "unexpected fetch")
        events.append("fetch")
        return fetch(engine, box, path, *args)

    service = {"name": "pages", "host": "localhost", "image": container.PROXY_IMAGE,
               "command": ["python3", "-c", SERVER]}
    inputs = {"/work/" + name: DRIVERS / name for name in ("app.cjs", "explore.cjs", "login_wall.cjs")}
    inputs.update({"/work/visit.cjs": HERE / "visit.cjs", "/work/core.tgz": Path("/opt/core.tgz")})
    inputs["/work/chrome.tar"] = project.parent / "chrome.tar"
    install = 'tar xf chrome.tar && tar xzf core.tgz && exec node visit.cjs "$1"'
    # Exercise the real phase and its cleanup. Only the benchmark installs the after-exit hook.
    with (container.beside([service], {}), patch.object(container, "attached", stopped),
          patch.object(container, "fetch", ordinary)):
        run = container.run_in_container(
            project, ["sh", "-ec", install, "browser", case],
            engine=engine, keep_engine=True, image=IMAGE, inputs=inputs, outputs=["/daodan/out"], out_dir=out,
            env={"DAODAN_PLAYWRIGHT": "/work/package", "PLAYWRIGHT_BROWSERS_PATH": "/work"},
            cpus=2, memory=1536 * 2**20, memory_exact=True, timeout=90)
    report["execution"] = {"state": run["state"], "code": run["exit_code"], "events": events}
    require(run["state"] == "done" and run["exit_code"] == (91 if case == "write" else 0), "driver")
    require(not run.get("refused") and run["services"][0]["outcome"] == "ready", "service")
    require(len(box_ids) == 1 and container.cli(engine, "inspect", box_ids[0]).returncode != 0, "box removal")
    require(clean_outputs(out) and clean_outputs(project), "ordinary output")
    if case == "write":
        require(events == ["exit", "fetch"] and not list(folder.iterdir()), "write cancellation")
        report["truncated_har_bytes"] = 1024  # exit 91 requires exactly this size and incomplete JSON
        return
    visits = json.loads((out / "out/visits.json").read_text())
    totals = json.loads((out / "out/explore-0.json").read_text())["totals"]
    require(visits["closed"] == visits["visits"] == 3 and visits["peak"] == 2 and visits["browserClosed"]
            and totals["pressed"] == 2 and visits["chrome"] == app.CHROME, "concurrent visits")
    report["visits"] = {key: visits[key] for key in ("closed", "visits", "peak", "browserClosed", "chrome")}
    report["pressed"] = totals["pressed"]
    if case == "transfer":
        require(events == ["exit", "cancelled", "fetch"] and len(list(folder.iterdir())) == 1, "transfer cancellation")
        return
    require(events == ["exit", "handoff", "fetch"], "handoff order")
    report.update(check_recordings(folder))


def chrome_archive(work):
    # The MCR image contains a different browser and no unzip. Repack the verified shell.
    with tempfile.TemporaryDirectory() as unpacked:
        subprocess.run(["unzip", "-q", preparation.fetched(*app.BROWSER), "-d", unpacked], check=True)
        with tarfile.open(work / "chrome.tar", "w") as archive:
            archive.add(unpacked, arcname=Path(app.SHELL).name)


def measure(report):
    for name in ("scanner.py", "modal_probe.py"):
        (HERE / name).chmod(0o644)
    with tempfile.TemporaryDirectory() as work, private_staging(Path(work) / "private", report) as observe:
        work = Path(work)
        project = work / "fixture"
        project.mkdir()
        pool = work / "private"
        abrupt_stop(pool)
        report["orphan_removed_live_peer_preserved"] = True
        (project / "control.har").touch()
        require(not clean_outputs(project), "file control")
        (project / "control.har").unlink()
        (project / "control.txt").write_bytes(MARKER)
        require(not clean_outputs(project), "marker control")
        (project / "control.txt").unlink()
        root = str(project)
        with egress.analysis(root), egress.asking("zap"), container.lease() as engine:
            guest_engine(engine)
            report["engine"] = engine.name
            if scanner.ALPINE:
                import alpine
                report["stage"] = "Alpine preparation"
                report["alpine"] = alpine.prepare()
                report["stage"] = "Alpine preflight"
            report["preflight"] = scanner.preflight()
            report["browser_image"] = IMAGE
            report["browser_sha256"] = app.BROWSER[1]
            report["playwright"] = app.PLAYWRIGHT
            require(app.PLAYWRIGHT == probe.PLAYWRIGHT and app.CHROME == probe.CHROME, "versions")
            report["stage"] = "registry"
            registry = "mcr.microsoft.com"
            asked, _ = egress.preflight(root, (registry,))
            if asked:
                egress.reply(root, [registry], "once")
            report["registry"] = {"host": registry, "reply": "once" if asked else "already allowed"}
            require(egress.decide(registry, root, egress.load(root), egress.session(root)) == "allow", "registry")
            report["stage"] = "browser image"
            container.pin(lambda *a, **kw: container.cli(engine, *a, **kw), IMAGE, timeout=480)
            chrome_archive(work)
            for case in ("complete", "write", "transfer"):
                report["stage"] = case
                data = report[case] = {}
                with private_run(pool) as tmp:
                    capture(engine, project, tmp, work / case, case, data)
                    if case != "write":
                        require(len(list(tmp.glob("*.har"))) == (3 if case == "complete" else 1), "private files")
                        observe(case)
                    if case == "complete":
                        scanner.measure(tmp, data)
                require(not tmp.exists(), "cleanup")
        report["registry"]["after"] = egress.decide(registry, root, egress.load(root), egress.session(root))
        require(not asked or report["registry"]["after"] == "ask", "registry cleanup")
        require(not list(pool.iterdir()) and clean_outputs(project), "guest cleanup")
        report["private_runs_remaining"] = len(list(pool.iterdir()))


if __name__ == "__main__":
    if not __debug__ or os.environ.get("Z1_RUNTIME") != "vm" or HERE != Path("/opt/probe"):
        raise SystemExit("Z1 requires the isolated benchmark VM")
    result = {"stage": "preflight", "passed": False}
    os.umask(0o077)
    try:
        with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet):
            measure(result)
        result.update(stage="finished", passed=True)
    except Exception as error:
        # No raw diagnostics, paths from archives, API responses or exceptions go to the caller.
        import traceback
        result["failure"] = type(error).__name__
        result["scanner_lines"] = scanner.FAILURE
        result["at"] = [f"{Path(item.filename).name}:{item.lineno}" for item in traceback.extract_tb(error.__traceback__)]
    summary = json.dumps(result)
    if MARKER.decode() in summary or ".har" in summary or len(summary) > 4000:
        raise SystemExit(1)
    print(summary, flush=True)
