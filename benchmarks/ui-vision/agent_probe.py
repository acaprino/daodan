"""One real Mukade tool loop per synthetic browser task. No project, arbitrary URL or OCR."""
import asyncio
import base64
import json
import os
import struct
import sys
import tempfile
from pathlib import Path
from threading import Event
from time import monotonic

import ui_guided
import ui_vision
from daodan.core import engines
from daodan.core.json_snapshot import DECODER
from daodan.core.llm_orchestrator import mask_prompt
from ui_agent import SYSTEM, Observation, Session

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
import llm_gateway  # noqa: E402

CASES = ("theme", "reports", "web-mixed", "web-partial")


def ask(session, url, profile, binary, cancelled=lambda: False):
    # MukadeRemote.run deliberately has no vision switch. Only this invocation can receive pixels.
    with tempfile.TemporaryDirectory() as home:
        if profile is not None:
            env = ui_vision.model_env(llm_gateway.profile_config(profile)["key_env"], home)
            target = ["--endpoint", profile]
        else:
            env = {"HOME": home, "PATH": os.defpath}
            target = ["--base-url", url + "/v1", "--model", "scripted"]
        env = llm_gateway.mukade_env(environment=env, data_dir=Path(home) / "config", mukade_path=binary)
        server = {"name": "daodan", "url": url + "/mcp"}
        argv = [env["DAODAN_MUKADE"], "ask", "remote", "-", "--json", "--ephemeral", *target,
                "--system", SYSTEM, "--mcp", json.dumps(server), "--max-tool-rounds", str(session.limit),
                "--timeout", str(ui_vision.SECONDS)]
        if "ui_screenshot" in session.commands:
            argv.extend(["--vision", "--max-vision-bytes", str(ui_vision.LIMIT)])
        state, code, reply, _ = engines._run_tool_json(
            argv, stdin_text=mask_prompt(session.goal), env=env, timeout=ui_vision.SECONDS, mukade_dirs=True,
            cancelled=lambda: cancelled() or monotonic() >= session.end)
        return reply if state == "done" and code == 0 and isinstance(reply, dict) else {}


async def run_loop(session, profile, binary):
    from agent_mcp import serve

    async with serve(session, scripted=profile is None) as url:
        # Cancelling to_thread alone leaves Mukade and its child running until the CLI timeout.
        stop = Event()
        worker = asyncio.create_task(asyncio.to_thread(ask, session, url, profile, binary, stop.is_set))
        try:
            return await asyncio.shield(worker)
        except asyncio.CancelledError:
            session.cancel()
            stop.set()
            await worker
            raise


def tool_result(reply, session, profile):
    """Check the wire trace independently of what the page did."""
    calls = reply.get("tool_calls")
    return (reply.get("schema") == "mukade.ask/1" and reply.get("ok") is True
            and reply.get("truncated") is False and isinstance(reply.get("text"), str)
            and reply["text"].strip() in ("DONE", "STOP")
            and (profile is None or reply.get("endpoint") == profile)
            and type(reply.get("tool_rounds")) is int and isinstance(calls, list) and bool(calls)
            and len(calls) == reply["tool_rounds"] == len(session.calls)
            and all(isinstance(c, dict) and c.get("server") == "daodan" and c.get("name") == name
                    and c.get("is_error") is False for c, name in zip(calls, session.calls)))


def verdict(session, reply, protocol_ok, evidence_ok, vision, failure=None):
    if session.status not in ("active", "confirmed"):
        return session.status
    if failure:
        return failure
    if not protocol_ok:
        return "engine_failed" if not reply else "protocol_error"
    if reply["text"].strip() == "STOP":
        return "stopped"
    if session.status != "confirmed":
        return "unconfirmed"
    if not evidence_ok:
        return "evidence_mismatch"
    if session.calls.count("ui_screenshot") != int(vision) or bool(session.image_bytes) != vision:
        return "capture_mismatch"
    return "confirmed"


def decode_crop(response, remaining):
    encoded = response.get("png")
    if not isinstance(encoded, str):
        raise ValueError("Missing capture")
    png = base64.b64decode(encoded, validate=True)
    if (len(png) > remaining or len(png) < 24 or not png.startswith(b"\x89PNG\r\n\x1a\n")
            or struct.unpack_from(">II", png, 16) != (response.get("width"), response.get("height"))):
        raise ValueError("Invalid capture")
    return {**response, "png": png}


async def run_case(case, profile, binary):
    if case not in CASES:
        raise ValueError("Unknown synthetic task")
    vision = case in ("web-mixed", "web-partial")
    goal = ui_guided.GOALS["theme" if case == "theme" else "reports"]
    evidence, reply = {}, {}

    async def adapter(command):
        if command is None:
            return first
        response = await exchange(command)
        if command.get("capture") and isinstance(response, dict) and response.get("status") == "captured":
            return decode_crop(response, ui_vision.LIMIT - session.image_bytes)
        return response

    session = Session(adapter, goal=goal, allowed=ui_guided.ALLOWED, capture=vision, share_pixels=vision,
                      point=vision, seconds=ui_vision.SECONDS)
    failure = None
    phase = "observation_failed"
    try:
        async with ui_guided.visit(case, "agent.cjs") as exchange:
            first = Observation.model_validate(await exchange(None))
            phase = "engine_failed"
            reply = await run_loop(session, profile, binary)
            phase = "evidence_missing"
            evidence = await exchange(False)
    except (OSError, EOFError, ValueError, RuntimeError):
        failure = phase
        evidence = {}
    if not isinstance(evidence, dict):
        evidence = {}
    labels = [step["button"] for step in session.steps]
    expected = ["Dark"] if case == "theme" else ["Reports", "Weekly", "Save"]
    matched = labels == expected and ui_guided.matches(evidence, labels)
    valid = tool_result(reply, session, profile)
    status = verdict(session, reply, valid, matched, vision, failure)
    submissions, events = evidence.get("submissions"), evidence.get("events")
    return {"case": case, "profile": profile or "scripted", "status": status, "steps": session.steps,
            "tools": session.calls, "bytes": session.image_bytes, "protocol_ok": valid, "evidence_ok": matched,
            "submissions": submissions if type(submissions) is int else None,
            "events": len(events) if isinstance(events, list) else None,
            "passed": status == "confirmed"}


def settings(mode):
    if mode == "--offline":
        binary = llm_gateway.ensure_mukade()
        if "v" + llm_gateway._verify_mukade_binary(binary) != llm_gateway.MUKADE_TAG:
            raise SystemExit("Use the pinned Mukade release")
        return None, binary
    if mode == "--configured":
        try:
            chosen = DECODER.decode(os.environ.get("DAODAN_UI_ENGINE") or "{}")
        except (ValueError, RecursionError):
            raise SystemExit("Invalid DAODAN_UI_ENGINE") from None
        if (isinstance(chosen, dict) and set(chosen) == {"engine", "endpoint"} and chosen["engine"] == "remote"
                and chosen["endpoint"] in ui_vision.LOCAL_PROFILES.values()):
            return chosen["endpoint"], ui_vision.local_settings(chosen["endpoint"])[0]
    raise SystemExit("Use --offline or --configured with a supported DAODAN_UI_ENGINE profile")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in CASES:
        raise SystemExit("Select --offline or --configured and one of " + ", ".join(CASES))
    result = asyncio.run(run_case(sys.argv[2], *settings(sys.argv[1])))
    print(json.dumps(result))
    if not result["passed"]:
        raise SystemExit(1)
