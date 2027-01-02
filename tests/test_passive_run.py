"""The passive visit behind ZAP after the execution (`dynamic.passive_run`), with the engine's phases as doubles."""
from __future__ import annotations

import io
import json
import sys
import tarfile
import time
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

    def __init__(self, out: Path, origin="http", browser_exit=0, digest=None, report=None, error=None, lost=0):
        self.out, self.origin, self.browser_exit, self.error = out, origin, browser_exit, error
        self.lost = lost  # how many checks of a mark port time out first
        self.digest = digest if digest is not None else ["d1"]
        self.report = report if report is not None else {"version": "2.17.1", "coverage": "complete", "alerts": []}
        self.seen: list[dict] = []

    def __call__(self, engine, name, **kw):
        files = {}
        if kw.get("copy"):
            with tarfile.open(kw["copy"]) as bundle:
                files = {m.name: bundle.extractfile(m).read() for m in bundle.getmembers() if m.isfile()}
        # `resolver`: what the real phase adds to its create line for that network (`container.resolver`)
        self.seen.append({"name": name, "files": files, "resolver": container.resolver(kw["network"]), **kw})
        if self.error and name.startswith(self.error):
            raise RuntimeError("the engine refused")
        log = self.out / f"{name}.log"
        if name.startswith("probe"):
            log.write_text(json.dumps({"origin": self.origin}) + "\n", encoding="utf-8")
        elif name.startswith("marks"):  # only the driver's mark port names the app's port
            if self.lost:
                self.lost -= 1
                return {"exit_code": None, "outcome": "timeout", "log": str(log)}
            marks = json.loads(files["work/reader.json"])["marks"]
            log.write_text(json.dumps({"serves": 8080 if marks == 40001 else None}) + "\n", encoding="utf-8")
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


PEAK = 700 * 2**20  # ZAP's peak as the kernel gives it (`zap.peak`)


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

    # the pod's network has the run's proxy as its resolver, as `container.run` leaves it for whoever joins the pod
    with mock.patch.object(container, "phase", phases), mock.patch.object(container, "pin"), \
            mock.patch.dict(container.RESOLVERS, {"container:pod": "daodan-dns-t"}), \
            mock.patch.object(zap, "supported", return_value=supported), mock.patch.object(zap, "route", route), \
            mock.patch.object(zap, "killed", return_value=killed), mock.patch.object(zap, "peak", return_value=PEAK), \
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
    rows = [json.loads(line) for line in (tmp_path / "out" / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()]
    [zap_row] = [row for row in rows if row.get("phase") == "zap-0"]  # ZAP's memory on the run's record, for the benchmark
    assert zap_row["memory_peak"] == PEAK and zap_row["oom_kill"] == 0 and zap_row["limits"] == zap.LIMITS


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
    ({"supported": False}, "measured only on Linux")])
def test_a_route_that_cannot_be_laid_makes_one_ordinary_visit_and_says_not_started(tmp_path, given, cause):
    phases = Phases(tmp_path / "out", origin=given.get("origin", "http"))
    verdict, _ = visit(tmp_path, phases, cause=given.get("cause"), supported=given.get("supported", True))
    assert verdict["gap"] == "passive_scan_not_started" and cause in verdict["detail"]
    [browser] = phases.named("browser")
    assert browser["network"] == "container:pod" and not any("_proxy" in key.lower() for key in browser["env"])
    _, mount = browser["resolver"]  # its way out is the resolver of the pod's network, never a variable
    assert "src=daodan-dns-t," in mount and "volume-subpath=resolv.conf" in mount and mount.endswith(",readonly")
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


