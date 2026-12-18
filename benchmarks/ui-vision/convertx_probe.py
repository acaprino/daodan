"""One pinned ConvertX snapshot, fresh Kiri state for each arm. Generic open exploration, no host execution."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
import threading
from time import monotonic

import agent_probe
import ui_guided
import ui_vision
from daodan.core import container, egress, observed_entries, preparation
from daodan.core.dynamic import app, javascript, passive_run, runner
from daodan.core.json_snapshot import DECODER
from ui_agent import ACTIONS, GOAL, Observation, Session

HERE = Path(__file__).resolve().parent
DIGEST = "3d7849aa9c148f1520f5e6a62be73b911d5974679a85166d8978e6542df78bf3"
COMMIT = "6c4e3eca96b831efae1932bcd77bc9914e514bd4"
MODES = ("script", "frontier", "native", "fallback", "hybrid")
MODEL_MODES = ("native", "fallback", "hybrid")

# Baseline reference starts on the pinned revision. Bun's linked source map names public/*.ts
# relative to the generated bundle while helper modules keep /src/... paths.
LOCATIONS = {
    ("/script.ts", 141): "public/script.ts:141",
    ("/history.ts", 39): "public/history.ts:39",
    ("/history.ts", 45): "public/history.ts:45",
    ("/src/helpers/historySelection.ts", 1): "src/helpers/historySelection.ts:1",
}
PUBLIC_BUNDLES = {"/script.ts": "public/script.ts", "/history.ts": "public/history.ts", "/results.ts": "public/results.ts"}


def _mapped_location(source: object, line: object) -> str | None:
    if not isinstance(source, str) or type(line) is not int or line <= 0:
        return None
    if known := LOCATIONS.get((source, line)):
        return known
    if bundle := PUBLIC_BUNDLES.get(source):
        return f"{bundle}:{line}"
    if source.startswith("/src/") and source.endswith((".ts", ".tsx")) and ".." not in source:
        return f"{source.removeprefix('/')}:{line}"
    return None


def isolate(archive: Path, work: Path, mode: str, interact, server: bool = False):
    if mode not in MODES or (mode == "script") != (interact is None):
        raise ValueError("Invalid arm")
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("Unexpected ConvertX archive")
        stream.seek(0)
        with tarfile.open(fileobj=stream) as source:
            source.extractall(work, filter="data")
    project = work / ("ConvertX-" + COMMIT)
    driver = f"{preparation.T}/probe"
    inputs = {f"{driver}/{name}": app.DRIVER.parent / name for name in ("app.cjs", "explore.cjs", "login_wall.cjs")}
    inputs.update({f"{driver}/{name}": HERE / name for name in ("agent_driver.cjs", "convertx.cjs")})
    inputs[f"{preparation.IN}/core.tgz"] = preparation.fetched(*passive_run.CORE)
    setup = "\n".join([
        "set -e",
        'mkdir -p "$HOME"',
        f"tar xzf {preparation.IN}/core.tgz -C {driver}",
        preparation.node.SCRIPTS_PROXY,
        preparation.BUN_INSTALL,
        "bun install --frozen-lockfile --ignore-scripts",
        "bun run build:css",
        "bun run build:client --sourcemap=linked",
    ])
    env = {
        **preparation.ENV,
        "TMPDIR": "/tmp",
        "DAODAN_PLAYWRIGHT": f"{driver}/package",
        "PLAYWRIGHT_BROWSERS_PATH": "/ms-playwright",
        "HTTP_ALLOWED": "true",
        "DAODAN_VERIFY_HTTP": "1",
    }
    if server:
        # Experiment: Bun's served process under a preload that keeps the call sites of each
        # interval (`bun_serve.cjs`). The product records Bun only under `bun test`.
        loader = work / "loader.cjs"
        loader.write_bytes(javascript.BUN_RECORDER.read_bytes()
                           + b"\nmodule.exports = { watchProject, sharedRecorder };\n")
        inputs.update({
            f"{driver}/loader.cjs": loader,
            f"{driver}/{javascript.RECORDER.name}": javascript.RECORDER,
            f"{driver}/bun_serve.cjs": HERE / "bun_serve.cjs",
        })
        install = "bun install --frozen-lockfile --ignore-scripts"
        setup = setup.replace(install, f"npm install -g --prefix {preparation.T}/npm --ignore-scripts --no-audit"
                              f" --no-fund --loglevel=error @babel/core@{javascript.BABEL} >&2\n{install}", 1)
        env["CONVERTX_PRELOAD"] = f"{driver}/bun_serve.cjs"
        env["DAODAN_APP_ENV"] = json.dumps({
            "DYN_ROOT": "/work",
            "DYN_BABEL": javascript.CORE,
            "DYN_INTERVAL_DIR": "/tmp/out/intervals",
        })
    asked, stop = [], threading.Event()
    key = egress.name(project)

    def answer():
        while not stop.is_set():
            try:
                for row in egress.pending(key):
                    egress.reply(key, [row["host"]], "once")
                    asked.append({"host": row["host"], "port": row.get("port"), "reply": "once"})
            except (OSError, ValueError):
                pass
            stop.wait(0.3)

    old = os.environ.get(egress.ANSWERS)
    os.environ[egress.ANSWERS] = "app"
    thread = threading.Thread(target=answer, daemon=True)
    thread.start()
    try:
        result = container.run_in_container(
            project,
            ["node", f"{driver}/convertx.cjs", mode],
            image=passive_run.BROWSER_IMAGE,
            prepare=["sh", "-c", setup],
            registries=preparation.NODE_REGISTRIES,
            inputs=inputs,
            env=env,
            out_dir=work / "execution",
            outputs={"/tmp/out": ["explore-0.json", "proof.json", "app-0.json"]},
            timeout=240,
            prepare_timeout=240,
            exchange=interact,
        )
    finally:
        stop.set()
        thread.join()
        if old is None:
            os.environ.pop(egress.ANSWERS, None)
        else:
            os.environ[egress.ANSWERS] = old
        print(json.dumps({"network": asked}), file=sys.stderr, flush=True)
    if result["state"] != "done" or result.get("exit_code") != 0:
        # The app's own record (state, exit, masked tail): why a served app never answered.
        record = runner.checked_json(work / "execution" / "out" / "app-0.json", {"type": "object"})
        print(json.dumps({"app": record}), file=sys.stderr, flush=True)
        raise RuntimeError(result.get("cause") or f"Kiri {result['state']} (exit {result.get('exit_code')})")
    out = work / "execution" / "out"
    return app._exploration(out, 0), runner.checked_json(out / "proof.json", {"type": "object"})


async def guide(exchange, mode: str, profile: str | None, binary: Path | None):
    first = Observation.model_validate(await exchange(None))
    visual = mode in ("fallback", "hybrid")
    hybrid = mode == "hybrid"

    async def adapter(command):
        if command is None:
            return first
        reply = await exchange(command)
        if command.get("capture") and isinstance(reply, dict) and reply.get("status") == "captured":
            return agent_probe.decode_crop(reply, ui_vision.LIMIT - session.image_bytes)
        if isinstance(reply, dict) and reply.get("status") == "executed":
            return {**reply, "code": _browser_interval(reply.get("code"))}
        return reply

    # The planner's arms share one gesture budget, so frontier and hybrid start from the same terms.
    session = Session(adapter, goal=GOAL, capture=visual, point=visual, share_pixels=visual,
                      actions=ACTIONS if mode in ("frontier", "hybrid") else 0)
    if mode == "frontier":
        await session.explore()
        reply = None
    elif hybrid:
        # One session: the planner asks Mukade only for the crop, then takes the session back.
        await session.explore(lambda leased: agent_probe.run_loop(leased, profile, binary))
        reply = None
    else:
        reply = await agent_probe.run_loop(session, profile, binary)
    closed = await exchange(False) == {"closed": True}
    return session, reply, closed


def _browser_interval(raw: object) -> dict | None:
    """Canonical source locations, and the server sites' file and line when the app's recorder answered.
    A missing measurement differs from zero calls."""
    if not isinstance(raw, dict) or set(raw) - {"server_sites"} != {"recorded", "calls"} or raw["recorded"] is not True:
        return None
    if not isinstance(raw["calls"], list):
        return None
    server = raw.get("server_sites")
    if "server_sites" in raw and not (isinstance(server, list) and all(
        isinstance(site, dict) and set(site) == {"file", "line"} and isinstance(site["file"], str) and site["file"]
        and type(site["line"]) is int and site["line"] > 0 for site in server
    )):
        return None
    calls = []
    for call in raw["calls"]:
        if not isinstance(call, dict) or set(call) != {"source", "line", "count"}:
            return None
        location = _mapped_location(call["source"], call["line"])
        if not location or type(call["count"]) is not int or call["count"] < 1:
            return None
        calls.append({**call, "source": location.rsplit(":", 1)[0]})
    return {"recorded": True, "calls": calls, **({"server_sites": server} if "server_sites" in raw else {})}


def _guided_walk_ok(
    origin: str,
    arrival_url: str,
    guided_presses: list[dict],
    sites: list[set[str]],
    baseline_sites: set[str],
) -> tuple[bool, set[str]]:
    current = arrival_url
    routes = {current}
    actions: set[tuple[str, str, str]] = set()
    for press, press_sites in zip(guided_presses, sites):
        role, name = press.get("role"), press.get("name")
        if not isinstance(role, str) or not role or not isinstance(name, str) or not name:
            return False, routes
        action = (current, role, name)
        if action in actions:
            return False, routes
        actions.add(action)
        navigated = press.get("navigated")
        if role == "link":
            if (
                not isinstance(navigated, str)
                or not navigated.startswith(origin + "/")
                or navigated == current
                or (press_sites - baseline_sites)
            ):
                return False, routes
            current = navigated
            routes.add(current)
        elif navigated:
            return False, routes
    return True, routes


def evidence(report: dict | None, proof: dict | None, mode: str) -> dict:
    if not report or mode not in MODES or not isinstance(proof, dict):
        return {"verified": False}
    controls = [c for page in report["pages"] for c in observed_entries._walk(page.get("controls", []))]
    presses = [c for c in controls if c.get("state") == "pressed"]
    guided = mode != "script"
    totals, visits = report.get("totals", {}), report.get("visits")
    valid = (
        (len(presses) >= 3 if guided else len(presses) == 1)
        and totals.get("pressed") == len(presses)
        and totals.get("failed") == 0
        and isinstance(visits, dict)
        and type(visits.get("opened")) is int
        and visits["opened"] > 0
        and visits["opened"] == visits.get("closed")
        and all(type(proof.get(k)) is int and proof[k] == n for k, n in {"users": 1, "jobs": 1, "file_names": 0}.items())
    )
    sites: list[set[str]] = []
    unknown = 0
    for press in presses:
        mapped: set[str] = set()
        for call in press.get("calls", []):
            location = _mapped_location(call.get("source"), call.get("line"))
            if location and type(call.get("count")) is int and call["count"] > 0:
                mapped.add(location)
            else:
                unknown += 1
        sites.append(mapped)
    origin = report.get("origin")
    routes: set[str] = set()
    if valid:
        arrival = presses[0].get("arrival", {})
        start_url = arrival.get("url") if isinstance(arrival.get("url"), str) else (f"{origin}/" if isinstance(origin, str) else "")
        routes = {start_url} if start_url else set()
        valid = (
            arrival.get("login") is False
            and presses[0].get("role") == "button"
            and any(c.get("role") == "link" and c.get("name") for c in arrival.get("controls", []))
            and sites[0] == {"public/script.ts:141"}
        )
    if valid and guided:
        guided_presses = presses[1:]
        walk_ok, routes = (
            _guided_walk_ok(origin, next(iter(routes)), guided_presses, sites[1:], sites[0])
            if isinstance(origin, str) and routes
            else (False, set())
        )
        discovered_code = set().union(*sites[1:]) - sites[0]
        valid = (
            presses[0].get("revealed") == guided_presses
            and walk_ok
            and len(routes) >= 2
            and len(discovered_code) >= 3
        )
    all_locations = sorted(set().union(*sites)) if sites else []
    return {
        "verified": valid and not unknown,
        "pressed": len(presses),
        "guided_names": [str(c.get("name", "")) for c in presses[1:]],
        "guided_sites": [sorted(group) for group in sites[1:]],
        # What the session must have counted on the server side for each guided press (`ui_memory`, `server:`).
        "guided_server": [
            sorted({f"server:{site.get('file')}:{site.get('line')}" for site in press["server_sites"]
                    if isinstance(site, dict) and isinstance(site.get("file"), str) and type(site.get("line")) is int})
            if isinstance(press.get("server_sites"), list) else []
            for press in presses[1:]
        ],
        "routes": len(routes),
        "locations": all_locations,
        "unexpected_calls": unknown,
        "server_intervals_missing": sum(g["kind"] == "call_tree_not_recorded" for g in report.get("gaps", [])),
        # Per press: None without a recorded interval, 0 for an interval with no call, else its
        # distinct call sites. Callers on the server, never a handler and never browser coverage.
        "server_sites": [
            len(press["server_sites"]) if isinstance(press.get("server_sites"), list) else None
            for press in presses
        ],
    }


def evaluate(mode: str, measures: dict, outcome=None, profile: str | None = None) -> dict:
    public = {k: v for k, v in measures.items() if k not in {"guided_names", "guided_sites", "guided_server"}}
    if mode == "script":
        return {"mode": mode, **public, "passed": measures["verified"]}
    if outcome is None:
        return {"mode": mode, "profile": profile, **public, "status": "no_session", "passed": False}
    session, reply, closed = outcome
    def side(server: bool) -> list:
        return [sorted(d for d in i.profile.declarations if d.startswith("server:") == server)
                if i.profile is not None else None for i in session.memory.intervals]

    # Browser and server locations are compared apart, each with what the app's own report recorded.
    live, server = side(False), side(True)
    expected = [found if interval is not None else None
                for found, interval in zip(measures.get("guided_server", []), live)]
    same_intervals = len(live) == len(session.steps) and live == measures.get("guided_sites") and server == expected
    visual = mode == "fallback"
    if mode == "hybrid":
        # Whoever chose it, a point is the model's and a reference the planner's or the model's own.
        route_ok = all(s["via"] == "ref" or s.get("by") == "model" for s in session.steps)
    else:
        expected_via = ["point" if visual else "ref", *(["ref"] * max(0, len(session.steps) - 1))]
        route_ok = [s["via"] for s in session.steps] == expected_via
    matched = (
        closed
        and same_intervals
        and measures["verified"]
        and bool(session.steps)
        and [s["button"] for s in session.steps] == measures.get("guided_names")
        and route_ok
    )
    replies = [reply] if isinstance(reply, dict) else []
    if mode == "frontier":
        protocol = None
        status = session.status
        if status == "exhausted":
            valid = matched and reply is None and not session.image_bytes and profile is None
            status = "confirmed" if valid else "evidence_mismatch"
    elif mode == "hybrid":
        replies = [lease["reply"] for lease in session.leases if isinstance(lease.get("reply"), dict)]
        protocol = next((cause for cause in agent_probe.lease_errors(session, profile) if cause), None)
        status = session.status
        if status == "exhausted":
            crops = session.calls.count("ui_screenshot")
            valid = (
                matched and protocol is None and not session.late_calls
                and crops == sum(lease["reason"] == "visual_gap" for lease in session.leases) == 1
                and bool(session.image_bytes)
                and all(r["text"].strip() == "DONE" for r in replies)
            )
            status = "confirmed" if valid else "protocol_error" if protocol else "evidence_mismatch"
    else:
        protocol = agent_probe.protocol_error(reply, session, profile)
        status = agent_probe.verdict(session, reply, protocol is None, matched, visual)
    summary = session.summary()
    return {
        "mode": mode,
        "profile": profile,
        **public,
        "tools": session.calls,
        "bytes": session.image_bytes,
        "states": len(session.memory.nodes),
        "edges": summary["edges"],
        "ledger": summary["ledger"],
        "pending": summary["ledger"]["pending"],
        "pending_reasons": summary["pending_reasons"],
        "closure": summary["closure"],
        "gestures": summary["gestures"],
        "leases": summary["leases"],
        "model_calls": session.authors.count("model"),
        "model_runs": len(replies),
        "tokens": _usage(replies),
        "intervals": summary["code"]["intervals"],
        **({"protocol_error": protocol} if protocol else {}),
        "intervals_match": same_intervals,
        # New locations per guided press, each side apart: `server:` units come from the app's recorder.
        "new_browser_sites": [sum(not u.startswith("server:") for u in i.new_units) if i.new_units is not None else None
                              for i in session.memory.intervals],
        "new_server_sites": [sum(u.startswith("server:") for u in i.new_units) if i.new_units is not None else None
                             for i in session.memory.intervals],
        "status": status,
        "passed": status == "confirmed",
    }


def _usage(replies: list[dict]) -> dict[str, int]:
    """Token counts Mukade reported, summed over the runs. Only whole numbers leave the reply."""
    total: dict[str, int] = {}
    for reply in replies:
        usage = reply.get("usage")
        for key, value in (usage.items() if isinstance(usage, dict) else ()):
            if isinstance(key, str) and type(value) is int and value >= 0:
                total[key] = total.get(key, 0) + value
    return total


def run(archive: Path, mode: str, engine: str = "--configured", server: bool = False, relay: bool = False) -> dict:
    """One arm. With `relay` the session runs on another host (`brain`): this one carries the driver's
    lines on its own stdin and stdout and prints the app's own evidence, so a model's key never enters
    the machine that runs the project (`modal_kiri.py`)."""
    profile, binary = agent_probe.settings(engine) if mode in MODEL_MODES and not relay else (None, None)
    outcome = None
    started = monotonic()

    async def interact(proc):
        nonlocal outcome
        outcome = await guide(ui_guided.channel(proc), mode, profile, binary)

    async def carry(proc):
        # The protocol alternates: the driver's line, then the session's, until the driver says closed.
        while line := await proc.stdout.readline():
            print("UI> " + line.decode("utf-8").rstrip("\n"), flush=True)
            if DECODER.decode(line.decode("utf-8")) == {"closed": True}:
                return
            answer = await asyncio.to_thread(sys.stdin.readline)
            if not answer.startswith("UI< "):
                return
            proc.stdin.write(answer[4:].encode("utf-8"))
            await proc.stdin.drain()

    with tempfile.TemporaryDirectory() as folder:
        guided = None if mode == "script" else carry if relay else interact
        report, proof = isolate(archive, Path(folder), mode, guided, server)
        measures = evidence(report, proof, mode)
    if relay:
        print("MEASURES> " + json.dumps(measures), flush=True)
        return {"mode": mode, "relay": True, "seconds": round(monotonic() - started)}
    result = evaluate(mode, measures, outcome, profile)
    # Preparation and app start included: the arms differ only in who chooses the gestures.
    return {**result, "server_recorder": server, "seconds": round(monotonic() - started)}


def brain(mode: str, engine: str) -> dict:
    """The session and Mukade of a relayed arm: the driver's lines arrive on stdin (`UI> `) and the
    commands leave on stdout (`UI< `), then the evidence the project's host measured (`MEASURES> `)."""
    profile, binary = agent_probe.settings(engine)
    started = monotonic()

    async def exchange(command):
        if command is not None:
            print("UI< " + json.dumps(command), flush=True)
        line = await asyncio.wait_for(asyncio.to_thread(sys.stdin.readline), 90)
        if not line.startswith("UI> "):
            raise EOFError("Relay closed")
        return DECODER.decode(line[4:])

    outcome = asyncio.run(guide(exchange, mode, profile, binary))
    line = sys.stdin.readline()
    measures = DECODER.decode(line.removeprefix("MEASURES> ")) if line.startswith("MEASURES> ") else {"verified": False}
    return {**evaluate(mode, measures, outcome, profile), "relay": True, "seconds": round(monotonic() - started)}


if __name__ == "__main__":
    options = set(sys.argv[3:])
    if len(sys.argv) >= 3 and sys.argv[1] in MODEL_MODES and sys.argv[2] == "--brain" and options <= {"--offline"}:
        result = brain(sys.argv[1], "--offline" if "--offline" in options else "--configured")
        print("RESULT> " + json.dumps(result), flush=True)
        raise SystemExit(0 if result["passed"] else 1)
    if len(sys.argv) < 3 or sys.argv[1] not in MODES or not options <= {"--offline", "--server", "--relay"}:
        raise SystemExit("Select script, frontier, native, fallback or hybrid and supply the pinned source "
                         "tarball, then --offline for the scripted endpoint, --server for Bun's call sites and "
                         "--relay to carry the session to another host; or a model arm and --brain on that host")
    result = run(Path(sys.argv[2]), sys.argv[1], "--offline" if "--offline" in options else "--configured",
                 "--server" in options, "--relay" in options)
    print("RESULT> " + json.dumps(result), flush=True)
    if not result.get("passed", result.get("relay")):
        raise SystemExit(1)
