"""Extended checks. Only the declared toy selections in a disposable Modal VM."""
import contextlib
import json
import os
import secrets
import signal
import statistics
import sys
import threading
import time
from pathlib import Path
from unittest.mock import patch

from daodan.core import container, egress
from daodan.core.preparation.node import BUN

import isolate
import kiri_compare as bench
from modal_probe import KIRI_CASES
import observe
import resilience
from handoff import DRIVERS, HERE, IMAGE, require
from scanner import listening

TOYS = Path("/repo/tests/fixtures/benchmarks/project-model/explore-fixtures")
PAIRS = 4
SELECTION = os.environ.get("Z1_CASE")
KIND = resilience.TARGETS.get(SELECTION, SELECTION)
FIXTURE = "maps" if KIND == "maps-node" else KIND
OPTIMIZED = ("vite-optimized", "vite-node", "vite-shared")
PROJECTS = ("bun-dev", "vite-react", *OPTIMIZED)
SUPPORT = ("modal_probe.py", "observe.py", "read_kiri.py")
LIMITS = bench.LIMITS
HEALTH = ("--health-interval", "2s", "--health-retries", "48")


def registry(work, report):
    source = str(work / "fixture")
    host = "registry.npmjs.org"
    asked, _ = egress.preflight(source, (host,))
    if asked:
        egress.reply(source, [host], "once")
    require(egress.decide(host, source, egress.load(source), egress.session(source)) == "allow", "npm")
    report["registry"][host] = {"reply": "once" if asked else "already allowed"}


def build(engine, work, tag, report):
    root = TOYS / ("vite-react" if KIND in OPTIMIZED else KIND)
    inputs = {"/work/" + p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}
    require(inputs and KIND in PROJECTS, "fixed selection")
    original = container.phase

    def prepare(engine, name, **options):
        return original(engine, name, **{**options, "commit": tag})

    # One immutable, run-owned image per toy. No project command runs in the VM itself.
    optimize = ("./node_modules/.bin/vite optimize >/tmp/prepare.log 2>&1 && "
                "test -s node_modules/.vite/deps/_metadata.json || exit 2\n" if KIND in OPTIMIZED else "")
    command = ("npm install --no-fund --no-audit --loglevel=error " +
               (f"bun@{BUN}" if KIND == "bun-dev" else "") +
               " >/tmp/install.log 2>&1 || { tail -12 /tmp/install.log; exit 1; }\n" + optimize +
               "node -p 'process.version' && sha256sum package-lock.json && npm ls --depth=0 --json")
    out = work / "packages"
    started = time.monotonic()
    with patch.object(container, "phase", prepare):
        row = container.run_in_container(work / "fixture", ["sh", "-ec", command], inputs=inputs, image=IMAGE,
                                         out_dir=out, engine=engine, keep_engine=True, memory_exact=True,
                                         timeout=180, **LIMITS)
    report["build_seconds"] = round(time.monotonic() - started, 2)
    report["build_exit"] = row["exit_code"]
    text = (out / "execute.log").read_text()
    if row["exit_code"] != 0:
        report["npm_error"] = next((s for s in ("EAI_AGAIN", "ECONNRESET", "ETARGET", "E403", "E404", "EACCES",
                                                 "ENOTFOUND", "CERT", "ETIMEDOUT") if s in text), "other")
        raise RuntimeError("installation")
    version, lock, versions = text.split("\n", 2)
    report["node"] = version
    report["lock"] = lock.split()[0]
    report["versions"] = {key: value["version"] for key, value in json.loads(versions)["dependencies"].items()}
    service = ("exec ./node_modules/.bin/bun server.js" if KIND == "bun-dev" else
               "exec node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 3000 --strictPort")
    return {"name": "pages", "host": "localhost", "image": tag, "local_image": True, "proxied": True,
            "command": ["sh", "-ec", "cd /work && " + service]}


def memory():
    fields = {k.rstrip(":"): int(value) for k, value, *_ in
              (line.split() for line in Path("/proc/meminfo").read_text().splitlines())}
    return fields["MemTotal"] - fields["MemAvailable"]


def sample(engine, scanner, stop, data):
    while not stop.is_set():
        data["vm_kib"] = max(memory(), data.get("vm_kib", 0))
        if scanner:
            row = container.cli(engine, "exec", scanner[0], "du", "-sk", "/tmp", timeout=10)
            if row.returncode == 0:
                data["tmp_kib"] = max(int(row.stdout.split()[0]), data.get("tmp_kib", 0))
        stop.wait(0.5)


