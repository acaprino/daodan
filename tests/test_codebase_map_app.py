"""The standalone app: a public repository's checkout, the engines' contract and the launcher's routes.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_app.py

No network, no model and no login: the repository is a local one Git serves from a folder, the endpoint is a
server of this test, and a command-line engine is a script that prints the events its real one prints.
"""
from __future__ import annotations

import hashlib
import http.client
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
from collections import Counter
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import quote, urlencode

import keyring
import keyring.backend
import keyring.backends.fail
import keyring.errors
import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "daodan/core"

from daodan.core import app as launcher  # noqa: E402
from daodan.core import app_view  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import engines  # noqa: E402
from daodan.core import project_file  # noqa: E402
from daodan.core import project_rows  # noqa: E402
from daodan.core import repository  # noqa: E402
from daodan.core import visual  # noqa: E402

CLEAN = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
         "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def _modelling(plan: dict) -> bool:
    """A source of `find_modules` still waits for the pass to run its model commands (`pending` with `model_not_run`)."""
    return any(action["step"] == "find_modules" and action["state"] == "pending" and action.get("gap") == "model_not_run"
               for action in plan["actions"])


def _modelled(plan: dict) -> bool:
    """The step `find_modules` of the plan is done, or up to date."""
    return {step["id"]: step["state"] for step in plan["steps"]}["find_modules"] in ("done", "skipped")


def _scanned(plan: dict) -> bool:
    """The steps of the plan up to `find_entry_points` are done, or up to date."""
    states = {step["id"]: step["state"] for step in plan["steps"]}
    return all(states[step] in ("done", "skipped") for step in ("recognize_stack", "find_modules", "find_entry_points"))


def git(folder: Path, *arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=folder, env={**os.environ, **CLEAN}, check=True,
                          capture_output=True, text=True).stdout.strip()


class Deposit(keyring.backend.KeyringBackend):
    """The system's deposit of secrets, held by the test: no test writes in the person's own."""
    priority = 1

    def __init__(self):
        super().__init__()
        self.held = {}

    def get_password(self, service, username):
        return self.held.get((service, username))

    def set_password(self, service, username, password):
        if (service, username) in self.held:  # as the Windows one does: a replaced secret stays under a second name
            self.held[(service, f"{username}@{service}")] = self.held[(service, username)]
        self.held[(service, username)] = password

    def delete_password(self, service, username):
        found = [name for name in ((service, username), (service, f"{username}@{service}")) if name in self.held]
        if not found:
            raise keyring.errors.PasswordDeleteError(service)
        for name in found:
            del self.held[name]


@pytest.fixture(autouse=True)
def deposit(monkeypatch):
    from daodan.core import secret_mask
    monkeypatch.setattr(secret_mask, "masked", lambda text, name: {"text": text, "found": 0, "kinds": []})
    previous, held = keyring.get_keyring(), Deposit()
    keyring.set_keyring(held)
    yield held
    keyring.set_keyring(previous)


@pytest.fixture
def origin(tmp_path):
    """A repository whose `.gitattributes` asks for a filter, with a second branch."""
    folder = tmp_path / "origin"
    folder.mkdir()
    git(folder, "init", "-q", "-b", "main")
    (folder / ".gitattributes").write_text("* filter=mark\n", encoding="utf-8")
    (folder / "a.py").write_text("x = 1\n", encoding="utf-8")
    git(folder, "add", "-A")
    git(folder, "commit", "-q", "-m", "one")
    git(folder, "branch", "stable")
    return folder


@pytest.mark.parametrize("address, owner, name", [
    ("https://github.com/pallets/itsdangerous", "pallets", "itsdangerous"),
    ("github.com/pallets/itsdangerous.git/", "pallets", "itsdangerous"),
    ("  https://github.com/a-b/c.d_e  ", "a-b", "c.d_e"),
])
def test_an_address_of_a_github_repository_is_read(address, owner, name):
    found = repository.parse(address)
    assert (found["owner"], found["name"], found["url"]) == (owner, name, f"https://github.com/{owner}/{name}")


@pytest.mark.parametrize("address", ["https://gitlab.com/a/b", "https://github.com/a", "file:///etc", "../x",
                                     "https://github.com/a/b/c", "https://github.com/-a/b", "https://github.com/a/..",
                                     "https://user:secret@github.com/a/b", "git@github.com:a/b.git", 7])
def test_any_other_address_is_refused(address):
    with pytest.raises(ValueError):
        repository.parse(address)


def test_the_branches_are_listed_with_the_one_to_offer_first(origin, tmp_path):
    listed = repository._listed(origin.as_uri(), tmp_path / "work", transports=("file",))
    assert listed["state"] == "accessible" and listed["default"] == "main"
    assert [branch["name"] for branch in listed["branches"]] == ["main", "stable"]
    assert repository._listed((tmp_path / "none").as_uri(), tmp_path / "work", ("file",))["state"] == "not_accessible"


def test_a_checkout_runs_nothing_the_user_s_configuration_or_the_repository_names(origin, tmp_path, monkeypatch):
    """The user's Git configuration defines the filter the repository's `.gitattributes` asks for and a hook folder:
    either, if it ran, would leave a mark. The checkout reads neither."""
    home, mark = tmp_path / "home", tmp_path / "MARK"
    (home / "hooks").mkdir(parents=True)
    hook = home / "hooks" / "post-checkout"
    hook.write_text(f"#!/bin/sh\ntouch '{mark.as_posix()}'\n", encoding="utf-8")
    hook.chmod(0o755)
    (home / ".gitconfig").write_text(
        f"[filter \"mark\"]\n\tsmudge = sh -c \"touch '{mark.as_posix()}'; cat\"\n\trequired = true\n"
        f"[core]\n\thooksPath = {(home / 'hooks').as_posix()}\n", encoding="utf-8")
    for name in ("HOME", "USERPROFILE", "XDG_CONFIG_HOME"):
        monkeypatch.setenv(name, str(home))
    monkeypatch.delenv("GIT_CONFIG_GLOBAL", raising=False)
    work = tmp_path / "work"
    path, commit, committed_at = repository._clone(origin.as_uri(), "main", work / "r", work, transports=("file",))
    assert not mark.exists()
    assert path.parent.name == commit == git(origin, "rev-parse", "HEAD") and path.name == repository.CHECKOUT
    assert committed_at == git(origin, "show", "-s", "--format=%cI", "HEAD")  # the commit's date, whole
    assert repository.project_path(path) == work / "r" / repository.PROJECT  # beside the commits, never in one
    assert (path / "a.py").read_text() == "x = 1\n"
    assert repository._clone(origin.as_uri(), "main", work / "r", work, transports=("file",))[0] == path  # reused
    assert [item.name for item in (work / "r").iterdir()] == [commit]
    with pytest.raises(ValueError):
        repository._clone(origin.as_uri(), "--upload-pack=x", work / "r", work, transports=("file",))


def test_clearing_a_checkout_frees_a_read_only_file_and_never_what_a_link_points_to(tmp_path):
    held, outside, link = tmp_path / "pack", tmp_path / "outside", tmp_path / "link"
    for file in (held, outside):
        file.write_text("x", encoding="utf-8")
        file.chmod(0o444)
    mode = outside.stat().st_mode
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("this account cannot make symbolic links")
    repository._unlock(None, str(held), PermissionError())
    repository._unlock(None, str(link), PermissionError())
    assert not held.exists() and outside.stat().st_mode == mode


def _fake_mukade(tmp_path: Path, body: str, name: str = "mukade") -> Path:
    """Create a cross-platform fake `mukade` CLI script runnable on POSIX and Windows."""
    script = tmp_path / f"{name}_impl.py"
    script.write_text(body, encoding="utf-8")
    if os.name == "nt":
        exe = tmp_path / f"{name}.cmd"
        exe.write_text(f'@"{sys.executable}" "{script}" %*\r\n', encoding="utf-8")
        return exe
    exe = tmp_path / name
    exe.write_text(f"#!{sys.executable}\n{body}", encoding="utf-8")
    exe.chmod(0o755)
    return exe


# What a fake `mukade harnesses <harness> --json` answers: Codex keeps tools no switch removes, Antigravity cannot
# run without them, every other harness runs with none.
HARNESSES = (
    "import json, sys\n"
    "if sys.argv[1:2] == ['harnesses']:\n"
    "    name = sys.argv[2]\n"
    "    said = ({'supported': False, 'reason': 'no switch removes its tools'} if name == 'antigravity' else\n"
    "            {'supported': True, 'partial': name == 'codex', 'how': 'switches', 'remaining': 'apply_patch'})\n"
    "    print(json.dumps({'schema': 'mukade.harnesses/1', 'harnesses': [{'harness': name, 'no_tools': said,\n"
    "        'system': {'mode': 'native', 'how': 'its switch'}}]}))\n"
    "    sys.exit(0)\n"
)


