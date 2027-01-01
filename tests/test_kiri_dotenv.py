"""Paired settings and PostgreSQL probe. Protocol in benchmarks/module-runtime/README.md."""
from __future__ import annotations

import json
import os
from pathlib import Path
import secrets
import subprocess

import pytest

from daodan.core import container, egress, engine_tools
from daodan.core.tree_scope import GIT_OPTIONS
from real_build_tools import checkout_source

pytestmark = pytest.mark.skipif(os.environ.get("DAODAN_DOTENV_SMOKE") != "1", reason="set DAODAN_DOTENV_SMOKE=1 to run a real container")

# Only the dependencies of the settings and database path, from requirements.txt and uv.lock respectively.
CASES = {
    "microblog": ("python:3.12-slim", ["python-dotenv==1.0.0", "SQLAlchemy==2.0.23", "psycopg2-binary==2.9.9"]),
    "full-stack-fastapi": ("python:3.14-slim", ["python-dotenv==1.2.2", "pydantic==2.13.5",
        "pydantic-settings==2.15.0", "email-validator==2.3.0", "SQLAlchemy==2.0.51", "psycopg[binary]==3.3.6"]),
}
DB = {"name": "db", "host": "localhost", "image": "postgres:16-alpine", "wait": "ports", "ports": [5432],
      "env": {"POSTGRES_PASSWORD": "${POSTGRES_PASSWORD}", "POSTGRES_INITDB_ARGS": "--auth-host=scram-sha-256"},
      "dotenv": {"POSTGRES_PASSWORD": ".env"}}

# Executed by the Python image in Kiri. Keep the driver's errors and the settings object inside the pod.
PROBE = r"""
import os, secrets, sys
case, arm = sys.argv[1:]
if case == "full-stack-fastapi":
    os.chdir("backend")
sys.path[:0] = ["/daodan/state/deps", os.getcwd()]
from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.exc import ArgumentError, OperationalError

values = dotenv_values("/work/.env")
file_url = values["DATABASE_URL"]
placeholder = file_url.startswith("./daodan-dotenv-")
assert ("DATABASE_URL" in os.environ) == (arm == "process")
if arm == "process":
    assert placeholder
if arm == "selected":
    assert set(values) == {"DATABASE_URL"} and "POSTGRES_PASSWORD" not in os.environ
    print("database=" + file_url)
if arm in ("reference", "selected"):
    assert not placeholder
if case == "microblog":
    from config import Config
    url = Config.SQLALCHEMY_DATABASE_URI
else:
    from pydantic import ValidationError
    try:
        from app.core.config import settings
    except ValidationError as error:
        if (arm == "file" and placeholder and error.error_count() == 1
                and error.errors()[0]["loc"] == ("DATABASE_URL",)
                and error.errors()[0]["input"] == file_url):
            sys.exit(10)
        sys.exit(20)
    url = str(settings.DATABASE_URL)

def query(endpoint):
    engine = create_engine(endpoint, connect_args={"connect_timeout": 5})
    try:
        assert engine.url.host == "127.0.0.1" and engine.url.port == 5432
        with engine.connect() as connection:
            assert connection.exec_driver_sql("SELECT 1").scalar_one() == 1
        return engine.url
    finally:
        engine.dispose()

try:
    target = query(url)
except ArgumentError:
    sys.exit(11 if arm == "file" and placeholder and url == file_url else 21)
try:
    query(target.set(password=secrets.token_hex(16)))
except OperationalError as error:
    if "password authentication failed" in str(error.orig):
        sys.exit(0)
sys.exit(22)
"""


