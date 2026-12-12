"""Contract, classification, standalone isolation and CLI tests for `daodan.secrets`, which names environment files."""
from __future__ import annotations

import ast
import io
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from daodan import secrets

REPO_ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# 1. Standalone isolation, CLI contract, and parser fingerprint
# ---------------------------------------------------------------------------

def test_secrets_package_is_standalone_and_never_imports_daodan_core():
    secrets_dir = Path(secrets.__file__).resolve().parent
    offenders: list[str] = []
    for py_file in sorted(secrets_dir.rglob("*.py")):
        rel = py_file.relative_to(secrets_dir)
        max_level = len(rel.parts)
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "daodan.core" or alias.name.startswith("daodan.core."):
                        offenders.append(f"{rel.as_posix()}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if (node.level > max_level or mod == "daodan.core" or mod.startswith("daodan.core.")
                        or (mod == "daodan" and any(a.name == "core" for a in node.names))):
                    offenders.append(f"{rel.as_posix()}: from {'.' * node.level}{mod} import ...")
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and node.func.attr == "import_module" and node.args
                  and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)
                  and node.args[0].value.startswith("daodan.core")):
                offenders.append(f"{rel.as_posix()}: import_module({node.args[0].value!r})")
    assert offenders == []


def test_check_and_cli_work_in_process_and_subprocess(tmp_path):
    assert secrets.check() == []
    assert secrets.ENV_PATTERNS == (".env", ".env.*", ".env-*", ".env_*", ".flaskenv", ".flaskenv.*", "*.env")

    check_out = io.StringIO()
    assert secrets.main(["check"], stdout=check_out) == 0
    assert "ok" in check_out.getvalue()

    cls_out = io.StringIO()
    rc = secrets.main(
        ["classify", ".env", ".env.example", "service.env", ".aws/credentials", "client_secret.txt", "app.py"],
        stdout=cls_out,
    )
    assert rc == 0
    parsed = json.loads(cls_out.getvalue())
    assert parsed[".env"]["kind"] == "env_secret"
    assert parsed[".env.example"]["kind"] == "env_example"
    assert parsed["service.env"]["kind"] == "env_secret"
    assert parsed[".aws/credentials"]["kind"] == "none"
    assert parsed["client_secret.txt"]["kind"] == "none"
    assert parsed["app.py"]["kind"] == "none"

    env = {**os.environ, "PYTHONPATH": str(REPO_ROOT)}
    proc = subprocess.run(
        [sys.executable, "-m", "daodan", "secrets", "check"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert "ok" in proc.stdout


def test_secret_files_catalog_is_part_of_parser_fingerprint(tmp_path, monkeypatch):
    from daodan.core import parser_identity

    before = parser_identity.parser_fingerprint()
    changed = tmp_path / "secret-files.json"
    changed.write_text(secrets.PATH.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(secrets, "PATH", changed)
    assert parser_identity.parser_fingerprint() != before


# ---------------------------------------------------------------------------
# 2. Environment configuration files: real secrets vs published examples
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "name",
    [
        ".env",
        ".ENV",
        ".env.local",
        ".env.prod",
        ".env.production",
        ".env.staging",
        ".env.dev",
        ".env.development",
        ".env.development.local",
        ".env.test",
        ".env.testing",
        ".env.ci",
        ".env.docker",
        ".ENV.DOCKER",
        ".env.bak",
        ".env.old",
        ".env.example.local",
        ".env.sample.prod",
        ".env.template.bak",
        ".env.dist.override",
        ".env-prod",
        ".env-staging",
        ".env-example-local",
        ".env_local",
        ".env_prod",
        ".env_sample_prod",
        ".flaskenv",
        ".flaskenv.local",
        ".flaskenv.production",
        "service.env",
        "netbox.env",
        "docker-compose.env",
        "sub/api/backend.env",
        "win\\deploy\\worker.env",
        "sample_base.env",
        "my_template.env",
        "..env",
        "C:.env.local",
        "C:\\proj\\service.env",
    ],
)
def test_real_environment_files_are_classified_as_env_secret(name: str):
    hit = secrets.classify(name)
    assert hit.kind == "env_secret"
    assert hit.env is True
    assert hit.example is False
    assert secrets.is_env_file(name) is True
    assert secrets.is_env_example(name) is False


@pytest.mark.parametrize(
    "name",
    [
        ".env.example",
        ".ENV.Example",
        ".env.sample",
        ".env.template",
        ".env.dist",
        ".env.local.example",
        ".env.local.sample",
        ".env.prod.template",
        ".env.ci.dist",
        ".env-example",
        ".env-sample",
        ".env-prod-template",
        ".env_example",
        ".env_template",
        ".flaskenv.example",
        ".flaskenv.dist",
        "template.env",
        "example.env",
        "sample.env",
        "dist.env",
        "TEMPLATE.config.prod.env",
        "sub/service.example.env",
        "deploy\\app.sample.env",
    ],
)
def test_published_environment_examples_are_classified_as_env_example(name: str):
    hit = secrets.classify(name)
    assert hit.kind == "env_example"
    assert hit.env is True
    assert hit.example is True
    assert secrets.is_env_file(name) is True
    assert secrets.is_env_example(name) is True


# ---------------------------------------------------------------------------
# 3. No file is left out for a name that speaks of secrets (the owner's rule of 10 December 2026)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "name",
    [
        "src/secrets.rs",
        "internal/credentials.go",
        "client_secret.txt",
        ".npmrc",
        ".envrc",
        "certs/server.pem",
        "infra/prod.tfvars",
        ".aws/credentials",
        "app.py",
        "main.go",
        "Cargo.toml",
        "package.json",
        "package-lock.json",
        "tsconfig.json",
        "docker-compose.yml",
        "Dockerfile",
        "application.yml",
        "application-prod.yml",
        "appsettings.json",
        "config.json",
        "src/config.json",
        "deploy/config",
        "not-kube/config",
        "docker/config.json",
        "kube/config",
        "cert.crt",
        "ca-bundle.cer",
        "game.p8",  # PICO-8 Lua cartridge (in Linguist): must not false-positive
        "variables.tf",
        "terraform.tfvars.example",
        "terraform.tfvars.json.example",
        "main.tf",
        "env.txt",
        "env.example",
        "environment.py",
        "env",
        "dotenv.config.js",
        "README.md",
        "",
        ".",
        "/",
    ],
)
def test_code_config_and_files_named_as_secrets_are_no_environment_file(name: str):
    hit = secrets.classify(name)
    assert hit.kind == "none"
    assert hit.env is False
    assert hit.example is False
    assert secrets.is_env_file(name) is False


def test_filter_env_paths_and_find_env_shell():
    rels = [
        "app.py",
        "sub/service.env",
        ".env",
        ".env.example",
        "sub/template.env",
        "tls/server.pem",
        ".aws/credentials",
        ".kube/config",
        "config.json",
    ]
    assert secrets.filter_env_paths(rels) == [
        (".env", False),
        (".env.example", True),
        ("sub/service.env", False),
        ("sub/template.env", True),
    ]
    shell_cmd = secrets.find_env_shell(".")
    for pat in secrets.ENV_PATTERNS:
        assert pat in shell_cmd
