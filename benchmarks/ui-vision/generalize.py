"""Historical cross-project UI benchmark. The original VM environment is archived at c3f116eca."""
import asyncio
import base64
from contextlib import contextmanager, nullcontext
from datetime import UTC, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import threading
import time
from unittest.mock import patch

import agent_probe
from convertx_probe import _usage
import ui_guided
import ui_vision
from daodan.core import code_graph, container, dynamic, egress, observed_entries, pipeline, premap, snapshot
from daodan.core import technologies, ui_context
from daodan.core.dynamic import app, runner
from daodan.core.preparation import display
from daodan.core.script_discovery import launchers
from ui_agent import Session
from ui_memory import CodeTracker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = {
    "healthchecks": "examples/healthchecks",
    "ctk-theme-builder": "examples/ctk-theme-builder",
    "tap-adql-sandbox": "benchmarks/gui-python/cases/tap-adql-sandbox",
}
# Benchmark inputs, not discovery rules. Healthchecks' default is an uninstrumented Compose
# image. Use its documented SQLite setup (examples/healthchecks/commands.json) in every arm.
DJANGO = {"root": ".", "runner": "python", "needs_build": False, "mode": "run"}
STARTS = {
    "healthchecks": {
        "builds": [{**DJANGO, "declared_in": "README.md:116", "argv": ["python", "manage.py", "migrate"]}],
        "starts": [{**DJANGO, "declared_in": "README.md:132", "needs_build": True,
                    "argv": ["python", "manage.py", "runserver", "--noreload"], "port": 8000, "surface": "web"}],
    }
}


@contextmanager
def approvals(manifest, asked):
    """Same once-per-project answers as ui-flows-auth/modal_measure.py."""
    os.environ[egress.ANSWERS] = "app"
    key, stop = egress.project_of(manifest), threading.Event()

    def answer():
        while not stop.wait(0.3):
            try:
                rows = egress.pending(key)
                if rows:
                    egress.reply(key, list(dict.fromkeys(row["host"] for row in rows)), "once")
                    asked.extend({"host": r["host"], "port": r.get("port"), "tool": r.get("tool"),
                                  "reply": "once"} for r in rows)
            except (OSError, ValueError):
                continue  # raced a previous answer

    thread = threading.Thread(target=answer, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join(timeout=2)


def prepare(project, manifest, source, result):
    project.mkdir(parents=True, exist_ok=True)
    for words in (("init", "-q"), ("fetch", "-q", "--depth", "1", source["repo"], source["commit"]),
                  ("checkout", "-q", "FETCH_HEAD")):
        subprocess.run(["git", *words], cwd=project, check=True, env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})
    manifest.parent.mkdir(parents=True, exist_ok=True)
    snapshot.read_project(project, manifest)
    with approvals(manifest, result["answers"]):
        steps = pipeline.run(manifest, stop=pipeline.IDS[5], run_commands="preselected")
    result["steps"] = list(steps)
    if any(row.get("failed") for row in steps.values()) or result["steps"] != list(pipeline.IDS[2:6]):
        raise RuntimeError("The pipeline did not complete through step 6")
    events = manifest.with_name("pipeline-events.jsonl").read_text().splitlines()
    result["gaps"] = sorted({kind for event in map(json.loads, events) if event.get("kind") == "gap"
                             and (kind := (event.get("data") or {}).get("gap", {}).get("kind"))})


def index(manifest):
    with code_graph.Snapshot(manifest) as graph:
        functions = graph.connection.execute(
            "SELECT count(*) FROM sem_declarations WHERE kind IN ('function','method')"
        ).fetchone()[0]
    languages = json.loads(manifest.with_name("engine-report.json").read_text())["languages"]
    entries = json.loads(manifest.with_name("entry-points.json").read_text())["bound"]
    return {"functions": functions, "entries": len(entries["rows"]),
            "languages": {key: value.get("state") for key, value in languages.items()}}


