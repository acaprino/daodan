"""One scripted start and verified, single-use Playwright actions. No live model or project."""
import asyncio
import json
import os
import sys
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

from daodan.core.dynamic import ui_session

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import ui_guided  # noqa: E402

VIEW = {"snapshot_id": "s1", "heading": "Preferences", "buttons": ["Dark", "Light"], "confirmed": False}
COMMAND = {"snapshot_id": "s1", "ref": "r0"}


def answer(text):
    return {"state": "done", "text": text}


def run(adapter, engine, **kwargs):
    return asyncio.run(ui_session.guide(adapter, engine, goal="Use dark mode", allowed=("Dark", "Light"), **kwargs))


@pytest.mark.parametrize("reply,reason", [
    ('{"snapshot_id":"s0","ref":"r0"}', "stale"),
    ('{"snapshot_id":"s1","ref":"e4"}', "denied"),
    ('{"snapshot_id":"s1","ref":"r0","selector":"body"}', "invalid"),
    ('{"snapshot_id":"s1","ref":"r0","ref":"r1"}', "invalid"),
    ('{"snapshot_id":"s1","ref":null}', "stopped"),
    ('{"snapshot_id":"s1","ref":false}', "denied"),
    ('{"confirmed":true}', "invalid"),
    ('[100,200]', "invalid"),
    ('\u0060\u0060\u0060json {"snapshot_id":"s1","ref":"r0"}\u0060\u0060\u0060', "invalid"),
])
def test_one_closed_proposal_or_no_dispatch(reply, reason):
    adapter = AsyncMock(return_value=VIEW)
    result = run(adapter, Mock(run=Mock(return_value=answer(reply))))
    assert result["status"] == reason
    adapter.assert_awaited_once_with(None)


@pytest.mark.parametrize("response,reason", [
    (TimeoutError("private"), "unknown"),
    (EOFError("private"), "unknown"),
    ({"status": "blocked"}, "blocked"),
    ({"status": "executed", "hit": "Light", "view": {"confirmed": True}}, "event_mismatch"),
    ({"status": "executed", "hit": "Dark", "view": None}, "observation_failed"),
    ({"status": "executed", "hit": "Dark", "view": VIEW}, "stale"),
    ({"status": "executed", "hit": "Dark", "view": {**VIEW, "confirmed": True}}, "stale"),
])
def test_consumed_even_on_failure(response, reason):
    adapter = AsyncMock(side_effect=[VIEW, response])
    result = run(adapter, Mock(run=Mock(return_value=answer(json.dumps(COMMAND)))))
    assert result["status"] == reason
    assert [call.args for call in adapter.await_args_list] == [(None,), (COMMAND,)]
    assert "private" not in json.dumps(result)
    if reason == "observation_failed":
        assert result["steps"][0]["status"] == "executed"


def test_no_provider_no_progress_or_no_budget():
    engine = Mock()
    assert run(AsyncMock(return_value=VIEW), None)["status"] == "no_engine"
    assert run(AsyncMock(return_value=VIEW), engine, turns=0)["status"] == "budget"
    for buttons in ([], ["Dark", "Dark"], ["Remove account"]):
        assert run(AsyncMock(return_value={**VIEW, "buttons": buttons}), engine)["status"] == "no_action"
    assert run(AsyncMock(return_value={**VIEW, "confirmed": True}), engine)["status"] == "confirmed"
    engine.run.assert_not_called()


def test_mask_failure_and_cancellation_stop_before_dispatch(monkeypatch):
    engine = Mock()
    adapter = AsyncMock(return_value=VIEW)
    with monkeypatch.context() as patch:
        patch.setattr(ui_session, "mask_prompt", Mock(side_effect=ValueError("private")))
        assert run(adapter, engine)["status"] == "mask_unavailable"
    engine.run.assert_not_called()
    engine.run.return_value = answer(json.dumps(COMMAND))
    assert run(adapter, engine, cancelled=lambda: engine.run.called)["status"] == "cancelled"
    assert all(call.args == (None,) for call in adapter.await_args_list)


def test_only_masked_view_and_allowed_buttons_leave_the_session(monkeypatch):
    view = {**VIEW, "heading": "private", "buttons": ["Dark", "Remove account"], "url": "private"}
    monkeypatch.setattr(ui_session, "mask_prompt", lambda text: text.replace("private", "masked"))
    engine = Mock(run=Mock(return_value={"state": "failed", "cause": "private"}))
    result = run(AsyncMock(return_value=view), engine)
    task, = engine.run.call_args.args
    assert set(task) == {"prompt", "system"}
    prompt = json.loads(task["prompt"])
    assert prompt["heading"] == "masked" and prompt["buttons"] == {"r0": "Dark"}
    assert "private" not in json.dumps([task, result]) and result["status"] == "engine_failed"