def read(engine, work, out, network, key, mode, mounts=()):
    row = container.phase(engine, "reader", image=container.PROXY_IMAGE, network=network, flags=container.RESTORE,
                          volumes=mounts,
                          command=["python3", "-B", "observe.py", "maps" if FIXTURE == "script-cache" else FIXTURE, mode],
                          env={"FIXTURE_KEY": key},
                          copy=work / "observer.tar", limits=LIMITS, outputs=[], out_dir=out, timeout=100)
    require(row["exit_code"] == (91 if mode in ("drain", "pending") else 0), "reader")
    return json.loads(Path(row["log"]).read_text())


def run(engine, work, service, mode, data, index, *, approved=None):
    out = work / str(index)
    env = bench.scanner_env()
    original = container.phase
    services = ([service] if approved is None else
                resilience.fixtures(service, data["port"], mode, SUPPORT))
    held, scanner = [], []
    started = time.monotonic()
    stop = threading.Event()
    poll = threading.Thread(target=sample, args=(engine, scanner, stop, data), daemon=True)

    def execute(engine, name, **options):
        if name != "execute":
            return original(engine, name, **options)
        held.append(container.HELD.get())
        if approved is not None:
            return resilience.execute(
                engine, options, original, mode, data, services, said.services, service["image"],
                approved, env, HEALTH, scanner, lambda zap: read(engine, work, out, zap, env["FIXTURE_KEY"], mode))
        network = options["network"]
        cli = lambda *a, **kw: container.cli(engine, *a, **kw)
        for _ in range(15):
            if container.reached(cli, network, ["3000", "3001"] if KIND == "redirects" else ["3000"]):
                break
            time.sleep(0.3)
        else:
            raise RuntimeError("toy readiness")
        if mode == "archive":
            volume = "daodan-state-" + secrets.token_hex(6)
            container.hold("names", volume)
            container.checked(cli("volume", "create", volume), "archive volume")
            options["volumes"] = [volume + ":/recordings"]
        elif mode != "direct":
            start = isolate.zap.start

            def cancel(engine, image, *args, **kwargs):
                result = start(engine, image, *args, **kwargs)
                if mode == "startup" and image == bench.BARE:
                    data["started"] = True
                    raise InterruptedError("fixture cancellation")
                return result

            with patch.object(isolate.zap, "start", cancel):
                options["network"], network = isolate.separate(
                    engine, options, bench.BARE, bench.START, env, LIMITS, health=HEALTH,
                    local=3001 if mode == "local" else None)
            scanner.append(network.removeprefix("container:"))
            require(not listening(8090) and not listening(8091), "forwarded port")

        def cut(phase, chunk):
            if chunk and b"VISIT_READY" in chunk and not data.get("route_stopped"):
                router = options["network"].removeprefix("container:")
                require(router in held[0][1]["containers"], "owned router")
                data["route_stopped"] = cli("kill", router, timeout=10).returncode == 0

        during = KIND in observe.WORKER_TRIALS and mode == "node"
        ack = HERE / "tunnels-checked"

        def verify_ports(phase, chunk):
            if not chunk or b"PILOT_ACTIVE" not in chunk or "bindings" in data or ack.exists():
                return
            print("PILOT_ACTIVE", file=sys.__stdout__, flush=True)
            boxes = held[0][1]["containers"]
            data["bindings"] = False
            for box in boxes:
                row = cli("inspect", "--format", "{{json .HostConfig.PortBindings}}", box, timeout=5)
                if row.returncode or row.stdout.strip() not in (b"{}", b"null"):
                    return
            data.update(bindings=bool(boxes), inspected=len(boxes))

        with container.phase_reporting(verify_ports if during else cut if mode == "visit" else None):
            row = original(engine, name, **options)
        if during:
            data["external_check"] = ack.is_file()
            require(data["external_check"] and data.get("bindings"), "port publication")
        if row.get("exit_code") == 0 and (mode != "direct" or KIND not in PROJECTS):
            mounts = []
            if mode == "archive":
                data["server"] = read(engine, work, out, network, env["FIXTURE_KEY"], "direct")
                mounts = [volume + ":/recordings:ro"]
                network = isolate.start(engine, bench.BARE, bench.START, "none", mounts, env, LIMITS, HEALTH)
                scanner.append(network.removeprefix("container:"))
                isolate.wait_ready(engine, network)
            data["reader"] = read(engine, work, out, network, env["FIXTURE_KEY"], mode, mounts)
        scanner.clear()
        return row

    inputs = {"/work/" + f: DRIVERS / f for f in ("explore.cjs", "app.cjs", "login_wall.cjs")}
    inputs.update({"/work/" + f: HERE / f for f in (*SUPPORT, "exercise.cjs", "compare.cjs")})
    inputs.update({"/work/core.tgz": Path("/opt/core.tgz"), "/work/chrome.tar": work / "chrome.tar"})
    poll.start()
    try:
        with container.beside(services, {}) as said, patch.object(container, "phase", execute):
            row = container.run_in_container(
                work / "fixture", ["sh", "-ec", 'tar xf chrome.tar && tar xzf core.tgz && exec node exercise.cjs "$@"',
                                   "pilot", FIXTURE, mode], engine=engine, keep_engine=True, image=IMAGE, inputs=inputs,
                env={"PLAYWRIGHT_BROWSERS_PATH": "/work", "DAODAN_PLAYWRIGHT": "/work/package"},
                out_dir=out, memory_exact=True, timeout=140, **LIMITS)
    finally:
        stop.set()
        poll.join(12)
        data["seconds"] = round(time.monotonic() - started, 3)
        data["cleanup"] = (len(held) == 1 and not held[0][0].exists() and
                           not listening(8090) and not listening(8091))
    data["exit"] = row["exit_code"]
    data["refused"] = sorted({str(r["port"]) for r in row.get("refused", []) if r["host"] == "other.test"})
    log = out / "execute.log"
    if log.exists() and log.stat().st_size:
        data["browser"] = json.loads(log.read_text().splitlines()[-1])
    if approved is not None and "reader" in data and resilience.completed(data["browser"], data["reader"]):
        data.update(status="complete", cause=None)
    if KIND in ("redirects", *observe.WORKER_TRIALS) and mode != "direct" and data["exit"] == 0:
        data["namespaces"] = bench.namespaces(data["reader"], data["browser"])
        volumes = held[0][1]["names"]
        data["volumes_removed"] = len(volumes) == 3 and all(
            container.cli(engine, "volume", "inspect", v).returncode != 0 for v in volumes)
    for file in out.rglob("*"):
        if file.is_file():
            contents = file.read_bytes()
            require(env["FIXTURE_KEY"].encode() not in contents and b"TOY-PRIVATE-REPLY" not in contents
                    and file.suffix != ".har", "disclosure")
    if mode == "startup":
        require(data["cleanup"] and data.get("started") and row["state"] == "failed"
                and data["exit"] is None and not log.exists(), "cancelled startup")
    else:
        require(data["cleanup"] and row["state"] == "done" and data["exit"] == 0, "execution")


