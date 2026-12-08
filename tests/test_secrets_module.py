"""Contract, classification, standalone isolation, adversarial security, and CLI tests for `daodan.secrets`."""
from __future__ import annotations

import ast
import base64
import builtins
import io
import json
import os
from pathlib import Path
import random
import subprocess
import sys

import pytest

from daodan import secrets

REPO_ROOT = Path(__file__).resolve().parents[1]
# Generated at runtime so this test file contains no literal secret strings.
_RANDOM = random.Random(20261207)
_TOKEN_B64 = base64.b64encode(_RANDOM.randbytes(48)).decode()
_TOKEN_URL = base64.urlsafe_b64encode(_RANDOM.randbytes(30)).decode()
_TOKEN_HEX = _RANDOM.randbytes(32).hex()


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

    suspect_file = tmp_path / "client_secret.txt"
    suspect_file.write_text(f"API_KEY={_TOKEN_URL}\n", encoding="utf-8")

    cls_out = io.StringIO()
    rc = secrets.main(
        ["classify", "--inspect", ".env", ".env.example", "service.env", ".aws/credentials", str(suspect_file), "app.py"],
        stdout=cls_out,
    )
    assert rc == 0
    parsed = json.loads(cls_out.getvalue())
    assert parsed[".env"]["kind"] == "env_secret"
    assert parsed[".env.example"]["kind"] == "env_example"
    assert parsed["service.env"]["kind"] == "env_secret"
    assert parsed[".aws/credentials"]["kind"] == "secret_file"
    assert parsed[str(suspect_file)]["kind"] == "secret_content"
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
    assert hit.forbidden is True
    assert hit.env is True
    assert hit.example is False
    assert hit.secret_for_model is True
    assert secrets.is_env_file(name) is True
    assert secrets.is_env_example(name) is False
    assert secrets.is_secret_for_model(name) is True
    assert secrets.should_ignore_by_name(name) is True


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
    assert hit.forbidden is True
    assert hit.env is True
    assert hit.example is True
    assert hit.secret_for_model is False
    assert secrets.is_env_file(name) is True
    assert secrets.is_env_example(name) is True
    assert secrets.is_secret_for_model(name) is False
    assert secrets.should_ignore_by_name(name) is True


# ---------------------------------------------------------------------------
# 3. Secret / credential / key / vault / state files across ecosystems
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("name", "expected_pattern"),
    [
        # OpenSSH & PuTTY private keys
        ("id_rsa", "id_rsa*"),
        ("id_rsa_deploy", "id_rsa*"),
        (".ssh/id_dsa", "id_dsa*"),
        (".ssh/id_ecdsa", "id_ecdsa*"),
        ("id_ecdsa_sk", "id_ecdsa*"),
        (".ssh/id_ed25519", "id_ed25519*"),
        ("id_ed25519_sk", "id_ed25519*"),
        ("C:id_rsa", "id_rsa*"),
        ("keys/bastion.ppk", "*.ppk"),
        # TLS / PKI / Keystores / Password vaults / VPN
        ("tls/server.pem", "*.pem"),
        ("CA/PRIVATE.PEM", "*.pem"),
        ("tls.key", "*.key"),
        ("config/master.key", "*.key"),
        ("config/keystore.p12", "*.p12"),
        ("certs/signing.pfx", "*.pfx"),
        ("android/release.keystore", "*.keystore"),
        ("jvm/truststore.jks", "*.jks"),
        ("jvm/app.jceks", "*.jceks"),
        ("ops/vault.kdbx", "*.kdbx"),
        ("vpn/corp-access.ovpn", "*.ovpn"),
        # Cloud, Firebase, Kubernetes, Terraform state/vars, direnv, HashiCorp Vault
        (".envrc", ".envrc"),
        ("sub/.envrc.local", ".envrc.*"),
        ("gcp-service-account.json", "*service-account*.json"),
        ("infra/prod_service-account_key.json", "*service-account*.json"),
        ("gcp_service_account.json", "*service_account*.json"),
        ("keys/serviceAccountKey.json", "*serviceaccount*.json"),
        ("myproj-firebase-adminsdk-ab12c-9876543210.json", "*firebase*adminsdk*.json"),
        ("kubeconfig", "*kubeconfig*"),
        ("prod.kubeconfig", "*kubeconfig*"),
        ("k8s/cluster-kubeconfig.yaml", "*kubeconfig*"),
        ("terraform.tfstate", "*.tfstate"),
        ("main.tfstate.backup", "*.tfstate.*"),
        ("infra/prod.tfstate.1700000000.backup", "*.tfstate.*"),
        ("terraform.tfvars", "*.tfvars"),
        ("infra/prod.tfvars", "*.tfvars"),
        ("infra/prod.tfvars.json", "*.tfvars.json"),
        (".vault-token", ".vault-token"),
        (".s3cfg", ".s3cfg"),
        # Package manager, Git, HTTP & DB credential dotfiles
        (".npmrc", ".npmrc"),
        ("packages/web/.npmrc", ".npmrc"),
        (".pypirc", ".pypirc"),
        (".netrc", ".netrc"),
        ("nginx/.htpasswd", ".htpasswd"),
        (".pgpass", ".pgpass"),
        ("db/.my.cnf", ".my.cnf"),
        (".git-credentials", ".git-credentials"),
        # Generic named credential/secret manifests
        ("credentials.json", "credentials.*"),
        ("config/credentials.yml.enc", "credentials.*"),
        ("credentials.xml", "credentials.*"),
        ("credentials.py", "credentials.*"),
        ("secrets.yaml", "secrets.*"),
        ("secrets.yml", "secrets.*"),
        ("secrets.json", "secrets.*"),
        ("SECRETS.TOML", "secrets.*"),
        # Path-based CLI credential files (`secret_paths`)
        (".aws/credentials", ".aws/credentials"),
        ("infra/.aws/credentials", ".aws/credentials"),
        ("C:\\Users\\dev\\.aws\\credentials", ".aws/credentials"),
        ("C:.aws\\credentials", ".aws/credentials"),
        (".kube/config", ".kube/config"),
        ("ci/.kube/config", ".kube/config"),
        (".docker/config.json", ".docker/config.json"),
        ("deploy/.docker/config.json", ".docker/config.json"),
        (".gem/credentials", ".gem/credentials"),
        ("home/.gem/credentials", ".gem/credentials"),
    ],
)
def test_secret_files_across_ecosystems_are_classified_as_secret_file(name: str, expected_pattern: str):
    hit = secrets.classify(name)
    assert hit.kind == "secret_file"
    assert hit.pattern == expected_pattern
    assert hit.forbidden is True
    assert hit.env is False
    assert hit.example is False
    assert hit.secret_for_model is True
    assert secrets.is_forbidden(name) is True
    assert secrets.is_secret_for_model(name) is True
    assert secrets.should_ignore_by_name(name) is True