def before_press(manifest, one, back, stage):
    """Positive evidence only. A function recorded before the click cannot prove new coverage.

    The desktop and the scripted web driver clear startup at mark 0. The guided web
    driver starts its recorder at the opening mark, which includes startup as well.
    """
    mark = 0 if stage != "script" and one.get("surface") == "web" else 1
    files = list((back / "intervals-0").glob(f"interval-{mark}-*.json"))
    if not files:
        return None
    sites = []
    for path in files:
        raw = runner.checked_json(path, {"type": "object", "required": ["sites"],
                                         "properties": {"sites": {"type": "array"}}})
        if not raw or not all(dynamic.well_formed(s) for s in raw["sites"]):
            return None
        sites.extend(raw["sites"])
    tracker = CodeTracker(manifest=manifest, declared_in=one["declared_in"], family=one["family"])
    return tracker.record_idle({"server_sites": sites, "calls": [], "recorded": True})


def measure(manifest, one, folder, result):
    """Keep only observation counts and project function ids. No page or label is published."""
    back = folder / "out"
    started = runner.checked_json(back / "app-0.json", runner.RECORD)
    if not started or started["state"] != "ready" or started.get("between_error") or started.get("left") != []:
        result["gap"] = "driver_incomplete"
        return
    result["driver_seconds"] = started.get("seconds")
    window = runner.checked_json(back / "window-0.json", app.WINDOW_READING)
    if window:
        result["window"] = {"reader": window.get("by", "atspi"), "apps": window["apps"],
                            "nodes": window["nodes"], "controls": len(window["controls"]), "cut": window.get("cut")}
        if result.get("automatic"):
            result["window"]["candidates"] = runner.checked_json(back / "visual-scans.json", {
                "type": "array", "maxItems": 9, "items": {"type": ["integer", "null"], "minimum": 0, "maximum": 224}})
        reason = runner.checked_json(back / "reader-gap.json", {
            "enum": ["reader_unavailable", "multiple_apps", "missing_app", "incomplete_tree", "unstable_tree"]})
        if reason:
            result["window"]["stop"] = reason
    report = app._exploration(back, 0)
    if not report:
        result["gap"] = "no_exploration"
        return
    pages = report["pages"]
    items = [c for page in pages for c in observed_entries._walk(page.get("controls", []))]
    controls = [c for c in items if c.get("state") == "pressed"]
    result["totals"] = {state: sum(c.get("state") == state for c in items)
                        for state in ("pressed", "failed", "skipped")}
    if result["totals"]["pressed"] != report["totals"].get("pressed"):
        result["gap"] = "count_mismatch"
        return
    if not controls:
        result["gap"] = "no_confirmed_action"
        return
    # Compare Python across all arms. The scripted browser also collects client-side coverage.
    for control in controls:
        control.pop("calls", None)
        control.pop("handler", None)
        if not all(dynamic.well_formed(s) for s in control.get("server_sites", [])):
            result["gap"] = "invalid_interval"
            return
    app._join_control_calls(manifest, pages, one["declared_in"], one["family"])
    with code_graph.Snapshot(manifest) as graph:
        functions = {row[0] for row in graph.connection.execute(
            "SELECT id FROM sem_declarations WHERE kind IN ('function','method')")}
    result["intervals"] = sum(isinstance(c.get("server_sites"), list) for c in controls)
    result["joined"] = sum(bool(c.get("joined")) for c in controls)
    per_press = [{edge[field] for edge in c.get("joined", []) if edge.get("reference_id")
                  for field in ("caller", "callee") if edge.get(field) in functions} for c in controls]
    reached = set().union(*per_press)
    if not result["intervals"]:
        result["gap"] = "no_recorded_interval"
    elif not reached and any(c.get("server_sites") for c in controls):
        result["gap"] = "no_project_join"
    else:
        result["functions"] = sorted(reached)
        prior = before_press(manifest, one, back, result.get("stage"))
        result["before_press"] = sorted(functions & prior) if prior is not None else None
        if result.get("visual"):
            result["per_press"] = [sorted(ids) if isinstance(control.get("server_sites"), list) else None
                                   for control, ids in zip(controls, per_press)]


