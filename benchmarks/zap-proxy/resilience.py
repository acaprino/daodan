"""Recovery controls for two fixed Kiri fixtures. No project input or external target."""
import secrets
import subprocess
from unittest.mock import patch

from daodan.core import container

import isolate
import kiri_compare as bench
from handoff import require
from scanner import listening

TARGETS = {"resilient-bun": "bun-dev", "resilient-vite": "vite-shared", "pressure-vite": "vite-shared"}
NOT_STARTED = "passive_scan_not_started"
PARTIAL = "passive_scan_not_finished"
CASES = {"direct": ("off", None), "stale": (NOT_STARTED, "registration"),
         "failed": (NOT_STARTED, "registration"), "stopped": (NOT_STARTED, "service"),
         "startup-loss": (NOT_STARTED, "startup"),
         "reader-loss": (PARTIAL, "reader"), "healthy": ("complete", None)}
UNAVAILABLE = (RuntimeError, OSError, subprocess.TimeoutExpired)


def fixtures(service, port, mode, support):
    return [{**service, "ports": ["3000"], "wait": "ports", "wait_seconds": 15},
            {"name": "redirect", "host": "localhost", "image": container.PROXY_IMAGE,
             "ports": [str(port)], "wait": "ports", "wait_seconds": 12,
             "files": [[f, "/" + f] for f in support],
             "command": (["python3", "-c", "raise SystemExit(1)"] if mode == "failed" else
                         ["python3", "-B", "/observe.py", "redirect", str(port)])}]


def registered(run, network, services, rows, image, approved):
    entry, held = run
    pod = "daodan-pod-" + entry.stem
    names = [name for name in held["containers"] if name.startswith("daodan-svc-")]
    if (type(approved) is not int or not 4100 <= approved < 4900 or len(services) != 2 or len(rows) != 2
            or pod not in held["containers"] or network != "container:" + pod
            or names != [f"daodan-svc-{entry.stem}-{i}" for i in range(2)]):
        return ()
    for spec, row, (name, tag, port) in zip(services, rows, (("pages", image, 3000),
                                                           ("redirect", container.PROXY_IMAGE, approved))):
        if (spec.get("host") != "localhost" or spec.get("ports") != [str(port)] or spec.get("wait") != "ports"
                or spec.get("name") != name or row.get("name") != name or spec.get("image") != tag
                or row.get("image") != tag or row.get("outcome") != "ready"):
            return ()
    return tuple(names)


def stop_owned(engine, owner, name, data):
    require(name in owner[1]["containers"], "owned fixture")
    container.checked(container.cli(engine, "kill", name, timeout=10), "fixture loss")
    data["killed"] = "redirect" if name.startswith("daodan-svc-") else "zap"


def available(cli, boxes, network, approved):
    # Kiri's ready result precedes ZAP startup. Check the original containers
    # again before trusting their shared loopback listeners.
    try:
        for box in boxes:
            row = cli("inspect", "--format", container.SERVICE_STATE, box, timeout=10)
            if row.returncode or row.stdout.split() not in ([b"running"], [b"running", b"healthy"]):
                return False
        return container.reached(cli, network, ["3000", str(approved)])
    except InterruptedError:
        raise
    except UNAVAILABLE:
        return False


def completed(browser, reader):
    count = browser["messages"] + browser.get("extra", 0)
    return (browser["messages"] > 0 and not browser["failed"] and not browser["missed"]
            and not browser["foreign"] and not browser["gaps"] and browser["local"] is True
            and browser["visits"] == browser["closed"] > 0 and browser["launches"] == 1
            and browser["path"] == "isolated"
            and reader.get("passed") is True and reader.get("empty") is True
            and reader.get("queue_state") == "drained" and reader.get("queue_left") == 0
            and reader.get("messages") == count and reader.get("enabled", 0) > 0
            and reader.get("history") == browser.get("combined", browser["history"]))


PRESSURE = {"direct": CASES["direct"], "limited": (PARTIAL, "queue_timeout"), "healthy": CASES["healthy"]}