def recover(engine):
    # Exercise the product's sweep after losing the owner. Never remove by listing resources.
    peer_id, lost_id = secrets.token_hex(6), secrets.token_hex(6)
    peer, lost = (container.running(engine, name) for name in (peer_id, lost_id))
    live, abandoned = ("daodan-state-" + token for token in (peer_id, lost_id))
    box, net = "daodan-" + lost_id, "daodan-net-" + lost_id
    mark = container.HELD.set(peer)

    def volume(name):
        container.hold("names", name)
        container.checked(container.cli(engine, "volume", "create", name), "fixture volume")

    def exists(*args):
        return container.cli(engine, *args).returncode == 0

    try:
        volume(live)
        pid = os.fork()
        if not pid:
            try:
                # The receipt must name the process that actually owns the resources.
                container.HELD.set(container.running(engine, lost_id))
                volume(abandoned)
                container.internal_network(engine, net)
                container.hold("containers", box)
                container.checked(container.cli(engine, "create", "--name", box, *container.UNPRIVILEGED,
                                  "--network", net, "-v", abandoned + ":/tmp", container.PROXY_IMAGE,
                                  "sleep", "180"), "create peer")
                container.checked(container.cli(engine, "start", box), "start peer")
                os.kill(os.getpid(), signal.SIGKILL)
            finally:
                os._exit(2)
        require(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]) == -signal.SIGKILL, "fixture signal")
        resources = [("inspect", box), ("network", "inspect", net), ("volume", "inspect", abandoned)]
        require(json.loads(lost[0].read_bytes())["pid"] == pid and all(exists(*args) for args in resources),
                "positive recovery controls")
        container.sweep(engine)
        require(not lost[0].exists() and not any(exists(*args) for args in resources), "sweep")
        require(peer[0].exists() and exists("volume", "inspect", live), "peer")
    finally:
        container.HELD.reset(mark)
        container.clean_run(engine, peer)
        container.sweep(engine)
    return not peer[0].exists() and not exists("volume", "inspect", live)


