"""ZAP behind a private route for one visited app, on Daodan's own Kiri: the network layout of the Z1 isolated path.

Four containers beside the run's pod, each with one job and no TCP listener a project reaches:
- the edge (HAProxy, in the pod's network) owns three Unix sockets: the app's port, the run's egress proxy and one
  socket per private link (`passive_route.admitted`);
- ZAP runs on network `none`; the relay (HAProxy, in ZAP's namespace) gives it the app at its usual
  `127.0.0.1:<port>` and offers ZAP's API on a socket;
- the router (HAProxy, network `none`) is the browser's proxy on `127.0.0.1:8091`: a request for the origin, matched
  on both its URL and its Host, goes to ZAP; one for an admitted link to its socket; the rest, CONNECT included, to
  the run's egress proxy, which keeps deciding as it does for an ordinary visit.

The HAProxy configurations and ZAP's key are files copied into each container before it starts (`cp`), never text a
shell reads; every authority in them is a host of letters, digits, `-`, `.` and `_` and a port, checked again here
(an HAProxy map was weighed for the names: it would need the URL split to match the URL and the Host together, and
the checked names already carry no character HAProxy's grammar reads). The only process with CHOWN gives the socket
volumes to `NOBODY`, with no network and no project code (`container.OWN`).

CPU and memory: each container gets the `limits` passed (`LIMITS` by default: measured on the synthetic benchmarks
only, `benchmarks/zap-proxy/README.md`); the JVM reads its own cgroup, and `scanner_env` gives it the share of
heap (`-XX:MaxRAMPercentage`) and the CPUs (`-XX:ActiveProcessorCount`) of those limits; HAProxy runs one thread
(`nbthread 1`). A process the kernel killed for memory is read by `killed` from the container's `memory.events`
(`oom_kill`) before teardown, and gives `passive_scan_not_finished` with that cause.

Nothing here is wired into the launcher yet. `supported` says where the layout was measured.
"""
from __future__ import annotations

import contextlib
import io
import json
import secrets
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.parse

from daodan.core import container
from daodan.core.dynamic.passive_route import _named

ROUTER = "docker.io/library/haproxy@sha256:eafff59d618230cbbfac285637a1d4e8320b44f36d5fafde41926e86b2bb126e"
SCANNER = "ghcr.io/zaproxy/zaproxy@sha256:e9421ba95e28b0a901738be36ef3bc5697844185b839e1ae12ff1089a85821bc"
SOCKETS = ("/to-app", "/to-zap", "/to-gate")
ROUTER_PORT = 8091
MARKS_PORT = 8092  # the browser's end of Daodan's mark channel to a served process app (`passive_run`), raw TCP
LIMITS = {"memory": 1536 * 2**20, "pids": 256, "cpus": 2}
HEALTH = ("--health-interval", "2s", "--health-retries", "48")  # the image's own check, on `ZAP_PORT`
CONFIG = "/daodan/haproxy.cfg"
KEY = "/daodan/zap.properties"
# Fixed scripts: no value of a run is ever part of them.
HAPROXY = ["-ec", f"umask 077\nexec haproxy -db -f {CONFIG}"]
START = ["-ec", "umask 077\nmkdir /tmp/session\nexec /zap/zap.sh -daemon -silent -host 127.0.0.1 -port \"$ZAP_PORT\" "
         f"-dir /tmp/session -configfile {KEY} >/tmp/zap.log 2>&1"]
UNAVAILABLE = (RuntimeError, OSError, subprocess.TimeoutExpired)
# The Kiri the layout was measured on (`benchmarks/zap-proxy/results`). It moves only after a run on another one, never
# with `container.KIRI_VERSION`. The tests on a real Kiri set it to the pinned version: they are that run.
MEASURED = "0.3.2"
UNMEASURED = f"ZAP's isolated path was measured only on Linux with Kiri {MEASURED}"
NOT_STARTED = "passive_scan_not_started"
NOT_FINISHED = "passive_scan_not_finished"
HEADER = """global
    nbthread 1
defaults
    timeout connect 5s
    timeout client 30s
    timeout server 30s
"""


class Leftover(RuntimeError):
    """A resource of the route is still there after teardown: its receipt stays for `container.sweep`."""


def supported(engine: container.Engine) -> bool:
    """Only where the layout was measured: Daodan's own Kiri at `MEASURED` on Linux, whose internal network keeps
    the host off the bridge (`container.internal_network`). WSL 2 is not measured."""
    return runnable() and engine.name.startswith(f"daodan-kiri@{MEASURED}+")


def runnable() -> bool:
    """What the plan asks before a run has its engine: Linux, and a pinned Kiri that is the measured one."""
    return sys.platform == "linux" and container.KIRI_VERSION == MEASURED


