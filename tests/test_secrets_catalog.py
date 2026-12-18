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


def _captures(expression):
    """Each capture of `expression` (read by `translate`, Python's parser after RE2's syntax): `constant` when it
    holds only literal characters, `repeated` inside a quantifier that can repeat it (it keeps one iteration), else
    `value`. Raises `translate.Refused` for an expression Python's parser does not read."""
    from re import _constants as sre

    from daodan.secrets import translate

    def constant(items):
        return all(op is sre.LITERAL or op is sre.SUBPATTERN and constant(value[3])
                   or op is sre.BRANCH and all(constant(branch) for branch in value[1]) for op, value in items)

    kinds = {}

    def walk(items, repeated):
        for op, value in items:
            if op is sre.SUBPATTERN:
                if value[0] is not None:
                    kinds[value[0]] = "repeated" if repeated else "constant" if constant(value[3]) else "value"
                walk(value[3], repeated)
            elif op in (sre.MAX_REPEAT, sre.MIN_REPEAT):
                walk(value[2], repeated or value[1] > 1)
            elif op is sre.BRANCH:
                for branch in value[1]:
                    walk(branch, repeated)
    tree = translate._parsed(expression)
    walk(tree, False)
    return kinds, tree.state.groupdict


def test_no_variant_masks_a_constant_or_one_iteration_instead_of_the_credential():
    """`first` (Betterleaks's choice) takes the first group with text: a capture of literal markers (`jwt-base64`)
    or inside a repetition (`microsoft-teams-webhook`) is a fragment, and the rest of the credential would go out."""
    from daodan.secrets import translate

    wrong, unread = [], set()
    for name, variants in catalog.read()["rules"].items():
        for variant in variants:
            try:
                kinds, names = _captures(variant["expression"])
            except translate.Refused:  # `\p{…}`: Secretlint's, whose secret is its named group, compared with it
                unread.add((variant["from"][0].split(":")[0], variant["take"] in engine.TAKES))
                continue
            take = names.get(variant["take"], variant["take"])
            if take == "first":
                chosen = next((number for number in sorted(kinds) if kinds[number] == "value"), None)
                if any(kinds[number] != "value" for number in sorted(kinds) if chosen is None or number < chosen):
                    wrong.append((name, variant["from"]))
            elif type(take) is int and take and kinds.get(take) != "value":
                wrong.append((name, variant["from"]))
    assert wrong == []
    assert unread <= {("secretlint", False)}  # only explicit groups go unread


def test_an_encoded_token_and_a_webhook_are_masked_whole(scanner):
    import base64
    import hashlib

    def b64url(text):
        return base64.urlsafe_b64encode(text.encode()).decode().rstrip("=")

    signature = b64url(hashlib.sha256(b"synthetic signature").hexdigest())
    jwt = b64url('{"alg":"HS256","typ":"JWT"}') + "." + b64url('{"sub":"svc","iat":1716239022}') + "." + signature
    encoded = base64.b64encode(jwt.encode()).decode()
    manifest = f"apiVersion: v1\nkind: Secret\ndata:\n  token: {encoded}\n"
    assert {(f.start, f.end) for f in scanner.findings(manifest, "k8s/secret.yaml")} == {
        (manifest.index(encoded), manifest.index(encoded) + len(encoded))}
    part = hashlib.sha256(b"teams").hexdigest()
    guid = "-".join((part[:8], part[8:12], part[12:16], part[16:20], part[20:32]))
    url = (f"https://contoso.webhook.office.com/webhookb2/{guid}@{guid}/IncomingWebhook/{part[:32]}/{guid}")
    assert all((f.start, f.end) == (0, len(url)) for f in scanner.findings(url))


@pytest.mark.parametrize("first, second", [("username", "password"), ("password", "username")])
def test_gradle_credentials_mask_the_password_in_either_order(scanner, first, second):
    import hashlib

    values = {"username": "deployer", "password": hashlib.sha256(b"gradle").hexdigest()[:20]}
    text = (f"credentials {{\n    {first} '{values[first]}'\n    {second} '{values[second]}'\n}}\n")
    spans = [(f.start, f.end) for f in scanner.findings(text, "build.gradle") if f.rule == "gradle.credentials"]
    where = text.index(values["password"])
    assert any(start <= where and where + len(values["password"]) <= end for start, end in spans)


