"""The scanner holding a synthetic HAR while Modal takes a disk snapshot; the next boot looks for what it left."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import handoff
import scanner

STATE = Path("/opt/probe/scan-state.json")
POOL = Path("/opt/probe/pool")  # the recordings' tmpfs, as in handoff.measure
WATCHED = ("/tmp", "/var/tmp")


def har(marker):
    """One recorded exchange that carries the marker in its query, a header and its body."""
    text = {"mimeType": "text/plain", "size": len(marker), "text": marker}
    entry = {"startedDateTime": "2026-01-01T00:00:00.000Z", "time": 1, "cache": {},
             "timings": {"send": 0, "wait": 1, "receive": 0},
             "request": {"method": "GET", "url": f"http://127.0.0.1:3000/?q={marker}", "httpVersion": "HTTP/1.1",
                         "headers": [], "queryString": [{"name": "q", "value": marker}], "cookies": [],
                         "headersSize": -1, "bodySize": 0},
             "response": {"status": 200, "statusText": "OK", "httpVersion": "HTTP/1.1", "redirectURL": "",
                          "headers": [{"name": "X-Test", "value": marker}], "cookies": [], "content": text,
                          "headersSize": -1, "bodySize": len(marker)}}
    return json.dumps({"log": {"version": "1.2", "creator": {"name": "boot_scan", "version": "1"}, "entries": [entry]}})


def before(boot, result):
    STATE.write_text(json.dumps([boot, {path: sorted(os.listdir(path)) for path in WATCHED}]))
    with handoff.private_staging(POOL, result), handoff.private_run(POOL) as run:
        (run / "1.har").write_text(har(os.environ["Z1_BOOT_MARKER"]))

        def hold():  # ZAP has imported the HAR and waits: the host takes the snapshot now
            print(json.dumps({"scanning": True}), file=sys.__stdout__, flush=True)
            time.sleep(600)

        scanner.trial("import", run, hold)
    raise RuntimeError("scan ended before interruption")


def after(boot, result):
    previous, listed = json.loads(STATE.read_text())
    result["new_boot"] = bool(previous and boot and previous != boot)
    result["recordings_gone"] = POOL.is_dir() and not any(POOL.iterdir())
    # Every regular file of the restored disk, read without its mounts (`-xdev`), for the marker the host kept.
    files = subprocess.run(["find", "/", "-xdev", "-type", "f", "-print0"], capture_output=True, timeout=300).stdout
    found = subprocess.run(["xargs", "-0", "grep", "-lsF", "--", os.environ["Z1_BOOT_MARKER"]], input=files,
                           capture_output=True, timeout=400).stdout
    result["marker_absent"] = not found
    for path in WATCHED:
        result[path.strip("/").replace("/", "_") + "_unchanged"] = sorted(os.listdir(path)) == listed[path]
