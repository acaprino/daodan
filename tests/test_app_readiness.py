"""When a start is ready (`app.cjs`, `waitReady`): a process that serves HTTP is ready whatever its root answers, unless
the answer says nothing serves behind it yet (502, 503, 504); a start that keeps printing keeps its time up to the
limit, and a silent one gives way after the quiet window.

It starts code, so it runs only on Modal:

    python tests/modal_pytest.py tests/test_app_readiness.py -q
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "daodan/core/dynamic/app.cjs"

pytestmark = pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="starts code: Modal only")

HARNESS = """
const { startApp, waitReady, stopApp } = require(process.argv[2]);
const [command, port, limit, http, quiet] = process.argv.slice(3);
(async () => {
  const app = startApp(process.cwd(), command), started = Date.now();
  const ready = await waitReady(app, Number(port), Number(limit), http === '1', Number(quiet));
  const seconds = (Date.now() - started) / 1000;
  if (!app.ended) await stopApp(app, Number(port));
  console.log(JSON.stringify({ state: ready.state, seconds }));
})().then(() => process.exit(0), error => { console.error(error); process.exit(1); });
"""


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def wait(tmp_path: Path, server: str, *, limit: int, http: bool = False, quiet: int = 0) -> dict:
    port = free_port()
    (tmp_path / "server.js").write_text(server.replace("PORT", str(port)), encoding="utf-8")
    (tmp_path / "harness.cjs").write_text(HARNESS, encoding="utf-8")
    done = subprocess.run(["node", "harness.cjs", str(APP), "node server.js", str(port), str(limit), "1" if http else "0",
                           str(quiet)], cwd=tmp_path, capture_output=True, text=True, timeout=limit + 60)
    assert done.returncode == 0, done.stderr[-1500:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def answering(status: int) -> str:
    return ("require('http').createServer((req, res) => { res.statusCode = %d; res.end('x'); })"
            ".listen(PORT, '127.0.0.1');\n" % status)


@pytest.mark.parametrize("status", [200, 404, 500])
def test_a_process_that_answers_http_is_ready_whatever_its_root_says(tmp_path, status):
    assert wait(tmp_path, answering(status), limit=10, http=True)["state"] == "ready"


@pytest.mark.parametrize("status", [502, 503, 504])
def test_a_gateway_or_unavailable_answer_is_not_ready(tmp_path, status):
    assert wait(tmp_path, answering(status), limit=4, http=True)["state"] == "not_ready"


# prints every 300 ms for 6 s, then listens: a build before the server
TALKATIVE = ("const t = setInterval(() => console.log('compiling'), 300);\n"
             "setTimeout(() => { clearInterval(t); require('net').createServer().listen(PORT, '127.0.0.1'); }, 6000);\n")
# prints once, then listens after 6 s of silence
SILENT = ("console.log('starting');\n"
          "setTimeout(() => require('net').createServer().listen(PORT, '127.0.0.1'), 6000);\n")


def test_a_start_that_keeps_printing_keeps_its_time_past_the_quiet_window(tmp_path):
    assert wait(tmp_path, TALKATIVE, limit=20, quiet=2)["state"] == "ready"


def test_a_silent_start_gives_way_after_the_quiet_window_not_at_the_limit(tmp_path):
    found = wait(tmp_path, SILENT, limit=20, quiet=2)
    assert found["state"] != "ready" and found["seconds"] < 5, found


def test_without_a_quiet_window_the_limit_alone_holds(tmp_path):
    assert wait(tmp_path, SILENT, limit=20)["state"] == "ready"