def compare(frontier, hybrid):
    """A missing interval cannot establish absence. Differences are sets, never a count subtraction."""
    complete = True
    for row, name in ((frontier, "frontier"), (hybrid, "hybrid")):
        if row.get("stage") != name or row.get("gap") or "functions" not in row:
            return {"comparison": "unmeasured"}
        if (row["intervals"] != row["totals"]["pressed"] or row["totals"]["failed"]
                or row.get("session", {}).get("status") not in {"budget", "exhausted", "blocked", "no_progress"}):
            complete = False
    if any(frontier[key] != hybrid[key] for key in ("case", "commit", "surface", "index")):
        return {"comparison": "different_inputs"}
    before, after = set(frontier["functions"]), set(hybrid["functions"])
    prior = set(frontier.get("before_press") or []) | set(hybrid.get("before_press") or [])
    comparison = "incomplete"
    if complete:
        comparison = "measured" if hybrid["session"]["leases"] else "no_handoff"
    return {"comparison": comparison, "added": sorted(after - before), "lost": sorted(before - after),
            "added_seen_before_press": sorted((after - before) & prior)}


def approved_crop(response, policy, remaining):
    """Recheck the reviewed, metadata-free bytes outside Kiri, before the model can see them."""
    crop = agent_probe.decode_crop(response, remaining)
    if (not policy or "sha256" not in policy
            or ("region" in policy and [crop["width"], crop["height"]] != policy["region"][2:])
            or sha256(crop["png"]).hexdigest() != policy["sha256"]):
        raise ValueError("unapproved crop")
    return crop


def consume_crop(response, available, remaining):
    """Spend a reviewed view once. Never trust a driver's choice of region or image bytes."""
    view = response.get("view")
    key = view.get("structure") if isinstance(view, dict) else None
    if not isinstance(key, str) or key not in available:
        raise ValueError("unapproved or repeated view")
    policy = available.pop(key)
    return approved_crop(response, policy, remaining)


async def advise(session):
    """Relay only masked MCP views. The model process has no access to the project or its files."""
    print("LEASE> visual" if "ui_screenshot" in session.commands else "LEASE>", flush=True)
    while True:
        message = json.loads(await asyncio.to_thread(sys.stdin.readline))
        if "reply" in message:
            return message["reply"]
        view, pixels = await session.call(message["tool"], **message["args"])
        # A separate field on the private pipe becomes an MCP image block in the advisor VM.
        payload = {"view": view}
        if pixels:
            payload["png"] = base64.b64encode(pixels).decode()
        print("VIEW> " + json.dumps(payload), flush=True)


async def brain(vision=False):
    """Run only in the separate credentials sandbox, one Mukade loop per lease."""
    profile, binary = agent_probe.settings("--configured")

    class Proxy(Session):
        async def call(self, tool, /, **args):
            print(json.dumps({"tool": tool, "args": args}), flush=True)
            payload = json.loads(await asyncio.to_thread(sys.stdin.readline))
            pixels = base64.b64decode(payload["png"], validate=True) if vision and "png" in payload else None
            return payload["view"], pixels

    proxy = Proxy(None, capture=vision, share_pixels=vision, point=vision)
    reply = await agent_probe.run_loop(proxy, profile, binary)
    print(json.dumps({"reply": reply}), flush=True)


