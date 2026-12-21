"""D16.1. Five historical groups, with fresh synthetic inputs for each protected channel."""
import hashlib

import pytest

from daodan.core import secret_mask


class _UnblockedKeyStore(AssertionError):
    pass


@pytest.mark.parametrize("filename", [
    pytest.param("apps/remix/example/cert.p12", id="documenso-p12-review-prompt"),
    pytest.param("EarTrumpet.Package/EarTrumpet.Package_StoreKey.pfx", id="eartrumpet-pfx-review-prompt"),
    pytest.param("src/main/resources/config/tls/keystore.p12", id="jhipster-p12-review-prompt"),
])
@pytest.mark.xfail(strict=True, raises=_UnblockedKeyStore,
                   reason="D16.2: the live review guard checks decoded text and has no binary PKCS#12 verdict")
def test_binary_pkcs12_is_withheld_before_a_review_prompt(tmp_path, filename):
    """A synthetic key-only archive has no account, certificate or reusable credential."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.serialization import pkcs12
    from daodan.core import review_guard

    target = tmp_path / filename
    target.parent.mkdir(parents=True)
    target.write_bytes(pkcs12.serialize_key_and_certificates(
        b"fixture", ec.generate_private_key(ec.SECP256R1()), None, None,
        serialization.BestAvailableEncryption(b"fixture-only")))
    control = target.with_suffix(".txt")
    control.write_text("a reference to a file name only", encoding="utf-8")
    assert review_guard._scan_read_live(str(control), control) is None
    reason = review_guard._scan_read_live(str(target), target)
    if reason is None:
        raise _UnblockedKeyStore("the binary archive was available to Read")
    assert reason.startswith("Blocked Read") and "fixture-only" not in reason


def test_kubernetes_yaml_base64_key_in_a_prompt_is_masked_in_full():
    import base64

    body = hashlib.sha256(b"D16 synthetic body").hexdigest()
    block = "-----BEGIN " + "RSA PRIVATE KEY-----\n" + (body + "\n") * 12 + "-----END " + "RSA PRIVATE KEY-----\n"
    encoded = base64.b64encode(block.encode()).decode()
    before = "apiVersion: v1\nkind: Secret\nmetadata:\n  name: fixture\ntype: Opaque\ndata:\n  jwtRS256.key: "
    after = "\n  description: unrelated\n"
    result = secret_mask.masked(before + encoded + after, "kubernetes-manifests/jwt-secret.yaml")
    assert result["text"][len(before):len(before) + len(encoded)] == "*" * len(encoded)
    assert result["text"].endswith(after) and body not in result["text"]
    assert secret_mask.masked(before + "bm90LWEta2V5" + after, "jwt-secret.yaml")["found"] == 0


def test_plist_markup_closes_the_google_key_in_mcp_numbered_source():
    value = "AI" + "za" + hashlib.sha256(b"D16 synthetic plist").hexdigest()[:35]
    before = "5: <key>API_KEY</key>\n6: <string>"
    after = "</string>\n7: <string>città</string>\n"
    packet = {"path": "GoogleService-Info.plist", "blocks": [
        {"start": 5, "end": 7, "source": before + value + after}]}
    result = secret_mask.tool_result(packet)
    assert result["masked_secrets"] >= 1
    assert result["blocks"][0]["source"] == before + "*" * len(value) + after