def test_an_endpoint_is_asked_through_mukade_with_mcp_and_keyless_local_ollama(tmp_path):
    log_path = tmp_path / "mukade-log.jsonl"
    mukade = _fake_mukade(
        tmp_path,
        "import json, os, pathlib, sys\n"
        "args = sys.argv[1:]\n"
        "prompt = sys.stdin.read()\n"
        "mcp_cfg = json.loads(pathlib.Path(args[args.index('--mcp') + 1]).read_text(encoding='utf-8')) if '--mcp' in args else None\n"
        "key_env = args[args.index('--key-env') + 1] if '--key-env' in args else None\n"
        f"with open({str(log_path)!r}, 'a', encoding='utf-8') as f:\n"
        "    f.write(json.dumps({'argv': args, 'prompt': prompt, 'mcp': mcp_cfg, 'key': os.environ.get(key_env) if key_env else None}) + '\\n')\n"
        "print(json.dumps({'schema': 'mukade.ask/1', 'ok': True, 'harness': 'remote', 'text': 'answered', 'ephemeral': True}))\n",
    )
    env = {"DAODAN_MUKADE": str(mukade), "PATH": ""}
    # Keyed remote endpoint goes through MukadeRemote with server-side --allow-tools on Daodan MCP
    engine = engines.configured({"engine": "remote", "base_url": "https://api.example/v1", "model": "m", "api_key": "sk-secret"}, env)
    assert isinstance(engine, engines.MukadeRemote) and engine.NAME == "remote" and engine.protocol == "openai-chat"
    said: list[str] = []
    mcp = {"command": sys.executable, "args": ["-P", "-m", "daodan.core.mcp_server", "--project", str(tmp_path)]}
    outcome = engine.run(
        {"prompt": "p", "system": "s", "tools": [{"name": "codebase_map_read"}], "mcp": mcp},
        lambda kind, **data: said.append(kind),
    )
    [one] = outcome.pop("attempts")
    assert set(one) == {"ms"}  # this reply gives no usage
    assert outcome == {"state": "done", "text": "answered", "session": None, "cause": None} and said == ["text"]
    # Local Ollama (OpenAI-compatible, keyless loopback HTTP) also goes strictly through MukadeRemote
    ollama = engines.configured({"engine": "remote", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3"}, env)
    assert isinstance(ollama, engines.MukadeRemote) and ollama.run({"prompt": "hi"})["state"] == "done"
    calls = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert calls[0]["key"] == "sk-secret" and "sk-secret" not in calls[0]["argv"]
    assert "--allow-tools" in calls[0]["mcp"]["mcpServers"][engines.SERVER]["args"]
    assert "codebase_map_read" in calls[0]["mcp"]["mcpServers"][engines.SERVER]["args"]
    assert calls[1]["key"] is None and "--key-env" not in calls[1]["argv"]
    assert "http://127.0.0.1:11434/v1" in calls[1]["argv"] and "--no-tools" in calls[1]["argv"]
    assert "sk-secret" not in json.dumps(engines.described({"engine": "remote", "api_key": "sk-secret"}))


def test_an_endpoint_that_is_not_reached_fails_with_its_cause():
    outcome = engines.configured(
        {"engine": "remote", "base_url": "http://127.0.0.1:9/v1", "model": "m"},
        environment={"PATH": ""},
    ).run({"prompt": "p"})
    assert outcome["state"] == "failed" and "mukade is not installed" in outcome["cause"]
    with pytest.raises(ValueError):
        engines.configured({"engine": None})
    with pytest.raises(ValueError):
        engines.configured({"engine": "remote", "base_url": "ftp://x", "model": "m"})


def test_mapping_tool_checks_source_and_errors_before_the_api_turn(monkeypatch):
    from daodan.core import secret_mask
    from unittest.mock import Mock

    secret = "DEMO_ONLY_PRIVATE"
    def scan(text, _name):
        return {"text": text.replace(secret, "*" * len(secret)), "found": text.count(secret), "kinds": []}

    monkeypatch.setattr(secret_mask, "masked", scan)
    app = object.__new__(launcher.App)
    app.service, app.context = Mock(), {"run_id": "demo"}
    app.service.read.return_value = {"excerpt": ["😀\n" + secret + "\nend", {"field": "kept"}]}
    tools = app._tools()
    read = next(tool["call"] for tool in tools if tool["name"] == "codebase_map_read")
    checked = read({"requests": []})
    assert checked["excerpt"] == ["😀\n" + "*" * len(secret) + "\nend", {"field": "kept"}]
    assert checked["masked_secrets"] == 1
    app.service.read.side_effect = ValueError("refused " + secret)
    errored = read({"requests": []})
    assert errored == {"error": "refused " + "*" * len(secret), "masked_secrets": 1}
    def broken(*args):
        raise ValueError(secret)
    monkeypatch.setattr(secret_mask, "masked", broken)
    assert read({"requests": []}) == {"status": "withheld", "error": secret_mask.UNAVAILABLE}


def test_a_saved_engine_comes_back_at_the_next_start_and_its_key_is_only_in_the_deposit(tmp_path, deposit):
    work, saved = tmp_path / "work", {"engine": "remote", "base_url": "https://e.example/v1", "model": "m"}
    described = launcher.App(work, environment={}).configure({**saved, "api_key": "sk-secret"})
    assert described["api_key"] == "set" and described["unkept"] is None
    again = launcher.App(work, environment={"OPENAI_API_KEY": "sk-general"}).engine  # the general key is the last resort
    assert {name: again[name] for name in (*saved, "api_key")} == {**saved, "api_key": "sk-secret"}
    assert engines.described(again)["unkept"] is None and list(deposit.held.values()) == ["sk-secret"]
    assert not [path for path in work.rglob("*") if path.is_file() and b"sk-secret" in path.read_bytes()]


def test_app_propagates_configured_engine_to_detached_passes_without_persisting_keys(tmp_path, deposit, monkeypatch):
    from daodan.core import delegated_tasks, mcp_service, resolve_edges
    from daodan.core.delegated_tasks import module_commands

    app = launcher.App(tmp_path / "work", environment={})
    assert app._task_environment() == {}
    app.configure({"engine": "remote", "base_url": "https://e.example/v1", "model": "m", "api_key": "sk-secret"})
    task_env = app._task_environment()
    assert "sk-secret" not in task_env["DAODAN_TASK"] and "sk-secret" not in task_env["DAODAN_UI_ENGINE"]
    assert task_env["DAODAN_APP_API_KEY"] == "sk-secret" and module_commands.enabled(task_env)
    built = delegated_tasks.engine_of(delegated_tasks.setting("commands", task_env), task_env)
    assert isinstance(built, engines.MukadeRemote) and built.api_key == "sk-secret"
    seen_env: dict = {}
    monkeypatch.setattr(resolve_edges, "ensure_edges",
                        lambda manifest, **kw: seen_env.update(kw) or {"state": "running", "action": "started"})
    proj = tmp_path / "proj"
    proj.mkdir()
    svc = mcp_service.MapService(proj, task_environment=app._task_environment)
    svc._engine({}, proj / "manifest.sqlite", repair=True)
    assert seen_env["env"] == task_env


def test_what_daodan_s_variables_of_the_environment_name_wins_over_what_was_saved(tmp_path):
    work = tmp_path / "work"
    launcher.App(work, environment={}).configure(
        {"engine": "remote", "base_url": "https://e.example/v1", "model": "m", "api_key": "sk-secret"})
    again = launcher.App(work, environment={"DAODAN_API_MODEL": "other", "DAODAN_API_KEY": "sk-asked"}).engine
    assert [again[name] for name in ("engine", "base_url", "model", "api_key")] == [
        "remote", "https://e.example/v1", "other", "sk-asked"]
    # Env DAODAN_API_ENDPOINT clears saved base_url/api_key so configured() does not hit mutual-exclusion conflict.
    via_ep = launcher.App(work, environment={"DAODAN_API_ENDPOINT": "janura-bench"}).engine
    assert via_ep["endpoint"] == "janura-bench" and via_ep["base_url"] == "" and via_ep["api_key"] == ""
    assert isinstance(engines.configured(via_ep, environment={}), engines.MukadeRemote)


def test_named_endpoint_persists_across_restarts_and_validates_conflicts(tmp_path, deposit):
    work = tmp_path / "work"
    app = launcher.App(work, environment={})
    described = app.configure({"engine": "remote", "endpoint": "janura-bench"})
    assert described["endpoint"] == "janura-bench" and described["base_url"] == "" and described["api_key"] == "missing"
    reloaded = launcher.App(work, environment={}).engine
    assert reloaded["endpoint"] == "janura-bench" and reloaded["base_url"] == ""
    assert isinstance(engines.configured(reloaded, environment={}), engines.MukadeRemote)
    # Env DAODAN_API_BASE_URL clears saved endpoint cleanly.
    overridden = launcher.App(work, environment={"DAODAN_API_BASE_URL": "https://other.example/v1", "DAODAN_API_MODEL": "m"}).engine
    assert overridden["endpoint"] == "" and overridden["base_url"] == "https://other.example/v1"
    for bad in (
        {"engine": "remote", "endpoint": "janura", "base_url": "https://other.example/v1"},
        {"engine": "claude_code", "endpoint": "janura"},
        {"engine": "remote", "endpoint": "janura", "api_key": "sk-not-allowed"},
        {"engine": "claude_code", "model": "-flag"},
        {"engine": "claude_code", "effort": "-high"},
    ):
        with pytest.raises(ValueError):
            app._chosen(bad)


def test_the_general_key_goes_to_openai_s_own_address_and_to_no_other(tmp_path, deposit):
    general = {"OPENAI_API_KEY": "sk-general"}
    assert engines.setting(general)["api_key"] == "sk-general"  # the default address is OpenAI's
    assert engines.setting(general, {"base_url": "https://API.openai.com:443/v1/"})["api_key"] == "sk-general"
    for other in ("https://e.example/v1", "http://api.openai.com/v1", "https://api.openai.com.e.example/v1",
                  "https://api.openai.com@e.example/v1", "https://e.example/api.openai.com"):
        assert engines.setting(general, {"base_url": other})["api_key"] == ""
        assert engines.setting({**general, "DAODAN_API_BASE_URL": other})["api_key"] == ""
    assert engines.setting(general, {"base_url": "https://e.example/v1", "api_key": "sk-own"})["api_key"] == "sk-own"
    asked = {**general, "DAODAN_API_BASE_URL": "https://e.example/v1", "DAODAN_API_KEY": "sk-asked"}
    assert engines.setting(asked)["api_key"] == "sk-asked"
    work = tmp_path / "work"  # a saved address of someone else with no key of its own: none at the next start
    launcher.App(work, environment={}).configure({"engine": "remote", "base_url": "https://e.example/v1", "model": "m"})
    app = launcher.App(work, environment=general)
    assert app.engine["base_url"] == "https://e.example/v1" and app.engine["api_key"] == ""
    assert app._chosen({"api_key": ""})["api_key"] == ""  # nor when an empty key asks for the one a start finds
    assert app._chosen({"api_key": "", "base_url": "https://api.openai.com/v1"})["api_key"] == "sk-general"


def test_a_key_of_the_environment_is_not_copied_in_the_deposit(tmp_path, deposit):
    app = launcher.App(tmp_path / "work", environment={"OPENAI_API_KEY": "sk-environment"})
    assert app.configure({"engine": "remote", "model": "m"})["api_key"] == "set"
    assert deposit.held == {}


def test_a_replaced_key_does_not_stay_in_the_deposit_and_an_empty_one_forgets_it(tmp_path, deposit):
    work = tmp_path / "work"
    app = launcher.App(work, environment={"OPENAI_API_KEY": "sk-general"})
    app.configure({"engine": "remote", "model": "m", "api_key": "sk-old"})
    app.configure({"api_key": "sk-new"})
    assert list(deposit.held.values()) == ["sk-new"]
    described = app.configure({"api_key": ""})
    assert deposit.held == {} and described["unkept"] is None
    assert app.engine["api_key"] == "sk-general"  # what a start would find now
    assert launcher.App(work, environment={}).engine["api_key"] == ""


def test_without_a_deposit_the_key_stays_in_memory_and_the_setting_says_why(tmp_path):
    keyring.set_keyring(keyring.backends.fail.Keyring())
    work = tmp_path / "work"
    app = launcher.App(work, environment={})
    described = app.configure({"engine": "remote", "model": "m", "api_key": "sk-secret"})
    assert described["api_key"] == "set" and "did not take the key" in described["unkept"]
    assert app.engine["api_key"] == "sk-secret"
    assert "did not take the key" in app.configure({"model": "n"})["unkept"]  # still so: the key was not given again
    again = launcher.App(work, environment={}).engine
    assert (again["engine"], again["model"], again["api_key"]) == ("remote", "n", "")
    assert "deposit of secrets is not read" in engines.described(again)["unkept"]
    assert not [path for path in work.rglob("*") if path.is_file() and b"sk-secret" in path.read_bytes()]


def test_a_deposit_that_fails_in_its_own_way_is_a_cause_and_never_a_failure_of_the_app(tmp_path):
    class Broken(Deposit):
        def get_password(self, service, username):
            raise RuntimeError("the deposit is locked")

        set_password = delete_password = get_password

    keyring.set_keyring(Broken())
    app = launcher.App(tmp_path / "work", environment={})
    assert "RuntimeError" in engines.described(app.engine)["unkept"]
    described = app.configure({"engine": "remote", "model": "m", "api_key": "sk-secret"})
    assert "RuntimeError" in described["unkept"] and app.engine["api_key"] == "sk-secret"
    keyring.set_keyring(Deposit())
    assert app.configure({"api_key": "sk-secret"})["unkept"] is None  # given again, and taken


def _another_schema(path: Path) -> None:
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE setting (other TEXT)")
    db.close()


@pytest.mark.parametrize("spoil", [lambda path: path.write_bytes(b"not a database, and longer than its header" * 4),
                                   lambda path: path.write_bytes(b""), _another_schema])
def test_a_saved_engine_that_cannot_be_read_does_not_stop_the_start_and_the_next_save_replaces_it(tmp_path, spoil):
    work = tmp_path / "work"
    work.mkdir()
    spoil(work / engines.STORE)
    app = launcher.App(work, environment={})
    assert app.engine["engine"] is None and "saved engine is not read" in engines.described(app.engine)["unkept"]
    assert app.configure({"engine": "claude_code"})["unkept"] is None
    again = launcher.App(work, environment={}).engine
    assert again["engine"] == "claude_code" and engines.described(again)["unkept"] is None


def test_a_setting_that_cannot_be_written_is_refused_and_changes_nothing(tmp_path, deposit):
    work = tmp_path / "work"
    app = launcher.App(work, environment={})
    (work / f"{engines.STORE}.new").mkdir()  # where a setting is written before it replaces the one kept
    with pytest.raises(OSError):
        app.configure({"engine": "remote", "model": "m", "api_key": "sk-secret"})
    assert app.engine["engine"] is None and app.engine["api_key"] == "" and deposit.held == {}


def test_multiple_named_ai_profiles_keep_isolated_keys_and_switch_cleanly(tmp_path, deposit, monkeypatch):
    from daodan.core import delegated_tasks, ui_context

    work = tmp_path / "work"
    endpoints_dir = tmp_path / "mukade-data"
    endpoints_dir.mkdir()
    (endpoints_dir / "endpoints.json").write_text(
        json.dumps({"endpoints": {"janura-fast": {"protocol": "openai-chat", "base_url": "https://llm.example/v1/", "model": "qwen3"}}}),
        encoding="utf-8",
    )
    env = {"MUKADE_DATA_DIR": str(endpoints_dir), "DAODAN_WORK_DIR": str(work)}
    app = launcher.App(work, environment=env)
    app._harnesses = {
        "available": True,
        "vago": "/tools/vago",
        "error": None,
        "installations": [
            {"target": "codex@native", "harness": "codex", "display": "Codex", "name": "codex@native", "kind": "system",
             "bundled": False, "status": "ok", "active": True, "version": "0.1", "executable": str(tmp_path / "codex"),
             "home": str(tmp_path), "selectable": True},
        ],
    }

    first = app.configure({
        "profile_id": "new",
        "profile_label": "OpenAI Lavoro",
        "engine": "remote",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-5.4",
        "api_key": "sk-work",
    })
    assert first["active_profile"] == "openai-lavoro" and first["api_key"] == "set"

    second = app.configure({
        "profile_id": "new",
        "profile_label": "OpenAI Personale",
        "engine": "remote",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-5.4-mini",
        "api_key": "sk-personal",
    })
    assert second["active_profile"] == "openai-personale" and second["api_key"] == "set"
    profile_ids = [p["id"] for p in second["profiles"]]
    assert {"openai-lavoro", "openai-personale", "mukade-janura-fast", "vago-codex-native"} <= set(profile_ids)

    # Switching back to OpenAI Lavoro restores its isolated keyring secret without touching OpenAI Personale's key.
    switched = app.configure({"select_profile": "openai-lavoro"})
    assert switched["active_profile"] == "openai-lavoro"
    assert app.engine["model"] == "gpt-5.4" and app.engine["api_key"] == "sk-work"

    # DAODAN_PROFILE resolves both delegated_tasks and ui_context using the profile's keyring secret without leaking keys in JSON.
    prof_env = {**env, "DAODAN_PROFILE": "openai-personale"}
    raw = delegated_tasks.raw_setting("commands", prof_env)
    assert raw is not None and "sk-personal" not in raw and "sk-work" not in raw
    built = delegated_tasks.engine_of(json.loads(raw), prof_env)
    assert isinstance(built, engines.MukadeRemote) and built.model == "gpt-5.4-mini" and built.api_key == "sk-personal"
    assert ui_context._has_runtime(prof_env) is True
    ui_built = ui_context._runtime_engine(prof_env)
    assert isinstance(ui_built, engines.MukadeRemote) and ui_built.api_key == "sk-personal"

    # Selecting a Vago or Mukade profile activates it cleanly; deleting a saved profile removes only its own secret.
    codex_desc = app.configure({"select_profile": "vago-codex-native"})
    assert codex_desc["active_profile"] == "vago-codex-native" and app.engine["engine"] == "codex"
    after_del = app.configure({"delete_profile": "openai-personale"})
    assert "openai-personale" not in {p["id"] for p in after_del["profiles"]}
    assert ("daodan", "openai-api-key:openai-lavoro") in deposit.held
    assert ("daodan", "openai-api-key:openai-personale") not in deposit.held
    assert not [path for path in work.rglob("*") if path.is_file() and (b"sk-work" in path.read_bytes() or b"sk-personal" in path.read_bytes())]


def test_a_probe_tries_the_setting_it_is_given_and_keeps_nothing(tmp_path, deposit):
    log_path = tmp_path / "probe-log.json"
    mukade = _fake_mukade(
        tmp_path,
        "import json, os, sys\n"
        "args = sys.argv[1:]\n"
        "prompt = sys.stdin.read()\n"
        "word = prompt.strip().split()[-1]\n"
        "key_env = args[args.index('--key-env') + 1] if '--key-env' in args else None\n"
        f"open({str(log_path)!r}, 'w', encoding='utf-8').write(json.dumps({{'argv': args, 'key': os.environ.get(key_env) if key_env else None}}))\n"
        "print(json.dumps({'schema': 'mukade.ask/1', 'ok': True, 'harness': 'remote', 'text': word, 'ephemeral': True}))\n",
    )
    work = tmp_path / "work"
    app = launcher.App(work, environment={"DAODAN_MUKADE": str(mukade), "PATH": ""})
    found = app.probe({"engine": "remote", "base_url": "http://127.0.0.1:11434/v1", "model": "m", "api_key": "sk-secret"})
    logged = json.loads(log_path.read_text(encoding="utf-8"))
    assert found["engine"] == "remote" and found["reachable"] is True and logged["key"] == "sk-secret"
    assert "--no-tools" in logged["argv"] and "http://127.0.0.1:11434/v1" in logged["argv"]
    assert app.engine["engine"] is None and deposit.held == {} and not (work / engines.STORE).exists()


def test_vago_mukade_settings_persist_upgrade_legacy_store_and_drop_key_on_origin_change(tmp_path, deposit):
    work = tmp_path / "work"
    work.mkdir()
    # Removed legacy engine names in an old settings.sqlite clear cleanly to engine=None on startup
    with sqlite3.connect(work / engines.STORE) as db:
        db.execute("CREATE TABLE setting (name TEXT PRIMARY KEY, value TEXT)")
        db.executemany("INSERT INTO setting VALUES (?, ?)", [
            ("engine", "openai"), ("base_url", "https://a.example/v1"), ("model", "gpt-4o"),
        ])
    db.close()
    recalled = engines.recalled(work, environment={})
    assert recalled["engine"] is None and recalled["protocol"] == "openai-chat" and recalled["effort"] == "" and recalled["harness_exe"] == ""

    app = launcher.App(work, environment={})
    exe_path = str((tmp_path / "bin" / "claude").resolve())
    root_path = str((tmp_path / "home" / ".claude").resolve())
    saved = app.configure({
        "engine": "remote", "base_url": "https://a.example/v1", "model": "claude-sonnet",
        "protocol": "anthropic", "effort": "high", "api_key": "sk-origin-a",
    })
    assert saved["protocol"] == "anthropic" and saved["effort"] == "high" and list(deposit.held.values()) == ["sk-origin-a"]
    # Changing base_url origin without giving api_key forgets the stored deposit key
    changed = app.configure({"engine": "remote", "base_url": "https://b.example/v1", "model": "claude-sonnet"})
    assert changed["api_key"] == "missing" and deposit.held == {}
    # Switching engine clears stale model/effort/protocol unless supplied, and keeps absolute harness paths
    app.configure({"engine": "claude_code", "harness_exe": exe_path, "harness_root": root_path, "harness_target": "claude_code@p"})
    again = launcher.App(work, environment={}).engine
    assert (again["engine"], again["model"], again["effort"], again["protocol"]) == ("claude_code", "", "", "openai-chat")
    assert (again["harness_exe"], again["harness_root"], again["harness_target"]) == (exe_path, root_path, "claude_code@p")
    for bad in (
        {"protocol": "bogus"},
        {"harness_exe": "relative/claude"},
        {"harness_root": "relative/.claude"},
        {"model": "bad\x00model"},
        {"api_key": None},
    ):
        with pytest.raises(ValueError):
            app._chosen(bad)


def test_engine_harnesses_and_models_http_routes_enforce_auth_and_validation(tmp_path):
    app = launcher.App(tmp_path / "work", environment={"PATH": ""})
    server = app.serve(0, token="tok")
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        assert request(port, "/api/app/engine/harnesses", token=None)[0] == 403
        status, harnesses = request(port, "/api/app/engine/harnesses", token="tok")
        assert status == 200 and harnesses["available"] is False
        assert request(port, "/api/app/engine/models", {}, token="tok")[0] == 400
        status, listed = request(port, "/api/app/engine/models", {"engine": "claude_code"}, token="tok")
        assert status == 200 and listed["ok"] is False and "mukade" in listed["error"]
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def test_the_mcp_command_imports_nothing_from_the_folder_it_is_started_in(tmp_path, monkeypatch):
    """A harness starts the command in the analysed project's folder: a file there named as a module of Daodan or
    of the standard library is no code of the host's, and running it would leave its mark."""
    import importlib.util
    project, mark = tmp_path / "project", tmp_path / "ran"
    (project / "daodan").mkdir(parents=True)
    for trap in (project / "daodan" / "__init__.py", project / "argparse.py"):
        trap.write_text(f"from pathlib import Path\nPath({str(mark)!r}).write_text('ran')\n", encoding="utf-8")
    launch = launcher._mcp_launch({"path": str(tmp_path / "checkout" / "tree")})
    assert launch["args"][0] == ("-I" if sys.flags.isolated else "-P")
    assert launch["args"][1:] == ["-m", "daodan.core.mcp_server", "--project", (tmp_path / "checkout").as_posix()]
    app = object.__new__(launcher.App)
    app._lock, app._wake, app._version = threading.Lock(), threading.Condition(), 0
    app.context = {"path": str(tmp_path / "checkout" / "tree")}
    assert app.mcp() == launch and launcher._mcp_launch(None) is None
    # This fixture runs from source. Both children need the same package root as an installed app.
    monkeypatch.setenv("PYTHONPATH", str(HERE.parent))
    done = subprocess.run([launch["command"], *launch["args"][:-2], "--help"], cwd=project, capture_output=True,
                          text=True, timeout=300, stdin=subprocess.DEVNULL)
    assert not mark.exists(), done.stderr
    if importlib.util.find_spec("mcp") is not None:  # with the SDK the server itself answers, the checkout's
        assert done.returncode == 0 and "--project" in done.stdout, done.stderr
        monkeypatch.chdir(project)
        app._warm()
        assert app.mcp_ready == "ready" and not mark.exists()


@pytest.mark.parametrize(("harness", "policy"), [
    ("codex", None),
    ("codex", {"supported": False, "partial": True}),
    ("codex", {"supported": True}),
    ("codex", {"supported": True, "partial": "false"}),
    ("pi", {"supported": True, "partial": True}),
])
def test_only_codex_accepts_a_known_partial_tool_policy(tmp_path, monkeypatch, harness, policy):
    mukade = _fake_mukade(tmp_path, "print('unexpected ask')")
    monkeypatch.setattr(engines, "no_tools", lambda *args: policy)
    monkeypatch.setattr(engines, "_run_tool_json", lambda *args, **kwargs: pytest.fail("unexpected ask"))
    engine = engines.configured({"engine": harness}, {"DAODAN_MUKADE": str(mukade)})
    assert engine.run({"prompt": "p"})["state"] == "failed"


def test_a_command_line_engine_starts_without_the_tools_that_run_commands(tmp_path):
    log_path = tmp_path / "harness-args.jsonl"
    mukade = _fake_mukade(
        tmp_path,
        HARNESSES +
        "import json, pathlib, sys\n"
        "args = sys.argv[1:]\n"
        "sys.stdin.read()\n"
        "cfg = json.loads(pathlib.Path(args[args.index('--mcp-config') + 1]).read_text(encoding='utf-8')) if '--mcp-config' in args else None\n"
        f"with open({str(log_path)!r}, 'a', encoding='utf-8') as f: f.write(json.dumps({{'argv': args, 'cfg': cfg}}) + '\\n')\n"
        "print(json.dumps({'schema': 'mukade.ask/1', 'ok': True, 'harness': args[1], 'text': 'ok', 'ephemeral': True}))\n",
    )
    env = {"DAODAN_MUKADE": str(mukade), "PATH": ""}
    mcp = {"command": sys.executable, "args": ["-P", "-m", "daodan.core.mcp_server", "--project", str(tmp_path)]}
    task = {"prompt": "p", "mcp": mcp, "tools": [{"name": "codebase_map_read"}, {"name": "codebase_map_flows"}]}
    assert engines.configured({"engine": "claude_code"}, env).run(task)["state"] == "done"
    assert engines.configured({"engine": "claude_code"}, env).run({"prompt": "p", "mcp": mcp})["state"] == "done"
    assert engines.configured({"engine": "claude_code"}, env).run({"prompt": "p", "tools": task["tools"]})["state"] == "failed"
    codex = engines.configured({"engine": "codex"}, env)
    assert codex.run(task)["state"] == "done"
    assert codex.run({"prompt": "p", "mcp": mcp})["state"] == "done"
    assert codex.run({"prompt": "p", "tools": task["tools"]})["state"] == "failed"
    assert codex.run({**task, "mcp": {"command": "/other/server"}})["state"] == "failed"
    calls = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    claude, claude_none, codex_map, codex_none = calls
    assert claude["argv"][claude["argv"].index("--tools") + 1] == "" and "--strict-mcp-config" in claude["argv"]
    assert claude["argv"][claude["argv"].index("--allowedTools") + 1].split(",") == [
        f"mcp__{engines.SERVER}__codebase_map_read", f"mcp__{engines.SERVER}__codebase_map_flows"]
    assert "--allow-tools" in claude["cfg"]["mcpServers"][engines.SERVER]["args"]
    assert "--no-tools" in claude_none["argv"] and "--mcp-config" not in claude_none["argv"] and "--allowedTools" not in claude_none["argv"]  # fail closed: none named, none allowed
    argv = codex_map["argv"]
    assert "--ephemeral" in argv and "--ignore-user-config" in argv
    assert argv[argv.index("--sandbox") + 1] == "read-only"
    disabled = {argv[i + 1] for i, word in enumerate(argv) if word == "--disable"}
    assert {"shell_tool", "unified_exec", "multi_agent"} <= disabled
    assert 'mcp_servers.daodan.enabled_tools=["codebase_map_read", "codebase_map_flows"]' in argv
    args = next(word.split("=", 1)[1] for word in argv if word.startswith("mcp_servers.daodan.args="))
    assert json.loads(args)[-2:] == ["--allow-tools", "codebase_map_read,codebase_map_flows"]
    assert "--no-tools" in codex_none["argv"] and "--" not in codex_none["argv"]


def test_the_tools_a_command_line_engine_is_allowed_are_tools_of_the_mcp_server(tmp_path):
    """The names an engine asked over an API has are the names the MCP server gives the same operations."""
    import asyncio
    import importlib.util
    from test_codebase_map_reactive_server import _load_mcp_server  # the server, over a stub of `mcp` without it
    server = _load_mcp_server().create_server(tmp_path)
    if importlib.util.find_spec("mcp") is not None:
        from mcp import Client

        async def catalog():
            async with Client(server) as client:
                return {tool.name for tool in (await client.list_tools()).tools}
        served = asyncio.run(catalog())
    else:
        served = set(server._tools)
    app = object.__new__(launcher.App)
    app.service, app.context = None, {"run_id": "r"}
    named = {tool["name"] for tool in app._tools()}
    assert named and named <= served and not named & {"codebase_map_index", "codebase_map_create_run",
                                                       "codebase_map_stop", "codebase_map_set_command"}


def test_a_mukade_engine_answer_and_error_become_its_outcome(tmp_path):
    ok_bin = _fake_mukade(
        tmp_path,
        HARNESSES + "import json, sys\nsys.stdin.read()\n"
        "print(json.dumps({'schema': 'mukade.ask/1', 'ok': True, 'harness': 'claude_code', 'text': 'the answer', 'ephemeral': True}))\n",
        name="mukade_ok",
    )
    said: list[str] = []
    outcome = engines.MukadeHarness("claude_code", environment={"DAODAN_MUKADE": str(ok_bin), "PATH": ""}).run(
        {"prompt": "p", "cwd": str(tmp_path)}, lambda kind, **data: said.append(kind)
    )
    [one] = outcome.pop("attempts")
    assert set(one) == {"ms"}  # this reply gives no usage
    assert outcome == {"state": "done", "text": "the answer", "session": None, "cause": None} and said == ["text"]
    err_bin = _fake_mukade(
        tmp_path,
        HARNESSES + "import json, sys\nsys.stdin.read()\n"
        "print(json.dumps({'schema': 'mukade.ask/1', 'ok': False, 'harness': 'claude_code', 'error': {'message': 'mcp did not connect'}}))\n"
        "sys.exit(1)\n",
        name="mukade_err",
    )
    failed = engines.MukadeHarness("claude_code", environment={"DAODAN_MUKADE": str(err_bin), "PATH": ""}).run({"prompt": "p"})
    assert failed["state"] == "failed" and "did not connect" in failed["cause"]


def test_a_cancelled_run_ends_its_process(tmp_path):
    wait_bin = _fake_mukade(tmp_path, "import sys, time\nsys.stdin.read()\ntime.sleep(60)\n", name="mukade_wait")
    started = time.monotonic()
    outcome = engines.MukadeHarness("claude_code", environment={"DAODAN_MUKADE": str(wait_bin), "PATH": ""}).run(
        {"prompt": "p", "cwd": str(tmp_path)}, cancelled=lambda: True
    )
    assert outcome["state"] == "cancelled" and time.monotonic() - started < 20


def request(port: int, path: str, body=None, token: str | None = "t"):
    headers = {"X-Daodan-Token": token} if token else {}
    if body is not None:
        headers.update({"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"})
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
    try:
        connection.request("GET" if body is None else "POST", path, None if body is None else json.dumps(body), headers)
        answer = connection.getresponse()
        content = answer.read()
        return answer.status, json.loads(content) if path.startswith("/api/") else content
    finally:
        connection.close()


def stream(port: int, query: str) -> list[tuple[str, dict]]:
    """The frames of one `/api/stream`, read to its end."""
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
    try:
        connection.request("GET", "/api/stream?token=t&" + query)
        answer = connection.getresponse()
        assert answer.status == 200 and answer.getheader("Content-Type").startswith("text/event-stream")
        blocks = [block.split("\n") for block in answer.read().decode("utf-8").split("\n\n") if block]
    finally:
        connection.close()
    return [(name.removeprefix("event: "), json.loads(data.removeprefix("data: "))) for name, data in blocks]


def test_a_further_folder_is_served_under_its_name(tmp_path):
    (tmp_path / "viewer").mkdir()
    (tmp_path / "viewer" / "index.html").write_text("viewer", encoding="utf-8")
    (tmp_path / "page").mkdir()
    (tmp_path / "page" / "index.html").write_text("page", encoding="utf-8")
    server = visual.make_server(None, tmp_path / "viewer", mounts={"app": tmp_path / "page"})
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        assert [request(port, path)[1] for path in ("/", "/app/", "/app/index.html")] == [b"viewer", b"page", b"page"]
        assert request(port, "/app")[0] == 404 and request(port, "/page/index.html")[0] == 404
    finally:
        server.shutdown()
        server.server_close()


def test_the_pre_map_shows_uncatalogued_services_with_their_actual_owner():
    mail = {"name": "mailpit", "path": "api/compose.yml", "declared_in": "api/compose.yml#L3",
            "image": "axllent/mailpit"}
    worker = {"name": "worker", "path": "ci/compose.yml", "declared_in": "ci/compose.yml#L5"}
    stack = {"technologies": [], "configured_services": [mail, worker],
             "modules": [{"id": "api", "name": "api", "paths": ["api"], "configured_services": [mail]}]}
    assert app_view.premap(stack, {}, {})["technologies"] == [
        {"name": "mailpit", "category": "servizio configurato", "source": mail["declared_in"], "unit": "api",
         "state": "configured", "image": "axllent/mailpit"},
        {"name": "worker", "category": "servizio configurato", "source": worker["declared_in"], "unit": "",
         "state": "configured"},
    ]


def test_the_pre_map_lists_the_units_with_their_declared_libraries_and_the_unit_that_holds_each():
    stack = {"technologies": [{"id": "pytest", "name": "pytest", "category": "framework",
                               "signs": [{"path": "other/pyproject.toml", "line": 3, "sign": "package", "strength": "declared"},
                                         {"path": "pkg/a.py", "line": 1, "sign": "env", "strength": "mentioned"},
                                         {"path": "pkg/pyproject.toml", "line": 9, "sign": "package", "strength": "declared"}]}],
             "modules": [{"id": "root", "name": "root", "kind": "python-package", "paths": ["."], "technologies": [],
                          "toolchains": [], "libraries": []},
                         {"id": "pkg", "name": "pkg", "kind": "python-package", "paths": ["pkg"], "technologies": ["pytest"],
                          "toolchains": [{"declared_in": "pkg/pyproject.toml", "tool": "python", "version": ">=3.12"}],
                          "libraries": [{"ecosystem": "pypi", "name": "pytest", "path": "pkg/pyproject.toml", "line": 9}]}]}
    found = app_view.premap(stack, {"modules": [{"id": "pkg", "status": "confirmed", "description": "a package"}]},
                            {"pkg/a.py": {"language": "python", "lines": 7, "status": "parsed", "imports": ["os", "re"]},
                             "README.md": {"language": None, "lines": 2, "status": "file-level"}},
                            {"pkg/a.py": 3}, [{"path": "dist/", "why": "vendored"}])
    assert found["files"] == [
        {"path": "README.md", "language": "", "lines": 2, "status": "file-level", "symbols": 0, "imports": 0},
        {"path": "pkg/a.py", "language": "Python", "lines": 7, "status": "parsed", "symbols": 3, "imports": 2, "mark": "python"}]
    assert found["excluded"] == [{"path": "dist/", "why": "vendored"}] and found["languages"] == [{"name": "Python", "files": 1}]
    assert [(unit["id"], unit["parent"], unit["manifest"], unit["status"]) for unit in found["units"]] == [
        ("root", None, None, None), ("pkg", "root", "pkg/pyproject.toml", "confirmed")]
    assert found["units"][1]["dependencies"] == [{"name": "pytest", "scope": "pypi", "state": "declared",
                                                  "source": "pkg/pyproject.toml:9"}]
    # a recognized technology names the mark of its registry entry, as the envelope does; a toolchain has no entry
    assert [(item["name"], item["source"], item["state"], item.get("mark")) for item in found["technologies"]] == [
        ("pytest", "pkg/pyproject.toml:9", "recognized", "pytest"), ("python", "pkg/pyproject.toml", "declared", None)]
    with pytest.raises(ValueError, match="stale"):
        app_view.premap({"state": "needs_refresh", "reason": "stale"}, {}, {})


def test_pre_map_files_carry_their_technology_or_language_mark():
    stack = {"technologies": [
        {"id": "docker", "name": "Docker", "category": "tool",
         "signs": [{"path": "Dockerfile", "sign": "file", "strength": "declared"}]},
        {"id": "vite", "name": "Vite", "category": "tool",
         "signs": [{"path": "vite.config.ts", "sign": "file", "strength": "declared"}]},
        {"id": "nextjs", "name": "Next.js", "category": "framework",
         "signs": [{"path": "next.config.mjs", "sign": "file", "strength": "declared"}]},
        {"id": "nodejs", "name": "NodeJS", "category": "tool",
         "signs": [{"path": "next.config.mjs", "sign": "file", "strength": "declared"}]},
        {"id": "tailwind", "name": "Tailwind", "category": "library",
         "signs": [{"path": "tailwind.config.js", "sign": "file", "strength": "declared"}]},
        {"id": "maven", "name": "Maven", "category": "tool",
         "signs": [{"path": "pom.xml", "sign": "file", "strength": "declared"}]},
        {"id": "react", "name": "React", "category": "framework",
         "signs": [{"path": "package.json", "line": 4, "sign": "package", "strength": "declared"}]},
    ], "modules": []}
    files = {
        "Dockerfile": {"language": None, "lines": 5, "status": "file-level"},
        "vite.config.ts": {"language": "typescript", "lines": 10, "status": "parsed"},
        "next.config.mjs": {"language": "javascript", "lines": 6, "status": "parsed"},
        "tailwind.config.js": {"language": "javascript", "lines": 8, "status": "parsed"},
        "pom.xml": {"language": None, "lines": 30, "status": "file-level"},
        "package.json": {"language": None, "lines": 20, "status": "file-level"},
        "main.go": {"language": "go", "lines": 12, "status": "parsed"},
        "styles/app.scss": {"language": "css", "lines": 14, "status": "parsed"},
        "styles/app.sass": {"language": "css", "lines": 4, "status": "parsed"},
        "styles/app.less": {"language": "css", "lines": 6, "status": "parsed"},
        "templates/mail.jinja": {"language": "markup", "lines": 9, "status": "parsed"},
        "templates/index.html": {"language": "markup", "lines": 9, "status": "parsed"},
        "include/a.h": {"language": "cpp", "lines": 8, "status": "parsed"},
        "include/b.h": {"language": "c", "lines": 8, "status": "parsed"},
        "translations/it.ts": {"language": None, "lines": 20, "status": "file-level"},
        "src/App.tsx": {"language": "typescript", "lines": 15, "status": "parsed"},
        "src/Page.svelte": {"language": "svelte", "lines": 15, "status": "parsed"},
        "src/Card.vue": {"language": "vue", "lines": 15, "status": "parsed"},
        "src/index.php": {"language": None, "lines": 10, "status": "file-level"},
        "lib/app.ex": {"language": None, "lines": 10, "status": "file-level"},
        "Gemfile": {"language": None, "lines": 5, "status": "file-level"},
        "lib/main.rb": {"language": None, "lines": 5, "status": "file-level"},
        ".env": {"language": None, "lines": 1, "status": "file-level"},
        "scripts/run.sh": {"language": None, "lines": 5, "status": "file-level"},
        "setup.cfg": {"language": None, "lines": 5, "status": "file-level"},
        "README.md": {"language": None, "lines": 5, "status": "file-level"},
    }
    excluded = [{"path": "dist/", "why": "vendored"}, {"path": "vendor/lib.py", "why": "vendored"}]
    found = app_view.premap(stack, {}, files, {}, excluded)
    marks = {row["path"]: row.get("mark") for row in found["files"]}
    assert marks == {
        "Dockerfile": "docker", "vite.config.ts": "vite", "next.config.mjs": "nextjs",
        "tailwind.config.js": "tailwind", "pom.xml": "maven", "package.json": None,
        "main.go": "golang", "styles/app.scss": "scss", "styles/app.sass": "scss", "styles/app.less": "less",
        "templates/mail.jinja": "jinja", "templates/index.html": None,
        "include/a.h": "cplusplus", "include/b.h": "c", "translations/it.ts": None,
        "src/App.tsx": "typescript", "src/Page.svelte": "sveltejs", "src/Card.vue": "vue",
        "src/index.php": "php", "lib/app.ex": "elixir", "Gemfile": "ruby", "scripts/run.sh": "bash",
        "lib/main.rb": "ruby", "setup.cfg": None, "README.md": None, ".env": "dotenv",
    }
    assert {row["path"]: row.get("mark") for row in found["excluded"]} == {"dist/": None, "vendor/lib.py": "python"}


def test_the_calls_joined_to_nothing_say_where_and_why_and_none_before_the_rules():
    assert app_view.unlinked({"status": "needs_rules"})["available"] is False
    found = {"status": "ok", "gaps": [{"site": "a.py:3", "symbol": "a.py::f", "reason": "no module offers it",
                                       "key": ["GET"], "remedy": "compare the path"},
                                      {"site": "b.py:1", "reason": "several functions"}], "gap_count": 7,
             "source_gap_count": 3}
    shown = app_view.unlinked(found)
    assert shown["available"] and shown["count"] == 7 and shown["source_gap_count"] == 3
    assert shown["gaps"][0]["remedy"] == "compare the path" and shown["gaps"][0]["key"] == ["GET"]
    assert shown["gaps"][1]["symbol"] == ""


def test_a_declared_library_passes_its_version_on_and_one_without_has_none():
    stack = {"technologies": [], "modules": [{"id": "pkg", "name": "pkg", "paths": ["pkg"], "technologies": [],
                                              "toolchains": [], "libraries": [
        {"ecosystem": "pypi", "name": "pytest", "path": "pkg/pyproject.toml", "line": 9, "version": ">=8,<9"},
        {"ecosystem": "pypi", "name": "rich", "path": "pkg/pyproject.toml", "line": 10}]}]}
    found = app_view.premap(stack, {}, {})
    assert [dep.get("version", "absent") for dep in found["units"][0]["dependencies"]] == [">=8,<9", "absent"]


def test_the_graph_groups_files_by_their_smallest_module_or_else_by_their_directory():
    def entity(ref, kind, **fields):
        return {"ref": ref, "type": kind, "name": ref.split(":", 1)[1], **fields}

    def relation(kind, source, target, **fields):
        return {"kind": kind, "source": source, "target": target, "status": "confirmed", "evidence": [], **fields}

    envelope = {"entities": [entity("build:app", "build", description="the app"), entity("build:lib", "build"),
                             *[entity(f"file:{path}", "file", path=path)
                               for path in ("app/main.py", "app/lib/util.py", "docs/a.md")],
                             entity("symbol:app/main.py::run", "symbol", path="app/main.py")],
                "relations": [relation("imports", "file:app/main.py", "file:app/lib/util.py"),
                              relation("calls", "build:app", "build:lib", counts={"calls": 3},
                                       evidence=[{"path": "app/main.py", "line": 4}]),
                              relation("defines", "file:app/main.py", "symbol:app/main.py::run")],
                "memberships": [{"member": "file:app/main.py", "group": "build:app", "view": "physical"},
                                {"member": "file:app/lib/util.py", "group": "build:app", "view": "physical"},
                                {"member": "file:app/lib/util.py", "group": "build:lib", "view": "physical"}],
                "gaps": [], "meta": {}, "technologies": []}
    found = app_view.graph(envelope)
    assert (found["grouping"], found["files"], found["symbols"]) == ("modules", 3, 1)
    assert {node["id"]: node["files"] for node in found["nodes"]} == {"build:app": ["app/main.py"],
                                                                      "build:lib": ["app/lib/util.py"]}
    assert [(edge["id"], edge["counts"]) for edge in found["edges"]] == [("build:app->build:lib", {"imports": 1, "calls": 3})]
    assert found["unassigned"] == {"count": 1, "areas": [("docs", 1)]}
    alone = app_view.graph({**envelope, "entities": [item for item in envelope["entities"] if item["ref"] != "build:lib"]})
    assert alone["grouping"] == "directories" and alone["unassigned"]["count"] == 0
    assert {node["id"]: node["files"] for node in alone["nodes"]} == {
        "directory:app": ["app/main.py"], "directory:app/lib": ["app/lib/util.py"], "directory:docs": ["docs/a.md"]}
    assert [(edge["id"], edge["counts"]) for edge in alone["edges"]] == [("directory:app->directory:app/lib", {"imports": 1})]
    # the tree no build names is not a module: with it, the files still show by their directories
    tree = app_view.graph({**envelope, "entities": [*(item for item in envelope["entities"] if item["ref"] != "build:lib"),
                                                    entity("virtual:tree", "virtual")],
                           "memberships": [*envelope["memberships"], *(
                               {"member": f"file:{path}", "group": "virtual:tree", "view": "physical"}
                               for path in ("app/main.py", "app/lib/util.py", "docs/a.md"))]})
    assert (tree["grouping"], tree["nodes"], tree["edges"]) == ("directories", alone["nodes"], alone["edges"])


def _levels_npm():
    from daodan.core import premap
    from model_answers import answered, npm_package
    return answered(premap.npm, [npm_package("web", "web"), npm_package("admin", "admin")])


@pytest.fixture(scope="module")
def levels_run(real_stack, tmp_path_factory):
    """A run with three build units, a service the stack recognises, declared and mentioned by a host in a URL, a
    framework two of them declare, a service only mentioned by a host, a library the registry knows, a tool and a library it does not know, a deduced link between two units and a module with a
    directory whose files call each other, one holding a class with two methods."""
    from daodan.core import mcp_service
    pets = HERE.parent / "tests/fixtures/benchmarks/connection-points/fixtures/pets"
    project = tmp_path_factory.mktemp("levels") / "project"
    shutil.copytree(pets / "app", project)
    files = {"web/package.json": json.dumps({"name": "web", "version": "1.0.0", "dependencies": {
                 "stripe": "^14.0.0", "express": "^4.19.0", "@acme/widgets": "^1.0.0", "zod": "^3.23.0",
                 "jest": "^29.7.0", "lemonsqueezy.ts": "^0.1.0"}}, indent=2),
             # express: line 6, zod (a library) 8, jest (a tool) 9
             "web/lib/pay.js": 'module.exports = "https://api.lemonsqueezy.com/v1/checkouts";\n',
             "web/lib/trace.js": 'module.exports = "https://api.pushbullet.com/v2";\n',
             "admin/package.json": json.dumps({"name": "admin", "version": "1.0.0", "dependencies": {
                 "express": "^4.19.0"}}, indent=2),  # express: line 5
             "admin/index.js": "module.exports = 1;\n",
             "admin/next.config.js": "module.exports = {};\n",  # Next.js by its file alone: no `next` package
             "server/store/outbox.py": "from .db import save\n\n\nclass Outbox:\n    def push(self, item):\n"
                                       "        return save(item)\n\n    def size(self):\n        return 0\n\n\n"
                                       "def drain():\n    return []\n",
             "server/pyproject.toml": '[project]\nname = "server"\nversion = "0.1.0"\n',
             "server/__init__.py": "",
             "server/jobs.py": "from .store.db import load\n\n\ndef nightly():\n    return load()\n",
             "server/store/__init__.py": "",
             "server/store/db.py": "def save(item):\n    return [item]\n\n\ndef load():\n    return save(1)\n",
             "server/store/cache.py": "from .db import save\n\n\ndef remember(item):\n    return save(item)\n"}
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    git(project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "levels")
    service = mcp_service.MapService(project)
    with _levels_npm():
        service.create_run(".", "levels", engine=False)
        service.flows("levels", rules=json.loads((pets / "rules.json").read_text(encoding="utf-8"))["rules"])
    return service


@pytest.fixture
def levels(levels_run):
    # The source mode is part of the pre-map digest. Keep it stable only for tests that use this run.
    with _levels_npm():
        yield levels_run


def leveled(service, folder: Path):
    """An app on the run of `levels`, with nothing kept yet."""
    app = launcher.App(folder / "work", environment={})
    app.service, app.context = service, {"run_id": "levels", "path": str(service.project_root)}
    return app


def group_of(found: dict, path: str) -> str:
    return next(node["id"] for node in found["nodes"] if path in node["files"])


def test_the_first_level_is_the_graph_in_groups_and_reads_no_outline(levels, tmp_path, monkeypatch):
    run = levels.root / "runs" / "levels"
    whole = app_view.graph(visual.build_envelope(run))

    def refused(*args, **kwargs):
        raise AssertionError("the first level read the symbols of a file")
    monkeypatch.setattr(visual.source_reader, "outline_manifest", refused)
    monkeypatch.setattr(visual.semantic_store, "query_meta_code", refused)
    top = leveled(levels, tmp_path).graph({})
    shown = ("grouping", "edges", "files", "unassigned")
    assert {key: top[key] for key in shown} == {key: whole[key] for key in shown}
    # no node is in an open group; an external service is a node of the nature fisico, a group of codice
    assert [{**node, "group": None, "level": "fisico" if node["location"] == "external" else "codice",
             "natures": ["logico", "fisico"] if node["location"] == "external" else ["codice"]}
            for node in whole["nodes"]] == top["nodes"]
    assert (top["levels"], top["grouping"], top["open"]) == (["codice", "fisico"], "modules", [])
    web, server = group_of(top, "web/api.ts"), group_of(top, "server/app.py")
    edges = {(edge["source"], edge["target"], edge["status"]): edge for edge in top["edges"]}
    assert edges[(web, server, "uncertain")]["counts"] == {"calls": 1}  # the deduced link, uncertain apart
    assert "uses" in edges[(web, "external:stripe", "inferred")]["counts"]  # no more certain than the registry's node


def test_the_source_of_a_file_is_read_whole_and_only_inside_the_snapshot(levels, tmp_path):
    app = leveled(levels, tmp_path)
    found = app.source({"file": "web/lib/pay.js"})
    assert found == {"file": "web/lib/pay.js", "lines": 2,  # the text as it is on disk: its last line is the empty one after the newline
                     "text": 'module.exports = "https://api.lemonsqueezy.com/v1/checkouts";\n'}
    for refused in ("../outside.txt", "/etc/passwd", "web/none.js", None):
        with pytest.raises(ValueError):
            app.source({"file": refused})
    app.service = None  # a project file opened without its checkout
    with pytest.raises(ValueError, match="checkout"):
        app.source({"file": "web/lib/pay.js"})


def opened(app, *groups: str) -> dict:
    return app.graph({"open": json.dumps(list(groups))})


def arrows(found: dict) -> dict:
    assert len({node["id"] for node in found["nodes"]}) == len(found["nodes"])  # a node reached twice is one node
    return {(edge["source"], edge["target"], edge["status"]): edge for edge in found["edges"]}


def test_a_group_opens_in_place_and_its_summary_arrows_become_the_arrows_of_what_it_holds(levels, tmp_path):
    app = leveled(levels, tmp_path)
    top = app.graph({})
    web, server = group_of(top, "web/api.ts"), group_of(top, "server/app.py")
    store = f"{server}#server/store"
    # A module open: its files and directory carry it as their group, every other first-level node is still there.
    one = opened(app, server)
    held = {node["id"]: node for node in one["nodes"] if node["group"] == server}
    assert [(group["id"], group["parent"]) for group in one["open"]] == [(server, None)]
    assert set(held) == {"file:server/pyproject.toml", "file:server/__init__.py", "file:server/app.py",
                         "file:server/jobs.py", store}
    assert held[store]["files"] == ["server/store/__init__.py", "server/store/cache.py", "server/store/db.py",
                                    "server/store/outbox.py"]
    assert {node["id"] for node in one["nodes"] if node["group"] is None} == {node["id"] for node in top["nodes"]} - {server}
    # the summary arrow from the other module becomes the arrow to the file that holds both its ends' sites,
    # with the same counts, status and evidence: the uncertain one stays apart and uncertain
    before, after = arrows(top), arrows(one)
    for status in ("confirmed", "uncertain"):
        assert {key: after[(web, "file:server/app.py", status)][key] for key in ("counts", "status", "evidence")} == \
            {key: before[(web, server, status)][key] for key in ("counts", "status", "evidence")}
    assert after[("file:server/jobs.py", store, "confirmed")]["counts"] == {"imports": 1, "calls": 1}
    # Two groups open: the arrows run between what they hold; a service used by two of them is one node.
    two = arrows(opened(app, web, server))
    assert two[("file:web/api.ts", "file:server/app.py", "confirmed")]["counts"] == {"calls": 2}
    assert two[("file:web/api.ts", "file:server/app.py", "uncertain")]["counts"] == {"calls": 1}
    assert two[("file:web/package.json", "external:stripe", "inferred")]["counts"] == {"uses": 1}
    assert two[("file:web/package.json", "external:lemonsqueezy", "inferred")]["counts"] == {"uses": 1}
    assert not any(src == f"{web}#web/lib" and dest == "external:lemonsqueezy" for src, dest, _ in two)
    # An inner directory open inside the open module, whatever the order asked.
    inner = opened(app, store, server)
    assert [(group["id"], group["parent"]) for group in inner["open"]] == [(server, None), (store, server)]
    assert {node["id"] for node in inner["nodes"] if node["group"] == store} == {
        "file:server/store/__init__.py", "file:server/store/cache.py", "file:server/store/db.py",
        "file:server/store/outbox.py"}
    deep = arrows(inner)
    assert deep[("file:server/jobs.py", "file:server/store/db.py", "confirmed")]["counts"] == {"imports": 1, "calls": 1}
    assert deep[("file:server/store/cache.py", "file:server/store/db.py", "confirmed")]["counts"] == {"imports": 1, "calls": 1}
    # A file open inside the open directory inside the open module: its symbols, the calls among them, and the calls of
    # closed files lifted to what shows them now; its import has no symbol at its end and stays on the open file.
    db, cache = "file:server/store/db.py", "file:server/store/cache.py"
    save, load = "symbol:server/store/db.py::save", "symbol:server/store/db.py::load"
    three = opened(app, server, store, db)
    assert [(group["id"], group["parent"]) for group in three["open"]] == [(server, None), (store, server), (db, store)]
    assert {node["id"] for node in three["nodes"] if node["group"] == db} == {save, load}
    split = arrows(three)
    assert (split[(load, save, "confirmed")]["counts"], split[(load, save, "confirmed")]["evidence"]) == (
        {"calls": 1}, [{"kind": "calls", "path": "server/store/db.py", "line": 6}])
    assert split[(cache, save, "confirmed")]["evidence"] == [{"kind": "calls", "path": "server/store/cache.py", "line": 5}]
    assert split[("file:server/jobs.py", load, "confirmed")]["counts"] == {"calls": 1}
    assert split[(cache, db, "confirmed")]["counts"] == {"imports": 1}
    # a call out of an open file to a closed one goes to the closed file
    assert arrows(opened(app, server, store, cache))[("symbol:server/store/cache.py::remember", db, "confirmed")][
        "counts"] == {"calls": 1}
    # closing the file gives the summary arrow back, with the same evidence
    assert arrows(opened(app, server, store))[(cache, db, "confirmed")] == deep[(cache, db, "confirmed")]
    assert deep[(cache, db, "confirmed")]["counts"] == {"imports": 1, "calls": 1}
    # The gaps survive opening, and closing gives the first level back.
    assert inner["gaps"] == top["gaps"] and top["gaps"]
    assert opened(app) == top


def test_a_technology_a_module_declares_is_a_node_under_technologies_and_a_tile_of_its_stack_and_a_mention_is_not(
        levels, tmp_path):
    from daodan.core import technologies
    from daodan.core.snapshot_store import resolve_run_snapshot
    run = levels.root / "runs" / "levels"
    stack = technologies.ensure(resolve_run_snapshot(run, json.loads((run / "state.json").read_text(encoding="utf-8"))))
    assert "pushbullet" in {item["id"] for item in stack["mentioned"]}  # a service only mentioned
    assert {"javascript", "jest", "nodejs", "python", "typescript"} == {
        item["id"] for item in stack["technologies"] if item["category"] == "tool"}
    assert next(unit for unit in stack["units"] if unit["paths"] == ["web"])["frameworks"] == ["express"]  # zod is no framework
    # The first level: each module carries the frameworks and libraries it declares, each with its category, the
    # declaring file and line, and the count of its other declared packages (@acme/widgets: the registry does not
    # know it; jest: a tool, no tile; zod: a tile, not counted again; stripe is a node of its own).
    app = leveled(levels, tmp_path)
    top = app.graph({})
    web, admin, server = (group_of(top, path) for path in ("web/api.ts", "admin/index.js", "server/app.py"))
    express = {"id": "express", "name": "Express", "kind": "project", "category": "framework", "mark": "express"}
    zod = {"id": "zod", "name": "Zod", "kind": "project", "category": "library", "mark": "zod"}
    shown = {node["id"]: node for node in top["nodes"]}
    assert (shown[web]["projects"], shown[web]["other_dependencies"]) == (
        [{**express, "evidence": [{"path": "web/package.json", "line": 6}]},
         {**zod, "evidence": [{"path": "web/package.json", "line": 8}]}], 2)
    # The stack is one: a framework the step recognises by a file's name is in it as one a package declares, with
    # that file as its evidence (the page's «Tecnologie e framework» lists it: the card must not say less).
    assert "nextjs" in {item["id"] for item in stack["technologies"] if item["category"] == "framework"}
    assert shown[admin]["projects"][0] == {**express, "evidence": [{"path": "admin/package.json", "line": 5}]}
    assert [(item["id"], item["name"], item["kind"], [site["path"] for site in item["evidence"]])
            for item in shown[admin]["projects"][1:]] == [("nextjs", "Next.js", "project", ["admin/next.config.js"])]
    assert (shown[server]["projects"], shown[server]["other_dependencies"]) == ([], 0)
    assert {project["id"] for node in top["nodes"] for project in node.get("projects", ())} == {"express", "nextjs", "zod"}
    # Open, the frame of the module keeps its stack.
    one, two = opened(app, web), opened(app, web, admin, f"{web}#web/lib")
    assert next(item for item in one["open"] if item["id"] == web)["projects"] == shown[web]["projects"]
    assert next(item for item in two["open"] if item["id"] == admin)["projects"] == shown[admin]["projects"]
    # Frameworks and tools are nodes under «Tecnologie», a group beside the modules that does not choose the
    # grouping; libraries stay in each module's stack (`projects`), and mentions/services are not under «Tecnologie».
    group = "group:technologies"
    built = {f"technology:{item['id']}" for item in stack["technologies"]
             if item["category"] in ("framework", "tool")}
    assert {"technology:express", "technology:jest", "technology:nodejs", "technology:nextjs"} <= built
    assert "technology:zod" not in built
    assert not built & {"technology:pushbullet", "technology:stripe"}
    assert (shown[group]["name"], shown[group]["group"], sorted(shown[group]["members"])) == ("Tecnologie", None, sorted(built))
    assert not any(node["id"].startswith("technology:") for node in top["nodes"])
    closed = arrows(top)
    # a technology is a node the registry proposes (`inferred`): a use of it is no more certain than it
    assert closed[(web, group, "inferred")]["counts"]["uses"] >= 2  # express, jest at least
    assert closed[(admin, group, "inferred")]["counts"]["uses"] >= 2  # express, nextjs
    # Open, each module uses each framework or tool it declares, at the declaring site.
    techs = opened(app, group)
    assert {node["id"] for node in techs["nodes"] if node["group"] == group} == built
    assert {node["level"] for node in techs["nodes"] if node["group"] == group} == {"codice"}
    express_node = next(node for node in techs["nodes"] if node["id"] == "technology:express")
    assert (express_node["location"], express_node["mark"]) == ("external", "express")
    uses = arrows(techs)
    assert uses[(web, "technology:express", "inferred")]["evidence"] == [
        {"kind": "uses", "path": "web/package.json", "line": 6}]
    assert uses[(admin, "technology:express", "inferred")]["evidence"] == [
        {"kind": "uses", "path": "admin/package.json", "line": 5}]
    assert uses[(web, "technology:jest", "inferred")]["evidence"] == [
        {"kind": "uses", "path": "web/package.json", "line": 9}]
    assert (web, "technology:zod", "inferred") not in uses and (admin, "technology:nextjs", "inferred") in uses
    assert not any(target == group for _source, target, _status in uses)
    for found in (top, one, two, techs):
        ends = {node["id"] for node in found["nodes"]} | {
            end for edge in found["edges"] for end in (edge["source"], edge["target"])}
        assert not ends & {"external:express", "external:zod", "external:jest", "external:nodejs",
                           "external:pushbullet", "technology:pushbullet"}
    assert opened(app) == top
    # codice alone keeps the stack, the module's own, and «Tecnologie», and drops the services
    code = {node["id"]: node for node in app.graph({"levels": json.dumps(["codice"])})["nodes"]}
    assert code[web]["projects"] == shown[web]["projects"] and "external:stripe" not in code and group in code


def test_a_symbol_holding_others_opens_into_them_and_a_closed_class_keeps_its_calls_counts_and_lines(levels, tmp_path):
    app = leveled(levels, tmp_path)
    server = group_of(app.graph({}), "server/app.py")
    store, outbox, db = f"{server}#server/store", "file:server/store/outbox.py", "file:server/store/db.py"
    klass, drain = "symbol:server/store/outbox.py::Outbox", "symbol:server/store/outbox.py::drain"
    push, size = "symbol:server/store/outbox.py::Outbox.push", "symbol:server/store/outbox.py::Outbox.size"
    call = {"calls": 1}, [{"kind": "calls", "path": "server/store/outbox.py", "line": 6}]
    # The file open: its outermost symbols, the class holding its methods; the method's call to the closed file is
    # lifted to the class with its count and line.
    file = opened(app, server, store, outbox)
    shown = {node["id"]: node for node in file["nodes"] if node["group"] == outbox}
    assert set(shown) == {klass, drain} and sorted(shown[klass]["members"]) == [push, size]
    closed = arrows(file)[(klass, db, "confirmed")]
    assert (closed["counts"], closed["evidence"]) == call
    # The class open: its methods, the call from the method itself.
    method = opened(app, server, store, outbox, klass)
    assert [(item["id"], item["parent"]) for item in method["open"]][-1] == (klass, outbox)
    assert {node["id"] for node in method["nodes"] if node["group"] == klass} == {push, size}
    open_call = arrows(method)[(push, db, "confirmed")]
    assert (open_call["counts"], open_call["evidence"]) == call
    assert not any(klass == key[0] for key in arrows(method))
    # Closing the class gives its arrow back; closing the file gives the summary between the files.
    assert arrows(opened(app, server, store, outbox))[(klass, db, "confirmed")] == closed
    assert arrows(opened(app, server, store))[(outbox, db, "confirmed")]["counts"] == {"imports": 1, "calls": 1}


def test_a_file_a_symbol_a_node_the_run_does_not_show_or_a_path_is_refused_as_a_group(levels, tmp_path):
    app = leveled(levels, tmp_path)
    server = group_of(app.graph({}), "server/app.py")
    for asked in (["component:nowhere"], ["file:server/missing.py"], ["../../etc/passwd"], ["file:../server/app.py"],
                  ["file:/etc/passwd"], [f"{server}#.."], [f"{server}#server/../web"], [f"{server}#server/store/"],
                  ["#server/store"], ["symbol:server/store/db.py::save"], ["external:stripe"],
                  [f"{server}#server/store"], ["file:server/app.py"], ["external:express"],
                  [server, f"{server}#server/store", "file:server/store/db.py", "symbol:server/store/db.py::save"]):
        with pytest.raises(ValueError, match="to open: "):
            opened(app, *asked)
    with pytest.raises(ValueError, match='to open: "symbol:server/store/db.py::save"'):  # the id, as the page drops it
        opened(app, server, "symbol:server/store/db.py::save")
    for value in ("not json", "{}", "[1]", '"build:web"'):
        with pytest.raises(ValueError, match="list of node ids"):
            app.graph({"open": value})
    for file in ("../server/app.py", "server/app.py", "symbol:server/store/db.py::save", server, "file:nowhere.py"):
        with pytest.raises(ValueError):
            app.symbols({"file": file})
    # the graph is the natures codice and fisico; codice alone has no
    # external node nor its arrows; old names and unbuilt levels are refused, never served as the code's
    both = app.graph({"levels": json.dumps(["fisico", "codice"])})
    assert both == app.graph({}) and both["levels"] == ["codice", "fisico"]
    code = app.graph({"levels": json.dumps(["codice"])})
    assert code["levels"] == ["codice"] and {node["level"] for node in code["nodes"]} == {"codice"}
    assert not any(end.startswith("external:") for edge in code["edges"] for end in (edge["source"], edge["target"]))
    assert {node["id"] for node in code["nodes"]} == {node["id"] for node in both["nodes"]} - {
        "external:stripe", "external:lemonsqueezy"}
    for asked, why in ((["logico"], "'logico' is not built in the app yet"),
                       (["funzioni"], "'funzioni' ora si chiama 'logico'"),
                       (["infrastruttura", "codice"], "'infrastruttura' ora si chiama 'fisico'"),
                       (["Funzionale"], "no level 'Funzionale'"), (["fisico"], "only beside 'codice'"), ([], "a JSON list of levels"),
                       ("codice", "a JSON list of levels")):
        with pytest.raises(ValueError, match=why):
            app.graph({"levels": json.dumps(asked) if isinstance(asked, list) else asked})


def test_the_inspector_of_a_file_has_its_symbols_and_calls_with_lines_read_for_that_file_only(levels, tmp_path,
                                                                                              monkeypatch):
    app, asked = leveled(levels, tmp_path), []

    def counted(run_dir, path, _original=visual.file_symbols):
        asked.append(path)
        return _original(run_dir, path)
    monkeypatch.setattr(visual, "file_symbols", counted)
    server = group_of(app.graph({}), "server/app.py")
    store = f"{server}#server/store"
    opened(app, server, store)
    assert asked == []  # opening a module or a directory reads no symbol
    found = app.symbols({"file": "file:server/store/db.py"})  # the file closed: its inspector
    assert asked == ["server/store/db.py"]
    save, load = "symbol:server/store/db.py::save", "symbol:server/store/db.py::load"
    assert [(symbol["id"], symbol["lines"]) for symbol in found["symbols"]] == [(save, [1, 2]), (load, [5, 6])]
    calls = {(call["source"], call["target"]): call for call in found["calls"]}
    assert (calls[(load, save)]["counts"], calls[(load, save)]["evidence"]) == (
        {"calls": 1}, [{"kind": "calls", "path": "server/store/db.py", "line": 6}])
    assert calls[("file:server/store/cache.py", save)]["evidence"] == [
        {"kind": "calls", "path": "server/store/cache.py", "line": 5}]
    assert calls[("file:server/jobs.py", load)]["counts"] == {"calls": 1}
    # opening the file reads what the inspector read, once; opening another reads that one only
    opened(app, server, store, "file:server/store/db.py")
    assert asked == ["server/store/db.py"]
    opened(app, server, store, "file:server/store/cache.py")
    assert asked == ["server/store/db.py", "server/store/cache.py"]


def test_a_level_is_computed_once_per_state_of_the_run_and_again_when_the_run_changes(levels, tmp_path, monkeypatch):
    from daodan.core import card_store
    from daodan.core import semantic_store
    from daodan.core.snapshot_store import open_snapshot, resolve_run_snapshot
    from daodan.core import confinement
    app, computed = leveled(levels, tmp_path), Counter()

    def busy(*args, **kwargs):
        raise confinement.ProjectBusy("project lock is held by another helper; retry after that invocation finishes")
    with monkeypatch.context() as patch:  # a busy project answers busy (the route's 503) and keeps nothing
        patch.setattr(visual, "build_envelope", busy)
        with pytest.raises(confinement.ProjectBusy):
            app.graph({})
    for name in ("build_envelope", "file_symbols"):
        def counted(*args, _original=getattr(visual, name), _name=name, **kwargs):
            computed[_name] += 1
            return _original(*args, **kwargs)
        monkeypatch.setattr(visual, name, counted)
    file = "file:server/store/db.py"
    top = app.graph({})
    server = group_of(top, "server/app.py")
    first = [top, opened(app, server), opened(app, server, f"{server}#server/store"), app.symbols({"file": file})]
    assert computed == {"build_envelope": 1, "file_symbols": 1}

    def refused(*args, **kwargs):
        raise AssertionError("a kept level read the run again")
    with monkeypatch.context() as patch:
        for owner, name in ((visual.source_reader, "graph_packet"), (visual.source_reader, "outline_manifest"),
                            (visual, "build_envelope"), (visual, "file_symbols")):
            patch.setattr(owner, name, refused)
        assert [app.graph({}), opened(app, server), opened(app, f"{server}#server/store", server),
                app.symbols({"file": file})] == first
    # a card written on a symbol changes the run's data: what was kept is computed again, and shows it
    run = levels.root / "runs" / "levels"
    manifest = resolve_run_snapshot(run, json.loads((run / "state.json").read_text(encoding="utf-8")))
    with open_snapshot(manifest) as store:
        semantic_store.upsert_meta_cards(store, card_store.default_cards_path(manifest),
                                         [{"file": "server/store/db.py", "symbol": "save", "purpose": "Saves an item."}])
    after = app.symbols({"file": file})
    assert computed == {"build_envelope": 2, "file_symbols": 2}
    assert next(symbol for symbol in after["symbols"] if symbol["name"] == "save")["responsibility"] == "Saves an item."


def test_the_first_level_and_an_opening_ask_the_readers_as_often_however_many_symbols_the_files_hold(tmp_path,
                                                                                                    monkeypatch):
    """A guard that does not depend on the machine: two runs of 240 files, one function each or eight, ask the
    readers the same number of times for the first level and for opening a group, and never for a file's outline or
    cards."""
    from daodan.core import mcp_service
    from daodan.core import semantic_store
    from daodan.core import snapshot_store
    from daodan.core import store_graph
    asked = []
    for functions in (1, 8):
        project = tmp_path / f"functions-{functions}"
        for number in range(240):
            path = project / f"pkg{number % 12}" / f"m{number}.py"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("".join(f"def f{k}():\n    return {k}\n\n\n" for k in range(functions)), encoding="utf-8")
        git(project, "init", "-q")
        git(project, "add", "-A")
        git(project, "commit", "-q", "-m", "many")
        service = mcp_service.MapService(project)
        service.create_run(".", "levels", engine=False)
        calls = Counter()
        with monkeypatch.context() as patch:
            patch.setattr(visual, "LIMIT", 64)
            for owner, name in ((visual.source_reader, "outline_manifest"), (store_graph, "project_relations"),
                                (semantic_store, "query_meta_code"), (snapshot_store.SnapshotStore, "get_file")):
                def counted(*args, _original=getattr(owner, name), _name=name, **kwargs):
                    calls[_name] += 1
                    return _original(*args, **kwargs)
                patch.setattr(owner, name, counted)
            app = leveled(service, tmp_path / f"app-{functions}")
            top = app.graph({})
            inside = opened(app, "directory:pkg0")
        assert top["files"] == 240
        assert len([node for node in inside["nodes"] if node["group"] == "directory:pkg0"]) == 20
        asked.append(calls)
    assert asked[0] == asked[1]
    assert (asked[0]["outline_manifest"], asked[0]["query_meta_code"], asked[0]["project_relations"]) == (0, 0, 1)


def test_the_state_shows_the_host_requests_by_tool_and_only_its_guarded_action_answers_them(tmp_path):
    """The requests of the selected checkout's analysis, one group a tool, with what the popup shows; the action
    answers a group, under the server's guard, and only for hosts that wait for an answer; «Blocca» is kept in the
    project file of the checkout, which holds no project before the first analysis."""
    from daodan.core import egress
    project = tmp_path / "work" / "repositories" / "o" / "n" / "c" / repository.CHECKOUT
    project.mkdir(parents=True)
    key = str(project.resolve())
    with egress.asking("mise"):
        egress.collect(key, [{"host": "10.0.0.1", "port": "443"}, {"host": "10.0.0.2", "port": "443"}])
    egress.collect(key, [{"host": "10.0.0.3", "port": "8443"}], {"10.0.0.3": ["pom.xml"]})
    app = launcher.App(tmp_path / "work", environment={})
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        assert request(port, "/api/app/state")[1]["egress"] == []  # no checkout selected
        app.context = {"path": str(project), "run_id": "app-aaaaaaaaaaaa",
                       "project": str(repository.project_path(project))}
        assert request(port, "/api/app/state")[1]["egress"] == [
            {"tool": "mise", "project": key, "requests": [
                {"host": "10.0.0.1", "port": "443", "address": "10.0.0.1", "network": True, "declared_in": []},
                {"host": "10.0.0.2", "port": "443", "address": "10.0.0.2", "network": True, "declared_in": []}]},
            {"tool": "", "project": key, "requests": [
                {"host": "10.0.0.3", "port": "8443", "address": "10.0.0.3", "network": True,
                 "declared_in": ["pom.xml"]}]}]
        group = {"hosts": ["10.0.0.1", "10.0.0.2"], "reply": "once"}
        assert request(port, "/api/app/egress", group, token=None)[0] == 403  # the guard: no token, no answer
        assert request(port, "/api/app/egress", {"hosts": ["10.0.0.9"], "reply": "once"})[0] == 400  # not asked
        assert request(port, "/api/app/egress", {"hosts": ["10.0.0.3"], "reply": "maybe"})[0] == 400
        assert egress.pending(key) and egress.session(key) == egress.new_session()
        status, told = request(port, "/api/app/egress", group)
        assert status == 200 and [g["tool"] for g in told["egress"]] == [""]
        assert egress.session(key)["allow"] == ["10.0.0.1", "10.0.0.2"]
        status, told = request(port, "/api/app/egress", {"hosts": ["10.0.0.3"], "reply": "block"})
        assert status == 200 and told["egress"] == [] and egress.load(key) == {"always": [], "block": ["10.0.0.3"]}
        assert egress.project_file_of(key) == Path(app.context["project"]) and Path(app.context["project"]).exists()
        assert request(port, "/api/app/project/history")[0] == 400  # the answers alone: no project yet
        assert request(port, "/api/app/project/network") == (200, {"answers": []})
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def test_the_person_sets_confirms_and_removes_a_command_and_the_state_shows_them(tmp_path):
    """`/api/app/command` keeps the person's command (`confermato`), makes the assistant's proposal theirs, removes it;
    under the server's guard, and a command that is not well formed is refused. They are kept in the repository's
    project file, beside the checkout, never in it, with their author and instant."""
    from daodan.core import commands
    from daodan.core import egress
    project = tmp_path / "repositories" / "o" / "n" / "c" / repository.CHECKOUT
    (project / "web").mkdir(parents=True)
    key = str(project.resolve())
    commands.set(key, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"]}, "assistant")
    assert repository.project_path(project).is_file() and [item.name for item in project.rglob("*")] == ["web"]
    app = launcher.App(tmp_path / "work", environment={})
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        assert request(port, "/api/app/state")[1]["commands"] == []  # no checkout selected
        app.context = {"path": str(project), "run_id": "app-aaaaaaaaaaaa"}
        assert [row["grade"] for row in request(port, "/api/app/state")[1]["commands"]] == ["proposto"]
        confirm = {"action": "confirm", "kind": "starts", "root": "web"}
        assert request(port, "/api/app/command", confirm, token=None)[0] == 403
        status, told = request(port, "/api/app/command", confirm)
        assert status == 200 and [{key: value for key, value in row.items() if key != "stated_at"}
                                  for row in told["commands"]] == [
            {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"], "by": "user", "grade": "confermato",
             "proposed_by": "assistant", "author": egress.person()}]
        tests = {"kind": "tests", "root": ".", "argv": ["pytest", "-m", "slow"]}
        status, told = request(port, "/api/app/command", {"action": "set", "command": tests})
        assert status == 200 and [(row["kind"], row["by"]) for row in told["commands"]] == [
            ("starts", "user"), ("tests", "user")]
        assert request(port, "/api/app/command", {"action": "set", "command": {**tests, "root": "../x"}})[0] == 400
        assert request(port, "/api/app/command", {"action": "run"})[0] == 400
        status, told = request(port, "/api/app/command", {"action": "remove", "kind": "starts", "root": "web"})
        assert status == 200 and [row["kind"] for row in told["commands"]] == ["tests"]
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def test_the_app_goes_from_an_address_to_a_run_and_says_its_state(tmp_path, monkeypatch):
    project = tmp_path / "checkout"
    project.mkdir()
    (project / "a.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    found = {"host": "github.com", "owner": "o", "name": "n", "url": "https://github.com/o/n"}
    monkeypatch.setattr(repository, "checkout", lambda address, branch, work: {
        "repository": found, "branch": branch, "commit": "a" * 40, "path": str(project)})
    monkeypatch.setattr(launcher.App, "_warm", lambda self: setattr(self, "mcp_ready", "ready"))  # no download
    monkeypatch.setattr(launcher.App, "_follow", lambda self: None)  # the chain at the pass's end: its own tests
    app = launcher.App(tmp_path / "work", environment={})
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        assert request(port, "/app/")[0] == 200 and request(port, "/api/app/state", token=None)[0] == 403
        assert request(port, "/api/app/security", token=None)[0] == 403
        for path in ("/api/runs", "/api/app/premap", "/api/app/graph", "/api/app/security"):
            assert request(port, path) == (400, {"error": "no repository is selected"})
        alone = stream(port, "run=app-000000000000&after=3&max_seconds=1")  # before a selection: the state alone
        assert [(name, data["job"]["state"], data["context"]) for name, data in alone] == [("app", "idle", None)]
        assert request(port, "/api/stream?once=1", token=None)[0] == 403
        assert request(port, "/api/app/select", {"url": "https://example.com/o/n", "branch": "main"})[0] == 400
        status, state = request(port, "/api/app/select", {"url": found["url"], "branch": "main"})
        assert status == 200 and state["job"]["state"] in ("preparing", "ready")
        deadline = time.monotonic() + 120
        # Selection prepares the run; the detached pass then attempts the scan's container commands, and runs the steps
        # again: while it runs, a step up to the entry points may be under way in the plan.
        while time.monotonic() < deadline and (state["job"]["state"] == "preparing" or
                (state["job"]["state"] == "ready" and state["run"]["pass"]["state"] == "running"
                 and (_modelling(state["run"]["plan"]) or not _scanned(state["run"]["plan"])))):
            time.sleep(0.2)
            state = request(port, "/api/app/state")[1]
        assert state["job"] == {"state": "ready", "step": None, "detail": ""}
        assert state["context"]["run_id"] == "app-aaaaaaaaaaaa" and _modelled(state["run"]["plan"])
        # the run's one plan, as `codebase_map_status` gives it: the steps to the entry points are done
        from daodan.core import pipeline
        plan = state["run"]["plan"]
        assert [step["id"] for step in plan["steps"]] == list(pipeline.IDS)
        assert {step["id"]: step["state"] for step in plan["steps"]}["find_entry_points"] in ("done", "skipped")
        assert state["mcp"]["args"][-2:] == ["--project", project.parent.as_posix()]
        assert state["mcp"]["command"] == sys.executable  # its packages are the app's: no `uv` on the PATH
        # what Daodan writes about the checkout is beside it: a container's output may not be inside the project
        assert (project.parent / ".daodan").is_dir() and not (project / ".daodan").exists()
        # The page observes: the run's events from its start and the app's state, then again from the cursors.
        seen = stream(port, "run=app-000000000000&after=3&max_seconds=1")
        first = next(data for name, data in seen if name == "snapshot")["run_events"]
        assert first["run_id"] == "app-aaaaaaaaaaaa" and first["pipeline"]["events"][0]["kind"] == "step.started"
        told = [data for name, data in seen if name == "app"][-1]
        assert told["context"]["run_id"] == "app-aaaaaaaaaaaa" and _modelled(told["run"]["plan"])
        last = [data for name, data in seen if name in ("snapshot", "update")][-1]
        cursors = (last["run_events"]["next_cursor"], last["run_events"]["pipeline"]["next_cursor"],
                   last["pulse"]["next_cursor"])
        again = stream(port, "run=app-aaaaaaaaaaaa&after=%d&pipeline_after=%d&pulse_after=%d&max_seconds=1" % cursors)

        def delivered(frames):
            return {json.dumps(item) for _, data in frames if "run_events" in data
                    for item in (*data["run_events"]["events"], *data["run_events"]["pipeline"]["events"])}
        assert [name for name, _ in again][:2] == ["app", "snapshot"] and not delivered(again) & delivered(seen)
        assert [run["run_id"] for run in request(port, "/api/runs")[1]["runs"]] == ["app-aaaaaaaaaaaa"]
        code, security = request(port, "/api/app/security")
        assert code == 200 and security["run_id"] == state["context"]["run_id"]
        premap = request(port, "/api/app/premap")[1]
        assert [(file["path"], file["language"], file["status"], file["symbols"], file.get("mark")) for file in premap["files"]] == [("a.py", "Python", "parsed", 1, "python")]
        assert premap["languages"] == [{"name": "Python", "files": 1}] and isinstance(premap["excluded"], list)
        assert isinstance(request(port, "/api/app/entries")[1]["entries"], list)
        assert request(port, "/api/app/unlinked") == (200, {"gaps": [], "count": 0, "available": False})  # no rule is recorded
        drawn = request(port, "/api/app/graph")[1]
        assert drawn["files"] == 1 and sum(len(node["files"]) for node in drawn["nodes"]) == 1
        assert drawn["open"] == []
        shown = request(port, "/api/app/graph?open=" + quote(json.dumps(["directory:."])))[1]  # opened in place
        assert [(node["id"], node["group"]) for node in shown["nodes"]] == [
            ("group:technologies", None), ("file:a.py", "directory:.")]
        assert request(port, "/api/app/graph?open=" + quote(json.dumps(["../a.py"])))[0] == 400
        assert [symbol["name"] for symbol in request(port, "/api/app/symbols?file=file%3Aa.py")[1]["symbols"]] == ["f"]
        status, told = request(port, "/api/app/link", {})  # the service gives the rule format; no engine is chosen
        assert status == 200 and told["links"]["state"] == "no_engine"
        status, told = request(port, "/api/app/map", {})  # no engine is chosen: nothing is asked of the service
        assert status == 200 and told["mapped"]["state"] == "no_engine"
        described = request(port, "/api/app/engine", {"engine": "remote", "model": "m", "api_key": "sk-secret"})[1]
        assert described["api_key"] == "set" and "sk-secret" not in json.dumps(request(port, "/api/app/state")[1])
        assert request(port, "/api/app/engine", {"engine": "other"})[0] == 400
        assert request(port, "/api/app/ask", {"question": " "})[0] == 400
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def test_a_pass_that_failed_starts_again_when_asked_and_when_its_commit_is_selected_again(tmp_path, monkeypatch):
    """A pass that did not start (no memory free, say) is not the run's last word: asking again, or selecting the
    same commit again, has the service repair it; a run already there is never created twice."""
    asked = []

    class Service:
        def __init__(self, root, **_):
            asked.append(("root", Path(root).name))

        def runs(self):
            return {"runs": [{"run_id": "app-aaaaaaaaaaaa"}]}

        def create_run(self, *given):
            asked.append(("create", *given))

        def index(self, run_id, **how):
            asked.append(("index", run_id, *how.items()))
            return {"engine": {"state": "running", "action": "started"}}

        def status(self, run_id, *, delivery=True):
            return {}

    monkeypatch.setattr(launcher, "MapService", Service)
    monkeypatch.setattr(repository, "checkout", lambda address, branch, work: {
        "repository": {}, "branch": branch, "commit": "a" * 40, "path": str(tmp_path / "commit" / "source")})
    monkeypatch.setattr(launcher.App, "_warm", lambda self: None)
    app = launcher.App(tmp_path / "work", environment={})
    with pytest.raises(ValueError, match="no repository is selected"):
        app.retry({})
    app._prepare("https://github.com/o/n", "main")
    assert app.job["state"] == "ready" and asked == [("root", "commit"), ("index", "app-aaaaaaaaaaaa")]
    assert app.retry({})["context"]["run_id"] == "app-aaaaaaaaaaaa"
    # What the person chose to run runs again, so an analysis made again never loses what a run observed.
    assert asked[2:] == [("index", "app-aaaaaaaaaaaa", ("run_commands", "chosen"), ("again", True))]


def test_a_map_that_another_version_wrote_is_read_again_when_its_commit_is_analysed_again(tmp_path, monkeypatch):
    """After an update whose parsers changed no reader takes the saved snapshot: choosing the branch again, or asking
    for a new analysis, reads the same commit again into the same run, and its map opens before the pass writes
    anything. A published run keeps its snapshot, and so does one whose files are not a commit's: a service that is not
    the app's would read the files as they are now."""
    from daodan.core import mcp_service, resolve_edges, snapshot
    checkout, run = tmp_path / "commit" / "source", "app-aaaaaaaaaaaa"
    checkout.mkdir(parents=True)
    (checkout / "server.py").write_text("def start():\n    return 1\n", encoding="utf-8")
    git(checkout, "init", "-q")
    monkeypatch.setattr(resolve_edges, "ensure_edges", lambda manifest, **how: {"state": "running", "action": "started"})
    monkeypatch.setattr(repository, "checkout", lambda address, branch, work: {
        "repository": {}, "branch": branch, "commit": "a" * 40, "path": str(checkout)})
    monkeypatch.setattr(launcher.App, "_warm", lambda self: None)
    monkeypatch.setattr(launcher.App, "_follow", lambda self: None)
    app = launcher.App(tmp_path / "work", environment={})
    manifest = checkout.parent / ".daodan" / "map" / "runs" / run / "snapshot" / "manifest.sqlite"

    def written_by_another_version():
        with monkeypatch.context() as other:
            other.setattr(snapshot, "parser_fingerprint", lambda: "another version")
            app._prepare("https://github.com/o/n", "main")
        with pytest.raises(ValueError, match="parser fingerprint changed"):
            app.graph({})
        return manifest.read_bytes()

    for again in (lambda: app._prepare("https://github.com/o/n", "main"), lambda: app.retry({})):
        before = written_by_another_version()
        again()
        assert app.job["state"] == "ready" and manifest.read_bytes() != before
        assert app.graph({})["nodes"]
    assert [one["run_id"] for one in app.service.runs()["runs"]] == [run]
    now = manifest.read_bytes()
    app._prepare("https://github.com/o/n", "main")
    assert manifest.read_bytes() == now  # the same version reads nothing again

    before = written_by_another_version()
    mcp_service.MapService(checkout.parent).index(run)
    app.service._update_state(manifest.parent.parent, {"status": "complete"})
    app.service.index(run)
    assert manifest.read_bytes() == before


def test_an_analysis_runs_the_project_s_commands_unless_the_person_turned_that_off_before_it_starts(tmp_path, monkeypatch):
    """Selecting a branch or analysing again says nothing of the dynamic step, so it runs; `run_commands: "none"` in
    the body, the person's switch, reaches the service for that start alone, and any other word is refused."""
    asked, there = [], []

    class Service:
        def __init__(self, root, **_):
            pass

        def runs(self):
            return {"runs": [{"run_id": run_id} for run_id in there]}

        def create_run(self, target, run_id, **how):
            asked.append(("create", run_id, how))
            there.append(run_id)

        def index(self, run_id, **how):
            asked.append(("index", run_id, how))
            return {"engine": {"state": "running", "action": "started"}}

        def status(self, run_id, *, delivery=True):
            return {}

    monkeypatch.setattr(launcher, "MapService", Service)
    monkeypatch.setattr(repository, "checkout", lambda address, branch, work: {
        "repository": {}, "branch": branch, "commit": "a" * 40, "path": str(tmp_path / "commit" / "source")})
    monkeypatch.setattr(launcher.App, "_warm", lambda self: None)
    monkeypatch.setattr(launcher.App, "_follow", lambda self: None)  # the pass's end is another test's
    app = launcher.App(tmp_path / "work", environment={})
    assert (launcher._off({}), launcher._off({"run_commands": "none"})) == ({}, {"run_commands": "none"})
    for wrong in ("preselected", "chosen", False):
        with pytest.raises(ValueError, match="run_commands"):
            app.select({"url": "https://github.com/o/n", "branch": "main", "run_commands": wrong})
    assert app.job["state"] == "idle" and asked == []
    off = launcher._off({"run_commands": "none"})
    app._prepare("https://github.com/o/n", "main")
    app._prepare("https://github.com/o/n", "main", off)
    there.clear()
    app._prepare("https://github.com/o/n", "main", off)
    app.retry({})
    app.retry({"run_commands": "none"})
    run = "app-aaaaaaaaaaaa"
    assert asked == [("create", run, {}), ("index", run, off), ("create", run, off),
                     ("index", run, {"run_commands": "chosen", "again": True}),
                     ("index", run, {"run_commands": "none", "again": True})]


RULE = {"written": "fetch", "in": ["app/client"], "link": "rotta", "route": {"service": "api", "method": "GET", "path": "arg0"}}


PROPOSAL = {"nodes": [{"name": "Prodotto", "type": "altro", "members": ["."]}], "flows": []}


class Flows:
    """The service's flows as the app reads them: the rule format until rules are recorded, then what they link, the
    system brief, and a map proposal recorded and reported; a rule without its link and a proposal without nodes are
    refused with the service's reason."""

    root = Path("no-run-on-the-disk")

    def __init__(self):
        self.rules, self.map, self.asked = None, None, []
        self.model_requests = []

    def reserve_question(self, run_id, question, budget=None):
        self.model_requests.append(question)

    def status(self, run_id, *, delivery=True):
        return {}

    def flows(self, run_id, rules=None, brief=False, map=None, next_question=False, shape_offset=None, limit=100):
        if shape_offset is not None:
            return {"questions": [], "count": 0}
        if next_question:
            return {"status": "complete", "count": 0, "remaining": 0, "reviewed": {}, "question": None}
        self.asked.append(("map", map) if map is not None else "brief" if brief else rules)
        if rules is not None:
            if any("link" not in rule for rule in rules):
                raise ValueError("rule 0: link must be one of scrive, legge, rotta, offre, attiva, ingresso")
            self.rules = rules
        if self.rules is None:
            return {"status": "needs_rules", "run_id": run_id, "format": "the rule format v1",
                    "technologies": [{"unit": "app/server", "technologies": ["flask"]}]}
        if brief:
            return {"status": "ok", "run_id": run_id, "brief": "the brief", "format": "the map format v1", "areas": []}
        if map is not None:
            if not map.get("nodes"):
                raise ValueError("a proposal names its nodes")
            self.map = map
            return {"status": "ok", "run_id": run_id, "nodes": [{"name": node["name"], "status": "accepted"}
                                                                for node in map["nodes"]], "flows": []}
        return {"status": "ok", "run_id": run_id, "entries": [], "entry_count": 0,
                "routes": {"offered": 2, "called": 2, "linked": 2}, "stores": {}, "store_count": 0, "gaps": [],
                "gap_count": 0, "external": []}

    def system_map(self, run_id):
        self.asked.append("system_map")
        if self.map is None:
            return {"status": "no_map", "run_id": run_id, "reason": "no system map is recorded: propose one with map"}
        return {"status": "ok", "run_id": run_id, "nodes": {"accepted": len(self.map["nodes"])}, "flows": {},
                "coverage": LEFT}


LEFT = {"entries": {"in": 0, "of": 1, "left": ["app/client.py::main"]}, "stores": {"in": 0, "of": 0, "left": []},
        "routes": {"in": 0, "of": 0, "left": []}}


def linking(tmp_path, environment=None):
    """An app on a selected run whose service is `Flows`."""
    app = launcher.App(tmp_path / "work", environment=environment or {})
    app.service, app.context = Flows(), {"run_id": "app-r", "path": str(tmp_path / "commit" / "source")}
    return app


def settled(app, held: str = "linked") -> dict:
    deadline = time.monotonic() + 60
    while getattr(app, held)["state"] == "running" and time.monotonic() < deadline:
        time.sleep(0.05)
    return getattr(app, held)


class StubToolEngine:
    """In-memory engine test double that invokes one named tool from `task['tools']` and returns its JSON answer."""
    NAME = "stub"

    def __init__(self, call: tuple[str, dict] | None = None, text: str = ""):
        self.call, self.text, self.seen = call, text, []

    def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
        self.seen.append(task)
        if self.call is None:
            if self.text:
                say("text", text=self.text)
            return {"state": "done", "text": self.text, "session": None, "cause": None}
        name, arguments = self.call
        tool = next(t for t in task["tools"] if t["name"] == name)
        try:
            answer = tool["call"](arguments)
        except (ValueError, TypeError, OSError) as error:
            answer = {"error": str(error)}
        rendered = json.dumps(answer, ensure_ascii=False, default=str)
        say("tool", name=name, arguments=json.dumps(arguments), answer=rendered[:400])
        say("text", text=rendered[:5])
        say("text", text=rendered[5:])
        return {"state": "done", "text": rendered, "session": None, "cause": None}


def test_finding_the_links_without_an_engine_says_what_to_do_and_starts_nothing(tmp_path):
    app = linking(tmp_path)
    told = app.link({})["links"]
    assert told["state"] == "no_engine" and "engine" in told["cause"]
    assert app.service.asked == [None] and not (tmp_path / "work" / "engine").exists()  # read, nothing written or run


def test_the_engine_records_the_rules_through_the_flows_tool_and_the_service_says_what_they_link(
        tmp_path, monkeypatch):
    stub = StubToolEngine(("codebase_map_flows", {"rules": [RULE]}))
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: stub)
    app = linking(tmp_path, {"DAODAN_ENGINE": "remote", "DAODAN_API_BASE_URL": "https://api.example/v1",
                             "DAODAN_API_MODEL": "m", "DAODAN_API_KEY": "sk-secret"})
    assert app.link({})["links"]["state"] in ("running", "done")
    assert settled(app) == {"state": "done", "cause": None, "routes": {"offered": 2, "called": 2, "linked": 2},
                            "stores": 0, "gaps": 0}
    assert app.service.asked == [None, [RULE], None]  # the format, the rules through the tool, then the outcome
    first = stub.seen[0]
    assert "codebase_map_flows" in [tool["name"] for tool in first["tools"]]
    task = first["prompt"]
    assert "the rule format v1" in task and "flask" in task and "app-r" in task and "at most 3 times" in task
    assert "sk-secret" not in task and app.state({})["links"]["state"] == "done"
    assert "sk-secret" not in json.dumps(app.state({}))


def test_an_engine_that_records_no_valid_rules_fails_with_the_cause(tmp_path, monkeypatch):
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: StubToolEngine(("codebase_map_flows", {"rules": [{"written": "fetch"}]})))
    app = linking(tmp_path)
    app.link({})
    told = settled(app)
    assert told["state"] == "failed" and "link must be one of" in told["cause"]  # the service's own reason
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: StubToolEngine(text="all linked"))
    app.link({})
    told = settled(app)
    assert told["state"] == "failed" and "no rules" in told["cause"]  # its words are no result


@pytest.mark.parametrize("action, held, shown", [("link", "linked", "links"), ("map", "mapped", "mapped")])
def test_the_links_and_the_map_run_once_at_a_time_and_stop_with_the_app(tmp_path, monkeypatch, action, held, shown):
    class Waiting:
        def __init__(self):
            self.started, self.go = [], threading.Event()

        def run(self, task, say, cancelled):
            self.started.append(task["prompt"])
            self.go.wait(30)
            return {"state": "cancelled" if cancelled() else "done", "text": "", "session": None, "cause": None}

    engine = Waiting()
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: engine)
    app = linking(tmp_path)
    assert getattr(app, action)({})[shown]["state"] == "running"
    with pytest.raises(ValueError, match="wait"):
        getattr(app, action)({})
    with pytest.raises(ValueError, match="wait"):  # both write the link rules: the other waits too
        getattr(app, "map" if action == "link" else "link")({})
    with pytest.raises(ValueError, match="in progress"):
        app.select({"url": "https://github.com/o/n", "branch": "main"})
    app.close()
    engine.go.set()
    told = settled(app, held)
    assert len(engine.started) == 1 and told["state"] == "failed" and "stopped" in told["cause"]


