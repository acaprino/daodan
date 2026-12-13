"""Kiri service receipts, rollback boundaries and coverage verdicts for the toy trials."""
import json
from pathlib import Path
from subprocess import CompletedProcess, TimeoutExpired
from unittest.mock import Mock

import pytest

from daodan.core import container
import isolate
import observe
import resilience


@pytest.fixture
def trial(tmp_path):
    pod = "daodan-pod-run"
    services = resilience.fixtures({"name": "pages", "host": "localhost", "image": "toy"}, 4242, "healthy", ())
    ready = [{"name": s["name"], "image": s["image"], "outcome": "ready"} for s in services]
    parent = (tmp_path / "run.json", {"containers": [pod, "daodan-svc-run-0", "daodan-svc-run-1"]})
    return parent, "container:" + pod, services, ready


@pytest.mark.parametrize("change", ["pod", "owner", "absent", "duplicated", "stale", "extra", "name", "host",
                                    "image", "order", "failed", "port", "unready", "missing", "no_wait"])
def test_only_current_services(trial, change):
    parent, network, services, rows = trial
    port = 4242
    assert resilience.registered(*trial, "toy", port) == ("daodan-svc-run-0", "daodan-svc-run-1")
    if change == "pod":
        network = "container:daodan-pod-other"
    elif change == "owner":
        parent[1]["containers"][2] = "daodan-svc-other-1"
    elif change == "absent":
        parent[1]["containers"].pop()
    elif change == "duplicated":
        rows[1] = rows[0]
    elif change == "stale":
        port += 1
    elif change == "extra":
        services[1]["ports"].append("8090")
    elif change == "name":
        services[1]["name"] = "other"
    elif change == "host":
        services[0]["host"] = "other.test"
    elif change == "image":
        rows[0]["image"] = "other"
    elif change == "order":
        rows.reverse()
    elif change == "failed":
        rows[1]["outcome"] = "failed"
    elif change == "port":
        services[1]["ports"] = ["04242"]
    elif change == "unready":
        rows[0].pop("outcome")
    elif change == "missing":
        rows.pop()
    else:
        services[1].pop("wait")
    assert not resilience.registered(parent, network, services, rows, "toy", port)


@pytest.mark.parametrize("port", [True, False, 0, 3000, 4099, 4900, 8090, 8091, "4242", 4242.0, "4242\nextra"])
def test_no_freeform_destinations(port):
    for build in (isolate.router_config, isolate.application):
        with pytest.raises(RuntimeError, match="toy port"):
            build(port)


@pytest.mark.parametrize("fault", ["timeout", "crash", "cancel", "unclean", "visit", "reader", "reader_cancel",
                                   "router", "forwarded", "lost_service"])
def test_only_startup_can_fall_back(tmp_path, trial, monkeypatch, fault):
    parent, network, services, rows = trial
    child = (tmp_path / "child.json", {"containers": []})
    events, data = [], {}

    def separate(*args, **kwargs):
        assert container.HELD.get() is child
        child[0].touch()
        events.append("setup")
        if fault == "timeout":
            raise TimeoutExpired("test", 2)
        if fault in ("crash", "unclean"):
            raise RuntimeError("private setup")
        if fault == "cancel":
            raise InterruptedError()
        return "container:router", "container:zap"

    def clean(engine, run):
        assert container.HELD.get() is parent and run is child
        events.append("clean")
        if fault != "unclean":
            child[0].unlink()

    def visit(engine, name, **options):
        assert container.HELD.get() is parent and name == "execute"
        events.append(options["command"][-1])
        assert options["network"] == (network if events[-1] == "direct" else "container:router")
        assert options["env"].get("Z1_PORT") == (None if fault == "lost_service" else "4242")
        if fault == "visit":
            raise OSError("pilot")
        return {"exit_code": 0}

    def read(zap):
        events.append("read")
        if fault == "reader_cancel":
            raise InterruptedError()
        raise ValueError("unreadable")

    def reached(cli, net, ports):
        return not ((fault == "router" and net == "container:router") or (fault == "lost_service" and net == network))

    monkeypatch.setattr(isolate, "separate", separate)
    monkeypatch.setattr(resilience, "listening", lambda port: fault == "forwarded")
    monkeypatch.setattr(container, "running", Mock(return_value=child))
    monkeypatch.setattr(container, "clean_run", clean)
    monkeypatch.setattr(container, "reached", reached)
    monkeypatch.setattr(container, "cli", Mock(return_value=CompletedProcess([], 0, stdout=b"running healthy")))
    mark = container.HELD.set(parent)
    try:
        options = {"env": {}, "command": ["pilot", "healthy"], "network": network}
        args = (None, options, visit, "healthy", data, services, rows, "toy", 4242, {}, (), [], read)
        errors = {"unclean": RuntimeError, "cancel": InterruptedError, "reader_cancel": InterruptedError,
                  "visit": OSError, "forwarded": RuntimeError}
        if fault in errors:
            with pytest.raises(errors[fault]):
                resilience.execute(*args)
        else:
            assert resilience.execute(*args) == {"exit_code": 0}
        assert container.HELD.get() is parent
        if fault in ("timeout", "crash", "router", "lost_service"):
            assert events == ["setup", "clean", "direct"] and data["status"] == resilience.NOT_STARTED
        elif fault in ("reader", "reader_cancel"):
            assert events == ["setup", "isolated", "read", "clean"] and data["status"] == resilience.PARTIAL
        elif fault == "visit":
            assert events == ["setup", "isolated", "clean"] and data["status"] == resilience.PARTIAL
        else:
            assert events == ["setup", "clean"] and data["attempts"] == 0
    finally:
        container.HELD.reset(mark)


