"""The passive visit behind ZAP after the execution (`dynamic.passive_run`), with the engine's phases as doubles."""
from __future__ import annotations

import io
import json
import sys
import tarfile
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from daodan.core import container  # noqa: E402
from daodan.core.dynamic import passive_run, zap  # noqa: E402

KEY, SECRET = "k" * 64, "s" * 64
ROWS = [["GET", "http://localhost:8080/", 200]]


class Phases:
    """`container.phase` as a double: what each phase saw, and what the browser and the reader leave."""

    def __init__(self, out: Path, origin="http", browser_exit=0, digest=None, report=None, error=None):
        self.out, self.origin, self.browser_exit, self.error = out, origin, browser_exit, error
        self.digest = digest if digest is not None else ["d1"]
        self.report = report if report is not None else {"version": "2.17.1", "coverage": "complete", "alerts": []}
        self.seen: list[dict] = []

    def __call__(self, engine, name, **kw):
        files = {}
        if kw.get("copy"):
            with tarfile.open(kw["copy"]) as bundle:
                files = {m.name: bundle.extractfile(m).read() for m in bundle.getmembers() if m.isfile()}
        self.seen.append({"name": name, "files": files, **kw})
        if self.error and name.startswith(self.error):
            raise RuntimeError("the engine refused")
        log = self.out / f"{name}.log"
        if name.startswith("probe"):
            log.write_text(json.dumps({"origin": self.origin}) + "\n", encoding="utf-8")
        elif name.startswith("browser"):
            inside = self.out / "passive"
            inside.mkdir(exist_ok=True)
            pages = [{"url": "http://localhost:8080/a?x=1", "controls": [
                {"role": "button", "name": "Go", "requests": [{"method": "GET", "url": "http://localhost:8080/api"}]}]}]
            behind = "DAODAN_ZAP_PROXY" in kw["env"]
            (inside / "explore-0.json").write_text(json.dumps(
                {"pages": pages, **({"passive": {"digest": ["d1"], "reads": []}} if behind else {})}), encoding="utf-8")
            (inside / "app-0.json").write_text('{"state": "ready"}', encoding="utf-8")
            return {"exit_code": self.browser_exit, "log": str(log)}
        elif name.startswith("reader"):
            log.write_text(json.dumps({"passed": True, "report": self.report, "digest": self.digest}) + "\n",
                           encoding="utf-8")
        return {"exit_code": 0, "log": str(log)}

    def named(self, prefix):
        return [one for one in self.seen if one["name"].startswith(prefix)]


def visit(tmp_path, phases, *, cause=None, killed=0, marked=True, supported=True):
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)
    (out / "execute.log").write_text("DAODAN-PASSIVE 0\n" if marked else "", encoding="utf-8")
    run = {"engine": container.Engine("daodan-kiri@x", ("kiri",)), "network": "container:pod", "out_dir": out,
           "services": [{"name": "daodan-app-0", "host": "web"}], "rows": [{"outcome": "ready", "ports": ["8080"]}],
           "boxes": ["daodan-svc-t-0"], "egress": "http://proxy:3128", "limits": {"memory": 2**30, "pids": 99}}
    routed = []

    @contextmanager
    def route(engine, **kw):
        routed.append(kw)
        yield {"cause": cause} if cause else {"router": "container:router", "scanner": "zap-box", "key": KEY}

    with mock.patch.object(container, "phase", phases), mock.patch.object(container, "pin"), \
            mock.patch.object(zap, "supported", return_value=supported), mock.patch.object(zap, "route", route), \
            mock.patch.object(zap, "killed", return_value=killed), \
            mock.patch.object(passive_run, "browser_copy", side_effect=lambda target, secret: fake_copy(target, secret)), \
            mock.patch.object(passive_run.passive_route, "admitted", return_value={
                "port": 8080, "authorities": ["localhost:8080"], "links": [], "limits": []}), \
            mock.patch.object(passive_run.secrets, "token_hex", return_value=SECRET):
        assert passive_run.Visits({0: {"port": 8080, "seeds": []}}, 30)(run) == {}
    written = out / "out" / "passive-0.json"
    return (json.loads(written.read_text(encoding="utf-8")) if written.exists() else None), routed


