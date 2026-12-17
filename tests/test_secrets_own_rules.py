"""Daodan's own secret rules (`patterns` in `daodan/secrets/data/secret-rules.json`), in the engine with every other
rule: what each masks, and what it must leave alone.

    python -B -m pytest -q -p no:cacheprovider tests/test_secrets_own_rules.py

LaunchDarkly (the owner's decision of 16 December 2026): its documentation says only that SDK keys start with `sdk-`
and mobile keys with `mob-`, which "do not need to be kept secret", and gives API tokens no format. The rule reads
`sdk-` and a UUID, 40 characters as the catalogues' rules read after the word `launchdarkly`; a key of another shape
is not masked by it. Keys are built here from a hash, so no scanner of this repository reads one.
"""
from __future__ import annotations

import hashlib
import uuid

import pytest

from daodan.secrets import engine, patterns


@pytest.fixture(scope="module")
def scanner():
    return patterns.scanner()


def _uuid(seed: str) -> str:
    return str(uuid.UUID(hashlib.md5(seed.encode()).hexdigest()))


SDK = "sdk" + "-" + _uuid("launchdarkly synthetic sdk key")


def masked(scanner, text: str, name: str = "a.txt") -> list[tuple[str, str]]:
    return [(finding.rule, text[finding.start:finding.end]) for finding in scanner.findings(text, name)]


@pytest.mark.parametrize("name, text", [
    (".env", f"LAUNCHDARKLY_SDK_KEY={SDK}\n"),
    (".env", f"LD_KEY={SDK}"),  # no word `launchdarkly`: the catalogues' rules miss it
    ("config.yaml", f"featureFlags:\n  sdkKey: \"{SDK}\"\n"),
    ("app.js", f"const client = LaunchDarkly.init('{SDK}');\n"),
    ("main.py", f"client = ldclient.Config(\"{SDK}\")\n"),
    ("settings.json", f"{{\"key\": \"{SDK}\\n\"}}"),
])
def test_a_launchdarkly_sdk_key_is_masked_wherever_it_stands(scanner, name, text):
    assert ("launchdarkly.sdk-key", SDK) in masked(scanner, text, name)


@pytest.mark.parametrize("text", [
    f"request_id = {_uuid('a request')}",  # a UUID alone is no key
    # "Client-side IDs do not need to be kept secret": Titus's rule for them is under `except` for it
    "LD_CLIENT_SIDE_ID=" + hashlib.md5(b"client side id").hexdigest()[:24],
    f"LD_KEY=sdk-{_uuid('not hex').replace('a', 'z').replace('b', 'y')}",  # not hexadecimal
    "LD_KEY=sdk-" + hashlib.md5(b"no dashes").hexdigest(),  # not a UUID
    f"aws-sdk-{_uuid('a longer name')}",  # part of a longer name
    f"LD_KEY={SDK}-staging",  # part of a longer token
    "LAUNCHDARKLY_SDK_KEY=YOUR_SDK_KEY",
    "sdk-key: sdk-key-123abc",  # the documentation's placeholders
    "\"@launchdarkly/node-server-sdk\": \"9.7.1\", \"sdk-version\": \"1.2.3\"",
])
def test_what_only_looks_like_a_launchdarkly_sdk_key_is_left_alone(scanner, text):
    assert [rule for rule, _ in masked(scanner, text, ".env")] == []


def test_a_mobile_key_is_not_this_rule_s_and_the_catalogues_mask_it_after_the_provider_s_name(scanner):
    """"Mobile keys do not need to be kept secret": the rule leaves `mob-` alone. Betterleaks's and Titus's rules mask
    any 40 characters after `launchdarkly`, a mobile key too: no harm (benchmark rule 10, a value of another shape),
    and they are the ones that mask an SDK key of a shape this rule does not read."""
    key = f"mob-{_uuid('a mobile key')}"
    assert masked(scanner, f"MOBILE_KEY={key}") == []
    assert {rule for rule, _ in masked(scanner, f"LAUNCHDARKLY_MOBILE_KEY={key}")} == {
        "launchdarkly.access-token"}


def test_adjacent_keys_share_the_separator(scanner):
    text = SDK + "," + SDK
    assert masked(scanner, text) == [("launchdarkly.sdk-key", SDK)] * 2


def _literal(label: str) -> str:
    return hashlib.sha256(label.encode()).hexdigest()[:32]


