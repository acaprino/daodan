"""Runs INSIDE the VM Sandbox of `modal_engine.py`, where a real Docker daemon answers.

In `--case` mode (`mode == "case"`), clones `/work/real/source.json`, runs Daodan's full pipeline (`snapshot.read_project`
followed by steps 3–8 through `pipeline.run(..., run_commands="preselected")`) with `container.find_engine()`, approves
toolchain/install hosts via the App egress protocol (`DAODAN_ANSWERS=app`) while denying external application API hosts
during app exploration so they surface as explicit `host_denied` gaps, then builds and validates `visual.build_envelope`
and `app_view.graph` to verify the complete chain from `starts` to observed route edges (`T3.B.21`).

In `--fixture` mode (`mode == "fixture"`), runs pre-map + `dynamic.app.observe` directly on a repository fixture.
"""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path

sys.path[:0] = ["/daodan"]
os.environ["PATH"] = "/opt/docker:" + os.environ["PATH"]
os.environ.pop("DAODAN_CONTAINER", None)

from daodan.core import app_view  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import container_runner  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import entry_points  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import observed_entries  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import premap  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import visual  # noqa: E402
from daodan.core.dynamic import APP, RUNS, app  # noqa: E402
from daodan.core.premap import cargo, compose, dockerfile, dotnet, go, gradle, maven, renovate  # noqa: E402
from daodan.core.snapshot_store import STORAGE_VERSION  # noqa: E402

# Hosts that belong to package/toolchain installation rather than the project's own external runtime APIs.
TOOLCHAIN_HOSTS = (
    "github.com",
    "api.github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
    "codeload.github.com",
    "raw.githubusercontent.com",
    "nodejs.org",
    "mise.jdx.dev",
    "mise-versions.jdx.dev",
    "registry.npmjs.org",
    "registry.yarnpkg.com",
    "cdn.playwright.dev",
    "storage.googleapis.com",
)


def _is_toolchain_host(host: str) -> bool:
    h = host.lower().strip(".")
    return any(h == allowed or h.endswith("." + allowed) for allowed in TOOLCHAIN_HOSTS)


def _prepare_project(project: Path, commit_override: str = "") -> dict | None:
    real = Path("/work/real/source.json")
    source = None
    if real.is_file():
        source = json.loads(real.read_text(encoding="utf-8"))
        if commit_override:
            source = {**source, "commit": commit_override}
        project.mkdir(parents=True, exist_ok=True)
        laid = (
            ["git", "init", "-q"],
            ["git", "remote", "add", "origin", source["repo"]],
            ["git", "fetch", "-q", "--depth", "1", "origin", source["commit"]],
            ["git", "checkout", "-q", "FETCH_HEAD"],
        )
    else:
        laid = (
            ["git", "init", "-q"],
            ["git", "add", "-A"],
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "fixture"],
        )
    for command in laid:
        subprocess.run(command, cwd=project, check=True)
    return source


