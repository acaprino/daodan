"""ZAP's private reader: what leaves ZAP's namespace after a passive visit, and nothing raw.

It runs in `container.PROXY_IMAGE` as `NOBODY` with no capability (`container.RESTORE`), in ZAP's own network
namespace (`zap.route`'s scanner), from a copy that holds this file and `reader.json`; the standard library only.
Its one output line comes back as the phase's log, so it carries counts, opaque digests and the alerts reduced to
the fields `passive.checked` takes, never a header, query, body, cookie, parameter, evidence or ZAP's own text.

- A call without the key must be refused, and only the loopback is up (ZAP's namespace has no network).
- `pscan/view/scanners` must report enabled rules.
- The passive queue is drained when two readings in a row say 0, within `SCAN` seconds; only that read-only
  status call is retried, at most twice, on 502-504 or a dropped connection, and an error resets the count.
- History is read page by page; `type 0` records (ZAP's own) are left out; each row is parsed by the standard
  HTTP implementation (`BaseHTTPRequestHandler`, `HTTPResponse`). A row of another origin discards the session.
- Each exchange `[method, url, status]` leaves as an HMAC under the run's secret: the host compares the multiset
  with the browser's, also as HMACs, without either side exporting a URL.
- An alert keeps its path only when the host already exported that path (`paths`) and the alert matches a row
  of the history; its name is the installed rule's. The others are counted as `withheld`.

`probe` mode tells whether the app's port speaks TLS, from a handshake alone, before the browser starts.
"""
from __future__ import annotations

import contextlib
import hashlib
import hmac
import http.client
import http.server
import io
import json
import os
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SCAN = 60  # seconds ZAP has to empty its passive queue, as measured on the synthetic benchmarks
READY = 90
PAGE = 500
HISTORY_CAP = 20_000  # rows a reading takes; more is a scan not finished, never a partial verdict
RISKS = ("Informational", "Low", "Medium", "High")
CONFIDENCES = ("False Positive", "Low", "Medium", "High", "Confirmed")


class Refused(ValueError):
    """The session holds something the reader may not export: nothing of it leaves."""


CHECKS = ("network", "version", "key", "passive rules")  # the reader's own checks, named in its line on failure


def check(condition, name):
    if not condition:
        raise ValueError(name)


def caller(base: str, key: str):
    """ZAP's JSON API at `base`: `api(path, key=True, timeout=20, **params)` gives `{status, json}`; `status` is
    None when the connection fails. The key goes in ZAP's own header, never in a URL."""
    def api(path, key_sent=True, *, timeout=20, **params):
        request = urllib.request.Request(f"{base}/JSON/{path}/?{urllib.parse.urlencode(params)}",
                                         headers={"X-ZAP-API-Key": key} if key_sent else {})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as answer:
                status, text = answer.status, answer.read()
        except urllib.error.HTTPError as error:
            status, text = error.code, b""
        except InterruptedError:
            raise
        except (OSError, http.client.HTTPException):
            return {"status": None}
        try:
            return {"status": status, "json": json.loads(text)}
        except ValueError:
            return {"status": status}
    return api


def drain(api, result, seconds=SCAN, clock=time.monotonic, sleep=time.sleep) -> None:
    """Two consecutive empty readings of the passive queue, or ValueError/TimeoutError with `queue_state`."""
    start = clock()
    until, empty, errors = start + seconds, 0, 0
    result.update(queue_left=None, queue_errors=0, queue_state="timeout")
    try:
        while (remaining := until - clock()) > 0:
            reply = api("pscan/view/recordsToScan", timeout=min(5, remaining))
            if clock() > until:
                break
            if reply["status"] in (None, 502, 503, 504):
                empty = 0
                errors += 1
                result["queue_errors"] = errors
                if errors > 2:
                    result["queue_state"] = "unavailable"
                    raise ValueError("queue unavailable")
            else:
                body = reply.get("json")
                value = str(body.get("recordsToScan")) if isinstance(body, dict) else ""
                if reply["status"] != 200 or not (value.isascii() and value.isdecimal() and len(value) <= 10):
                    result["queue_state"] = "invalid"
                    raise ValueError("queue response")
                left = result["queue_left"] = int(value)
                empty = 0 if left else empty + 1
                if empty == 2:
                    result["queue_state"] = "drained"
                    return
            sleep(max(0, min(1, until - clock())))
        raise TimeoutError("queue")
    finally:
        result["queue_seconds"] = round(clock() - start, 3)