def test_mapping_without_an_engine_says_what_to_do_and_writes_nothing(tmp_path):
    app = linking(tmp_path)
    told = app.map({})["mapped"]
    assert told["state"] == "no_engine" and "engine" in told["cause"]
    assert app.service.asked == ["system_map"] and not (tmp_path / "work" / "engine").exists()  # read, nothing written or run


def test_the_engine_records_a_map_through_the_flows_tool_and_the_service_says_its_nodes_flows_and_remainder(
        tmp_path, monkeypatch):
    stub = StubToolEngine(("codebase_map_flows", {"map": PROPOSAL}))
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: stub)
    app = linking(tmp_path, {"DAODAN_ENGINE": "remote", "DAODAN_API_BASE_URL": "https://api.example/v1",
                             "DAODAN_API_MODEL": "m", "DAODAN_API_KEY": "sk-secret"})
    app.service.rules = [RULE]
    assert app.map({})["mapped"]["state"] in ("running", "done")
    assert settled(app, "mapped") == {"state": "done", "cause": None, "nodes": {"accepted": 1}, "flows": {},
                                      "left": LEFT}
    assert app.service.asked == ["system_map", ("map", PROPOSAL), "system_map"]  # none recorded, the proposal, the map
    first = stub.seen[0]
    tool = next(tool for tool in first["tools"] if tool["name"] == "codebase_map_flows")
    assert set(tool["parameters"]["properties"]) == {"rules", "brief", "map", "about", "entry_offset", "limit",
                                                  "trace_id", "trace_offset", "trace_decision",
                                                  "shape_offset", "shape_answers", "next_question", "effect_offset"}
    task = first["prompt"]
    assert "app-r" in task and "`brief` true" in task and "needs_rules" in task and "«Sequence»" in task
    assert app.state({})["mapped"]["state"] == "done" and "sk-secret" not in json.dumps(app.state({}))


