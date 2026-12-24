"""Kiri-only transport for the fixed benchmarks: the engine's layout (`daodan.core.dynamic.zap`) with the toy links."""
from daodan.core import container
from daodan.core.dynamic import zap

from handoff import require

ROUTER = zap.ROUTER
SOCKETS = zap.SOCKETS
check_mounts = zap.check_mounts
wait_ready = zap.wait_ready
# The tunnel door of the run's gateway, as `container.run` gives it to its hook (`run["egress"]`): no container is
# told of a proxy any more, so ZAP's upstream is named here as `passive_run` names it to `zap.route`.
EGRESS = f"http://proxy:{container.PROXY_PORT}"
# The Z0 comparison's shared-namespace arm (`kiri_compare`, mode `proxy`): a pod service whose HAProxy goes out by
# that door. No value of a run or a project enters it; the isolated path writes its files (`zap.configs`).
ROUTE = """
umask 077
cat >/tmp/haproxy.cfg <<EOF
""" + zap.HEADER + """    mode http
frontend browser
    bind 127.0.0.1:8091
    use_backend app if !{ method CONNECT } { url_beg http://localhost:3000/ } { hdr(host) -i localhost:3000 }
    default_backend normal
backend app
    server zap 127.0.0.1:8090
backend normal
    server gate """ + zap.gate(EGRESS) + """
EOF
exec haproxy -db -f /tmp/haproxy.cfg
"""


def local_links(port):
    # The toy fixtures' only links: the origin's numeric alias and one fixture port.
    if port is None:
        return ()
    require(type(port) is int and (port == 3001 or 4100 <= port < 4900), "toy port")
    return (("127.0.0.1:3000", 3000), (f"localhost:{port}", port))


def configs(local, proxy):
    return zap.configs(3000, ["localhost:3000"], local_links(local), zap.gate(proxy))


def start(engine, image, script, network, mounts, env, limits, health=()):
    return zap.start(engine, image, ["-ec", script], network, mounts, limits, env=env, health=health)


def separate(engine, options, image, script, env, limits, health=(), *, local=None, services=None):
    if services is None:
        pages, = [name for name in container.HELD.get()[1]["containers"] if name.startswith("daodan-svc-")]
        services = (pages,)
    for name in services:
        check_mounts(engine, name, {})
    require(not options["volumes"], "browser mounts")
    scanner = {"image": image, "command": ["-ec", script], "env": env, "health": health}
    return zap.layout(engine, options["network"], configs(local, EGRESS), scanner, limits,
                      options["out_dir"], wait=lambda *args: wait_ready(*args))
