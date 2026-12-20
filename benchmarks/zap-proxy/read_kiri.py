"""Trusted Kiri reader, for the three synthetic responses only. Emit counts, never API payloads."""
import json
import os
import socket
import sys
import time
import traceback
import urllib.request
from pathlib import Path

import modal_probe as probe


def check(condition, name):
    if not condition:
        raise ValueError(name)


def connected(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=2):
            return True
    except ConnectionRefusedError:
        return False


def local_control(ports=(3000, 8090, 8091)):
    private = ("/tmp/key", "/tmp/zap.log", "/tmp/session", "/tmp/haproxy.cfg",
               "/to-app", "/to-zap", "/to-gate", "/var/run/docker.sock", "/run/kiri.sock")
    hidden = "FIXTURE_KEY" not in os.environ and Path(__file__).is_file()
    for path in private:
        try:
            os.lstat(path)
            hidden = False
        except FileNotFoundError:
            pass
    return {"open": [port for port in ports if connected(port)],
            "private": hidden, "namespace": os.readlink("/proc/self/ns/net")}


def har_entries(path):
    check(not path.is_symlink() and path.is_file(), "member")
    stat = path.stat()
    check(stat.st_nlink == 1 and 0 < stat.st_size < 4 * 2**20, "size")
    return json.loads(path.read_bytes())["log"]["entries"]


def read_har(folder):
    path = folder / "app.har"
    check(list(folder.iterdir()) == [path], "member")
    entries = har_entries(path)
    check([(e["request"]["method"], e["request"]["url"]) for e in entries] ==
          [("GET", url) for url in probe.HAR_URLS], "capture")
    check([e["response"]["status"] for e in entries] == [200, 200, 500], "response")
    return path


def loopback_only():
    check([name for _, name in socket.if_nameindex() if
           int((Path("/sys/class/net") / name / "flags").read_text(), 16) & 1] == ["lo"], "network")


def read(mode, result):
    if mode != "offline":
        with urllib.request.urlopen(probe.APP + "/counts", timeout=5) as response:
            paths, control = json.load(response)
            check(paths == list(probe.HAR_PATHS), "fixture")
            if mode in ("proxy", "isolated"):
                result["app_control"] = control
                result["namespace"] = os.readlink("/proc/self/ns/net")
        result["served"] = len(probe.HAR_PATHS)
    if mode == "direct":
        return
    probe.KEY = os.environ["FIXTURE_KEY"]
    until = time.monotonic() + probe.READY
    while time.monotonic() < until:
        if probe.api("core/view/version").get("json", {}).get("version") == probe.ZAP_VERSION:
            break
        time.sleep(0.5)
    else:
        raise ValueError("version")
    check(probe.api("core/view/version", key=False)["status"] != 200, "key")
    result["key_required"] = True
    if mode in ("offline", "isolated"):
        loopback_only()
        result["loopback_only"] = True
    if mode == "isolated":
        result["router_closed"] = not connected(8091)
    if mode == "offline":
        folder = Path("/recordings")
        check(bool(os.statvfs(folder).f_flag & os.ST_RDONLY), "mount")
        path = read_har(folder)
        result["read_only"] = True
        reply = probe.api("exim/action/importHar", filePath=str(path), sendRequests="false")
        check(reply.get("json", {}).get("Result") == "OK", "import")
    empty = 0
    until = time.monotonic() + probe.SCAN
    while empty < 2 and time.monotonic() < until:
        time.sleep(1)
        left = int(probe.api("pscan/view/recordsToScan")["json"]["recordsToScan"])
        empty = 0 if left else empty + 1
    check(empty == 2, "queue")
    history = probe.api("core/view/messages")["json"]["messages"]
    result["messages"] = sum(int(item["type"]) != 0 for item in history)
    tree = set(probe.api("core/view/urls")["json"]["urls"])
    check(tree - {probe.APP} == set(probe.HAR_URLS), "origins")
    for url in probe.HAR_URLS:
        rows = probe.api("core/view/messages", baseurl=url)["json"]["messages"]
        check(sum(int(row["type"]) != 0 for row in rows) == 1, "multiplicity")
    check(result["messages"] == 3, "history")
    alerts = probe.api("alert/view/alerts")["json"]["alerts"]
    pairs = sorted({(row["url"], str(row["pluginId"])) for row in alerts})
    expected = json.loads(Path("reference.json").read_bytes())["pairs"]
    result.update(pairs=len(pairs), queue_left=left)
    check(len(expected) == 10 and [list(row) for row in pairs] == sorted(expected), "pairs")
    probe.api("core/action/shutdown")


if __name__ == "__main__":
    data = {}
    try:
        read(sys.argv[1], data)
        data["passed"] = True
    except Exception as error:
        frames = traceback.extract_tb(error.__traceback__)
        data["failure"] = type(error).__name__
        data["line"] = frames[-1].lineno if frames else 0
    print(json.dumps(data))
