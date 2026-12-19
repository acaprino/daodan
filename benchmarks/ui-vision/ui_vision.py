"""One synthetic screenshot, one MCP tool and an optional control with pixels withheld."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from time import monotonic

LIMIT = 128 * 1024
SECONDS = 120
PROMPT = ("Call ui_screenshot exactly once. Read the six digits in the image from left to right. "
          "Reply only with the six digits. If you cannot see them, reply UNKNOWN.")
PRIMARY = "janura-fast"
ALTERNATE = "openrouter-sonnet"
LOCAL_PROFILES = {"--local-janura": PRIMARY, "--local-openrouter": ALTERNATE}
MODEL_FAILURES = {"timeout", "provider_error", "no_call", "unreadable", "mismatch", "truncated"}


def browser_env(playwright: str, home: str) -> dict[str, str]:
    return {"HOME": home, "PATH": os.environ["PATH"], "DAODAN_PLAYWRIGHT": playwright,
            "PLAYWRIGHT_BROWSERS_PATH": os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
            or str(Path.home() / ".cache/ms-playwright")}


def capture(playwright: str) -> tuple[str, bytes]:
    """Run only the synthetic canvas, with neither credentials nor a user browser profile."""
    with tempfile.TemporaryDirectory() as home:
        result = subprocess.run(["node", str(Path(__file__).with_name("canvas.cjs"))], check=True,
                                stdout=subprocess.PIPE, timeout=60, env=browser_env(playwright, home))
    return result.stdout[:6].decode("ascii"), result.stdout[6:]


def serve():
    from mcp.server import MCPServer
    from mcp.server.mcpserver import Image
    from mcp.server.mcpserver.exceptions import ToolError

    # The map server also exposes daodan://project/live, even with its tool list empty.
    server = MCPServer("daodan-ui")

    @server.tool()
    async def ui_screenshot() -> Image:
        """Show the current synthetic screen once."""
        frame = Path("screen.jpeg") if Path("screen.jpeg").is_file() else Path("screen.png")
        if not frame.is_file():
            raise ToolError("Screenshot already consumed")
        pixels = frame.read_bytes()
        frame.unlink()
        return Image(data=pixels, format=frame.suffix[1:])

    server.run(transport="stdio")


def model_env(key: str, folder: str):
    """Keep the other key and the user's home out of the selected Mukade process."""
    network = {name: os.environ[name] for name in ("HTTPS_PROXY", "https_proxy", "NO_PROXY", "no_proxy",
                                                   "SSL_CERT_FILE", "SSL_CERT_DIR") if name in os.environ}
    return {key: os.environ[key], "PATH": os.defpath, "HOME": folder, **network}


