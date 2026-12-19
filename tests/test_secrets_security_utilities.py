"""Microsoft security-utilities in the catalog (rule 30 of `benchmarks/secret-detection/README.md`): the reader takes
the patterns upstream marks with a fixed signature, and the catalog masks keys built at run time as upstream's
generators write them at the pinned commit (`IdentifiableSecrets.cs`, `LegacyCommonAnnotatedSecurityKey.cs`,
`PreciselyClassifiedSecurityKeys/IdentifiableKey.cs`), with their Marvin32 checksum. Only synthetic, non-operative
values."""
from __future__ import annotations

import base64
import datetime
import hashlib
import json

import pytest

from daodan.secrets import catalog, patterns

M32 = 0xFFFFFFFF


def _marvin32(data: bytes, seed: int, *, wide: bool = False) -> int:
    """Marvin32 as upstream checksums a key (`Marvin.NetFramework.cs`): `wide`, the 64-bit hash its own test vectors
    give. No dependency of the tests has it; upstream's vectors check it below."""
    def block(p0: int, p1: int) -> tuple[int, int]:
        p1 ^= p0
        p0 = ((p0 << 20) | (p0 >> 12)) & M32
        p0 = (p0 + p1) & M32
        p1 = ((p1 << 9) | (p1 >> 23)) & M32
        p1 ^= p0
        p0 = ((p0 << 27) | (p0 >> 5)) & M32
        p0 = (p0 + p1) & M32
        p1 = ((p1 << 19) | (p1 >> 13)) & M32
        return p0, p1

    p0, p1, whole = seed & M32, seed >> 32, len(data) // 4 * 4
    for at in range(0, whole, 4):
        p0, p1 = block((p0 + int.from_bytes(data[at:at + 4], "little")) & M32, p1)
    rest = data[whole:]
    p0 = (p0 + (int.from_bytes(rest, "little") | 0x80 << (8 * len(rest)))) & M32
    p0, p1 = block(*block(p0, p1))
    return (p1 << 32 | p0) if wide else p0 ^ p1


@pytest.mark.parametrize("seed, data, expected", [  # upstream's `MarvinShared.TestCases`, one of each length
    (0x004fb61a001bdbcc, b"", 0x30ed35c100cd3c7d), (0x004fb61a001bdbcc, b"\xaf", 0x48e73fc77d75ddc1),
    (0x004fb61a001bdbcc, b"\xe7\x0f", 0xb5f6e1fc485dbff8), (0x004fb61a001bdbcc, b"\x37\xf4\x95", 0xf0b07c789b8cf7e8),
    (0x804fb61a001bdbcc, b"\x86\x42\xdc\x59", 0x36289d9654fb49f6),
    (0x804fb61a801bdbcc, b"\x00\xff\x00\xff\x00\xff\x00", 0x71876f2efb1b0ee8),
])
def test_the_checksum_the_keys_are_built_with_is_upstreams(seed, data, expected):
    assert _marvin32(data, seed, wide=True) == expected


def _identifiable(seed: int, length: int, signature: str, *, url: bool = False, fill: str = "a") -> str:
    """`GenerateBase64KeyHelper` on the bytes `IdentifiableKey.GenerateTruePositiveExamples` starts from (`fill`
    repeated, an `a` there): the signature at the bytes' end, aligned on base64's six bits, then the checksum of the
    bytes before it."""
    encoded = len(base64.b64encode(bytes(length)))
    key = bytearray(base64.b64decode((fill * encoded)[:encoded])[:length])
    at, spill = length - 8, (length - 7) * 8 % 6
    mask = {2: 0xFCFFFFFF, 4: 0xF0FFFFFF}.get(spill, M32)
    signed = base64.b64decode(signature)
    value = (key[at] << 24 & mask) | signed[0] << 16 + spill | signed[1] << 8 + spill | signed[2] << spill
    key[at:at + 4] = value.to_bytes(4, "big")
    key[-4:] = _marvin32(bytes(key[:-4]), seed).to_bytes(4, "little")
    text = base64.b64encode(bytes(key)).decode()
    return text.translate(str.maketrans("+/", "-_")) if url else text


