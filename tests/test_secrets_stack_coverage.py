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
    return {"known_misses": {}, "causes": {}, "contexts": {}, "known_other_rules": {}, "known_placeholder_masks": [],
            "account": {}, "protocol": {}, "consumer": {}, "pending": {}, "outside_probes": {},
            "shared_ids": ["database.connection-string", "redis.uri-connection-string"]}


def miss(plan, keys, cause="gap"):
    plan["known_misses"] = dict.fromkeys(keys, cause)
    plan["causes"] = {cause: "a reviewed gap"}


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
        miss(plan, cases)
        assert audit.evaluate([fixture], plan)[2]


def test_misses_are_pinned_to_the_context_and_improvements_require_review(audit):
    plan = review()
    sample = ("demo", None, ".env", "DEMO_KEY=", "value-for-testing")
    cases, _, errors = audit.evaluate([sample], plan)
    assert errors
    miss(plan, cases)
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


def test_a_known_miss_names_a_reviewed_cause(audit):
    """A gap stays visible with its cause: a known miss without one, or a cause no miss uses, is refused."""
    sample = ("demo", None, ".env", "DEMO_KEY=", "value-for-testing")
    plan = review()
    plan["known_misses"] = {"demo/DEMO_KEY": "gap"}
    with pytest.raises(ValueError, match="cause"):
        audit.evaluate([sample], plan)
    plan["known_misses"] = ["demo/DEMO_KEY"]
    with pytest.raises(ValueError, match="cause"):
        audit.evaluate([sample], plan)
    plan["known_misses"], plan["causes"] = {}, {"gap": "a reviewed gap"}
    with pytest.raises(ValueError, match="causes without a known miss"):
        audit.evaluate([sample], plan)
    miss(plan, ["demo/DEMO_KEY"])
    cases, _, errors = audit.evaluate([sample], plan)
    assert not errors and cases["demo/DEMO_KEY"]["cause"] == "gap"


def test_a_form_the_mask_misses_makes_every_client_of_the_shared_credential_partial(audit, tmp_path):
    """A curl command proves one context: the same header in a request file is another case of the same credential,
    and its miss makes every technology of the group `partial`, with the cause in the matrix."""
    token = hashlib.sha256(b"synthetic header value").hexdigest()
    curl = (None, "curl.auth-header", "example.sh", 'curl -H "Authorization: Bearer ', token, '" https://api.invalid/')
    http = (None, None, "request.http", "GET https://api.invalid/\nAuthorization: Bearer ", token, "", "bearer/request.http")
    group, context = "protocol/example.sh/curl.auth-header", "protocol/bearer/request.http"
    plan = review()
    assert audit.evaluate([curl, http], plan)[2]
    miss(plan, [context], "header-outside-curl")
    cases, direct, errors = audit.evaluate([curl, http], plan)
    assert not errors
    plan["protocol"][group] = ["client"]
    plan["contexts"][group] = [context]
    rows = audit.classify({"client": {}}, cases, direct, plan)
    assert rows["client"] == {"status": "partial", "cases": [group, context], "group": group}
    rows["client"].update(type="saas", controls=audit.controls("client", {"name": "Client"}))
    path = tmp_path / "matrix.csv"
    audit.write_matrix({"cases": cases, "technologies": rows}, path)
    row, = csv.DictReader(path.read_text(encoding="utf-8").splitlines())
    assert (row["status"], row["group"], row["gap_causes"]) == ("partial", group, "header-outside-curl")
    assert token not in path.read_text(encoding="utf-8")
    plan["contexts"].clear()
    with pytest.raises(ValueError, match="unassigned"):
        audit.classify({"client": {}}, cases, direct, plan)


