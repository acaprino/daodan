"""Fail closed on differences, including failures hidden by an unchanged number of alerts."""
import copy
import json
from pathlib import Path

import pytest

import exercise
import observe


@pytest.mark.parametrize("target,host", [("/path", "localhost:3000"),
                                         ("http://localhost:3000/path", "localhost:3000"),
                                         ("http://other.test/path", "localhost:3000"),
                                         ("/path", "localhost:3001"), ("/path", "127.0.0.1:3000")])
def test_exchange(target, host):
    row = {"requestHeader": f"POST {target} HTTP/1.1\r\nHost: {host}\r\n\r\n",
           "responseHeader": "HTTP/1.1 302 Found\r\nContent-Length: 0\r\n\r\n"}
    if host == "localhost:3000" and "other.test" not in target:
        assert observe.exchange(row) == ["POST", "http://localhost:3000/path", 302]
    else:
        with pytest.raises(ValueError):
            observe.exchange(row)


def test_multiplicity_and_order():
    rows = observe.EXPECTED
    expected = observe.fingerprint(rows)
    assert observe.fingerprint(rows[::-1]) == expected
    assert observe.fingerprint(rows[:-1]) != expected
    assert observe.fingerprint(rows[:-1] + [rows[-2]]) != expected
    assert observe.fingerprint(rows + [rows[-1]]) != expected


@pytest.mark.parametrize("line", ["GET / HTTP/2.0", "GET / invalid", "GET / HTTP/1.1", "GET / http/1.0"])
def test_invalid_or_missing_host_is_unusable(line):
    with pytest.raises(ValueError):
        observe.exchange({"requestHeader": line + "\r\n\r\n"})


@pytest.mark.parametrize("key,value", [("pressed", 1), ("failed", 1), ("closed", 2), ("missed", 1), ("reused", 1),
                                        ("messages", 0), ("foreign", 1), ("gaps", ["calls_unmapped"]),
                                        ("fingerprint", "other"), ("routes", "other"), ("history", "other")])
def test_pair_changes(key, value):
    browser = dict(pressed=2, failed=0, visits=3, closed=3, reads=3, missed=0, reused=3, foreign=0, gaps=[],
                   fingerprint="calls", history="same", routes="routes", messages=6)
    direct = {"browser": browser, "vm_kib": 100}
    live = {**copy.deepcopy(direct), "reader": {"passed": True, "history": "same"}, "tmp_kib": 10}
    assert all(exercise.paired(direct, live).values())
    live["browser"][key] = value
    assert not all(exercise.paired(direct, live).values())


@pytest.mark.parametrize("key,value", [("reads", 1), ("extra", 3), ("missed", 1), ("mapped", 0),
                                       ("history", "other"), ("combined", "browser")])
def test_pilot_client_needs_separate_and_combined_parity(key, value):
    browser = dict(pressed=2, failed=0, visits=3, closed=3, reads=2, extra=2, missed=0, mapped=7, foreign=0, gaps=[],
                   fingerprint="calls", history="browser", combined="all", routes="routes", messages=36)
    direct = {"browser": browser, "vm_kib": 100}
    live = {**copy.deepcopy(direct), "reader": {"passed": True, "history": "all"}, "tmp_kib": 10}
    assert all(exercise.paired(direct, live, auxiliary=True).values())
    live["reader"]["history"] = "browser"
    assert not exercise.paired(direct, live, auxiliary=True)["history"]
    live["reader"]["history"] = "all"
    live["browser"][key] = value
    assert not all(exercise.paired(direct, live, auxiliary=True).values())


def page_control():
    return dict(redirect=200, responses=[200] * 5, concurrent=[200, 200], denied=403, tls=True,
                permitted=200, alias=200, port=200, hits=1, workers=0, history=observe.fingerprint(observe.EXPECTED))


def test_local_redirect_loss_is_a_gap():
    page = page_control()
    direct = {"browser": page, "refused": ["443", "80"], "reader": {"exact": True, "cache": 1}}
    live = {**copy.deepcopy(direct), "reader": {"passed": True, "cache": 1, "exact": True,
                                                "matching": True, "others": 0}}
    assert all(exercise.routing_checks(direct, live).values())
    live["browser"]["alias"] = 403
    checks = exercise.routing_checks(direct, live)
    assert checks["scope"] and not checks["local_parity"]


