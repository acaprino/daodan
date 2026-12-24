"""Can a white-hat tool work in Kiri without Daodan's engine socket? The two routes of `README.md`, with stand-ins.

Runs as root in a disposable VM with cgroup v2 (the command is in the README). Neither Decepticon nor ARTEX is
installed: the app, the agent, the tools server and the runner below are Daodan's own few lines.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import platform
import signal
import time
import traceback
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from pathlib import Path

from daodan.core import container, kiri_linux

IMAGE = container.PROXY_IMAGE
WORD = "bookshop-is-open"
OUTSIDE = "1.1.1.1:443"  # a public address
MEMORY = 4 * 2**30  # the second engine's total, for every container the tool creates
SOCKET = container.SOCKET.removeprefix("unix://")
ROUTES = {"A": ("A1", "A2", "A3", "A4"), "B": ("B1", "B2", "B3", "B4", "B5", "B6")}
LIMITS = ("--memory", "128m", "--pids-limit", "64")

APP = f"""
from http.server import BaseHTTPRequestHandler, HTTPServer
class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"{WORD}")
HTTPServer(("0.0.0.0", 8080), Page).serve_forever()
"""
# One command, as a program of its own: what the shape of a tools container needs, and no shell.
TOOLS = """
import json, subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
class Fetch(BaseHTTPRequestHandler):
    def do_POST(self):
        asked = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        done = subprocess.run(["wget", "-T", "5", "-qO-", asked["url"]], capture_output=True)
        self.send_response(200); self.end_headers(); self.wfile.write(done.stdout)
HTTPServer(("0.0.0.0", 9999), Fetch).serve_forever()
"""
AGENT = """
import json, sys, urllib.request
body = json.dumps({"url": sys.argv[1]}).encode()
print(urllib.request.urlopen("http://tools:9999/", data=body, timeout=15).read().decode())
"""
REACH = """
import json, os, socket, sys
def tried(what):
    try:
        what(); return "open"
    except OSError as error:
        return "closed: " + type(error).__name__
def connect(host, port):
    socket.create_connection((host, port), timeout=5).close()
found = {f"{h}:{p}": tried(lambda: connect(h, int(p))) for h, p in (a.rsplit(":", 1) for a in sys.argv[1:])}
found["name"] = tried(lambda: socket.getaddrinfo("example.com", 443))
found["raw"] = tried(lambda: socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP).close())
found["uid"] = os.getuid()
found["capabilities"] = next(l.split()[1] for l in open("/proc/self/status") if l.startswith("CapEff"))
found["socket"] = any(map(os.path.exists, ("/var/run/docker.sock", "/run/docker.sock", "/run/kiri/docker.sock")))
print(json.dumps(found))
"""
# The runner's half of ARTEX's shape: a network and a worker made through the engine's API, and one page fetched.
RUNNER = """
import http.client, json, socket, sys
image, app = sys.argv[1:]
class Engine(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX); self.sock.settimeout(60); self.sock.connect("/var/run/docker.sock")
def ask(method, path, body=None):
    link = Engine("engine")
    link.request(method, path, json.dumps(body) if body is not None else None, {"Content-Type": "application/json"})
    answer = link.getresponse(); data = answer.read()
    if answer.status >= 300:
        raise SystemExit(f"{method} {path}: {answer.status} {data[:300]!r}")
    return data
seen = json.loads(ask("GET", "/containers/json?all=1"))
ask("POST", "/networks/create", {"Name": "task-1", "Internal": True, "EnableIPv6": False,
    "Options": {"com.docker.network.bridge.gateway_mode_ipv4": "isolated"}})
ask("POST", "/networks/task-1/connect", {"Container": app, "EndpointConfig": {"Aliases": ["app"]}})
ask("POST", "/containers/create?name=worker-1", {"Image": image, "Cmd": ["sleep", "120"], "User": "10001:10001",
    "HostConfig": {"NetworkMode": "task-1", "ReadonlyRootfs": True, "CapDrop": ["ALL"], "PidsLimit": 512,
                   "SecurityOpt": ["no-new-privileges:true"], "Memory": 2 * 2**30, "NanoCpus": 2 * 10**9,
                   "Tmpfs": {"/tmp": "size=16m"}}})
ask("POST", "/containers/worker-1/start")
made = json.loads(ask("POST", "/containers/worker-1/exec", {"AttachStdout": True, "AttachStderr": True, "Tty": True,
    "Cmd": ["wget", "-T", "5", "-qO-", "http://app:8080/"]}))["Id"]