@pytest.mark.parametrize("path", [".env", "web/.env.local", "web/.env.template", "qa/server.env", ".flaskenv"])
def test_scoped_settings_mask_whole_literals_only(path):
    from daodan.core import secret_mask

    password, secret = _literal("db"), _literal("signing")
    text = (f"# é\r\nexport POSTGRES_PASSWORD = '{password}'  # rotate\r\n"
            f'JWT_SECRET="{secret}"\nMYSQL_ROOT_PASSWORD={password}')
    checked = secret_mask.masked(text, path)
    assert checked["text"] == text.replace(password, "*" * len(password)).replace(secret, "*" * len(secret))
    assert checked["kinds"] == ["dotenv.password", "dotenv.signing-secret"]
    assert secret_mask.read_by_name(path)


@pytest.mark.parametrize("name", ["", "notes.md", "env.py", "file.env.json", ".env/README", "en.json"])
def test_literal_settings_require_an_environment_file(scanner, name):
    assert not masked(scanner, "POSTGRES_PASSWORD=" + _literal("elsewhere"), name)


@pytest.mark.parametrize("value", [
    "changethis", "DATABASE_PASSWORD", "false", "this_is_a_password_for_tests", "0" * 24, "a" * 32,
    "${DATABASE_PASSWORD_123}", "${{ secrets.DB_PASSWORD }}", "{{ vault.database_password }}",
    "process.env.DATABASE_PASSWORD_123", "your_password_goes_here_1234", "example-not-a-secret-1234",
    "/etc/secrets/2026/password", "'unterminated" + _literal("open"), _literal("close") + '"',
    "'" + _literal("mismatch") + '"', _literal("reference") + "${SUFFIX}", _literal("space") + " extra",
])
def test_scoped_literal_negatives(scanner, value):
    assert not masked(scanner, "POSTGRES_PASSWORD=" + value, ".env.example")


@pytest.mark.parametrize("key", [
    "DB_PASSWORD_FILE", "OTHER_POSTGRES_PASSWORD", "POSTGRES_PASSWORD_BACKUP", "DB_USER",
    "DATABASE_ID", "GIT_COMMIT", "SOME_API_KEY", "# DB_PASSWORD", "password",
])
def test_a_long_identifier_or_comment_is_not_a_credential_setting(scanner, key):
    assert not masked(scanner, key + "=" + _literal("id"), ".env")


@pytest.mark.parametrize("name, prefix, suffix, identity", [
    ("api/settings.py", "SECRET_KEY = '", "'", "django.secret-key"),
    ("app/config.py", 'SECRET_KEY = "', '"', "flask.secret-key"),
    (".m2/settings.xml", "<password>", "</password>", "maven.server-password"),
    ("app/build.gradle.kts", 'credentials { password = "', '" }', "gradle.credentials"),
])
def test_configuration_literals_are_path_scoped(scanner, name, prefix, suffix, identity):
    token = _literal(name)
    text = prefix + token + suffix
    assert (identity, token) in masked(scanner, text, name)
    assert not masked(scanner, text, "en.json")
    assert not masked(scanner, prefix + "${SOME_PASSWORD}" + suffix, name)


def test_duplicate_named_settings_and_invalid_names_are_not_admitted():
    entry = dict(id="sample", dotenv=True, regex="[A-Za-z0-9]{32}", secretGroup=2)
    for keys in (["KEY|OTHER"], ["nested.name"], [], ["KEY", "KEY"]):
        with pytest.raises(ValueError, match="literal setting names"):
            patterns.engine_rule(dict(entry, keywords=keys), "daodan")


def test_scoped_rules_refuse_incompatible_captures_or_missing_paths():
    entry = dict(id="sample", dotenv=True, regex="(abc)[A-Za-z0-9]{32}", secretGroup=2, keywords=["ACCESS_KEY"])
    assert "configured literals need" in patterns.engine_rule(entry, "daodan")
    malformed = engine.Rule("sample", r"(abc)", 1, check="configured_literal")
    with pytest.raises(engine.Refused, match="file scope"):
        engine.Engine([malformed])


def test_woocommerce_prefix_does_not_make_a_repeated_placeholder_a_secret(scanner):
    setting = "WOOCOMMERCE_CONSUMER_SECRET="
    for repeated in ("0", "a", "f"):
        assert not masked(scanner, setting + "cs_" + repeated * 40, ".env")
    key = "cs_" + hashlib.sha256(b"synthetic consumer secret").hexdigest()[:40]
    assert masked(scanner, setting + key, ".env") == [("woocommerce.consumer-secret", key)]