@pytest.mark.parametrize("arm,path,value", [
    ("direct", "reader.destinations", False),
    ("isolated", "browser.port", 200), ("isolated", "reader.others", 1),
    ("isolated", "browser.undeclared", 200), ("isolated", "reader.key_required", False),
    ("local", "browser.alias", 403), ("local", "browser.port", 403),
    ("local", "browser.destinations", [True, False]), ("local", "reader.destinations", False),
    ("local", "reader.others", 3), ("local", "browser.undeclared", 200),
    ("local", "reader.matching", False), ("local", "reader.passed", False),
    ("local", "reader.open", [3000, 3001, 8090]), ("local", "reader.app_control.open", [3000, 3001, 8091]),
    ("local", "browser.control.open", [3001, 8091]), ("local", "reader.loopback_only", False),
    ("local", "browser.control.private", False), ("local", "namespaces", 2),
    ("local", "volumes_removed", False), ("local", "refused", ["80"]),
])
def test_redirect_requires_both_routes_and_isolation(arm, path, value):
    direct = {"browser": {**page_control(), "destinations": [True, True]}, "refused": ["443", "80"],
              "reader": dict(exact=True, passed=True, cache=1, others=2, destinations=True)}
    local = copy.deepcopy(direct)
    local.update(namespaces=3, volumes_removed=True)
    local["browser"].update(undeclared=403, control=dict(open=[8091], private=True, loopback_only=True))
    local["reader"].update(matching=True, app_control=dict(open=[3000, 3001], private=True),
                           open=[3000, 8090], loopback_only=True, key_required=True)
    isolated = copy.deepcopy(local)
    isolated["browser"].update(alias=403, port=403, destinations=[False, False])
    isolated["reader"].update(others=0, destinations=False)
    assert all(exercise.redirect_checks(direct, isolated, local).values())
    target = {"direct": direct, "isolated": isolated, "local": local}[arm]
    *keys, field = path.split(".")
    for key in keys:
        target = target[key]
    target[field] = value
    assert not all(exercise.redirect_checks(direct, isolated, local).values())


@pytest.mark.parametrize("field,value", [("hits", 0), ("hits", 2), ("workers", 1), ("history", "incomplete")])
def test_chromium_network(field, value):
    direct = {"browser": page_control(), "refused": ["443", "80"], "reader": {"exact": True, "cache": 1}}
    live = {**copy.deepcopy(direct), "reader": {"passed": True, "cache": 1, "exact": True,
                                                "matching": True, "others": 0}}
    assert all(exercise.routing_checks(direct, live).values())
    live["browser"][field] = value
    assert not all(exercise.routing_checks(direct, live).values())


@pytest.mark.parametrize("change", ["none", "foreign", "extra", "missing", "cache", "duplicate", "link", "post"])
def test_archive(tmp_path, change):
    rows = copy.deepcopy(observe.EXPECTED)
    if change == "foreign":
        rows[0][1] = "http://127.0.0.1:3000/start"
    if change == "cache":
        rows.append(next(r for r in rows if r[1].endswith("/cache")))
    if change == "duplicate":
        rows.remove(next(r for r in rows if r[1].endswith("/echo")))
    if change == "post":
        rows[-1][0] = "GET"
    for i in range(7):
        values = [{"request": {"method": m, "url": u}, "response": {"status": s}} for m, u, s in rows[i::7]]
        path = tmp_path / f"{i+1}.har"
        if i == 6 and change == "missing":
            continue
        if i == 6 and change == "link":
            path.symlink_to("1.har")
        else:
            path.write_text(json.dumps({"log": {"entries": values}}))
    if change == "extra":
        (tmp_path / "extra.har").touch()
    result = {}
    if change in ("foreign", "missing", "extra", "link"):
        with pytest.raises(ValueError):
            observe.captures(tmp_path, result)
    else:
        assert len(observe.captures(tmp_path, result)) == 7
        assert result["recorded_exact"] == (change == "none")
        assert result["recorded_cache"] == (2 if change == "cache" else 1)


@pytest.mark.parametrize("field,value", [("passed", False), ("matching", False), ("recorded_exact", False),
                                        ("imported", 6)])
def test_import_ok_is_insufficient(field, value):
    page = page_control()
    direct = {"browser": page, "refused": ["443", "80"], "reader": {"exact": True, "cache": 1, "others": 2}}
    offline = {**direct, "server": direct["reader"],
               "reader": {"passed": True, "matching": True, "recorded_exact": True, "imported": 7}}
    assert all(exercise.routing_checks(direct, offline).values())
    offline["reader"][field] = value
    assert not all(exercise.routing_checks(direct, offline).values())