def _run_case(project: Path, source: dict | None, started: float) -> dict:
    run_dir = Path("/runs/case")
    manifest = run_dir / "snapshot" / "manifest.sqlite"
    run_dir.mkdir(parents=True, exist_ok=True)

    engine = container.find_engine()
    engine_name = engine.name
    print("ENGINE", engine_name, engine.argv, flush=True)
    engine.stop()

    snapshot.read_project(project, manifest)
    (run_dir / "state.json").write_text(json.dumps({
        "snapshot": {
            "format": "sqlite",
            "storage_version": STORAGE_VERSION,
            "path": "snapshot/manifest.sqlite",
        }
    }), encoding="utf-8")

    project_key = str(project.resolve())
    os.environ[egress.ANSWERS] = "app"
    egress_log: list[dict] = []
    stop_responder = threading.Event()

    def responder() -> None:
        while not stop_responder.is_set():
            try:
                rows = egress.pending(project_key)
                if rows:
                    allow, deny = [], []
                    for row in rows:
                        host = row["host"]
                        tool = row.get("tool") or ""
                        decision = "once" if (tool != APP or _is_toolchain_host(host)) else "no"
                        (allow if decision == "once" else deny).append(host)
                        entry = {"host": host, "port": row.get("port"), "tool": tool, "decision": decision}
                        egress_log.append(entry)
                        print("EGRESS", json.dumps(entry), flush=True)
                    if allow:
                        egress.reply(project_key, list(dict.fromkeys(allow)), "once")
                    if deny:
                        egress.reply(project_key, list(dict.fromkeys(deny)), "no")
            except Exception as err:  # noqa: BLE001 - diagnostic background loop
                print("EGRESS_ERR", repr(err), flush=True)
            stop_responder.wait(0.3)

    thread = threading.Thread(target=responder, daemon=True)
    thread.start()
    events: list[dict] = []
    try:
        pipe_results = pipeline.run(manifest, listeners=[events.append], run_commands="preselected")
    finally:
        stop_responder.set()
        thread.join(timeout=2)

    try:
        premap_record = premap.current(manifest)
    except premap.Unavailable:
        premap_record = {}
    ep_read_error = None
    try:
        ep_record = entry_points.read_record(manifest) or {}
    except FileNotFoundError:
        ep_record = {}
    except (OSError, ValueError, KeyError, TypeError) as err:
        ep_record = {}
        ep_read_error = f"{type(err).__name__}: {err}"
    ep_rows, ep_gaps = entry_points.rows(ep_record) if ep_record else ([], [])

    links = flows.cached_links(manifest, [])
    envelope = visual.build_envelope(run_dir)
    visual.validate_envelope(envelope)
    app_graph = app_view.graph(envelope)

    obs_file = manifest.with_name(observed_entries.FILE)
    obs_data = json.loads(obs_file.read_text(encoding="utf-8")) if obs_file.is_file() else {"apps": []}

    app_out = manifest.parent / RUNS / APP
    explore_reports = {}
    if (app_out / "out").is_dir():
        for path in sorted((app_out / "out").glob("explore-*.json")):
            explore_reports[path.name] = json.loads(path.read_text(encoding="utf-8"))

    pages_summary = []
    controls_summary = []
    for app_item in obs_data.get("apps") or ():
        for pg in app_item.get("pages") or ():
            pages_summary.append({
                "declared_in": app_item.get("declared_in"),
                "url": pg.get("url"),
                "controls": len(pg.get("controls") or ()),
                **{k: pg[k] for k in ("login", "redirected", "left_the_app") if k in pg},
            })
            for ctrl in observed_entries._walk(pg.get("controls") or []):
                if ctrl.get("state") == "pressed":
                    controls_summary.append({
                        "page": pg.get("url"),
                        "role": ctrl.get("role"),
                        "name": ctrl.get("name"),
                        "requests": ctrl.get("requests") or [],
                        "handler": ctrl.get("handler"),
                        "calls": len(ctrl.get("calls") or ()),
                        "server_sites": len(ctrl.get("server_sites") or ()),
                        "joined": len(ctrl.get("joined") or ()),
                    })

    observed_route_edges = [e for e in links["edges"] if e.get("route") and e.get("observed")]
    observed_relations = [r for r in envelope["relations"]
                          if r.get("link_type") == "rest" and r.get("status") == "observed"]
    observed_flow_steps = [
        {"flow": fl["ref"], "entry": fl["entry"], "step": st}
        for fl in envelope["flows"]
        for st in fl.get("steps") or ()
        if st.get("observed")
    ]
    observed_app_edges = [e for e in app_graph["edges"] if e.get("status") == "observed"]

    pipeline_gaps = [
        {"step": ev.get("step"), "analyzer": ev.get("analyzer"), **ev["data"]["gap"]}
        for ev in events if ev.get("kind") == "gap" and isinstance(ev.get("data"), dict) and ev["data"].get("gap")
    ]
    pipeline_errors = [
        {"step": ev.get("step"), "kind": ev.get("kind"), "message": ev.get("message"),
         "cause": (ev.get("data") or {}).get("cause")}
        for ev in events if ev.get("level") == "error" or ev.get("kind") == "step.failed"
    ]
    if ep_read_error:
        pipeline_errors.append({"step": "entry_points", "kind": "corrupt_record", "message": ep_read_error, "cause": ep_read_error})

    logs = {}
    for folder in (app_out, app_out / "out"):
        if folder.is_dir():
            for path in sorted(folder.glob("*.log")):
                logs[path.name] = path.read_text(encoding="utf-8", errors="replace")[-2000:]

    return {
        "mode": "case",
        "engine": engine_name,
        "source_commit": (source or {}).get("commit"),
        "source_repo": (source or {}).get("repo"),
        "pipeline": pipe_results,
        "starts": premap_record.get("starts") or [],
        "builds": premap_record.get("builds") or [],
        "toolchains": premap_record.get("toolchains") or [],
        "entry_points": {
            "by_reader": dict(Counter(r.get("reader") for r in ep_rows)),
            "routes_declared": [
                {"reader": r.get("reader"), "shape": r.get("shape"), "path": r.get("path"),
                 "schema": r.get("schema"), "site": r.get("site"), "symbol": r.get("symbol")}
                for r in ep_rows if r.get("kind") == "rotta"
            ][:30],
            "gaps": ep_gaps,
        },
        "explore_totals": {name: rep.get("totals") for name, rep in explore_reports.items()},
        "explore_gaps": {name: rep.get("gaps") for name, rep in explore_reports.items()},
        "pages": pages_summary,
        "pressed_controls": controls_summary,
        "links_routes": links["routes"],
        "observed_route_edges": observed_route_edges,
        "envelope": {
            "validated": True,
            "entities": len(envelope["entities"]),
            "relations": len(envelope["relations"]),
            "flows": len(envelope["flows"]),
            "observed_route_relations": observed_relations,
            "observed_flow_steps": observed_flow_steps[:20],
            "app_view_grouping": app_graph["grouping"],
            "app_view_observed_edges": observed_app_edges,
        },
        "egress_decisions": egress_log,
        "pipeline_gaps": pipeline_gaps,
        "pipeline_errors": pipeline_errors,
        "logs": logs,
        "seconds": round(time.monotonic() - started, 1),
    }