def paired(direct, isolated, *, auxiliary=False):
    a, b = direct["browser"], isolated["browser"]
    reader = isolated["reader"]
    if auxiliary:
        reads = a["reads"] == a["extra"] == b["reads"] == b["extra"] > 0
        reads &= a["combined"] == b["combined"] and a["mapped"] == b["mapped"] > 0
    else:
        reads = a["reads"] == b["reads"] == b["reused"]
    return {"controls": a["pressed"] == b["pressed"] == 2 and a["failed"] == b["failed"] == 0,
            "functions": a["fingerprint"] == b["fingerprint"], "gaps": a["gaps"] == b["gaps"],
            "script_reads": reads and a["missed"] == b["missed"] == 0,
            "contexts": a["visits"] == a["closed"] == b["visits"] == b["closed"] > 0,
            "routes": a["routes"] == b["routes"], "exact_urls": a["history"] == b["history"],
            "history": reader.get("passed") is True and reader.get("history") == b["combined" if auxiliary else "history"]
                       and b["messages"] > 0 and a["foreign"] == b["foreign"] == 0,
            "resources": max(direct["vm_kib"], isolated["vm_kib"]) <= 4096 * 1024
                         and 0 < isolated.get("tmp_kib", 0) <= 512 * 1024}


def routing_checks(direct, test, *, local=False):
    a, b = direct["browser"], test["browser"]
    reader = test["reader"]
    server = test.get("server", reader)
    checks = {"same_origin": all(c["redirect"] == 200 and c["responses"] == [200] * 5 and
                               c["concurrent"] == [200, 200] for c in (a, b)),
            "cache": direct["reader"].get("cache") == server.get("cache") == a.get("hits") == b.get("hits") == 1,
            "chromium": all(c.get("workers") == 0 and c.get("history") == observe.fingerprint(observe.EXPECTED)
                            for c in (a, b)),
            "denied": all(row["refused"] == ["443", "80"] and row["browser"]["denied"] == 403
                          and row["browser"]["tls"] is True for row in (direct, test)),
            "approved": a["permitted"] == b["permitted"] == 200,
            "scope": reader.get("passed") is True and reader.get("matching") is True and
                     direct["reader"]["exact"] and server.get("exact") is True,
            "local_parity": (a["alias"], a["port"]) == (b["alias"], b["port"]) == (200, 200)}
    if local:
        checks["scope"] &= reader.get("others") == 2 and reader.get("destinations") is True
    elif "server" in test:
        checks["capture"] = reader.get("recorded_exact") is True and reader.get("imported") == 7
        checks["local_parity"] &= server.get("others") == direct["reader"].get("others") == 2
    else:
        checks["scope"] &= reader.get("others") == 0
    return checks


def isolated(row):
    return (row.get("namespaces") == 3 and row.get("volumes_removed") is True and
            row["browser"].get("control") == {"open": [8091], "private": True, "loopback_only": True} and
            row["reader"].get("app_control") == {"open": [3000, 3001], "private": True} and
            row["reader"].get("open") == [3000, 8090] and row["reader"].get("loopback_only") is True and
            row["reader"].get("key_required") is True)


def redirect_checks(direct, previous, local):
    baseline = routing_checks(direct, previous)
    checks = routing_checks(direct, local, local=True)
    checks["control"] = (baseline.pop("local_parity") is False and all(baseline.values()) and
                         previous["browser"]["alias"] == previous["browser"]["port"] == 403 and
                         previous["browser"].get("destinations") == [False, False])
    checks["destinations"] = (direct["reader"].get("destinations") is True and
                              direct["browser"].get("destinations") == local["browser"].get("destinations")
                              == [True, True])
    checks["isolation"] = all(isolated(row) for row in (previous, local))
    checks["undeclared"] = previous["browser"].get("undeclared") == local["browser"].get("undeclared") == 403
    return checks


