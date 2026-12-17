"""One real Mukade tool loop per synthetic surface under the generic exploration goal."""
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

import agent_adapters
import ui_vision
from daodan.core import engines
from daodan.core.json_snapshot import DECODER
from daodan.core.llm_orchestrator import mask_prompt
from ui_agent import SYSTEM, Observation, Session

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
import llm_gateway  # noqa: E402

CASES = agent_adapters.CASES


def ask(session: Session, url: str, profile: str | None, binary: Path | None, cancelled=lambda: False) -> dict:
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
        argv = [
            env["DAODAN_MUKADE"], "ask", "remote", "-", "--json", "--ephemeral", *target,
            "--system", SYSTEM, "--mcp", json.dumps(server), "--max-tool-rounds", str(session.limit),
            "--timeout", str(ui_vision.SECONDS),
        ]
        if "ui_screenshot" in session.commands:
            argv.extend(["--vision", "--max-vision-bytes", str(ui_vision.LIMIT)])
        state, code, reply, _ = engines._run_tool_json(
            argv,
            stdin_text=mask_prompt(session.goal),
            env=env,
            timeout=ui_vision.SECONDS,
            mukade_dirs=True,
            cancelled=lambda: cancelled() or monotonic() >= session.end,
        )
        return reply if state == "done" and code == 0 and isinstance(reply, dict) else {}


async def run_loop(session: Session, profile: str | None, binary: Path | None) -> dict:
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


def protocol_error(reply: dict, session: Session, profile: str | None) -> str | None:
    """Report only a fixed cause. The model's prose and raw tool arguments stay private."""
    if not reply:
        return "missing_reply"
    if reply.get("schema") != "mukade.ask/1" or reply.get("ok") is not True:
        return "invalid_reply"
    if reply.get("truncated") is not False:
        return "truncated"
    if profile is not None and reply.get("endpoint") != profile:
        return "wrong_endpoint"
    calls = reply.get("tool_calls")
    if (
        type(reply.get("tool_rounds")) is not int
        or not isinstance(calls, list)
        or not calls
        or not len(calls) == reply["tool_rounds"] == len(session.calls)
    ):
        return "round_count"
    if not all(
        isinstance(c, dict) and c.get("server") == "daodan" and c.get("name") == name and c.get("is_error") is False
        for c, name in zip(calls, session.calls)
    ):
        return "tool_trace"
    if not isinstance(reply.get("text"), str) or reply["text"].strip() not in ("DONE", "STOP"):
        return "final_text"
    return None


def verdict(
    session: Session,
    reply: dict,
    protocol_ok: bool,
    evidence_ok: bool,
    vision: bool,
    failure: str | None = None,
) -> str:
    if session.status not in ("active", "exhausted"):
        return session.status
    if failure:
        return failure
    if not protocol_ok:
        return "engine_failed" if not reply else "protocol_error"
    if reply["text"].strip() == "STOP":
        return "stopped"
    if not any(step.get("changed") for step in session.steps):
        return "unconfirmed"
    if not evidence_ok:
        return "evidence_mismatch"
    if session.calls.count("ui_screenshot") != int(vision) or bool(session.image_bytes) != vision:
        return "capture_mismatch"
    return "confirmed"


def decode_crop(response: dict, remaining: int) -> dict:
    encoded = response.get("png")
    if not isinstance(encoded, str):
        raise ValueError("Missing capture")
    png = base64.b64decode(encoded, validate=True)
    if (
        len(png) > remaining
        or len(png) < 24
        or not png.startswith(b"\x89PNG\r\n\x1a\n")
        or struct.unpack_from(">II", png, 16) != (response.get("width"), response.get("height"))
    ):
        raise ValueError("Invalid capture")
    return {**response, "png": png}


async def run_case(case: str, profile: str | None, binary: Path | None) -> dict:
    if case not in CASES:
        raise ValueError("Unknown synthetic task")
    vision = "visual" in CASES[case]
    evidence: dict = {}
    reply: dict = {}

    async def adapter(command):
        if command is None:
            return first
        response = await exchange(command)
        if command.get("capture") and isinstance(response, dict) and response.get("status") == "captured":
            return decode_crop(response, ui_vision.LIMIT - session.image_bytes)
        return response

    session = Session(
        adapter,
        capture=vision,
        share_pixels=vision,
        point=vision,
        seconds=ui_vision.SECONDS,
    )
    failure = None
    phase = "observation_failed"
    try:
        async with agent_adapters.visit(case) as exchange:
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
    matched, details = agent_adapters.evaluate(case, evidence, session.steps)
    error = protocol_error(reply, session, profile)
    valid = error is None
    status = verdict(session, reply, valid, matched, vision, failure)
    events = evidence.get("events")
    if error and reply:
        details["protocol_error"] = error
    return {
        "case": case,
        "profile": profile or "scripted",
        "status": status,
        "steps": session.steps,
        "tools": session.calls,
        "bytes": session.image_bytes,
        "protocol_ok": valid,
        "evidence_ok": matched,
        **details,
        "events": len(events) if isinstance(events, list) else None,
        "passed": status == "confirmed",
    }


def settings(mode: str) -> tuple[str | None, Path]:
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
        if (
            isinstance(chosen, dict)
            and set(chosen) == {"engine", "endpoint"}
            and chosen["engine"] == "remote"
            and chosen["endpoint"] in ui_vision.LOCAL_PROFILES.values()
        ):
            return chosen["endpoint"], ui_vision.local_settings(chosen["endpoint"])[0]
    raise SystemExit("Use --offline or --configured with a supported DAODAN_UI_ENGINE profile")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in CASES:
        raise SystemExit("Select --offline or --configured and one of " + ", ".join(CASES))
    result = asyncio.run(run_case(sys.argv[2], *settings(sys.argv[1])))
    print(json.dumps(result))
    if not result["passed"]:
        raise SystemExit(1)