@pytest.mark.parametrize("section,field,value", [
    ("browser", "mapped", 0), ("browser", "missed", 1), ("browser", "combined", "different"),
    ("browser", "history", "different"), ("browser", "gaps", ["calls_unmapped"]),
    ("reader", "history", "different"), ("reader", "server", "different"), ("reader", "maps", 0),
    ("reader", "passed", False)])
def test_source_map_needs_all_three_observers(section, field, value):
    direct = {"browser": dict(pressed=2, failed=0, visits=3, closed=3, missed=0, mapped=2, foreign=0, gaps=[],
                              fingerprint="calls", history="browser", combined="all"),
              "reader": dict(server="all", maps=1)}
    live = copy.deepcopy(direct)
    live["reader"].update(history="all", passed=True)
    assert all(exercise.map_checks(direct, live).values())
    live[section][field] = value
    assert not all(exercise.map_checks(direct, live).values())


@pytest.mark.parametrize("section,field,value", [
    ("browser", "workers", 1), ("browser", "local", False), ("browser", "forwarded", False),
    ("browser", "history", "page-only"), ("reader", "history", "extra"),
    ("reader", "server", "missing"), ("reader", "passed", False)])
def test_synthetic_response_has_no_network_exchange(section, field, value):
    history = observe.fingerprint(observe.WORKER)
    direct = {"browser": dict(workers=2, local=True, forwarded=True, history=history),
              "reader": dict(server=history)}
    live = copy.deepcopy(direct)
    live["reader"].update(history=history, passed=True)
    assert all(exercise.worker_checks(direct, live).values())
    live[section][field] = value
    assert not all(exercise.worker_checks(direct, live).values())


@pytest.mark.parametrize("changed", ["serial", "overlap", "shared"])
def test_reader_counts_duplicate_reads_even_when_the_mapping_is_correct(changed):
    direct = {"browser": {key: dict(scripts=1, maps=1, valid=True) for key in ("serial", "overlap", "shared")},
              "reader": dict(served=6, maps=3, passed=True)}
    assert all(exercise.script_checks(direct).values())
    direct["browser"][changed].update(scripts=2, maps=2)
    assert not exercise.script_checks(direct)["server"]
    direct["reader"].update(served=8, maps=4)
    checks = exercise.script_checks(direct)
    assert checks["server"] and not checks[changed]


def test_original_mixed_trial_accounts_for_chromiums_additional_worker_request():
    data = json.loads((Path(__file__).with_name("results") / "mixed-initial.json").read_text())
    paths = ["/", "/actions.js"] * 3 + ["/actions.js", "/actions.js.map", "/cache", "/sw.html", "/worker.js", "/echo"]
    expected = [["GET", observe.probe.APP + path, 200] for path in paths]
    for mode in ("direct", "node"):
        assert data[mode]["browser"]["combined"] == observe.fingerprint(expected)
        unmatched = {path for path in paths if observe.fingerprint(expected + [["GET", observe.probe.APP + path, 200]])
                     == data[mode]["reader"]["server"]}
        assert unmatched == {"/worker.js"}
    assert data["node"]["reader"]["server"] == data["node"]["reader"]["history"]


@pytest.mark.parametrize("scope,old,count", [("root", "mixed-initial", 13), ("scope", "mixed-scoped", 12)])
def test_network_service_matches_the_original_server_without_changing_the_pilot(scope, old, count):
    results = Path(__file__).with_name("results")
    previous = json.loads((results / f"{old}.json").read_text())
    for name in (f"mixed-{scope}-first", f"exercise-mixed-{scope}"):
        trial = json.loads((results / f"{name}.json").read_text())
        assert trial["passed"] and trial["modal_tunnels"] == 0 and exercise.isolated(trial["node"])
        assert all(exercise.map_checks(trial["direct"], trial["node"]).values())
        for mode in ("direct", "node"):
            row, reference = trial[mode], previous[mode]
            browser = row["browser"]
            assert browser["contextHistory"] == reference["browser"]["history"]
            assert browser["fingerprint"] == reference["browser"]["fingerprint"]
            assert browser["combined"] == reference["reader"]["server"] == row["reader"]["server"]
            assert browser["messages"] + browser["extra"] == row["reader"]["served"] == count
            assert browser["eventParity"] and browser["workerLoads"] == (2 if scope == "root" else 1)
            assert browser["removed"] and row["cleanup"]
        if name.startswith("exercise-"):
            assert trial["node"]["bindings"] and trial["node"]["inspected"] == 8
            assert trial["node"]["external_check"] and trial["node"]["reader"]["report"]["coverage"] == "complete"