@contextmanager
def guided(manifest, one, result):
    """Use the ordinary launch and preparation. Only the staged pilot gets the private pipe."""
    original = container.run_in_container
    web = one["surface"] == "web"
    driver = app.EXPLORER if web else runner.DRIVER
    actions = []
    policies = []
    automatic = result.get("automatic", False) and one["surface"] == "desktop" and result["stage"] == "hybrid"
    if result.get("vision") and result["stage"] == "hybrid" and one["surface"] == "desktop":
        policy = json.loads((HERE / "visual-regions.json").read_text()).get(result["commit"])
        if policy:
            policies = policy.get("sequence", []) if automatic or result.get("sequence") else [
                {"region": policy["region"], "sha256": policy["sha256"]}]
            if automatic:
                # The worker must find the matching content without a position or size hint.
                policies = [{"sha256": p["sha256"]} for p in policies]
            if len({p["sha256"] for p in policies}) != len(policies) or len(policies) > 8:
                raise ValueError("duplicate or excessive crop approvals")

    async def interact(proc):
        exchange = ui_guided.channel(proc, registry=True)
        try:
            first = await exchange(None)
            if first == {"closed": True}:
                result["closed"] = True
                return

            available = {f"region-{i}": policy for i, policy in enumerate(policies)}
            visual = bool(available and (automatic or (first and first.get("capture") and first.get("buttons") == [])))

            async def adapter(command):
                if command is None:
                    return first
                reply = await exchange(command)
                if command.get("capture") and reply.get("status") == "captured":
                    reply = consume_crop(reply, available, ui_vision.LIMIT - session.image_bytes)
                return reply

            tracker = CodeTracker(manifest=manifest, declared_in=one["declared_in"], family=one["family"])
            session = Session(adapter, actions=8, code_tracker=tracker,
                              capture=visual, share_pixels=visual, point=visual)
            advisor = advise if result["stage"] == "hybrid" else None
            if automatic and result.get("scripted"):
                profile, binary = agent_probe.settings("--offline")
                advisor = lambda leased: agent_probe.run_loop(leased, profile, binary)
            await session.explore(advisor)
            if visual:
                result["visual"] = {"bytes": session.image_bytes, "captures": session.calls.count("ui_screenshot"),
                                    "confirmed": sum(step["via"] == "point" for step in session.steps)}
                if automatic:
                    result["visual"]["order"] = [step["via"] for step in session.steps]
            result["session"] = session.summary()
            result["session"].pop("journey_pops")  # keyed by untrusted UI labels
            actions.extend(step["button"] for step in session.steps)
            result["closed"] = await exchange(False) == {"closed": True}
            result["protocol"] = agent_probe.lease_errors(session, None if result.get("scripted") else "openrouter-sonnet")
            result["usage"] = _usage([lease["reply"] for lease in session.leases])
        except (ValueError, EOFError, TimeoutError, RuntimeError) as error:
            result["driver_error"] = type(error).__name__
            raise

    def run(project, command, **options):
        path = f"{runner.IN}/{driver.name}"
        if command[:2] != ["sh", "-c"] or path not in command[2]:
            return original(project, command, **options)
        # The runner writes its own status to stdout and redirects the pilot to a log.
        # Save stdout exclusively for the pilot, leaving its stderr in the usual log.
        output = f"> {runner.OUT}/driver-0.log 2>&1"
        script = command[2]
        if script.count(path) != 1 or script.count(output) != 1:
            raise ValueError("unexpected driver command")
        inputs = options.pop("inputs")
        drivers = ["agent_driver.cjs", "generalize.cjs"] + (["convertx.cjs"] if web else [])
        extra = ""
        if policies or automatic:
            drivers.append("window_pixels.py")
            extra = ("--automatic " if automatic else "--vision ") + shlex.quote(json.dumps(policies)) + " "
        script = script.replace(path, f"{runner.IN}/generalize.cjs").replace(
            output, f"{extra}1>&3 3>&- 2> {runner.OUT}/driver-0.log")
        return original(project, ["sh", "-c", "exec 3>&1 1>/dev/null\n" + script],
                        inputs=lambda: {**inputs(), **{f"{runner.IN}/{d}": HERE / d for d in drivers}},
                        exchange=interact, **options)

    packages = patch.object(display, "WINDOW", (*display.WINDOW, "python3-pil")) if policies or automatic else nullcontext()
    with packages, patch.object(container, "run_in_container", run):
        yield actions