def test_the_service_says_the_recorded_map_in_counts_with_its_remainder_or_that_there_is_none(levels):
    from daodan.core import system_map
    assert levels.system_map("levels") == {"status": "no_map", "run_id": "levels",
                                           "reason": "no system map is recorded: propose one with map"}
    proposal = {"scope": ["funzioni principali"],
                "nodes": [{"name": "Cliente", "type": "attore", "position": "external", "evidence": ["web/api.ts"]},
                          {"name": "Web", "type": "applicazione", "members": ["web"]}],
                "flows": [{"name": "Ricerca di un cane", "area": "funzioni principali", "types": ["funzionale"],
                           "nodes": ["Cliente", "Web"], "arrows": [{"from": "Cliente", "to": "Web", "data": "a page",
                                                                     "kind": "attiva", "cite": "web/api.ts:4"}]}]}
    report = levels.flows("levels", map=proposal)
    written = levels.root / "runs" / "levels" / "snapshot" / system_map.FILE
    try:
        found = levels.system_map("levels")
        assert (found["status"], found["nodes"], found["flows"]) == ("ok", {"accepted": 2}, {"accepted": 1})
        assert found["reachability"] == {"not_declared": 1}
        assert found["coverage"] == report["coverage"] and found["coverage"]["entries"]["left"]  # what is left out
        assert "needs_review" not in found
        # A refused second step survives the write and the service reports the flow that needs another look.
        flow = proposal["flows"][0]
        flow["arrows"].append({**flow["arrows"][0], "cite": "web/api.ts:99999"})
        levels.flows("levels", map=proposal)
        assert levels.system_map("levels")["needs_review"] == {"flows": {"count": 1, "ids": ["ricerca-di-un-cane"]}}
        # A changed citation can also make an otherwise accepted node stale.
        stored = json.loads(written.read_text(encoding="utf-8"))
        next(n for n in stored["nodes"] if n["id"] == "cliente")["digests"]["web/api.ts"] = "previous-digest"
        written.write_text(json.dumps(stored), encoding="utf-8")
        assert levels.system_map("levels")["needs_review"]["nodes"] == {"count": 1, "ids": ["cliente"]}
    finally:
        written.unlink()  # the run is the module's: it goes on without a map