def zap_port(port: int) -> int:
    """ZAP's port in its own namespace, where the relay also serves the app at `port`."""
    return 8089 if port == 8090 else 8090


def scanner_env(limits: dict, port: int) -> dict[str, str]:
    """ZAP's environment: no value of the project; the JVM's heap share and CPUs from the container's `limits`."""
    return {"HOME": "/tmp", "ZAP_PORT": str(zap_port(port)),
            "JAVA_TOOL_OPTIONS": f"-XX:MaxRAMPercentage=50 -XX:ActiveProcessorCount={int(limits['cpus'])} "
                                 "-Duser.home=/tmp"}


def _authority(text) -> str:
    """`host:port` as the router matches it, or ValueError: never a word HAProxy's grammar reads otherwise."""
    host, _, port = str(text).rpartition(":")
    if not (_named(host) and port.isascii() and port.isdecimal() and 0 < int(port) < 65536):
        raise ValueError("not a checked authority")
    return f"{host}:{int(port)}"


def gate(proxy: str) -> str:
    """The door of the run's egress proxy that opens tunnels (`container.PROXY_PORT`, given as
    `http://<host>:<port>`) as an HAProxy destination."""
    parts = urllib.parse.urlsplit(proxy)
    if parts.scheme != "http" or parts.path not in ("", "/") or parts.query or parts.username or not parts.port:
        raise ValueError("not the run's egress proxy")
    return _authority(f"{parts.hostname}:{parts.port}")


def configs(port: int, origin: list[str], links: list[list], egress: str, marks: int | None = None) -> dict[str, str]:
    """The edge's, the relay's and the router's configurations for the app at `port`, reached under the `origin`
    authorities, the private `links` (`[authority, port]`) and the run's `egress` proxy (`gate`). With `marks`, the
    served app's mark port in the pod: a TCP listener of the router at `MARKS_PORT` reaches it, apart from the
    browser's HTTP frontend, so a page, whose every request goes through that frontend, never reaches it."""
    port = int(_authority(f"localhost:{port}").rpartition(":")[2])
    origin = [_authority(item) for item in origin]
    links = [(_authority(authority), int(_authority(f"localhost:{to}").rpartition(":")[2])) for authority, to in links]
    if not origin or any(item.rpartition(":")[2] != str(port) for item in origin):
        raise ValueError("the origin is not the app's port")
    if any(authority in origin for authority, _ in links):
        raise ValueError("a link names the origin")
    egress = _authority(egress)
    pages = sorted({to for _, to in links})
    if marks is not None:
        marks = int(_authority(f"localhost:{marks}").rpartition(":")[2])
        if marks == port or marks in pages:
            raise ValueError("the mark port is the app's or a link's")
    edge = HEADER + f"""listen application
    bind /to-app/socket mode 600
    server pages 127.0.0.1:{port}
listen egress
    bind /to-gate/socket mode 600
    server gate {egress}
""" + "".join(f"""listen pages{to}
    bind /to-gate/pages{to} mode 600
    server pages 127.0.0.1:{to}
""" for to in pages) + (f"""listen marks
    bind /to-gate/marks mode 600
    server marks 127.0.0.1:{marks}
""" if marks is not None else "")
    relay = HEADER + f"""listen application
    bind 127.0.0.1:{port}
    server pages /to-app/socket
listen scanner
    bind /to-zap/socket mode 600
    server zap 127.0.0.1:{zap_port(port)}
"""
    rule = "    use_backend {} if !{{ method CONNECT }} {{ url_beg http://{}/ }} {{ hdr(host) -i {} }}\n"
    router = HEADER + f"""    mode http
frontend browser
    bind 127.0.0.1:{ROUTER_PORT}
""" + "".join(rule.format("app", item, item) for item in origin) + "".join(
        rule.format(f"pages{to}", authority, authority) for authority, to in links) + """    default_backend normal
backend app
    server zap /to-zap/socket
backend normal
    server gate /to-gate/socket
""" + "".join(f"""backend pages{to}
    http-request set-uri %[pathq]
    server pages /to-gate/pages{to}
""" for to in pages) + (f"""listen marks
    mode tcp
    bind 127.0.0.1:{MARKS_PORT}
    server marks /to-gate/marks
""" if marks is not None else "")
    return {"edge": edge, "relay": relay, "router": router}


def _files(files: dict[str, str]):
    """A tar of `files` (absolute path: text), each readable by any user: the engine's `cp` makes them root's. A
    file of the system, not a buffer: the engine's command line reads it as its standard input."""
    out = tempfile.TemporaryFile()
    with tarfile.open(fileobj=out, mode="w") as bundle:
        folders = sorted({path.rsplit("/", 1)[0] for path in files})
        for folder in folders:
            entry = tarfile.TarInfo(folder.lstrip("/"))
            entry.type, entry.mode = tarfile.DIRTYPE, 0o555
            bundle.addfile(entry)
        for path, text in files.items():
            data = text.encode("utf-8")
            entry = tarfile.TarInfo(path.lstrip("/"))
            entry.size, entry.mode = len(data), 0o444
            bundle.addfile(entry, io.BytesIO(data))
    out.seek(0)
    return out