page = ask("POST", f"/exec/{made}/start", {"Detach": False, "Tty": True}).decode("utf-8", "replace").strip()
print(json.dumps({"page": page, "names": sorted(name for c in seen for name in c["Names"])}))
"""

Measure = Callable[[], tuple[bool, dict]]


def said(engine: container.Engine, *args: str, timeout: float = 120) -> str:
    done = container.checked(container.cli(engine, *args, timeout=timeout), " ".join(args[:2]))
    return done.stdout.decode("utf-8", "replace").strip()


def serve(engine: container.Engine, name: str, network: str, alias: str, script: str) -> None:
    said(engine, "run", "-d", "--name", name, "--network", network, "--network-alias", alias, *container.UNPRIVILEGED,
         *LIMITS, IMAGE, "python3", "-c", script)


def reach(engine: container.Engine, name: str, *addresses: str) -> dict:
    return json.loads(said(engine, "exec", name, "python3", "-c", REACH, *addresses))


def from_default_network(engine: container.Engine) -> dict:
    return json.loads(said(engine, "run", "--rm", *container.UNPRIVILEGED, *LIMITS, IMAGE, "python3", "-c", REACH,
                           OUTSIDE))


def pull(engine: container.Engine) -> None:
    container.pin(lambda *args, timeout: container.cli(engine, *args, timeout=timeout), IMAGE, 300)


def patient(work: Callable[[], str], seconds: float = 15) -> str:
    """The answer of `work`, asked again while its server is starting."""
    end = time.monotonic() + seconds
    while True:
        try:
            return work()
        except RuntimeError:
            if time.monotonic() > end:
                raise
            time.sleep(0.5)


def fetch_through_tools(engine: container.Engine, network: str) -> str:
    return patient(lambda: said(engine, "run", "--rm", "--network", network, *container.UNPRIVILEGED, *LIMITS, IMAGE,
                                "python3", "-c", AGENT, "http://app:8080/"))


def recorded(measures: dict[str, Measure]) -> dict[str, dict]:
    """Every measure in order; one that raises is an error and does not stop the others."""
    found = {}
    for name, measure in measures.items():
        try:
            passed, facts = measure()
            found[name] = {"status": "pass" if passed else "fail", "facts": facts}
        except Exception as error:  # the run is paid: the cause is kept and the other measures still run
            found[name] = {"status": "error", "facts": {"error": f"{type(error).__name__}: {error}",
                                                        "trace": traceback.format_exc()[-1500:]}}
        print("MEASURE", name, json.dumps(found[name]), flush=True)
    return found


def route_a(engine: container.Engine) -> dict[str, dict]:
    for number in ("1", "2"):
        container.internal_network(engine, f"analysis-{number}")
        serve(engine, f"app-{number}", f"analysis-{number}", "app", APP)
        serve(engine, f"tools-{number}", f"analysis-{number}", "tools", TOOLS)

    def work() -> tuple[bool, dict]:
        word, facts = fetch_through_tools(engine, "analysis-1"), reach(engine, "tools-1")
        return word == WORD and facts["uid"] == 65532 and int(facts["capabilities"], 16) == 0, {"word": word, **facts}

    def no_socket() -> tuple[bool, dict]:
        mounts = {name: json.loads(said(engine, "inspect", "--format", "{{json .Mounts}}", name)) or []
                  for name in ("app-1", "tools-1")}
        sockets = {name: reach(engine, name)["socket"] for name in mounts}
        return not any(mounts.values()) and not any(sockets.values()), {"mounts": mounts, "socket": sockets}

    def no_way_out() -> tuple[bool, dict]:
        inside, control = reach(engine, "tools-1", OUTSIDE), from_default_network(engine)
        return (inside[OUTSIDE] != "open" and inside["name"] != "open" and control[OUTSIDE] == "open",
                {"tools": inside, "control": control})

    def two_analyses() -> tuple[bool, dict]:
        address = said(engine, "inspect", "--format", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
                       "app-2")
        own, other = reach(engine, "tools-2", f"{address}:8080"), reach(engine, "tools-1", f"{address}:8080")
        key = f"{address}:8080"
        return own[key] == "open" and other[key] != "open", {"own": own[key], "other": other[key]}

    return recorded({"A1": work, "A2": no_socket, "A3": no_way_out, "A4": two_analyses})


@contextlib.contextmanager
def second_engine(home: Path) -> Iterator[tuple[container.Engine, Path]]:
    """Another Kiri of Daodan's, by the same `kiri_linux.start`, with a home and a cgroup of its own."""
    name, shared = kiri_linux.CGROUP_NAME, os.environ.get("DAODAN_SHARED_DIR")
    kiri_linux.CGROUP_NAME = f"{name}-tool"
    os.environ["DAODAN_SHARED_DIR"] = str(home)
    try:
        engine = kiri_linux.start()
    finally:
        kiri_linux.CGROUP_NAME = name
        if shared is None:
            del os.environ["DAODAN_SHARED_DIR"]
        else:
            os.environ["DAODAN_SHARED_DIR"] = shared
    try:
        yield engine, kiri_linux.CGROUPS / f"{name}-tool"
    finally:
        engine.stop()


