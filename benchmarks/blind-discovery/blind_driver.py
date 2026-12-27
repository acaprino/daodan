"""Runs inside the Modal sandboxes of `modal_blind.py`, in two steps that the launcher starts one after the other.

`prepare`, with no key in its environment: the project of `/work/real/source.json` at its pinned commit, the run and
Daodan's pipeline with the project's commands (`run_commands="preselected"`), in Daodan's container on its Kiri
(`container.find_engine()` -> `kiri_linux.start()`). The network questions get the answers of the command line's
`--dangerously-allow-all-hosts` (`pipeline.run(..., allow_all_hosts=True)`): «once» for each public host, «no» for the
user's own network, for this analysis only, recorded in the journal (AGENTS.md, «Approvazioni di rete nei test Kiri»).

`sessions`, in the sandbox that holds the `daodan-llm` secret and never runs the project's code, on the prepared run
the launcher carried there: for each endpoint profile, on a fresh copy of the run, Daodan's App (`daodan.core.app.App`)
finds the links and then maps the system, as `App._follow` chains them after a pass, through the remote engine
(`MukadeRemote`) and Daodan's MCP server.

Both write under `/work`; the launcher scores `/work/blind-output.json` on its own machine against
`examples/<case>/system.json`, which never enters a sandbox.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(REPO / "tests")]

from daodan.core import app as launcher  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import edge_view  # noqa: E402
from daodan.core import engines  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import mcp_service  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import system_map  # noqa: E402
from daodan.core.shared import shared_cache_dir  # noqa: E402
import llm_gateway  # noqa: E402

RUN_ID = "sysmap"
WORK = Path("/work")
RECEIPTS = "stack-records"  # `stack_recognition._receipt`: its folder in the user's cache, and in the handoff
CLOSING = 120  # seconds a closed App's engine work gets to end before its state is read as it is


def _paths(work: Path) -> dict[str, Path]:
    """Where each step reads and writes: the analysis beside the checkout, as the App keeps it (`App._prepare`)."""
    return {"source": work / "real" / "source.json", "analysis": work / "analysis",
            "checkout": work / "analysis" / "source", "prepared": work / "prepared-run",
            "prepared_file": work / "prepared.json", "output": work / "blind-output.json",
            "receipts": work / RECEIPTS}


def _manifest(service: mcp_service.MapService) -> Path:
    return service.root / "runs" / RUN_ID / "snapshot" / "manifest.sqlite"


def prepare(work: Path, run_commands: str = "preselected", commit: str = "") -> dict[str, Any]:
    """The checkout, the run and the pipeline, once; a copy of the run for each endpoint's sessions."""
    from real_build_tools import checkout_source

    started = time.monotonic()
    # The pipeline turns a Kiri that cannot start into gaps and goes on: a Gap here ends the step before any session.
    engine = container.find_engine()
    engine.stop()  # the pipeline starts its own Kiri, which needs the lock this one holds
    print(f"PREP engine={engine.name}", flush=True)
    at = _paths(work)
    source = json.loads(at["source"].read_text(encoding="utf-8"))
    if commit:
        source = {**source, "commit": commit}
    at["analysis"].mkdir(parents=True, exist_ok=True)
    checkout_source(at["checkout"], source)
    service = mcp_service.MapService(at["analysis"])
    service.create_run(at["checkout"].name, RUN_ID, engine=False)
    manifest = _manifest(service)
    events: list[dict[str, Any]] = []
    steps = pipeline.run(manifest, listeners=[events.append], run_commands=run_commands, allow_all_hosts=True)
    shutil.copytree(manifest.parent.parent, at["prepared"])
    # A stack or technologies record is read only beside its receipt, which Daodan keeps in the user's cache: without
    # them the machine of the sessions finds the pre-map stale.
    shutil.copytree(shared_cache_dir() / RECEIPTS, at["receipts"])
    data = [(ev, ev.get("data") or {}) for ev in events]
    prepared = {
        "source": source,
        "run_commands": run_commands,
        "engine": engine.name,
        "seconds": round(time.monotonic() - started, 1),
        "files": sorted(system_map._headers(manifest)),
        "pipeline": steps,
        "gaps": [{"step": ev.get("step"), "analyzer": ev.get("analyzer"), **said["gap"]} for ev, said in data
                 if ev.get("kind") == "gap" and isinstance(said.get("gap"), dict)],
        "errors": [{"step": ev.get("step"), "kind": ev.get("kind"), "message": ev.get("message")} for ev, _ in data
                   if ev.get("level") == "error" or ev.get("kind") == "step.failed"],
        # what the flag answered for this analysis, each host with its answer (`pipeline._flagged`)
        "network": next((said["answers"] for _, said in reversed(data) if "answers" in said), []),
    }
    at["prepared_file"].write_text(json.dumps(prepared, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"PREPARED seconds={prepared['seconds']} files={len(prepared['files'])} errors={len(prepared['errors'])} "
          f"gaps={len(prepared['gaps'])} hosts={len(prepared['network'])}", flush=True)
    return prepared


def _counting(counts: Counter, configured, answers: list | None = None):
    """`configured` (`engines.configured`), with each engine task and each tool call the engine says counted, and each
    task's outcome in `answers`: the App keeps only a phase's cause, not the answer that led to it."""

    class Counted:
        def __init__(self, engine):
            self.engine = engine

        def __getattr__(self, name):
            return getattr(self.engine, name)

        def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
            counts["(engine tasks)"] += 1

            def heard(kind, **data):
                if kind == "tool":
                    counts[str(data.get("name"))] += 1
                say(kind, **data)

            outcome = self.engine.run(task, heard, cancelled)
            if answers is not None:
                answers.append({key: outcome.get(key) for key in ("state", "cause", "text")})
            return outcome

    return lambda chosen, environment=None: Counted(configured(chosen, environment))


def _state(app: launcher.App, held: str) -> str:
    return getattr(app, held)["state"]


def _settled(app: launcher.App, held: str, seconds: float) -> dict[str, Any]:
    """The App's `held` work once it does not run. Past `seconds` the App is closed, which cancels the engine's work as
    when the person closes it, and the state is the one it ends in."""
    started = time.monotonic()
    while _state(app, held) == "running" and time.monotonic() - started < seconds:
        time.sleep(launcher.TURN)
    timed_out = _state(app, held) == "running"
    if timed_out:
        app.close()
        closed = time.monotonic()
        while _state(app, held) == "running" and time.monotonic() - closed < CLOSING:
            time.sleep(launcher.TURN)
    return {**getattr(app, held), "timed_out": timed_out, "seconds": round(time.monotonic() - started, 1)}


def _environment(work: Path, endpoint: str) -> dict[str, str]:
    """The environment of the App for `endpoint`: Daodan's remote engine on that profile of `.mukade/endpoints.json`,
    whose key the `daodan-llm` secret holds; no other engine setting of Daodan's reaches it."""
    try:
        key = llm_gateway.profile_config(endpoint)["key_env"]
    except KeyError as missing:
        raise SystemExit(str(missing)) from None
    if not os.environ.get(key):
        raise SystemExit(f"{key} is not set: the daodan-llm secret must hold it for {endpoint}")
    environment = {name: value for name, value in os.environ.items() if not name.startswith("DAODAN_API_")}
    staged = llm_gateway.mukade_env(environment=environment, data_dir=work / "mukade" / endpoint)
    return {**staged, "DAODAN_ENGINE": "remote", "DAODAN_API_ENDPOINT": endpoint}


def _last(answers: list[dict[str, Any]]) -> dict[str, Any] | None:
    """A phase's last engine outcome, its text cut to its last 4,000 characters: what the App answered to."""
    if not answers:
        return None
    last = answers[-1]
    return {**last, "text": (last.get("text") or "")[-4000:]}


def _session(work: Path, endpoint: str, seconds: float, configured) -> dict[str, Any]:
    """The links and then the map of one endpoint on a fresh copy of the prepared run, as `App._follow` chains them."""
    at = _paths(work)
    service = mcp_service.MapService(at["analysis"])
    run = _manifest(service).parent.parent
    shutil.rmtree(run, ignore_errors=True)
    shutil.copytree(at["prepared"], run)
    counts: Counter = Counter()
    answers: list[dict[str, Any]] = []
    engines.configured = _counting(counts, configured, answers)
    app = launcher.App(work / "app" / endpoint, environment=_environment(work, endpoint))
    # as `App._prepare` leaves them: the App selects a repository by a GitHub branch, the case is pinned at a commit
    app.service, app.context = service, {"run_id": RUN_ID, "path": str(at["checkout"])}
    mapped = None
    try:
        app.link({})
        links = {**_settled(app, "linked", seconds), "tools": dict(counts), "last_answer": _last(answers)}
        # a closed App starts nothing (`App._follow`): links closed at their time leave the map unstarted
        if links["state"] == "done" and not links["timed_out"]:
            before, asked = Counter(counts), len(answers)
            app.map({})
            mapped = {**_settled(app, "mapped", seconds), "tools": dict(counts - before),
                      "last_answer": _last(answers[asked:])}
    finally:
        app.close()
    manifest = _manifest(service)
    rules_file = manifest.with_name("flow-rules.json")
    rules = flows.load_rules(rules_file) if rules_file.is_file() else []
    recorded = system_map.load(manifest, rules) or {"nodes": [], "flows": []}
    print(f"ENDPOINT_DONE endpoint={endpoint} links={links['state']} mapped={(mapped or {}).get('state')} "
          f"rules={len(rules)} nodes={len(recorded.get('nodes', []))} flows={len(recorded.get('flows', []))}",
          flush=True)
    # The map only shows selected links. Keep the whole set attributable to rules for independent review.
    model_edges = None
    if links["state"] == "done" and not links["timed_out"]:
        model_edges = [edge for edge in flows.cached_links(manifest, rules)["edges"]
                       if "model" in edge_view.generators(edge)]
    return {"model": endpoint, "links": links, "mapped": mapped, "rules_count": len(rules),
            "model_edges": model_edges,
            "rules": json.loads(rules_file.read_text(encoding="utf-8")) if rules_file.is_file() else None,
            "map": recorded}


def sessions(work: Path, endpoints: list[str], seconds: float) -> dict[str, Any]:
    started = time.monotonic()
    at = _paths(work)
    prepared = json.loads(at["prepared_file"].read_text(encoding="utf-8"))
    shutil.copytree(at["receipts"], shared_cache_dir() / RECEIPTS, dirs_exist_ok=True)
    configured = engines.configured
    try:
        models = [_session(work, endpoint, seconds, configured) for endpoint in endpoints]
    finally:
        engines.configured = configured
    output = {
        "date": datetime.now(UTC).date().isoformat(),
        "daodan": os.environ.get("GITHUB_SHA"),
        "source": prepared["source"],
        "run_commands": prepared["run_commands"],
        "prep": {key: value for key, value in prepared.items() if key not in ("files", "source", "run_commands")},
        "files": prepared["files"],
        "models": models,
        "sessions_seconds": round(time.monotonic() - started, 1),
    }
    at["output"].write_text(json.dumps(output, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"DONE output={at['output']} sessions_seconds={output['sessions_seconds']}", flush=True)
    return output


def main(argv: list[str]) -> int:
    step, payload = argv[1], json.loads(argv[2])
    if step == "prepare":
        prepare(WORK, payload.get("run_commands") or "preselected", payload.get("commit") or "")
    elif step == "sessions":
        sessions(WORK, payload["endpoints"], payload["session_timeout"])
    else:
        raise SystemExit(f"no step {step!r}: prepare or sessions")
    return 0


class _Waiting:
    """An engine that ends when `go` is set, or cancelled when the App closes."""
    NAME = "waiting"

    def __init__(self, tool: str = ""):
        import threading
        self.go, self.tool, self.tasks = threading.Event(), tool, []

    def run(self, task, say, cancelled):
        self.tasks.append(task)
        if self.tool:
            say("tool", name=self.tool, arguments="", answer="1ms", is_error=False)
        while not self.go.wait(0.05):
            if cancelled():
                return {"state": "cancelled", "text": "", "session": None, "cause": None}
        return {"state": "done", "text": "", "session": None, "cause": None}


def test_each_engine_task_and_tool_call_is_counted_and_the_engine_answers_as_before():
    engine = _Waiting("codebase_map_flows")
    engine.go.set()
    counts: Counter = Counter()
    heard, answers = [], []
    counted = _counting(counts, lambda chosen, environment=None: engine, answers)({"engine": "remote"})
    assert counted.NAME == "waiting"
    outcome = counted.run({"prompt": "p"}, lambda kind, **data: heard.append(kind), lambda: False)
    assert outcome["state"] == "done" and heard == ["tool"]
    assert counts == {"(engine tasks)": 1, "codebase_map_flows": 1}
    assert answers == [{"state": "done", "cause": None, "text": ""}]
    assert _last([{"state": "done", "cause": None, "text": "x" * 5000}])["text"] == "x" * 4000


def test_a_session_past_its_time_closes_the_app_and_says_it_timed_out(tmp_path, monkeypatch):
    engine = _Waiting()
    monkeypatch.setattr(engines, "configured", lambda chosen, environment=None: engine)
    app = launcher.App(tmp_path / "work", environment={})
    app.service = type("Flows", (), {"status": lambda self, run, delivery=True: {},
                                     "flows": lambda self, run: {"status": "needs_rules", "format": "f",
                                                                 "technologies": {}}})()
    app.context = {"run_id": RUN_ID, "path": str(tmp_path / "analysis" / "source")}
    monkeypatch.setattr(app, "_tools", lambda: [])
    app.link({})
    told = _settled(app, "linked", 0.3)
    assert told["timed_out"] and told["state"] != "running" and len(engine.tasks) == 1


def test_the_engine_is_the_profile_s_and_a_missing_key_stops_before_any_session(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    try:
        _environment(tmp_path, "openrouter-qwen4-35b")
    except SystemExit as stop:
        assert "OPENROUTER_API_KEY" in str(stop)
    else:
        raise AssertionError("a missing key must stop the sessions")
    monkeypatch.setenv("OPENROUTER_API_KEY", "k")
    monkeypatch.setenv("DAODAN_API_BASE_URL", "https://elsewhere.example/v1")
    environment = _environment(tmp_path, "openrouter-qwen4-35b")
    chosen = engines.setting(environment)
    assert chosen["engine"] == "remote" and chosen["endpoint"] == "openrouter-qwen4-35b" and not chosen["base_url"]
    staged = Path(environment["MUKADE_DATA_DIR"]) / "endpoints.json"
    assert staged.read_bytes() == llm_gateway.ENDPOINTS_FILE.read_bytes()


def test_prepare_runs_the_pipeline_with_the_flag_s_answers_and_keeps_a_copy_of_the_run(tmp_path, monkeypatch):
    from daodan.core import stack_recognition
    import real_build_tools

    (tmp_path / "real").mkdir()
    (tmp_path / "real" / "source.json").write_text(json.dumps({"repo": "https://github.com/o/n", "commit": "a" * 40}),
                                                   encoding="utf-8")
    monkeypatch.setattr(real_build_tools, "checkout_source",
                        lambda project, source: (project.mkdir(), (project / "main.py").write_text("x = 1\n")))
    asked = {}

    def run(manifest, listeners=(), **options):
        if options.get("discovery_only"):  # the run's own discovery pass (`MapService.create_run`)
            return real(manifest, listeners, **options)
        asked.update(options)
        for listener in listeners:
            listener({"kind": "log", "level": "warning", "step": "s", "analyzer": None, "message": "m",
                      "data": {"answers": [{"host": "pypi.org", "answer": "once", "by": "flag"}]}})
        return {"s": {"ok": True}}

    real = pipeline.run
    monkeypatch.setattr(pipeline, "run", run)
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "cache-of-the-vm"))
    stopped = []
    monkeypatch.setattr(container, "find_engine", lambda: container.Engine("kiri", ("k",), lambda: stopped.append(1)))
    prepared = prepare(tmp_path)
    assert asked == {"run_commands": "preselected", "allow_all_hosts": True}
    assert stopped == [1] and prepared["engine"] == "kiri"  # released before the pipeline starts its own
    assert prepared["network"] == [{"host": "pypi.org", "answer": "once", "by": "flag"}]
    assert prepared["files"] == ["main.py"] and (tmp_path / "prepared-run" / "snapshot" / "manifest.sqlite").is_file()

    # the machine of the sessions has a cache of its own: the stack record is read there too
    read = lambda *_: stack_recognition.recorded(_manifest(mcp_service.MapService(tmp_path / "analysis")))  # noqa: E731
    recorded = read()
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "cache-of-the-sessions"))
    assert recorded and read() == {}
    monkeypatch.setitem(globals(), "_session", read)
    assert sessions(tmp_path, ["one"], 1)["models"] == [recorded]

    def no_kiri():
        raise container.Gap("cgroup v2 is not mounted", "run on a kernel with cgroup v2")

    asked.clear()
    monkeypatch.setattr(container, "find_engine", no_kiri)
    try:
        prepare(tmp_path)
    except container.Gap:
        assert asked == {}  # the step ends before the pipeline, so no session is paid for
    else:
        raise AssertionError("a Kiri that cannot start must end the preparation")