def start(engine, image, command, network, mounts, limits, *, env=None, files=None, health=(), hosts=()) -> str:
    """One private container, held on the run in course, from `/bin/sh` with `command`; `files` copied in before it
    starts. `container:<name>`, a network the next one can join."""
    name = "daodan-" + secrets.token_hex(6)
    container.hold("containers", name)
    args = [word for key, value in (env or {}).items() for word in ("-e", f"{key}={value}")]
    for mount in mounts:
        args.extend(("-v", mount))
    args.extend(f"--add-host={host}:127.0.0.1" for host in hosts)
    container.checked(container.cli(
        engine, "create", "--name", name, *container.UNPRIVILEGED, "--network", network,
        "--memory", str(limits["memory"]), "--memory-swap", str(limits["memory"]),
        "--cpus", str(limits["cpus"]), "--pids-limit", str(limits["pids"]), *args,
        *health, "--entrypoint", "/bin/sh", image, *command), "create private service")
    if files:
        with _files(files) as bundle:
            container.checked(container.cli(engine, "cp", "-", f"{name}:/", stdin=bundle), "copy private files")
    container.checked(container.cli(engine, "start", name), "start private service")
    return "container:" + name


def check_mounts(engine, name, expected):
    """RuntimeError unless `name` mounts exactly `expected` (destination: writable)."""
    row = container.cli(engine, "inspect", "--format", "{{json .Mounts}}", name, timeout=15)
    mounts = json.loads(container.checked(row, "inspect private mounts").stdout)
    actual = sorted((mount["Destination"], mount["RW"]) for mount in mounts or [])
    if actual != sorted(expected.items()):
        raise RuntimeError("private mounts")


def unbound(engine, boxes) -> bool:
    """Whether none of `boxes` publishes a port on the host."""
    for box in boxes:
        row = container.cli(engine, "inspect", "--format", "{{json .HostConfig.PortBindings}}", box, timeout=15)
        if row.returncode or row.stdout.strip() not in (b"{}", b"null"):
            return False
    return bool(boxes)


def wait_ready(engine, scanner, seconds=100):
    """ZAP's own health check passed, or RuntimeError/TimeoutError."""
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        state = container.cli(engine, "inspect", "--format", container.SERVICE_STATE,
                              scanner.removeprefix("container:"), timeout=15)
        status = container.checked(state, "ZAP health").stdout.split()
        if status == [b"running", b"healthy"]:
            return
        if status != [b"running", b"starting"]:
            raise RuntimeError("ZAP service")
        time.sleep(1)
    raise TimeoutError("ZAP readiness")


def layout(engine, network, rendered, scanner, limits, out_dir, *, wait=None) -> tuple[str, str]:
    """The four containers and three socket volumes on the run in course: `(router, scanner)` as networks.
    `rendered` is `configs`; `scanner` the keyword arguments of ZAP's `start` (image, command, env, files, health,
    hosts)."""
    mounts = []
    for path in SOCKETS:
        volume = "daodan-state-" + secrets.token_hex(6)
        container.hold("names", volume)
        container.checked(container.cli(engine, "volume", "create", volume), "socket volume")
        mounts.append(volume + ":" + path)
    row = container.phase(engine, "sockets", image=container.PROXY_IMAGE,
                          command=["chown", container.NOBODY, *SOCKETS], network="none", env={},
                          limits=limits, timeout=30, copy=None, outputs=[], out_dir=out_dir,
                          volumes=mounts, flags=container.OWN)
    if row.get("exit_code") != 0:
        raise RuntimeError("socket ownership")
    app, zap, way = mounts

    def haproxy(name, net, volumes):
        return start(engine, ROUTER, HAPROXY, net, volumes, limits, files={CONFIG: rendered[name]})

    edge = haproxy("edge", network, [app, way])
    found = start(engine, scanner["image"], scanner["command"], "none", [], limits, env=scanner.get("env"),
                  files=scanner.get("files"), health=scanner.get("health", ()), hosts=scanner.get("hosts", ()))
    relay = haproxy("relay", found, [app + ":ro", zap])
    router = haproxy("router", "none", [zap + ":ro", way + ":ro"])
    expected = {edge: {"/to-app": True, "/to-gate": True}, found: {},
                relay: {"/to-app": False, "/to-zap": True}, router: {"/to-zap": False, "/to-gate": False}}
    for box, mounted in expected.items():
        check_mounts(engine, box.removeprefix("container:"), mounted)
    if not unbound(engine, [box.removeprefix("container:") for box in expected]):
        raise RuntimeError("a private container publishes a port")
    (wait or wait_ready)(engine, found)
    return router, found