def test_cannot_repeat_a_click_on_the_same_view_even_if_native_refs_renew():
    views = [VIEW, {**VIEW, "snapshot_id": "s2"}]
    adapter = AsyncMock(side_effect=[VIEW, {"status": "executed", "hit": "Dark", "view": views[1]}])
    engine = Mock(run=Mock(side_effect=[answer(json.dumps({**COMMAND, "snapshot_id": v["snapshot_id"]}))
                                       for v in views]))
    assert run(adapter, engine)["status"] == "denied"
    assert adapter.await_count == 2


@pytest.mark.parametrize("case,labels,reason,clicks", [
    ("theme", ["Dark"], "confirmed", 1),
    ("reports", ["Reports", "Weekly", "Save"], "confirmed", 3),
    ("replace", ["Dark"], "stale", 0),
    ("inert", ["Dark", "Light"], "no_progress", 2),
    ("theme", ["Light"], "no_action", 1),
])
def test_script_hands_the_live_tab_to_the_adapter(case, labels, reason, clicks, monkeypatch):
    browser = os.environ.get("DAODAN_PLAYWRIGHT") or "/opt/playwright/node_modules/playwright-core"
    if not Path(browser).is_dir():
        pytest.skip("requires Daodan's Playwright and Chromium")
    monkeypatch.setenv("DAODAN_PLAYWRIGHT", browser)
    snapshots = []

    def choose(task, cancelled):
        prompt = json.loads(task["prompt"])
        assert not cancelled()
        assert set(prompt) <= {"snapshot_id", "goal", "remaining", "heading", "buttons", "previous"}
        assert prompt["snapshot_id"] not in snapshots
        assert not {"Auto", "Unavailable", "Remove account"}.intersection(prompt["buttons"].values())
        label = labels[len(snapshots)]
        ref, = (ref for ref, name in prompt["buttons"].items() if name == label)
        snapshots.append(prompt["snapshot_id"])
        return answer(json.dumps({"snapshot_id": prompt["snapshot_id"], "ref": ref}))

    result = asyncio.run(ui_guided.run_case(case, Mock(run=choose)))
    assert result["status"] == reason and result["passed"] == (reason == "confirmed")
    assert result["submissions"] == 1 and result["events"] == clicks
    assert len(snapshots) == len(labels) and not any(s in json.dumps(result) for s in snapshots)
    assert [step["button"] for step in result["steps"] if step.get("verified")] == labels[:clicks]


def test_configured_run_requires_explicit_live_opt_in_and_ui_engine(monkeypatch):
    monkeypatch.delenv("DAODAN_LIVE_LLM", raising=False)
    monkeypatch.setenv("DAODAN_UI_ENGINE", '{"engine":"codex"}')
    with pytest.raises(SystemExit):
        asyncio.run(ui_guided.run("configured"))
    monkeypatch.setenv("DAODAN_LIVE_LLM", "1")
    monkeypatch.delenv("DAODAN_UI_ENGINE")
    with pytest.raises(SystemExit):
        asyncio.run(ui_guided.run("configured"))


@pytest.mark.parametrize("chosen", [{"engine": "remote", "endpoint": "selected"}, {"engine": "claude_code"}])
def test_configured_session_uses_mukade_without_tools_and_refuses_truncated_answers(monkeypatch, chosen):
    from daodan.core import engines

    def cli(argv, **kwargs):
        assert argv[:3] == ["/bin/mukade", "ask", chosen["engine"]]
        assert "--no-tools" in argv and "--mcp" not in argv
        if "endpoint" in chosen:
            assert argv[argv.index("--endpoint") + 1] == chosen["endpoint"]
        return "done", 0, {"schema": "mukade.ask/1", "ok": True, "truncated": True,
                           "text": json.dumps(COMMAND)}, ""

    async def measure(engine):
        adapter = AsyncMock(return_value=VIEW)
        report = await ui_session.guide(adapter, engine, goal="Use dark mode", allowed=("Dark",))
        adapter.assert_awaited_once_with(None)
        return report

    monkeypatch.setenv("DAODAN_LIVE_LLM", "1")
    monkeypatch.setenv("DAODAN_UI_ENGINE", json.dumps(chosen))
    monkeypatch.setattr(engines, "mukade_executable", lambda env: "/bin/mukade")
    monkeypatch.setattr(engines, "no_tools", lambda *args: {"supported": True, "partial": False})
    monkeypatch.setattr(engines, "_run_tool_json", cli)
    monkeypatch.setattr(ui_guided, "measure", measure)
    result = asyncio.run(ui_guided.run("configured"))
    assert result["engine"] == chosen["engine"] and result["status"] == "engine_failed"