class Served:
    """`run["project"]` as a double: a served phase that prints `ready`, keeps the app's record and its build's line,
    and ends on STOP, which the browser's end or Daodan's kill gives; `alive` keeps it up with no ready line."""

    def __init__(self, ready="DAODAN-READY 8080 40001\n", alive=None, late=0.0):
        import threading
        self.ready, self.alive, self.stopped, self.calls = ready, bool(ready) if alive is None else alive, \
            threading.Event(), []
        self.late = late  # seconds before its first output, as a container's create and copy take

    def __call__(self, name, env, folder, outputs, seconds, box):
        self.calls.append({"name": name, "env": env, "outputs": outputs, "box": box})
        time.sleep(self.late)
        (folder / f"{name}.log").write_text("DAODAN-MEMORY 0 start - 0\nDAODAN-APP 0 build 0 3\nDAODAN-VERSION 0 x 1\n"
                                            + self.ready, encoding="utf-8")
        (folder / "out").mkdir(exist_ok=True)
        (folder / "out" / "app-0.json").write_text('{"state": "ready", "stopped": "term"}', encoding="utf-8")
        if self.alive:
            self.stopped.wait(5)
        return {"exit_code": 0}


def served_visit(tmp_path, phases, served, rows=None, grace=0.2, says_stop=True, recorded=False, wait=1, supported=True):
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)
    (out / "execute.log").write_text("DAODAN-PASSIVE 0\n", encoding="utf-8")
    run = {"engine": container.Engine("daodan-kiri@x", ("kiri",)), "network": "container:pod", "out_dir": out,
           "services": [{"name": "db", "host": "db"}], "rows": rows or [{"name": "db", "outcome": "ready",
                                                                          "ports": ["5432"]}],
           "boxes": ["daodan-svc-t-0"], "egress": "http://proxy:3128", "limits": {"memory": 2**30, "pids": 99},
           "project": served, "paused": lambda: False}
    routed, admitted, killed = [], [], []

    @contextmanager
    def route(engine, **kw):
        routed.append(kw)
        yield {"router": "container:router", "scanner": "zap-box", "key": KEY}

    original = phases.__call__

    def phase(engine, name, **kw):  # the browser says STOP at its end, as `explore.cjs` does
        row = original(engine, name, **kw)
        if name.startswith("browser") and says_stop:
            served.stopped.set()
        return row

    def cli(engine, *args, **kw):  # only Daodan's kill of the served container
        killed.append(args)
        served.stopped.set()

    visits = passive_run.Visits({0: {"port": None, "seeds": [], "serve": True, "build": False,
                                     "recorded": recorded}}, 30)
    visits.grace = grace
    with mock.patch.object(container, "phase", phase), mock.patch.object(container, "pin"), \
            mock.patch.object(container, "cli", cli), mock.patch.object(passive_run.runner, "READY", wait - 300), \
            mock.patch.object(zap, "supported", return_value=supported), mock.patch.object(zap, "route", route), \
            mock.patch.object(zap, "killed", return_value=0), mock.patch.object(zap, "peak", return_value=PEAK), \
            mock.patch.object(passive_run, "browser_copy", side_effect=fake_copy), \
            mock.patch.object(passive_run.passive_route, "admitted", side_effect=lambda *a: admitted.append(a) or {
                "port": 8080, "authorities": ["localhost:8080"], "links": [], "limits": []}), \
            mock.patch.object(passive_run.secrets, "token_hex", return_value=SECRET):
        assert visits(run) == {}
    written = out / "out" / "passive-0.json"
    verdict = json.loads(written.read_text(encoding="utf-8")) if written.exists() else None
    return verdict, routed, admitted, killed


def test_a_process_app_on_an_engine_zap_was_not_measured_on_gets_its_ordinary_visit_and_the_cause(tmp_path):
    phases, served = Phases(tmp_path / "out"), Served()
    verdict, routed, _, _ = served_visit(tmp_path, phases, served, supported=False)
    assert verdict == {"gap": "passive_scan_not_started", "detail": zap.UNMEASURED} and not routed
    [browser] = phases.named("browser")
    assert browser["network"] == "container:pod" and "DAODAN_ZAP_PROXY" not in browser["env"]


