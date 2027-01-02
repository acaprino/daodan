"""ZAP's private route (`daodan.core.dynamic.zap`) on a fake engine: what reaches a configuration, what a setup
failure leaves, and what teardown proves. The layout on the real Kiri is measured by `benchmarks/zap-proxy`."""
import io
import json
import tarfile
from subprocess import CompletedProcess

import pytest

from daodan.core import container
from daodan.core.dynamic import zap
from daodan.core.dynamic.passive_route import admitted

ENGINE = container.Engine(f"daodan-kiri@{zap.MEASURED}+pasta@2025_01_01", ("kiri",))
EGRESS = "http://10.89.0.2:3128"
ORIGIN = ["127.0.0.1:3000", "localhost:3000", "web:3000"]
LINKS = [["api:4100", 4100], ["localhost:4100", 4100]]


class Fake:
    """A Docker-like engine in memory: containers and volumes by name, with the faults a test asks for."""

    def __init__(self, fail=(), bound=False, keep=False):
        self.boxes, self.volumes, self.calls, self.copied = {}, set(), [], {}
        self.fail, self.bound, self.keep = set(fail), bound, keep

    def __call__(self, engine, *args, stdin=None, timeout=None, **kwargs):
        self.calls.append(args)
        done = lambda code=0, out=b"": CompletedProcess(args, code, stdout=out, stderr=b"refused")
        verb = args[0]
        if verb in self.fail:
            return done(1)
        if verb == "create":
            name = args[args.index("--name") + 1]
            mounts = [args[i + 1] for i, word in enumerate(args) if word == "-v"]
            self.boxes[name] = [{"Destination": m.split(":")[1], "RW": not m.endswith(":ro")} for m in mounts]
            return done()
        if verb == "cp":
            stdin.fileno()  # the engine's command line takes a file of the system, never a buffer
            self.copied[args[2].split(":")[0]] = tarfile.open(fileobj=io.BytesIO(stdin.read()))
            return done()
        if verb == "volume":
            name = args[2]
            if args[1] == "create":
                self.volumes.add(name)
            elif args[1] == "rm" and not self.keep:
                self.volumes.discard(name)
            return done(0 if args[1] != "inspect" or name in self.volumes else 1)
        if verb == "rm":
            if not self.keep:
                self.boxes.pop(args[-1], None)
            return done()
        if verb == "inspect":
            name = args[-1]
            if name == "daodan-app-run-0":  # the run's own app, which the route only checks
                return done(out=b"running")
            if name not in self.boxes:
                return done(1)
            form = args[2] if len(args) > 2 else ""
            if "Mounts" in form:
                return done(out=json.dumps(self.boxes[name]).encode())
            if "PortBindings" in form:
                return done(out=b'{"3000/tcp":[{"HostPort":"3000"}]}' if self.bound else b"{}")
            return done(out=b"running healthy")
        return done()


@pytest.fixture
def fake(monkeypatch, tmp_path):
    def build(**faults):
        engine = Fake(**faults)
        monkeypatch.setattr(container, "cli", engine)
        monkeypatch.setattr(container, "volume_registry", lambda: tmp_path)
        monkeypatch.setattr(container, "phase", lambda *a, **kw: {"exit_code": 0})
        monkeypatch.setattr(container, "reached", lambda run, network, ports: True)
        return engine
    return build


def enter(tmp_path, **changes):
    options = {"network": "container:daodan-pod-run", "boxes": ["daodan-app-run-0"], "port": 3000,
               "origin": ORIGIN, "links": LINKS, "egress": EGRESS, "out_dir": tmp_path, **changes}
    return zap.route(ENGINE, **options)


@pytest.mark.parametrize("alias", ["$(id)", "`id`", "web\nbind :80", "a{b}", "a#b", "a b", "a%[src]", 'a"b'])
def test_no_name_a_shell_or_haproxy_reads_reaches_a_configuration(fake, tmp_path, alias):
    service = {"name": "daodan-app-0", "host": "localhost", "aliases": [alias]}
    found = admitted("daodan-app-0", [service], [{"name": "daodan-app-0", "outcome": "ready", "ports": ["3000"]}])
    assert all(alias not in item for item in found["authorities"])
    with pytest.raises(ValueError):
        zap.configs(3000, [f"{alias}:3000"], [], "10.89.0.2:3128")
    engine = fake()
    with enter(tmp_path, origin=[f"{alias}:3000"]) as route:
        assert route == {"cause": "route: not a checked authority"}
    assert not engine.boxes and not engine.volumes


def test_the_origin_needs_url_and_host_and_connect_never_reaches_zap():
    router = zap.configs(3000, ORIGIN, LINKS, "10.89.0.2:3128")["router"]
    rules = [line.split() for line in router.splitlines() if line.strip().startswith("use_backend")]
    assert [rule[1] for rule in rules] == ["app"] * 3 + ["pages4100"] * 2
    for rule, authority in zip(rules, [*ORIGIN, *(link[0] for link in LINKS)]):
        line = " ".join(rule)
        assert "!{ method CONNECT }" in line and f"{{ url_beg http://{authority}/ }}" in line
        assert f"{{ hdr(host) -i {authority} }}" in line
    assert "default_backend normal" in router and "server gate /to-gate/socket" in router