def checks(report, cases=CASES):
    baseline = report["direct"]["browser"]
    same = ("history", "messages", "combined", "reads", "extra", "visits", "functions", "mapped", "fingerprint")
    verdict = {"ports": len({report[m]["port"] for m in cases}) == len(cases)}
    for mode, expected in cases.items():
        row = report[mode]
        browser = row["browser"]
        isolated = mode in ("reader-loss", "healthy", "limited")
        allowed = mode not in ("stale", "failed", "stopped")
        killed = {"stopped": "redirect", "startup-loss": "zap", "reader-loss": "zap"}.get(mode)
        verdict[mode] = (
            (row["status"], row.get("cause")) == expected
            and row["services"] == ["ready", "failed" if mode == "failed" else "ready"]
            and row.get("killed") == killed
            and ("setup_error" in row) == (mode == "startup-loss")
            and ("reader_error" in row) == (mode == "reader-loss")
            and ("reader" in row) == (mode in ("healthy", "limited"))
            and (mode != "healthy" or completed(browser, row["reader"]))
            and row["attempts"] == browser["launches"] == 1
            and browser["path"] == ("isolated" if isolated else "direct")
            and browser["local"] is (True if allowed else None)
            and browser["pressed"] == 2 and browser["failed"] == browser["missed"] == browser["foreign"] == 0
            and browser["gaps"] == [] and browser["closed"] == browser["visits"] > 0
            and row["exit"] == 0 and row["cleanup"] and row["private_cleanup"]
            and all(baseline.get(key) == browser.get(key) for key in same))
        if mode == "limited":
            reader = row.get("reader", {})
            verdict["timeout"] = (row.get("nano_cpus") == 50000000 and reader.get("queue_state") == "timeout"
                                  and type(reader.get("queue_left")) is int and reader["queue_left"] > 0
                                  and 60 <= reader.get("queue_seconds", 0) <= 65 and not reader.get("passed"))
    return verdict


def execute(engine, options, original, mode, data, services, rows, image, approved, env, health, scanner, read):
    network = options["network"]
    cli = lambda *a, **kw: container.cli(engine, *a, **kw)
    parent = container.HELD.get()
    boxes = registered(parent, network, services, rows, image, approved)
    data.update(services=[row.get("outcome") for row in rows], attempts=0, private_cleanup=True)
    trial = {**options["env"], "Z1_TRIAL": "1"}

    def visit(route=None):
        data["attempts"] += 1
        require(data["attempts"] == 1, "repeated visit")
        if route or (boxes and data.get("cause") != "service" and available(cli, boxes, network, approved)):
            trial["Z1_PORT"] = str(approved)
        command = [*options["command"][:-1], "isolated" if route else "direct"]
        return original(engine, "execute", **{**options, "env": trial, "command": command,
                                              "network": route or network})

    if mode == "direct":
        data.update(status="off")
        return visit()
    data.update(status=NOT_STARTED, cause="registration")
    if not boxes:
        return visit()

    # Kiri's own receipt scopes rollback to the optional resources. Give the
    # browser back to the parent before entering its one and only execution.
    child = container.running(engine, secrets.token_hex(6))
    wait = isolate.wait_ready

    def startup(engine, zap):
        if mode == "startup-loss":
            stop_owned(engine, child, zap.removeprefix("container:"), data)
        wait(engine, zap)

    data.update(cause="startup", private_cleanup=False)
    route = None
    try:
        mark = container.HELD.set(child)
        try:
            with patch.object(isolate, "wait_ready", startup):
                router, zap = isolate.separate(engine, options, bench.BARE, bench.START, env, bench.LIMITS,
                                               health=health, local=approved, services=boxes)
            require(container.reached(cli, router, ["8091"]), "router")
            route = router
        except InterruptedError:
            raise
        except UNAVAILABLE as error:
            data["setup_error"] = type(error).__name__
        finally:
            container.HELD.reset(mark)
        if route:
            if mode == "stopped":
                stop_owned(engine, parent, boxes[1], data)
            if not available(cli, boxes, network, approved):
                data["cause"] = "service"
                route = None
        if route:
            require(not listening(8090) and not listening(8091), "forwarded port")
            scanner.append(zap.removeprefix("container:"))
            data.update(status=PARTIAL, cause="visit")
            row = visit(route)
            if row.get("exit_code") == 0:
                data.update(cause="reader")
                if mode == "reader-loss":
                    stop_owned(engine, child, scanner[0], data)
                if mode == "limited":
                    require(scanner[0] in child[1]["containers"], "owned scanner")
                    container.checked(cli("update", "--cpus", "0.05", scanner[0], timeout=10), "quota")
                    quota = cli("inspect", "--format", "{{.HostConfig.NanoCpus}}", scanner[0], timeout=10)
                    data["nano_cpus"] = int(container.checked(quota, "quota control").stdout)
                try:
                    state = cli("inspect", "--format", container.SERVICE_STATE, scanner[0], timeout=10)
                    require(container.checked(state, "ZAP").stdout.split() == [b"running", b"healthy"], "reader")
                    data["reader"] = read(zap)
                    if data["reader"].get("queue_state") in ("timeout", "unavailable", "invalid"):
                        data["cause"] = "queue_" + data["reader"]["queue_state"]
                except InterruptedError:
                    raise
                except (ValueError, *UNAVAILABLE) as error:
                    data["reader_error"] = type(error).__name__
            return row
    finally:
        scanner.clear()
        container.clean_run(engine, child)
        data["private_cleanup"] = not child[0].exists() and not listening(8090) and not listening(8091)
        require(data["private_cleanup"], "private cleanup")
    return visit()
