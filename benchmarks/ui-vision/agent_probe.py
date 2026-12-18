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
from ui_agent import ACTIONS, SYSTEM, Observation, Session

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
import llm_gateway  # noqa: E402

CASES = agent_adapters.CASES
# The kinds of a `mukade.ask/1` failure object (Mukade's `ErrorKind`, src/ask.rs): fixed words, never its message.
ENGINE_FAILURES = frozenset({"unsupported", "invalid", "spawn", "timeout", "interrupted", "failed", "answer"})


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
        system = Path(home) / "system.txt"  # Mukade's --system-file: never argv, which caps a command's length
        system.write_text(SYSTEM, encoding="utf-8", newline="")
        argv = [
            env["DAODAN_MUKADE"], "ask", "remote", "-", "--json", "--ephemeral", *target,
            "--system-file", str(system), "--mcp", json.dumps(server), "--max-tool-rounds", str(session.limit),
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
        # A failure is a JSON object too (exit 2, 4 or 5): its kind says why no model answered.
        return reply if state == "done" and isinstance(reply, dict) else {}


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


def protocol_error(
    reply: dict, session: Session, profile: str | None, made: list[str] | None = None,
) -> str | None:
    """Report only a fixed cause. The model's prose and raw tool arguments stay private.

    `made` are the calls the session accepted from this reply's loop: all of them by default,
    one lease's in a session the planner shares (`lease_errors`).
    """
    made = session.calls if made is None else made
    if not reply:
        return "missing_reply"
    if engine_failed(reply):
        kind = reply["error"].get("kind") if isinstance(reply.get("error"), dict) else None
        return "engine_" + kind if kind in ENGINE_FAILURES else "engine_failed"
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
        or not len(calls) == reply["tool_rounds"] == len(made)
    ):
        return "round_count"
    if not all(
        isinstance(c, dict) and c.get("server") == "daodan" and c.get("name") == name and c.get("is_error") is False
        for c, name in zip(calls, made)
    ):
        return "tool_trace"
    if not isinstance(reply.get("text"), str) or reply["text"].strip() not in ("DONE", "STOP"):
        return "final_text"
    return None


def engine_failed(reply: dict) -> bool:
    """No reply, or Mukade's own failure object: the model never answered, so no protocol was broken."""
    return not reply or (reply.get("schema") == "mukade.ask/1" and reply.get("ok") is False)


def lease_errors(session: Session, profile: str | None) -> list[str | None]:
    """One fixed cause, or None, per lease the planner gave the model: its own calls and its reply.

    A call the model sent after the planner took the session back was never accepted, so the
    counts of that lease disagree (`round_count`) while the planner's later gestures stay valid.
    """
    found = []
    for lease in session.leases:
        start = int(lease["start"])
        made = session.calls[start : start + int(lease["calls"])]
        reply = lease.get("reply")
        found.append(protocol_error(reply if isinstance(reply, dict) else {}, session, profile, made))
    return found


def verdict(
    session: Session,
    reply: dict,
    protocol_ok: bool,
    evidence_ok: bool,
    vision: bool,
    failure: str | None = None,
) -> str:
    # A budget the last verified gesture spent is a clean end with controls still offered. One
    # that refused a call or ran out of time is not.
    if session.status not in ("active", "exhausted") and not (session.status == "budget" and session.spent):
        return session.status
    if failure:
        return failure
    if not protocol_ok:
        return "engine_failed" if engine_failed(reply) else "protocol_error"
    if reply["text"].strip() == "STOP":
        return "stopped"
    if not any(step.get("changed") for step in session.steps):
        return "unconfirmed"
    if not evidence_ok:
        return "evidence_mismatch"
    if session.calls.count("ui_screenshot") != int(vision) or bool(session.image_bytes) != vision:
        return "capture_mismatch"
    return "confirmed"


def hybrid_verdict(session: Session, protocol_ok: bool, evidence_ok: bool, crops: int, failure: str | None) -> str:
    """A shared session passes on evidence: each lease kept the protocol, the app's own log
    agrees, a point was always the model's and a reference never was, one crop per visual step."""
    if failure:
        return failure
    if session.status != "exhausted":
        return session.status
    if not protocol_ok or session.late_calls:
        return "protocol_error"
    replies = [lease.get("reply") for lease in session.leases]
    if any(not isinstance(r, dict) or r["text"].strip() != "DONE" for r in replies):
        return "stopped"
    if not evidence_ok or any((s["via"] == "point") != (s.get("by") == "model") for s in session.steps):
        return "evidence_mismatch"
    if session.calls.count("ui_screenshot") != crops or bool(session.image_bytes) != bool(crops):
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


async def run_case(case: str, profile: str | None, binary: Path | None, *, hybrid: bool = False) -> dict:
    """One session on one synthetic surface. With `hybrid` the planner drives and leases the model."""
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
        actions=ACTIONS if hybrid else 0,
    )
    failure = None
    phase = "observation_failed"
    try:
        async with agent_adapters.visit(case) as exchange:
            first = Observation.model_validate(await exchange(None))
            phase = "engine_failed"
            if hybrid:
                await session.explore(lambda leased: run_loop(leased, profile, binary))
            else:
                reply = await run_loop(session, profile, binary)
            phase = "evidence_missing"
            evidence = await exchange(False)
    except (OSError, EOFError, ValueError, RuntimeError):
        failure = phase
        evidence = {}
    if not isinstance(evidence, dict):
        evidence = {}
    matched, details = agent_adapters.evaluate(case, evidence, session.steps)
    if hybrid:
        error = next((cause for cause in lease_errors(session, profile) if cause), None)
        valid = error is None
        status = hybrid_verdict(session, valid, matched, agent_adapters.CASES[case].count("visual"), failure)
        details.update(mode="hybrid", **{k: session.summary()[k] for k in ("gestures", "leases", "closure")},
                       model_calls=session.authors.count("model"))
    else:
        error = protocol_error(reply, session, profile)
        valid = error is None
        status = verdict(session, reply, valid, matched, vision, failure)
    events = evidence.get("events")
    if error and (reply or hybrid):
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
    if len(sys.argv) not in (3, 4) or sys.argv[2] not in CASES or sys.argv[3:] not in ([], ["--hybrid"]):
        raise SystemExit("Select --offline or --configured and one of " + ", ".join(CASES)
                         + ", then --hybrid for the planner with the model on lease")
    result = asyncio.run(run_case(sys.argv[2], *settings(sys.argv[1]), hybrid=len(sys.argv) == 4))
    print(json.dumps(result))
    if not result["passed"]:
        raise SystemExit(1)
