"""Compare Kiri paths on the fixed Z0 fixture. Start only via modal_handoff.py --kiri."""
import contextlib
import json
import os
import secrets
import shutil
import socket
import subprocess
import tarfile
import tempfile
import time
import traceback
from pathlib import Path
from unittest.mock import patch

from daodan.core import container, egress, preparation
from daodan.core.dynamic import app

import modal_probe as probe
import isolate
from handoff import HERE, IMAGE, require
from scanner import listening

BARE = "ghcr.io/zaproxy/zaproxy@" + probe.IMAGES["bare"]
MODES = ("direct", "proxy", "offline", "isolated")
LIMITS = {"memory": 1536 * 2**20, "pids": 256, "cpus": 2}
PAGES = """
import json, sys, modal_probe as p, read_kiri
class Count(p.Pages):
    def do_GET(self):
        if self.path != '/counts':
            return super().do_GET()
        observation = read_kiri.local_control() if self.server.live else {}
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps([self.received, observation]).encode())
server = p.ThreadingHTTPServer(('127.0.0.1', p.APP_PORT), Count)
server.live = sys.argv[1] in ('proxy', 'isolated')
server.serve_forever()
"""
START = """
umask 077
mkdir /tmp/session
printf 'api.key=%s\\n' "$FIXTURE_KEY" >/tmp/key
unset FIXTURE_KEY
exec /zap/zap.sh -daemon -silent -host 127.0.0.1 -port 8090 -dir /tmp/session -configfile /tmp/key >/tmp/zap.log 2>&1
"""


def services(mode, env):
    pages = {"name": "pages", "host": "localhost", "image": container.PROXY_IMAGE,
             "files": [["modal_probe.py", "/modal_probe.py"], ["read_kiri.py", "/read_kiri.py"]],
             "command": ["python3", "-Bc", PAGES, mode],
             "env": {"PYTHONPATH": "/"}}
    if mode != "proxy":
        return [pages]
    return [pages,
            {"name": "zap", "host": "localhost", "image": BARE, "env": env, "wait_seconds": 100,
             "args": ["--user", container.NOBODY, "--entrypoint", "/bin/sh"], "command": ["-ec", START]},
            {"name": "router", "host": "localhost", "image": isolate.ROUTER, "proxied": True,
             "args": ["--entrypoint", "/bin/sh"], "command": ["-ec", isolate.ROUTE]}]


def read(engine, mode, work, network, mounts, env, data, *, output=None):
    require(not listening(probe.ZAP_PORT) and not listening(8091), "forwarded port")
    row = container.phase(engine, "reader", image=container.PROXY_IMAGE, network=network,
                          command=["python3", "-B", "read_kiri.py", mode], env=env, limits=LIMITS,
                          flags=container.RESTORE, volumes=mounts, timeout=165, copy=work / "reader.tar",
                          outputs=[], out_dir=work / (output or mode))
    require(row.get("exit_code") == 0, "reader")
    data["reader"] = json.loads(Path(row["log"]).read_text())


def namespaces(reader, client):
    seen = [entry.pop("namespace", None) for entry in
            (reader, reader.get("app_control", {}), client.get("control", {}))]
    require(all(isinstance(value, str) and value.startswith("net:[") for value in seen), "namespace")
    return len(set(seen))