def test_a_served_app_s_marks_reach_it_by_a_tcp_listener_apart_from_the_browser_s_frontend():
    plain = zap.configs(3000, ORIGIN, LINKS, "10.89.0.2:3128")
    assert "marks" not in plain["edge"] and "marks" not in plain["router"]
    found = zap.configs(3000, ORIGIN, LINKS, "10.89.0.2:3128", marks=40001)
    edge, router = found["edge"].split("listen marks\n")[1], found["router"].split("listen marks\n")[1]
    assert "bind /to-gate/marks mode 600" in edge and "server marks 127.0.0.1:40001" in edge
    assert "mode tcp" in router and f"bind 127.0.0.1:{zap.MARKS_PORT}" in router and "/to-gate/marks" in router
    frontend = found["router"].split("frontend browser")[1].split("backend app")[0]
    assert "marks" not in frontend  # no rule of the HTTP frontend, which every page request crosses, reaches it
    for marks in (3000, 4100, 0, 70000, "4100\nlisten x"):
        with pytest.raises(ValueError):
            zap.configs(3000, ORIGIN, LINKS, "10.89.0.2:3128", marks=marks)


def test_the_app_port_zaps_port_and_links_are_checked():
    with pytest.raises(ValueError):
        zap.configs(3000, ["localhost:3001"], [], "10.89.0.2:3128")
    with pytest.raises(ValueError):
        zap.configs(3000, ORIGIN, [["localhost:3000", 3000]], "10.89.0.2:3128")
    relay = zap.configs(8090, ["localhost:8090"], [], "10.89.0.2:3128")["relay"]
    assert "bind 127.0.0.1:8090" in relay and "server zap 127.0.0.1:8089" in relay
    assert zap.gate(EGRESS) == "10.89.0.2:3128"
    for proxy in ("https://10.89.0.2:3128", "http://10.89.0.2", "http://u:p@gate:3128", "http://gate:3128/x"):
        with pytest.raises(ValueError):
            zap.gate(proxy)


def test_a_healthy_route_copies_its_files_and_keeps_the_key_off_the_command_line(fake, tmp_path):
    engine = fake()
    with enter(tmp_path) as route:
        assert set(route) == {"router", "scanner", "key"} and len(engine.boxes) == 4 and len(engine.volumes) == 3
        key = route["key"]
        assert not any(key in word for call in engine.calls for word in call)
        scanner = engine.copied[route["scanner"]]
        member = scanner.getmember(zap.KEY.lstrip("/"))
        assert member.mode == 0o444 and scanner.extractfile(member).read() == f"api.key={key}\n".encode()
        configs = [tar for name, tar in engine.copied.items() if name != route["scanner"]]
        assert len(configs) == 3 and all(tar.getnames() == ["daodan", "daodan/haproxy.cfg"] for tar in configs)
        create = next(call for call in engine.calls if call[0] == "create" and zap.SCANNER in call)
        assert "--add-host=web:127.0.0.1" in create and create[create.index("--network") + 1] == "none"
    assert not engine.boxes and not engine.volumes and not list(tmp_path.glob("*.json"))


@pytest.mark.parametrize("fault", [{"fail": {"start"}}, {"bound": True}])
def test_a_failed_setup_is_torn_down_before_the_caller_falls_back(fake, tmp_path, fault):
    engine = fake(**fault)
    with enter(tmp_path) as route:
        assert route == {"cause": "setup: RuntimeError"}
        assert not engine.boxes and not engine.volumes and not list(tmp_path.glob("*.json"))


def test_a_service_lost_before_the_visit_gives_no_route(fake, tmp_path, monkeypatch):
    engine = fake()
    monkeypatch.setattr(container, "reached", lambda run, network, ports: network != "container:daodan-pod-run")
    with enter(tmp_path) as route:
        assert route == {"cause": "service: a service of the run is no longer ready"}
        assert not engine.boxes


def test_a_leftover_raises_and_keeps_the_receipt(fake, tmp_path):
    fake(keep=True)
    with pytest.raises(zap.Leftover):
        with enter(tmp_path):
            pass
    assert list(tmp_path.glob("*.json"))


def test_memory_kills_and_where_the_layout_was_measured(monkeypatch):
    rows = {b"low 0\nhigh 0\nmax 2\noom 1\noom_kill 1\n": 1, b"oom_kill 0\n": 0, b"": None}
    for out, expected in rows.items():
        monkeypatch.setattr(container, "cli", lambda *a, **kw: CompletedProcess(a, 0, stdout=out))
        assert zap.killed(ENGINE, "box") == expected
    for out, code, expected in ((b"734003200\n", 0, 734003200), (b"", 1, None), (b"max\n", 0, None)):
        monkeypatch.setattr(container, "cli", lambda *a, **kw: CompletedProcess(a, code, stdout=out))
        assert zap.peak(ENGINE, "box") == expected  # a kernel before 5.19 has no `memory.peak`: no number
    monkeypatch.setattr(zap.sys, "platform", "linux")
    monkeypatch.setattr(container, "KIRI_VERSION", "9.9.9")
    assert not zap.runnable() and not zap.supported(ENGINE)  # the plan does not ask for a scan that cannot run
    monkeypatch.setattr(container, "KIRI_VERSION", zap.MEASURED)
    assert zap.runnable() and zap.supported(ENGINE)
    assert not zap.supported(container.Engine("docker", ("docker",)))
    for version in ("0.3.1", "0.3.20", "0.4.0"):
        assert not zap.supported(container.Engine(f"daodan-kiri@{version}+pasta@x", ("kiri",)))
    env = zap.scanner_env({"cpus": 2, "memory": 2**30}, 3000)
    assert env["ZAP_PORT"] == "8090" and "-XX:ActiveProcessorCount=2" in env["JAVA_TOOL_OPTIONS"]
