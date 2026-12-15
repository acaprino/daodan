"""Contract, classification, standalone isolation and CLI tests for `daodan.secrets`: environment files and secret rules."""
from __future__ import annotations

import ast
import io
import json
import os
from pathlib import Path
import re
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


# ---------------------------------------------------------------------------
# 4. The secret rules Secretlint runs: Secretlint's, Betterleaks's converted, Daodan's own (`patterns`)
# ---------------------------------------------------------------------------

TOKEN_TAIL = r"""(?:\\?['"\x60]|[\s;]|\\[nr]|$)"""  # Betterleaks's `secretSuffix`
AHEAD = r"""(?=\\?['"\x60]|[\s;]|\\[nr]|$)"""


@pytest.mark.parametrize("regex, pattern, text, secret", [
    (r"\b(AIza[\w-]{35})" + TOKEN_TAIL, r"\b(?:AIza[\w-]{35})" + AHEAD,
     '{"current_key": "AIza' + "B" * 35 + '"}', "AIza" + "B" * 35),
    (r"(?i)\b(pul-[a-f0-9]{40})" + TOKEN_TAIL, r"\b(?:pul-[a-f0-9]{40})" + AHEAD + "/i",
     "token: PUL-" + "a" * 40 + "\n", "PUL-" + "a" * 40),
    (r"\b(lin_api_[a-z0-9]{40})" + TOKEN_TAIL, r"\b(?:lin_api_[a-z0-9]{40})" + AHEAD,
     '"key": \\"lin_api_' + "d" * 40 + '\\"', "lin_api_" + "d" * 40),
    (r"ghp_[0-9a-zA-Z]{36}", r"ghp_[0-9a-zA-Z]{36}", "x=ghp_" + "c" * 36 + ";", "ghp_" + "c" * 36),
])
def test_a_betterleaks_rule_in_a_form_both_engines_read_is_written_so_the_match_is_the_secret(regex, pattern, text,
                                                                                                secret):
    from daodan.secrets import patterns

    body, _, flags = pattern.partition("/")
    entry = patterns.convert({"id": "sample", "regex": regex})
    assert entry == {"name": "betterleaks:sample", "patterns": [f"/{body}/{flags}"]}
    assert patterns.convert({"id": "sample", "regex": regex, "keywords": ["k_"]})["keywords"] == ["k_"]
    match = re.search(body, text, re.IGNORECASE if flags == "i" else 0)  # Python reads these forms as JavaScript does
    assert match and match.group(0) == secret


@pytest.mark.parametrize("rule, reason", [
    ({"id": "p", "path": r"\.p12$"}, "no expression"),
    ({"id": "g", "regex": r"(?i)password\s*=\s*([a-z]{8,})"}, "a group inside a wider match"),
    ({"id": "u", "regex": r"\b(pat[[:alnum:]]{14})" + TOKEN_TAIL}, "`[:`"),
    ({"id": "v", "regex": r"\b(tok_[a-f[:digit:]]{10})" + TOKEN_TAIL}, "`[:`"),
    ({"id": "f", "regex": r"dp\.pt\.(?i)[a-z0-9]{43}"}, "`(?i`"),
    ({"id": "z", "regex": r"\b(sha256~[\w-]{43})(?:[^\w-]|\z)"}, r"`\z`"),
    ({"id": "n", "regex": r"\bZXlK(?P<alg>aGJHY2lPaU)"}, "`(?P`"),
    ({"id": "s", "regex": r"\b(a)|(b)" + TOKEN_TAIL}, "not one expression"),
])
def test_a_betterleaks_rule_both_engines_would_read_otherwise_is_refused_with_its_reason(rule, reason):
    from daodan.secrets import patterns

    assert reason in patterns.convert(rule)