def browser(engine, mode, work, env, volume, data):
    original = container.phase
    active = None

    def execute(engine, name, **options):
        nonlocal active
        if name != "execute":
            return original(engine, name, **options)
        if volume:
            options["volumes"] = [volume + ":/recordings"]
        scanner = options["network"]
        if mode == "isolated":
            active = container.HELD.get()
            options["network"], scanner = isolate.separate(engine, options, BARE, START, env, LIMITS)
            data["private_mounts"] = True
        row = original(engine, name, **options)
        if row.get("exit_code") == 0:
            read(engine, "direct" if volume else mode, work, scanner, [],
                 {"FIXTURE_KEY": env["FIXTURE_KEY"]}, data, output=mode)
            data["served"] = data["reader"].pop("served", 0)
        return row

    out = work / mode
    inputs = {"/work/compare.cjs": HERE / "compare.cjs", "/work/core.tgz": Path("/opt/core.tgz"),
              "/work/chrome.tar": work / "chrome.tar", "/work/modal_probe.py": HERE / "modal_probe.py",
              "/work/read_kiri.py": HERE / "read_kiri.py"}
    with container.beside(services(mode, env), {}), patch.object(container, "phase", execute):
        row = container.run_in_container(
            work / "fixture", ["sh", "-ec", 'tar xf chrome.tar && tar xzf core.tgz && exec node compare.cjs "$1"',
                               "browser", mode], engine=engine, keep_engine=True, image=IMAGE, inputs=inputs,
            env={"PLAYWRIGHT_BROWSERS_PATH": "/work"}, outputs=[], out_dir=out, memory_exact=True, timeout=180, **LIMITS)
    data["services"] = {s["name"]: s["outcome"] for s in row.get("services", [])}
    data["exit"] = row.get("exit_code")
    if active:
        entry, held = active
        data["isolated_cleanup"] = (not entry.exists() and len(held["names"]) == 3 and
                                    all(container.cli(engine, "volume", "inspect", v).returncode != 0
                                        for v in held["names"]))
    if data["exit"] == 2:
        diagnostic = json.loads((out / "execute.log").read_text())
        data["stage"], data["reason"] = diagnostic["stage"], diagnostic["reason"]
    require(row["state"] == "done" and data["exit"] == 0, "browser")
    data["browser"] = json.loads((out / "execute.log").read_text())
    if mode in ("proxy", "isolated"):
        data["network_namespaces"] = namespaces(data["reader"], data["browser"])
    data["refused"] = sorted({str(r["port"]) for r in row.get("refused", []) if r["host"] == "other.test"})


def scanner_env():
    return {"FIXTURE_KEY": secrets.token_hex(32), "HOME": "/tmp", "ZAP_PORT": str(probe.ZAP_PORT),
            "JAVA_TOOL_OPTIONS": "-Xmx768m -XX:ActiveProcessorCount=2 -Duser.home=/tmp"}


def compare(engine, work, mode, data):
    token = secrets.token_hex(6)
    run = container.running(engine, token)
    mark = container.HELD.set(run)
    volume = "daodan-state-" + token if mode == "offline" else None
    env = scanner_env()
    try:
        if volume:
            container.hold("names", volume)
            container.checked(container.cli(engine, "volume", "create", volume), "volume")
        started = time.monotonic()
        browser(engine, mode, work, env, volume, data)
        data["pod_seconds"] = round(time.monotonic() - started, 2)
        if volume:
            started = time.monotonic()
            mount = volume + ":/recordings:ro"
            network = isolate.start(engine, BARE, START, "none", [mount], env, LIMITS)
            read(engine, mode, work, network, [mount], {"FIXTURE_KEY": env["FIXTURE_KEY"]}, data)
            data["offline_seconds"] = round(time.monotonic() - started, 2)
    finally:
        container.HELD.reset(mark)
        container.clean_run(engine, run)
        data["cleanup"] = not run[0].exists() and not listening(8090) and not listening(8091)
        if volume:
            data["cleanup"] &= container.cli(engine, "volume", "inspect", volume).returncode != 0
    for path in (work / mode).rglob("*"):
        if path.is_file():
            contents = path.read_bytes()
            require(path.suffix != ".har" and b"session=abc123" not in contents and
                    env["FIXTURE_KEY"].encode() not in contents, "disclosure")


