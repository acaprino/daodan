"""Negative controls for the fixed Kiri comparison."""
import json
from subprocess import CompletedProcess

import pytest

import isolate
import kiri_compare
import modal_probe as probe
import read_kiri


@pytest.mark.parametrize("change", ["none", "alias", "extra", "duplicate", "link", "oversize", "status"])
def test_offline_input(tmp_path, change):
    entries = [{"request": {"method": "GET", "url": url}, "response": {"status": status}}
               for url, status in zip(probe.HAR_URLS, (200, 200, 500))]
    path = tmp_path / "app.har"
    if change == "alias":
        entries[0]["request"]["url"] = "http://127.0.0.1:3000/seed"
    if change == "duplicate":
        entries[1] = entries[0]
    if change == "status":
        entries[-1]["response"]["status"] = 200
    path.write_text(json.dumps({"log": {"entries": entries}}))
    if change == "extra":
        (tmp_path / "extra.har").touch()
    if change == "link":
        path.unlink()
        path.symlink_to("missing")
    if change == "oversize":
        with path.open("ab") as stream:
            stream.truncate(4 * 2**20)
    if change == "none":
        assert read_kiri.read_har(tmp_path) == path
    else:
        with pytest.raises(ValueError):
            read_kiri.read_har(tmp_path)


PROXY = {"passed": True, "key_required": True, "messages": 3, "pairs": 10, "queue_left": 0}
BROWSER = {"chrome": probe.CHROME, "closed": True, "replies": [200, 403, 200, None, 500]}
SHARED = {"open": [3000, 8090, 8091], "private": True}
RUN = {"cleanup": True, "exit": 0, "served": 3, "reader": {**PROXY, "app_control": SHARED}, "refused": ["443", "80"],
       "network_namespaces": 1,
       "services": {"pages": "ready", "zap": "ready", "router": "ready"},
       "browser": {**BROWSER, "control": SHARED}}


@pytest.mark.parametrize("change", [{}, {"cleanup": False}, {"served": 4}, {"reader": {"passed": True}},
                                   {"refused": ["80"]}, {"refused": ["443"]}, {"services": {"pages": "ready"}},
                                   {"services": {}}, {"exit": 2}, {"reader": {**RUN["reader"], "messages": 4}},
                                   {"reader": {**RUN["reader"], "pairs": 9}}, {"reader": {**RUN["reader"], "queue_left": 1}},
                                   {"reader": {**RUN["reader"], "key_required": False}},
                                   {"reader": PROXY}, {"browser": BROWSER}, {"network_namespaces": 3}])
def test_verdict(change):
    assert kiri_compare.passed("proxy", {**RUN, **change}) == (not change)


def test_offline_needs_both_isolation_checks():
    run = {**RUN, "services": {"pages": "ready"}, "browser": BROWSER}
    assert kiri_compare.passed("direct", {**run, "reader": {"passed": True}})
    for network in (False, True):
        for mount in (False, True):
            run["reader"] = {**PROXY, "loopback_only": network, "read_only": mount}
            assert kiri_compare.passed("offline", run) == (network and mount)


@pytest.mark.parametrize("change", ["none", "shared_app", "shared_browser", "files", "app_down", "router_down",
                                    "browser_network", "scanner_network", "scanner_router", "cleanup", "missing", "same_net",
                                    "mounts"])
def test_isolated_route(change):
    app = {"open": [3000], "private": True}
    client = {"open": [8091], "private": True, "loopback_only": True}
    reader = {**PROXY, "app_control": app, "router_closed": True, "loopback_only": True}
    run = {**RUN, "services": {"pages": "ready"}, "reader": reader, "isolated_cleanup": True,
           "browser": {**BROWSER, "control": client}, "network_namespaces": 3, "private_mounts": True}
    if change == "shared_app":
        app.update(SHARED)
    if change == "shared_browser":
        client.update(SHARED)
    if change == "files":
        app["private"] = False
    if change == "app_down":
        app["open"] = []
    if change == "router_down":
        client["open"] = []
    if change == "browser_network":
        client["loopback_only"] = False
    if change == "scanner_network":
        reader["loopback_only"] = False
    if change == "scanner_router":
        reader["router_closed"] = False
    if change == "cleanup":
        run["isolated_cleanup"] = False
    if change == "missing":
        del reader["app_control"]
    if change == "same_net":
        run["network_namespaces"] = 2
    if change == "mounts":
        del run["private_mounts"]
    assert kiri_compare.passed("isolated", run) == (change == "none")


def test_only_refusal_is_a_closed_port(monkeypatch):
    def timeout(*args, **kwargs):
        raise TimeoutError

    monkeypatch.setattr(read_kiri.socket, "create_connection", timeout)
    with pytest.raises(TimeoutError):
        read_kiri.connected(8090)


@pytest.mark.parametrize("names", [(1, 1, 1), (1, 2, 1), (1, 2, 3)])
def test_namespaces_are_counted_and_removed(names):
    a, b, c = [f"net:[{i}]" for i in names]
    reader = {"namespace": a, "app_control": {"namespace": b}}
    browser = {"control": {"namespace": c}}
    assert kiri_compare.namespaces(reader, browser) == len(set(names))
    assert reader == {"app_control": {}}
    assert browser == {"control": {}}


@pytest.mark.parametrize("target,writable", [("/to-app", False), ("/to-app", True), ("/to-gate", False)])
def test_relay_mounts(monkeypatch, target, writable):
    mounts = json.dumps([{"Destination": target, "RW": writable}]).encode()
    monkeypatch.setattr(isolate.container, "cli", lambda *a, **kw: CompletedProcess([], 0, stdout=mounts))
    expected = {"/to-app": False}
    if target == "/to-app" and not writable:
        isolate.check_mounts(None, "fixture", expected)
    else:
        with pytest.raises(RuntimeError):
            isolate.check_mounts(None, "fixture", expected)