def map_checks(direct, test):
    a, b = direct["browser"], test["browser"]
    reader = test["reader"]
    return {"controls": a["pressed"] == b["pressed"] == 2 and a["failed"] == b["failed"] == 0,
            "functions": a["fingerprint"] == b["fingerprint"] and a["mapped"] == b["mapped"] > 0,
            "visits": a["visits"] == a["closed"] == b["visits"] == b["closed"] > 0,
            "gaps": a["gaps"] == b["gaps"] == [] and a["missed"] == b["missed"] == 0,
            "browser": a["history"] == b["history"] and a["foreign"] == b["foreign"] == 0,
            "requests": a["combined"] == direct["reader"].get("server") == b["combined"] == reader.get("server")
                        and reader.get("maps", 0) == direct["reader"].get("maps", 0) > 0,
            "scanner": reader.get("passed") is True and reader.get("history") == b["combined"]}


def script_checks(direct):
    rows = direct["browser"]
    server = direct["reader"]
    maps = sum(row["maps"] for row in rows.values())
    scripts = sum(row["scripts"] for row in rows.values())
    return {"server": server.get("passed") is True and server.get("maps") == maps
                      and server.get("served") == maps + scripts,
            **{key: rows[key] == {"scripts": 1, "maps": 1, "valid": True}
               for key in ("serial", "overlap", "shared")}}


def worker_checks(direct, test):
    a, b = direct["browser"], test["browser"]
    expected = observe.fingerprint(observe.WORKER)
    return {"browser": all(v.get("local") and v.get("forwarded") and v.get("workers") == 2 for v in (a, b)),
            "context": a.get("history") == b.get("history") == expected,
            "server": direct["reader"].get("server") == test["reader"].get("server") == expected,
            "scanner": test["reader"].get("passed") is True and test["reader"].get("history") == expected}


def pairs(engine, work, report, service):
    rows = report["pairs"] = []
    for number in range(PAIRS):
        pair = {}
        rows.append(pair)
        for mode in (("isolated", "direct") if number % 2 else ("direct", "isolated")):
            pair[mode] = {}
            run(engine, work, service, mode, pair[mode], f"{number}-{mode}")
        pair["checks"] = paired(pair["direct"], pair["isolated"], auxiliary=KIND in ("vite-node", "vite-shared"))
        pair["extra"] = round(pair["isolated"]["seconds"] - pair["direct"]["seconds"], 3)
    if len(rows) == 4:
        first, second = [pair["direct"]["browser"] for pair in rows[:2]]
        report["direct_repeat"] = {key: first[key] == second[key] for key in
                                   ("history", "routes", "reads", "fingerprint", "gaps")}
        if KIND in ("vite-react", "vite-optimized"):
            control = report["without_reuse"] = {}
            run(engine, work, service, "without-reuse", control, "without-reuse")
        report["cold"] = round(rows[0]["extra"] + sum(report["registry"][h]["seconds"]
                                                     for h in ("ghcr.io", "docker.io")), 3)
        report["warm_median"] = statistics.median([p["extra"] for p in rows[1:]])
        report["passed"] = (all(all(p["checks"].values()) for p in rows)
                            and report["cold"] <= 180 and report["warm_median"] <= 30)