@pytest.mark.parametrize("recorded", [False, True])
def test_a_process_app_is_served_again_in_the_pod_and_its_marks_reach_it_only_through_the_router(tmp_path, recorded):
    phases, served = Phases(tmp_path / "out"), Served()
    verdict, routed, admitted, killed = served_visit(tmp_path, phases, served, recorded=recorded)
    assert verdict["passive"]["coverage"] == "complete" and not killed
    [call] = served.calls
    assert call["env"] == {"DAODAN_SERVE": "0"} and KEY not in json.dumps(call, default=str)
    assert call["outputs"] == {passive_run.OUT: ["app-0.json", "driver-0.log", "build-0.log"]}
    assert routed[0]["marks"] == 40001 and routed[0]["port"] == 8080
    name, services, rows = admitted[0]
    assert rows[-1] == {"name": "daodan-app-0", "outcome": "ready", "ports": ["8080"]}
    [browser] = phases.named("browser")
    assert browser["env"]["DAODAN_MARKS"] == f"127.0.0.1:{zap.MARKS_PORT}" and browser["network"] == "container:router"
    assert browser["env"]["DAODAN_RECORDER"] == ("1" if recorded else "0")  # STOP always, marks only with a recorder
    back = tmp_path / "out" / "out"
    assert json.loads((back / "app-0.json").read_text(encoding="utf-8"))["stopped"] == "term"  # the served record
    log = (tmp_path / "out" / "execute.log").read_text(encoding="utf-8")
    assert "DAODAN-MEMORY 0 start - 0" in log and "DAODAN-APP 0 build 0 3" in log and "DAODAN-VERSION" not in log
    assert not (tmp_path / "out" / "served-0").exists()


@pytest.mark.parametrize("forged", ["DAODAN-READY 5432 40001\n", "DAODAN-READY 8080 5432\n", "DAODAN-READY 80 80\n",
                                    "DAODAN-READY 6379 6380\n", "DAODAN-READY 8080 6380\n"])
def test_a_ready_line_naming_a_service_s_port_is_passed_over_for_the_app_s_own(tmp_path, forged):
    phases = Phases(tmp_path / "out")  # a project's line first, then the driver's
    verdict, routed, _, _ = served_visit(tmp_path, phases, Served(forged + "DAODAN-READY 8080 40001\n"))
    assert verdict["passive"]["coverage"] == "complete" and routed[0]["port"] == 8080 and routed[0]["marks"] == 40001
    phases = Phases(tmp_path / "out")  # the forged line alone: no visit at all, and the app is killed
    verdict, routed, _, killed = served_visit(tmp_path, phases, Served(forged, alive=True))
    assert verdict["gap"] == "passive_scan_not_started" and not routed and not phases.named("browser") and killed
    assert len(phases.named("marks")) <= 1  # each line is checked once, however long Daodan waits


def test_a_served_app_that_is_not_ready_or_not_stopped_is_killed_and_nothing_waits_for_it(tmp_path):
    started = time.monotonic()
    verdict, _, _, killed = served_visit(tmp_path, Phases(tmp_path / "out"), Served(ready=""))  # it ended by itself
    assert verdict == {"gap": "passive_scan_not_started", "detail": "the app did not start again for its visit behind ZAP"}
    assert not killed
    served = Served(ready="", alive=True)  # up, with no ready line before its time: killed without a grace
    phases = Phases(tmp_path / "out")
    verdict, _, _, killed = served_visit(tmp_path, phases, served, grace=30)
    assert verdict["gap"] == "passive_scan_not_started" and not phases.named("browser")
    assert killed == [("kill", served.calls[0]["box"])] and served.calls[0]["box"].startswith("daodan-served-")
    served = Served()  # a browser that ends without its STOP: killed after the grace, its record still collected
    verdict, _, _, killed = served_visit(tmp_path, Phases(tmp_path / "out"), served, says_stop=False)
    assert verdict["passive"]["coverage"] == "complete" and killed == [("kill", served.calls[0]["box"])]
    assert not (tmp_path / "out" / "served-0").exists() and time.monotonic() - started < 20