def _checkout(project: Path, case: str) -> str:
    source = Path(__file__).parents[1] / "examples" / case / "source.json"
    checkout_source(project, json.loads(source.read_text(encoding="utf-8")))
    # The reference exposes only generated inputs. Remove the unrelated frontend settings from the experiment.
    if case == "full-stack-fastapi":
        (project / "frontend/.env").write_text("", encoding="utf-8")
    password = secrets.token_hex(16)
    (project / ".env").write_text(f"POSTGRES_PASSWORD={password}\n"
                                f"DATABASE_URL=postgresql://postgres:{password}@127.0.0.1:5432/postgres\n",
                                encoding="utf-8")
    # Track the generated file even in Microblog, without invoking any checkout filters.
    blob = subprocess.check_output(["git", *GIT_OPTIONS, "hash-object", "-w", "--no-filters", ".env"],
                                   cwd=project, text=True, timeout=30).strip()
    subprocess.run(["git", *GIT_OPTIONS, "update-index", "--add", "--cacheinfo", f"100644,{blob},.env"],
                   cwd=project, check=True, timeout=30)
    return password


def _measure(project: Path, case: str, arm: str, engine: container.Engine, uv: Path, settings: dict[str, str]) -> int:
    image, packages = CASES[case]
    with egress.analysis(str(project), allow_all_hosts=True), egress.asking("dotenv"), container.beside([DB], {}):
        try:
            result = container.run_in_container(
                project, ["python", "-I", "-c", PROBE, case, arm], image=image, engine=engine, keep_engine=True,
                out_dir=project.parent / arm, inputs={"/daodan/state/uv": uv},
                prepare=["/daodan/state/uv", "--no-config", "--no-cache", "pip", "install", "--no-build",
                         "--python", "/usr/local/bin/python", "--target", "/daodan/state/deps", *packages],
                dotenv_env=[("DATABASE_URL", ".env")] if arm == "process" else [],
                **({"file_env": {".env": ["DATABASE_URL"]}} if arm == "selected" else {}),
                real_env=arm == "reference", secret_env=settings, timeout=90, prepare_timeout=240)
        finally:
            print("DOTENV_NETWORK", case, arm, json.dumps(egress.answered(str(project))), flush=True)
    if result["state"] != "done":
        cause = result.get("cause", "")
        # A diagnostic can repeat the inputs. Report just the failed stage.
        stage = next((name for name in ("prepare", "image", "engine", "proxy", "dotenv", "execute")
                      if name in cause.lower()), "container")
        pytest.fail(f"{case} {arm}: {stage} {result['state']}")
    if not result.get("services") or result["services"][0]["outcome"] != "ready":
        pytest.fail(f"{case} {arm}: PostgreSQL did not become ready")
    if arm == "selected":
        folder = project.parent / arm
        if "database=[.env:DATABASE_URL]" not in (folder / "execute.log").read_text(encoding="utf-8"):
            pytest.fail(f"{case}: missing database reference in the log")
        if any(g["kind"] == "output_withheld" for g in result.get("gaps", ())):
            pytest.fail(f"{case}: output check failed")
        if "postgresql://postgres:" in json.dumps(result):
            pytest.fail(f"{case}: private database URL in a result")
        print("DOTENV_OUTPUT", case, "database reference only", flush=True)
    return result["exit_code"]


@pytest.mark.parametrize("case", CASES)
def test_kiri_dotenv(tmp_path: Path, case: str) -> None:
    project = tmp_path / "source"
    password = _checkout(project, case)
    uv = engine_tools.uv_binary()
    assert uv is not None
    settings = {"PROJECT_NAME": "dotenv", "SECRET_KEY": secrets.token_hex(32),
                "FIRST_SUPERUSER": "probe@example.org", "FIRST_SUPERUSER_PASSWORD": secrets.token_hex(16)}
    with container.lease() as engine:
        outcomes = {arm: _measure(project, case, arm, engine, uv, settings)
                    for arm in ("file", "process", "reference", "selected")}
    print("DOTENV_RESULT", case, json.dumps(outcomes), flush=True)
    assert outcomes["process"] == outcomes["reference"] == outcomes["selected"] == 0
    assert outcomes["file"] in (0, 10, 11)
    if any(password.encode() in p.read_bytes() for arm in outcomes for p in (tmp_path / arm).rglob("*") if p.is_file()):
        pytest.fail(f"{case}: private database setting in a saved file")