def exercise(engine, work, report):
    container.copy_perimeter(work / "reader", work / "observer.tar",
                             {"/work/" + name: HERE / name for name in SUPPORT}, readable=True)
    registry(work, report)
    if KIND in PROJECTS:
        token = secrets.token_hex(6)
        outer = container.running(engine, token)
        mark = container.HELD.set(outer)
        try:
            tag = "daodan-prepared-" + token
            container.hold("images", tag)
            service = build(engine, work, tag, report)
            if SELECTION in resilience.TARGETS:
                cases = resilience.PRESSURE if SELECTION == "pressure-vite" else resilience.CASES
                ports = secrets.SystemRandom().sample(range(4100, 4900), len(cases))
                for mode, port in zip(cases, ports):
                    data = report[mode] = {"port": port}
                    run(engine, work, service, mode, data, mode, approved=ports[0] if mode == "stale" else port)
                report["checks"] = resilience.checks(report, cases)
                if "reader" in report["healthy"]:
                    report["checks"].update(paired(report["direct"], report["healthy"], auxiliary=KIND == "vite-shared"))
                report["passed"] = all(report["checks"].values())
            else:
                pairs(engine, work, report, service)
        finally:
            container.HELD.reset(mark)
            container.clean_run(engine, outer)
            report["image_removed"] = not outer[0].exists()
            require(report["image_removed"], "image cleanup")
    else:
        service = {"name": "pages", "host": "localhost", "image": container.PROXY_IMAGE,
                   "files": [[f, "/" + f] for f in SUPPORT], "command": ["python3", "-B", "/observe.py", "serve"]}
        modes = {"interrupt": ("startup", "visit", "drain"), "routing": ("direct", "isolated"),
                 "redirects": ("direct", "isolated", "local"),
                 "pending": ("pending",), "archive": ("direct", "archive"),
                 "worker": ("direct", "isolated"), "maps-node": ("direct", "node"), "script-cache": ("direct",),
                 **{case: ("direct", "node") for case in ("mixed", *observe.WORKER_TRIALS)},
                 "maps": ("direct", "isolated", "client")}[KIND]
        for mode in modes:
            data = report[mode] = {}
            try:
                run(engine, work, service, mode, data, mode)
                data["completed"] = True
            except Exception as error:
                bench.failure(data, error)
        if KIND in ("routing", "archive") and all(report[m].get("completed") for m in modes):
            report["checks"] = routing_checks(report["direct"], report[modes[1]])
            report["passed"] = all(report["checks"].values())
        if KIND == "redirects" and all(report[m].get("completed") for m in modes):
            report["checks"] = redirect_checks(report["direct"], report["isolated"], report["local"])
            report["passed"] = all(report["checks"].values())
        if KIND == "pending" and report["pending"].get("completed"):
            result = report["pending"]
            report["passed"] = (result["browser"].get("received") == 24 and result["reader"].get("exact")
                                and result["reader"].get("left", 0) > 0)
        if KIND == "script-cache" and report["direct"].get("completed"):
            report["checks"] = script_checks(report["direct"])
            report["passed"] = all(report["checks"].values())
        if KIND == "worker" and all(report[m].get("completed") for m in modes):
            report["checks"] = worker_checks(report["direct"], report["isolated"])
            report["passed"] = all(report["checks"].values())
        if FIXTURE in ("maps", "mixed", *observe.WORKER_TRIALS) and all(report[m].get("completed") for m in modes):
            report["checks"] = {m: map_checks(report["direct"], report[m]) for m in modes[1:]}
            if KIND in ("mixed", *observe.WORKER_TRIALS):
                test = report["node"]
                reader = test["reader"]
                updates = int(KIND == "mixed-root")
                if KIND in observe.WORKER_TRIALS:
                    report["checks"]["node"].update(
                        isolation=isolated(test) and test.get("bindings") and test.get("external_check"),
                        transactions=all(row["workerLoads"] == 1 + updates and row["eventParity"]
                                         and row["removed"] and row["contextMessages"] == 10
                                         for row in (report[m]["browser"] for m in modes)))
                report["checks"]["node"].update(
                    combined=all(row["hits"] == 1 and row["workers"] == row["extra"] == row["mapped"] == 2
                                 and row["replies"] and row["messages"] == 10 + updates and row["visits"] == 3
                                 for row in (report[m]["browser"] for m in modes)),
                    resources=max(report[m]["vm_kib"] for m in modes) <= 4096 * 1024
                              and 0 < test.get("tmp_kib", 0) <= 512 * 1024,
                    evidence=reader.get("messages") == reader.get("served") == 12 + updates
                             and reader.get("queue_state") == "drained"
                             and len(reader["report"]["alerts"]) == sum(reader["by_rule"].values()) > 0)
            report["passed"] = all(all(row.values()) for row in report["checks"].values())
            if KIND in ("mixed", *observe.WORKER_TRIALS) and "report" in report["node"]["reader"]:
                report["node"]["reader"]["report"]["coverage"] = "complete" if report["passed"] else resilience.PARTIAL
        if KIND == "interrupt":
            report["recovery"] = recover(engine)
            visit = report["visit"]
            report["passed"] = bool(all(report[m].get("completed") for m in modes) and report["recovery"]
                                     and visit.get("route_stopped") and visit["browser"].get("stopped")
                                     and visit["reader"].get("before_cut") and report["drain"]["reader"].get("drain_wait"))


def main():
    if not __debug__ or os.environ.get("Z1_RUNTIME") != "vm" or HERE != Path("/opt/probe") or SELECTION not in KIRI_CASES:
        raise SystemExit("Z1 requires the isolated benchmark VM and a fixed fixture")
    data = {"case": SELECTION, "passed": False}
    try:
        with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet):
            bench.measure(data, exercise)
    except Exception as error:
        bench.failure(data, error)
    print(json.dumps(data), flush=True)


if __name__ == "__main__":
    main()