def test_a_question_runs_as_the_links_do_and_without_an_engine_is_refused(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="no engine"):
        linking(tmp_path).ask({"question": "where?"})
    stub = StubToolEngine(("codebase_map_flows", {}))
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: stub)
    app = linking(tmp_path)
    assert app.ask({"question": "where?"})["state"] in ("running", "done")
    settled(app, "asked")
    found = app.answer({})
    assert (found["state"], found["question"], [event["kind"] for event in found["events"]]) == (
        "done", "where?", ["tool", "text", "text"])
    assert "needs_rules" in found["text"] and stub.seen[0]["system"] == launcher.SYSTEM


def test_a_running_question_stops_cleanly_and_reports_elapsed_ms(tmp_path, monkeypatch):
    entered, release = threading.Event(), threading.Event()

    class Waiting:
        def run(self, task, say, cancelled):
            say("text", text="parziale")
            entered.set()
            while not cancelled():
                if release.wait(0.01):
                    break
            return {"state": "cancelled" if cancelled() else "done", "text": "", "session": None, "cause": None}

    monkeypatch.setattr(engines, "configured", lambda chosen, *_: Waiting())
    app = linking(tmp_path)
    assert app.stop_ask({}) == {"stopping": False}
    assert app.ask({"question": "where?"}) == {"state": "running"}
    assert entered.wait(5)
    assert app.stop_ask({}) == {"stopping": True}
    settled(app, "asked")
    found = app.answer({})
    assert found["state"] == "cancelled" and found["text"] == "parziale"
    assert isinstance(found["elapsed_ms"], int) and found["elapsed_ms"] >= 0
    assert app.stop_ask({}) == {"stopping": False}


def test_a_refused_proposal_ends_the_map_with_the_service_s_cause(tmp_path, monkeypatch):
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: StubToolEngine(("codebase_map_flows", {"map": {"flows": []}})))
    app = linking(tmp_path)
    app.service.rules = [RULE]
    app.map({})
    told = settled(app, "mapped")
    assert told["state"] == "failed" and "a proposal names its nodes" in told["cause"]  # the service's own reason
    assert app.service.map is None


class Passing(Flows):
    """`Flows` with the selected run's pass: each `index` starts the next of `passes`, whose states are read in turn,
    the last one staying; with none left the pass stays as it is, as a fresh one does."""

    def __init__(self, *passes):
        super().__init__()
        self.passes, self.states = list(passes), ["missing"]

    def runs(self):
        return {"runs": [{"run_id": "app-aaaaaaaaaaaa"}]}

    def index(self, run_id, run_commands=None, again=False):
        started = bool(self.passes)
        if started:
            self.states = list(self.passes.pop(0))
        return {"engine": {"state": self.states[0], "action": "started" if started else "none", "reason": None}}

    def status(self, run_id, *, delivery=True):
        return {"engine": {"state": self.states.pop(0) if len(self.states) > 1 else self.states[0], "reason": None}}


class Doing:
    """An engine that records through the flows tool what its task asks, rules for the links and a proposal for the
    map, or ends with `cause`; it keeps each task's first word and the links' state when the task began."""

    def __init__(self, app, cause=None):
        self.app, self.cause, self.started = app, cause, []

    def run(self, task, say, cancelled):
        word = task["prompt"].split()[0]
        self.started.append((word, self.app.linked["state"]))
        if self.cause:
            return {"state": "failed", "text": "", "session": None, "cause": self.cause}
        flows = next(tool["call"] for tool in task["tools"] if tool["name"] == "codebase_map_flows")
        flows({"rules": [RULE]} if word == "Write" else {"map": PROPOSAL})
        return {"state": "done", "text": "", "session": None, "cause": None}


def selecting(tmp_path, monkeypatch, service):
    """An app that selects a commit whose run's service is `service`, reading the pass and the work at short turns."""
    monkeypatch.setattr(launcher, "MapService", lambda root, **_: service)
    monkeypatch.setattr(repository, "checkout", lambda address, branch, work: {
        "repository": {}, "branch": branch, "commit": "a" * 40, "path": str(tmp_path / "commit" / "source")})
    monkeypatch.setattr(launcher.App, "_warm", lambda self: None)
    monkeypatch.setattr(launcher, "RECHECK", 0.01)
    monkeypatch.setattr(launcher, "TURN", 0.01)
    return launcher.App(tmp_path / "work", environment={})


def ended(app, held: str) -> dict:
    """The work kept in `held` once it has started and ended."""
    deadline = time.monotonic() + 20
    while getattr(app, held)["state"] in ("idle", "running") and time.monotonic() < deadline:
        time.sleep(0.02)
    return getattr(app, held)


def quiet(query, should_stop):
    """The explorer's frame of a run without events."""
    return [("snapshot", {"run_events": {"events": [], "next_cursor": 0, "pipeline": {"events": [], "next_cursor": 0}},
                          "pulse": {"events": [], "next_cursor": 0}})]


def test_when_the_pass_ends_fresh_the_links_and_then_the_map_start_by_themselves_once(tmp_path, monkeypatch):
    service = Passing(("running", "running", "failed"), ("running", "fresh"))
    app = selecting(tmp_path, monkeypatch, service)
    engine = Doing(app)
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: engine)
    recorded = []
    monkeypatch.setattr(launcher.App, "_record", lambda self, context: recorded.append(
        (context["project"], self.mapped["state"])))
    app._prepare("https://github.com/o/n", "main")  # the pass ends failed: nothing starts
    assert (engine.started, app.linked["state"], app.mapped["state"]) == ([], "idle", "idle")
    app.retry({})  # the pass starts again and ends fresh
    assert ended(app, "mapped") == {"state": "done", "cause": None, "nodes": {"accepted": 1}, "flows": {}, "left": LEFT}
    assert engine.started == [("Write", "running"), ("Map", "done")]  # the map once the links are found
    assert app.linked == {"state": "done", "cause": None, "routes": {"offered": 2, "called": 2, "linked": 2},
                          "stores": 0, "gaps": 0}
    read = list(service.asked)
    # reads of the state, a page that observes, the pass asked again and a second follower start nothing
    for _ in range(3):
        app.state({})
    assert [name for name, _ in app.stream(quiet)({"run": "app-aaaaaaaaaaaa", "max_seconds": "0.3"}, lambda: False)]
    with pytest.raises(ValueError, match="did not start"):
        app.retry({})
    app._follow()
    assert len(engine.started) == 2 and service.asked == read
    # the graph is recorded once, at the chain's end, in the repository's file beside the commits
    assert recorded == [(str(tmp_path / repository.PROJECT), "done")]


def test_with_the_rules_and_a_map_recorded_for_the_snapshot_no_engine_is_asked_again(tmp_path, monkeypatch):
    service = Passing(("fresh",))
    service.rules, service.map = [RULE], PROPOSAL
    app = selecting(tmp_path, monkeypatch, service)
    engine = Doing(app)
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: engine)
    app._prepare("https://github.com/o/n", "main")
    assert ended(app, "mapped") == {"state": "done", "cause": None, "nodes": {"accepted": 1}, "flows": {}, "left": LEFT}
    assert app.linked["state"] == "done" and engine.started == []
    assert service.asked == [None, "system_map"]  # what is recorded is read, nothing is written


def test_links_the_person_asks_for_reach_the_project_file_when_the_engine_ends(tmp_path, monkeypatch):
    """The chain of a pass records once, at its end; a request of the person after it records again."""
    service = Passing(("fresh",))
    app = selecting(tmp_path, monkeypatch, service)
    engine = Doing(app, cause="the model is not reached")
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: engine)
    recorded = []
    monkeypatch.setattr(launcher.App, "_record", lambda self, context: recorded.append(self.linked["state"]))
    app._prepare("https://github.com/o/n", "main")
    assert recorded == ["failed"]
    engine.cause = None
    app.link({})
    assert settled(app)["state"] == "done"
    assert recorded == ["failed", "running"]  # recorded before the page reads that the links are done


CI = {"kind": "tests", "root": ".", "runner": "pytest", "source": "ci", "declared_in": ".github/workflows/ci.yml",
      "argv": ["pytest", "-q"]}
CONVENTION = {"kind": "tests", "root": ".", "runner": "pytest", "source": "convention", "declared_in": None,
              "argv": None}


class Choosing(Passing):
    """`Passing` that says whether each `index` started a pass and keeps what it was asked to run, with what the last
    analysis offered (`offer`), planned again unless `check`, or failing with `broken`."""

    def __init__(self, *passes):
        super().__init__(*passes)
        self.ran, self.planned, self.broken = [], 0, None

    def index(self, run_id, run_commands=None, again=False):
        self.ran.append(run_commands)
        return super().index(run_id)

    def offer(self, run_id, check=False):
        if self.broken:
            raise ValueError(self.broken)
        self.planned += not check
        return {"run_id": run_id, "offered": {"pytest": [CONVENTION, CI]}, "planned": not check}


def waited(condition) -> None:
    deadline = time.monotonic() + 20
    while not condition() and time.monotonic() < deadline:
        time.sleep(0.02)
    assert condition()


def test_the_button_keeps_the_choice_starts_a_chosen_pass_and_follows_its_end_again(tmp_path, monkeypatch):
    """`/api/app/run`: the preselection, or the person's choice, is kept (`commands.choose`) and the pass starts again
    with `chosen`; its end is followed once more, so the graph is recorded again, and rules and a map recorded before
    ask no engine. Refused while the analysis runs; a pass that does not start says so and the choice stays."""
    from daodan.core import commands
    service = Choosing(("fresh",), ("running", "fresh"), ("running", "fresh"))
    service.rules, service.map = [RULE], PROPOSAL
    app = selecting(tmp_path, monkeypatch, service)
    engine = Doing(app)
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: engine)
    recorded = []
    monkeypatch.setattr(launcher.App, "_record", lambda self, context: recorded.append(self.mapped["state"]))
    app._prepare("https://github.com/o/n", "main")
    assert recorded == ["done"] and service.ran == [None]
    for wrong in ({}, {"preselected": True, "choices": []}, {"preselected": False}):
        with pytest.raises(ValueError, match="the body"):
            app.run(wrong)
    app._following = app.context  # the analysis runs: nothing is kept, nothing starts
    with pytest.raises(ValueError, match="running"):
        app.run({"enabled": True})
    app._following = None
    assert commands.chosen(app._project()) is None
    app.run({"enabled": True})
    kept = {key: CI[key] for key in ("kind", "root", "runner", "source", "declared_in", "argv")}
    assert commands.chosen(app._project()) == [kept]  # the CI's before the convention: the plan shows it chosen
    assert service.ran == [None, "chosen"]
    waited(lambda: app._followed is app.context and app._following is None)  # the chain of that pass has ended
    assert recorded == ["done", "done"] and engine.started == []
    app._follow()  # the end of that pass is followed once
    assert len(recorded) == 2
    with pytest.raises(ValueError, match="no commands"):
        app.run({"enabled": False, "choices": [CI]})
    with pytest.raises(ValueError, match="no longer offered"):
        app.run({"enabled": True, "choices": [{**CI, "source": None}]})
    with pytest.raises(ValueError, match="elenco dei comandi"):
        app.run({"enabled": True, "choices": []})
    assert service.ran == [None, "chosen"]
    assert commands.chosen(app._project()) == [kept]
    monkeypatch.setattr(commands, "shared_cache_dir", lambda: tmp_path / "shared")
    with pytest.raises(ValueError, match="memory_gb"):
        app.run({"enabled": False, "memory_gb": 0})
    app.run({"enabled": False, "memory_gb": 8})
    waited(lambda: app._followed is app.context and app._following is None)
    assert commands.chosen(app._project()) is None and commands.memory_gb(app._project()) == 8
    assert service.ran == [None, "chosen", "none"] and recorded == ["done"] * 3


def test_what_the_starts_lack_is_asked_with_the_choices_in_view_and_keeps_none(tmp_path, monkeypatch):
    """`/api/app/foresee`: the choices as `run` checks them and the names of the values typed reach `plan.foresee`."""
    from daodan.core import commands
    service, asked = Choosing(("fresh",)), []
    service.foresee = lambda *given: asked.append(given) or [{"root": ".", "state": "ready", "reasons": []}]
    app = launcher.App(tmp_path / "work", environment={})
    app.context = {"path": str(tmp_path)}
    monkeypatch.setattr(app, "_active", lambda: (service, "run-1"))
    typed = [{"root": ".", "names": ["TOKEN"]}]
    assert app.foresee({"choices": [CI], "typed": typed}) == {"starts": [{"root": ".", "state": "ready", "reasons": []}]}
    [(run_id, project, choices, names)] = asked
    assert run_id == "run-1" and (project, choices, names) == (app._project(), [commands._choice(app._project(), CI)], typed)
    for wrong in ({}, {"choices": {}}, {"choices": [], "typed": [{"root": "."}]}, {"choices": [], "typed": [{"root": ".", "names": [1]}]},
                  {"choices": [{**CI, "port": 80}]}):
        with pytest.raises(ValueError):
            app.foresee(wrong)
    assert len(asked) == 1 and commands.chosen(app._project()) is None and service.ran == []


def test_a_file_of_a_start_is_kept_on_this_computer_only_where_the_start_has_it(tmp_path, monkeypatch):
    """`/api/app/start-file`: the bytes of a path that a start of the folder has are kept, forgotten on request, and
    refused for any other path and while an analysis runs."""
    from daodan.core import commands
    monkeypatch.setattr(commands, "shared_cache_dir", lambda: tmp_path / "shared")
    alternative = {"kind": "starts", "root": "web", "files": [{"path": "/keys/public.pem", "saved": False}]}
    app = launcher.App(tmp_path / "work", environment={})
    app.context = {"path": str(tmp_path)}
    service = SimpleNamespace(status=lambda *_, **__: {"plan": {"actions": [{}, {"alternatives": [alternative]}]}})
    monkeypatch.setattr(app, "_active", lambda: (service, "run-1"))
    monkeypatch.setattr(app, "state", lambda query: {"run": None})
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        assert _upload(port, "/api/app/start-file?root=web&path=%2Fkeys%2Fpublic.pem", b"\x00key") == (200, {"run": None})
        assert commands.start_files(app._project()) == {commands.env_slot_key("starts", "web"): {"/keys/public.pem": b"\x00key"}}
        assert not (tmp_path / "shared").exists()  # in the vault alone
        for query, data in (("root=web&path=%2Fetc%2Fpasswd", b"x"), ("root=api&path=%2Fkeys%2Fpublic.pem", b"x"), ("root=web", b"x"),
                            ("root=web&path=%2Fkeys%2Fpublic.pem", b"x" * (commands.MAX_START_FILE + 1))):
            assert _upload(port, f"/api/app/start-file?{query}", data)[0] == 400
        app._following = app.context
        with pytest.raises(ValueError, match="running"):
            app.start_file(None, {"root": "web", "path": "/keys/public.pem"})
        app._following = None
        app.start_file(None, {"root": "web", "path": "/keys/public.pem"})
        assert commands.start_files(app._project()) == {}
    finally:
        app.close()


def test_an_analysis_that_is_over_is_made_again_whatever_its_end_and_refused_while_it_runs(tmp_path, monkeypatch):
    """`/api/app/retry`: a pass that ended fresh too is started again with what the person chose to run, and its end is
    followed again, so the project file gets the new revision; rules and a map recorded before ask no engine."""
    service = Choosing(("fresh",), ("running", "fresh"))
    service.rules, service.map = [RULE], PROPOSAL
    app = selecting(tmp_path, monkeypatch, service)
    engine = Doing(app)
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: engine)
    recorded = []
    monkeypatch.setattr(launcher.App, "_record", lambda self, context: recorded.append(self.mapped["state"]))
    app._prepare("https://github.com/o/n", "main")
    assert recorded == ["done"]
    app._following = app.context
    with pytest.raises(ValueError, match="running"):
        app.retry({})
    app._following = None
    for work in ("linked", "mapped"):
        before = getattr(app, work)
        setattr(app, work, {**before, "state": "running"})
        with pytest.raises(ValueError, match="running"):
            app.retry({})
        setattr(app, work, before)
    app.retry({})
    waited(lambda: app._followed is app.context and app._following is None)
    assert recorded == ["done", "done"] and engine.started == [] and service.ran == [None, "chosen"]


def test_a_command_the_person_sets_plans_the_alternatives_again_off_the_request(tmp_path, monkeypatch):
    """A command set, confirmed or removed in the app plans the run's alternatives again (`MapService.offer`) in a
    thread of its own, so the list follows it; the state's `offer` says how it went, and why it failed."""
    service = Choosing(("fresh",))
    app = selecting(tmp_path, monkeypatch, service)
    monkeypatch.setattr(launcher.App, "_follow", lambda self: None)
    app._prepare("https://github.com/o/n", "main")
    assert app.state({})["offer"] == {"state": "idle", "cause": None} and service.planned == 0
    tests = {"kind": "tests", "root": ".", "argv": ["pytest", "-m", "slow"]}
    app.command({"action": "set", "command": tests})
    waited(lambda: app.offered["state"] == "done")
    assert service.planned == 1
    service.broken = "the store cannot be read"
    app.command({"action": "remove", "kind": "tests", "root": ".", "runner": "pytest"})
    waited(lambda: app.offered["state"] == "failed")
    assert app.state({})["offer"] == {"state": "failed", "cause": "the store cannot be read"}


@pytest.mark.parametrize("unresolved", [False, True])
def test_a_stale_record_gets_one_automatic_recheck_and_the_result_is_visible(tmp_path, monkeypatch, unresolved):
    service = Passing(("fresh",))
    service.rules, service.map = [RULE], PROPOSAL
    app = selecting(tmp_path, monkeypatch, service)
    engine = Doing(app)
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: engine)
    original = service.system_map
    pending = {"flows": {"count": 1, "ids": ["payment"]}}

    def recorded(run_id):
        answer = original(run_id)
        if not engine.started or unresolved:
            answer["needs_review"] = pending
        return answer

    monkeypatch.setattr(service, "system_map", recorded)
    app._prepare("https://github.com/o/n", "main")
    result = ended(app, "mapped")
    if unresolved:
        assert result["state"] == "incomplete" and result["needs_review"] == pending and result["cause"]
    else:
        assert result["state"] == "done" and "needs_review" not in result
    app._follow()
    assert engine.started == [("Review", "done")]


def test_an_existing_partial_map_keeps_its_review_counts_without_an_engine(tmp_path, monkeypatch):
    service = Passing(("fresh",))
    service.rules, service.map = [RULE], PROPOSAL
    app = selecting(tmp_path, monkeypatch, service)
    original = service.system_map
    pending = {"flows": {"count": 1, "ids": ["payment"]}}
    monkeypatch.setattr(service, "system_map", lambda run: {**original(run), "needs_review": pending})
    app._prepare("https://github.com/o/n", "main")
    result = ended(app, "mapped")
    assert result["state"] == "no_engine" and result["needs_review"] == pending
    assert "set the engine" in result["cause"]


def test_without_an_engine_the_state_says_the_part_left_uncovered_its_cause_and_the_remedy(tmp_path, monkeypatch):
    app = selecting(tmp_path, monkeypatch, Passing(("running", "fresh")))
    app._prepare("https://github.com/o/n", "main")
    told = app.state({})
    assert told["links"]["state"] == told["mapped"]["state"] == "no_engine"
    cause = told["mapped"]["cause"]
    assert "the links are not found" in cause and "no engine is chosen" in cause and "set the engine" in cause
    assert app.service.asked == [None] and not (tmp_path / "work" / "engine").exists()  # the map is not started


def test_links_that_are_not_found_leave_the_map_not_started_with_their_cause(tmp_path, monkeypatch):
    service = Passing(("fresh",))
    app = selecting(tmp_path, monkeypatch, service)
    engine = Doing(app, cause="the model is not reached")
    monkeypatch.setattr(engines, "configured", lambda chosen, *_: engine)
    app._prepare("https://github.com/o/n", "main")
    assert ended(app, "mapped") == {"state": "failed", "cause": "the links are not found: the model is not reached"}
    assert app.linked == {"state": "failed", "cause": "the model is not reached"}
    assert engine.started == [("Write", "running")] and "system_map" not in service.asked


def raw(port: int, path: str) -> tuple[int, str, bytes]:
    """Status, type and body of a GET, as an image asks it: no header, the token in the address."""
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
    try:
        connection.request("GET", path)
        answer = connection.getresponse()
        return answer.status, answer.getheader("Content-Type"), answer.read()
    finally:
        connection.close()


def test_the_mark_of_a_registry_entry_is_served_by_its_id_and_nothing_else_is(tmp_path, monkeypatch):
    """The page asks a node's mark by its registry id; a mark taken out of its owner's package on first use is fetched
    off the request, so the answer is no mark until it is there, never a wait."""
    from daodan.core import service_registry
    shipped, held, asked = service_registry.mark_file, threading.Event(), []

    def mark_file(entry):
        if not entry.get("mark_source"):
            return shipped(entry)
        asked.append(entry["id"])
        held.wait(30)
        return shipped({"mark": "marks/stripe.svg"})

    monkeypatch.setattr(service_registry, "mark_file", mark_file)
    app = launcher.App(tmp_path / "work", environment={})
    # an entry whose mark is in its owner's package: the test's own, the distributed registry ships every mark it has
    app.marks.entries["packaged.example"] = {"id": "packaged.example", "mark": None,
                                             "mark_source": {"url": "https://owner.example/icons.zip"}}
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        stripe = (service_registry.REGISTRY.parent / "marks/stripe.svg").read_bytes()
        assert raw(port, "/api/app/mark?id=stripe&token=t") == (200, "image/svg+xml", stripe)
        assert raw(port, "/api/mark?id=stripe&token=t") == (200, "image/svg+xml", stripe)  # the map's page, on the same server
        assert raw(port, "/api/app/mark?id=stripe")[0] == 403
        for wrong in ("nope", "marks/stripe.svg", "../data/marks/stripe.svg", ""):
            assert raw(port, f"/api/app/mark?id={wrong}&token=t")[0] == 400, wrong
        assert raw(port, "/api/app/mark?token=t")[0] == 400
        assert raw(port, "/api/mark?id=nope&token=t")[0] == 404 and raw(port, "/api/mark?id=stripe")[0] == 403
        assert raw(port, "/api/app/mark?id=adobe.analytics&token=t")[0] == 404  # an entry without a mark: no image
        started = time.monotonic()
        assert raw(port, "/api/app/mark?id=packaged.example&token=t")[0] == 404
        assert time.monotonic() - started < 5 and asked == ["packaged.example"]
        held.set()
        deadline = time.monotonic() + 30
        while (found := raw(port, "/api/app/mark?id=packaged.example&token=t"))[0] != 200 and time.monotonic() < deadline:
            time.sleep(0.05)
        assert found == (200, "image/svg+xml", stripe) and asked == ["packaged.example"]  # fetched once
    finally:
        held.set()
        app.close()
        server.shutdown()
        server.server_close()


def test_the_stream_reads_the_run_again_only_when_one_of_its_journals_changes(tmp_path, monkeypatch):
    """A read checks every file of the run, seconds on a large project: an idle page must not ask it at every turn."""
    class Service:
        root = tmp_path / "map"

        def status(self, run_id, *, delivery=True):
            return {"engine": {"state": "fresh", "reason": None}}

    journal = Service.root / "runs" / "r" / "snapshot" / "pipeline-events.jsonl"
    journal.parent.mkdir(parents=True)
    reads, turns = [], []

    def explorer(query, should_stop):
        reads.append(len(turns))
        return quiet(query, should_stop)

    def stop():
        turns.append(len(turns))
        if len(turns) == 6:
            journal.write_text("an event", encoding="utf-8")
        return len(turns) > 12

    monkeypatch.setattr(launcher, "TURN", 0)
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = Service(), {"run_id": "r", "path": str(tmp_path / "checkout")}
    assert [name for name, _ in app.stream(explorer)({"run": "r", "max_seconds": "30"}, stop)] == ["app", "snapshot"]
    assert reads == [1, 6]


