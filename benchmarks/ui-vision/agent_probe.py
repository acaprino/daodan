"""One real Mukade tool loop per synthetic browser task. No project, arbitrary URL or OCR."""
import asyncio
import base64
import json
import os
import secrets
import socket
import struct
import sys
import tempfile
from pathlib import Path

import ui_guided
import ui_vision
from daodan.core import engines
from daodan.core.llm_orchestrator import mask_prompt
from ui_agent import SYSTEM, Session

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
import llm_gateway  # noqa: E402

CASES = ("theme", "reports", "web-mixed", "web-partial")


def application(session, path):
    from mcp.server import MCPServer
    from mcp.server.mcpserver import Image
    from pydantic import StrictInt

    server = MCPServer("daodan", log_level="WARNING")

    async def dispatch(name, **args):
        data, png = await session.call(name, **args)
        text = json.dumps(data, ensure_ascii=False)
        return [text, Image(data=png, format="png")] if png else text

    @server.tool()
    async def ui_snapshot():
        """Read the initial view once. Each subsequent tool returns the new view."""
        return await dispatch("ui_snapshot")

    @server.tool()
    async def ui_click(snapshot_id: str, ref: str):
        """Press one button offered in the current view."""
        return await dispatch("ui_click", snapshot_id=snapshot_id, ref=ref)

    if session.vision:
        @server.tool()
        async def ui_screenshot(snapshot_id: str):
            """Request a fresh crop when offered. This invalidates the previous view."""
            return await dispatch("ui_screenshot", snapshot_id=snapshot_id)

    if session.point:
        @server.tool()
        async def ui_click_point(snapshot_id: str, image_id: str, x: StrictInt, y: StrictInt):
            """Press once inside the current crop at pixel (x,y) from the top left."""
            return await dispatch("ui_click_point", snapshot_id=snapshot_id, image_id=image_id, x=x, y=y)

    return server.streamable_http_app(streamable_http_path=path, json_response=True, stateless_http=True)


def ask(session, url, profile, binary):
    # MukadeRemote.run deliberately has no vision switch. Grant this probe a single bounded crop.
    with tempfile.TemporaryDirectory() as home:
        if profile:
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
        if session.vision:
            argv.extend(["--vision", "--max-vision-bytes", str(ui_vision.LIMIT)])
        state, code, reply, _ = engines._run_tool_json(
            argv, stdin_text=mask_prompt(session.goal), env=env, timeout=ui_vision.SECONDS + 15, mukade_dirs=True)
        if state != "done" or code != 0 or not reply:
            return {}
        return reply


async def run_loop(session, profile, binary):
    import uvicorn

    path = "/" + secrets.token_urlsafe(24)
    app = application(session, path + "/mcp")
    if not profile:
        from scripted import respond
        app.add_route(path + "/v1/chat/completions", respond, methods=["POST"])
    config = uvicorn.Config(app, log_config=None, log_level="critical", access_log=False, ws="none")
    server = uvicorn.Server(config)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}{path}"
        task = asyncio.create_task(server.serve(sockets=[sock]))
        try:
            async with asyncio.timeout(10):
                while not server.started:
                    if task.done():
                        raise RuntimeError("MCP startup failed")
                    await asyncio.sleep(.01)
            return await asyncio.to_thread(ask, session, url, profile, binary)
        finally:
            server.should_exit = True
            await task


def tool_result(reply, session, profile):
    calls = reply.get("tool_calls")
    return (reply.get("schema") == "mukade.ask/1" and reply.get("ok") is True
            and reply.get("truncated") is False and isinstance(reply.get("text"), str)
            and reply["text"].strip() == "DONE"
            and (not profile or reply.get("endpoint") == profile)
            and isinstance(calls, list) and len(calls) == reply.get("tool_rounds") == len(session.calls)
            and all(isinstance(c, dict) and c.get("server") == "daodan" and c.get("name") == name
                    and c.get("is_error") is False
                    for c, name in zip(calls, session.calls)))


async def run_case(case, profile, binary):
    if case not in CASES:
        raise ValueError("Unknown synthetic task")
    vision = case in ("web-mixed", "web-partial")
    goal = ui_guided.GOALS["theme" if case == "theme" else "reports"]
    async with ui_guided.visit(case, "agent.cjs") as exchange:
        first = await exchange(None)
        sent = 0

        async def adapter(command):
            nonlocal sent
            response = first if command is None else await exchange(command)
            if isinstance(response, dict) and "png" in response:
                png = base64.b64decode(response["png"], validate=True)
                sent += len(png)
                if (sent > ui_vision.LIMIT or len(png) < 24 or not png.startswith(b"\x89PNG\r\n\x1a\n")
                        or struct.unpack_from(">II", png, 16) != (response.get("width"), response.get("height"))):
                    raise ValueError("Invalid capture")
                response["png"] = png
            return response

        session = Session(adapter, goal=goal, allowed=ui_guided.ALLOWED, capture=vision, share_pixels=vision, point=vision)
        reply = await run_loop(session, profile, binary)
        evidence = await exchange(False)
    labels = [step["button"] for step in session.steps]
    expected = ["Dark"] if case == "theme" else ["Reports", "Weekly", "Save"]
    matched = labels == expected and ui_guided.matches(evidence, labels)
    valid = tool_result(reply, session, profile)
    if session.status == "active":
        session.stop("unconfirmed" if valid else "stopped" if reply.get("text") == "STOP" else "engine_failed")
    return {"case": case, "profile": profile or "scripted", "status": session.status, "steps": session.steps,
            "tools": session.calls, "bytes": sent, "protocol_ok": valid, "evidence_ok": matched,
            "submissions": evidence.get("submissions"), "events": len(evidence.get("events", [])),
            "passed": valid and matched and session.status == "confirmed"
            and session.calls.count("ui_screenshot") == int(vision)}


def settings(mode):
    if mode == "--offline":
        binary = llm_gateway.ensure_mukade()
        if "v" + llm_gateway._verify_mukade_binary(binary) != llm_gateway.MUKADE_TAG:
            raise SystemExit("Use the pinned Mukade release")
        return None, binary
    if mode == "--configured":
        chosen = json.loads(os.environ.get("DAODAN_UI_ENGINE") or "{}")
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