_BASE62 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def _base62(data: bytes) -> str:
    """Base62.Net's `ToBase62`, as upstream writes a common annotated key's checksum: big-endian, zero bytes kept."""
    number, zeros = int.from_bytes(data, "big"), min(len(data) - len(data.lstrip(b"\0")), len(data) - 1)
    digits = ""
    while True:
        number, digit = divmod(number, 62)
        digits = _BASE62[digit] + digits
        if not number:
            return "0" * zeros + digits


def _common_annotated(signature: str, provider: str = "AAAA", *, long_form: bool = False, char: str = "x") -> str:
    """`GenerateCommonAnnotatedTestKey` with a test character: `JQQJ`, the kind `9`, the year and month, the provider's
    data and signature, then the base62 checksum (`VersionTwoChecksumSeed`, from `Default0`)."""
    now = datetime.datetime.now(datetime.timezone.utc)
    key = bytearray(base64.b64decode(char * 85 + "Q=="))
    key[-25:-22] = base64.b64decode("JQQJ")
    key[-22:-19] = (61 << 18 | 61 << 12 | (now.year - 2024) << 6 | now.month - 1).to_bytes(3, "big")
    key[-19:-10] = bytes(9)
    key[-10:-4] = base64.b64decode(provider + signature)
    checksum = _base62(_marvin32(bytes(key[:-4]), int.from_bytes(b"Default0", "big")).to_bytes(4, "little"))
    checksum = base64.b64encode(base64.b64decode(checksum.ljust(6, "0") + "==")).decode()
    text = base64.b64encode(bytes(key)).decode()[:80] + checksum
    return text if long_form else text[:-4]


def test_the_reader_takes_the_patterns_with_a_fixed_signature_and_reports_the_others_with_their_flags():
    """`DetectionMetadata` names the flags; one `Id` may name two patterns; the keywords are the `Signatures` in lower
    case; the secret is `refine` when the pattern has it."""
    exported = [
        {"Id": "SEC101/900", "Name": "SampleIdentifiableKey", "DetectionMetadata": "Identifiable", "Label": "a key",
         "Pattern": "(^|[^a-z])(?P<refine>[a-z]{8}SMPL[a-z]{4})([^a-z]|$)", "Signatures": ["SMPL"],
         "CreatedVersion": "1.0.0", "LastUpdatedVersion": "1.2.0"},
        {"Id": "SEC101/900", "Name": "SampleTokenKey",
         "DetectionMetadata": "HighEntropy, FixedSignature, HighConfidence", "Pattern": "(?i)tok_[a-z]{10}",
         "Signatures": ["tok_", "TOK_"]},
        {"Id": "SEC101/901", "Name": "SampleLegacyKey", "DetectionMetadata": "ObsoleteFormat, HighEntropy",
         "Pattern": "(?P<refine>[a-z]{20}==)", "Signatures": None},
    ]
    rules = patterns.READERS["security-utilities"]([json.dumps(exported).encode()])
    assert [(rule["id"], rule["take"], rule["keywords"], rule["skipReport"]) for rule in rules] == [
        ("SEC101/900.SampleIdentifiableKey", "refine", ["smpl"], False),
        ("SEC101/900.SampleTokenKey", 0, ["tok_"], False),
        ("SEC101/901.SampleLegacyKey", "refine", [], "no fixed signature: ObsoleteFormat, HighEntropy")]
    report = {}
    taken = patterns.entries({"security-utilities": {"except": {"SEC101/900.SampleTokenKey": "a harm"}}},
                             "security-utilities", rules, report=report)
    assert [rule["name"] for rule in taken] == ["security-utilities:SEC101/900.SampleIdentifiableKey"]
    assert report == {
        "security-utilities:SEC101/900.SampleTokenKey": "excluded",
        "security-utilities:SEC101/901.SampleLegacyKey": "no fixed signature: ObsoleteFormat, HighEntropy"}
    for changed, refused in (({"Severity": 1}, "`Severity`, which the reader does not know"),
                             ({"DetectionMetadata": "Identifiable, Verified"}, "the flag `Verified`")):
        with pytest.raises(ValueError, match=refused):
            patterns.READERS["security-utilities"]([json.dumps([{**exported[0], **changed}]).encode()])


