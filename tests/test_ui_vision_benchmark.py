"""Offline checks for the synthetic probe. No browser, real Mukade or provider."""
import asyncio
import base64
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from daodan.core import engines

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import ui_vision as probe  # noqa: E402

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
EXPECTED = "635817"
CALL = {"name": "ui_screenshot", "server": "daodan", "is_error": False}


@pytest.mark.skipif(sys.platform != "linux", reason="The benchmark runs under Linux on Modal")
def test_only_the_screenshot_reaches_mcp_once(monkeypatch):
    from mcp import Client, StdioServerParameters

    async def consume(config):
        async with Client(StdioServerParameters(**config)) as client:
            tools = (await client.list_tools()).tools
            assert [tool.name for tool in tools] == ["ui_screenshot"]
            assert not tools[0].input_schema.get("properties")
            assert not (await client.list_resources()).resources
            result = await client.call_tool("ui_screenshot", {})
            assert not result.is_error and result.structured_content is None
            block, = result.content
            assert block.type == "image" and block.mime_type == "image/png"
            assert base64.b64decode(block.data, validate=True) == PNG
            assert (await client.call_tool("ui_screenshot", {})).is_error

    def fake_cli(argv, *, stdin_text, env, timeout, mukade_dirs):
        assert argv[1:4] == ["ask", "remote", "-"]
        assert "--vision" in argv and "--ephemeral" in argv and mukade_dirs
        assert argv[argv.index("--max-tool-rounds") + 1] == "1"
        assert argv[argv.index("--max-vision-bytes") + 1] == str(probe.LIMIT)
        assert argv[argv.index("--endpoint") + 1] == probe.PRIMARY
        assert env["DAODAN_API_KEY"] == "primary-test-key" and "OPENROUTER_API_KEY" not in env
        assert EXPECTED not in stdin_text and EXPECTED not in str(argv)
        assert "primary-test-key" not in str(argv) and base64.b64encode(PNG).decode() not in stdin_text
        config = json.loads(argv[argv.index("--mcp") + 1])
        assert config["command"] == "/usr/bin/env" and config["args"][0] == "-i"
        asyncio.run(asyncio.wait_for(consume(config), timeout=15))
        return "done", 0, {"schema": "mukade.ask/1", "ok": True, "endpoint": probe.PRIMARY,
                           "tool_rounds": 1, "truncated": False, "text": EXPECTED,
                           "tool_calls": [CALL]}, ""

    monkeypatch.setenv("DAODAN_API_KEY", "primary-test-key")
    monkeypatch.setenv("OPENROUTER_API_KEY", "other-test-key")
    monkeypatch.setattr(engines, "_run_tool_json", fake_cli)
    results = probe.measure(EXPECTED, PNG, probe.read, allow_openrouter=True)
    assert [(r["profile"], r["status"]) for r in results] == [(probe.PRIMARY, "pass")]
    assert EXPECTED not in json.dumps(results)


@pytest.mark.parametrize("change,status", [
    ({"tool_calls": []}, "no_call"),
    ({"tool_rounds": 2}, "tool_error"),
    ({"tool_calls": [CALL, CALL]}, "tool_error"),
    ({"tool_calls": [dict(CALL, is_error=True)]}, "tool_error"),
    ({"tool_calls": [dict(CALL, server="another")]}, "tool_error"),
    ({"endpoint": probe.ALTERNATE}, "wrong_endpoint"),
    ({"truncated": True}, "truncated"),
    ({"text": "Code " + EXPECTED}, "unreadable"),
    ({"text": "635818"}, "mismatch"),
    ({"ok": False, "error": {"kind": "timeout"}}, "timeout"),
    ({"ok": False, "error": {"kind": "spawn"}}, "cli_error"),
])
def test_an_answer_alone_never_proves_vision(monkeypatch, change, status):
    def fake_cli(argv, **kwargs):
        config = json.loads(argv[argv.index("--mcp") + 1])
        (Path(config["cwd"]) / "screen.png").unlink()
        reply = {"schema": "mukade.ask/1", "endpoint": probe.PRIMARY, "ok": True, "text": EXPECTED,
                 "tool_calls": [CALL], "tool_rounds": 1,
                 "truncated": False, **change}
        return "done", 0 if reply["ok"] else 1, reply, ""

    monkeypatch.setenv("DAODAN_API_KEY", "test")
    monkeypatch.setattr(engines, "_run_tool_json", fake_cli)
    result, = probe.measure(EXPECTED, PNG, probe.read, allow_openrouter=False)
    assert result["status"] == status


def test_unconsumed_png_cannot_pass_even_with_a_successful_tool_log(monkeypatch):
    def fake_cli(*args, **kwargs):
        return "done", 0, {"schema": "mukade.ask/1", "ok": True, "endpoint": probe.PRIMARY,
                           "tool_calls": [CALL], "tool_rounds": 1, "truncated": False, "text": EXPECTED}, ""

    monkeypatch.setenv("DAODAN_API_KEY", "test")
    monkeypatch.setattr(engines, "_run_tool_json", fake_cli)
    result, = probe.measure(EXPECTED, PNG, probe.read, allow_openrouter=True)
    assert result["status"] == "tool_error"


