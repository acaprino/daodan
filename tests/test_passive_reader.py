"""ZAP's private reader (`zap_reader`) on canned ZAP answers: what leaves, and what makes a session not finished."""
import json

import pytest

from daodan.core import passive
from daodan.core.dynamic import zap_reader

ORIGIN = {"localhost:3000", "127.0.0.1:3000"}
MARK = "MARK-7c1f"  # a value in a query, cookie and body that must never leave
RULES = [{"id": "10021", "name": "X-Content-Type-Options Header Missing", "enabled": "true"},
         {"id": "10038", "name": "Content Security Policy (CSP) Header Not Set", "enabled": "true"}]


def row(method, path, status, host="localhost:3000", kind="1"):
    request = f"{method} {path} HTTP/1.1\r\nHost: {host}\r\nCookie: s={MARK}\r\n\r\n"
    return {"type": kind, "requestHeader": request, "requestBody": MARK,
            "responseHeader": f"HTTP/1.1 {status} OK\r\nSet-Cookie: s={MARK}\r\n\r\n", "responseBody": MARK}


def alert(path, rule="10021", method="GET"):
    return {"url": f"http://localhost:3000{path}", "pluginId": rule, "alertRef": rule, "method": method,
            "risk": "Low", "confidence": "Medium", "cweid": "693", "evidence": MARK, "param": MARK,
            "description": MARK, "name": MARK}


class Zap:
    """ZAP's JSON API with canned answers; `queue` the readings of the passive queue in order."""

    def __init__(self, rows, found=(), queue=(0, 0)):
        self.rows, self.found, self.queue, self.calls = rows, list(found), list(queue), []

    def __call__(self, path, key=True, *, timeout=20, **params):
        self.calls.append(path)
        if not key:
            return {"status": 400}
        if path == "core/view/version":
            return {"status": 200, "json": {"version": "2.17.1"}}
        if path == "pscan/view/scanners":
            return {"status": 200, "json": {"scanners": RULES}}
        if path == "pscan/view/recordsToScan":
            left = self.queue.pop(0) if self.queue else 0
            return {"status": left} if left in (None, 502, 503, 504) else {"status": 200,
                                                                         "json": {"recordsToScan": str(left)}}
        if path == "core/view/messages":
            start, count = int(params["start"]), int(params["count"])
            return {"status": 200, "json": {"messages": self.rows[start:start + count]}}
        if path == "alert/view/alerts":
            return {"status": 200, "json": {"alerts": self.found}}
        return {"status": 200, "json": {}}


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += max(seconds, 0.5)


def reading(zap, paths=("/", "/echo")):
    clock = Clock()
    result = {}
    config = {"origin": sorted(ORIGIN), "version": "2.17.1", "secret": "s" * 64, "paths": list(paths)}
    zap_reader.read(config, zap, result, clock=clock, sleep=clock.sleep)
    return result


def test_duplicates_and_methods_on_one_route_count_as_a_multiset_and_nothing_raw_leaves():
    rows = [row("GET", "/echo?q=" + MARK, 200), row("GET", "/echo?q=" + MARK, 200), row("POST", "/echo", 200),
            row("GET", "/", 200), row("GET", "/", 200, kind="0")]
    result = reading(Zap(rows, [alert("/"), alert("/echo", method="POST"), alert("/secret")]))
    assert result["messages"] == 4 and len(result["digest"]) == 4 and len(set(result["digest"])) == 3
    report = result["report"]
    assert report["coverage"] == "complete" and report["withheld"] == 1
    assert [(a["method"], a["url"]) for a in report["alerts"]] == [("GET", "/"), ("POST", "/echo")]
    assert report["alerts"][0]["name"] == RULES[0]["name"]
    assert MARK not in json.dumps(result)
    assert passive.checked(report)["alerts"] == [{k: v for k, v in a.items()} for a in report["alerts"]]


def test_the_digests_change_with_the_secret_and_equal_multisets_give_equal_lists():
    one = [["GET", "http://localhost:3000/", 200], ["POST", "http://localhost:3000/echo", 200]]
    assert zap_reader.digest(one, "a") == zap_reader.digest(one[::-1], "a") != zap_reader.digest(one, "b")