def test_a_group_member_keeps_its_group_and_its_own_missed_form(audit):
    """MariaDB holds the MySQL URL and its own image's root password: both count, and the miss stays visible. A
    technology with cases of its own is still never a consumer or pending."""
    url = next(row for row in audit.probes() if row[:2] == ("mysql", "database.connection-string"))
    own = ("client", None, ".env", "DEMO_KEY=", "value-for-testing")
    plan = review()
    miss(plan, ["client/DEMO_KEY"])
    cases, direct, errors = audit.evaluate([url, own], plan)
    assert not errors
    plan["protocol"]["mysql/URL"] = ["client"]
    rows = audit.classify({"mysql": {}, "client": {}}, cases, direct, plan)
    assert rows["client"] == {"status": "partial", "cases": ["client/DEMO_KEY", "mysql/URL"], "group": "mysql/URL"}
    assert rows["mysql"] == {"status": "protocol", "cases": ["mysql/URL"]}
    plan["protocol"].clear()
    plan["consumer"]["saas"] = ["client"]
    with pytest.raises(ValueError, match="multiple"):
        audit.classify({"mysql": {}, "client": {"type": "saas"}}, cases, direct, plan)


def test_a_context_belongs_to_the_shared_credential_it_extends(audit):
    """Another technology's case is never lent to a group as one more form of the group's credential."""
    url = next(row for row in audit.probes() if row[:2] == ("mysql", "database.connection-string"))
    pat = next(row for row in audit.probes() if row[1] == "github.pat")
    plan = review()
    cases, direct, errors = audit.evaluate([url, pat], plan)
    assert not errors
    inventory = {"mysql": {}, "github": {}, "client": {}}
    plan["protocol"]["mysql/URL"] = ["client"]
    plan["contexts"]["mysql/URL"] = ["github/TOKEN/github.pat"]
    with pytest.raises(ValueError, match="not a case of the shared credential"):
        audit.classify(inventory, cases, direct, plan)
    plan["contexts"] = {"github/TOKEN/github.pat": ["mysql/URL"]}
    with pytest.raises(ValueError, match="contexts of no shared credential"):
        audit.classify(inventory, cases, direct, plan)


def test_another_issuers_partial_mask_is_a_reviewed_diagnostic_never_coverage(audit):
    """Apollo.io's rule masks part of an Apollo GraphOS key: the label is reviewed, and the case stays a gap."""
    key = "service:shop-graph:" + hashlib.sha256(b"synthetic graph key").hexdigest()[:22]
    fixture = ("apollo-server", None, ".env", "APOLLO_KEY=", key)
    plan = review()
    miss(plan, ["apollo-server/APOLLO_KEY"], "shape-not-known")
    cases, direct, errors = audit.evaluate([fixture], plan)
    assert errors == ["review changed additional rules for apollo-server/APOLLO_KEY"]
    plan["known_other_rules"]["apollo-server/APOLLO_KEY"] = ["apollo.api-key"]
    cases, direct, errors = audit.evaluate([fixture], plan)
    assert not errors and not cases["apollo-server/APOLLO_KEY"]["passed"]
    assert audit.classify({"apollo-server": {}}, cases, direct, plan)["apollo-server"]["status"] == "missed"


def test_a_pass_by_another_issuers_rule_beside_a_miss_is_missed_never_partial(audit):
    """dotenv's `DOTENV_KEY` is masked whole by Cursor's `cursor.integrations`, a reviewed diagnostic, and no rule reads
    the key dotenvx writes to `.env.keys`: no case passes with an intended ID, so dotenv is `missed`, its diagnostic
    still in the case. One pass with its intended ID beside the same miss is `partial`."""
    fixtures = [row for row in audit.probes() if row[0] == "dotenv"]
    plan = review()
    miss(plan, ["dotenv/.env.keys"], "shape-not-known")
    plan["known_other_rules"]["dotenv/DOTENV_KEY"] = ["cursor.integrations"]
    cases, direct, errors = audit.evaluate(fixtures, plan)
    diagnostic = cases["dotenv/DOTENV_KEY"]
    assert not errors and len(cases) == 2 and not cases["dotenv/.env.keys"]["passed"]
    assert diagnostic["passed"] and not diagnostic["id"] and diagnostic["hits"] == ["cursor.integrations"]
    assert audit.classify({"dotenv": {}}, cases, direct, plan)["dotenv"]["status"] == "missed"
    covered = {**cases, "dotenv/DOTENV_KEY": {**diagnostic, "id": "cursor.integrations"}}
    assert audit.classify({"dotenv": {}}, covered, direct, plan)["dotenv"]["status"] == "partial"