@pytest.mark.parametrize("count", [11, 12, 13, 15, 18, 21, 23, 24, 25])
def test_mnemonic_shape_is_scoped_to_named_settings(scanner, count):
    from daodan.core import secret_mask

    value = " ".join(["zexample"] * count)
    text = f'export SEED_PHRASE="{value}" # example\n'
    if count in (12, 15, 18, 21, 24):
        assert masked(scanner, text, ".env") == [("wallet.mnemonic", value)]
        assert secret_mask.masked(text, ".env")["text"] == text.replace(value, "*" * len(value))
    else:
        assert not masked(scanner, text, ".env")
    assert not masked(scanner, text, "prose.txt")
    assert not masked(scanner, text.replace("SEED_PHRASE", "COMMENTS"), ".env")
    assert not masked(scanner, text.replace('"', "'", 1), ".env")


def test_mnemonic_requires_the_dotenv_capture_contract():
    malformed = engine.Rule("sample", r"(abc)", 1, check="mnemonic")
    with pytest.raises(engine.Refused, match="file scope"):
        engine.Engine([malformed])
    entry = dict(id="sample", dotenv=True, regex="abc", secretGroup=2, keywords=["ACCESS_KEY"])
    with pytest.raises(ValueError, match="unsupported dotenv check"):
        patterns.engine_rule(dict(entry, check="privatekey"), "daodan")


@pytest.mark.parametrize("key, value, identity", [
    ("BROWSERBASE_API_KEY", "bb_live_" + _literal("browser"), "browserbase.api-key"),
    ("OMDB_API_KEY", "a7b3cd98", "omdb.api-key"),
    ("WOLFRAM_ALPHA_APPID", "A1B2C3-D4E5F6G7H8", "wolframalpha.app-id"),
    ("REPLIT_DB_URL", "https://kv.replit.com/v0/" + _literal("kv"), "replit.database-url"),
])
def test_specific_settings_keep_values_in_scope(scanner, key, value, identity):
    text = key + "=" + value
    assert (identity, value) in masked(scanner, text, ".env")
    assert (identity, value) not in masked(scanner, text, "notes.txt")
    assert not masked(scanner, key + "=${DEMO_TOKEN}", ".env")
    assert not masked(scanner, key + "=short", ".env")


@pytest.mark.parametrize("value", ["bb_live_your_key_here_1234567890", "bb_live_lowercase_identifier_without_digits_or_caps",
                                   "bb_test_" + _literal("wrong prefix")])
def test_browserbase_leaves_placeholders_and_other_prefixes_alone(scanner, value):
    assert not masked(scanner, "BROWSERBASE_API_KEY=" + value, ".env")


@pytest.mark.parametrize("prefix, identity", [
    ("X-MSTR-AuthToken: ", "microstrategy.auth-token"),
    ("Authorization: LOW ABCDEFGH:", "internet-archive.s3-secret"),
])
def test_header_rules_mask_only_the_value(scanner, prefix, identity):
    from daodan.core import secret_mask

    value = _literal(prefix)
    text = prefix.lower() + value + "\r\n"
    assert masked(scanner, text, "request.http") == [(identity, value)]
    assert secret_mask.masked(text, "request.http")["text"] == text.replace(value, "*" * len(value))
    for candidate in ("X-" + text, prefix + "${DEMO_TOKEN}", prefix + "short", prefix + value + " extra"):
        assert not masked(scanner, candidate, "request.http")


@pytest.mark.parametrize("key", ["JWT_SECRET", "NEXT_SERVER_ACTIONS_ENCRYPTION_KEY", "DB_PASSWORD", "INFLUXDB_TOKEN"])
def test_a_base64_value_that_starts_with_a_slash_is_masked(scanner, key):
    """RFC 4648 writes 63 as `/`: one `openssl rand -base64` value in 64 starts with it."""
    import base64

    digest = (hashlib.sha512 if key == "INFLUXDB_TOKEN" else hashlib.sha256)(key.encode()).digest()  # 86 or 43
    value = "/" + base64.b64encode(digest).decode()[1:]
    assert [text for _rule, text in masked(scanner, f"{key}={value}\n", ".env")] == [value]