@pytest.mark.parametrize("host", ["other.test", "localhost:3001", "localhost:3000.evil"])
def test_a_row_of_another_origin_discards_the_session(host):
    result = reading(Zap([row("GET", "/", 200), row("GET", "/", 200, host=host)], [alert("/")]))
    assert "report" not in result and "digest" not in result and result.get("failure") in ("origin", "history")


@pytest.mark.parametrize("queue,state,coverage", [
    ([502, 503, 0, 0], "drained", "complete"),
    ([502, 0, 504, 0, 0], "drained", "complete"),
    ([502, 503, 504], "unavailable", "passive_scan_not_finished"),
    ([3] * 200, "timeout", "passive_scan_not_finished"),
])
def test_only_the_queue_read_is_retried_twice_and_a_timeout_is_not_finished(queue, state, coverage):
    result = reading(Zap([row("GET", "/", 200)], queue=queue))
    assert result["queue_state"] == state and result["report"]["coverage"] == coverage
    if state == "timeout":
        assert result["queue_left"] == 3 and 60 <= result["queue_seconds"] <= 61


def test_a_history_over_its_cap_or_a_failed_page_gives_no_report(monkeypatch):
    monkeypatch.setattr(zap_reader, "HISTORY_CAP", 3)
    monkeypatch.setattr(zap_reader, "PAGE", 2)
    result = reading(Zap([row("GET", "/", 200)] * 4))
    assert result["failure"] == "history" and "report" not in result


def test_without_enabled_rules_or_with_an_open_api_nothing_is_read():
    class Open(Zap):
        def __call__(self, path, key=True, **kw):
            return super().__call__(path, True, **kw)
    with pytest.raises(ValueError, match="key"):
        reading(Open([]))

    class Closed(Zap):  # a request without the key left unanswered is no answer either
        def __call__(self, path, key=True, **kw):
            return {"status": None} if not key else super().__call__(path, True, **kw)
    assert reading(Closed([]))["key_status"] is None and "report" in reading(Closed([]))
    disabled = Zap([])
    rules = [{**rule, "enabled": "false"} for rule in RULES]
    original = disabled.__call__
    disabled_call = lambda path, key=True, **kw: ({"status": 200, "json": {"scanners": rules}}
                                                  if path == "pscan/view/scanners" else original(path, key, **kw))
    with pytest.raises(ValueError, match="passive rules"):
        reading(disabled_call)


@pytest.mark.parametrize("loopback,failure", [(True, "key"), (False, "network")])
def test_the_reader_s_line_names_the_check_that_failed_and_nothing_else(tmp_path, monkeypatch, loopback, failure):
    class Open(Zap):
        def __call__(self, path, key=True, **kw):
            return super().__call__(path, True, **kw)
    config = tmp_path / "reader.json"
    config.write_text(json.dumps({"zap_port": 8090, "key": "k" * 64, "origin": sorted(ORIGIN), "version": "2.17.1",
                                  "secret": "s" * 64, "paths": []}), encoding="utf-8")
    monkeypatch.setattr(zap_reader, "caller", lambda base, key: Open([]))
    monkeypatch.setattr(zap_reader, "loopback_only", lambda: loopback)
    line = zap_reader.main(str(config))
    assert line == {"loopback_only": loopback, "passed": False, "failure": failure,
                    **({"key_status": 200} if loopback else {})} and not config.exists()


@pytest.mark.parametrize("answer,expected", [(b'{"port": 8080}\n', 8080), (b'{"port": "8080"}\n', None),
                                             (b"-ERR unknown command\r\n", None), (b"", None)])
def test_a_mark_port_counts_only_when_a_driver_names_the_app_s_port_there(answer, expected):
    import socket
    import threading
    server = socket.create_server(("127.0.0.1", 0))

    def reply():
        conn, _ = server.accept()
        with conn:
            conn.recv(16)
            conn.sendall(answer)
    threading.Thread(target=reply, daemon=True).start()
    port = server.getsockname()[1]
    try:
        assert zap_reader.serves(port) == expected
    finally:
        server.close()
    assert zap_reader.serves(port, timeout=1) is None  # nobody listens: no driver