def test_the_configuration_joins_the_three_sources_and_check_says_when_it_is_not_what_build_writes(tmp_path,
                                                                                                    monkeypatch):
    from daodan.secrets import patterns

    assert patterns.check() == []
    own = {"name": "daodan:sample", "patterns": ["/smp_[a-z]{20}/"]}
    register = {"secretlint": ["@secretlint/secretlint-rule-preset-recommend"],
                "betterleaks": {"except": {"slack-legacy-token": "masks code: measured in benchmarks/secret-detection"}},
                "patterns": [own]}
    rules = [{"id": "github-pat", "regex": "ghp_[0-9a-zA-Z]{36}", "keywords": ["ghp_"]},
             {"id": "slack-legacy-token", "regex": "xox[os]-\\d+-\\d+-\\d+-[a-fA-F\\d]+"},
             {"id": "sentry-org", "regex": "o[0-9]{6}", "skipReport": True},
             {"id": "bad", "path": "x"}]
    taken = patterns.entries(register, rules)
    built = patterns.configuration(register, taken)
    github = {"name": "betterleaks:github-pat", "patterns": ["/ghp_[0-9a-zA-Z]{36}/"], "keywords": ["ghp_"]}
    assert built == {"betterleaks": {"version": patterns.VERSION, "url": patterns.URL, "sha256": patterns.SHA256,
                                     "rules": 1},
                     "rules": [{"id": "@secretlint/secretlint-rule-preset-recommend"},
                               {"id": patterns.PATTERN_RULE, "options": {"patterns": [github, own]}}]}
    with pytest.raises(ValueError, match="absent"):
        patterns.entries(dict(register, betterleaks={"except": {"absent": "a harm"}}), rules)
    listed = tmp_path / "secret-rules.json"
    listed.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="schema"):
        patterns.load(listed)
    written = tmp_path / "secretlintrc.json"
    monkeypatch.setattr(patterns, "CONFIG", written)
    monkeypatch.setattr(patterns, "load", lambda path=None: dict(register, schema=patterns.SCHEMA))
    written.write_text(json.dumps(built), encoding="utf-8")
    assert patterns.check() == []
    stale = "secretlintrc.json is not what `daodan secrets build` writes from secret-rules.json and Betterleaks"
    turned_off = json.loads(json.dumps(built))
    turned_off["rules"][1]["disabled"] = True  # a key Secretlint honours, which the register never writes
    older = dict(built, betterleaks=dict(built["betterleaks"], version="1.0.0"))
    fewer = dict(built, betterleaks=dict(built["betterleaks"], rules=0))
    for changed in ({"rules": [{"id": "@secretlint/secretlint-rule-preset-recommend"}]}, turned_off, older, fewer,
                    {"rules": ["@secretlint/secretlint-rule-preset-recommend"]}, [built]):
        written.write_text(json.dumps(changed), encoding="utf-8")
        assert patterns.check()[0].startswith(stale), changed
    # a Betterleaks entry renamed, left out, widened, or one Secretlint refuses to load
    for keys in ({"name": "gitleaks:github-pat"}, {"name": "betterleaks:slack-legacy-token"}, {"allows": ["/ghp_/"]},
                 {"patterns": []}, {"keywords": "ghp_"}, {"keywords": [""]}, {"keywords": ["ghp\u00e9"]}):
        changed = json.loads(json.dumps(built))
        changed["rules"][1]["options"]["patterns"][0].update(keys)
        written.write_text(json.dumps(changed), encoding="utf-8")
        assert patterns.check()[0].startswith(stale), keys
    for broken in ({"except": {"slack-legacy-token": ""}}, {"except": ["slack-legacy-token"]}, ["slack-legacy-token"]):
        monkeypatch.setattr(patterns, "load", lambda path=None, b=broken: dict(register, schema=patterns.SCHEMA,
                                                                               betterleaks=b))
        assert "`betterleaks` must hold `except`" in patterns.check()[0], broken
    other = tmp_path / "betterleaks.toml"
    other.write_text("[[rules]]\nid = 'x'\nregex = 'y'\n", encoding="utf-8")
    with pytest.raises(ValueError, match="sha256 differs"):
        patterns.catalogue(other)


def test_build_says_in_one_line_when_the_catalogue_cannot_be_fetched(monkeypatch):
    import http.client
    from daodan.formats import catalog

    def cut_short(*_args, **_kwargs):
        raise http.client.IncompleteRead(b"[[rules]]", 1000)  # what the download raises after its retries

    monkeypatch.setattr(catalog, "_download", cut_short)
    said = io.StringIO()
    assert secrets.main(["build"], stderr=said) == 1
    assert said.getvalue().startswith("daodan secrets build: IncompleteRead")