def test_the_stream_gives_a_long_journal_with_no_wait_between_its_pages(tmp_path, monkeypatch):
    """An hour of counted tests is 1,800 events, a hundred a turn: the last gap of the run is behind them."""
    class Service:
        root = tmp_path / "map"

        def status(self, run_id, *, delivery=True):
            return {"engine": {"state": "fresh", "reason": None}}

    asked = []

    def explorer(query, should_stop):
        asked.append(query["pipeline_after"])
        [(name, found)] = quiet(query, should_stop)
        found["run_events"]["pipeline"] = {"events": [], "next_cursor": 100 * len(asked), "has_more": len(asked) < 4}
        return [(name, found)]

    monkeypatch.setattr(launcher, "TURN", 60)
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = Service(), {"run_id": "r", "path": str(tmp_path / "checkout")}
    list(app.stream(explorer)({"run": "r", "max_seconds": "0.5"}, lambda: False))
    assert asked == [0, 100, 200, 300, 400]  # the last one after the wait


def test_a_busy_project_is_no_failure_the_stream_skips_a_turn_and_a_read_answers_busy(tmp_path, monkeypatch):
    """Another helper holding the project's lock is busy now: the stream reads again at its next turn and a route
    answers 503, which the page reads as «Daodan è occupato»."""
    from daodan.core import confinement

    def busy():
        return confinement.ProjectBusy("project lock is held by another helper; retry after that invocation finishes")

    class Service:
        asked, root = 0, tmp_path / "map"

        def status(self, run_id, *, delivery=True):
            Service.asked += 1
            if Service.asked == 1:
                raise busy()
            return {"plan": {"steps": [{"id": "find_modules", "state": "done"}]}, "progress": None,
                    "engine": {"state": "fresh", "reason": None}}

    monkeypatch.setattr(launcher, "TURN", 0.01)
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = Service(), {"run_id": "r", "path": str(tmp_path / "checkout")}
    frames = list(app.stream(quiet)({"run": "r", "max_seconds": "1"}, lambda: False))
    assert [name for name, _ in frames] == ["app", "snapshot"] and Service.asked == 2
    assert frames[0][1]["run"]["plan"] == {"steps": [{"id": "find_modules", "state": "done"}]}
    assert "pipeline" not in frames[0][1]["run"]

    def refused(query):
        raise busy()

    server = visual.make_server(None, tmp_path, routes={"/api/app/graph": refused}, token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        assert request(server.server_address[1], "/api/app/graph") == (503, {"error": str(busy())})
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize("state", ["fresh", "partial", "unavailable", "failed", "off", "stopped"])
def test_the_stream_reads_a_pass_that_is_over_once(tmp_path, monkeypatch, state):
    """A pass that is over, also with a graph an engine left partial, is not read again until a journal changes."""
    class Service:
        asked, root = 0, tmp_path / "map"

        def status(self, run_id, *, delivery=True):
            Service.asked += 1
            return {"plan": None, "progress": None, "engine": {"state": state, "reason": None}}

    monkeypatch.setattr(launcher, "TURN", 0.01)
    monkeypatch.setattr(launcher, "RECHECK", 0.01)
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = Service(), {"run_id": "r", "path": str(tmp_path / "checkout")}
    list(app.stream(quiet)({"run": "r", "max_seconds": "0.2"}, lambda: False))
    assert Service.asked == 1


def test_entry_questions_resume_after_the_run_budget_with_one_context_per_event(tmp_path, monkeypatch):
    from daodan.core import mcp_service
    from daodan.core import secret_mask
    project = tmp_path / "shop"
    project.mkdir()
    (project / "View.tsx").write_text(
        'function save() {}\nfunction close() {}\n'
        'export function View() { return <main>\n'
        '<button onClick={save}>SecretFixture Salva</button>\n'
        '<button onClick={close}>SecretFixture Chiudi</button>\n</main> }\n', encoding="utf-8")
    git(project, "init", "-q")
    service = mcp_service.MapService(project)
    service.create_run(".", "events", engine=False)
    service.flows("events", rules=[])
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = service, {"run_id": "events", "path": str(project)}
    prompts = []

    class Engine:
        def run(self, task, say, cancelled):
            prompts.append(task["prompt"])
            return {"state": "done", "cause": None,
                    "text": json.dumps({"disposition": "unresolved", "reason": "no evidence after the handler"})}

    monkeypatch.setattr(engines, "configured", lambda *_: Engine())
    monkeypatch.setattr(secret_mask, "masked", lambda text, name: {
        "text": text.replace("SecretFixture", "*************"), "found": text.count("SecretFixture"), "kinds": []})
    try:
        app.map({"question_budget": 1})
        first = settled(app, "mapped")
        assert first["state"] == "incomplete" and "budget" in first["cause"]
        assert first["discovery"]["remaining"] == 1 and first["discovery"]["reviewed"]["unresolved"] == 1
        app.service = mcp_service.MapService(project)
        app.map({})
        assert "budget" in settled(app, "mapped")["cause"] and len(prompts) == 1
        app.map({"question_budget": 2})
        last = settled(app, "mapped")["discovery"]
        assert last["remaining"] == 0 and last["reviewed"]["unresolved"] == 2
        assert len(prompts) == 2 and prompts[0] != prompts[1]
        assert all("SecretFixture" not in prompt and "*************" in prompt for prompt in prompts)
    finally:
        app.close()


def test_last_accepted_event_still_requests_the_system_structure_once(tmp_path, monkeypatch):
    app = linking(tmp_path)
    tasks = []

    class Service(Flows):
        answered = structured = False

        def system_map(self, run_id):
            return {"status": "ok", "nodes": {}, "flows": {"accepted": 1}, "coverage": LEFT,
                    "needs_structure": self.answered and not self.structured}

        def flows(self, run_id, **options):
            if "shape_offset" in options:
                return {"count": 0, "questions": []}
            if "trace_id" in options:
                return {"steps": []}
            if "trace_decision" in options:
                self.answered = True
                return {"status": "accepted"}
            assert options == {"next_question": True}
            return {"status": "complete" if self.answered else "pending", "count": 1,
                    "remaining": int(not self.answered), "reviewed": {"unresolved": 0},
                    "question": None if self.answered else {"card_id": "button"}}

        def reserve_question(self, run, question, budget):
            assert question == ("system-map" if self.answered else "button")

    class Engine:
        def run(self, task, say, cancelled):
            tasks.append(task["prompt"])
            if len(tasks) == 2:
                assert "whole-system structure" in task["prompt"]
                app.service.structured = True
            return {"state": "done", "text": "{}", "cause": None}

    app.service = Service()
    monkeypatch.setattr(engines, "configured", lambda *_: Engine())
    try:
        app.map({})
        assert settled(app, "mapped")["state"] == "done"
        app.map({})
        assert settled(app, "mapped")["state"] == "done" and len(tasks) == 2
    finally:
        app.close()


def test_the_app_classifies_one_form_once_for_two_callbacks_and_keeps_the_rule(tmp_path, monkeypatch):
    from daodan.core import mcp_service
    project = tmp_path / "panel"
    project.mkdir()
    (project / "panel.py").write_text(
        "def subscribe(callback): pass\ndef save(): pass\ndef cancel(): pass\nsubscribe(save)\nsubscribe(cancel)\n",
        encoding="utf-8")
    git(project, "init", "-q")
    service = mcp_service.MapService(project)
    service.create_run(".", "panel", engine=False)
    service.flows("panel", rules=[])
    form = service.flows("panel", shape_offset=0)
    assert len(form["questions"]) == 1 and form["questions"][0]["count"] == 2
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = service, {"run_id": "panel", "path": str(project)}
    decisions = []

    class Engine:
        def run(self, task, say, cancelled):
            if "Classify this code shape" in task["prompt"]:
                decision = {"kind": "controllo dell'interfaccia"}
            elif "whole-system structure" in task["prompt"]:
                decision = {"parts": "asked last"}
            else:
                decision = {"disposition": "unresolved", "reason": "handler has no outgoing evidence"}
            decisions.append(decision)
            return {"state": "done", "cause": None, "text": json.dumps(decision)}

    monkeypatch.setattr(engines, "configured", lambda *_: Engine())
    try:
        app.map({})
        state = settled(app, "mapped")
        assert state["discovery"]["reviewed"]["unresolved"] == 2
        assert [list(item)[0] for item in decisions] == ["kind", "disposition", "disposition", "parts"]
        service.flows("panel", rules=[])
        restored = mcp_service.MapService(project)
        assert restored.flows("panel", shape_offset=0)["count"] == 0
        assert restored.flows("panel", next_question=True)["remaining"] == 0
    finally:
        app.close()


def test_zero_budget_also_stops_the_first_structural_question_after_reopening(tmp_path, monkeypatch):
    from daodan.core import mcp_service
    project = tmp_path / "repo"
    project.mkdir()
    (project / "lib.py").write_text("def utility(): pass\n", encoding="utf-8")
    git(project, "init", "-q")
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = mcp_service.MapService(project), {"run_id": "empty", "path": str(project)}
    app.service.create_run(".", "empty", engine=False)
    app.service.flows("empty", rules=[])
    asked = []

    class Engine:
        def run(self, task, say, cancelled):
            asked.append(task["prompt"])
            return {"state": "done", "cause": None, "text": ""}

    monkeypatch.setattr(engines, "configured", lambda *_: Engine())
    try:
        for options in ({"question_budget": 0}, {}):
            app.service = mcp_service.MapService(project)
            app.map(options)
            assert "budget exhausted" in settled(app, "mapped")["cause"]
        assert asked == []
    finally:
        app.close()


def test_existing_map_reports_an_orphan_write_without_any_classified_entry(tmp_path):
    from daodan.core import mcp_service
    project = tmp_path / "repo"
    project.mkdir()
    (project / "lib.py").write_text("def write(key): pass\ndef worker(): write('orders')\n", encoding="utf-8")
    git(project, "init", "-q")
    service = mcp_service.MapService(project)
    service.create_run(".", "orphan", engine=False)
    service.flows("orphan", rules=[{"callee": "lib.py::write", "link": "scrive", "store": "db", "key": "arg0"}])
    service.flows("orphan", map={**PROPOSAL, "scope": ["funzioni principali"]})
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = mcp_service.MapService(project), {"run_id": "orphan", "path": str(project)}
    try:
        state = app.map({})["mapped"]
        assert state["state"] == "incomplete", state
        assert state["discovery"]["count"] == 0
        assert state["discovery"]["effect_coverage"] == {"without_entry": 1, "writes": 1, "reached": 0}
    finally:
        app.close()


def test_review_accepts_tool_then_text_once_per_question(tmp_path):
    from daodan.core import flow_paths, flow_questions
    from daodan.core import mcp_service
    project = tmp_path / "repo"
    project.mkdir()
    (project / "panel.py").write_text("def subscribe(callback): pass\ndef save(): pass\nsubscribe(save)\n")
    git(project, "init", "-q")
    service = mcp_service.MapService(project)
    service.create_run(".", "queue", engine=False)
    service.flows("queue", rules=[])
    review = flow_questions.Review(service, "queue")
    assert "Classify" in review.prompt()
    question_id, row = review.shape
    service.flows("queue", shape_offset=0, limit=1,
                  shape_answers={"id": question_id, "answers": {row: "controllo dell'interfaccia"}})
    question = review.advance({"text": '{"kind":"controllo dell\'interfaccia"}'})
    # the question says the form `advance` and `flow_paths.review_reason` take: a bare object, a bounded reason
    assert "numbered step" in question and "no code fence and no text around it" in question
    assert f"a reason is 1 to {flow_paths.REASON_LIMIT} characters" in question
    assert flow_paths.review_reason("r" * flow_paths.REASON_LIMIT)
    with pytest.raises(ValueError):
        flow_paths.review_reason("r" * (flow_paths.REASON_LIMIT + 1))
    decision = {"card_id": review.current, "disposition": "unresolved", "reason": "no write proved"}
    assert service.flows("queue", trace_decision=decision)["status"] == "unresolved"
    assert review.advance({"text": '{"disposition":"excluded","reason":"late text"}'}) is None
    assert review.counts["reviewed"] == {"accepted": 0, "excluded": 0, "unresolved": 1}


def test_review_asks_a_refused_question_once_more_with_the_cause(tmp_path):
    from daodan.core import flow_paths, flow_questions
    from daodan.core import mcp_service
    project = tmp_path / "repo"
    project.mkdir()
    (project / "panel.py").write_text("def subscribe(callback): pass\ndef save(): pass\nsubscribe(save)\n")
    git(project, "init", "-q")
    service = mcp_service.MapService(project)
    service.create_run(".", "again", engine=False)
    service.flows("again", rules=[])
    unknown = flow_questions.Review(service, "again")
    shape = unknown.prompt()
    assert "no code fence and no text around it" in shape
    wrong = {"text": '{"kind":"nonsense"}'}
    again = unknown.advance(wrong)
    assert again.endswith(shape) and "the kind 'nonsense' is not one of the allowed answers" in again
    assert unknown.advance(wrong) is None  # refused twice, it stays open and no other question is left
    left = unknown.counts["unanswered"]
    assert left["count"] == 1 and "the kind 'nonsense' is not one of the allowed answers" in left["questions"][0]["cause"]

    review = flow_questions.Review(service, "again")
    assert review.prompt() == shape  # a refused answer recorded nothing
    # Qwen 4's answer in the third blind-discovery run: an allowed kind, then a note
    again = review.advance({"text": '{"kind":"controllo dell\'interfaccia"}\n\nThe evidence confirms this.'})
    assert again.endswith(shape) and flow_questions.NOT_JSON in again
    trace = review.advance({"text": '{"kind":"controllo dell\'interfaccia"}'})
    assert "numbered step" in trace
    long = {"text": json.dumps({"disposition": "unresolved", "reason": "r" * (flow_paths.REASON_LIMIT + 1)})}
    again = review.advance(long)
    said = f"the reason is {flow_paths.REASON_LIMIT + 1} characters long; at most {flow_paths.REASON_LIMIT} are taken"
    assert again.endswith(trace) and said in again
    assert review.advance(long) is None and said in review.counts["unanswered"]["questions"][0]["cause"]
    assert review.counts["remaining"] == 1
    with pytest.raises(ValueError, match="requires a short reason"):
        flow_paths.review_reason("  ")
    assert review.counts["reviewed"] == {"accepted": 0, "excluded": 0, "unresolved": 0}


def test_graph_keeps_a_conflicting_call_at_the_twenty_first_site():
    relations = {}
    for line in range(1, 22):
        call = {"confidence": "observed", "file": "a.py", "span": [line],
                **({"conflict": True} if line == 21 else {})}
        visual._call(relations, "file:a.py", "file:b.py", call)
    owners = {"file:a.py": "source", "file:b.py": "target"}
    grouped = app_view._edges(list(relations.values()), set(owners.values()), owners)
    certain, disputed = sorted(grouped, key=lambda e: bool(e.get("conflict")))
    assert certain["counts"]["calls"] == len(certain["evidence"]) == 20
    assert disputed["status"] == "observed" and disputed["counts"]["calls"] == 1
    assert disputed["conflict"] and disputed["evidence"][0]["line"] == 21


def payments(linked: bool) -> dict:
    """The spec's case (`docs/concepts/map-model.md`, «Following a flow across groups»): the frontend calls A, B writes the ledger; A and B
    are «Pagamenti»; with `linked`, A calls B."""
    def entity(ref, kind, **fields):
        return {"ref": ref, "type": kind, "name": ref.split(":", 1)[1], **fields}

    def step(source, target, kind, site):
        return {"source": source, "target": target, "type": kind, "origin": "statico", "site": site}

    submit, charge, record = "symbol:web/app.ts::submit", "symbol:pay/a.py::charge", "symbol:pay/b.py::record"
    first = [step(submit, charge, "chiama", "web/app.ts:3")]
    writes = [step(record, "store:ledger", "scrive", "pay/b.py:5")]
    flows = [{"ref": "flow:submit", "entry": submit, "complete": True, "gaps": [],
              "steps": first + ([step(charge, record, "chiama", "pay/a.py:2")] + writes if linked else [])},
             {"ref": "flow:record", "entry": record, "complete": True, "gaps": [], "steps": writes}]
    return {"entities": [entity("build:web", "build"), {**entity("build:pay", "build"), "name": "Pagamenti"},
                         *[entity(f"file:{path}", "file", path=path) for path in ("web/app.ts", "pay/a.py", "pay/b.py")],
                         entity(submit, "symbol"), entity(charge, "symbol"), entity(record, "symbol"),
                         entity("store:ledger", "store")],
            "relations": [{"ref": "calls:file:web/app.ts->file:pay/a.py", "kind": "calls", "source": "file:web/app.ts",
                           "target": "file:pay/a.py", "status": "confirmed", "counts": {"calls": 1},
                           "evidence": [{"path": "web/app.ts", "line": 3}]},
                          *([{"ref": "calls:file:pay/a.py->file:pay/b.py", "kind": "calls", "source": "file:pay/a.py",
                              "target": "file:pay/b.py", "status": "confirmed", "counts": {"calls": 1},
                              "evidence": [{"path": "pay/a.py", "line": 2}]}] if linked else [])],
            "memberships": [{"member": "file:web/app.ts", "group": "build:web", "view": "physical"},
                            {"member": "file:pay/a.py", "group": "build:pay", "view": "physical"},
                            {"member": "file:pay/b.py", "group": "build:pay", "view": "physical"}],
            "gaps": [], "meta": {}, "technologies": [], "flows": flows}


def test_a_flow_through_a_closed_group_shows_its_two_dependencies_and_the_path_left_to_prove():
    envelope = payments(linked=False)
    arrow, = app_view.view(envelope)["edges"]
    assert (arrow["id"], arrow["relations"]) == ("build:web->build:pay", ["calls:file:web/app.ts->file:pay/a.py"])
    found = app_view.flow(envelope, "flow:submit")
    step, = found["steps"]
    assert (step["n"], step["parent"], step["source"], step["target"]) == (1, None, "build:web", "build:pay")
    assert step["relation"]["target"] == "symbol:pay/a.py::charge" and step["proof"] == [{"path": "web/app.ts", "line": 3}]
    assert "condition" not in step and "profile" not in step  # no source gives them
    web = {"id": "build:web", "name": "web", "entries": [], "exits": [{"step": 1, "end": "symbol:web/app.ts::submit"}]}
    assert found["groups"] == [{"id": "build:pay", "name": "Pagamenti",
                                "entries": [{"step": 1, "end": "symbol:pay/a.py::charge"}], "exits": []}, web]
    # «Pagamenti» closed: in from the frontend, out to the ledger, and nothing inside joins A to B
    path, = found["to_prove"]
    assert (path["group"], path["from"], path["to"], path["enters"], path["leaves"]) == (
        "build:pay", "build:web", "store:ledger", ["symbol:pay/a.py::charge"], ["symbol:pay/b.py::record"])
    # open, each step shows its files, and no closed group is left to cross
    opened = app_view.flow(envelope, "flow:submit", ("build:pay",))
    assert [(item["source"], item["target"]) for item in opened["steps"]] == [("build:web", "file:pay/a.py")]
    assert opened["to_prove"] == []
    with pytest.raises(ValueError, match="flow:nothing"):
        app_view.flow(envelope, "flow:nothing")


@pytest.mark.parametrize("barrier", [{"conflict": True}, {"confidence": "uncertain"}, {"handler_confidence": "uncertain"}])
def test_an_uncertain_internal_step_cannot_prove_a_crossing_or_become_a_parent(barrier):
    envelope = payments(linked=True)
    envelope["flows"][0]["steps"][1].update(barrier)
    detail = app_view.flow(envelope, "flow:submit")
    assert not detail["complete"]
    assert detail["steps"][2]["parent"] is None
    assert detail["to_prove"][0]["group"] == "build:pay"
    assert detail["evidence_summary"]["uncertain_steps"] == 1


def test_with_the_arc_inside_the_group_the_flow_through_it_is_proved_step_by_step():
    found = app_view.flow(payments(linked=True), "flow:submit")
    assert [(item["n"], item["parent"], item["source"], item["target"]) for item in found["steps"]] == [
        (1, None, "build:web", "build:pay"), (2, 1, "build:pay", "build:pay"), (3, 2, "build:pay", "store:ledger")]
    assert found["groups"] == [{"id": "build:pay", "name": "Pagamenti",
                                "entries": [{"step": 1, "end": "symbol:pay/a.py::charge"}],
                                "exits": [{"step": 3, "end": "symbol:pay/b.py::record"}]},
                               {"id": "build:web", "name": "web", "entries": [],
                                "exits": [{"step": 1, "end": "symbol:web/app.ts::submit"}]}]
    assert found["to_prove"] == []
    opened = app_view.view(payments(linked=True), ("build:pay",))
    inside, = [edge for edge in opened["edges"] if edge["source"] == "file:pay/a.py"]
    assert inside["relations"] == ["calls:file:pay/a.py->file:pay/b.py"]


def test_flow_steps_resolve_exact_view_edge_ids_including_parallel_edges_cycles_and_reasons():
    envelope = payments(linked=True)
    # Closed: step 1 maps to build:web->build:pay, step 2 is internal, step 3 ends outside the code view.
    closed = app_view.flow(envelope, "flow:submit")
    assert [(s["n"], s["edge"], s.get("edge_reason")) for s in closed["steps"]] == [
        (1, "build:web->build:pay", None),
        (2, None, "interno al gruppo chiuso"),
        (3, None, "estremo fuori dalla vista"),
    ]
    # Opened: step 1 and step 2 both resolve to their exact visible file-level arrows.
    opened_view = app_view.view(envelope, ("build:pay",))
    opened_flow = app_view.flow(envelope, "flow:submit", ("build:pay",))
    edge_ids = {edge["id"] for edge in opened_view["edges"]}
    assert opened_flow["steps"][0]["edge"] == "build:web->file:pay/a.py"
    assert opened_flow["steps"][1]["edge"] == "file:pay/a.py->file:pay/b.py"
    assert {opened_flow["steps"][0]["edge"], opened_flow["steps"][1]["edge"]} <= edge_ids

    # Two parallel edges between the same ends (confirmed vs observed) plus a cycle revisiting the first edge.
    parallel = payments(linked=False)
    parallel["relations"].append({
        "ref": "calls:file:web/app.ts->file:pay/a.py observed", "kind": "calls",
        "source": "file:web/app.ts", "target": "file:pay/a.py", "status": "observed",
        "counts": {"calls": 1}, "evidence": [{"path": "web/app.ts", "line": 9}],
    })
    parallel["flows"][0]["steps"] = [
        {"source": "symbol:web/app.ts::submit", "target": "symbol:pay/a.py::charge",
         "type": "chiama", "origin": "statico", "site": "web/app.ts:3"},
        {"source": "symbol:web/app.ts::submit", "target": "symbol:pay/a.py::charge",
         "type": "chiama", "origin": "osservato", "confidence": "observed", "site": "web/app.ts:9"},
        {"source": "symbol:web/app.ts::submit", "target": "symbol:pay/a.py::charge",
         "type": "chiama", "origin": "statico", "site": "web/app.ts:3"},
        {"source": "symbol:web/app.ts::submit", "target": "symbol:pay/a.py::charge",
         "type": "chiama", "origin": "statico", "site": "web/app.ts:99"},
    ]
    pview = app_view.view(parallel)
    assert sorted(edge["id"] for edge in pview["edges"]) == ["build:web->build:pay", "build:web->build:pay observed"]
    pflow = app_view.flow(parallel, "flow:submit")
    assert [(s["n"], s["edge"], s.get("edge_reason")) for s in pflow["steps"]] == [
        (1, "build:web->build:pay", None),
        (2, "build:web->build:pay observed", None),
        (3, "build:web->build:pay", None),
        (4, None, "nessuna freccia nella vista con la prova del passo"),
    ]


def natured() -> dict:
    """Two modules, a gateway that calls one, the service it uses, and «Tecnologie» holding what the other uses."""
    def entity(ref, kind, **fields):
        return {"ref": ref, "type": kind, "name": ref.split(":", 1)[1], **fields}

    def relation(kind, source, target, line):
        return {"ref": f"{kind}:{source}->{target}", "kind": kind, "source": source, "target": target,
                "status": "confirmed", "counts": {kind: 1}, "evidence": [{"path": "api/main.py", "line": line}]}

    return {"entities": [entity("build:api", "build"), entity("build:web", "build"),
                         *[entity(f"file:{path}", "file", path=path) for path in ("api/main.py", "web/app.ts")],
                         entity("external:gateway", "external", location="external", node_type="gateway"),
                         entity("external:stripe", "external", location="external", node_type="servizio o API"),
                         entity("technology:react", "technology", location="external"),
                         {**entity("group:technologies", "group"), "name": "Tecnologie"}],
            "relations": [relation("calls", "external:gateway", "build:api", 1),
                          relation("uses", "file:api/main.py", "external:stripe", 2),
                          relation("imports", "file:web/app.ts", "file:api/main.py", 3),
                          relation("uses", "build:web", "technology:react", 4)],
            "memberships": [{"member": "file:api/main.py", "group": "build:api", "view": "physical"},
                            {"member": "file:web/app.ts", "group": "build:web", "view": "physical"},
                            {"member": "technology:react", "group": "group:technologies", "view": "logical"}],
            "gaps": [], "meta": {}, "technologies": []}


@pytest.mark.parametrize("condition", ["second", None, "first"])
def test_grouped_and_projected_arrows_are_independent_of_relation_order(condition):
    envelope = natured()
    gateway, stripe = envelope["relations"][:2]
    gateway.update(profile="prod", condition="first")
    file_call = {**gateway, "ref": "also-gateway", "target": "file:api/main.py", "status": "inferred",
                 "condition": condition, "evidence": [{"path": "api/main.py", "line": 10}]}
    envelope["relations"] = [gateway, file_call, stripe]

    def views():
        return (app_view.view(envelope)["edges"],
                app_view.view(envelope, natures=["logico"], mode="hide")["edges"])

    grouped, projected = views()
    envelope["relations"].reverse()
    assert views() == (grouped, projected)
    arrow = next(edge for edge in grouped if edge["source"] == gateway["source"])
    [via] = projected
    assert arrow["id"] == "external:gateway->build:api @prod"
    assert arrow["counts"] == {"calls": 2}
    assert set(arrow["relations"]) == {gateway["ref"], file_call["ref"]}
    assert set(via["relations"]) == {gateway["ref"], file_call["ref"], stripe["ref"]}
    assert via["steps"][0] == arrow
    for edge in (arrow, via):
        assert edge["status"] == "inferred" and edge["profile"] == "prod"
        if condition == "first":
            assert edge["condition"] == "first"
        else:
            assert "condition" not in edge
    assert gateway["status"] == "confirmed" and gateway["condition"] == "first"


def test_grouped_arrows_keep_stable_sites_and_all_references_beyond_display_limit():
    first = natured()["relations"][0]
    relations = [{**first, "ref": f"call:{i:02}", "evidence": [{"path": "api/main.py", "line": i}]}
                 for i in range(1, app_view.EVIDENCE + 2)]
    relations[-1]["status"] = "inferred"
    nodes = {first["source"], first["target"]}
    [edge] = app_view._edges(relations, nodes, {})
    assert app_view._edges(relations[::-1], nodes, {}) == [edge]
    assert len(edge["evidence"]) == app_view.EVIDENCE
    assert len(edge["relations"]) == edge["counts"]["calls"] == len(relations)
    assert edge["status"] == "inferred"


def test_grouped_symbol_calls_with_a_shared_ref_keep_sites_in_order():
    first = natured()["relations"][0]
    calls = [{**first, "evidence": [{"path": "api/main.py", "line": line}]} for line in (22, 3, 10)]
    nodes = {first["source"], first["target"]}
    [edge] = app_view._edges(calls, nodes, {})
    assert edge["relations"] == [first["ref"]]
    assert edge["counts"] == {"calls": 3}
    assert [site["line"] for site in edge["evidence"]] == [3, 10, 22]


def test_grouped_grade_preserves_flow_edge_and_original_relations_when_opened():
    envelope = payments(linked=False)
    [call] = envelope["relations"]
    envelope["relations"].append({**call, "ref": "other", "target": "file:pay/b.py", "status": "inferred",
                                  "evidence": [{"path": "web/app.ts", "line": 9}]})
    [grouped] = app_view.view(envelope)["edges"]
    [step] = app_view.flow(envelope, "flow:submit")["steps"]
    assert grouped["status"] == "inferred"
    assert step["edge"] == grouped["id"] == "build:web->build:pay"
    opened = app_view.view(envelope, ("build:pay",))
    assert {e["target"]: e["status"] for e in opened["edges"]} == {
        "file:pay/a.py": "confirmed", "file:pay/b.py": "inferred"}


def test_hide_keeps_each_profile_separate_and_common_steps_available():
    envelope = natured()
    first, last = envelope["relations"][:2]
    first.update(profile="dev", condition="dev only")
    last.update(profile="prod", condition="prod only")

    def paths(profile=None):
        return app_view.view(envelope, natures=["logico"], mode="hide", profile=profile)["edges"]

    assert paths() == paths("dev") == paths("prod") == []
    last.pop("profile")
    last.pop("condition")
    envelope["relations"].append({**first, "ref": "production-edge", "profile": "prod", "condition": "prod only"})
    assert {e["profile"] for e in paths()} == {"dev", "prod"}
    assert len({e["id"] for e in paths()}) == 2
    for p in ("dev", "prod"):
        [edge] = paths(p)
        assert edge["profile"] == p and edge["condition"] == f"{p} only"
        assert [part.get("profile") for part in edge["steps"]] == [p, None]


@pytest.mark.parametrize("position", [0, 1])
def test_conflict_and_weakest_grade_are_independent_when_hiding(position):
    envelope = natured()
    envelope["relations"][position].update(status="observed", conflict=True)
    envelope["relations"][1 - position]["status"] = "uncertain"
    [edge] = app_view.view(envelope, natures=["logico"], mode="hide")["edges"]
    assert edge["status"] == "uncertain" and edge["conflict"]


def test_opening_closing_and_filtering_in_any_order_give_the_same_view():
    envelope = natured()
    for mode in app_view.MODES:
        first = app_view.view(envelope, ("build:api", "group:technologies"), natures=["fisico", "codice"], mode=mode)
        second = app_view.view(envelope, ("group:technologies", "build:api", "build:api"), natures=["codice", "fisico"],
                               mode=mode)
        assert first == second and first["natures"] == ["codice", "fisico"]
        # closing a group is the view without it, whatever was opened or filtered before
        assert app_view.view(envelope, ("build:api",), natures=["codice"], mode=mode) == app_view.view(
            envelope, ("build:api",), natures=["codice"], mode=mode)
    with pytest.raises(ValueError, match="mode"):
        app_view.view(envelope, mode="fade")


def test_hiding_keeps_the_nodes_of_the_natures_and_an_arrow_through_a_hidden_one_keeps_its_steps():
    envelope = natured()
    found = app_view.view(envelope, natures=["logico"], mode="hide")
    assert [node["id"] for node in found["nodes"]] == ["external:gateway", "external:stripe"]
    arrow, = found["edges"]
    assert (arrow["id"], arrow["source"], arrow["target"], arrow["status"], arrow["through"]) == (
        "external:gateway->external:stripe via", "external:gateway", "external:stripe", "confirmed", ["build:api"])
    assert [step["id"] for step in arrow["steps"]] == ["external:gateway->build:api", "build:api->external:stripe"]
    assert arrow["relations"] == ["calls:external:gateway->build:api", "uses:file:api/main.py->external:stripe"]
    assert [site["line"] for site in arrow["evidence"]] == [1, 2] and arrow["counts"] == {"calls": 1, "uses": 1}
    # the filter never opens a group, and an open one shows only the children it admits
    opened = app_view.view(envelope, ("build:api",), natures=["logico"], mode="hide")
    assert [group["id"] for group in opened["open"]] == ["build:api"]
    assert [node["id"] for node in opened["nodes"]] == ["external:gateway", "external:stripe"]
    code = app_view.view(envelope, ("build:api",), natures=["codice"], mode="hide")
    assert {node["id"] for node in code["nodes"]} == {"build:web", "file:api/main.py", "group:technologies"}
    assert app_view.view(envelope, natures=["persone", "logico"], mode="hide")["absent"] == ["persone"]


def test_highlighting_dims_the_others_and_lights_a_closed_group_with_how_many_it_holds():
    envelope = natured()
    whole = app_view.view(envelope)
    found = app_view.view(envelope, natures=["logico"])
    assert [node["id"] for node in found["nodes"]] == [node["id"] for node in whole["nodes"]]
    assert found["edges"] == whole["edges"] and found["absent"] == []
    assert {node["id"] for node in found["nodes"] if node.get("dim")} == {"build:api", "build:web", "group:technologies"}
    code = {node["id"]: node for node in app_view.view(envelope, natures=["codice"])["nodes"]}
    assert {ref: node.get("lit") for ref, node in code.items() if node.get("lit")} == {
        "build:api": 1, "build:web": 1, "group:technologies": 1}
    assert {ref for ref, node in code.items() if node.get("dim")} == {"external:gateway", "external:stripe"}


def test_the_view_gives_each_node_and_open_group_its_natures_and_each_edge_the_families_it_counts():
    envelope = natured()
    envelope["relations"].append({"ref": "triggers:build:web->external:gateway", "kind": "triggers",
                                  "source": "build:web", "target": "external:gateway", "status": "confirmed",
                                  "evidence": []})
    found = app_view.view(envelope, ("build:api", "group:technologies"))
    assert {node["id"]: node["natures"] for node in found["nodes"]} == {
        "build:web": ["codice"], "file:api/main.py": ["codice"], "technology:react": ["codice"],
        "external:gateway": ["logico", "fisico"], "external:stripe": ["logico", "fisico"]}
    assert {group["id"]: group["natures"] for group in found["open"]} == {
        "build:api": ["codice"], "group:technologies": ["codice"]}
    # a kind the table does not know adds no family
    assert {edge["id"]: edge["families"] for edge in found["edges"]} == {
        "external:gateway->build:api": ["Flusso"], "file:api/main.py->external:stripe": ["Comunicazione"],
        "build:web->file:api/main.py": ["Dipendenza"], "build:web->technology:react": ["Comunicazione"],
        "build:web->external:gateway": []}
    # an arrow through hidden nodes has the families of every kind it counts, in the order of EDGE_FAMILIES
    arrow, = app_view.view(natured(), natures=["logico"], mode="hide")["edges"]
    assert arrow["counts"] == {"calls": 1, "uses": 1} and arrow["families"] == ["Comunicazione", "Flusso"]


def test_a_large_group_opens_in_blocks_with_a_node_for_the_others_and_loses_no_child():
    paths = [f"big/f{index:03}.py" for index in range(700)]
    envelope = {"entities": [{"ref": "build:big", "type": "build", "name": "big"},
                             {"ref": "build:small", "type": "build", "name": "small"},
                             *({"ref": f"file:{path}", "type": "file", "name": path.split("/")[-1], "path": path}
                               for path in [*paths, "small/s.py"])],
                "relations": [{"ref": "imports:file:small/s.py->file:big/f650.py", "kind": "imports",
                               "source": "file:small/s.py", "target": "file:big/f650.py", "status": "confirmed",
                               "evidence": []}],
                "memberships": [*({"member": f"file:{path}", "group": "build:big", "view": "physical"} for path in paths),
                                {"member": "file:small/s.py", "group": "build:small", "view": "physical"}],
                "gaps": [], "meta": {}, "technologies": []}
    blocks = ("build:big", "more:build:big#1", "more:build:big#2")
    for opened, count, left, target in ((1, 300, 400, "more:build:big#1"), (2, 600, 100, "more:build:big#2"),
                                        (3, 700, 0, "file:big/f650.py")):
        found = app_view.view(envelope, blocks[:opened])
        shown = [node for node in found["nodes"] if node["kind"] == "file"]
        assert [node["name"] for node in shown] == [path.split("/")[-1] for path in paths[:count]]
        assert {node["group"] for node in shown} == {"build:big"} and [item["id"] for item in found["open"]] == ["build:big"]
        more = [node for node in found["nodes"] if node["kind"] == "more"]
        assert [(node["name"], len(node["files"])) for node in more] == ([(f"altri {left}", left)] if left else [])
        assert len(shown) + sum(len(node["files"]) for node in more) == 700
        assert [edge["target"] for edge in found["edges"]] == [target]
    # the filter and the blocks together: the node for the others holds files of the code, and no physical node
    lit = {node["id"]: node for node in app_view.view(envelope, ("build:big",), natures=["codice"])["nodes"]}
    assert lit["more:build:big#1"]["lit"] == 400 and "dim" not in lit["more:build:big#1"]
    hidden = app_view.view(envelope, ("build:big",), natures=["fisico"], mode="hide")
    assert (hidden["nodes"], hidden["absent"]) == ([], ["fisico"])
    with pytest.raises(ValueError, match="more:build:big#2"):
        app_view.view(envelope, ("build:big", "more:build:big#2"))


# ---------------------------------------------------------------------------------------------------------------
# The project file: the graph recorded at each analysis, a choice made by hand on the graph, the history, copies


def recording(levels, tmp_path):
    """An app on the run of `levels` whose checkout is the commit of a repository o/n, with no project file yet."""
    app = leveled(levels, tmp_path)
    root = Path(levels.project_root)
    app.context.update(project=str(app.work / "repositories" / "o" / "n" / repository.PROJECT),
                       commit=git(root, "rev-parse", "HEAD"), committed_at=git(root, "show", "-s", "--format=%cI", "HEAD"),
                       repository={"host": "github.com", "owner": "o", "name": "n", "url": "https://github.com/o/n"})
    return app


def test_each_analysis_keeps_its_own_pipeline_in_the_project_even_on_the_same_snapshot(levels, tmp_path):
    from daodan.core import pipeline, snapshot_store
    from daodan.core.pipeline import events
    app = recording(levels, tmp_path)
    run = levels.root / "runs" / "levels"
    manifest = snapshot_store.resolve_run_snapshot(run, json.loads((run / "state.json").read_text(encoding="utf-8")))
    bus = events.Bus(manifest.with_name(events.JOURNAL))
    step = "run_and_observe"
    bus.emit("step.started", step, step=step, requested=False)
    bus.emit("step.skipped", step, step=step, requested=False, cause="off")
    app._record(app.context)
    assert app.recorded["state"] == "done", app.recorded
    bus.emit("step.skipped", "unchanged", step="link_calls", reason="inputs unchanged")
    bus.emit("step.started", step, step=step, requested=True)
    bus.emit("analyzer.unavailable", "blocked", step=step, analyzer="test-runner", level="warning",
             cause="container unavailable", remedy="start Docker", env_values={"secret": "local-only"})
    bus.emit("step.finished", step, step=step, requested=True, outcome="none")
    app._record(app.context)
    assert app.recorded["state"] == "done", app.recorded
    with closing(project_file.open_project(Path(app.context["project"]))) as db:
        before, after = project_file.history(db)
        assert project_rows.to_envelope(db)["meta"]["pipeline"] == after["pipeline"]
    first, second = before["pipeline"]["steps"], after["pipeline"]["steps"]
    assert [s["id"] for s in first] == [s["id"] for s in second] == list(pipeline.IDS)
    assert first[6]["requested"] is False and first[6]["state"] == "skipped" and "outcome" not in first[6]
    assert second[pipeline.IDS.index("link_calls")]["reused"]
    assert second[6]["requested"] is True and second[6]["outcome"] == "none"
    assert second[6]["problems"][0]["remedy"] == "start Docker"
    assert "local-only" not in json.dumps(after) and "problems" not in first[6]
    assert first[0]["outcome"] == "total" and first[1]["actions"][0]["outcome"] == "total"


def test_the_graph_is_recorded_at_each_analysis_and_a_choice_made_by_hand_shows_in_the_graph_and_the_history(
        levels, tmp_path):
    import tomllib
    app = recording(levels, tmp_path)
    app.context["initiated_by"] = "operator#local"
    app._record(app.context)
    assert app.recorded == {"state": "done", "rev": 1, "cause": None}
    path, root = Path(app.context["project"]), Path(levels.project_root)
    with closing(project_file.open_project(path)) as db:
        assert project_file.head(db) == 1 and db.execute("SELECT name FROM project").fetchone() == ("o/n",)
        version, config = db.execute("SELECT daodan_version, config_json FROM analyses").fetchone()
        source = project_file.source_of(db)
    pyproject = tomllib.loads((HERE.parent / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    assert version == pyproject and json.loads(config)["run_id"] == "levels"
    assert json.loads(config)["via"] == "app" and json.loads(config)["initiated_by"] == "operator#local"
    # the sources: the commit whole with its date, and the perimeter's digest of the bytes the inventory read
    assert (source["repository_uri"], source["git_commit"], source["git_committed_at"]) == \
        ("https://github.com/o/n", app.context["commit"], app.context["committed_at"])
    from daodan.core import snapshot_store
    run_dir = levels.root / "runs" / "levels"
    manifest = snapshot_store.resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))
    hashes = project_rows.inventory(manifest)
    assert hashes and all(hashlib.sha256((root / item).read_bytes()).hexdigest() == digest for item, digest in hashes.items())
    assert source["tree_sha256"] == project_rows.tree_sha256(hashes)
    assert json.loads(source["inventory_policy"])["policy"] == "daodan/inventory@1"
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        group = group_of(request(port, "/api/app/graph")[1], "server/app.py")
        assert request(port, "/api/app/project/edit", {"ref": group, "field": "name", "value": 3})[0] == 400
        assert request(port, "/api/app/project/edit", {"ref": group, "field": "name", "value": "Il server"}) == \
            (200, {"rev": 2})
        shown = next(node for node in request(port, "/api/app/graph")[1]["nodes"] if node["id"] == group)
        assert shown["name"] == "Il server" and shown["manual"] is True and "conflict" not in shown
        told = request(port, "/api/app/project/history")[1]
        assert told["head"] == 2 and [item["kind"] for item in told["revisions"]] == ["analysis", "manual"]
        assert "pipeline" in told["revisions"][0] and "pipeline" not in told["revisions"][1]
        (made,) = told["revisions"][1]["edits"]
        person = egress.person()  # one label signs a manual edit, a command and a network answer
        assert person and told["revisions"][1]["author"] == person
        assert (made["key"], made["field_path"], made["base_rev"], made["value"]) == \
            (group, "/name", 1, {"present": True, "value": "Il server"})
        # the person confirms the name: the field's history tells who wrote it and who confirmed it, apart
        assert request(port, "/api/app/project/confirm", {"ref": group, "field": "kind"})[0] == 400
        assert request(port, "/api/app/project/confirm", {"ref": group, "field": "name"}) == (200, {"rev": 3})
        assert request(port, "/api/app/project/confirm", {"ref": group, "field": "name"})[0] == 400  # already theirs
        assert request(port, "/api/app/project/field?" + urlencode({"ref": group, "field": "kind"}))[0] == 400
        told = request(port, "/api/app/project/field?" + urlencode({"ref": group, "field": "name"}))[1]
        assert told["head"] == 3 and [(item["rev"], item.get("action"), item["value"]["value"], item["producer"]["origin"],
                                       item.get("confirmed_by")) for item in told["history"]] == [
            (1, None, told["history"][0]["value"]["value"], told["history"][0]["producer"]["origin"], None),
            (2, "set", "Il server", "manual", None), (3, "confirm", "Il server", "manual", person)]
        assert told["history"][0]["producer"]["origin"] != "manual" and told["history"][2]["producer"]["author"] == person
        # any field but a reference or the identity has a history; the node's own history tells the analysis's revision too
        assert request(port, "/api/app/project/field?" + urlencode({"ref": group, "field": "/status"}))[0] == 200
        assert request(port, "/api/app/project/field?" + urlencode({"ref": group, "field": "/attributes/identity"}))[0] == 400
        told = request(port, "/api/app/project/object?" + urlencode({"ref": group}))[1]
        assert "/status" in told["fields"] and "/attributes/identity" not in told["fields"]
        assert request(port, "/api/app/project/edit", {"ref": group, "field": "/status", "value": "dedotto"})[0] == 400
        assert [(item["rev"], item["change"], item["fields"], item["edits"]) for item in told["history"]] == [
            (1, "added", [], []), (2, "changed", ["name"], [{"field_path": "/name", "action": "set"}]),
            (3, None, [], [{"field_path": "/name", "action": "confirm"}])]
        # a second analysis of the same commit adds a revision and keeps the name chosen by hand
        app._record(app.context)
        assert app.recorded == {"state": "done", "rev": 4, "cause": None}
        assert next(node for node in request(port, "/api/app/graph")[1]["nodes"] if node["id"] == group)["name"] == "Il server"
        assert request(port, "/api/app/project/conflicts")[1] == {"head": 4, "conflicts": [], "proposals": []}
        # a copy where the person chooses is a project file Daodan recognises
        saved = tmp_path / "elsewhere" / "copia.daodan"
        assert request(port, "/api/app/project/save", {"path": str(saved)})[0] == 200
        with closing(project_file.open_project(saved, write=True)) as db:
            assert project_file.head(db) == 4
            project_file.edit(db, object_id=project_file.find(db, group), field_path="/name", value="Il backend",
                              author="bob", base_rev=4)
        # A received file opens as a separate document with its own history.
        original = Path(app.context["project"])
        before = original.read_bytes()
        status, received = request(port, "/api/app/project/open", {"path": str(saved)})
        assert status == 200 and received["state"]["run"] is None
        assert Path(received["project"]) != original
        assert original.read_bytes() == before
        assert [item["author"] for item in request(port, "/api/app/project/history")[1]["revisions"]][-1] == "bob"
        assert next(node for node in request(port, "/api/app/graph")[1]["nodes"] if node["id"] == group)["name"] == "Il backend"
        status_field = {"ref": group, "field": "/status"}
        assert request(port, "/api/app/project/confirm", {**status_field, "base_rev": 4})[0] == 400
        assert request(port, "/api/app/project/confirm", {**status_field, "base_rev": 5}) == (200, {"rev": 6})
        details = request(port, "/api/app/project/field?" + urlencode(status_field))[1]
        assert details["history"][-1]["confirmed_by"] == person
        assert request(port, "/api/app/project/release", {**status_field, "base_rev": 6}) == (200, {"rev": 7})
        assert request(port, "/api/app/project/open", {"path": str(tmp_path / "none.daodan")})[0] == 400
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def test_the_cards_of_the_project_file_are_listed_with_who_wrote_them_and_a_field_of_one_is_confirmed(
        levels, tmp_path, monkeypatch):
    """`/api/app/project/records` lists the Meta-Code cards of the head; a card's field has its history and is
    confirmed by its key and pointer, as a node's name is, and the revision names the card."""
    from daodan.core import card_store, snapshot_store
    # Other tests write cards on the same module-scoped snapshot.
    monkeypatch.setattr(card_store, "default_cards_path", lambda manifest: tmp_path / "cards.sqlite")
    app = recording(levels, tmp_path)
    run_dir = levels.root / "runs" / "levels"
    manifest = snapshot_store.resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))
    with snapshot_store.open_snapshot(manifest) as store:
        root = store["root"]
    card_store.write_cards(card_store.default_cards_path(manifest), root, [{
        "symbol_id": "s1", "file": "server/app.py", "symbol": "run", "kind": "function", "body_hash": "b",
        "interface_hash": "i", "effects_hash": "e", "callee_digest": "c",
        "payload": {"purpose": "Runs the job", "side_effects": ["writes the ledger"]}}])
    app._record(app.context)
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        assert request(port, "/api/app/project/records?kind=nope")[0] == 400
        listed = request(port, "/api/app/project/records")[1]
        (card,) = listed["records"]
        assert (listed["head"], card["key"], card["payload"]["purpose"], card["fields"]) == (1, "card:s1", "Runs the job", {})
        assert card["sources"]["payload"] == {"origin": "model", "producer": "meta_code"}
        for field in ("/payload", "/payload/a/b", "/attributes/description"):
            assert request(port, "/api/app/project/confirm", {"ref": "card:s1", "field": field})[0] == 400
        assert request(port, "/api/app/project/confirm", {"ref": "card:s1", "field": "/payload/purpose", "base_rev": 1}) == \
            (200, {"rev": 2})
        person = egress.person()
        told = request(port, "/api/app/project/field?" + urlencode({"ref": "card:s1", "field": "/payload/purpose"}))[1]
        assert [(item["rev"], item.get("action"), item["producer"].get("producer"), item.get("confirmed_by"))
                for item in told["history"]] == [(1, None, "meta_code", None), (2, "confirm", "meta_code", person)]
        (card,) = request(port, "/api/app/project/records?kind=card")[1]["records"]
        assert card["fields"] == {"/payload/purpose": {"origin": "model", "producer": "meta_code", "confirmed_by": person}}
        (edit,) = request(port, "/api/app/project/history")[1]["revisions"][-1]["edits"]
        assert (edit["key"], edit["field_path"], edit["action"]) == ("card:s1", "/payload/purpose", "confirm")
        # the person writes a field by hand, as its store would take it; the key, a node's field or a wrong shape is refused
        for field, value in (("/payload/symbol", "other"), ("/payload/side_effects", "not a list"), ("name", "x"),
                             ("/payload/purpose", "x" * 2001)):
            assert request(port, "/api/app/project/edit", {"ref": "card:s1", "field": field, "value": value})[0] == 400
        assert request(port, "/api/app/project/edit", {"ref": "card:s1", "field": "/payload/side_effects",
                                                       "value": ["writes the ledger", "sends a mail"],
                                                       "summary": "Include notifications"}) == (200, {"rev": 3})
        assert request(port, "/api/app/project/history")[1]["revisions"][-1]["summary"] == "Include notifications"
        (card,) = request(port, "/api/app/project/records")[1]["records"]
        assert card["payload"]["side_effects"] == ["writes the ledger", "sends a mail"]
        assert card["fields"]["/payload/side_effects"] == {"origin": "manual", "author": person}
        assert request(port, "/api/app/project/release", {"ref": "card:s1", "field": "/payload/side_effects"}) == (200, {"rev": 4})
        listed = request(port, "/api/app/project/records")[1]
        assert listed["records"][0]["payload"]["side_effects"] == ["writes the ledger"]
        assert "purpose" in listed["editable"] and "symbol" not in listed["editable"] and listed["choices"] == {}
        assert request(port, "/api/app/project/records?kind=map_flow")[1]["choices"]["types"][0] == "funzionale"
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def test_the_network_answers_of_a_received_file_wait_until_the_person_confirms_them(levels, tmp_path):
    """`/api/app/project/network` lists the answers of the project file that are someone else's (`egress` applies none
    of them) and confirms some: those become the person's, the others go and ask again."""
    from daodan.core import egress
    app = recording(levels, tmp_path)
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        assert request(port, "/api/app/project/network") == (200, {"answers": []})  # no file yet
        app._record(app.context)
        path = Path(app.context["project"])
        with closing(project_file.open_project(path, write=True)) as db:
            project_file.keep_answer(db, "a.example.com", "always", f"not-{egress.person()}")
            project_file.keep_answer(db, "b.example.com", "block", f"not-{egress.person()}")
            mine = project_file.fingerprint("network", project_file.keep_answer(db, "c.example.com", "always", egress.person()))
        egress.approve(path, "network", [mine], [mine])  # the one the person approved on this computer
        status, told = request(port, "/api/app/project/network")
        assert status == 200 and [(row["host"], row["answer"], row["author"]) for row in told["answers"]] == [
            ("a.example.com", "always", f"not-{egress.person()}"), ("b.example.com", "block", f"not-{egress.person()}")]
        assert all(row["answered_at"].endswith("+00:00") for row in told["answers"])
        assert request(port, "/api/app/project/network", {"hosts": ["a.example.com"]}, token=None)[0] == 403
        assert request(port, "/api/app/project/network", {"hosts": "a.example.com"})[0] == 400
        assert request(port, "/api/app/project/network", {"hosts": ["c.example.com"]})[0] == 400  # already the person's
        assert request(port, "/api/app/project/network", {"hosts": ["a.example.com"]}) == (200, {"answers": []})
        with closing(project_file.open_project(path)) as db:
            own, others = egress.answers_of(db)
        assert others == [] and [(row["host"], row["answer"]) for row in own] == [
            ("a.example.com", "always"), ("c.example.com", "always")]
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def _upload(port: int, path: str, data: bytes, token: str | None = "t", origin: str | None = None) -> tuple[int, dict]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    headers = {"Content-Type": "application/octet-stream", "Origin": origin or f"http://127.0.0.1:{port}"}
    if token is not None:
        headers["X-Daodan-Token"] = token
    connection.request("POST", path, body=data, headers=headers)
    response = connection.getresponse()
    body = json.loads(response.read().decode("utf-8"))
    connection.close()
    return response.status, body