# ---------------------------------------------------------------------------
# 4. Suspect names & non-secret false-positive guards
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "name",
    [
        "secretCipher.js",
        "secret_manager.py",
        "SecretService.java",
        "secrets-management.md",
        "extras/jwt/jwt-secret.yaml",
        "client_secret.txt",
        "credential_provider.go",
        "my-aws/credentials",
        "auth_credentials_test.ts",
    ],
)
def test_suspect_names_without_path_are_flagged_suspect_not_forbidden(name: str):
    hit = secrets.classify(name)
    assert hit.kind == "suspect_name"
    assert hit.forbidden is False
    assert hit.suspect is True
    assert hit.secret_for_model is False
    assert secrets.is_forbidden(name) is False
    assert secrets.is_suspect_name(name) is True
    assert secrets.should_ignore_by_name(name) is True


@pytest.mark.parametrize(
    "name",
    [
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
def test_regular_code_and_config_files_never_false_positive(name: str):
    hit = secrets.classify(name)
    assert hit.kind == "none"
    assert hit.forbidden is False
    assert hit.env is False
    assert hit.example is False
    assert hit.secret_for_model is False
    assert hit.suspect is False
    assert secrets.should_ignore_by_name(name) is False


# ---------------------------------------------------------------------------
# 5. Adversarial & security boundary tests (no open, symlinks, traversal, fail-closed)
# ---------------------------------------------------------------------------

def test_name_and_path_forbidden_files_and_fifos_are_never_opened(tmp_path, monkeypatch):
    rels = (
        ".env",
        "service.env",
        "tls/server.pem",
        "config/keystore.p12",
        ".ssh/id_ecdsa",
        ".pgpass",
        ".aws/credentials",
        ".kube/config",
        ".docker/config.json",
    )
    paths: list[tuple[str, Path]] = []
    for rel in rels:
        full = tmp_path / rel
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text("SECRET=never-open\n", encoding="utf-8")
        paths.append((rel, full))

    blocked = {str(p.absolute()) for _, p in paths}
    if hasattr(os, "mkfifo"):
        fifo = tmp_path / "xsecretx"
        os.mkfifo(fifo)
        blocked.add(str(fifo.absolute()))
    else:
        fifo = None

    def refuse(path):
        if isinstance(path, (str, bytes, os.PathLike)) and str(Path(os.fsdecode(path)).absolute()) in blocked:
            raise AssertionError(f"opened {path}")

    for owner, attr in ((builtins, "open"), (os, "open"), (Path, "open"), (Path, "read_bytes"), (Path, "read_text")):
        real = getattr(owner, attr)
        monkeypatch.setattr(owner, attr, lambda p, *a, _r=real, **k: refuse(p) or _r(p, *a, **k))

    for rel, full in paths:
        assert secrets.is_forbidden(rel, full) is True, rel
        # Even passing bare name alongside `full` path catches path-based secrets via `full`.
        assert secrets.is_forbidden(full.name, full) is True, rel
    if fifo is not None:
        assert secrets.is_forbidden(fifo.name, fifo) is False


def test_suspect_name_symlink_is_never_followed(tmp_path, monkeypatch):
    outside = tmp_path / "outside.txt"
    outside.write_text(f"PRIVATE={_TOKEN_B64}\n", encoding="utf-8")
    link = tmp_path / "my-secret.txt"
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("symlinks unavailable on this filesystem")

    real_open = builtins.open

    def refuse_outside(p, *a, **k):
        if isinstance(p, (str, bytes, os.PathLike)) and Path(os.fsdecode(p)).resolve(strict=False) == outside.resolve():
            raise AssertionError("symlink target outside repo was opened")
        return real_open(p, *a, **k)

    monkeypatch.setattr(builtins, "open", refuse_outside)
    hit = secrets.classify(link.name, link)
    assert hit.forbidden is False
    assert hit.kind == "none"


def test_classify_paths_rejects_traversal_and_absolute_paths(tmp_path, monkeypatch):
    project = tmp_path / "project"
    project.mkdir()
    outside_secret = tmp_path / "my-secret.txt"
    outside_secret.write_text(f"TOKEN={_TOKEN_URL}\n", encoding="utf-8")
    inside_secret = project / "inside-secret.txt"
    inside_secret.write_text(f"TOKEN={_TOKEN_URL}\n", encoding="utf-8")

    real_open = builtins.open

    def refuse_outside(p, *a, **k):
        if isinstance(p, (str, bytes, os.PathLike)) and Path(os.fsdecode(p)).resolve(strict=False) == outside_secret.resolve():
            raise AssertionError("classify_paths escaped root and opened outside file")
        return real_open(p, *a, **k)

    monkeypatch.setattr(builtins, "open", refuse_outside)
    hits = dict(
        secrets.classify_paths(
            [
                "../my-secret.txt",
                "sub/../../my-secret.txt",
                str(outside_secret),
                "inside-secret.txt",
            ],
            root=project,
        )
    )
    assert hits["../my-secret.txt"].kind == "suspect_name"
    assert hits["sub/../../my-secret.txt"].kind == "suspect_name"
    assert hits[str(outside_secret)].kind == "suspect_name"
    assert hits["inside-secret.txt"].kind == "secret_content"
    assert hits["inside-secret.txt"].forbidden is True


def test_suspect_entropy_detects_generated_tokens_and_ignores_placeholders(tmp_path):
    dirty_cases = {
        "secretCipher.js": f"const key = `-----BEGIN PRIVATE KEY-----\n{_TOKEN_B64}\n-----END PRIVATE KEY-----`;\n",
        "secret_store.go": f'const hexKey = "{_TOKEN_HEX}"\n',
        "client_secret.txt": f"API_TOKEN={_TOKEN_URL}\n",
        "jwt-secret.yaml": f"signing_key: {_TOKEN_B64}\n",
    }
    for name, body in dirty_cases.items():
        path = tmp_path / name
        path.write_text(body, encoding="utf-8")
        hit = secrets.classify(name, path)
        assert hit.kind == "secret_content", name
        assert hit.forbidden is True and hit.secret_for_model is True
        assert hit.rules == ("entropy",)

    clean_cases = {
        "secret.test.js": "login({ password: 'password123' });\n",
        "secret_config.ts": 'const apiKey = process.env.API_KEY ?? "YOUR_API_KEY_HERE_0000";\n'
                            'const url = "postgres://user:pass@localhost:5432/app";\n',
        "SecretService.java": "String token = generateSecretTokenForTheSession();\n",
        "secret_numbers.txt": "012345678901234567890123456789\n",
    }
    for name, body in clean_cases.items():
        path = tmp_path / name
        path.write_text(body, encoding="utf-8")
        hit = secrets.classify(name, path)
        assert hit.kind == "none", name
        assert hit.forbidden is False and hit.secret_for_model is False


def test_content_scanner_detects_arbitrary_configs_handles_oversize_binary_unreadable_and_errors(tmp_path, monkeypatch):
    def fake_scanner(text: str, filename: str) -> list[str]:
        if "SYNTH_SECRET_" in text or "-----BEGIN PRIVATE KEY-----" in text:
            return ["@secretlint/test-rule"]
        return []

    # 1. Arbitrary config & `.p8` key files caught by Level 2 content_scanner
    for rel, body in (
        ("config/application.yml", "api:\n  key: SYNTH_SECRET_001\n"),
        ("deploy/settings.json", '{"token": "SYNTH_SECRET_002"}\n'),
        ("AuthKey_DEMO.p8", "-----BEGIN PRIVATE KEY-----\nDEMO\n-----END PRIVATE KEY-----\n"),
    ):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        assert secrets.classify(rel, path).kind == "none"
        hit = secrets.classify(rel, path, content_scanner=fake_scanner)
        assert hit.kind == "secret_content" and hit.forbidden is True and hit.rules == ("@secretlint/test-rule",)

    # 2. Oversized file still has its first `max_scan_bytes` scanned (never silently skipped!)
    big = tmp_path / "large.yaml"
    big.write_text("token: SYNTH_SECRET_HEAD\n" + ("a" * 2048), encoding="utf-8")
    big_hit = secrets.classify(big.name, big, content_scanner=fake_scanner, max_scan_bytes=512)
    assert big_hit.kind == "secret_content" and big_hit.forbidden is True

    # 3. Binary file (NUL byte in head) is skipped cleanly
    binary = tmp_path / "blob.bin"
    binary.write_bytes(b"\x00\x01SYNTH_SECRET_BIN")
    assert secrets.classify(binary.name, binary, content_scanner=fake_scanner).kind == "none"

    # 4. Unreadable existing regular file fails closed (`unreadable`), never silent clean
    unreadable = tmp_path / "locked.yaml"
    unreadable.write_text("harmless\n", encoding="utf-8")
    real_path_open = Path.open

    def fail_locked(self, *args, **kwargs):
        if self == unreadable:
            raise PermissionError("denied")
        return real_path_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", fail_locked)
    locked_hit = secrets.classify(unreadable.name, unreadable, content_scanner=fake_scanner)
    assert locked_hit.kind == "secret_content" and locked_hit.forbidden is True and locked_hit.rules == ("unreadable",)

    # 5. Scanner errors (e.g. Secretlint Gap) propagate loudly and are never swallowed
    normal = tmp_path / "ok.yaml"
    normal.write_text("port: 8080\n", encoding="utf-8")

    def broken_scanner(_text: str, _name: str) -> list[str]:
        raise RuntimeError("scanner offline")

    with pytest.raises(RuntimeError, match="scanner offline"):
        secrets.classify(normal.name, normal, content_scanner=broken_scanner)


def test_filter_env_paths_classify_paths_and_find_env_shell():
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
    classified = {rel: hit.kind for rel, hit in secrets.classify_paths(rels)}
    assert classified == {
        ".aws/credentials": "secret_file",
        ".env": "env_secret",
        ".env.example": "env_example",
        ".kube/config": "secret_file",
        "sub/service.env": "env_secret",
        "sub/template.env": "env_example",
        "tls/server.pem": "secret_file",
    }
    shell_cmd = secrets.find_env_shell(".")
    for pat in secrets.ENV_PATTERNS:
        assert pat in shell_cmd


def test_cross_module_consistency_across_ui_source_files_and_review_guard(tmp_path):
    from daodan.core import review_guard, source_files
    from daodan.ui import packet as ui_packet

    must_block_everywhere = (
        ".env",
        ".env.local",
        ".env.example.local",
        ".env-prod",
        ".env_local",
        ".flaskenv",
        ".envrc",
        "infra/prod.tfvars",
        "serviceAccountKey.json",
        "api/service.env",
        "certs/server.pem",
        "ssh/id_ecdsa",
        "db/.pgpass",
        ".aws/credentials",
        ".kube/config",
        ".docker/config.json",
        "myproj-firebase-adminsdk-1234.json",
        "vault.kdbx",
    )
    for rel in must_block_everywhere:
        full = tmp_path / rel
        assert secrets.is_forbidden(rel) is True, rel
        assert source_files.is_forbidden(rel) is True, rel
        assert ui_packet.is_secret_path(rel) is True, rel
        assert review_guard._is_name_forbidden(full, inspect_content=False) is True, rel

    # Published env examples are forbidden to snapshot/review_guard, but public for UI ContextPacket / Compose fallback.
    for example_rel in (".env.example", ".env.local.sample", "template.env"):
        full = tmp_path / example_rel
        assert secrets.is_env_example(example_rel) is True, example_rel
        assert source_files.is_forbidden(example_rel) is True, example_rel
        assert review_guard._is_name_forbidden(full, inspect_content=False) is True, example_rel
        assert ui_packet.is_secret_path(example_rel) is False, example_rel