def _run_fixture(project: Path, asks: dict, started: float) -> dict:
    ROUNDS = 4
    manifest, out = Path("/runs/m/manifest.sqlite"), Path("/runs/out")
    engine = container.find_engine()
    engine_name = engine.name
    print("ENGINE", engine_name, engine.argv, flush=True)
    try:
        return _run_fixture_with_engine(project, asks, started, ROUNDS, manifest, out, engine, engine_name)
    finally:
        engine.stop()


def _run_fixture_with_engine(project: Path, asks: dict, started: float, ROUNDS: int,
                             manifest: Path, out: Path, engine, engine_name: str) -> dict:
    snapshot.read_project(project, manifest)

    def mapped() -> dict:
        return pipeline.FindModules.ensure_premap(
            manifest,
            sources=[item for item in premap.SOURCES
                     if not hasattr(item, "commands") or item in (
                         renovate, compose, dockerfile, cargo, go, dotnet, gradle, maven)],
            runner=container_runner.runner(manifest, engine=engine),
        )

    record, premap_rounds = mapped(), []
    while (asked := egress.pending(egress.name(project))) and len(premap_rounds) < ROUNDS:
        premap_rounds.append([row["host"] for row in asked])
        print("PREMAP ASKED", json.dumps(premap_rounds[-1]), flush=True)
        egress.reply(egress.name(project), premap_rounds[-1], "once")
        record = mapped()
    print("STARTS", json.dumps(record.get("starts", [])), flush=True)
    if asks.get("runner"):
        record = {**record, "starts": [item for item in record.get("starts", []) if item["runner"] == asks["runner"]]}
    if asks.get("pilot"):
        record = {**record, "starts": [item for item in record.get("starts", []) if item.get("pilot") == asks["pilot"]]}
    if asks.get("port"):
        words = shlex.split(asks.get("command") or "")
        existing = record.get("starts", [])
        if existing:
            starts = [{**item, "port": asks["port"], "by": "user", "grade": "confermato", "surface": "web",
                       "declared_in": "project.daodan", **({"argv": words, "runner": words[0]} if words else {})}
                      for item in existing]
        elif words:
            starts = [{"root": ".", "mode": "start", "runner": words[0], "argv": words, "port": asks["port"],
                       "by": "user", "grade": "confermato", "surface": "web", "declared_in": "project.daodan",
                       "needs_build": False}]
        else:
            starts = []
        record = {**record, "starts": starts}
    planned = app.plan(record, explore=True)
    runs = out / container.RECORD_NAME

    def observed() -> tuple[dict, list[dict]]:
        before = len(runs.read_text(encoding="utf-8").splitlines()) if runs.is_file() else 0
        with egress.asking(APP):
            result = app.observe(project, planned, out)
        rows = [json.loads(line) for line in runs.read_text(encoding="utf-8").splitlines()[before:]] if runs.is_file() else []
        return result, [{key: row.get(key) for key in ("phase", "name", "image", "dockerfile", "line", "exposed_ports",
                                                       "declared_in", "outcome", "exit_code", "cause")}
                        for row in rows if row.get("phase") in ("service", "ci_step", "image_build")]

    seen, said = observed()
    rounds = []
    while (asked := egress.pending(egress.name(project))) and len(rounds) < ROUNDS:
        rounds.append({"asked": asked, "apps": seen["apps"], "gaps": seen["gaps"], "said": said})
        print("ASKED", json.dumps([row["host"] for row in asked]), flush=True)
        egress.reply(egress.name(project), [row["host"] for row in asked], "once")
        seen, said = observed()
    explored = {}
    if (out / "out").is_dir():
        for path in sorted((out / "out").glob("explore-*.json")):
            explored[path.name] = json.loads(path.read_text(encoding="utf-8"))
    files = set(subprocess.run(["git", "ls-files"], cwd=project, capture_output=True, text=True).stdout.splitlines())
    joined_apps = []
    for name, data in explored.items():
        one = planned["apps"][int(name[8:-5])]
        joined_pages = app._join_control_calls(manifest, data["pages"], one["declared_in"], one.get("family", "node"))
        joined_apps.append({"declared_in": one["declared_in"], "pages": joined_pages})
    entries = observed_entries.candidates(joined_apps, [], files)
    return {
        "mode": "fixture",
        "engine": engine_name,
        "state": seen["state"],
        "apps": seen["apps"],
        "gaps": seen["gaps"],
        "said": said,
        "rounds": rounds,
        "totals": [data["totals"] for data in explored.values()],
        "entries": entries,
        "seconds": round(time.monotonic() - started, 1),
    }


def main() -> None:
    started = time.monotonic()
    asks = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    project = Path("/work/project")
    source = _prepare_project(project, commit_override=str(asks.get("commit") or ""))
    if asks.get("mode") == "case":
        result = _run_case(project, source, started)
    else:
        result = _run_fixture(project, asks, started)
    print("RESULT", json.dumps(result, default=str), flush=True)


if __name__ == "__main__":
    main()
