"""Secretlint's rules in Daodan's engine (`daodan.secrets.secretlint`, `checks`, `translate.javascript`).

    python -B -m pytest -q -p no:cacheprovider tests/test_secrets_secretlint.py

The equivalence with Secretlint's own executable, on its snapshot inputs and on the corpus, is the benchmark's
(`benchmarks/secret-detection/compare_secretlint.py`); here each piece holds on Secretlint's own kind of cases, ok and
ng, built in the test so no scanner of this repository reads a key.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import tarfile
import zlib

import pytest

from daodan.secrets import checks, engine, patterns, secretlint, translate


@pytest.fixture(scope="module")
def secretlint_rules():
    return engine.Engine([rule for rule in patterns.rules(by_origin=True) if rule.name.startswith("secretlint:")])


def found(scanner, text, name="a.txt"):
    return [(finding.rule.removeprefix("secretlint:").partition("#")[0], text[finding.start:finding.end])
            for finding in scanner.findings(text, name)]


def test_a_lookbehind_and_a_lookahead_at_the_edges_become_groups_around_the_secret():
    expression, behind = translate.javascript(r"/(?<!\p{L})tok_[a-z]{4}(?![a-z])/u")
    assert behind == 1 and "(?P<secret>" in expression
    scanner = engine.Engine([engine.Rule("t:tok", expression, take="secret", keywords=("tok_",), behind=behind)])
    assert [text[f.start:f.end] for text in ("x tok_abcd.", "tok_abcd") for f in scanner.findings(text)] == [
        "tok_abcd", "tok_abcd"]
    assert scanner.findings("xtok_abcd") == [] and scanner.findings("tok_abcde") == []  # a letter on either side
    assert translate.javascript(r"/(?:(?<!a)|(?<=\/bot))b/")[1] == 4  # telegram's: the widest of the branches


@pytest.mark.parametrize("literal, refused", [(r"/a/y", "flag"), (r"/\p{L}/", "u"), (r"/a(?=b)c/", "lookaround")])
def test_what_re2_cannot_read_the_way_javascript_does_is_refused(literal, refused):
    with pytest.raises(translate.Refused):
        translate.javascript(literal)


def test_the_search_resumes_where_javascript_does_after_a_lookbehind():
    """`/(?<!a)b/g` finds both `b` of `bb`: JavaScript looks again from the end of the first match, not past the
    character its lookbehind read."""
    expression, behind = translate.javascript("/(?<!a)b/g")
    resumed = engine.Engine([engine.Rule("t:b", expression, take="secret", keywords=("b",), behind=behind)])
    assert len(resumed.findings("bb")) == 2 and len(resumed.findings("ab")) == 0


def test_a_rule_of_scope_line_runs_on_each_line_alone_with_its_line_feed():
    """As Secretlint's `someKeywordLine`: a line is its text and its line feed."""
    alone = engine.Rule("t:line", r"\A(?P<secret>key=[a-z]+)\n\z", take="secret", keywords=("key=",), line=True)
    whole = engine.Rule("t:whole", r"\A(?P<secret>key=[a-z]+)\n\z", take="secret", keywords=("key=",))
    text = "first\nkey=abc\nlast\n"
    assert [(f.rule, text[f.start:f.end]) for f in engine.Engine([alone, whole]).findings(text)] == [
        ("t:line", "key=abc")]


def test_basicauth_and_connection_strings_keep_what_looks_real(secretlint_rules):
    real = "https://alice:" + "Qx7vRm2p" + "@build.acme.io/x"
    assert found(secretlint_rules, real) == [("basicauth", real.removesuffix("/x"))]
    for placeholder in ("https://dbuser:password@127.0.0.1:3000/", "https://username:mypassword@test.com/x",
                        "https://bob:aaaa@acme.io/x", "https://u:Qx7vRm2p@acme.io/x"):
        assert found(secretlint_rules, placeholder) == [], placeholder
    database = "postgres://app:" + "Wq8zLp3n" + "@db:5432/shop"
    assert [rule for rule, _ in found(secretlint_rules, database)] == ["database-connection-string"]
    for placeholder in ("postgres://user:password@localhost/x", "postgres://app:app@db/x",
                        "mongodb://app:$(SECRET)@db/x", "mysql://app:xxxx@db/x"):
        assert found(secretlint_rules, placeholder) == [], placeholder


def test_aws_leaves_out_its_own_example_key(secretlint_rules):
    example = "aws_secret_access_key = " + "wJalrXUtnFEMI/K7MDENG/bPxRfiCY" + "EXAMPLEKEY"
    other = "aws_secret_access_key = " + "q8Lm2Vx7Rt9Pz3Nw6Ks1Hd4Fg5Jc0Ba2Ye7Uo8Iz"
    assert found(secretlint_rules, example) == []
    assert [rule for rule, _ in found(secretlint_rules, other)] == ["aws"]