def _hex(seed: str, size: int) -> str:
    import hashlib

    return hashlib.sha256(seed.encode()).hexdigest()[:size]


GOOGLE_KEY = "AI" + "za" + _hex("synthetic google api key", 35)


@pytest.mark.parametrize("name, before, after", [
    ("GoogleService-Info.plist", "<key>API_KEY</key>\n\t<string>", "</string>\n"),  # kotlinconf, 17 December 2026
    ("res/values/strings.xml", '<string name="google_api_key">', "</string>"),
    ("README.md", "(", ")"),
    (".env", "GOOGLE_API_KEY=", "\n"),
    ("index.html", '<script src="https://maps.googleapis.com/maps/api/js?key=', '&callback=init"></script>'),
    ("keys.csv", "maps,", ",prod\n"),
])
def test_a_google_api_key_is_masked_whatever_closes_it(scanner, name, before, after):
    """Betterleaks's `gcp-api-key` ends a key only at a quote, a space or `;`; Titus's `np.google.5`, taken after the
    17 December review, ends it at any character a key does not hold."""
    from daodan.core import secret_mask

    text = "π" + before + GOOGLE_KEY + after
    start = len("π" + before)
    assert engine.Finding("gcp.api-key", start, start + len(GOOGLE_KEY)) in scanner.findings(text, name)
    assert secret_mask.masked(text, name)["text"] == text.replace(GOOGLE_KEY, "*" * len(GOOGLE_KEY))


@pytest.mark.parametrize("text", [f"<string>{GOOGLE_KEY}x</string>", f"key={GOOGLE_KEY}-1", "AIza" + "_" * 35 + "1"])
def test_what_only_starts_like_a_google_api_key_is_left_alone(scanner, text):
    assert not any(hit.rule == "gcp.api-key" for hit in scanner.findings(text, "GoogleService-Info.plist"))


@pytest.mark.parametrize("last", ["=", "-", "+", "/"])
def test_an_authress_key_is_masked_to_its_last_character(scanner, last):
    """Betterleaks's rule ends at `\\b`, before a trailing `=`, `-`, `+` or `/` of the key (Authress's published shape
    ends in `[a-zA-Z0-9+/_=-]{30,120}`); Gitleaks's, taken after the 17 December review, ends at the delimiter.
    Authress's SDKs split the key into four parts at `.`."""
    from daodan.core import secret_mask

    key = "sc_" + _hex("account", 10) + "." + _hex("key", 5) + ".acc_" + _hex("client", 16) + "." + _hex("private", 43) + last
    text = f'AUTHRESS_KEY="{key}"\n'
    found = [hit for hit in scanner.findings(text, ".env") if hit.rule == "authress.service-client-access-key"]
    assert engine.Finding("authress.service-client-access-key", 14, 14 + len(key)) in found
    assert secret_mask.masked(text, ".env")["text"] == text.replace(key, "*" * len(key))


def test_every_generated_token_ends_at_markup():
    """Rules 26 and 41: every unique token Betterleaks's generator closes with `secretSuffix` is taken with the suffix
    widened by `<>&,)]}` and `:[{#@`; its name-bound rules keep it. A pin whose generator writes another suffix leaves
    the tokens narrow and fails here: `patterns.SUFFIXES` then gets the new suffix, measured again."""
    from daodan.secrets import translate

    narrow = translate.re2("x" + patterns.SUFFIXES["betterleaks"][0])[1:]
    wide = translate.re2("x" + patterns.SUFFIXES["betterleaks"][1])[1:]
    tokens = [variant["expression"] for variants in catalog.read()["rules"].values() for variant in variants
              if any(origin.startswith(("betterleaks:", "gitleaks:")) for origin in variant["from"])
              and variant["expression"].startswith(patterns.UNIQUE_TOKEN)]
    assert not [expression for expression in tokens if expression.endswith(narrow)]
    assert sum(expression.endswith(wide) for expression in tokens) >= 120