def passed(mode, data):
    ready = {"pages": "ready"}
    reader = {"passed": True}
    client = {"chrome": app.CHROME, "closed": True, "replies": [200, 403, 200, None, 500]}
    if mode == "proxy":
        if data.get("network_namespaces") != 1:
            return False
        ready.update(zap="ready", router="ready")
        reader["app_control"] = {"open": [3000, 8090, 8091], "private": True}
        client["control"] = {"open": [3000, 8090, 8091], "private": True}
    elif mode == "isolated":
        if (data.get("isolated_cleanup") is not True or data.get("private_mounts") is not True
                or data.get("network_namespaces") != 3):
            return False
        reader.update(app_control={"open": [3000], "private": True}, loopback_only=True, router_closed=True)
        client["control"] = {"open": [8091], "private": True, "loopback_only": True}
    elif mode == "offline":
        reader.update(loopback_only=True, read_only=True)
    elif mode != "direct":
        return False
    if mode != "direct":
        reader.update(key_required=True, messages=3, pairs=10, queue_left=0)
    return (data.get("cleanup") is True and data.get("served") == 3 and data.get("reader") == reader
            and data.get("browser") == client
            and data.get("refused") == ["443", "80"] and data.get("services") == ready and data.get("exit") == 0)


def measure(report, exercise=None):
    require(not shutil.which("java"), "guest Java")
    with socket.create_server(("127.0.0.1", 0)) as control:
        require(listening(control.getsockname()[1]), "listener control")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        project = work / "fixture"
        project.mkdir()
        reader = work / "reader"
        reader.mkdir()
        container.copy_perimeter(reader, work / "reader.tar",
                                 {"/work/modal_probe.py": HERE / "modal_probe.py",
                                  "/work/read_kiri.py": HERE / "read_kiri.py",
                                  "/work/reference.json": probe.REFERENCE}, readable=True)
        root = str(project)
        with egress.analysis(root), egress.asking("zap"), container.lease() as engine:
            report.update(engine=engine.name, zap=BARE, version=probe.ZAP_VERSION, router=isolate.ROUTER,
                          java_in_guest=False, listener_control=True)
            decisions = report["registry"] = {}
            for image in (IMAGE, BARE, isolate.ROUTER):
                started = time.monotonic()
                host = image.split("/")[0]
                asked, _ = egress.preflight(root, (host,))
                if asked:
                    egress.reply(root, [host], "once")
                decisions[host] = {"reply": "once" if asked else "already allowed"}
                require(egress.decide(host, root, egress.load(root), egress.session(root)) == "allow", "registry")
                container.pin(lambda *a, **kw: container.cli(engine, *a, **kw), image, timeout=480)
                if exercise:
                    decisions[host]["seconds"] = round(time.monotonic() - started, 3)
            with tempfile.TemporaryDirectory() as folder:
                subprocess.run(["unzip", "-q", preparation.fetched(*app.BROWSER), "-d", folder], check=True)
                with tarfile.open(work / "chrome.tar", "w") as archive:
                    archive.add(folder, arcname=Path(app.SHELL).name)
            if exercise:
                exercise(engine, work, report)
            for mode in (() if exercise else MODES):
                data = report[mode] = {}
                try:
                    compare(engine, work, mode, data)
                    data["passed"] = passed(mode, data)
                except Exception as error:
                    failure(data, error)
        for host, item in decisions.items():
            item["after"] = egress.decide(host, root, egress.load(root), egress.session(root))
            require(item["reply"] != "once" or item["after"] == "ask", "registry cleanup")
        if not exercise:
            report["passed"] = all(report[m]["passed"] for m in MODES)


def failure(data, error):
    lines = traceback.extract_tb(error.__traceback__)
    data.update(passed=False, failure=type(error).__name__, at=[item.lineno for item in lines])


if __name__ == "__main__":
    if not __debug__ or os.environ.get("Z1_RUNTIME") != "vm" or HERE != Path("/opt/probe"):
        raise SystemExit("use modal_handoff.py --kiri")
    result = {}
    try:
        with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet):
            measure(result)
    except Exception as error:
        failure(result, error)
    print(json.dumps(result), flush=True)
