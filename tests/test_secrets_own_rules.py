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
