"""One pinned ConvertX snapshot, fresh Kiri state for each arm. No host execution."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
import threading

import agent_probe
import ui_guided
import ui_vision
from daodan.core import container, egress, observed_entries, preparation
from daodan.core.dynamic import app, passive_run, runner
from ui_agent import Observation, Session

HERE = Path(__file__).resolve().parent
DIGEST = "3d7849aa9c148f1520f5e6a62be73b911d5974679a85166d8978e6542df78bf3"
COMMIT = "6c4e3eca96b831efae1932bcd77bc9914e514bd4"
MODES = ("script", "native", "fallback")
GOAL = "Open History and check Select all once on the empty Results list. Never delete or convert anything."
TARGETS = ("History", "Select all")


def isolate(archive, work, mode, interact):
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
    setup = "\n".join(["set -e", 'mkdir -p "$HOME"', f"tar xzf {preparation.IN}/core.tgz -C {driver}",
                       preparation.node.SCRIPTS_PROXY, preparation.BUN_INSTALL,
                       "bun install --frozen-lockfile --ignore-scripts", "bun run build:css",
                       "bun run build:client --sourcemap=linked"])
    env = {**preparation.ENV, "TMPDIR": "/tmp", "DAODAN_PLAYWRIGHT": f"{driver}/package",
           "PLAYWRIGHT_BROWSERS_PATH": "/ms-playwright", "HTTP_ALLOWED": "true", "DAODAN_VERIFY_HTTP": "1"}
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
            project, ["node", f"{driver}/convertx.cjs", mode], image=passive_run.BROWSER_IMAGE,
            prepare=["sh", "-c", setup], registries=preparation.NODE_REGISTRIES, inputs=inputs, env=env,
            out_dir=work / "execution", outputs={"/tmp/out": ["explore-0.json", "proof.json"]},
            timeout=240, prepare_timeout=240, exchange=interact)
    finally:
        stop.set()
        thread.join()
        if old is None:
            os.environ.pop(egress.ANSWERS, None)
        else:
            os.environ[egress.ANSWERS] = old
        print(json.dumps({"network": asked}), file=sys.stderr, flush=True)
    if result["state"] != "done" or result.get("exit_code") != 0:
        raise RuntimeError(result.get("cause") or f"Kiri {result['state']} (exit {result.get('exit_code')})")
    out = work / "execution" / "out"
    return app._exploration(out, 0), runner.checked_json(out / "proof.json", {"type": "object"})


async def guide(exchange, mode, profile, binary):
    first = Observation.model_validate(await exchange(None))
    visual = mode == "fallback"

    async def adapter(command):
        if command is None:
            return first
        reply = await exchange(command)
        if command.get("capture") and isinstance(reply, dict) and reply.get("status") == "captured":
            return agent_probe.decode_crop(reply, ui_vision.LIMIT - session.image_bytes)
        return reply

    session = Session(adapter, goal=GOAL, allowed=TARGETS, capture=visual, point=visual, share_pixels=visual)
    reply = await agent_probe.run_loop(session, profile, binary)
    closed = await exchange(False) == {"closed": True}
    return session, reply, closed


# Expected original function starts, checked against the pinned source. Bun's linked map
# names public/*.ts relative to the generated bundle. Keep minified aliases out of the metric.
LOCATIONS = {
    ("/script.ts", 141): "public/script.ts:141",
    ("/history.ts", 39): "public/history.ts:39",
    ("/history.ts", 45): "public/history.ts:45",
    ("/src/helpers/historySelection.ts", 1): "src/helpers/historySelection.ts:1",
}


def evidence(report, proof, mode):
    if not report or mode not in MODES or not isinstance(proof, dict):
        return {"verified": False}
    controls = [c for page in report["pages"] for c in observed_entries._walk(page.get("controls", []))]
    presses = [c for c in controls if c.get("state") == "pressed"]
    guided = mode != "script"
    totals, visits = report.get("totals", {}), report.get("visits")
    valid = (len(presses) == (3 if guided else 1) and totals.get("pressed") == len(presses)
             and totals.get("failed") == 0 and isinstance(visits, dict)
             and type(visits.get("opened")) is int and visits["opened"] > 0 and visits["opened"] == visits.get("closed")
             and proof.get("history") is guided and proof.get("selected") is guided
             and all(type(proof.get(k)) is int and proof[k] == n for k, n in {"users": 1, "jobs": 1, "file_names": 0}.items()))
    sites = []
    unknown = 0
    for press in presses:
        mapped = set()
        for call in press.get("calls", []):
            location = LOCATIONS.get((call.get("source"), call.get("line")))
            if location and type(call.get("count")) is int and call["count"] > 0:
                mapped.add(location)
            else:
                unknown += 1
        sites.append(mapped)
    if valid:
        arrival = presses[0].get("arrival", {})
        valid = (arrival.get("login") is False and presses[0]["role"] == "button"
                 and any(c["name"] == "History" and c["role"] == "link" for c in arrival["controls"])
                 and sites[0] == {"public/script.ts:141"})
    if valid and guided:
        _, link, checkbox = presses
        valid = (isinstance(report.get("origin"), str) and presses[0].get("revealed") == [link, checkbox]
                 and [(c["role"], c["name"]) for c in presses[1:]] == [("link", TARGETS[0]), ("checkbox", TARGETS[1])]
                 and link.get("navigated") == report["origin"] + "/history" and not checkbox.get("navigated")
                 and not sites[1] and sites[2] == set(LOCATIONS.values()) - sites[0])
    return {"verified": valid and not unknown, "pressed": len(presses), "locations": sorted(set().union(*sites)),
            "unexpected_calls": unknown, "history": proof.get("history") is True, "selected": proof.get("selected") is True,
            "server_intervals_missing": sum(g["kind"] == "call_tree_not_recorded" for g in report.get("gaps", []))}


def evaluate(mode, measures, outcome=None, profile=None):
    if mode == "script":
        return {"mode": mode, **measures, "passed": measures["verified"]}
    if outcome is None:
        return {"mode": mode, "profile": profile, **measures, "status": "no_session", "passed": False}
    session, reply, closed = outcome
    visual = mode == "fallback"
    route = ["point" if visual else "ref", "ref"]
    matched = (closed and measures["verified"] and session.steps == [
        {"button": name, "via": via, "changed": True} for name, via in zip(TARGETS, route)])
    protocol = agent_probe.protocol_error(reply, session, profile)
    status = agent_probe.verdict(session, reply, protocol is None, matched, visual)
    return {"mode": mode, "profile": profile, **measures, "tools": session.calls, "bytes": session.image_bytes,
            "status": status, "passed": status == "confirmed"}


def run(archive, mode):
    profile, binary = (None, None) if mode == "script" else agent_probe.settings("--configured")
    outcome = None

    async def interact(proc):
        nonlocal outcome
        outcome = await guide(ui_guided.channel(proc), mode, profile, binary)

    with tempfile.TemporaryDirectory() as folder:
        report, proof = isolate(archive, Path(folder), mode, interact if binary else None)
        return evaluate(mode, evidence(report, proof, mode), outcome, profile)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in MODES:
        raise SystemExit("Select script, native or fallback and supply the pinned source tarball")
    result = run(Path(sys.argv[2]), sys.argv[1])
    print(json.dumps(result))
    if not result["passed"]:
        raise SystemExit(1)