def test_links_closed_at_their_time_leave_the_map_unstarted(tmp_path, monkeypatch):
    started = []
    prepared = tmp_path / "prepared-run" / "snapshot"
    prepared.mkdir(parents=True)
    (prepared / "manifest.sqlite").write_bytes(b"")
    (tmp_path / "analysis").mkdir()
    monkeypatch.setenv("OPENROUTER_API_KEY", "k")
    monkeypatch.setattr(launcher.App, "link", lambda self, data: None)
    monkeypatch.setattr(launcher.App, "map", lambda self, data: started.append("map"))
    monkeypatch.setattr(launcher.App, "close", lambda self: None)
    monkeypatch.setattr(system_map, "load", lambda manifest, rules: None)
    told = {"state": "done", "timed_out": True}
    monkeypatch.setitem(globals(), "_settled", lambda app, held, seconds: told)
    monkeypatch.setattr(engines, "configured", engines.configured)  # `_session` wraps it; undone after the test
    done = _session(tmp_path, "openrouter-qwen4-35b", 1, engines.configured)
    assert done["links"]["timed_out"] and done["mapped"] is None and started == []
    assert done["model_edges"] is None

    told["timed_out"] = False
    edges = [{"origin": "dedotto"}, {"rule": True, "site": "a.py:1"},
             {"rule": True, "site": "a.py:2", "confidence": "observed"}]
    monkeypatch.setattr(flows, "cached_links", lambda manifest, rules: {"edges": edges})
    done = _session(tmp_path, "openrouter-qwen4-35b", 1, engines.configured)
    assert done["model_edges"] == edges[1:]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