def _sample_project_file(path: Path, *, repo_uri: str | None = "https://github.com/demo/shop") -> Path:
    rows = project_rows.assign([
        {"key": "module:api", "kind": "node", "provenance": "analysis", "evidence": [{"kind": "source", "locator": "api/pyproject.toml"}],
         "fields": {"parent_id": None, "name": "api", "species": "modulo", "position": "interno",
                    "status": "confermato", "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "module:api"}, "description": "API server",
                                   "technologies": ["flask", "zod"], "libraries": ["tiny-helper"]}}},
        {"key": "module:web", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": None, "name": "web", "species": "modulo", "position": "interno",
                    "status": "confermato", "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "module:web"}}}},
        {"key": "node:Home", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": None, "name": "Home", "species": "schermata", "position": "interno",
                    "status": "confermato", "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "node:Home"}}}},
        {"key": "node:Customer", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": None, "name": "Customer", "species": "attore", "position": "esterno",
                    "status": "confermato", "abstraction": "astratto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "node:Customer"}}}},
        {"key": "directory:api", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": None, "name": "api", "species": "cartella", "position": "interno",
                    "status": "confermato", "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "directory:api"}}}},
        {"key": "file:api/main.py", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": "directory:api", "name": "main.py", "species": "file", "position": "interno",
                    "status": "confermato", "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "file:api/main.py", "path": "api/main.py"}}}},
        {"key": "external:postgres", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": None, "name": "PostgreSQL", "species": "database", "position": "esterno",
                    "status": "confermato", "abstraction": "concreto", "catalog_id": "postgres",
                    "attributes": {"identity": {"producer": "test", "key": "external:postgres"}}}},
        {"key": "member:directory:api->module:api", "kind": "edge", "provenance": "analysis", "evidence": [],
         "fields": {"source_id": "directory:api", "target_id": "module:api", "kind": "member",
                    "grade": "confirmed", "profile": None,
                    "attributes": {"identity": {"producer": "test", "key": "member:directory:api->module:api"}}}},
        {"key": "edge:calls:module:web->module:api", "kind": "edge", "provenance": "analysis", "evidence": [],
         "fields": {"source_id": "module:web", "target_id": "module:api", "kind": "calls",
                    "grade": "confirmed", "profile": None,
                    "attributes": {"identity": {"producer": "test", "key": "edge:calls:module:web->module:api"}}}},
        {"key": "edge:uses:module:api->external:postgres", "kind": "edge", "provenance": "analysis", "evidence": [],
         "fields": {"source_id": "module:api", "target_id": "external:postgres", "kind": "uses",
                    "grade": "confirmed", "profile": None,
                    "attributes": {"identity": {"producer": "test", "key": "edge:uses:module:api->external:postgres"}}}},
        {"key": "flow:checkout", "kind": "flow", "provenance": "analysis", "evidence": [],
         "fields": {"name": "Checkout", "feature_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "flow:checkout"}}}},
        {"key": "flow:checkout#variant", "kind": "variant", "provenance": "analysis", "evidence": [],
         "fields": {"flow_id": "flow:checkout", "name": "predefinita", "profile": None, "condition": None},
         "endpoints": [{"role": "entry", "node_id": "module:web"}]},
        {"key": "flow:checkout#step:0", "kind": "step", "provenance": "analysis", "evidence": [],
         "fields": {"variant_id": "flow:checkout#variant", "display_order": 0, "label": "calls"},
         "edges": ["edge:calls:module:web->module:api"], "transitions": []},
    ], {})
    project_file.create(
        path, name="Shop", author="tester", rows=rows,
        source={"repository_uri": repo_uri, "git_commit": "a" * 40, "git_committed_at": "2026-11-29T10:00:00+00:00"},
        analysis={"daodan_version": "0.1.0", "config": {"run_id": "r1"}},
    )
    return path


def test_received_commands_are_confirmed_one_at_a_time_in_the_open_copy_without_a_checkout(tmp_path):
    from daodan.core import egress
    from daodan.core import commands

    sample = _sample_project_file(tmp_path / "shop.daodan", repo_uri=None)
    person = egress.person()
    tests = {"kind": "tests", "root": "api", "runner": "pytest"}
    original = [
        {**tests, "argv": ["pytest", "-q"], "by": "user", "author": person, "stated_at": "yesterday"},
        {**tests, "runner": "tox", "argv": ["tox"], "by": "assistant", "author": "Ada", "stated_at": "today"},
    ]
    with closing(project_file.open_project(sample, write=True)) as db:
        for row in original:
            project_file.add_command(db, lambda _, row=row: ("set", row))
        project_file.keep_choice(db, [], person)
    app = launcher.App(tmp_path / "work")
    try:
        opened = app.project_upload(sample.read_bytes(), {"name": sample.name})["state"]
        first, second = opened["commands"]
        assert first == {**original[0], "grade": "proposto"}  # the person's label in a received file approves nothing
        assert second == {**original[1], "grade": "proposto"}
        confirm = {"action": "confirm", "run_id": opened["context"]["run_id"], **tests}
        with pytest.raises(ValueError, match="no single"):
            app.command({"action": "confirm", "kind": "tests", "root": "api"})
        state = app.command(confirm)
        mine, other = state["commands"]
        assert mine["author"] == person and mine["grade"] == "confermato" and mine["argv"] == ["pytest", "-q"]
        assert other == second
        assert state["run"] is None and state["mcp"] is None and state["offer"]["state"] == "idle"
        with pytest.raises(ValueError, match="nothing to confirm"):
            app.command(confirm)
        for action in ("set", "remove"):
            with pytest.raises(ValueError, match="solo confermare"):
                app.command({**confirm, "action": action})
        with pytest.raises(ValueError, match="no repository"):
            app.run({"enabled": True})
        state = app.command({**confirm, "runner": "tox"})
        assert state["commands"][1]["proposed_by"] == "assistant"
        assert [(row["action"], row["author"]) for row in app.project_logs({})["commands"]] == [
            ("set", person), ("set", "Ada"), ("confirm", person), ("confirm", person)]
        saved = tmp_path / "saved.daodan"
        app.project_save({"path": str(saved)})
        with closing(project_file.open_project(saved)) as db:
            assert [row["author"] for row in project_file.commands_kept(db)] == [person, person]
            assert [(row["action"], row["author"]) for row in project_file.command_log(db)] == [
                ("set", person), ("set", "Ada"), ("confirm", person), ("confirm", person)]  # no author rewritten
            assert project_file.choice_kept(db) is not None and commands.chosen(db) is None  # kept, not applied
        with closing(project_file.open_project(sample)) as db:
            assert project_file.commands_kept(db) == original and project_file.choice_kept(db) is not None
        app.project_open({"path": str(saved)})
        with pytest.raises(ValueError, match="selezione"):
            app.command(confirm)  # a late click cannot approve the same slot in another copy
        assert [row["grade"] for row in app.state({})["commands"]] == ["proposto", "proposto"]
    finally:
        app.close()


def test_opening_a_daodan_file_shows_its_graph_and_history_without_analysis(tmp_path):
    """A `.daodan` file opened from the GUI (uploaded or by path) is shown directly without starting an analysis."""
    sample = _sample_project_file(tmp_path / "shop.daodan")
    local_only = _sample_project_file(tmp_path / "local.daodan", repo_uri=None)
    from daodan.core import egress
    from daodan.core import commands
    with closing(project_file.open_project(sample, write=True)) as db:
        project_file.keep_answer(db, "example.com", "always", egress.person())
        project_file.keep_choice(db, [], egress.person())
    app = launcher.App(tmp_path / "work")
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        assert _upload(port, "/api/app/project/upload?name=shop.daodan", sample.read_bytes(), token=None)[0] == 403
        assert _upload(port, "/api/app/project/upload?name=shop.daodan", sample.read_bytes(), origin="http://evil.test")[0] == 403
        assert _upload(port, "/api/app/project/upload?name=shop.daodan", b"")[0] == 400
        assert _upload(port, "/api/app/project/upload?name=shop.txt", sample.read_bytes())[0] == 400
        assert _upload(port, "/api/app/project/upload?name=bad.daodan", b"not sqlite")[0] == 400

        status, opened = _upload(port, "/api/app/project/upload?name=shop.daodan", sample.read_bytes())
        assert status == 200 and opened["state"]["context"]["opened_file"] == "shop.daodan"
        assert opened["state"]["run"] is None and opened["state"]["project"] == {"state": "done", "rev": 1, "cause": None}
        assert [row["host"] for row in request(port, "/api/app/project/network")[1]["answers"]] == ["example.com"]
        with closing(project_file.open_project(opened["project"])) as db:
            assert egress.answers_of(db)[0] == []
            assert project_file.choice_kept(db) is not None and commands.chosen(db) is None  # kept, not applied
        assert request(port, "/api/app/project/network", {"hosts": ["example.com"]}) == (200, {"answers": []})
        status, logs = request(port, "/api/app/project/logs")
        assert status == 200 and not logs["commands"]
        assert [(row["host"], row["answer"]) for row in logs["answers"]] == [("example.com", "always")] * 2
        assert request(port, "/api/app/project/network")[1]["answers"] == []

        g_status, graph = request(port, "/api/app/graph")
        assert g_status == 200 and graph["grouping"] == "modules"
        by_id = {node["id"]: node for node in graph["nodes"]}
        assert {"module:api", "module:web", "external:postgres"} <= set(by_id)
        assert "node:Home" not in by_id and "node:Customer" not in by_id  # system-map nodes stay out of the code modules view
        assert {item["id"] for item in by_id["module:api"]["projects"]} == {"flask", "zod"}
        assert by_id["module:api"]["other_dependencies"] == 1
        assert by_id["module:api"]["files"] == ["api/main.py"]
        assert {(edge["source"], edge["target"]) for edge in graph["edges"]} == {
            ("module:web", "module:api"), ("module:api", "external:postgres"),
        }

        # Opening a module in place reveals its files, and manual edits persist and update the graph.
        open_status, expanded = request(port, "/api/app/graph?open=" + quote(json.dumps(["module:api"])))
        assert open_status == 200 and any(node["id"] == "file:api/main.py" for node in expanded["nodes"])
        rename = {"ref": "module:api", "field": "name", "value": "Backend"}
        for reason in (3, "one\ntwo"):
            assert request(port, "/api/app/project/edit", {**rename, "summary": reason})[0] == 400
        assert request(port, "/api/app/project/edit", {**rename, "summary": "  As in the manual  "}) == (200, {"rev": 2})
        assert request(port, "/api/app/project/history")[1]["revisions"][-1]["summary"] == "As in the manual"
        assert app.state({})["project"]["rev"] == 1  # the revision present when the file was opened
        renamed = next(node for node in request(port, "/api/app/graph")[1]["nodes"] if node["id"] == "module:api")
        assert renamed["name"] == "Backend" and renamed["manual"] is True and renamed["analysis_name"] == "api"
        open_renamed = next(
            group for group in request(port, "/api/app/graph?open=" + quote(json.dumps(["module:api"])))[1]["open"]
            if group["id"] == "module:api"
        )
        assert open_renamed["name"] == "Backend" and open_renamed["analysis_name"] == "api"
        assert request(port, "/api/app/project/history")[1]["head"] == 2
        assert request(port, "/api/app/project/conflicts")[1]["conflicts"] == []
        assert request(port, "/api/app/project/network")[1] == {"answers": []}

        # Explorer routes serve the opened file's envelope with component roots, file-only logical memberships and flows.
        run_id = opened["state"]["context"]["run_id"]
        assert request(port, "/api/runs") == (200, {"runs": [{"run_id": run_id, "readable": True}], "session": False})
        env_status, env_body = request(port, f"/data/visual.json?run={run_id}")
        env = json.loads(env_body)
        assert env_status == 200 and env["schema"] == "daodan/visual@1" and len(env["flows"]) == 1
        entities = {item["ref"]: item for item in env["entities"]}
        assert entities["module:api"]["type"] == "component" and entities["module:web"]["type"] == "component"
        logical_members = {(m["member"], m["group"]) for m in env["memberships"] if m["view"] == "logical"}
        assert ("file:api/main.py", "module:api") in logical_members
        assert ("directory:api", "module:api") not in logical_members

        # A `.daodan` file without a repository URI and with a traversal-like project_uuid stays confined in `work/opened`.
        with closing(project_file.open_project(local_only, write=True)) as db:
            db.execute("UPDATE project SET project_uuid = ?", ("../../escape",))
        p_status, local_opened = request(port, "/api/app/project/open", {"path": str(local_only)})
        assert p_status == 200 and local_opened["state"]["context"]["opened_file"] == "local.daodan"
        assert local_opened["state"]["context"]["name"] == "Shop"
        opened_dir = (tmp_path / "work" / "opened").resolve()
        assert Path(local_opened["project"]).resolve().is_relative_to(opened_dir)
        assert not (tmp_path / "escape.daodan").exists()

        # Opening a file while an analysis is actively following a run is refused.
        with app._lock:
            app._following = {"run_id": "busy"}
        try:
            assert _upload(port, "/api/app/project/upload?name=shop.daodan", sample.read_bytes())[0] == 400
            assert request(port, "/api/app/project/open", {"path": str(sample)})[0] == 400
        finally:
            with app._lock:
                app._following = None
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def test_single_module_directory_grouping_keeps_technologies_connected_and_stack_populated():
    """When a single-module project groups by directories, the sole module's `uses` edges to «Tecnologie» and its
    stack (`projects` and `other_dependencies`) attach to its directory even without a manifest file."""
    envelope = {
        "entities": [
            {"ref": "module:.", "type": "component", "name": ".", "location": "internal", "status": "confirmed",
             "technologies": ["flask", "zod"], "libraries": ["tiny-helper"], "evidence": []},
            {"ref": "file:app/main.py", "type": "file", "name": "main.py", "path": "app/main.py", "location": "internal"},
            {"ref": "technology:flask", "type": "technology", "name": "Flask", "location": "external", "mark": "flask"},
            {"ref": "group:technologies", "type": "group", "name": "Tecnologie", "location": "internal"},
        ],
        "relations": [
            {"ref": "uses:module:.->technology:flask", "kind": "uses", "source": "module:.", "target": "technology:flask",
             "status": "confirmed", "counts": {"uses": 1}, "evidence": []},
        ],
        "memberships": [
            {"member": "technology:flask", "group": "group:technologies", "view": "logical"},
        ],
        "gaps": [], "meta": {},
        "technologies": [
            {"id": "flask", "name": "Flask", "type": "servizio o API", "category": "framework", "mark": "flask",
             "paths": [], "evidence": []},
            {"id": "zod", "name": "Zod", "type": "altro", "category": "library", "paths": [], "evidence": []},
        ],
    }
    closed = app_view.view(envelope)
    assert closed["grouping"] == "directories"
    by_id = {node["id"]: node for node in closed["nodes"]}
    assert ("directory:app", "group:technologies") in {(e["source"], e["target"]) for e in closed["edges"]}
    assert {p["id"] for p in by_id["directory:app"]["projects"]} == {"flask", "zod"}
    assert by_id["directory:app"]["other_dependencies"] == 1
    opened = app_view.view(envelope, ("group:technologies",))
    assert ("directory:app", "technology:flask") in {(e["source"], e["target"]) for e in opened["edges"]}


def test_every_view_node_carries_its_species_and_external_without_catalog_has_no_node_type():
    from daodan.core import node_model
    many_files = [f"pkg/f{i:03d}.py" for i in range(app_view.BLOCK + 5)]
    envelope = {
        "entities": [
            {"ref": "build:pkg", "type": "build", "name": "pkg", "location": "internal"},
            {"ref": "build:api", "type": "build", "name": "api", "location": "internal"},
            {"ref": "file:api/main.py", "type": "file", "name": "main.py", "path": "api/main.py", "location": "internal"},
            *[{"ref": f"file:{p}", "type": "file", "name": p.split("/")[-1], "path": p, "location": "internal"} for p in many_files],
            {"ref": "external:partner", "type": "external", "name": "Partner", "location": "external"},
            {"ref": "external:stripe", "type": "external", "name": "Stripe", "location": "external",
             "node_type": "gateway", "provenance": "registry"},
            {"ref": "technology:flask", "type": "technology", "name": "Flask", "location": "external",
             "node_type": "altro", "provenance": "registry"},
            {"ref": "group:technologies", "type": "group", "name": "Tecnologie", "location": "internal"},
        ],
        "relations": [],
        "memberships": [
            {"member": "file:api/main.py", "group": "build:api", "view": "physical"},
            *[{"member": f"file:{p}", "group": "build:pkg", "view": "physical"} for p in many_files],
            {"member": "technology:flask", "group": "group:technologies", "view": "logical"},
        ],
        "gaps": [], "meta": {}, "technologies": [],
    }
    top = app_view.view(envelope)
    by_id = {node["id"]: node for node in top["nodes"]}
    assert by_id["build:pkg"]["species"] == "modulo"
    assert by_id["group:technologies"]["species"] == "gruppo"
    assert by_id["external:partner"]["species"] == "servizio o API"
    assert by_id["external:partner"]["node_type"] is None
    assert by_id["external:stripe"]["species"] == "gateway"
    assert by_id["external:stripe"]["node_type"] == "gateway"

    opened = app_view.view(envelope, ("build:pkg", "group:technologies"))
    for node in opened["nodes"]:
        assert node["species"] in node_model.SPECIES, node
    for group in opened["open"]:
        assert group["species"] in node_model.SPECIES, group
    opened_by_id = {node["id"]: node for node in opened["nodes"]}
    assert opened_by_id["technology:flask"]["species"] == "tecnologia"
    assert opened_by_id["more:build:pkg#1"]["species"] == "gruppo"


def test_project_release_restores_analysis_name_and_clears_analysis_name_marker(levels, tmp_path):
    """Renaming a node exposes `analysis_name` in graph/view (closed and open) and `base` in history;
    POST `/api/app/project/release` restores the analysis name and removes `analysis_name`."""
    app = recording(levels, tmp_path)
    app._record(app.context)
    server = app.serve(token="t")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        port = server.server_address[1]
        initial = request(port, "/api/app/graph")[1]
        group = group_of(initial, "server/app.py")
        original_name = next(node["name"] for node in initial["nodes"] if node["id"] == group)

        assert request(port, "/api/app/project/edit", {"ref": group, "field": "name", "value": "Il server"}) == (200, {"rev": 2})
        assert request(port, "/api/app/project/edit", {"ref": group, "field": "name", "value": "Il backend"}) == (200, {"rev": 3})

        shown = next(node for node in request(port, "/api/app/graph")[1]["nodes"] if node["id"] == group)
        assert shown["name"] == "Il backend" and shown["analysis_name"] == original_name and shown["manual"] is True
        opened_group = next(
            item for item in request(port, "/api/app/graph?open=" + quote(json.dumps([group])))[1]["open"]
            if item["id"] == group
        )
        assert opened_group["name"] == "Il backend" and opened_group["analysis_name"] == original_name
        map_node = next(node for node in request(port, "/api/view?run=levels")[1]["nodes"] if node["id"] == group)
        assert map_node["name"] == "Il backend" and map_node["analysis_name"] == original_name

        revs = request(port, "/api/app/project/history")[1]["revisions"]
        assert revs[1]["edits"][0]["base"] == {"present": True, "value": original_name}
        assert revs[2]["edits"][0]["base"] == {"present": True, "value": original_name}

        # Invalid release requests are refused cleanly.
        assert request(port, "/api/app/project/release", {"ref": group, "field": "unknown"})[0] == 400
        assert request(port, "/api/app/project/release", {"ref": group, "field": "name", "base_rev": True})[0] == 400
        assert request(port, "/api/app/project/release", {"ref": group, "field": "name", "base_rev": 1})[0] == 400

        # Releasing restores the analysis name, clears `analysis_name` and `manual`, and records a `release` edit.
        assert request(port, "/api/app/project/release", {"ref": group, "field": "name", "base_rev": 3}) == (200, {"rev": 4})
        restored = next(node for node in request(port, "/api/app/graph")[1]["nodes"] if node["id"] == group)
        assert restored["name"] == original_name and "analysis_name" not in restored and "manual" not in restored
        last_edit = request(port, "/api/app/project/history")[1]["revisions"][-1]["edits"][0]
        assert last_edit["action"] == "release" and last_edit["base"] == {"present": True, "value": original_name}
        # Releasing again when no manual edit holds is refused.
        assert request(port, "/api/app/project/release", {"ref": group, "field": "name"})[0] == 400
    finally:
        app.close()
        server.shutdown()
        server.server_close()


def test_replacement_server_recovers_only_the_same_windows_open_file(tmp_path):
    sample = _sample_project_file(tmp_path / "shop.daodan")
    work = tmp_path / "work"
    with closing(launcher.App(work, environment={}, desktop_session="one")) as first:
        first.project_open({"path": str(sample)})
        context, graph = first.context, first.graph({})
    sample.unlink()
    with closing(launcher.App(work, environment={}, desktop_session="two")) as fresh:
        assert fresh.context is None
    with closing(launcher.App(work, environment={}, desktop_session="one")) as replacement:
        assert replacement.context == context
        assert replacement.graph({}) == graph
        assert replacement.service is None
    Path(context["project"]).write_bytes(b"damaged")
    with closing(launcher.App(work, environment={}, desktop_session="one")) as broken:
        assert broken.context is None


def test_replacement_server_rebinds_an_existing_checkout_without_starting_work(tmp_path, monkeypatch):
    from unittest.mock import Mock

    commit = "b" * 40
    url = "https://github.com/demo/shop"
    checkout = tmp_path / "repositories" / "demo" / "shop" / commit / repository.CHECKOUT
    checkout.mkdir(parents=True)
    service = Mock()
    service.runs.return_value = {"runs": [{"run_id": "app-" + commit[:12], "readable": True}]}
    factory = Mock(return_value=service)
    monkeypatch.setattr(launcher, "MapService", factory)
    with closing(launcher.App(tmp_path, environment={}, desktop_session="same")) as first:
        first.context = {"repository": repository.parse(url), "branch": "main", "commit": commit,
                         "committed_at": "yesterday", "path": str(checkout)}
        first.service = service
        first._remember_selection()
    with closing(launcher.App(tmp_path, environment={}, desktop_session="same")) as replacement:
        assert replacement.context["path"] == str(checkout)
        assert replacement.context["run_id"] == "app-" + commit[:12]
        assert replacement.service is service
        factory.assert_called_once_with(checkout.parent, task_environment=replacement._task_environment, one_commit=True)
        server = replacement.serve(token="t")
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            assert request(server.server_address[1], "/api/runs") == (
                200, {**service.runs.return_value, "target": "source"}
            )
        finally:
            server.shutdown()
            server.server_close()
        service.index.assert_not_called()
        service.create_run.assert_not_called()


def test_replacement_server_restores_recorded_rev_resumes_running_pass_and_logs_corrupt_marker(tmp_path, monkeypatch, capsys):
    from unittest.mock import Mock

    commit = "c" * 40
    url = "https://github.com/demo/shop"
    checkout = tmp_path / "repositories" / "demo" / "shop" / commit / repository.CHECKOUT
    checkout.mkdir(parents=True)
    _sample_project_file(repository.project_path(checkout))
    service = Mock()
    service.runs.return_value = {"runs": [{"run_id": "app-" + commit[:12], "readable": True}]}
    service.status.return_value = {"engine": {"state": "running"}}
    monkeypatch.setattr(launcher, "MapService", Mock(return_value=service))
    warmed, followed = threading.Event(), threading.Event()
    monkeypatch.setattr(launcher.App, "_warm", lambda self: warmed.set())
    monkeypatch.setattr(launcher.App, "_follow", lambda self: followed.set())

    with closing(launcher.App(tmp_path, environment={}, desktop_session="same")) as first:
        first.context = {"repository": repository.parse(url), "branch": "main", "commit": commit,
                         "committed_at": "yesterday", "path": str(checkout)}
        first.service = service
        first._remember_selection()
    with closing(launcher.App(tmp_path, environment={}, desktop_session="same")) as replacement:
        assert replacement.recorded == {"state": "done", "rev": 1, "cause": None}
        assert warmed.wait(2)
        assert followed.wait(2)
        service.index.assert_not_called()
        service.create_run.assert_not_called()

    (tmp_path / ".desktop-selection.json").write_text("{broken", encoding="utf-8")
    with closing(launcher.App(tmp_path, environment={}, desktop_session="same")) as broken:
        assert broken.context is None
    assert "restore_selection skipped" in capsys.readouterr().err


def test_open_file_prunes_previous_opened_copy(tmp_path):
    first_sample = _sample_project_file(tmp_path / "one.daodan")
    second_sample = _sample_project_file(tmp_path / "two.daodan")
    work = tmp_path / "work"
    with closing(launcher.App(work, environment={}, desktop_session="one")) as app:
        first_copy = Path(app.project_open({"path": str(first_sample)})["project"])
        assert first_copy.is_file()
        second_copy = Path(app.project_open({"path": str(second_sample)})["project"])
        assert second_copy.is_file()
        assert not first_copy.exists()
        assert list((work / "opened").glob("*.daodan")) == [second_copy]


def test_held_caches_engine_catalog_and_opened_commands_until_changed(tmp_path, monkeypatch):
    from daodan.core import commands as cmd_mod
    from daodan.core import engines as eng_mod

    sample = _sample_project_file(tmp_path / "shop.daodan")
    work = tmp_path / "work"
    catalog_calls = 0
    listed_calls = 0
    real_catalog = eng_mod.catalog_profiles
    real_listed = cmd_mod.listed

    def counting_catalog(*args, **kwargs):
        nonlocal catalog_calls
        catalog_calls += 1
        return real_catalog(*args, **kwargs)

    def counting_listed(*args, **kwargs):
        nonlocal listed_calls
        listed_calls += 1
        return real_listed(*args, **kwargs)

    with closing(launcher.App(work, environment={})) as app:
        app.project_open({"path": str(sample)})
        monkeypatch.setattr(eng_mod, "catalog_profiles", counting_catalog)
        monkeypatch.setattr(cmd_mod, "listed", counting_listed)
        first = app._held()
        second = app._held()
        assert first == second
        assert catalog_calls == 1
        assert listed_calls == 1
        app.configure({"engine": None})
        catalog_calls = 0
        app._held()
        app._held()
        assert catalog_calls == 1
        assert listed_calls == 1


def test_reading_opens_project_file_once_per_request(tmp_path, monkeypatch):
    sample = _sample_project_file(tmp_path / "shop.daodan")
    work = tmp_path / "work"
    opens = 0
    real_open = project_file.open_project

    def counting_open(*args, **kwargs):
        nonlocal opens
        opens += 1
        return real_open(*args, **kwargs)

    with closing(launcher.App(work, environment={})) as app:
        app.project_open({"path": str(sample)})
        monkeypatch.setattr(project_file, "open_project", counting_open)
        history = app.project_history({})
        assert history["head"] == 1
        assert opens == 1


def test_select_refuses_while_follow_is_finalizing(tmp_path):
    with closing(launcher.App(tmp_path / "work", environment={})) as app:
        app._finalizing = True
        with pytest.raises(ValueError, match="work is in progress"):
            app.select({"url": "https://github.com/demo/shop", "branch": "main"})