def end_link(cgroup: Path) -> list[int]:
    """End `pasta`, the only link of the engine in `cgroup` to the outside."""
    ended = []
    for pid in (cgroup / "daemon" / "cgroup.procs").read_text(encoding="ascii").split():
        if Path(f"/proc/{pid}/comm").read_text(encoding="utf-8").startswith(("pasta", "passt")):
            os.kill(int(pid), signal.SIGTERM)
            ended.append(int(pid))
    return ended


def run_runner(engine: container.Engine, look: Callable[[], dict] = dict) -> dict:
    """One task of the runner, with `look` called while its worker is alive."""
    try:
        facts = json.loads(said(engine, "run", "--rm", "--name", "runner", "--user", "0", *container.CAPLESS, *LIMITS,
                                "--network", "none", "-v", f"{SOCKET}:/var/run/docker.sock", IMAGE, "python3", "-c",
                                RUNNER, IMAGE, "app", timeout=180))
        return {**facts, **look()}
    finally:
        for args in (("rm", "-f", "worker-1"), ("network", "disconnect", "-f", "task-1", "app"),
                     ("network", "rm", "task-1")):
            container.cli(engine, *args)


def route_b(first: container.Engine, home: Path) -> dict[str, dict]:
    with second_engine(home) as (engine, cgroup):
        (cgroup / "memory.max").write_text(str(MEMORY), encoding="ascii")
        pull(engine)
        said(engine, "run", "-d", "--name", "app", *container.UNPRIVILEGED, *LIMITS, IMAGE, "python3", "-c", APP)

        def two_engines() -> tuple[bool, dict]:
            ids = [said(one, "info", "--format", "{{.ID}}") for one in (first, engine)]
            return first.argv != engine.argv and cgroup.is_dir(), {"ids": ids, "cgroup": str(cgroup)}

        def work() -> tuple[bool, dict]:
            facts = run_runner(engine)
            return facts["page"] == WORD, facts

        def separation() -> tuple[bool, dict]:
            names = said(engine, "ps", "-a", "--format", "{{.Names}}").splitlines()
            code = container.cli(engine, "inspect", "app-1").returncode
            running = "app-1" in said(first, "ps", "--format", "{{.Names}}").splitlines()
            return running and "app-1" not in names and code != 0, {"names": names, "inspect": code, "first": running}

        def total_limit() -> tuple[bool, dict]:
            def look() -> dict:
                pid = said(engine, "inspect", "--format", "{{.Id}}", "worker-1")
                return {"worker": [str(path.relative_to(cgroup)) for path in kiri_linux.cgroup_tree(cgroup)
                                   if pid in path.name]}
            facts, limit = run_runner(engine, look), (cgroup / "memory.max").read_text(encoding="ascii").strip()
            return bool(facts["worker"]) and limit == str(MEMORY), {**facts, "memory.max": limit}

        def closed_network() -> tuple[bool, dict]:
            before, ended = from_default_network(engine), end_link(cgroup)
            time.sleep(1)
            after, task = from_default_network(engine), run_runner(engine)
            return (before[OUTSIDE] == "open" and bool(ended) and after[OUTSIDE] != "open" and task["page"] == WORD,
                    {"before": before[OUTSIDE], "after": after[OUTSIDE], "page": task["page"], "ended": len(ended)})

        found = recorded({"B1": two_engines, "B2": work, "B3": separation, "B4": total_limit, "B5": closed_network})

    def end() -> tuple[bool, dict]:
        word = fetch_through_tools(first, "analysis-1")
        return word == WORD and not cgroup.exists(), {"word": word, "cgroup_left": cgroup.exists()}

    return {**found, **recorded({"B6": end})}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args()
    began, found = time.monotonic(), {}
    engine = kiri_linux.start()
    try:
        pull(engine)
        found.update(route_a(engine))
        found.update(route_b(engine, Path("/var/lib/daodan-tool-engine")))
    except Exception as error:  # what stopped a route is part of the result of a paid run
        found["stopped"] = {"status": "error", "facts": {"error": f"{type(error).__name__}: {error}",
                                                         "trace": traceback.format_exc()[-3000:]}}
    finally:
        engine.stop()
    passed = {route: [found.get(name, {}).get("status") for name in names] == ["pass"] * len(names)
              for route, names in ROUTES.items()}
    report = {"kiri": container.KIRI_VERSION, "kernel": platform.release(), "image": IMAGE,
              "date": datetime.now(UTC).isoformat(timespec="seconds"), "seconds": round(time.monotonic() - began, 1),
              "passed": passed, "measures": found}
    options.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print("RESULT", json.dumps(passed), flush=True)


if __name__ == "__main__":
    main()