@pytest.mark.parametrize("failure", ["none", "test", "build"])
def test_two_starts_receive_distinct_settings_only_after_checks(tmp_path: Path, failure: str) -> None:
    """Run the actual module scripts, including a build, a test and an HTTP readiness check."""
    from unittest.mock import patch

    from daodan.core import commands
    from daodan.core.dynamic import app

    project = tmp_path / "modules"
    record = {"starts": [], "tests": [], "builds": []}
    selections = []
    # The original control masks the zeroes in HTTP 200. Keep the status readable in the failed-test case.
    debug = "off" if failure == "test" else "0"
    for root, other in (("api", "web"), ("web", "api")):
        folder = project / root
        folder.mkdir(parents=True)
        (folder / ".env").write_text(f"URL='file-{root}'\nDENIED=4567\nPORT=3811\nDEBUG={debug}\n", encoding="utf-8")
        (folder / ".env.example").write_text("URL=example-default\n", encoding="utf-8")
        (folder / "package.json").write_text(json.dumps({"name": root, "scripts": {
            "start": "node probe.cjs start", "build": "node probe.cjs build", "test": "node probe.cjs test"}}))
        (folder / "probe.cjs").write_text(f"""
const fs = require('node:fs');
const read = path => require('node:util').parseEnv(fs.readFileSync(path, 'utf8'));
const own = read('.env'), sibling = read('../{other}/.env');
if (!sibling.URL.startsWith('./daodan-dotenv-') || sibling.DENIED === '4567') process.exit(41);
if (process.argv[2] !== 'start') {{
  if (!own.URL.startsWith('./daodan-dotenv-') || own.DENIED === '4567' || 'URL' in process.env) process.exit(42);
  fs.writeFileSync(process.argv[2] + '.ok', '');
  if ('{root}' === 'web' && process.argv[2] === '{failure}') process.exit(23);
}} else {{
  if (!fs.existsSync('build.ok') || !fs.existsSync('test.ok') || 'DENIED' in own) process.exit(43);
  if (own.URL !== 'file-{root}' || ('URL' in process.env) !== ('{root}' === 'web')) process.exit(44);
  process.loadEnvFile();
  if (process.env.URL !== ('{root}' === 'web' ? 'override-web' : 'file-api')) process.exit(45);
  require('node:http').createServer((req, res) => res.end('ok')).listen(3811);
}}
""", encoding="utf-8")
        for action in ("build", "test", "start"):
            record[action + "s"].append({"root": root, "runner": "npm", "mode": action,
                                         **({"port": 3811} if action == "start" else {}),
                                         "argv": ["npm", "run", action], "needs_build": action == "start",
                                         "declared_in": f"{root}/package.json#scripts.{action}"})
        # An approved start does not authorize its checks. Select the suite whose marker the start requires.
        selections.append({**record["tests"][-1], "kind": "tests", "source": "project"})
        selections.append({**record["starts"][-1], "kind": "starts", "source": "project",
                           "file_env": {f"{root}/.env": ["URL", "PORT", "DEBUG"]},
                           "env": {"URL": "user"} if root == "web" else {}})
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    subprocess.run(["git", "add", "."], cwd=project, check=True)
    commands.set_env_values(str(project), [{"kind": "starts", "root": "web", "values": {"URL": "override-web"}}])
    choices = commands.choose(str(project), selections)
    planned = app.plan(record, project=project, choices=choices, verify=True)
    assert [[test["path"] for test in one["verify"]] for one in planned["apps"]] == [
        [f"{root}/package.json#scripts.test"] for root in ("api", "web")]
    with egress.analysis(str(project), allow_all_hosts=True), egress.asking("dotenv"):
        try:
            with patch.object(container, "deliver", wraps=container.deliver) as delivery:
                result = app.observe(project, planned, tmp_path / "runs")
        finally:
            print("DOTENV_NETWORK modules", json.dumps(egress.answered(str(project))), flush=True)
    api, web = result["apps"]
    assert api["state"] == "ready" and api["tests"][0]["state"] == "passed"
    assert delivery.call_count == (1 if failure == "build" else 2)
    if failure == "build":
        assert web["state"] == "not_started" and web["tests"][0]["state"] == "not_run"
        assert any(voice["voice"] == "build" and voice["exit_code"] == 23 for voice in web["voices"])
    elif failure == "test":
        assert web["state"] == "not_verified" and web["tests"][0]["exit"] == 23
        assert web["probe"]["status"] == 200
    else:
        assert web["state"] == "ready" and web["tests"][0]["state"] == "passed"
        assert "probe" not in web
        assert any(gap["kind"] == "output_withheld" and gap.get("path") == web["declared_in"]
                   for gap in result["gaps"])


