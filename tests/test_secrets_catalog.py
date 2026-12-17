"""Contract of the canonical catalog and its intake. Only synthetic credentials."""
from __future__ import annotations

import json

import pytest

from daodan.secrets import catalog, engine, patterns


@pytest.fixture(scope="module")
def scanner():
    return catalog.scanner()


@pytest.mark.parametrize("prefix, kind", [
    ("ghp", "github.pat"), ("gho", "github.oauth"), ("ghu", "github.app-token"),
    ("ghs", "github.app-token"), ("ghr", "github.refresh-token"), ("npm", "npm.token"),
])
def test_one_finding_per_identity_and_range(scanner, prefix, kind):
    token = prefix + "_" + "a1B2" * 9
    text = "é " + token + "," + token
    assert scanner.findings(text) == [engine.Finding(kind, 2, 42), engine.Finding(kind, 43, 83)]


def test_a_shared_matcher_keeps_both_origins_and_other_variants_stay_separate():
    variants = catalog.read()["rules"]["github.pat"]
    assert sum(set(v["from"]) == {"betterleaks:github-pat", "gitleaks:github-pat"} for v in variants) == 1
    assert any("secretlint:github#1.ghp" in v["from"] for v in variants)


def test_deduplication_respects_execution_constraints():
    register = patterns.load()
    register.update(identities={"fixture.key": ["betterleaks:key", "titus:key", "daodan:key"]}, overrides={})
    row = {"expression": r"token=(\w+)", "take": 1, "keywords": ["token="]}
    taken = {"betterleaks": [dict(row, name="betterleaks:key")], "titus": [dict(row, name="titus:key")],
             "daodan": [dict(row, name="daodan:key", path=r"\.cfg\z")]}
    data = patterns.engine_rules(taken, register)
    shared, scoped = data["rules"]["fixture.key"]
    assert shared["from"] == ["betterleaks:key", "titus:key"] and scoped["from"] == ["daodan:key"]
    with pytest.raises(ValueError, match="missing candidate"):
        patterns.engine_rules(dict(taken, daodan=[]), register)
    with pytest.raises(ValueError, match="duplicate assignment"):
        patterns.engine_rules(taken, dict(register, identities={"a": ["titus:key"], "b": ["titus:key"]}))
    with pytest.raises(ValueError, match="assign an identity"):
        patterns.engine_rules(taken, dict(register, identities={"a": ["titus:key"]}))


def test_a_corrupted_or_empty_catalog_cannot_disable_masking(tmp_path):
    path = tmp_path / "empty.json"
    data = {"schema": catalog.SCHEMA, "rules": {}, "placeholders": {"matches": [], "contains": []}}
    path.write_text(json.dumps(dict(data, sha256=catalog.digest(data))), encoding="utf-8")
    with pytest.raises(ValueError, match="nonempty"):
        catalog.scanner(path)


def test_intake_reports_unreviewed_and_unsupported_candidates():
    report = {}
    raw = [{"id": "future", "regex": "other_[0-9]{10}"}, {"id": "file", "path": "file"}]
    assert patterns.entries({"gitleaks": {"except": {}}}, "gitleaks", raw, report=report) == []
    assert report["gitleaks:future"] == "pending comparison"
    assert report["gitleaks:file"].startswith("unsupported:")


def test_placeholder_boolean_inside_a_connection_string_does_not_hide_the_password(scanner):
    uri = "mysql://alice:" + "Q9wV2mZ8" + "@db.internal:3306/shop?useSSL=false"
    assert engine.Finding("database.connection-string", 0, len(uri)) in scanner.findings(uri)


def test_the_port_and_the_private_key_header_are_not_the_secret(scanner):
    uri = "https://alice:" + "Q9w%40V2mZ8" + "@db.internal:8443/path"
    assert engine.Finding("uri.credentials", 0, len(uri)) in scanner.findings(uri)
    block = ("-----BEGIN RSA PRIVATE KEY-----\nProc-Type: 4,ENCRYPTED\nDEK-Info: AES-256-CBC,01234567\n\n"
             + "Q9wV2mZ8" * 6 + "\n-----END RSA PRIVATE KEY-----")
    assert engine.Finding("private-key.pem", 0, len(block)) in scanner.findings(block)
