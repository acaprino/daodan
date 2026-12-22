"""Portable Mukade endpoint config (`.mukade/endpoints.json`), core `--endpoint` support, and opt-in live gateway tests.

Offline tests run in every suite with zero network calls. Live tests (`@pytest.mark.live_llm`) run only when
`DAODAN_LIVE_LLM=1` and `JANURA_LLM_API_KEY` are set alongside a real `mukade` binary (locally via
`python tests/llm_gateway.py setup` or on Modal via `python tests/modal_pytest.py --live-llm`).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import llm_gateway
from daodan.core import app as app_mod
from daodan.core import delegated_tasks, engines, ui_context


def _make_fake_mukade(folder: Path, log_path: Path, *, answer_text: str = "pong") -> Path:
    """Create a cross-platform fake `mukade` executable that validates `--endpoint` and logs every invocation."""
    folder.mkdir(parents=True, exist_ok=True)
    py_script = folder / "fake_mukade.py"
    py_script.write_text(
        "import json, os, pathlib, sys\n"
        "args = sys.argv[1:]\n"
        "data_dir = os.environ.get('MUKADE_DATA_DIR')\n"
        "endpoints_path = pathlib.Path(data_dir) / 'endpoints.json' if data_dir else None\n"
        "profiles = json.loads(endpoints_path.read_text(encoding='utf-8'))['endpoints'] if endpoints_path and endpoints_path.is_file() else {}\n"
        "rec = {\n"
        "    'argv': args,\n"
        "    'data_dir': data_dir,\n"
        "    'intent_dir': os.environ.get('MUKADE_INTENT_DIR'),\n"
        "    'api_key': os.environ.get('JANURA_LLM_API_KEY'),\n"
        "    'profiles': sorted(profiles),\n"
        "    'stdin': sys.stdin.read() if args[:2] == ['ask', 'remote'] else '',\n"
        "}\n"
        f"with open({str(log_path)!r}, 'a', encoding='utf-8') as f:\n"
        "    f.write(json.dumps(rec) + '\\n')\n"
        "if args[:2] == ['models', 'remote']:\n"
        "    ep = args[args.index('--endpoint') + 1] if '--endpoint' in args else None\n"
        "    model_id = profiles[ep]['model'] if ep and ep in profiles else 'fallback'\n"
        "    print(json.dumps({\n"
        "        'schema': 'mukade.models/1',\n"
        "        'harnesses': [{'harness': 'remote', 'ok': True, 'source': 'endpoint', 'models': [{'spec': model_id, 'id': model_id, 'provider': 'openai', 'name': model_id, 'efforts': [], 'hidden': False}]}],\n"
        "    }))\n"
        "elif args[:2] == ['ask', 'remote']:\n"
        "    ep = args[args.index('--endpoint') + 1] if '--endpoint' in args else None\n"
        "    if ep and ep not in profiles:\n"
        "        print(json.dumps({'schema': 'mukade.ask/1', 'ok': False, 'harness': 'remote', 'error': {'message': f'unknown endpoint {ep}'}}))\n"
        "        raise SystemExit(2)\n"
        f"    print(json.dumps({{'schema': 'mukade.ask/1', 'ok': True, 'harness': 'remote', 'text': {answer_text!r}, 'ephemeral': True}}))\n"
        "else:\n"
        "    raise SystemExit(2)\n",
        encoding="utf-8",
    )
    if os.name == "nt":
        binary = folder / "mukade.cmd"
        binary.write_text(f'@"{sys.executable}" "{py_script}" %*\r\n', encoding="utf-8")
        return binary
    binary = folder / "mukade"
    binary.write_text(f"#!{sys.executable}\n" + py_script.read_text(encoding="utf-8"), encoding="utf-8")
    binary.chmod(0o755)
    return binary


def test_portable_endpoints_config_matches_mukade_schema_and_holds_no_secrets():
    endpoints = llm_gateway.load_endpoints()
    for profile in llm_gateway.PROFILES:
        assert profile in endpoints
        cfg = endpoints[profile]
        assert cfg["protocol"] == "openai-chat"
        assert cfg["base_url"] == "https://llm.janura.com/v1/"
        assert cfg["key_env"] == llm_gateway.KEY_ENV
        assert cfg["model"]
        assert 1024 <= cfg["context_window"] <= 100_000_000
        assert 1 <= cfg["max_output"] <= cfg["context_window"] // 2
    assert endpoints[llm_gateway.FAST_PROFILE]["max_output"] <= endpoints[llm_gateway.BENCH_PROFILE]["max_output"]

    # Ensure zero embedded secrets appear anywhere in tracked `.mukade/` files.
    for filename in ("endpoints.json", "README.md", ".gitignore"):
        text = (llm_gateway.MUKADE_DIR / filename).read_text(encoding="utf-8")
        assert "sk-" not in text
        assert "Bearer " not in text


def test_portable_mukade_gitignore_tracks_config_and_ignores_runtime_files():
    lines = [line.strip() for line in (llm_gateway.MUKADE_DIR / ".gitignore").read_text(encoding="utf-8").splitlines()]
    assert "*" in lines
    assert "!endpoints.json" in lines
    assert "!.gitignore" in lines


def test_product_stays_default_off_despite_portable_config():
    assert engines.setting({})["engine"] is None
    assert engines.setting({})["endpoint"] == ""
    assert delegated_tasks.setting("commands", {}) is None
    assert delegated_tasks.setting("runnable", {}) is None


def test_default_mukade_env_stages_endpoints_outside_repo():
    env = llm_gateway.mukade_env(environment={"PATH": ""})
    staged = Path(env["MUKADE_DATA_DIR"]).resolve()
    assert not staged.is_relative_to(llm_gateway.REPO.resolve())
    assert (staged / "endpoints.json").is_file()
    assert llm_gateway.load_endpoints(staged / "endpoints.json") == llm_gateway.load_endpoints()


def test_mukade_remote_endpoint_profile_invokes_mukade_with_endpoint_and_data_dir(tmp_path):
    log_path = tmp_path / "calls.jsonl"
    mukade = _make_fake_mukade(tmp_path / "bin", log_path, answer_text="hello-endpoint")
    staged = llm_gateway.stage_data_dir(tmp_path / "mukade-data")
    env = llm_gateway.mukade_env(
        environment={"JANURA_LLM_API_KEY": "test-placeholder-only", "PATH": ""},
        mukade_path=mukade,
        data_dir=staged,
    )

    engine = llm_gateway.remote_engine(llm_gateway.FAST_PROFILE, environment=env, data_dir=staged, mukade_path=mukade)
    outcome = engine.run({"prompt": "ping"})
    assert outcome["state"] == "done" and outcome["text"] == "hello-endpoint"

    overridden = llm_gateway.remote_engine(
        llm_gateway.BENCH_PROFILE, model="custom-model", environment=env, data_dir=staged, mukade_path=mukade
    )
    assert overridden.run({"prompt": "ping2"})["state"] == "done"

    calls = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert len(calls) == 2

    first = calls[0]
    assert first["argv"][:2] == ["ask", "remote"]
    assert first["argv"][first["argv"].index("--endpoint") + 1] == llm_gateway.FAST_PROFILE
    assert "--base-url" not in first["argv"]
    assert "--protocol" not in first["argv"]
    assert "--key-env" not in first["argv"]
    assert "--model" not in first["argv"]
    assert "--no-tools" in first["argv"]
    assert Path(first["data_dir"]).resolve() == staged.resolve()
    assert first["api_key"] == "test-placeholder-only"
    assert set(llm_gateway.PROFILES).issubset(set(first["profiles"]))

    second = calls[1]
    assert second["argv"][second["argv"].index("--endpoint") + 1] == llm_gateway.BENCH_PROFILE
    assert second["argv"][second["argv"].index("--model") + 1] == "custom-model"


def test_list_models_with_endpoint_profile_passes_endpoint_only(tmp_path):
    log_path = tmp_path / "models.jsonl"
    mukade = _make_fake_mukade(tmp_path / "bin", log_path)
    staged = llm_gateway.stage_data_dir(tmp_path / "mukade-data")
    env = llm_gateway.mukade_env(
        environment={"JANURA_LLM_API_KEY": "test-placeholder-only", "PATH": ""},
        mukade_path=mukade,
        data_dir=staged,
    )
    listed = engines.list_models("remote", endpoint=llm_gateway.DEFAULT_PROFILE, environment=env)
    assert listed["ok"] is True
    assert [m["spec"] for m in listed["models"]] == [llm_gateway.profile_config(llm_gateway.DEFAULT_PROFILE)["model"]]

    [call] = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert call["argv"][:2] == ["models", "remote"]
    assert call["argv"][call["argv"].index("--endpoint") + 1] == llm_gateway.DEFAULT_PROFILE
    assert "--base-url" not in call["argv"]
    assert "--protocol" not in call["argv"]
    assert "--key-env" not in call["argv"]


def test_boxes_setting_app_and_ui_context_accept_portable_endpoint(tmp_path, monkeypatch):
    log_path = tmp_path / "box.jsonl"
    mukade = _make_fake_mukade(tmp_path / "bin", log_path)
    staged = llm_gateway.stage_data_dir(tmp_path / "mukade-data")
    env = llm_gateway.mukade_env(
        environment={"JANURA_LLM_API_KEY": "test-placeholder-only", "PATH": ""},
        mukade_path=mukade,
        data_dir=staged,
    )

    box_engine = delegated_tasks.engine_of(llm_gateway.box_setting(llm_gateway.BENCH_PROFILE), env)
    assert isinstance(box_engine, engines.MukadeRemote)
    assert box_engine.endpoint == llm_gateway.BENCH_PROFILE
    assert box_engine.base_url == ""

    env_setting = engines.setting({**env, "DAODAN_ENGINE": "remote", "DAODAN_API_ENDPOINT": llm_gateway.DEFAULT_PROFILE})
    assert env_setting["endpoint"] == llm_gateway.DEFAULT_PROFILE
    assert env_setting["base_url"] == ""
    app_engine = engines.configured(env_setting, environment=env)
    assert isinstance(app_engine, engines.MukadeRemote) and app_engine.endpoint == llm_gateway.DEFAULT_PROFILE

    app = app_mod.App(tmp_path / "work", environment={**env, "DAODAN_ENGINE": "remote", "DAODAN_API_ENDPOINT": llm_gateway.DEFAULT_PROFILE})
    listed = app.engine_models({})
    assert listed["ok"] is True
    switched = app._chosen({"base_url": "https://other.example/v1"})
    assert switched["endpoint"] == "" and switched["base_url"] == "https://other.example/v1"

    monkeypatch.setenv(ui_context.ENV_ENGINE, json.dumps(llm_gateway.box_setting(llm_gateway.FAST_PROFILE)))
    monkeypatch.setenv("MUKADE_DATA_DIR", str(staged))
    monkeypatch.setenv("DAODAN_MUKADE", str(mukade))
    ui_engine = ui_context._runtime_engine()
    assert isinstance(ui_engine, engines.MukadeRemote) and ui_engine.endpoint == llm_gateway.FAST_PROFILE


@pytest.mark.parametrize("bad_name", ["all", "BAD", "-lead", "with space", "../escape", "a" * 33])
def test_endpoint_profile_rejects_invalid_names(bad_name):
    with pytest.raises(ValueError, match="endpoint"):
        engines.MukadeRemote(endpoint=bad_name)
    listed = engines.list_models("remote", endpoint=bad_name, environment={"PATH": ""})
    assert listed["ok"] is False and "endpoint" in (listed["error"] or "")


def test_endpoint_profile_rejects_conflicting_adhoc_options():
    with pytest.raises(ValueError, match="base_url"):
        engines.MukadeRemote("https://llm.janura.com/v1", endpoint="janura")
    with pytest.raises(ValueError, match="api_key"):
        engines.MukadeRemote(endpoint="janura", api_key="not-allowed")
    with pytest.raises(ValueError, match="api_key_env"):
        engines.configured({"engine": "remote", "endpoint": "janura", "api_key_env": "JANURA_LLM_API_KEY"})
    listed = engines.list_models("remote", endpoint="janura", base_url="https://llm.janura.com/v1", environment={"PATH": ""})
    assert listed["ok"] is False and "base_url" in (listed["error"] or "")
    wrong_harness = engines.list_models("claude_code", endpoint="janura", environment={"PATH": ""})
    assert wrong_harness["ok"] is False and "remote" in (wrong_harness["error"] or "")


@pytest.mark.parametrize(("results", "settings", "expected", "stop_waiting"), [
    (["timeout", "ok"], {"retry_on_timeout": True}, "done", False),
    (["deadline", "ok"], {"retry_on_timeout": True}, "done", False),
    (["timeout", "timeout"], {"retry_on_timeout": True}, "failed", False),
    (["invalid"], {"retry_on_timeout": True}, "failed", False),
    (["timeout"], {}, "failed", False),
    (["timeout"], {"retry_on_timeout": True, "mcp": {"command": "daodan", "args": ["mcp"]}}, "failed", False),
    (["timeout"], {"retry_on_timeout": True, "mcp": {"command": "daodan", "args": ["mcp"]},
                   "tools": [{"name": "read"}]}, "failed", False),
    (["timeout"], {"retry_on_timeout": True}, "cancelled", True),
])
def test_read_only_remote_timeout_retry(monkeypatch, results, settings, expected, stop_waiting):
    calls, notices = [], []
    monkeypatch.setattr(engines, "mukade_executable", lambda _: "mukade")
    monkeypatch.setattr(engines, "_wait_for_remote_retry", lambda delay, cancelled: not stop_waiting)

    def invoke(argv, *, stdin_text, **kwargs):
        result = results[len(calls)]
        calls.append(stdin_text)
        if result == "deadline":
            return "timeout", None, None, ""
        payload = {"schema": "mukade.ask/1", "ok": result == "ok"}
        if result == "ok":
            payload["text"] = "received"
        else:
            payload["error"] = {"kind": result, "message": f"provider result: {result}"}
        return "done", int(result != "ok"), payload, ""

    monkeypatch.setattr(engines, "_run_tool_json", invoke)
    engine = engines.MukadeRemote(endpoint=llm_gateway.BENCH_PROFILE)
    outcome = engine.run({"prompt": "same request", **settings}, lambda kind, **data: notices.append((kind, data)))
    assert outcome["state"] == expected
    assert calls == ["same request"] * len(results)
    assert sum(kind == "retry" for kind, _ in notices) == int(len(results) == 2)
    if results == ["timeout", "timeout"]:
        assert outcome["cause"] == "provider result: timeout"
    # both attempts ended on a cause a retry is for: the provider is down, not the call
    assert outcome.get("unreachable", False) is (results == ["timeout", "timeout"])


@pytest.mark.parametrize(("messages", "settings", "retry"), [
    (["the provider answered HTTP 502", None], {"retry_on_transient": True}, "http_502"),
    (["the provider could not be reached (request failed)", None], {"retry_on_transient": True}, "transport_error"),
    (["the provider could not be reached (connection failed)", "the provider answered HTTP 503"],
     {"retry_on_transient": True}, "transport_error"),
    (["the provider answered HTTP 429", None], {"retry_on_transient": True}, "http_429"),
    (["the provider answered HTTP 403"], {"retry_on_transient": True}, None),
    (["unexpected response: the provider answered HTTP 502"], {"retry_on_transient": True}, None),
    (["the provider answered HTTP 502"], {"retry_on_timeout": True}, None),
    (["the provider answered HTTP 502"], {"retry_on_transient": True, "mcp": {"command": "daodan"}}, None),
])
def test_remote_retry_uses_the_mukade_provider_error(monkeypatch, messages, settings, retry):
    remaining = list(messages)
    notices = []
    monkeypatch.setattr(engines, "mukade_executable", lambda _: "mukade")
    monkeypatch.setattr(engines, "_wait_for_remote_retry", lambda delay, cancelled: True)

    def invoke(argv, **kwargs):
        message = remaining.pop(0)
        if message is None:
            return "done", 0, {"schema": "mukade.ask/1", "ok": True, "text": "received"}, ""
        error = {"kind": "failed", "message": message}
        return "done", 1, {"schema": "mukade.ask/1", "ok": False, "error": error}, ""

    monkeypatch.setattr(engines, "_run_tool_json", invoke)
    engine = engines.MukadeRemote(endpoint=llm_gateway.BENCH_PROFILE)
    outcome = engine.run({"prompt": "same request", **settings}, lambda kind, **data: notices.append((kind, data)))
    assert not remaining
    assert [data["cause"] for kind, data in notices if kind == "retry"] == ([retry] if retry else [])
    if messages[-1] is None:
        assert outcome["state"] == "done" and outcome["text"] == "received"
    else:
        assert outcome["state"] == "failed" and outcome["cause"] == messages[-1]
    assert outcome.get("unreachable", False) is (len(messages) == 2 and messages[-1] is not None)


def _reader_input(units=("alpha", "beta", "gamma"), size=9):
    from test_boxes import given

    return given(modules=units, evidence={unit: {"README.md": size} for unit in units})


@pytest.mark.parametrize("cutoff", ["before_first", "between_units", "during_call"])
def test_corpus_reader_checks_completed_answers_at_its_deadline(tmp_path, monkeypatch, cutoff):
    import corpus_reader
    from daodan.core.delegated_tasks import commands

    (tmp_path / "README.md").write_text("run demo\n", encoding="utf-8")
    project = commands.project(tmp_path)
    given = _reader_input()
    command = {"kind": "starts", "root": ".", "argv": ["demo"], "source": "project",
               "declared_in": "README.md:1", "has": "run demo"}
    answer = commands.label({"commands": [command, {**command, "argv": ["invented"], "has": "no such quote"}]})
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    now = 10 if cutoff == "before_first" else 0

    class Engine:
        NAME, endpoint, seconds = "remote", "test", 300

        def run(self, task, say, cancelled):
            nonlocal now
            assert not cancelled()
            assert task["retry_on_transient"] is True
            if now == 1:
                now = 10
                assert cancelled()
                return {"state": "cancelled", "cause": None}
            say("retry", cause="http_502", attempt=2, wait_seconds=3)
            now = 1 if cutoff == "during_call" else 10
            return {"state": "done", "text": json.dumps(answer)}

    result = corpus_reader.read(given, project, Engine(), "revision", deadline=10, clock=lambda: now)
    gaps = {gap["kind"] for gap in result["gaps"]}
    assert "inference_budget_exhausted" in gaps
    calls = result["gateway"]["calls"]
    if cutoff == "before_first":
        assert result["state"] == "failed" and result["output"] is None and calls == []
    else:
        assert result["state"] == "ran"
        assert [row["argv"] for row in result["output"]["commands"]] == [["demo"]]
        assert "box_commands_dropped" in gaps and "box_engine_failed" not in gaps
        assert [call["answered"] for call in calls] == ([True, False] if cutoff == "during_call" else [True])
        assert calls[0]["attempts"] == 2 and calls[0]["retry_causes"] == ["http_502"]
        if cutoff == "during_call":
            assert calls[1]["attempts"] == 1 and calls[1]["retry_causes"] == []


def test_a_provider_that_failed_a_call_twice_is_sent_no_further_call_of_the_task(tmp_path, monkeypatch):
    import corpus_reader
    from daodan.core.delegated_tasks import commands

    (tmp_path / "README.md").write_text("run demo\n", encoding="utf-8")
    project = commands.project(tmp_path)
    given = _reader_input()
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    sent = []

    class Engine:
        NAME, endpoint, seconds = "remote", "test", 300

        def run(self, task, say, cancelled):
            sent.append(task["prompt"])
            return {"state": "failed", "cause": "the provider could not be reached (connection failed)",
                    "unreachable": True}

    result = corpus_reader.read(given, project, Engine(), "revision", deadline=10, clock=lambda: 0)
    assert len(sent) == 1 and result["state"] == "failed" and result["output"] is None
    assert [call["answered"] for call in result["gateway"]["calls"]] == [False]
    (failed,) = [gap for gap in result["gaps"] if gap["kind"] == "box_engine_failed"]
    assert failed["detail"].startswith("the provider could not be reached (connection failed), twice")
    assert failed["remedy"].startswith("retry later")
    # the task alone sends no further call either, past those its workers had already sent side by side
    sent.clear()
    many = _reader_input([f"unit{index}" for index in range(commands.WORKERS + 3)])
    assert delegated_tasks.run(commands.TASK, many, Engine(), project)["state"] == "failed"
    assert 1 <= len(sent) <= commands.WORKERS


@pytest.mark.live_llm
@pytest.mark.parametrize("project_name", ["streamlit-uber-pickups", "microblog"])
def test_live_commands_recovers_a_documented_start_from_a_pinned_project(project_name, live_llm_env, tmp_path):
    """Isolate discovery from environment preparation when the native reader produced no start."""
    from daodan.core import modules, snapshot
    from daodan.core.delegated_tasks import commands
    from real_build_tools import checkout_source

    case = Path(__file__).resolve().parents[1] / "examples" / project_name
    source = json.loads((case / "source.json").read_text())
    project = tmp_path / "source"
    checkout_source(project, source)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    graph = modules.sync_with_premap(manifest, {})
    engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, environment=live_llm_env,
                                       data_dir=Path(live_llm_env["MUKADE_DATA_DIR"]))
    answer = commands.ensure(manifest, graph=graph, premap_record={}, environment=live_llm_env, engine=engine)
    expected = json.loads((case / "commands.json").read_text())
    references = {(one["root"], tuple(one["argv"])) for one in expected["commands"] if one["kind"] == "starts"}
    with commands._read(manifest, graph) as (checked, _found, _marks, _why):
        labels, _ = commands.check({}, commands.label(expected), checked)
    starts = [one for one in (answer.get("output") or {}).get("commands", []) if one["kind"] == "starts"]
    matches = [{"root": one["root"], "argv": one["argv"], "source": one["source"],
                "declared_in": one.get("declared_in"), "rests_on": one.get("rests_on")} for one in starts
               if (one["root"], tuple(one["argv"])) in references]
    evidence = {"project": case.name, "commit": source["commit"], "state": answer["state"], "starts": len(starts),
                "matched": matches, "reference_starts_accepted": sum(one["kind"] == "starts" for one in labels["commands"]),
                "gaps": sorted({gap["kind"] for gap in answer["gaps"]}),
                "rejections": [gap["detail"] for gap in answer["gaps"] if gap["kind"] == "box_commands_dropped"]}
    print("KIRI_DISCOVERY_CONTROL " + json.dumps(evidence), flush=True)
    assert answer["state"] == "ran" and matches, evidence


@pytest.mark.live_llm
def test_live_commands_builds_an_install_from_the_documented_requirement(live_llm_env, tmp_path):
    from daodan.core.delegated_tasks import commands

    readme = "This module requires the Tesseract executable and English language data for OCR on Linux.\n"
    (tmp_path / "README.md").write_text(readme, encoding="utf-8")
    given = _reader_input(["scan"], len(readme))
    engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, environment=live_llm_env, seconds=300,
                                       data_dir=Path(live_llm_env["MUKADE_DATA_DIR"]))
    answer = delegated_tasks.run(commands.TASK, given, engine, commands.project(tmp_path))
    assert answer["state"] == "ran", answer.get("gaps")
    proposals = commands.merged({}, answer).get("ci_steps", [])
    assert any(step["optional"] and "tesseract-ocr" in step.get("packages", ())
               and "README.md" in step["declared_in"] for step in proposals), answer["output"]


@pytest.mark.live_llm
def test_live_gateway_lists_configured_model(live_llm_env):
    expected_model = llm_gateway.profile_config(llm_gateway.FAST_PROFILE)["model"]
    listed = engines.list_models("remote", endpoint=llm_gateway.FAST_PROFILE, environment=live_llm_env)
    assert listed["ok"] is True, listed
    specs = {item["spec"] for item in listed["models"]}
    assert expected_model in specs, f"{expected_model!r} missing from {specs!r}"


@pytest.mark.live_llm
def test_live_gateway_probe_succeeds(live_llm_engine, tmp_path):
    result = engines.probe(live_llm_engine, tmp_path, seconds=60)
    assert result["reachable"] is True, result


@pytest.mark.live_llm
@pytest.mark.parametrize("profile", [llm_gateway.FAST_PROFILE, llm_gateway.BENCH_PROFILE])
def test_live_gateway_structured_or_plain_answer(profile, live_llm_env):
    engine = llm_gateway.remote_engine(profile, environment=live_llm_env,
                                       data_dir=Path(live_llm_env["MUKADE_DATA_DIR"]))
    caps = llm_gateway.mukade_capabilities(live_llm_env["DAODAN_MUKADE"])
    schema = {
        "type": "object",
        "additionalProperties": False,
        "required": ["status"],
        "properties": {"status": {"type": "string"}},
    }
    task = {"prompt": "Return JSON with status set to ok."}
    if caps["schema"]:
        task["schema"] = schema
        task["schema_name"] = "gateway_smoke"
    else:
        task["system"] = "Answer with one JSON object {\"status\": \"ok\"} and nothing else."
    outcome = engine.run(task)
    assert outcome["state"] == "done", outcome
    parsed = delegated_tasks.answer_of(outcome["text"])
    assert isinstance(parsed.get("status"), str) and parsed["status"].strip()

@pytest.mark.live_llm
def test_live_benchmark_gateway_returns_a_minimal_chat_completion(live_llm_env):
    """Time one small HTTP generation from Modal independently of Mukade and the commands box."""
    from http.client import HTTPSConnection
    from time import monotonic
    from urllib.parse import urlsplit

    config = llm_gateway.profile_config(llm_gateway.BENCH_PROFILE)
    base = urlsplit(config["base_url"])
    assert base.scheme == "https"
    payload = {"model": config["model"], "messages": [{"role": "user", "content": "Reply with OK."}],
               "max_tokens": 128, "stream": False}
    path = base.path.rstrip("/") + "/chat/completions"
    connection = HTTPSConnection(base.hostname, base.port, timeout=120)
    started = monotonic()
    evidence = {"profile": llm_gateway.BENCH_PROFILE, "model": config["model"], "phase": "connect"}
    try:
        connection.connect()
        evidence.update(connected_seconds=round(monotonic() - started, 3), phase="send")
        connection.request("POST", path, body=json.dumps(payload).encode(),
                           headers={"Content-Type": "application/json",
                                    "Authorization": "Bearer " + live_llm_env[config["key_env"]]})
        evidence["phase"] = "response_headers"
        response = connection.getresponse()
        evidence.update(status=response.status, headers_seconds=round(monotonic() - started, 3), phase="body")
        assert response.status == 200, evidence
        answer = json.loads(response.read(1024 * 1024))
        choice = answer["choices"][0]
        evidence.update(finish_reason=choice.get("finish_reason"), phase="completion")
        assert (choice["message"].get("content") or "").strip(), evidence
    finally:
        connection.close()
        evidence["elapsed_seconds"] = round(monotonic() - started, 3)
        print("JANURA_HTTP_CONTROL " + json.dumps(evidence), flush=True)


def test_mukade_is_pinned_to_one_release_everywhere():
    tag = f"v{engines.MUKADE_VERSION}"
    repo = Path(__file__).resolve().parents[1]
    assert llm_gateway.MUKADE_TAG == tag  # `.github/scripts/bundle-tools.mjs` checks its own against the binary
    assert f"tag `{tag}`" in (repo / "tests/modal_live_llm.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("flags, available", [("", False), ("--vision --max-vision-bytes <n>", True)])
def test_mukade_reports_vision_flags_only_when_advertised(monkeypatch, flags, available):
    def help_only(argv, **kwargs):
        assert argv == ["mukade", "ask", "--help"]
        return subprocess.CompletedProcess(argv, 0, stdout=f"ask remote --mcp <spec> {flags}", stderr="")

    monkeypatch.setattr(subprocess, "run", help_only)
    caps = llm_gateway.mukade_capabilities("mukade")
    assert caps["mcp"] is True
    assert caps["vision"] is available
    assert caps["max_vision_bytes"] is available


def test_effort_comparison_replays_only_the_selected_masked_call(tmp_path, monkeypatch):
    import corpus_reader
    from daodan.core import delegated_tasks
    from daodan.core.delegated_tasks import commands

    probes = []

    class Engine:
        NAME, endpoint, seconds, effort = "remote", "test", 300, ""

        def run(self, task, say, cancelled):
            probes.append((task["prompt"], self.effort))
            return {"state": "failed", "cause": "output limit"}

    (tmp_path / "README.md").write_text("run demo\n", encoding="utf-8")
    given = _reader_input()
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: "masked")
    result = corpus_reader.read(given, commands.project(tmp_path), Engine(), "revision",
                                deadline=10, clock=lambda: 0, compare_call=2)
    assert probes == [("masked", ""), ("masked", ""), ("masked", "low")]
    assert result == {"call": 2, "results": [
        {"effort": effort, "outcome": "output_limit", "seconds": 0} for effort in ("default", "low")]}


def test_planning_contribution_compares_invocations_and_only_emits_reference_positions():
    import corpus_reader
    from daodan.core.delegated_tasks.module_commands import item

    suite = item("test", ".", runner="pytest", argv=["pytest", "-q"])
    image = item("start", ".", declared_in="Dockerfile")
    start = item("start", "web", argv=["serve"], surface="web")
    changed = item("start", "web", argv=["serve"], port=9000)
    build = item("command", "web", argv=["serve"])
    other = item("start", "api", argv=["serve"])
    found = {"kind": "starts", "root": "./web", "argv": ["serve"]}
    inventory = {"base": [suite, image], "found": [found], "references": [
        {"kind": "tests", "argv": None}, found, {"kind": "builds", "root": "web", "argv": ["serve"]}]}
    measured = corpus_reader._contributions([suite, image, start, changed, build, other], inventory)
    assert [row["origin"] for row in measured] == ["base", "base", "found", "repeat", "new", "new"]
    assert [row["references"] for row in measured] == [[], [], [2], [2], [3], []]
    assert "serve" not in json.dumps(measured) and "pytest" not in json.dumps(measured)


def test_reverse_output_comparison_measures_losses_from_the_smaller_cap(tmp_path, monkeypatch):
    import corpus_reader
    from test_module_commands import _given, _item, _reply

    given, project = _given(tmp_path / "source", "shop")
    engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, data_dir=tmp_path / "config", environment={})
    replies = iter([_reply(), _reply(_item(node="Makefile:start"))])

    def respond(self, task, say, cancelled):
        return {"state": "done", "text": json.dumps(next(replies))}

    monkeypatch.setattr(type(engine), "run", respond)
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: "masked")
    report = corpus_reader.compare_output(given, project, engine, "revision", deadline=float("inf"), reverse=True,
                                          inventory={"base": [], "found": [], "references": []})
    larger, smaller = report["results"]
    assert larger["max_output"] == 2 * smaller["max_output"]
    assert larger["commands"] == [] and smaller["commands"] == [{"origin": "new", "type": "start", "references": []}]
    assert report["lost"] == 1


def test_output_comparison_checks_command_identity_and_keeps_each_failure_with_its_call(tmp_path, monkeypatch):
    import corpus_reader
    from test_module_commands import _given, _item, _reply

    given, project = _given(tmp_path / "source", "shop")
    engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, data_dir=tmp_path / "config", environment={})
    first = _reply(_item(node="Makefile:start"), read=[{"path": "GUIDE.md", "from": 1, "to": 2}])
    second = _reply(_item(type="command", node="Makefile:build"), _item(node="missing"))
    replies = iter([{"state": "done", "text": json.dumps(first)},
                    {"state": "failed", "cause": "output limit before finishing the JSON answer: private"},
                    {"state": "done", "text": json.dumps(second)}])
    prompts = []

    def respond(self, task, say, cancelled):
        prompts.append(task["prompt"])
        return next(replies)

    monkeypatch.setattr(type(engine), "run", respond)
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: "masked-" + str(len(text)))
    report = corpus_reader.compare_output(given, project, engine, "revision", deadline=float("inf"))
    baseline, candidate = report["results"]
    assert prompts[0] == prompts[2] != prompts[1] and prompts[0].startswith("masked-")
    assert [call.get("output_limit") for call in baseline["calls"] + candidate["calls"]] == [None, "partial_json", None]
    assert baseline["declared"] == candidate["declared"] == 1 and report["lost"] == 1
    assert "box_commands_dropped" in candidate["gaps"]
    assert all(value not in json.dumps(report) for value in ("private", "Makefile", "masked-"))
    expired = corpus_reader.compare_output(given, project, engine, "revision", deadline=0)
    assert expired["lost"] is None and len(expired["results"]) == 1 and not expired["results"][0]["calls"]
    with pytest.raises(ValueError, match="single planning unit"):
        corpus_reader.compare_output({"modules": {}}, project, engine, "revision", deadline=float("inf"))


@pytest.mark.skipif(not os.environ.get("DAODAN_MUKADE"), reason="requires the pinned Mukade CLI")
def test_planning_output_budget_on_the_wire(tmp_path, monkeypatch):
    """Measure the real CLI against a loopback provider. Only synthetic requests and a dummy key."""
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from threading import Thread

    import corpus_reader
    from daodan.core.delegated_tasks import module_commands
    from test_module_commands import _given, _item, _reply

    seen = []
    plan = json.dumps({"plan": [], "set_aside": [], "read": []})

    profile = llm_gateway.BENCH_PROFILE
    config = llm_gateway.profile_config(profile)
    budget = config["max_output"]
    recovered = json.dumps(_reply(_item(node="Makefile:start")))
    cases = [
        (budget, "", "stop", plan, None),
        (budget, "", "length", "", "before_answer"),
        (budget, "", "length", plan[:-1], "partial_json"),
        (budget, "low", "length", plan, None),
        (budget, "", "length", "", "before_answer"),
        (2 * budget, "", "stop", recovered, None),
    ]

    class Provider(BaseHTTPRequestHandler):
        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            _, _, finish, content, _ = cases[len(seen)]
            seen.append(request)
            choice = {"message": {"role": "assistant", "content": content}, "index": 0, "finish_reason": finish}
            data = json.dumps({"choices": [choice]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    engine = llm_gateway.remote_engine(profile, seconds=10, data_dir=tmp_path, mukade_path=os.environ["DAODAN_MUKADE"],
                                       environment={"PATH": os.environ["PATH"], "FIXTURE_KEY": "fixture"})
    with HTTPServer(("127.0.0.1", 0), Provider) as server:
        config.update(base_url=f"http://127.0.0.1:{server.server_port}/v1/", key_env="FIXTURE_KEY", model="fixture")
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            path = tmp_path / "endpoints.json"
            path.write_text(json.dumps({"endpoints": {profile: config}}), encoding="utf-8")
            for _, effort, _, _, stage in cases[:-2]:
                engine.effort = effort
                result = engine.run({"system": "Plan a module.", "prompt": "There are no commands.",
                                     "schema": module_commands.OUTPUT})
                assert corpus_reader.output_limit(result) == stage
                if stage:
                    assert result["state"] == "failed"
                else:
                    assert result["state"] == "done"
                    assert delegated_tasks.answer_of(result["text"]) == json.loads(plan)
            engine.effort = ""
            given, project = _given(tmp_path / "source", "shop")
            monkeypatch.setattr(delegated_tasks, "_masked", lambda text: "masked")
            report = corpus_reader.compare_output(given, project, engine, "revision", deadline=float("inf"))
            baseline, candidate = report["results"]
            assert not baseline["answered"] and baseline["calls"][0]["output_limit"] == "before_answer"
            assert candidate["answered"] and candidate["declared"] == 1 and report["lost"] == 0
            assert llm_gateway.profile_config(profile, path)["max_output"] == budget
        finally:
            server.shutdown()
            thread.join()
    assert [row["max_tokens"] for row in seen] == [case[0] for case in cases]
    assert seen[-1] == {**seen[-2], "max_tokens": 2 * budget}
    assert [row.get("reasoning_effort", "") for row in seen] == [case[1] for case in cases]