def test_failed_node_app_hides_the_full_password_before_shortening_the_tail(tmp_path: Path) -> None:
    from daodan.core.dynamic import runner

    project = tmp_path / "broken"
    project.mkdir()
    (project / "broken.cjs").write_text(
        'console.error("password=" + process.env.PASSWORD + " " + "x".repeat(590)); process.exit(1);')
    with egress.analysis(str(project), allow_all_hosts=True), egress.asking("dotenv"):
        try:
            result = container.run_in_container(
                project, ["node", "/work/app.cjs", "/daodan/out", "0", "/work", "-", "10", "node broken.cjs"],
                image="node:22-alpine", out_dir=tmp_path / "run", outputs=["/daodan/out"],
                inputs={"/work/app.cjs": runner.DRIVER}, secret_env={"PASSWORD": "ordinary-secret-phrase"})
        finally:
            print("DOTENV_NETWORK failure", json.dumps(egress.answered(str(project))), flush=True)
    assert result["state"] == "done" and result["exit_code"] == 0
    failed = json.loads((tmp_path / "run/out/app-0.json").read_bytes())
    assert failed["state"] == "exited"
    assert "phrase" not in failed["tail"]
    assert "[user:PASSWORD]" in failed["tail"]


def test_start_dialogue_vault_secret_reaches_kiri_start_without_leaking(tmp_path: Path, monkeypatch) -> None:
    """Real Kiri start driven by `start_dialogue` + encrypted `secrets.daodan-vault`:
    run 1 stops naming `SHOP_JWT_SECRET`, the dialogue asks for the secret and creates the vault,
    run 2 starts ready in Kiri with the secret from the vault; then after closing the vault, a second
    analysis unlocks it with the password alone and starts ready in 1 Kiri run with zero plaintext leaks."""
    import threading
    import time

    from daodan.core import commands, sealing, vault
    from daodan.core.dynamic import app, start_dialogue, ui_dialogue

    secret_val = "vault-secret-for-kiri-42"
    vault_pass = "vault-pass-kiri-99"
    shared = tmp_path / "shared"
    for module in (egress, ui_dialogue, commands):
        monkeypatch.setattr(module, "shared_cache_dir", lambda: shared)
    monkeypatch.setenv(egress.ANSWERS, "app")
    monkeypatch.setattr(ui_dialogue, "POLL", 0.01)
    monkeypatch.setattr(sealing, "COST", {"n": 2**4, "r": 8, "p": 1})

    project = tmp_path / "vault-app"
    project.mkdir()
    reversed_secret = secret_val[::-1]
    server_code = (
        "const secret = process.env.SHOP_JWT_SECRET;\n"
        "if (!secret) { console.error('set SHOP_JWT_SECRET first'); process.exit(1); }\n"
        f"if (secret.split('').reverse().join('') !== '{reversed_secret}') {{ console.error('wrong value'); process.exit(42); }}\n"
        "console.log('token=' + secret);\n"
        "require('node:http').createServer((req, res) => res.end('ok')).listen(3812);\n"
    )
    (project / "package.json").write_text(
        json.dumps({"name": "vault-app", "scripts": {"start": "node server.cjs"}}),
        encoding="utf-8",
    )
    (project / "server.cjs").write_text(server_code, encoding="utf-8")
    subprocess.run(["git", *GIT_OPTIONS, "init", "-q"], cwd=project, check=True)
    subprocess.run(["git", *GIT_OPTIONS, "add", "."], cwd=project, check=True)

    start = {
        "kind": "starts",
        "root": ".",
        "runner": "npm",
        "mode": "start",
        "source": "project",
        "port": 3812,
        "argv": ["npm", "run", "start"],
        "needs_build": False,
        "declared_in": "package.json#scripts.start",
    }
    record = {"starts": [start], "tests": [], "builds": []}

    def _run_dialogue(answers: list[str], phase_name: str):
        asked: list[tuple[str, str, str | None]] = []
        done = False
        pending = list(answers)

        def _responder() -> None:
            while not done:
                for msg in ui_dialogue.messages(str(project))["messages"]:
                    if msg["kind"] == "ask" and msg["state"] == "waiting" and msg.get("id"):
                        asked.append((msg["ask"]["kind"], msg["text"], msg["ask"].get("password")))
                        reply_val = pending.pop(0) if pending else None
                        ui_dialogue.reply(str(project), msg["id"], reply_val)
                time.sleep(0.01)

        runs = 0

        def _execute(picks, choices, again=False):
            nonlocal runs
            runs += 1
            planned = app.plan(record, picked=picks, project=project, choices=choices, explore=False)
            with egress.analysis(str(project), allow_all_hosts=True), egress.asking("app"):
                observed = app.observe(project, planned, tmp_path / "runs" / f"{phase_name}-{runs}")
            return {"kept": 0, **observed}

        thread = threading.Thread(target=_responder, daemon=True)
        thread.start()
        try:
            seen, last = start_dialogue.explore(
                _execute, record, [start], None, str(project), lambda: [server_code]
            )
        finally:
            done = True
            thread.join(5)
        return seen, last, runs, asked

    vault.close()
    try:
        # Phase 1: run 1 stops on missing SHOP_JWT_SECRET -> dialogue asks secret + new vault password -> run 2 ready
        seen1, last1, runs1, asked1 = _run_dialogue([secret_val, vault_pass, vault_pass], "first")
        assert runs1 == 2, (runs1, seen1, asked1)
        assert seen1["apps"][0]["state"] == "ready", seen1
        assert last1["apps"][0]["state"] == "ready", last1
        assert [(kind, pwd) for kind, _, pwd in asked1] == [("secret", None), ("secret", "new"), ("secret", "again")]
        assert vault.state() == "open" and vault.path().is_file()
        assert secret_val.encode() not in vault.path().read_bytes()

        # Phase 2: close vault -> second analysis unlocks vault with password alone (never re-asking SHOP_JWT_SECRET)
        vault.close()
        assert vault.state() == "locked"
        seen2, last2, runs2, asked2 = _run_dialogue([vault_pass], "second")
        assert runs2 == 2, (runs2, seen2, asked2)
        assert seen2["apps"][0]["state"] == "ready", seen2
        assert [(kind, pwd) for kind, _, pwd in asked2] == [("secret", "open")]

        # Phase 3: with the vault already open, a fresh analysis starts ready in 1 Kiri run with zero questions
        seen3, last3, runs3, asked3 = _run_dialogue([], "third")
        assert runs3 == 1, (runs3, seen3, asked3)
        assert seen3["apps"][0]["state"] == "ready", seen3
        assert asked3 == []

        # Secret never leaks in results, dialogue file, or any file saved from Kiri runs.
        assert secret_val not in json.dumps([seen1, last1, seen2, last2, seen3, last3])
        assert secret_val not in (shared / ui_dialogue.FILE).read_text(encoding="utf-8")
        for saved in (tmp_path / "runs").rglob("*"):
            if saved.is_file():
                assert secret_val.encode() not in saved.read_bytes(), saved
    finally:
        vault.close()