class _Request(http.server.BaseHTTPRequestHandler):
    """ZAP's stored request header, parsed by the standard HTTP implementation."""

    def __init__(self, header):
        self.rfile = io.BytesIO(header.encode("latin-1"))
        self.raw_requestline = self.rfile.readline()
        check(self.parse_request(), "request")

    def send_error(self, code, *args):
        raise ValueError("request")


class _Header:
    def __init__(self, header):
        self.header = header

    def makefile(self, *args):
        return io.BytesIO(self.header.encode("latin-1"))


def exchange(row: dict, origin: set[str]) -> list:
    """`[method, url, status]` of one history row, or Refused when it is not of the app's `origin`."""
    request = _Request(row["requestHeader"])
    host = request.headers["Host"]
    url = urllib.parse.urlsplit(urllib.parse.urljoin(f"http://{host}", request.path))
    if host not in origin or url.scheme != "http" or url.netloc not in origin:
        raise Refused("origin")
    answer = http.client.HTTPResponse(_Header(row["responseHeader"]))
    answer.begin()
    return [request.command, url.geturl(), answer.status]


def history(api, origin: set[str]) -> list[list]:
    """Every exchange ZAP recorded, page by page; ValueError when a page fails or the history passes `HISTORY_CAP`."""
    rows, start = [], 0
    while True:
        reply = api("core/view/messages", start=str(start), count=str(PAGE))
        page = (reply.get("json") or {}).get("messages") if reply["status"] == 200 else None
        check(isinstance(page, list), "history")
        rows += [exchange(row, origin) for row in page if str(row.get("type")) != "0"]
        start += len(page)
        check(start <= HISTORY_CAP, "history cap")
        if len(page) < PAGE:
            return rows


def digest(rows: list[list], secret: str) -> list[str]:
    """The multiset of exchanges as sorted HMACs under the run's `secret`: equal sets, equal lists."""
    key = secret.encode()
    return sorted(hmac.new(key, json.dumps(row, separators=(",", ":")).encode(), hashlib.sha256).hexdigest()
                  for row in rows)


def alerts(found: list[dict], rules: list[dict], rows: list[list], origin: set[str], paths: set[str]):
    """The alerts `passive.checked` takes, and how many were withheld."""
    titles = {str(rule.get("id")): rule.get("name") for rule in rules}
    seen = {(method, url) for method, url, _ in rows}
    items, withheld = [], 0
    for alert in found:
        url = urllib.parse.urlsplit(str(alert.get("url")))
        rule, ref = str(alert.get("pluginId")), str(alert.get("alertRef"))
        method = str(alert.get("method"))
        cwe = str(alert.get("cweid"))
        if (url.scheme != "http" or url.netloc not in origin or url.path not in paths or url.fragment
                or (method, url._replace(fragment="").geturl()) not in seen
                or not isinstance(titles.get(rule), str) or ref.split("-")[0] != rule
                or not all(n.isascii() and n.isdecimal() for n in ref.split("-"))
                or alert.get("risk") not in RISKS or alert.get("confidence") not in CONFIDENCES
                or not (method.isascii() and method.isalpha())
                or not ((cwe_num := cwe.removeprefix("-")).isascii() and cwe_num.isdecimal())):
            withheld += 1
            continue
        items.append({"rule": ref, "name": titles[rule], "risk": alert["risk"], "confidence": alert["confidence"],
                      "method": method, "url": url.path, "exact": not url.query, "cwe": int(cwe)})
    return sorted(items, key=lambda a: (a["url"], a["rule"], a["method"])), withheld


def loopback_only() -> bool:
    return [name for _, name in socket.if_nameindex()
            if int(open(f"/sys/class/net/{name}/flags").read(), 16) & 1] == ["lo"]


