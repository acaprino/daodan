"""Kiri-only transport for the fixed benchmarks. HAProxy owns the Unix sockets."""
import json
import secrets
import time

from daodan.core import container

from handoff import require

ROUTER = "docker.io/library/haproxy@sha256:eafff59d618230cbbfac285637a1d4e8320b44f36d5fafde41926e86b2bb126e"
SOCKETS = ("/to-app", "/to-zap", "/to-gate")
HEADER = """
umask 077
cat >/tmp/haproxy.cfg <<EOF
global
    nbthread 1
defaults
    timeout connect 5s
    timeout client 30s
    timeout server 30s
"""
END = """
EOF
exec haproxy -db -f /tmp/haproxy.cfg
"""


def local_links(port):
    # Never substitute a URL, service name or Location header into the shell or HAProxy.
    if port is None:
        return ()
    require(type(port) is int and (port == 3001 or 4100 <= port < 4900), "toy port")
    return (("127.0.0.1:3000", 3000), (f"localhost:{port}", port))


def router_config(local=None):
    rules, services = "", ""
    for authority, port in local_links(local):
        rules += f"""
    use_backend pages{port} if !{{ method CONNECT }} {{ url_beg http://{authority}/ }} {{ hdr(host) -i {authority} }}"""
        services += f"""
backend pages{port}
    http-request set-uri %[pathq]
    server pages /to-gate/pages{port}"""
    return HEADER + """
    mode http
frontend browser
    bind 127.0.0.1:8091
    use_backend app if !{ method CONNECT } { url_beg http://localhost:3000/ } { hdr(host) -i localhost:3000 }""" + rules + """
    default_backend normal
backend app
    server zap ${ZAP_DEST:-127.0.0.1:8090}
backend normal
    server gate ${GATE_DEST:-${HTTP_PROXY#http://}}""" + services + END


ROUTE = router_config()


# No TCP listener beside the application. Each socket has a single fixed destination.
def application(local=None):
    services = "".join(f"""
listen pages{port}
    bind /to-gate/pages{port} mode 600
    server pages 127.0.0.1:{port}""" for _, port in local_links(local))
    return HEADER + """
listen application
    bind /to-app/socket mode 600
    server pages 127.0.0.1:3000
listen egress
    bind /to-gate/socket mode 600
    server gate ${HTTP_PROXY#http://}""" + services + END


# ZAP sees its usual HTTP origin on its own loopback. It has no egress socket or route.
SCANNER = HEADER + """
listen application
    bind 127.0.0.1:3000
    server pages /to-app/socket
listen scanner
    bind /to-zap/socket mode 600
    server zap 127.0.0.1:8090
""" + END


def start(engine, image, script, network, mounts, env, limits, health=()):
    name = "daodan-" + secrets.token_hex(6)
    container.hold("containers", name)
    args = [word for key, value in env.items() for word in ("-e", f"{key}={value}")]
    for mount in mounts:
        args.extend(("-v", mount))
    container.checked(container.cli(
        engine, "create", "--name", name, *container.UNPRIVILEGED, "--network", network,
        "--memory", str(limits["memory"]), "--memory-swap", str(limits["memory"]),
        "--cpus", str(limits["cpus"]), "--pids-limit", str(limits["pids"]), *args,
        *health, "--entrypoint", "/bin/sh", image, "-ec", script), "create private service")
    container.checked(container.cli(engine, "start", name), "start private service")
    return "container:" + name


def check_mounts(engine, name, expected):
    row = container.cli(engine, "inspect", "--format", "{{json .Mounts}}", name, timeout=15)
    mounts = json.loads(container.checked(row, "inspect private mounts").stdout)
    actual = sorted((mount["Destination"], mount["RW"]) for mount in mounts or [])
    require(actual == sorted(expected.items()), "private mounts")


def separate(engine, options, image, script, env, limits, health=(), *, local=None, services=None):
    if services is None:
        pages, = [name for name in container.HELD.get()[1]["containers"] if name.startswith("daodan-svc-")]
        services = (pages,)
    for name in services:
        check_mounts(engine, name, {})
    require(not options["volumes"], "browser mounts")
    mounts = []
    for path in SOCKETS:
        volume = "daodan-state-" + secrets.token_hex(6)
        container.hold("names", volume)
        container.checked(container.cli(engine, "volume", "create", volume), "socket volume")
        mounts.append(volume + ":" + path)
    # As in container.own, the only process with CHOWN has no network and runs no project code.
    row = container.phase(engine, "sockets", image=container.PROXY_IMAGE,
                          command=["chown", container.NOBODY, *SOCKETS], network="none", env={},
                          limits=limits, timeout=30, copy=None, outputs=[], out_dir=options["out_dir"],
                          volumes=mounts, flags=container.OWN)
    require(row.get("exit_code") == 0, "socket ownership")
    app, zap, gate = mounts
    edge = start(engine, ROUTER, application(local), options["network"], [app, gate],
                 {"HTTP_PROXY": options["env"]["HTTP_PROXY"]}, limits)
    scanner = start(engine, image, script, "none", [], env, limits, health)
    relay = start(engine, ROUTER, SCANNER, scanner, [app + ":ro", zap], {}, limits)
    router = start(engine, ROUTER, router_config(local), "none", [zap + ":ro", gate + ":ro"],
                   {"ZAP_DEST": "/to-zap/socket", "GATE_DEST": "/to-gate/socket"}, limits)
    check_mounts(engine, edge.removeprefix("container:"), {"/to-app": True, "/to-gate": True})
    check_mounts(engine, scanner.removeprefix("container:"), {})
    check_mounts(engine, relay.removeprefix("container:"), {"/to-app": False, "/to-zap": True})
    check_mounts(engine, router.removeprefix("container:"), {"/to-zap": False, "/to-gate": False})
    wait_ready(engine, scanner)
    return router, scanner


def wait_ready(engine, scanner):
    until = time.monotonic() + 100
    while time.monotonic() < until:
        state = container.cli(engine, "inspect", "--format", container.SERVICE_STATE, scanner.removeprefix("container:"))
        status = container.checked(state, "ZAP health").stdout.split()
        if status == [b"running", b"healthy"]:
            return
        require(status == [b"running", b"starting"], "ZAP service")
        time.sleep(1)
    raise TimeoutError("ZAP readiness")
