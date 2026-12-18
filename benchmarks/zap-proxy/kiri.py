"""Registry preflight and isolation control for proof 0. Run with tests/modal_engine_pytest.py (README)."""
import http.client
import json
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from pathlib import Path

import modal_probe as probe


def fixture():
    """The client inside the pod. No external origin or browser in this control."""
    server = probe.ThreadingHTTPServer(("127.0.0.1", probe.APP_PORT), probe.Pages)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    started = time.monotonic()
    while time.monotonic() - started < probe.READY:
        version = probe.api("core/view/version")
        if version["status"] == 200:
            break
        time.sleep(1)
    else:
        raise RuntimeError(version)
    for path in ("/seed", probe.DECOY, "/error"):
        client = http.client.HTTPConnection("127.0.0.1", probe.ZAP_PORT, timeout=10)
        client.request("GET", probe.APP + path)
        client.getresponse().read()
        client.close()
    deadline = time.monotonic() + probe.SCAN
    while time.monotonic() < deadline:
        time.sleep(1)
        left = int(probe.api("pscan/view/recordsToScan")["json"]["recordsToScan"])
        if not left:
            break
    alerts = probe.api("alert/view/alerts", baseurl=probe.APP)["json"]["alerts"]
    pairs = sorted((urllib.parse.urlsplit(a["url"]).path, a["pluginId"]) for a in alerts)
    print(json.dumps({"version": version["json"]["version"], "queue_left": left,
                      "received": probe.Pages.received, "alerts": pairs}), flush=True)
    time.sleep(8)  # let the VM observe the live service before the run is removed


def measure(project, result):
    from daodan.core import container, egress

    def listening(port):
        state = subprocess.run(["ss", "-Hlnt", "sport", "=", str(port)], capture_output=True, check=True)
        if state.stderr:
            raise RuntimeError(state.stderr.decode())
        return bool(state.stdout)

    def host():
        return {"listening": listening(probe.ZAP_PORT), "fixture": sorted(p.name for p in project.iterdir()),
                "files": sorted(str(p) for root, pattern in ((Path.home(), ".ZAP*"), (Path("/tmp"), "zap*"))
                                for p in root.glob(pattern))}

    def observe(phase, chunk):
        if chunk is None:
            boxes = container.HELD.get()[1]["containers"]
            proxies.extend(name for name in boxes if name.startswith("daodan-proxy-"))
        elif "during" not in result:
            result["during"] = host()
            network = "container:" + proxies[0]

            def opens():
                # Linux counts accepted connections, including those absent from the refusal log.
                done = cli("run", "--rm", *container.UNPRIVILEGED, "--network", network,
                           container.PROXY_IMAGE, "cat", "/proc/net/snmp", timeout=15)
                lines = container.checked(done, "proxy counter").stdout.decode().splitlines()
                keys, values = (line.split() for line in lines if line.startswith("Tcp:"))
                return int(dict(zip(keys, values))["PassiveOpens"])

            result["proxy_opens"] = opens()
            result["control"] = container.reached(cli, network, [str(container.PROXY_PORT)])
            result["after_control"] = opens()

    service = {"name": "zap", "image": "ghcr.io/zaproxy/zaproxy@" + probe.IMAGES["bare"],
               "host": "localhost", "proxied": True, "env": {"ZAP_PORT": str(probe.ZAP_PORT)},
               "command": ["/zap/zap.sh", "-daemon", "-silent", "-host", "127.0.0.1", "-port",
                           str(probe.ZAP_PORT), "-config", "api.key=" + probe.KEY]}
    registry = service["image"].split("/")[0]
    root = str(project)
    output = project.parent / "out"
    proxies = []
    with egress.analysis(root), egress.asking("zap"):
        asked, gaps = egress.preflight(root, (registry,))
        result["asked"] = [row["host"] for row in asked]
        result["gaps"] = [row["kind"] for row in gaps]
        if asked:
            egress.reply(root, [registry], "once")
            result["reply"] = "once"
        result["decision"] = egress.decide(registry, root, egress.load(root), egress.session(root))
        if result["decision"] != "allow":
            raise RuntimeError("registry not approved")
        with container.lease() as engine, container.beside([service], {}), container.phase_reporting(observe):
            def cli(*args, **kwargs):
                return container.cli(engine, *args, **kwargs)

            with socket.create_server(("127.0.0.1", 0)) as control:
                result["listener_control"] = listening(control.getsockname()[1])
            result["before"] = host()
            run = container.run_in_container(project, ["python", "-B", "kiri.py", "fixture"], engine=engine,
                                              image=container.PROXY_IMAGE, keep_engine=True, out_dir=output,
                                              timeout=210, memory=4096 * 2**20, memory_exact=True)
            result["run"] = {k: run[k] for k in ("engine", "exit_code", "state", "cause", "services",
                                                 "refused", "asked", "gaps") if k in run}
            result["after"] = host()
    result["next_decision"] = egress.decide(registry, root, egress.load(root), egress.session(root))
    log = output / "execute.log"
    if run["state"] != "done" or run["exit_code"] != 0:
        raise RuntimeError(log.read_text()[-800:] if log.exists() else result["run"])
    fixture_result = result["fixture"] = json.loads(log.read_text())
    assert result["asked"] == [registry] and result["next_decision"] == "ask"
    assert result["listener_control"] and not result["before"]["listening"]
    assert result["before"] == result["during"] == result["after"]
    assert result["proxy_opens"] == 0 and result["control"] and result["after_control"] == 1
    assert fixture_result["queue_left"] == 0 and fixture_result["version"] == probe.ZAP_VERSION
    assert fixture_result["received"] == ["/seed", probe.DECOY, "/error"]
    for path, rules in probe.SEED.items():
        for rule in rules:
            assert [path, rule] in fixture_result["alerts"] and [probe.DECOY, rule] not in fixture_result["alerts"]


if __name__ == "__main__":
    if sys.argv[1:] == ["fixture"]:
        fixture()
    else:
        destination = Path(__file__).parent / "results/kiri.json"
        destination.parent.mkdir(exist_ok=True)
        data = {}
        with tempfile.TemporaryDirectory() as scratch:
            project = Path(scratch) / "fixture"
            project.mkdir()
            for file in (__file__, probe.__file__):
                shutil.copy(file, project)
            try:
                measure(project, data)
            finally:
                destination.write_text(json.dumps(data, indent=1) + "\n")
                print(destination.read_text())