def check_receipt(result, actions, report):
    """Match the agent's steps against the independently collected report, without publishing labels."""
    pressed = [c for page in report.get("pages", []) for c in page.get("controls", [])
               if c.get("state") == "pressed"]
    valid = (result.get("closed") and actions == [c["name"] for c in pressed]
             and not any(result.get("protocol", [])))
    if visual := result.get("visual"):
        if result.get("automatic"):
            points = [c for c in pressed if c["role"] == "point"]
            order = ["point" if c["role"] == "point" else "ref" for c in pressed]
            valid = (valid and order == visual["order"] and len(points) == visual["confirmed"]
                     and all(c.get("occurrence") == i for i, c in enumerate(points))
                     and (not points or (result.get("protocol") and visual["bytes"] > 0
                          and len(points) <= result["session"]["gestures"].get("model", 0)
                          and len(points) <= visual["captures"])))
        elif pressed or visual["confirmed"]:
            count = len(pressed)
            gestures = result["session"]["gestures"]
            # A failed final action or abandoned capture cannot erase a verified prefix.
            valid = (valid and count == visual["confirmed"] and visual["bytes"] > 0
                     and all(c["role"] == "point" and c.get("occurrence") == i for i, c in enumerate(pressed))
                     and result.get("protocol") == [None] and set(gestures) == {"model"}
                     and count <= gestures["model"] <= visual["captures"] <= count + 1
                     and (result.get("sequence") or visual["captures"] == 1))
        if not valid:
            visual["confirmed"] = 0
        if result.get("sequence"):
            visual["complete"] = (valid and visual["confirmed"] >= 2
                                  and visual["confirmed"] == visual["captures"] == result.get("intervals")
                                  and result["session"]["status"] == "exhausted" and not result.get("gap"))
    if not valid:
        result.setdefault("gap", "evidence_mismatch")
        result.pop("functions", None)
        result.pop("per_press", None)


def visit(project, manifest, folder, result):
    record = launchers.surfaces(manifest, {**premap.load_record(manifest), **STARTS.get(result["case"], {})})
    planned = app.plan(record, explore=True, units=technologies.recorded(manifest)["units"],
                       project=project, ui_record=ui_context.recorded(manifest))
    [one] = planned["apps"]
    result["surface"] = one["surface"]
    driver = nullcontext() if result["stage"] == "script" else guided(manifest, one, result)
    with approvals(manifest, result["answers"]), pipeline.analysis_scope(manifest), driver as actions:
        outcome = app.observe(project, planned, folder)
    result["gaps"] = sorted({row["kind"] for row in outcome.get("gaps", [])})
    result["ready"] = [row.get("state") for row in outcome.get("apps", [])]
    measure(manifest, one, folder, result)
    if actions is not None:
        report = app._exploration(folder / "out", 0) or {}
        check_receipt(result, actions, report)


def main(case, stage, *, vision=False, sequence=False, automatic=False, scripted=False):
    if ROOT != Path("/repo") or os.environ.get("UI_BENCHMARK") != "modal":
        raise SystemExit("This benchmark requires the retired VM environment and awaits conversion to GitHub Actions")
    work = Path("/work") / case
    source = json.loads((ROOT / SOURCES[case] / "source.json").read_text())
    project, manifest = work / "project", work / "snapshot" / "manifest.sqlite"
    result = {"case": case, "commit": source["commit"], "date": datetime.now(UTC).date().isoformat(),
              "stage": stage, "answers": [],
              "engine": container.find_engine().name}
    if vision and stage == "hybrid":
        result["vision"] = True
        if automatic:
            result.update(automatic=True, scripted=scripted)
        if sequence:
            result["sequence"] = True
    start = time.monotonic()
    if stage == "prepare":
        prepare(project, manifest, source, result)
    elif stage in ("script", "frontier", "hybrid"):
        folder = work / stage
        folder.mkdir()
        visit(project, manifest, folder, result)
    else:
        raise ValueError(stage)
    result["index"] = index(manifest)
    if stage != "prepare":
        result["advisor_runs"] = len(result.get("session", {}).get("leases", []))
        if result["advisor_runs"]:
            result["profile"] = "scripted" if result.get("scripted") else "openrouter-sonnet"
        else:
            result["usage"] = {"total_tokens": 0}
    result["seconds"] = round(time.monotonic() - start, 2)
    if stage == "hybrid":
        result.update(compare(json.loads((work / "frontier.json").read_text()), result))
    (work / f"{stage}.json").write_text(json.dumps(result, indent=2))
    print("RESULT> " + json.dumps(result), flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--brain"]:
        asyncio.run(brain(vision=sys.argv[2:] == ["--vision"]))
    else:
        flags = sys.argv[3:]
        if flags not in ([], ["--vision"], ["--sequence"], ["--automatic"], ["--automatic", "--offline"]):
            raise SystemExit("Unknown UI benchmark options")
        main(*sys.argv[1:3], vision=bool(flags), sequence=flags == ["--sequence"],
             automatic=flags in (["--automatic"], ["--automatic", "--offline"]),
             scripted=flags == ["--automatic", "--offline"])
