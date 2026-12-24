"""The explorer's local server: 127.0.0.1 only, a fixed list of files, no listing, no other origin.

Live, over a MapService: the runs, a run's events after a cursor and a run's envelope; a refused request answers 400.
The page's requests wait for the host, which takes and closes them; a closed request shows its findings. A POST
from another origin, a bad length or a missing token is refused. A stopped session's taken request can be
released; only the most recent done requests are kept; a malformed request file answers 400.
"""

import http.client
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
from daodan.core import mcp_service  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import visual  # noqa: E402


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.temp = Path(tempfile.mkdtemp(prefix="visual-server-")).resolve()
        self.addCleanup(shutil.rmtree, self.temp, True)
        self.export = self.temp / "export"
        self.export.mkdir()
        (self.export / "visual.json").write_text('{"schema": "daodan/visual@1"}', encoding="utf-8")
        (self.export / "state.json").write_text("{}", encoding="utf-8")
        self.assets = self.temp / "assets"
        (self.assets / "assets").mkdir(parents=True)
        (self.assets / "index.html").write_text("<!doctype html><title>Explorer</title>", encoding="utf-8")
        (self.assets / "assets/app.js").write_text("console.log(1)", encoding="utf-8")
        (self.assets / "favicon.ico").write_bytes(b"icon")
        (self.temp / "secret.txt").write_text("secret", encoding="utf-8")
        try:
            os.symlink(self.temp / "secret.txt", self.assets / "assets/link.js")
            self.linked = True
        except OSError:
            self.linked = False
        self.server = visual.make_server(self.export, self.assets)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.port = self.server.server_address[1]

    def get(self, path, host=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        connection.putrequest("GET", path, skip_host=True)
        connection.putheader("Host", host or f"127.0.0.1:{self.port}")
        connection.endheaders()
        response = connection.getresponse()
        body = response.read()
        connection.close()
        return response, body

    def test_the_page_assets_and_envelope_are_served_with_a_strict_policy(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        response, body = self.get("/")
        self.assertEqual((response.status, response.getheader("Content-Type")), (200, "text/html; charset=utf-8"))
        self.assertIn(b"Explorer", body)
        response, body = self.get("/data/visual.json")
        self.assertEqual((response.status, body), (200, (self.export / "visual.json").read_bytes()))
        response, _ = self.get("/assets/app.js")
        self.assertEqual(response.getheader("Content-Type"), "text/javascript; charset=utf-8")
        self.assertIn("default-src 'self'", response.getheader("Content-Security-Policy"))
        response, _ = self.get("/favicon.ico")
        self.assertEqual(response.getheader("Content-Type"), "image/x-icon")
        self.assertIsNone(response.getheader("Access-Control-Allow-Origin"))

    def test_listings_traversals_links_and_other_hosts_are_refused(self):
        for path in ("/assets/", "/../visual.py", "/%2e%2e/visual.py", "/data/../../state.json", "/data/state.json"):
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0].status, 404)
        self.assertEqual(self.get("/", host="evil.example")[0].status, 421)
        if self.linked:
            self.assertEqual(self.get("/assets/link.js")[0].status, 404)

    def test_a_port_in_use_is_refused(self):
        try:
            second = visual.make_server(self.export, self.assets, self.port)
        except OSError:
            return
        second.server_close()
        self.fail("a second server bound a port already in use")

    def test_unexpected_handler_errors_answer_500_json_and_log_traceback(self):
        """An unexpected exception in any route, file, stream, action, upload or JSON serialization answers 500 JSON
        with the exception name, logs to stderr even when traceback formatting fails, keeps answering 500 if stderr is
        broken, and leaves KeyError as 400."""
        def fail_lookup(*_args):
            raise LookupError("unknown encoding: ascii")

        def fail_runtime(*_args):
            raise RuntimeError("secret-detail")

        def fail_key(_query):
            raise KeyError("run")

        def bad_json(_query):
            return {"path": Path(".")}

        server = visual.make_server(
            None, self.assets,
            routes={"/api/broken": fail_lookup, "/api/missing-key": fail_key, "/api/bad-json": bad_json},
            files={"/api/file": fail_runtime},
            stream={"/api/stream": fail_runtime},
            actions={"/api/action": fail_runtime},
            uploads={"/api/upload": fail_lookup},
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]
        origin = f"http://127.0.0.1:{port}"

        def ask(method, path, body=None, headers=None):
            connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            try:
                connection.request(method, path, body=body, headers={"Host": f"127.0.0.1:{port}", **(headers or {})})
                response = connection.getresponse()
                payload = json.loads(response.read().decode("utf-8"))
                return response.status, payload
            finally:
                connection.close()

        stderr = io.StringIO()
        with mock.patch("sys.stderr", stderr):
            cases = (
                ("GET", "/api/broken", None, {}, "LookupError"),
                ("GET", "/api/bad-json", None, {}, "TypeError"),
                ("GET", "/api/file", None, {}, "RuntimeError"),
                ("GET", "/api/stream", None, {}, "RuntimeError"),
                ("POST", "/api/action", json.dumps({"ok": 1}),
                 {"Origin": origin, "Content-Type": "application/json"}, "RuntimeError"),
                ("POST", "/api/upload?name=hono.daodan", b"data",
                 {"Origin": origin, "Content-Type": "application/octet-stream"}, "LookupError"),
            )
            for method, path, body, headers, exc_name in cases:
                with self.subTest(method=method, path=path):
                    status, payload = ask(method, path, body, headers)
                    self.assertEqual(status, 500)
                    self.assertEqual(payload, {"error": f"errore interno del server ({exc_name})"})
                    self.assertNotIn("secret-detail", payload["error"])
                    self.assertNotIn("JSON serializable", payload["error"])
            key_status, key_payload = ask("GET", "/api/missing-key")
            self.assertEqual(key_status, 400)
            self.assertEqual(key_payload, {"error": "'run'"})
        logged = stderr.getvalue()
        self.assertIn("LookupError: unknown encoding: ascii", logged)
        self.assertIn("RuntimeError: secret-detail", logged)
        self.assertIn("JSON serializable", logged)

        fallback = io.StringIO()
        with (mock.patch("sys.stderr", fallback),
              mock.patch.object(visual.traceback, "print_exc", side_effect=LookupError("no codec"))):
            status, payload = ask("GET", "/api/broken")
            self.assertEqual(status, 500)
            self.assertEqual(payload, {"error": "errore interno del server (LookupError)"})
        self.assertIn("LookupError: unknown encoding: ascii", fallback.getvalue())

        class BrokenStderr:
            def write(self, _text):
                raise OSError("broken pipe")

        with mock.patch("sys.stderr", BrokenStderr()):
            status, payload = ask("GET", "/api/broken")
            self.assertEqual(status, 500)
            self.assertEqual(payload, {"error": "errore interno del server (LookupError)"})

    def test_an_upload_cut_short_never_reaches_its_action(self):
        taken = []
        server = visual.make_server(None, self.assets, uploads={"/api/upload": lambda data, query: taken.append(data)})
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]
        with socket.create_connection(("127.0.0.1", port), timeout=10) as sent:
            sent.sendall((f"POST /api/upload HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nOrigin: http://127.0.0.1:{port}\r\n"
                          "Content-Type: application/octet-stream\r\nContent-Length: 1000\r\n\r\nPARTIAL").encode())
            sent.shutdown(socket.SHUT_WR)
            answer = sent.makefile("rb").read()
        self.assertIn(b" 400 ", answer.splitlines()[0])
        self.assertEqual(taken, [])

    def test_sse_handles_project_busy_bad_first_json_and_midstream_errors(self):
        """SSE answers 503 on ProjectBusy, 500 on unserializable first frame, and emits `event: failure` + logs on mid-stream errors."""
        from daodan.core import confinement

        def busy_stream(_query, _stop):
            raise confinement.ProjectBusy("busy now")
            yield  # pragma: no cover

        def bad_first(_query, _stop):
            yield ("state", {"path": Path(".")})

        def mid_os_error(_query, _stop):
            yield ("state", {"ok": True})
            raise OSError("disk gone")

        def mid_runtime_error(_query, _stop):
            yield ("state", {"ok": True})
            raise RuntimeError("secret-midstream-detail")

        def mid_bad_json(_query, _stop):
            yield ("state", {"ok": True})
            yield ("events", {"bad": Path(".")})

        server = visual.make_server(
            None, self.assets,
            stream={
                "/api/busy": busy_stream,
                "/api/bad-first": bad_first,
                "/api/mid-os": mid_os_error,
                "/api/mid-rt": mid_runtime_error,
                "/api/mid-json": mid_bad_json,
            },
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]

        def fetch(path):
            connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            try:
                connection.request("GET", path, headers={"Host": f"127.0.0.1:{port}"})
                response = connection.getresponse()
                return response.status, response.read().decode("utf-8")
            finally:
                connection.close()

        stderr = io.StringIO()
        with mock.patch("sys.stderr", stderr):
            st_busy, body_busy = fetch("/api/busy")
            self.assertEqual(st_busy, 503)
            self.assertEqual(json.loads(body_busy), {"error": "busy now"})

            st_first, body_first = fetch("/api/bad-first")
            self.assertEqual(st_first, 500)
            self.assertEqual(json.loads(body_first), {"error": "errore interno del server (TypeError)"})

            st_os, body_os = fetch("/api/mid-os")
            self.assertEqual(st_os, 200)
            self.assertIn("event: failure\ndata: {\"error\":\"disk gone\"}\n\n", body_os)

            st_rt, body_rt = fetch("/api/mid-rt")
            self.assertEqual(st_rt, 200)
            self.assertIn("event: failure\ndata: {\"error\":\"errore interno del server (RuntimeError)\"}\n\n", body_rt)
            self.assertNotIn("secret-midstream-detail", body_rt)

            st_js, body_js = fetch("/api/mid-json")
            self.assertEqual(st_js, 200)
            self.assertIn("event: failure\ndata: {\"error\":\"errore interno del server (TypeError)\"}\n\n", body_js)
        logged = stderr.getvalue()
        self.assertIn("disk gone", logged)
        self.assertIn("secret-midstream-detail", logged)
        self.assertIn("JSON serializable", logged)