@pytest.fixture(scope="module")
def scanner():
    return catalog.scanner()


def _masked(scanner, text: str) -> list[tuple[str, str]]:
    return [(found.rule, text[found.start:found.end]) for found in scanner.findings(text, "settings.txt")]


KEYS = [  # (identity, seed, length in bytes, signature, URL-safe): `IdentifiableMetadata.cs`
    ("azure.storage-account-key", 0x44656661756C7430, 64, "+ASt", False),
    ("azure.cache-for-redis-key", 0x4163636573733030, 32, "AzCa", False),
    ("azure.functions-key", 0x46756E6374693030, 40, "AzFu", True),
    ("azure.cosmos-db-key", 0x4D61737452573030, 64, "ACDb", False),
    ("azure.servicebus-key", 0x53656E6430303030, 32, "+ASb", False),
    ("azure.container-registry-key", 0x41435244666C7430, 39, "+ACR", False),
]


@pytest.mark.parametrize("identity, seed, length, signature, url", KEYS)
@pytest.mark.parametrize("around", ["{}", "={}", "{};", '{{"key": "{}"}}', 'key = "{}"'])
def test_an_identifiable_key_is_masked_whole_under_its_identity(scanner, identity, seed, length, signature, url,
                                                                  around):
    """Alone, after `=` and before `;` (the forms upstream's generator writes), in JSON and in an assignment."""
    key = _identifiable(seed, length, signature, url=url)
    assert _masked(scanner, around.format(key)) == [(identity, key)]


@pytest.mark.parametrize("identity, seed, length, signature, url", KEYS)
def test_the_characters_of_a_key_without_its_signature_or_its_edges_are_not_masked(scanner, identity, seed, length,
                                                                                    signature, url):
    """The signature is what makes a run of base64 a key: another one, or a key inside a longer run, is no finding."""
    key = _identifiable(seed, length, signature, url=url)
    other = key.replace(signature, "Wxyz")
    assert _masked(scanner, other) == []
    for longer in (f"a{key}", f"{key[:-1]}aaaa{key[-1]}" if key.endswith("=") else f"{key}a"):
        assert identity not in {rule for rule, _value in _masked(scanner, longer)}


def test_a_service_bus_key_has_its_own_identity_beside_its_connection_string(scanner):
    """Betterleaks's `azure-servicebus-connection-string` masks a connection string whole, and `SEC101/171` reads the
    key wherever it stands: two forms, two identities, spelled alike (rule 30)."""
    key = _identifiable(0x53656E6430303030, 32, "+ASb")
    text = ("Endpoint=sb://contoso.servicebus.windows.net/;SharedAccessKeyName=RootManageSharedAccessKey;"
            f"SharedAccessKey={key}")
    assert {("azure.servicebus-connection-string", text), ("azure.servicebus-key", key)} <= set(_masked(scanner, text))


def test_an_app_configuration_key_joins_the_identity_that_masks_it_in_its_connection_string(scanner):
    """Betterleaks's `azure-app-configuration-connection-string` masks the `Secret=` alone, the characters `SEC101/197`
    reads: the pattern joins that identity, and the key is one finding (rule 30)."""
    key = _common_annotated("AZAC")
    text = f"Endpoint=https://contoso.azconfig.io;Id=abcd-ef-gh:0123456789abcdefghij;Secret={key}"
    assert _masked(scanner, text) == [("azure.app-configuration-connection-string", key)]