def test_a_served_phase_is_pinned_as_the_execution_is_in_the_container_its_caller_names(tmp_path):
    import subprocess
    created = []

    def cli(engine, *args, **kw):
        if args[0] == "create":
            created.append(args)
        return subprocess.CompletedProcess(args, 0, b"", b"")
    with mock.patch.object(container, "cli", cli), mock.patch.object(container, "attached", return_value=0), \
            mock.patch.object(container, "hold"), mock.patch.object(container, "_removed", return_value=False), \
            mock.patch.object(passive_run.preparation, "parallelism", return_value="PIN"):
        for name in ("served-0", "browser-0"):
            container.phase(container.Engine("daodan-kiri@x", ("kiri",)), name, image="i", command=["sh", "run"],
                            network="container:pod", env={}, limits={"memory": 1, "pids": 1, "workers": {"cpus": 2}},
                            timeout=5, copy=None, outputs=[], out_dir=tmp_path, box=f"daodan-{name}")
    served, browser = created
    assert served[served.index("--name") + 1] == "daodan-served-0" and "daodan-workers" in served
    assert browser[browser.index("--name") + 1] == "daodan-browser-0" and "daodan-workers" not in browser


def test_an_earlier_run_s_served_folder_is_never_read_as_this_one_s(tmp_path):
    old = tmp_path / "out" / "served-0"
    (old / "out").mkdir(parents=True)  # a folder an interrupted run left, with a ready line Daodan would accept
    (old / "served-0.log").write_text("DAODAN-READY 8080 40001\n", encoding="utf-8")
    phases = Phases(tmp_path / "out")  # this run's app is slow to print and never gets ready
    verdict, routed, _, killed = served_visit(tmp_path, phases, Served("", alive=True, late=1.0))
    assert verdict["gap"] == "passive_scan_not_started" and not routed and not phases.named("browser") and killed


def test_a_check_that_did_not_end_is_run_again_and_a_project_s_lines_cost_at_most_a_few_checks(tmp_path):
    phases = Phases(tmp_path / "out", lost=1)  # the first check of the driver's own line times out
    verdict, routed, _, _ = served_visit(tmp_path, phases, Served(), wait=10)
    assert verdict["passive"]["coverage"] == "complete" and len(phases.named("marks")) == 2
    lines = "".join(f"DAODAN-READY {7000 + i} {9000 + i}\n" for i in range(50))  # many lines no driver answers
    phases = Phases(tmp_path / "out")
    verdict, routed, _, killed = served_visit(tmp_path, phases, Served(lines + "DAODAN-READY 8080 40001\n"), wait=30)
    assert verdict["gap"] == "passive_scan_not_started" and not routed and killed
    assert len(phases.named("marks")) == passive_run.Visits.PROBES


def test_private_output_is_protected_before_writing_a_passive_failure(tmp_path):
    (tmp_path / "execute.log").write_text("DAODAN-PASSIVE 0\n", encoding="utf-8")
    values = {"user": {"PIN": "6732"}}
    run = container.RunOutput(tmp_path, values, container.masker(values), [])
    token = container.RUN_OUTPUT.set(run)
    try:
        passive_run.Visits({0: {"port": 80}}, 30)({"out_dir": tmp_path, "cause": "rejected code 6732"})
    finally:
        container.RUN_OUTPUT.reset(token)
    saved = (tmp_path / "out" / "passive-0.json").read_text(encoding="utf-8")
    assert json.loads(saved)["detail"] == "rejected code [user:PIN]"


def test_a_run_whose_pod_did_not_start_says_why_for_each_app_whose_turn_came(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "execute.log").write_text("DAODAN-PASSIVE 0\n", encoding="utf-8")
    phases = Phases(out)
    with mock.patch.object(container, "phase", phases):
        assert passive_run.Visits({0: {"port": None, "seeds": [], "serve": True}, 1: {"port": 80, "seeds": []}}, 30)(
            {"out_dir": out, "cause": "the run's pod did not start: refused"}) == {}
    assert json.loads((out / "out" / "passive-0.json").read_text(encoding="utf-8")) == {
        "gap": "passive_scan_not_started", "detail": "the run's pod did not start: refused"}
    assert not (out / "out" / "passive-1.json").exists() and not phases.seen  # app 1's turn never came