def read(config: dict, api, result: dict, **clock) -> None:
    """The reading of one session into `result`; `report` only when nothing in it was refused."""
    origin, version = set(config["origin"]), config["version"]
    until = time.monotonic() + READY
    while (api("core/view/version").get("json") or {}).get("version") != version:
        check(time.monotonic() < until, "version")
        time.sleep(0.5)
    # The API refuses a request without the key; an unanswered one is no answer either (as the benchmark measured).
    result["key_status"] = api("core/view/version", False)["status"]
    check(result["key_status"] != 200, "key")
    rules = (api("pscan/view/scanners").get("json") or {}).get("scanners") or []
    result["enabled"] = sum(str(rule.get("enabled")).lower() == "true" for rule in rules)
    check(result["enabled"] > 0, "passive rules")
    coverage = "complete"
    try:
        drain(api, result, **clock)
    except (ValueError, TimeoutError):
        coverage = "passive_scan_not_finished"
    try:
        rows = history(api, origin)
    except Refused:
        result["failure"] = "origin"
        return
    except (ValueError, http.client.HTTPException, KeyError, TypeError):
        result.update(failure="history")
        return
    result.update(messages=len(rows), digest=digest(rows, config["secret"]))
    reply = api("alert/view/alerts", start="0", count=str(HISTORY_CAP))
    found = (reply.get("json") or {}).get("alerts") if reply["status"] == 200 else None
    if not isinstance(found, list) or len(found) >= HISTORY_CAP:
        found, coverage = [], "passive_scan_not_finished"
    items, withheld = alerts(found, rules, rows, origin, set(config["paths"]))
    result["report"] = {"version": version, "coverage": coverage, "alerts": items, "withheld": withheld}


def probe(port: int, timeout=5) -> str:
    """`https` when the app's port completes a TLS handshake, `http` when it answers without one, `closed`."""
    context = ssl.create_default_context()
    context.check_hostname, context.verify_mode = False, ssl.CERT_NONE
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout) as raw:
            try:
                with context.wrap_socket(raw, server_hostname="localhost"):
                    return "https"
            except (ssl.SSLError, ConnectionError, socket.timeout):
                return "http"
    except OSError:
        return "closed"


def serves(marks: int, timeout=5) -> int | None:
    """The app port a served app's driver names on its mark channel (`PORT`, `app.cjs` serve mode), or None: a ready
    line of the project's own names a mark port where no driver answers."""
    try:
        with socket.create_connection(("127.0.0.1", marks), timeout=timeout) as raw:
            raw.sendall(b"PORT\n")
            data = b""
            while b"\n" not in data and len(data) < 64:
                chunk = raw.recv(64)
                if not chunk:
                    break
                data += chunk
        found = json.loads(data.split(b"\n")[0])
    except (OSError, ValueError):
        return None
    port = found.get("port") if isinstance(found, dict) else None
    return port if type(port) is int else None


def main(path="/work/reader.json") -> dict:
    with open(path, encoding="utf-8") as handle:
        config = json.load(handle)
    with contextlib.suppress(OSError):  # the copy is root's: where it stays, it goes with the container
        os.unlink(path)
    if config.get("mode") == "probe":
        return {"origin": probe(int(config["port"]))}
    if config.get("mode") == "marks":
        return {"serves": serves(int(config["marks"]))}
    result = {"loopback_only": loopback_only()}
    api = caller(f"http://127.0.0.1:{int(config['zap_port'])}", config["key"])
    try:
        check(result["loopback_only"], "network")
        read(config, api, result)
        result["passed"] = "report" in result
    except InterruptedError:
        raise
    except Exception as error:  # the line is the only output: a cause by name, never a message
        named = type(error) is ValueError and error.args and error.args[0] in CHECKS
        result.update(passed=False, failure=result.get("failure") or (error.args[0] if named else type(error).__name__))
    finally:
        api("core/action/shutdown", timeout=5)
    return result


if __name__ == "__main__":
    print(json.dumps(main(*sys.argv[1:])), flush=True)