def test_missing_janura_key_does_not_authorize_another_profile(monkeypatch):
    monkeypatch.delenv("DAODAN_API_KEY", raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    monkeypatch.setattr(engines, "_run_tool_json", lambda *a, **kw: pytest.fail("unexpected CLI"))
    result, = probe.measure(EXPECTED, PNG, probe.read, allow_openrouter=True)
    assert result["status"] == "missing_key"


def test_a_separate_opt_in_allows_only_a_second_attempt_after_model_failure():
    def reader(png, profile):
        assert png == PNG
        return ("timeout", "") if profile == probe.PRIMARY else ("answered", EXPECTED)

    results = probe.measure(EXPECTED, PNG, reader, allow_openrouter=True)
    assert [(r["profile"], r["status"]) for r in results] == [(probe.PRIMARY, "timeout"), (probe.ALTERNATE, "pass")]


@pytest.mark.parametrize("png", [b"", PNG + bytes(probe.LIMIT)])
def test_bad_capture_stops_before_reading(png):
    with pytest.raises(ValueError, match="Invalid canvas"):
        probe.measure(EXPECTED, png, lambda *_: pytest.fail("unexpected call"), allow_openrouter=True)


def test_synthetic_browser_has_no_provider_environment(monkeypatch):
    def run(argv, *, env, **kwargs):
        assert argv[0] == "node" and Path(argv[1]).name == "canvas.cjs"
        assert set(env) == {"HOME", "PATH", "DAODAN_PLAYWRIGHT", "PLAYWRIGHT_BROWSERS_PATH"}
        assert env["HOME"] != os.environ["HOME"] and env["DAODAN_PLAYWRIGHT"] == "/opt/pw"
        return subprocess.CompletedProcess(argv, 0, stdout=EXPECTED.encode() + PNG)

    monkeypatch.setenv("HOME", "/home/test")
    monkeypatch.setenv("DAODAN_API_KEY", "test")
    monkeypatch.setattr(subprocess, "run", run)
    assert probe.capture("/opt/pw") == (EXPECTED, PNG)


def test_local_probe_requires_opt_in_and_stays_on_janura(monkeypatch):
    import llm_gateway

    monkeypatch.setenv("DAODAN_API_KEY", "test")
    monkeypatch.setenv("DAODAN_LIVE_LLM", "0")
    with pytest.raises(SystemExit, match="DAODAN_LIVE_LLM"):
        probe.local_janura()
    monkeypatch.setenv("DAODAN_LIVE_LLM", "1")
    monkeypatch.setenv("DAODAN_PLAYWRIGHT", "/opt/pw")
    monkeypatch.setattr(llm_gateway, "ensure_mukade", lambda: "/opt/test/mukade")
    monkeypatch.setattr(llm_gateway, "_verify_mukade_binary", lambda binary: engines.MUKADE_VERSION)
    monkeypatch.setattr(probe, "capture", lambda _: (EXPECTED, PNG))
    calls = []

    def timeout(png, profile, *, mukade_path, vision, evidence):
        assert vision is True
        calls.append((profile, mukade_path))
        return "timeout", ""

    monkeypatch.setattr(probe, "read", timeout)
    with pytest.raises(SystemExit) as failed:
        probe.local_janura()
    assert failed.value.code == 1 and calls == [(probe.PRIMARY, "/opt/test/mukade")]


def test_paired_control_uses_one_frame_and_exposes_only_safe_failure_details(monkeypatch, capsys):
    import llm_gateway

    monkeypatch.setenv("DAODAN_API_KEY", "test")
    monkeypatch.setenv("DAODAN_LIVE_LLM", "1")
    monkeypatch.setenv("DAODAN_PLAYWRIGHT", "/opt/pw")
    monkeypatch.setattr(llm_gateway, "ensure_mukade", lambda: "/opt/test/mukade")
    monkeypatch.setattr(llm_gateway, "_verify_mukade_binary", lambda binary: engines.MUKADE_VERSION)
    frames = iter([(EXPECTED, PNG)])
    monkeypatch.setattr(probe, "capture", lambda _: next(frames))

    def fake_cli(argv, **kwargs):
        frame = Path(json.loads(argv[argv.index("--mcp") + 1])["cwd"]) / "screen.png"
        assert frame.read_bytes() == PNG
        frame.unlink()
        assert argv[argv.index("--endpoint") + 1] == probe.PRIMARY
        vision = "--vision" in argv
        assert ("--max-vision-bytes" in argv) == vision
        reply = {"schema": "mukade.ask/1", "endpoint": probe.PRIMARY, "ok": not vision,
                 "tool_calls": [CALL], "tool_rounds": 1, "truncated": False, "text": "UNKNOWN"}
        if vision:
            reply["error"] = {"kind": "failed", "message": "the provider answered HTTP 400"}
        return "done", int(vision), reply, "private"

    monkeypatch.setattr(engines, "_run_tool_json", fake_cli)
    with pytest.raises(SystemExit) as failed:
        probe.local_janura(control=True)
    assert failed.value.code == 1
    output = capsys.readouterr().out
    assert "private" not in output and "UNKNOWN" not in output and EXPECTED not in output
    control, live = map(json.loads, output.splitlines())
    assert control["vision"] is False and control["status"] == "unreadable"
    assert live["vision"] is True and live["status"] == "provider_error" and live["http"] == 400
    assert control["screenshot_ok"] and live["screenshot_ok"]