@pytest.mark.parametrize("seed", [0x54656E616E743030, 0x496F544875623030, 0x4761746577793030, 0x4769744B65793030])
def test_api_managements_four_keys_share_an_identity_apart_from_the_hexadecimal_subscription_key(scanner, seed):
    """`SEC101/181` to `184` (direct management, subscription, gateway and repository keys, by their seeds in
    `IdentifiableMetadata.cs`) are one expression that only the checksum tells apart, so one identity names the four;
    `azure.api-management-subscription-key` stays the 32 hexadecimal characters Titus's `np.azure.5` reads after the
    subscription header (rule 30). The key's body is random, as a real one's is."""
    body = base64.b64encode(hashlib.sha256(seed.to_bytes(8, "big")).digest()).decode().rstrip("=")
    key = _identifiable(seed, 64, "APIM", fill=body)
    classic = hashlib.sha256(seed.to_bytes(8, "little")).hexdigest()[:32]
    for around in ("Ocp-Apim-Subscription-Key: {}", "subscription_key={}"):
        assert _masked(scanner, around.format(key)) == [("azure.api-management-key", key)]
        assert _masked(scanner, around.format(classic)) == [("azure.api-management-subscription-key", classic)]


@pytest.mark.parametrize("identity, signature, provider", [
    ("azure.event-grid-key", "AZEG", "AAAA"), ("azure.sql-key", "msql", "AAAA"),
    ("azure.openai-api-key", "ACOG", "AAAB"), ("azure.ai-services-key", "ACOG", "AAAA"),
    ("azure.common-annotated-security-key", "TEST", "AAAA"),
])
def test_a_common_annotated_key_is_masked_under_its_provider_and_not_also_as_unclassified(scanner, identity, signature,
                                                                                          provider):
    key = _common_annotated(signature, provider)
    for around in ("{}", "={}", "{};", 'key: "{}"'):
        assert _masked(scanner, around.format(key)) == [(identity, key)]
    assert _masked(scanner, key.replace("JQQJ", "JQQK")) == []


@pytest.mark.xfail(strict=True, reason="rule 30: upstream's `SEC101/200` refine holds a long form's `XX==` and the "
                   "providers' leave it out, so `prefer_over` (same interval only) keeps both labels; upstream names "
                   "such a key only by its provider (`LegacyCaskProviderSignatures`)")
def test_the_long_form_of_a_providers_key_has_its_providers_label_alone(scanner):
    key = _common_annotated("AZEG", long_form=True)
    assert {rule for rule, _value in _masked(scanner, key)} == {"azure.event-grid-key"}


def _whole(scanner, key: str) -> set[str]:
    """The labels of a key whose every character is masked, or nothing when one is left."""
    found = scanner.findings(key, "settings.txt")
    covered = {at for item in found for at in range(item.start, item.end)}
    return {item.rule for item in found} if covered >= set(range(len(key))) else set()


def test_the_long_form_of_a_providers_key_is_masked_whole(scanner):
    key = _common_annotated("AZEG", long_form=True)
    assert len(key) == 88 and "azure.event-grid-key" in _whole(scanner, key)


def test_what_the_source_adds_beside_the_other_catalogues(scanner):
    """NuGet's upper-case key (upstream: «non-standard but accepted by the service»); an Entra ID client secret before
    `;` or `&`, where Betterleaks's rule ends no secret; an Azure DevOps token in the long form."""
    nuget = "OY2" + "a2b3c4d5e6f7g".upper() * 3 + "XYZ7"
    secret = "abc8Q~" + "d-e.f_g~h" * 3 + "ijklmno"
    devops = _common_annotated("AZDO", long_form=True)
    assert _masked(scanner, nuget) == [("nuget.api-key", nuget)]
    for around in ("Server=db;ClientSecret={};Tenant=x", "https://login.example/token?client_secret={}&scope=x"):
        assert _masked(scanner, around.format(secret)) == [("azure.ad-client-secret", secret)]
    assert "azure-devops.personal-access-token" in _whole(scanner, devops)