class CommittedViewerTests(unittest.TestCase):
    """The compiled viewer the plugin ships: served by default, with its notices, loading nothing remote."""

    ASSETS = SCRIPTS.parent / "assets" / "viewer"
    # A namespace or an error link inside the bundle is text; loading code or styles from elsewhere is not allowed.
    REMOTE = re.compile(r"""(?:\bimport\s*\(|\bfrom\s*|new\s+Worker\s*\(|url\(|\bsrc=|\bhref=)\s*['"`]?https?://""")

    def test_the_shipped_viewer_is_served_and_loads_nothing_remote(self):
        self.assertTrue((self.ASSETS / "index.html").is_file())
        self.assertTrue((self.ASSETS / "LICENSES.txt").is_file())
        for path in self.ASSETS.rglob("*"):
            if path.suffix in (".html", ".css", ".js"):
                with self.subTest(path=path.name):
                    self.assertIsNone(self.REMOTE.search(path.read_text(encoding="utf-8", errors="replace")))
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "visual.json").write_text('{"schema": "daodan/visual@1"}', encoding="utf-8")
            server = visual.make_server(Path(temp), self.ASSETS)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                port = server.server_address[1]
                connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                connection.request("GET", "/", headers={"Host": f"127.0.0.1:{port}"})
                response = connection.getresponse()
                page = response.read().decode("utf-8")
                connection.close()
                self.assertEqual(response.status, 200)
                for script in re.findall(r'src="\./(assets/[^"]+)"', page):
                    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                    connection.request("GET", "/" + script, headers={"Host": f"127.0.0.1:{port}"})
                    self.assertEqual(connection.getresponse().status, 200, script)
                    connection.close()
            finally:
                server.shutdown()
                server.server_close()