def ask(png: bytes, profile: str, prompt: str, *, mukade_path="/opt/mukade/mukade",
        vision=True, evidence=None) -> tuple[str, str]:
    """The reader gets no expected answer. Never log the prompt, reply, image or raw diagnostics."""
    import llm_gateway
    from daodan.core import engines

    if profile not in (PRIMARY, ALTERNATE):
        raise ValueError("Unexpected endpoint")
    key = llm_gateway.profile_config(profile)["key_env"]
    if not os.environ.get(key):
        return "missing_key", ""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        frame = root / ("screen.jpeg" if png.startswith(b"\xff\xd8\xff") else "screen.png")
        frame.write_bytes(png)
        # Keep the second key out of Mukade and both keys out of the MCP subprocess.
        env = llm_gateway.mukade_env(environment=model_env(key, folder),
                                    data_dir=root / "config", mukade_path=mukade_path)
        server = {"name": "daodan", "command": "/usr/bin/env", "cwd": folder,
                  "args": ["-i", sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--stdio"]}
        # MukadeRemote.run intentionally has no image permission. Use Daodan's CLI runner for
        # this invocation only, keeping the tool-round count and truncation flag for the verdict.
        argv = [env["DAODAN_MUKADE"], "ask", "remote", "-", "--json", "--ephemeral", "--endpoint", profile,
                "--timeout", str(SECONDS), "--mcp", json.dumps(server), "--max-tool-rounds", "1"]
        if vision:
            argv += ["--vision", "--max-vision-bytes", str(LIMIT)]
        state, exit_code, reply, _ = engines._run_tool_json(
            argv, stdin_text=prompt, env=env, timeout=SECONDS + 15, mukade_dirs=True,
        )
        consumed = not frame.exists()

    if state == "timeout":
        return "timeout", ""
    if state != "done" or not reply or reply.get("schema") != "mukade.ask/1":
        return "cli_error", ""
    calls = reply.get("tool_calls") or []
    screenshot_ok = (consumed and reply.get("tool_rounds") == 1 and isinstance(calls, list) and len(calls) == 1
                     and isinstance(calls[0], dict) and calls[0].get("name") == "ui_screenshot"
                     and calls[0].get("server") == "daodan" and calls[0].get("is_error") is False)
    if evidence is not None:
        evidence["screenshot_ok"] = screenshot_ok
    if exit_code != 0 or reply.get("ok") is not True:
        error = reply.get("error") or {}
        if not isinstance(error, dict):
            return "cli_error", ""
        if error.get("kind") == "timeout":
            return "timeout", ""
        message = str(error.get("message", ""))
        if message.startswith("the provider"):
            # Mukade's provider.rs reports the status in a fixed diagnostic (`engines.HTTP_ANSWER`). Keep only the number.
            status = message.removeprefix("the provider answered HTTP ")
            if evidence is not None and len(status) == 3 and status.isascii() and status.isdigit():
                evidence["http"] = int(status)
            return "provider_error", ""
        return "cli_error", ""
    if reply.get("endpoint") != profile:
        return "wrong_endpoint", ""
    if not calls:
        return "no_call", ""
    if not screenshot_ok:
        return "tool_error", ""
    if reply.get("truncated") is not False:
        return "truncated", ""
    if not isinstance(reply.get("text"), str):
        return "cli_error", ""
    return "answered", reply["text"].strip()


def read(png: bytes, profile: str, **kwargs) -> tuple[str, str]:
    status, answer = ask(png, profile, PROMPT, **kwargs)
    if status != "answered":
        return status, ""
    if len(answer) != 6 or not answer.isascii() or not answer.isdigit():
        return "unreadable", ""
    return "answered", answer


def measure(expected: str, png: bytes, reader, *, first: str = PRIMARY, allow_openrouter: bool = False) -> list[dict]:
    """Compare outside the reader. A failure of the infrastructure is not a model result."""
    if not (len(expected) == 6 and expected.isascii() and expected.isdigit()
            and png.startswith(b"\x89PNG\r\n\x1a\n") and len(png) <= LIMIT):
        raise ValueError("Invalid canvas capture")
    results = []
    profiles = (PRIMARY, ALTERNATE) if first == PRIMARY and allow_openrouter else (first,)
    for profile in profiles:
        start = monotonic()
        status, answer = reader(png, profile)
        if status == "answered":
            status = "pass" if answer == expected else "mismatch"
        results.append({"profile": profile, "status": status, "bytes": len(png),
                        "seconds": round(monotonic() - start, 2)})
        if status not in MODEL_FAILURES:
            break
    return results


def local_settings(profile: str):
    """Resolve the selected model and pinned CLI before launching a local browser."""
    root = Path(__file__).resolve().parents[2]
    sys.path[:0] = [str(root / "tests"), str(root)]
    import llm_gateway

    config = llm_gateway.profile_config(profile)
    if not llm_gateway.live_enabled(key_env=config["key_env"]):
        raise SystemExit(f"Set DAODAN_LIVE_LLM=1 and provide {config['key_env']}")
    binary = llm_gateway.ensure_mukade()
    if "v" + llm_gateway._verify_mukade_binary(binary) != llm_gateway.MUKADE_TAG:
        raise SystemExit("Use the pinned Mukade release")
    return binary, config["model"]


def local_probe(profile: str, *, control=False):
    """One explicitly selected Linux profile, with no automatic provider switch."""
    from functools import partial

    binary, model = local_settings(profile)
    expected, png = capture(os.environ["DAODAN_PLAYWRIGHT"])
    passed = True
    for vision in ([False, True] if control else [True]):
        evidence = {"vision": vision, "model": model}
        reader = partial(read, mukade_path=binary, vision=vision, evidence=evidence)
        result, = measure(expected, png, reader, first=profile)
        if not vision and result["status"] == "pass":
            result["status"] = "unexpected_control_match"
        passed &= result["status"] == "pass" if vision else result["status"] in ("unreadable", "mismatch")
        print(json.dumps({**result, **evidence}), flush=True)
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    if sys.argv[1:] == ["--stdio"]:
        serve()
    elif len(sys.argv) > 1 and sys.argv[1] in LOCAL_PROFILES and sys.argv[2:] in ([], ["--control"]):
        local_probe(LOCAL_PROFILES[sys.argv[1]], control="--control" in sys.argv)
    else:
        raise SystemExit("Select --local-janura or --local-openrouter, optionally followed by --control")