def test_a_users_application_default_credentials_file_holds_what_google_auth_reads(audit):
    """A declared gap needs the documented shape as much as a declared coverage: google-auth refuses an authorized_user
    file without refresh_token, client_id and client_secret, and the shipped rule masks that whole file."""
    fixture = next(row for row in audit.probes() if row[2].endswith("application_default_credentials.json"))
    info = json.loads("".join(fixture[3:6]))
    assert info["type"] == "authorized_user" and {"refresh_token", "client_id", "client_secret"} <= info.keys()
    _, key, result = audit.run_case(*fixture)
    assert (key, result["id"], result["passed"]) == (
        "gcp/application_default_credentials.json", "gcp.application-default-credentials", True)


def test_a_rule_that_misreads_a_context_and_masks_its_placeholder_is_a_reviewed_diagnostic(audit):
    """`jdbc.credentials` reads Azure's `host:1433;…;user=demo@srv` as `user:password@host`: Titus `kingfisher.jdbc.1`
    masks the server, the port, the database and the user, also when a placeholder stands for the password, which
    `kingfisher.jdbc.3` masks. The case stays a gap, the label and the masked placeholder are reviewed, and each change
    of either needs review. SQL Server's own URL, whose password `kingfisher.jdbc.3` masks alone, keeps its
    placeholder."""
    fixture = next(row for row in audit.probes() if row[0] == "azure.sql" and row[-1] == "jdbc")
    plan = review()
    miss(plan, ["azure.sql/jdbc"], "url-misread")
    plan["known_other_rules"]["azure.sql/jdbc"] = ["jdbc.credentials"]
    assert audit.evaluate([fixture], plan)[2] == ["review changed placeholder result for azure.sql/jdbc"]
    plan["known_placeholder_masks"] = ["azure.sql/jdbc"]
    cases, _, errors = audit.evaluate([fixture], plan)
    case = cases["azure.sql/jdbc"]
    assert not errors and not case["passed"] and not case["placeholder_kept"] and not case["exact_mask"]
    kept = next(row for row in audit.probes() if row[0] == "mssql" and row[-1] == "jdbc")
    plan["known_placeholder_masks"] = ["azure.sql/jdbc", "mssql/jdbc"]
    assert audit.evaluate([fixture, kept], plan)[2] == ["review changed placeholder result for mssql/jdbc"]


def test_a_documented_form_left_out_of_the_probes_names_its_reason_in_the_matrix(audit, tmp_path):
    """A consumer whose documented form is a chosen password in code stays a consumer, and its row says why the form
    is not probed. A technology with cases keeps the status they prove, and a reason for an unknown ID is refused."""
    url = next(row for row in audit.probes() if row[:2] == ("mysql", "database.connection-string"))
    plan = review()
    cases, direct, errors = audit.evaluate([url], plan)
    assert not errors
    plan["consumer"]["orm"] = ["client"]
    plan["outside_probes"] = {"client": "a chosen password in code", "mysql": "a form in code"}
    rows = audit.classify({"client": {"type": "orm"}, "mysql": {"type": "db"}}, cases, direct, plan)
    assert rows["client"] == {"status": "consumer", "cases": [], "outside": "a chosen password in code"}
    assert rows["mysql"] == {"status": "protocol", "cases": ["mysql/URL"], "outside": "a form in code"}
    for tech, rule in {"client": {"type": "orm", "name": "Client"}, "mysql": {"type": "db", "name": "MySQL"}}.items():
        rows[tech].update(type=rule["type"], controls=audit.controls(tech, rule))
    path = tmp_path / "matrix.csv"
    audit.write_matrix({"cases": cases, "technologies": rows}, path)
    matrix = {row["technology"]: row for row in csv.DictReader(path.read_text(encoding="utf-8").splitlines())}
    assert (matrix["client"]["status"], matrix["client"]["outside_probes"]) == ("consumer", "a chosen password in code")
    assert url[4] not in path.read_text(encoding="utf-8")
    for outside, message in (({"renamed": "a reason"}, "outside_probes of no technology"),
                             ({"client": " "}, "outside_probes without a reason")):
        plan["outside_probes"] = outside
        with pytest.raises(ValueError, match=message):
            audit.classify({"client": {"type": "orm"}, "mysql": {"type": "db"}}, cases, direct, plan)
