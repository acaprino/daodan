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

pytestmark = pytest.mark.skipif(os.environ.get("DAODAN_DOTENV_SMOKE") != "1", reason="Kiri in a Modal VM")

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

file_url = dotenv_values("/work/.env")["DATABASE_URL"]
placeholder = file_url.startswith("./daodan-dotenv-")
assert ("DATABASE_URL" in os.environ) == (arm == "process")
if arm == "process":
    assert placeholder
if arm == "reference":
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


def _checkout(project: Path, case: str) -> None:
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
    return result["exit_code"]


@pytest.mark.parametrize("case", CASES)
def test_kiri_dotenv(tmp_path: Path, case: str) -> None:
    project = tmp_path / "source"
    _checkout(project, case)
    uv = engine_tools.uv_binary()
    assert uv is not None
    settings = {"PROJECT_NAME": "dotenv", "SECRET_KEY": secrets.token_hex(32),
                "FIRST_SUPERUSER": "probe@example.org", "FIRST_SUPERUSER_PASSWORD": secrets.token_hex(16)}
    with container.lease() as engine:
        outcomes = {arm: _measure(project, case, arm, engine, uv, settings)
                    for arm in ("file", "process", "reference")}
    print("DOTENV_RESULT", case, json.dumps(outcomes), flush=True)
    assert outcomes["process"] == outcomes["reference"] == 0
    assert outcomes["file"] in (0, 10, 11)