def test_privatekey_wants_a_long_base64_body_with_the_magic_of_a_key(secretlint_rules):
    body = "MIIBOgIBAAJBAKj34GkxFhD90vcNLYLInFEX6Ppy1tPf9Cnzj4p4WGeKL\ns1Pt8QuKUpRKfFLfRYC9AIKjbJTWit+CqvjWYzvQwECAwEAAQ=="
    key = "-----BEGIN RSA PRIVATE KEY-----\n{}\n-----END RSA PRIVATE KEY-----\n"
    assert [rule for rule, _ in found(secretlint_rules, key.format(body))] == ["privatekey"]
    assert found(secretlint_rules, key.format("not a key, a placeholder")) == []
    assert found(secretlint_rules, key.format("QU" + body[2:])) == []  # no ASN.1 sequence
    assert found(secretlint_rules, key.format(body[:60])) == []  # under 100 characters


def test_sendgrid_takes_a_key_of_69_characters_only(secretlint_rules):
    key = "SG." + "a" * 22 + "." + "B" * 43
    assert len(key) == 69 and found(secretlint_rules, f"key = {key}\n") == [("sendgrid", key)]
    assert found(secretlint_rules, f"key = {key[:-1]}\n") == []


def test_nuntiq_checks_the_crc32_of_its_random_part(secretlint_rules):
    random = "Cx3BT1zw4XhBmOwTNnTzqXVssmZWnD8n-XosQLWqXJ0"
    value, digits = zlib.crc32(random.encode()), ""
    for _ in range(6):
        digits, value = checks.BASE62[value % 62] + digits, value // 62
    key = f"nuntiq_ck_live_1787e770_{random}{digits}"
    assert found(secretlint_rules, f"NUNTIQ_API_KEY={key}\n") == [("nuntiq", key)]
    wrong = key[:-6] + ("000000" if digits != "000000" else "111111")
    assert found(secretlint_rules, f"NUNTIQ_API_KEY={wrong}\n") == []


def test_npm_tokens_count_only_in_the_files_that_hold_them(secretlint_rules):
    line = "//registry.npmjs.org/:_authToken=" + "f1e2d3c4b5a6" + "\n"
    assert [rule for rule, _ in found(secretlint_rules, line, ".npmrc")] == ["npm"]
    assert found(secretlint_rules, line, "README.md") == [] and found(secretlint_rules, line, "package.json") == []
    assert found(secretlint_rules, "//registry.npmjs.org/:_authToken=${NPM_TOKEN}\n", ".npmrc") == []


def test_a_google_cloud_key_is_a_whole_json_file_with_a_private_key(secretlint_rules):
    key = {"type": "service_account", "private_key_id": "0" * 40,
           "private_key": "-----BEGIN PRIVATE KEY-----\nMIIE\n-----END PRIVATE KEY-----\n"}
    text = json.dumps(key, indent=2)
    assert [rule for rule, _ in found(secretlint_rules, text, "keys/service.json")] == ["gcp"]
    assert found(secretlint_rules, text, "keys/service.txt") == []
    assert found(secretlint_rules, json.dumps({**key, "private_key": "a placeholder"}), "service.json") == []


def test_onepassword_and_sentry_decode_what_they_hold(secretlint_rules):
    account = {"email": "robot@example.com", "muk": {"alg": "A256GCM", "k": "x" * 60}, "pad": ""}
    while len(json.dumps(account, separators=(",", ":"))) % 3 != 1:  # so its base64 ends with `fQ`, as a token does
        account["pad"] += "p"
    payload = base64.b64encode(json.dumps(account, separators=(",", ":")).encode()).decode()
    assert payload.startswith("ey") and payload.rstrip("=").endswith("fQ")
    assert [rule for rule, _ in found(secretlint_rules, f"OP_TOKEN=ops_{payload}\n")] == ["1password"]
    assert found(secretlint_rules, "OP_TOKEN=ops_ey" + "A" * 120 + "fQ\n") == []  # not the base64 of a JSON object
    organization = base64.b64encode(json.dumps({"iat": 1700000000.5, "url": "https://sentry.io"}).encode())
    token = f"sntrys_{organization.decode().rstrip('=')}_" + "A" * 43
    assert [rule for rule, _ in found(secretlint_rules, f"{token}\n")] == ["sentry"]
    no_time = base64.b64encode(json.dumps({"iat": "x", "url": "https://sentry.io"}).encode()).decode().rstrip("=")
    assert found(secretlint_rules, f"sntrys_{no_time}_" + "A" * 43 + "\n") == []


def test_a_rule_that_changed_upstream_stops_the_build_until_it_is_ported_again(monkeypatch):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        data = (b'export const creator = {\n    meta: { id: "@secretlint/secretlint-rule-github", recommended: true },\n'
                b'    patterns: [{ pattern: /ghp_[A-Za-z0-9]{36}/g, keywords: ["ghp_"] }],\n};\n')
        info = tarfile.TarInfo(secretlint.FOLDER + "github/index.ts")
        info.size = len(data)
        archive.addfile(info, io.BytesIO(data))
    package = buffer.getvalue()
    with pytest.raises(ValueError, match="its sha256 differs"):
        secretlint.read(["@secretlint/secretlint-rule-preset-recommend"], package)
    monkeypatch.setattr(secretlint, "SHA256", hashlib.sha256(package).hexdigest())
    with pytest.raises(ValueError, match="github is not the one daodan.secrets.secretlint ported"):
        secretlint.read(["@secretlint/secretlint-rule-preset-recommend"], package)