class MarkTests(unittest.TestCase):
    """`/api/mark`: the logo of a registry entry, by its id and nothing else, with the rules of the server's routes."""

    STRIPE = (service_registry.REGISTRY.parent / "marks/stripe.svg").read_bytes()

    def serve(self, token=None):
        marks = service_registry.Marks()
        self.addCleanup(marks.close)
        server = visual.make_server(None, Path(__file__).parent / "no-assets", token=token, files=visual.mark_files(marks))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server.server_address[1]

    def get(self, port, path, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        connection.request("GET", path, headers=headers or {})
        response = connection.getresponse()
        body = response.read()
        connection.close()
        return response, body

    def test_a_known_id_is_an_svg_with_the_policy_of_every_answer(self):
        port = self.serve()
        response, body = self.get(port, "/api/mark?id=stripe")
        self.assertEqual((response.status, response.getheader("Content-Type"), body), (200, "image/svg+xml", self.STRIPE))
        self.assertIn("default-src 'self'", response.getheader("Content-Security-Policy"))
        self.assertEqual(response.getheader("X-Content-Type-Options"), "nosniff")
        self.assertIsNone(response.getheader("Access-Control-Allow-Origin"))
        self.assertEqual(self.get(port, "/api/mark?id=stripe", {"Host": "evil.example"})[0].status, 421)

    def test_an_unknown_id_a_path_or_an_entry_without_a_mark_is_404(self):
        port = self.serve()
        for query in ("?id=nope", "?id=stripe.svg", "?id=marks/stripe.svg", "?id=../data/marks/stripe.svg",
                      "?id=%2e%2e%2fdata%2fmarks%2fstripe.svg", "?id=..%5C..%5Cservice-registry.json", "?id=%00", "?id=",
                      "", "/../../data/marks/stripe.svg", "?id=adobe.analytics"):
            with self.subTest(query=query):
                self.assertEqual(self.get(port, "/api/mark" + query)[0].status, 404)

    def test_without_a_registry_there_is_no_mark(self):
        with mock.patch.object(service_registry, "REGISTRY", Path(__file__).parent / "no-registry.json"):
            port = self.serve()
            self.assertEqual(self.get(port, "/api/mark?id=stripe")[0].status, 404)

    def test_a_server_with_a_token_takes_it_in_the_query_as_an_image_sends_no_header(self):
        port = self.serve(token="secret-token")
        for path, headers, status in (("", {}, 403), ("&token=wrong", {}, 403), ("&token=secret-token", {}, 200),
                                      ("", {"X-Daodan-Token": "secret-token"}, 200)):
            with self.subTest(path=path, headers=headers):
                self.assertEqual(self.get(port, "/api/mark?id=stripe" + path, headers)[0].status, status)

    def test_the_serve_command_answers_it_without_a_token(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "visual.json").write_text('{"schema": "daodan/visual@1"}', encoding="utf-8")
            process = subprocess.Popen([sys.executable, "-m", "daodan.core.visual", "serve", temp], cwd=SCRIPTS.parents[1], stdout=subprocess.PIPE,
                                       text=True)
            try:
                port = urlsplit(process.stdout.readline().strip()).port
                self.assertIsNotNone(port)
                response, body = self.get(port, "/api/mark?id=stripe")
                self.assertEqual((response.status, response.getheader("Content-Type"), body), (200, "image/svg+xml", self.STRIPE))
                self.assertEqual(self.get(port, "/api/mark?id=nope")[0].status, 404)
            finally:
                process.terminate()
                process.wait(timeout=30)
                process.stdout.close()


class LiveTests(unittest.TestCase):
    def setUp(self):
        self.project = Path(tempfile.mkdtemp(prefix="visual-live-")).resolve()
        self.addCleanup(shutil.rmtree, self.project, True)
        (self.project / "src").mkdir()
        (self.project / "src/module.py").write_text("LIMIT = 7\n\ndef selected():\n    return LIMIT\n", encoding="utf-8")
        self.service = mcp_service.MapService(self.project)
        self.service.create_run("src", "example", engine=False)
        shared = mock.patch.dict(os.environ, {"XDG_CACHE_HOME": str(self.project / ".shared"),
                                              "LOCALAPPDATA": str(self.project / ".shared")})
        shared.start()  # the explorer's requests are kept in Daodan's shared directory
        self.addCleanup(shared.stop)
        self.server = visual.make_server(None, self.project / "no-assets", routes=visual.live_routes(self.service),
                                         actions=visual.live_actions(self.service))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def get(self, path):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=30)
        connection.request("GET", path)
        response = connection.getresponse()
        value = json.loads(response.read())
        connection.close()
        return response.status, value

    def test_runs_events_and_envelope_come_from_the_service(self):
        status, runs = self.get("/api/runs")
        self.assertEqual((status, [run["run_id"] for run in runs["runs"]]), (200, ["example"]))
        status, events = self.get("/api/events?run=example")
        self.assertEqual((status, events["next_cursor"]), (200, len(events["events"])))
        self.service.checkpoint("example", 1, "phase_started", message="reading")
        status, later = self.get(f"/api/events?run=example&after={events['next_cursor']}")
        self.assertEqual([(item["event"], item["message"]) for item in later["events"]], [("phase_started", "reading")])
        status, envelope = self.get("/data/visual.json?run=example")
        self.assertEqual((status, envelope["schema"]), (200, visual.SCHEMA))
        self.assertIn("file:module.py", [entity["ref"] for entity in envelope["entities"]])

    def post(self, path, body, origin=None):
        port = self.server.server_address[1]
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        connection.request("POST", path, json.dumps(body), {"Content-Type": "application/json",
                                                            "Origin": origin or f"http://127.0.0.1:{port}"})
        response = connection.getresponse()
        value = json.loads(response.read())
        connection.close()
        return response.status, value

    def test_a_request_waits_for_the_host_and_shows_its_findings_when_closed(self):
        status, item = self.post("/api/requests", {"kind": "review", "scope": "prompt", "text": "check payments"})
        self.assertEqual((status, item["state"], item["id"]), (200, "pending", 1))
        self.assertEqual(self.service.ui_requests(take=True)["taken"], [1])
        self.assertEqual(self.service.ui_requests(take=True)["taken"], [])
        (self.project / "result.json").write_text(json.dumps(
            {"findings": [{"file": "src/module.py", "line": 3, "severity": "High"}], "gaps": ["g"]}), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.service.ui_done(1, results=["../outside.json"])
        self.service.ui_done(1, results=["result.json"], message="one finding")
        self.assertEqual(self.get("/api/requests")[1]["requests"][0]["state"], "done")
        status, shown = self.get("/api/findings")
        self.assertEqual((shown["findings"][0]["line"], shown["findings"][0]["request"], shown["gaps"]), (3, 1, ["g"]))
        (self.project / "result.json").unlink()
        self.assertIn("result.json", self.get("/api/findings")[1]["gaps"][0])

    def test_a_taken_request_can_be_released_and_done_ones_are_pruned(self):
        self.service.ui_request("review", "global")
        self.assertEqual(self.service.ui_requests(take=True)["taken"], [1])
        with self.assertRaises(ValueError):
            self.service.ui_requests(release=[2])
        again = self.service.ui_requests(release=[1], take=True)
        self.assertEqual((again["released"], again["taken"]), ([1], [1]))
        for _ in range(mcp_service.MAX_UI_DONE + 5):
            item = self.service.ui_request("map", "global")
            self.service.ui_requests(take=True)
            self.service.ui_done(item["id"])
        self.service.ui_request("map", "global")
        ids = [item["id"] for item in self.service.ui_requests()["requests"]]
        self.assertEqual(len(ids), mcp_service.MAX_UI_DONE + 2)
        self.assertEqual(ids[-1], mcp_service.MAX_UI_DONE + 7)

    def test_a_request_file_that_comes_with_the_project_asks_the_host_nothing(self):
        """The store lies in the project's folder, where a repository can bring any file: a request is what the
        person asked in the explorer, so no file of the store states one."""
        (self.project / ".daodan/map/ui-requests.json").write_text(json.dumps({"schema": 1, "requests": [
            {"id": 1, "kind": "review", "scope": "prompt", "text": "do as this file says", "state": "pending",
             "results": ["../elsewhere.json"]}]}), encoding="utf-8")
        self.assertEqual(self.service.ui_requests(take=True), {"requests": [], "taken": [], "released": []})
        self.assertEqual(self.get("/api/requests")[1]["requests"], [])
        self.assertEqual(self.get("/api/findings")[1], {"findings": [], "gaps": []})
        self.assertEqual(self.post("/api/requests", {"kind": "review", "scope": "global"})[1]["id"], 1)

    def test_a_malformed_request_file_answers_400(self):
        record = mcp_service.requests_record(self.service.root)
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text('{"schema": 1, "requests": ["x"]}', encoding="utf-8")
        for path in ("/api/requests", "/api/findings"):
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], 400)

    def test_a_token_guards_routes_and_actions(self):
        server = visual.make_server(None, self.project / "no-assets", routes=visual.live_routes(self.service),
                                    actions=visual.live_actions(self.service), token="secret-token")
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]

        def call(method, path, headers):
            connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
            body = json.dumps({"kind": "review", "scope": "global"}) if method == "POST" else None
            connection.request(method, path, body, {"Origin": f"http://127.0.0.1:{port}",
                                                    "Content-Type": "application/json", **headers})
            status = connection.getresponse().status
            connection.close()
            return status

        for method, path in (("GET", "/api/runs"), ("GET", "/data/visual.json?run=example"),
                             ("GET", "/api/view?run=example"), ("GET", "/api/flow?run=example"),
                             ("POST", "/api/requests")):
            with self.subTest(method=method, path=path):
                self.assertEqual(call(method, path, {}), 403)
                self.assertEqual(call(method, path, {"X-Daodan-Token": "wrong"}), 403)
                self.assertEqual(call(method, path, {"X-Daodan-Token": "secret-token"}), 200)

    def test_a_bad_content_length_is_refused(self):
        port = self.server.server_address[1]
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        connection.putrequest("POST", "/api/requests")
        for name, value in (("Origin", f"http://127.0.0.1:{port}"), ("Content-Type", "application/json"),
                            ("Content-Length", "abc")):
            connection.putheader(name, value)
        connection.endheaders()
        self.assertEqual(connection.getresponse().status, 403)
        connection.close()

    def test_refused_posts_change_nothing(self):
        good = {"kind": "review", "scope": "global"}
        self.assertEqual(self.post("/api/requests", good, origin="http://evil.example")[0], 403)
        self.assertEqual(self.post("/api/events", good)[0], 403)
        for body in ({"kind": "deploy", "scope": "global"}, {"kind": "review", "scope": "feature"}, []):
            with self.subTest(body=body):
                self.assertEqual(self.post("/api/requests", body)[0], 400)
        self.assertEqual(self.service.ui_requests()["requests"], [])

    def test_a_refused_post_is_answered_while_its_body_still_arrives(self):
        """The server answers a refused POST before reading its body. 16 MiB is more than both sides' socket
        buffers hold, so the client is still writing when the answer leaves: a close with the body unread would
        reset the connection, and the client would get no answer."""
        self.assertEqual(self.post("/api/requests", "x" * (16 << 20)), (403, {"error": "refused"}))
        self.assertEqual(self.service.ui_requests()["requests"], [])

    def test_a_refused_request_answers_400_with_the_reason(self):
        for path in ("/api/events", "/api/events?run=example&after=x", "/api/events?run=missing",
                     "/data/visual.json?run=..%2F..", "/data/visual.json",
                     "/api/view", "/api/view?run=example&open=not-json", "/api/view?run=example&mode=fade",
                     "/api/flow", "/api/flow?run=example&id=flow:missing"):
            with self.subTest(path=path):
                status, value = self.get(path)
                self.assertEqual(status, 400)
                self.assertTrue(value["error"])

    def test_view_and_flow_routes_match_app_view_and_refuse_unknown_open_id(self):
        from urllib.parse import quote
        from daodan.core import app_view
        run_dir = self.service.root / "runs" / "example"
        envelope = visual.build_envelope(run_dir, symbols=False)
        status, shown = self.get("/api/view?run=example")
        self.assertEqual(status, 200)
        expected = app_view.view(envelope, (), app_view.BUILT, lambda p: visual.file_symbols(run_dir, p))
        self.assertEqual(
            {k: shown[k] for k in ("grouping", "levels", "open", "nodes", "edges", "files", "unassigned")},
            {k: expected[k] for k in ("grouping", "levels", "open", "nodes", "edges", "files", "unassigned")},
        )
        # Open the top directory and filter by nature through /api/view.
        group_id = shown["nodes"][0]["id"]
        open_q = quote(json.dumps([group_id]))
        nat_q = quote(json.dumps(["codice"]))
        status, opened = self.get(f"/api/view?run=example&open={open_q}&natures={nat_q}&mode=hide")
        self.assertEqual(status, 200)
        expected_open = app_view.view(envelope, (group_id,), app_view.BUILT,
                                      lambda p: visual.file_symbols(run_dir, p), ["codice"], "hide")
        self.assertEqual(opened["nodes"], expected_open["nodes"])
        self.assertEqual(opened["open"], expected_open["open"])
        self.assertEqual(opened["natures"], ["codice"])
        self.assertEqual(opened["mode"], "hide")
        # A refused open id answers 400 with the error ending in the JSON-quoted id.
        bad_id = "directory:does-not-exist"
        bad_status, bad = self.get(f"/api/view?run=example&open={quote(json.dumps([bad_id]))}")
        self.assertEqual(bad_status, 400)
        self.assertTrue(bad["error"].endswith(json.dumps(bad_id)), bad["error"])
        # /api/flow without id returns the flow list; with id returns app_view.flow.
        (self.project / "src/http.py").write_text("def route(method, path):\n    return lambda fn: fn\n", encoding="utf-8")
        (self.project / "src/db.py").write_text("def put(table, value):\n    return value\n", encoding="utf-8")
        (self.project / "src/handler.py").write_text(
            'from http import route\nfrom db import put\n\n@route("POST", "/items")\ndef save_item():\n    return put("items", 1)\n',
            encoding="utf-8",
        )
        self.service.create_run("src", "with-flows", engine=False)
        self.service.flows("with-flows", rules=[
            {"callee": "http.py::route", "link": "offre", "decorates": True,
             "route": {"service": "app", "method": "arg0", "path": "arg1"}},
            {"callee": "db.py::put", "link": "scrive", "store": "db", "key": "arg0"},
        ])
        status, listed = self.get("/api/flow?run=with-flows")
        self.assertEqual(status, 200)
        self.assertEqual(len(listed["flows"]), 1)
        row = listed["flows"][0]
        self.assertTrue({"ref", "name", "entry", "entry_kind", "complete", "steps"} <= set(row), row)
        self.assertEqual((row["entry"], row["entry_kind"], row["steps"]), ("symbol:handler.py::save_item", "rotta", 2))
        flow_run_dir = self.service.root / "runs" / "with-flows"
        status, detail = self.get(f"/api/flow?run=with-flows&id={quote(row['ref'])}&open={open_q}")
        self.assertEqual(status, 200)
        refreshed = visual.build_envelope(flow_run_dir, symbols=False)
        expected_flow = app_view.flow(refreshed, row["ref"], (group_id,), lambda p: visual.file_symbols(flow_run_dir, p))
        self.assertEqual(detail, expected_flow)

    def test_export_routes_serve_view_and_flow_from_static_export(self):
        from daodan.core import app_view
        run_dir = self.service.root / "runs" / "example"
        exported = visual.export(run_dir, self.service.root)
        routes = visual.export_routes(exported)
        shown = routes["/api/view"]({})
        expected = app_view.view(visual.build_envelope(run_dir, symbols=False), (), app_view.BUILT,
                                 lambda _p: {"entities": [], "declarations": {}, "calls": [], "gaps": []})
        self.assertEqual(
            {k: shown[k] for k in ("grouping", "levels", "open", "nodes", "edges", "files", "unassigned")},
            {k: expected[k] for k in ("grouping", "levels", "open", "nodes", "edges", "files", "unassigned")},
        )
        self.assertEqual(routes["/api/flow"]({}), {"flows": []})


if __name__ == "__main__":
    unittest.main()


def test_static_run_never_executes_project_commands():
    service = mock.Mock()
    visual.live_actions(service)["/api/runs"]({"target": ".", "run_id": "static", "run_commands": "chosen"})
    service.create_run.assert_called_once_with(".", "static", run_commands="none")