@pytest.mark.parametrize("before, after", [("<key>", "</key>"), ("?token=", "&page=2"), ("[", ", 2]"), ("f(", ")"),
                                           ("{k: ", "}"), ("<", ">"), ("curl -u ", ": https://api.example.com"),
                                           ("", "@example.com"), ("?token=", "#top"), ("", "[1]"),
                                           ("", "{}")])
def test_a_generated_token_closed_by_markup_is_masked_exactly(scanner, before, after):
    from daodan.core import secret_mask

    token = "pul-" + _hex("pulumi", 40)
    text = before + token + after
    assert engine.Finding("pulumi.api-token", len(before), len(before) + len(token)) in scanner.findings(text)
    assert secret_mask.masked(text, "notes.txt")["text"] == before + "*" * len(token) + after


def test_a_kubernetes_secret_holding_a_base64_rsa_key_is_masked(scanner):
    """Secretlint's private key rule reads no base64 block (`bank-of-anthos`); Titus's `np.pem.2` reads the base64 of
    the RSA, DSA and EC labels."""
    import base64

    pem = ("-----BEGIN " + "RSA PRIVATE KEY-----\n" + (_hex("rsa body", 64) + "\n") * 12
           + "-----END " + "RSA PRIVATE KEY-----\n")
    block = base64.b64encode(pem.encode()).decode()
    before = "apiVersion: v1\nkind: Secret\nmetadata:\n  name: jwt-key\ntype: Opaque\ndata:\n  jwtRS256.key: "
    text = before + block + "\n"
    found = scanner.findings(text, "secret.yaml")
    assert any(hit.start <= len(before) and hit.end >= len(before) + len(block) for hit in found)


def test_a_gitlab_token_right_after_an_escaped_line_break_is_masked(scanner):
    """Secretlint's GitLab rule reads the `n` of `\\n` as a letter before the token (`atuin`); Betterleaks's has no
    lookbehind."""
    token = "glp" + "at-" + _hex("gitlab", 20)
    before = '"first line\\n'
    text = before + token + '"'
    assert engine.Finding("gitlab.pat", len(before), len(before) + len(token)) in scanner.findings(text)


@pytest.mark.parametrize("url", [
    "jdbc:sqlserver://sql.example.com:1433;databaseName=inventory;user=sa;password={password}",
    "jdbc:jtds:sqlserver://db.example.com:1433/app;user=svc;password={password};ssl=require",
])
def test_a_jdbc_password_in_semicolon_properties_is_masked(scanner, url):
    """Rule 48 of the benchmark: Titus's `kingfisher.jdbc.3`, taking the password alone (`take: password`), so the
    placeholders keep a reference where Titus keeps it by a filter the engine does not run."""
    password = _hex("jdbc properties " + url, 16)
    text = 'String url = "' + url.format(password=password) + '";'
    start = text.index(password)
    assert engine.Finding("jdbc.credentials", start, start + len(password)) in scanner.findings(text, "App.java")
    assert not scanner.findings(text.replace(password, "${SQL_PASS}"), "App.java")


@pytest.mark.parametrize("separator", ["", ";"])
def test_a_braced_sql_server_jdbc_password_is_masked_whole_under_two_labels(separator):
    """The SQL Server driver lets a value stand in braces (`password={…}`), `;` included. `kingfisher.jdbc.3` takes
    the braces with the value, up to a `;`, and Kingfisher's `connection-string.password.odbc-braced` the value inside
    them: two extents, so both labels stay (`prefer_over` drops only an identical interval, README.md of
    `daodan/secrets`), and no character of the password stays readable."""
    from daodan.core import secret_mask

    first, second = _hex("braced jdbc first", 8), _hex("braced jdbc second", 8)
    text = ('String url = "jdbc:sqlserver://sql.example.com:1433;databaseName=app;user=sa;password={'
            + first + separator + second + '};encrypt=true";')
    checked = secret_mask.masked(text, "App.java")
    start = text.index(first)
    assert set(checked["text"][start:start + len(first + separator + second)]) <= {"*"}
    assert checked["kinds"] == ["connection-string.password.odbc-braced", "jdbc.credentials"]


