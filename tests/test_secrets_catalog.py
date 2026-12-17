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


def test_second_opinion_intake_counts_missing_providers_by_project_without_values(tmp_path, monkeypatch):
    import importlib.util
    import sys
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "benchmarks" / "secret-detection" / "report.py"
    spec = importlib.util.spec_from_file_location("secret_report", path)
    report = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(report)
    monkeypatch.setattr(report, "HERE", tmp_path)
    case = tmp_path / "synthetic"
    case.mkdir()
    raw = {"trufflehog": [{"file": "a", "line": line, "rule": "Example", "sha256": str(line)} for line in (1, 2)],
           "daodan": [{"file": "a", "line": 3, "rule": "fixture.key", "sha256": "3"}]}
    labels = {f"synthetic:a:{line}:{line}": {"label": "provider_token"} for line in (1, 2, 3)}
    (case / "secrets.json").write_text(json.dumps(raw), encoding="utf-8")
    (tmp_path / "labels.json").write_text(json.dumps(labels), encoding="utf-8")
    intake, summary = tmp_path / "intake.json", tmp_path / "summary.json"
    monkeypatch.setattr(sys, "argv", ["report.py", str(tmp_path), "--intake", str(intake), "--out", str(summary)])
    assert report.main() == 0
    assert json.loads(intake.read_text()) == {"trufflehog:Example": 1}
    counts = json.loads(summary.read_text())["by_label"]["provider_token"]
    assert counts["missed_by_canary"] == 3 and counts["missed_by_daodan"] == 2


def test_failed_intake_preserves_the_shipped_file(tmp_path, monkeypatch):
    target = tmp_path / "secret-patterns.json"
    target.write_bytes(b"previous")
    monkeypatch.setattr(patterns, "RULES", target)
    monkeypatch.setattr(patterns, "files", lambda *_: [])
    monkeypatch.setattr(patterns, "READERS", {name: lambda _: [] for name in patterns.SOURCES})
    with pytest.raises(ValueError):
        patterns.build()
    assert target.read_bytes() == b"previous"


@pytest.mark.parametrize("kind, prefix, length", [
    ("shopify.shared-secret", "shpss_", 32),
    ("shopify.access-token", "shpat_", 32),
    ("vercel.personal-access-token", "vcp_", 56),
    ("vercel.app-refresh-token", "vcr_", 56),
    ("cloudflare.api-token", "cfut_", 48),
])
def test_combined_upstream_patterns_keep_only_the_specific_identity(scanner, kind, prefix, length):
    token = prefix + "abcdef12" * (length // 8)
    assert scanner.findings(token) == [engine.Finding(kind, 0, len(token))]


def test_an_original_rule_can_mask_the_whole_match_even_with_capturing_groups():
    rule = {"id": "test", "regex": "key=([a-z]+)", "secretGroup": 0}
    assert patterns.engine_rule(rule, "daodan")["take"] == 0


def test_intake_diff_lists_retired_and_changed_origins_even_when_the_matcher_is_unchanged():
    old = {"keep": [], "drop": [], "change": [{"from": ["a:key"]}]}
    new = {"keep": [], "add": [], "change": [{"from": ["b:key"]}]}
    assert patterns._changes(old, new) == {"added": ["add"], "removed": ["drop"], "changed": ["change"]}


def test_attribution_only_replaces_the_same_interval_and_ignores_rule_order():
    specific = engine.Rule("named", r"key=(abcd)", 1, prefer_over="generic")
    generic = engine.Rule("generic", r"abcd|bc", 0)
    nested = engine.Rule("nested", r"bc", 0)
    for order in ([specific, generic, nested], [generic, nested, specific]):
        result = engine.Engine(order).findings("key=abcd abcd")
        assert set(result) == {engine.Finding("named", 4, 8), engine.Finding("generic", 9, 13),
                               engine.Finding("nested", 5, 7), engine.Finding("nested", 10, 12)}


def test_preference_cannot_remove_all_labels_or_point_to_unknown_ids():
    rule = engine.Rule("one", r"abc", prefer_over="two")
    for rules in ([rule], [rule, engine.Rule("two", r"abc", prefer_over="one")],
                  [engine.Rule("one", r"abc", prefer_over="one")]):
        with pytest.raises(engine.Refused, match="attribution target"):
            engine.Engine(rules)


@pytest.mark.parametrize("key, expected, mode, start, size", [
    ("PAYSTACK_SECRET_KEY", "paystack.secret-key", "test", "", 40),
    ("PAYSTACK_SECRET_KEY", "paystack.secret-key", "live", "", 40),
    ("CLERK_SECRET_KEY", "clerk.secret-key", "test", "", 32),
    ("MAGIC_SECRET_KEY", "magic.secret-key", "live", "", 36),
    ("WORKOS_API_KEY", "workos.production-api-key", "live", "a2V5Xz", 69),
])
def test_named_keys_keep_only_the_specific_provider_on_the_same_span(scanner, key, expected, mode, start, size):
    import hashlib

    from daodan.core import secret_mask

    value = "sk_" + mode + "_" + start + hashlib.sha512(key.encode()).hexdigest()[:size]
    prefix = f'π\n{key}="'
    text = prefix + value + '"\nSTRIPE_SECRET_KEY=' + value
    assert set(scanner.findings(text, ".env")) == {
        engine.Finding(expected, len(prefix), len(prefix) + len(value)),
        engine.Finding("stripe.access-token", len(text) - len(value), len(text))}
    assert secret_mask.masked(text, ".env")["text"] == text.replace(value, "*" * len(value))
    raw = catalog.scanner(by_origin=True).findings(prefix + value + '"', ".env")
    assert any(hit.rule.startswith("secretlint:stripe") for hit in raw)


def test_paystack_needs_specific_context_and_a_secret_key(scanner):
    for name in ("OTHER_PAYSTACK_SECRET_KEY", "PAYSTACK_SECRET_KEY_BACKUP", "API_KEY", "STRIPE_SECRET_KEY"):
        assert not any(hit.rule == "paystack.secret-key" for hit in scanner.findings(name + "=sk_live_" + "b1" * 20))
    for value in ("pk_test_" + "b1" * 20, "${PAYSTACK_SECRET_KEY}", "sk_test_" + "f" * 41):
        assert not any(hit.rule == "paystack.secret-key" for hit in scanner.findings("PAYSTACK_SECRET_KEY=" + value))


@pytest.mark.parametrize("target", [[], "unknown.key", None])
def test_unknown_or_malformed_override_fails_at_intake(target):
    register = patterns.load()
    register["overrides"]["daodan:paystack-secret-key"] = {"prefer_over": target}
    with pytest.raises(ValueError, match="unknown attribution target"):
        patterns._validate(register)


@pytest.mark.parametrize("key, expected, other, displaced, prefix, length", [
    ("UPSTASH_KAFKA_REST_PASSWORD", "dotenv.password", "UPSTASH_REDIS_REST_TOKEN", "upstash-redis.rest-token", "", 32),
    ("YANDEX_API_KEY", "yandex.api-key", "TWITTER_API_SECRET", "twitter.x-secret-key", "AQVN", 35),
])
def test_narrow_settings_keep_redis_and_twitter_on_their_own_assignments(
        scanner, key, expected, other, displaced, prefix, length):
    import hashlib

    value = prefix + hashlib.sha256(key.encode()).hexdigest()[:length]
    assert scanner.findings(key + "=" + value, ".env") == [engine.Finding(expected, len(key) + 1, len(key + "=" + value))]
    assert displaced in {hit.rule for hit in scanner.findings(other + "=" + value, ".env")}
