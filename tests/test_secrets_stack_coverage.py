"""Contract for the stack-to-credential benchmark. Only synthetic strings reach the real mask."""
import csv
import hashlib
import json
from pathlib import Path

import pytest


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "benchmarks" / "secret-detection"))
    import stack_coverage
    return stack_coverage


def review():
    return {"known_misses": [], "known_other_rules": {}, "account": {}, "protocol": {}, "consumer": {}, "pending": {},
            "shared_ids": ["database.connection-string", "redis.uri-connection-string"]}


def test_one_exact_case_can_serve_several_ids_without_leaking_its_contents(audit, tmp_path):
    fixture = next(row for row in audit.probes() if row[1] == "github.pat")
    inventory = {name: {"type": "saas", "name": name} for name in ("github", "client", "other")}
    plan = review()
    cases, direct, errors = audit.evaluate([fixture], plan)
    assert not errors
    key, = cases
    plan["account"][key] = ["client"]
    plan["pending"]["saas"] = ["other"]
    rows = audit.classify(inventory, cases, direct, plan)
    assert len(cases) == 1 and rows["client"]["cases"] == rows["github"]["cases"]
    assert rows["github"]["status"] == "direct" and rows["client"]["status"] == "account"
    assert rows["other"] == {"status": "pending", "cases": []}
    for tech, rule in inventory.items():
        rows[tech].update(type=rule["type"], controls=audit.controls(tech, rule))
    report = {"cases": cases, "technologies": rows}
    path = tmp_path / "matrix.csv"
    audit.write_matrix(report, path)
    data = path.read_text(encoding="utf-8")
    assert len(list(csv.DictReader(data.splitlines()))) == 3
    for value in (fixture[4], hashlib.sha256(b"github").hexdigest()[:32]):
        assert value not in data and value not in json.dumps(report)


def test_wrong_rule_or_partial_mask_cannot_be_accepted_as_a_known_miss(audit):
    _, _, name, prefix, value = next(row for row in audit.probes() if row[1] == "github.pat")
    for identity, suffix in (("github.oauth", ""), ("github.pat", "!")):
        fixture = ("github", identity, name, prefix, value + suffix)
        plan = review()
        cases, _, errors = audit.evaluate([fixture], plan)
        assert errors
        plan["known_misses"] = list(cases)
        assert audit.evaluate([fixture], plan)[2]


def test_misses_are_pinned_to_the_context_and_improvements_require_review(audit):
    plan = review()
    sample = ("demo", None, ".env", "DEMO_KEY=", "value-for-testing")
    cases, _, errors = audit.evaluate([sample], plan)
    assert errors
    plan["known_misses"] = list(cases)
    assert not audit.evaluate([sample], plan)[2]
    assert audit.evaluate([], plan)[2]
    token = next(row[4] for row in audit.probes() if row[1] == "github.pat")
    assert audit.evaluate([(*sample[:4], token)], plan)[2]
    with pytest.raises(ValueError, match="duplicate probe"):
        audit.evaluate([sample, sample], plan)


def test_every_technology_has_exactly_one_disposition_and_a_valid_reference(audit):
    inventory = {"client": {"type": "saas"}}
    plan = review()
    with pytest.raises(ValueError, match="obsolete"):
        audit.classify(inventory, {}, {}, plan)
    plan["pending"]["saas"] = ["client", "client"]
    with pytest.raises(ValueError, match="multiple"):
        audit.classify(inventory, {}, {}, plan)
    plan["pending"].clear()
    plan["account"]["unknown"] = ["client"]
    with pytest.raises(ValueError, match="shared credential"):
        audit.classify(inventory, {}, {}, plan)


def test_incidental_match_is_reported_separately_from_intended_coverage(audit):
    _, _, name, prefix, value = next(row for row in audit.probes() if row[1] == "github.pat")
    fixture = ("demo", None, name, prefix, value)
    plan = review()
    assert audit.evaluate([fixture], plan)[2]
    plan["known_other_rules"]["demo/TOKEN"] = ["github.pat"]
    cases, direct, errors = audit.evaluate([fixture], plan)
    assert not errors
    rows = audit.classify({"demo": {}}, cases, direct, plan)
    assert rows["demo"]["status"] == "other_rule"


def test_additional_labels_need_review_even_with_the_expected_id_and_mask(audit):
    fixture = next(row for row in audit.probes() if row[0] == "monday")
    plan = review()
    cases, _, errors = audit.evaluate([fixture], plan)
    key, = cases
    assert cases[key]["passed"] and errors
    plan["known_other_rules"][key] = ["jwt.token"]
    assert not audit.evaluate([fixture], plan)[2]
    assert audit.evaluate([], plan)[2]


def test_repeated_or_renamed_bundled_ids_cannot_pass_as_the_registry(audit, monkeypatch):
    entries = json.loads((audit.ROOT / "daodan/data/service-registry.json").read_text(encoding="utf-8"))["entries"]
    ids = [{"tech": row["id"]} for row in entries if "stack-analyser" in row["from"]]
    monkeypatch.setattr(audit.stack_analyser, "catalogue", lambda: ids)
    assert len(audit.inventory()) == len(ids)
    ids.append(ids[0])
    with pytest.raises(ValueError, match="disagree"):
        audit.inventory()
    ids.pop()
    ids[0] = {"tech": "renamed-for-test"}
    with pytest.raises(ValueError, match="disagree"):
        audit.inventory()


def test_a_shared_protocol_case_never_makes_a_technology_direct(audit):
    """A database URL names a protocol, not an issuer: PostgreSQL with a URL and a setting is a setting, Redis with
    only a URL is a protocol, and a provider-specific case still makes the technology direct."""
    fixtures = {row[1]: row for row in audit.probes()
                if row[1] in ("redis.uri-connection-string", "dotenv.password", "github.pat")}
    url, setting, pat = fixtures["redis.uri-connection-string"], fixtures["dotenv.password"], fixtures["github.pat"]
    plan = review()
    rows = []
    for tech, chosen in (("postgresql", [url, setting]), ("redis", [url]), ("github", [url, pat])):
        cases, direct, errors = audit.evaluate([(tech, *row[1:]) for row in chosen], plan)
        assert not errors
        rows.append(audit.classify({tech: {}}, cases, direct, plan)[tech]["status"])
    assert rows == ["setting", "protocol", "direct"]


def test_a_named_setting_under_a_technology_id_is_a_setting_not_direct(audit):
    """`rails.master-key` reads only RAILS_MASTER_KEY in an environment file and `maven.server-password` only
    `settings.xml`: every variant is path-scoped, so the case names a setting and establishes no token shape."""
    fixtures = {row[1]: row for row in audit.probes()
                if row[1] in ("rails.master-key", "maven.server-password", "github.pat")}
    plan = review()
    rows = []
    for tech, chosen in (("rails", ["rails.master-key"]), ("maven", ["maven.server-password"]),
                         ("github", ["github.pat", "rails.master-key"])):
        cases, direct, errors = audit.evaluate([(tech, *fixtures[key][1:]) for key in chosen], plan)
        assert not errors
        rows.append(audit.classify({tech: {}}, cases, direct, plan)[tech]["status"])
    assert rows == ["setting", "setting", "direct"]
    rules = audit.catalog.read()["rules"]
    assert audit.setting("dotenv.password", rules) and audit.setting("rails.master-key", rules)
    assert not audit.setting("github.pat", rules) and not audit.setting("npm.token", rules)  # npm: a shape and .npmrc