def available(cli, boxes, network, ports) -> bool:
    """The run's services still running (and healthy where they have a check), and each of `ports` still accepting a
    connection at the pod's localhost: Kiri's ready result precedes ZAP's startup."""
    try:
        for box in boxes:
            row = cli("inspect", "--format", container.SERVICE_STATE, box, timeout=10)
            if row.returncode or row.stdout.split() not in ([b"running"], [b"running", b"healthy"]):
                return False
        return container.reached(cli, network, [str(port) for port in ports])
    except InterruptedError:
        raise
    except UNAVAILABLE:
        return False


def cleaned(engine, run) -> bool:
    """The route's receipt gone, and each container and volume it held absent as the engine says."""
    entry, held = run
    if entry.exists():
        return False
    try:
        return (all(container.cli(engine, "inspect", name, timeout=15).returncode != 0 for name in held["containers"])
                and all(container.cli(engine, "volume", "inspect", name, timeout=15).returncode != 0
                        for name in held["names"]))
    except (OSError, subprocess.TimeoutExpired):
        return False


def _cgroup(engine, box, name: str) -> str:
    """The text of the cgroup v2 file `name` of the running `box`, as the kernel writes it, or "" when it does not
    say."""
    try:
        row = container.cli(engine, "exec", box, "cat", f"/sys/fs/cgroup/{name}", timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return (row.stdout or b"").decode("ascii", "replace") if row.returncode == 0 else ""


def killed(engine, box) -> int | None:
    """How many processes the kernel killed for memory in `box` (cgroup v2 `memory.events`, line `oom_kill <n>`), or
    None when it does not say."""
    for line in _cgroup(engine, box, "memory.events").splitlines():
        key, _, value = line.partition(" ")
        if key == "oom_kill" and value.strip().isdecimal():
            return int(value)
    return None


def peak(engine, box) -> int | None:
    """The most memory `box` used so far, in bytes (cgroup v2 `memory.peak`, Linux 5.19 and later), or None."""
    value = _cgroup(engine, box, "memory.peak").strip()
    return int(value) if value.isdecimal() else None


def _teardown(engine, child) -> None:
    container.clean_run(engine, child)
    if not cleaned(engine, child):
        with contextlib.suppress(OSError):  # the receipt back, whatever removal said, for `container.sweep`
            container.record_volumes(child[0], **child[1])
        raise Leftover("the private route was not removed: its receipt stays for the next sweep")


@contextlib.contextmanager
def route(engine, *, network, boxes, port, origin, links, egress, out_dir, limits=LIMITS, key=None, scanner=None,
          marks=None):
    """ZAP's route for the app at `port` (`passive_route.admitted`: `origin`, `links`), on a receipt of its own, so a
    teardown removes only what it made. Yields `{"router", "scanner", "key"}` with the services checked again just
    before the visit, or `{"cause"}` once a failed setup is torn down and verified, when the caller makes the
    ordinary visit (`passive_scan_not_started`). Leftover when teardown leaves anything; the caller's run goes on
    holding its own resources as before."""
    child = container.running(engine, secrets.token_hex(6))
    key = key or secrets.token_hex(32)
    if scanner is None:
        hosts = sorted({item.rpartition(":")[0] for item in origin} - {"localhost", "127.0.0.1"})
        scanner = {"image": SCANNER, "command": START, "env": scanner_env(limits, port), "health": HEALTH,
                   "files": {KEY: f"api.key={key}\n"}, "hosts": hosts}
    found: dict = {}
    torn_down = False
    try:
        try:
            rendered = configs(port, origin, links, gate(egress), marks)
        except ValueError as error:
            found = {"cause": f"route: {error}"}
        else:
            mark = container.HELD.set(child)
            try:
                router, zap = layout(engine, network, rendered, scanner, limits, out_dir)
                found = {"router": router, "scanner": zap.removeprefix("container:"), "key": key}
            except InterruptedError:
                raise
            except UNAVAILABLE as error:
                found = {"cause": f"setup: {type(error).__name__}"}
            finally:
                container.HELD.reset(mark)
        cli = lambda *a, **kw: container.cli(engine, *a, **kw)
        if "router" in found and not container.reached(cli, found["router"], [str(ROUTER_PORT)]):
            found = {"cause": "setup: the router does not answer"}
        if "router" in found and not available(cli, boxes, network, [port, *sorted({to for _, to in links})]):
            found = {"cause": "service: a service of the run is no longer ready"}
        if "cause" in found:
            _teardown(engine, child)
            torn_down = True
        yield found
    finally:
        if not torn_down:
            _teardown(engine, child)