def test_a_kubernetes_registry_secret_in_base64_is_masked_where_it_encodes_the_credential():
    """TC2-14: a `kubernetes.io/dockerconfigjson` Secret's `data:` is base64 of Docker's `config.json`; the decoding
    reads Kingfisher's `docker.1` in it and masks the characters that encode the credential."""
    import base64

    from daodan.core import secret_mask

    auth = base64.b64encode(("ci:" + _hex("registry password", 32)).encode()).decode()
    config = json.dumps({"auths": {"registry.example.com": {"auth": auth}}})
    data = base64.b64encode(config.encode()).decode()
    before = "apiVersion: v1\nkind: Secret\ntype: kubernetes.io/dockerconfigjson\ndata:\n  .dockerconfigjson: "
    text = before + data + "\n"
    first, last = config.index(auth), config.index(auth) + len(auth)
    encoding = [index for index in range(len(data)) if 6 * index // 8 >= first and (6 * index + 5) // 8 < last]
    masked = secret_mask.masked(text, "k8s/registry-secret.yaml")["text"]
    assert len(encoding) >= 50 and all(masked[len(before) + index] == "*" for index in encoding)


@pytest.mark.xfail(strict=True, reason="rule 48 of the benchmark: Titus's `kingfisher.jdbc.2` would mask it, but also a "
                   "sample password of Kingfisher's negatives (`?PASSWORD=` in capitals): the owner's choice; Betterleaks's "
                   "`generic-credential-uri` reads `redis://:…@` but masks references split at `${VAR:-default}` "
                   "(rule 9); Titus's `np.redis.1` needs a user name")
@pytest.mark.parametrize("name, template", [
    ("App.java", 'String url = "jdbc:postgresql://db:5432/app?user=app&password={value}";'),
    ("App.java", 'String url = "jdbc:mysql://db:3306/app?useSSL=true&password={value}";'),
    ("celery.py", 'broker_url = "redis://:{value}@cache:6379/0"'),
    (".env", "REDIS_URL=rediss://:{value}@cache.example.com:6380/0"),
])
def test_database_urls_left_to_the_owner_or_under_except_are_a_known_gap(scanner, name, template):
    value = _hex("owner " + template, 24)
    text = template.format(value=value)
    assert any(text[hit.start:hit.end] == value for hit in scanner.findings(text, name))


@pytest.mark.xfail(strict=True, reason="rule 49 of the benchmark: no rule Daodan runs reads these forms (Prisma's "
                   "URL, the Polkadot JSON seed, `.npmrc` and containerd only the generic rules under `except`), and "
                   "none holds a literal value in 2 of the 105 projects (`mssql://` 1, the others 0)")
@pytest.mark.parametrize("name, template, value", [
    ("README.md", "mssql://sa:{value}@db:1433/app", _hex("mssql", 20)),
    (".env", 'DATABASE_URL="sqlserver://db:1433;database=app;user=sa;password={value};encrypt=true"', _hex("prisma", 20)),
    ("user.creds", "-----BEGIN USER NKEY SEED-----\n{value}\n------END USER NKEY SEED------\n",
     "SU" + "".join("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"[int(c, 16) * 2] for c in _hex("nats seed", 56))),
    ("wallet.json", '{{"mnemonic": "{value}"}}', " ".join(["zexample"] * 12)),
    ("hardhat.config.js", "accounts: {{ mnemonic: \"{value}\" }},", " ".join(["zexample"] * 24)),
    ("chain.json", '{{"secretSeed": "{value}"}}', "0x" + _hex("polkadot seed", 64)),
    ("id.json", "[{value}]", ",".join(str(int(_hex(f"solana keypair {i}", 2), 16)) for i in range(64))),
    (".npmrc", "//registry.example.com/:_auth={value}", _hex("npm auth", 24) + "=="),
    (".npmrc", "//registry.example.com/:_password={value}", _hex("npm password", 24) + "=="),
    ("config.toml", '[plugins."io.containerd.grpc.v1.cri".registry.configs."registry.example.com".auth]\n'
                    '  password = "{value}"', _hex("containerd", 24)),
])
def test_wallet_registry_and_connection_forms_without_a_rule_are_a_known_gap(scanner, name, template, value):
    text = template.format(value=value)
    assert any(hit.start <= text.index(value) and text.index(value) + len(value) <= hit.end
               for hit in scanner.findings(text, name))