def fake_copy(target, secret):
    with tarfile.open(target, "w") as bundle:
        if secret is not None:
            data = secret.encode()
            entry = tarfile.TarInfo("work/secret")
            entry.size = len(data)
            bundle.addfile(entry, io.BytesIO(data))
    return target


def test_a_complete_visit_keeps_the_key_in_the_reader_and_the_secret_in_a_file(tmp_path):
    phases = Phases(tmp_path / "out")
    verdict, routed = visit(tmp_path, phases)
    assert verdict == {"passive": {"version": "2.17.1", "coverage": "complete", "alerts": []}}
    [browser], [reader] = phases.named("browser"), phases.named("reader")
    assert browser["network"] == "container:router" and not browser.get("volumes")
    assert browser["env"]["DAODAN_ZAP_SECRET_FILE"] == "/work/secret" and browser["files"]["work/secret"] == SECRET.encode()
    assert KEY not in json.dumps(browser, default=str) and SECRET not in json.dumps(browser["env"])
    config = json.loads(reader["files"]["work/reader.json"])
    assert config["key"] == KEY and config["secret"] == SECRET and config["paths"] == ["/a", "/api"]
    assert reader["network"] == "container:zap-box" and KEY not in json.dumps(reader["command"] + [reader["env"]])
    assert routed[0]["port"] == 8080 and routed[0]["boxes"] == ["daodan-svc-t-0"]
    back = tmp_path / "out" / "out"
    assert (back / "explore-0.json").exists() and (back / "app-0.json").exists()
    assert not (tmp_path / "out" / "passive").exists() and not (tmp_path / "out" / "reader-0.log").exists()


@pytest.mark.parametrize("phases_given,killed,detail", [
    ({"digest": ["d2"]}, 0, "differ"),
    ({"report": {"version": "2.17.1", "coverage": "passive_scan_not_finished", "alerts": []}}, 0, "differ"),
    ({}, 1, "memory limit"),
])
def test_unequal_exchanges_a_queue_not_drained_or_a_kill_leave_the_scan_not_finished(tmp_path, phases_given, killed,
                                                                                      detail):
    verdict, _ = visit(tmp_path, Phases(tmp_path / "out", **phases_given), killed=killed)
    assert verdict["passive"]["coverage"] == "passive_scan_not_finished" and detail in verdict["passive"]["detail"]


@pytest.mark.parametrize("given,cause", [
    ({"cause": "setup: Leftover"}, "setup"), ({"origin": "https"}, "HTTPS"), ({"origin": "closed"}, "did not answer"),
    ({"supported": False}, "Kiri on Linux")])
def test_a_route_that_cannot_be_laid_makes_one_ordinary_visit_and_says_not_started(tmp_path, given, cause):
    phases = Phases(tmp_path / "out", origin=given.get("origin", "http"))
    verdict, _ = visit(tmp_path, phases, cause=given.get("cause"), supported=given.get("supported", True))
    assert verdict["gap"] == "passive_scan_not_started" and cause in verdict["detail"]
    [browser] = phases.named("browser")
    assert browser["network"] == "container:pod" and browser["env"]["HTTP_PROXY"] == "http://proxy:3128"
    assert "DAODAN_ZAP_PROXY" not in browser["env"] and "work/secret" not in browser["files"]
    assert not phases.named("reader")


def test_a_browser_that_fails_behind_zap_or_an_engine_error_is_never_a_clean_scan(tmp_path):
    verdict, _ = visit(tmp_path, Phases(tmp_path / "out", browser_exit=1))
    assert verdict == {"gap": "passive_scan_not_finished", "detail": "the browser behind ZAP did not finish"}
    verdict, _ = visit(tmp_path, Phases(tmp_path / "out", error="reader"))
    assert verdict == {"gap": "passive_scan_not_started", "detail": "RuntimeError"}


def test_an_app_whose_turn_never_came_gets_no_visit(tmp_path):
    phases = Phases(tmp_path / "out")
    assert visit(tmp_path, phases, marked=False)[0] is None and not phases.seen