@pytest.mark.parametrize("key,value", [("messages", 6), ("empty", False), ("enabled", 0), ("passed", False),
                                        ("history", "browser"), ("history", None), ("launches", 2),
                                        ("visits", 1), ("missed", 1), ("gaps", ["lost"]), ("local", False),
                                        ("path", "direct"), ("queue_state", "timeout"), ("queue_left", 1)])
def test_reader_must_cover_every_exchange(key, value):
    browser = dict(messages=6, extra=2, failed=0, missed=0, foreign=0, gaps=[], local=True, launches=1,
                   visits=2, closed=2, history="browser", combined="all", path="isolated")
    reader = dict(messages=8, passed=True, empty=True, history="all", enabled=1, queue_state="drained", queue_left=0)
    assert resilience.completed(browser, reader)
    (reader if key in reader else browser)[key] = value
    assert not resilience.completed(browser, reader)


@pytest.mark.parametrize("second", [b"exited", b"running starting", b"running unhealthy", b"", TimeoutExpired("test", 1)])
def test_stale_ready_result_cannot_grant_a_route(monkeypatch, second):
    results = [CompletedProcess([], 0, stdout=b"running healthy"),
               second if isinstance(second, Exception) else CompletedProcess([], 0, stdout=second)]
    reached = Mock(return_value=True)
    monkeypatch.setattr(container, "reached", reached)
    assert not resilience.available(Mock(side_effect=results), ("pages", "redirect"), "pod", 4242)
    reached.assert_not_called()


def test_foreign_resource_cannot_be_a_loss_control(monkeypatch):
    cli = Mock()
    monkeypatch.setattr(container, "cli", cli)
    with pytest.raises(RuntimeError, match="owned"):
        resilience.stop_owned(None, (None, {"containers": ["toy"]}), "peer", {})
    cli.assert_not_called()


@pytest.mark.parametrize("mode,field,value", [
    ("stale", "attempts", 2), ("failed", "services", ["ready", "ready"]),
    ("stopped", "killed", None), ("startup-loss", "private_cleanup", False),
    ("reader-loss", "status", "complete"), ("reader-loss", "reader_error", None),
    ("healthy", "cleanup", False)])
def test_recovery_verdict_rejects_replay_or_missing_evidence(mode, field, value):
    source = Path(__file__).with_name("results") / "exercise-resilient-bun.json"
    report = json.loads(source.read_text(encoding="utf-8"))
    assert all(resilience.checks(report).values())
    if value is None:
        del report[mode][field]
    else:
        report[mode][field] = value
    assert not resilience.checks(report)[mode]


@pytest.mark.parametrize("field,value", [("queue_left", 0), ("queue_left", True), ("queue_state", "drained"),
                                         ("queue_seconds", 59), ("queue_seconds", 67), ("passed", True)])
def test_real_timeout_requires_the_observed_budget_and_backlog(field, value):
    source = Path(__file__).with_name("results") / "driver-pressure-vite.json"
    report = json.loads(source.read_text(encoding="utf-8"))
    assert all(resilience.checks(report, resilience.PRESSURE).values())
    report["limited"]["reader"][field] = value
    assert not resilience.checks(report, resilience.PRESSURE)["timeout"]


@pytest.mark.parametrize("samples,state,left,errors", [
    ([2, 1, 0, 0], "drained", 0, 0),
    ([0, 1, 0, 0], "drained", 0, 0),
    ([0, None, 0, 0], "drained", 0, 1),
    ([0, 502, 0, 503, 0, 0], "drained", 0, 2),
    ([3, None, 504, None], "unavailable", 3, 3),
    ([2] * 60, "timeout", 2, 0),
    ([0] * 1 + [1] * 58 + [0], "timeout", 0, 0),
    ([403], "invalid", None, 0),
    ([-1], "invalid", None, 0),
    ([False], "invalid", None, 0),
    ([""], "invalid", None, 0),
    (["1.2"], "invalid", None, 0),
    ([0, "late"], "timeout", 0, 0),
])
def test_queue_read_budget(monkeypatch, samples, state, left, errors):
    clock = Mock(now=0)
    clock.monotonic.side_effect = lambda: clock.now
    clock.sleep.side_effect = lambda delay: setattr(clock, "now", clock.now + delay)
    pending = iter(samples)

    def api(path, *, http_timeout):
        assert path == "pscan/view/recordsToScan"
        assert 0 < http_timeout <= min(5, 60 - clock.now)
        item = next(pending)
        if item == "late":
            clock.now = 61
            item = 0
        if item in (None, 403, 502, 503, 504):
            return {"status": item, "text": "PRIVATE-ERROR"}
        return {"status": 200, "json": {"recordsToScan": item}}

    monkeypatch.setattr(observe, "time", clock)
    monkeypatch.setattr(observe.probe, "api", api)
    result = {}
    if state == "drained":
        observe.drain("healthy", result)
    else:
        with pytest.raises(TimeoutError if state == "timeout" else ValueError):
            observe.drain("healthy", result)
    assert not list(pending)
    assert result == dict(queue_state=state, queue_left=left, queue_errors=errors, queue_seconds=clock.now)
