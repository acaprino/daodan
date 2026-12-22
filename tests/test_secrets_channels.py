"""D16.2. The formats the corpus measure found unread, each at every channel Daodan guards.

The measure of `benchmarks/secret-detection` missed three PKCS#12 key stores, a PEM key in base64 in a Kubernetes Secret
and a Google API key closed by markup in a property list. A text leaves masked; a key store is withheld whole, since no
rule reads what it encrypts. Every value is made here, at run time.
"""
import asyncio
import base64
import functools
import hashlib
import json
import subprocess
import types
from contextlib import closing
from unittest import mock

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import pkcs12

from daodan.core import (container, delegated_tasks, llm_orchestrator, mcp_service, project_file, project_recording,
                         review_guard, review_html, secret_mask, visual)

PASSWORD = b"fixture-only"
STORE = "certs/store.p12"
PIECE = 16  # characters of a value that, read in a row anywhere, are the value in clear


def _hex(name: str) -> str:
    return hashlib.sha256(name.encode()).hexdigest()


@functools.cache
def store() -> bytes:
    return pkcs12.serialize_key_and_certificates(b"fixture", ec.generate_private_key(ec.SECP256R1()), None, None,
                                                 serialization.BestAvailableEncryption(PASSWORD))


def _key_block() -> str:
    body = "\n".join(_hex(f"synthetic key line {number}") for number in range(12))
    block = "-----BEGIN " + "RSA PRIVATE KEY-----\n" + body + "\n-----END " + "RSA PRIVATE KEY-----\n"
    return base64.b64encode(block.encode()).decode()


# format: the file that holds it, the text before the value, the value, the text after it
TEXTS = {
    "kubernetes-pem": ("k8s/jwt-secret.yaml", "apiVersion: v1\nkind: Secret\nmetadata:\n  name: jwt\ntype: Opaque\n"
                       "data:\n  jwtRS256.key: ", _key_block(), "\n  note: unrelated\n"),
    "plist-google-key": ("ios/GoogleService-Info.plist", '<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0">\n'
                         "<dict>\n\t<key>API_KEY</key>\n\t<string>", "AI" + "za" + _hex("synthetic plist")[:35],
                         "</string>\n\t<string>città</string>\n</dict>\n</plist>\n"),
}
text_formats = pytest.mark.parametrize("path, before, value, after", TEXTS.values(), ids=TEXTS)


def in_clear(value: str, text: str) -> bool:
    return any(value[at:at + PIECE] in text for at in range(len(value) - PIECE + 1))


@functools.cache
def _analysis(folder):
    """One analysis of a project that holds the three files, with its project file, a copy of it and its export."""
    root = folder / "shop"
    files = {STORE: store(), "app.py": b"def main():\n    return 1\n",
             **{path: (before + value + after).encode() for path, before, value, after in TEXTS.values()}}
    for name, data in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(data)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    service = mcp_service.MapService(root)
    service.create_run(".", "r1", engine=False)
    run = root / ".daodan/map/runs/r1"
    saved, copied = folder / "out/shop.daodan", folder / "out/copy.daodan"
    project_recording.record(run, visual.build_envelope(run, symbols=False), path=saved, name="shop", via="app",
                             initiated_by=None)
    project_file.copy(saved, copied)
    return types.SimpleNamespace(root=root, service=service, saved=saved, copied=copied,
                                 exported=visual.export(run, folder / "store") / "visual.json")


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    return tmp_path_factory.mktemp("channels")


@pytest.fixture
def analysed(folder):  # by function, as the shared fixtures that keep a test off the network are; analysed once
    return _analysis(folder)


def _dump(path) -> str:
    with closing(project_file.open_project(path)) as db:
        return "\n".join(db.iterdump())


def _logged(monkeypatch, folder, printed: bytes) -> bytes:
    """The log Daodan keeps of a phase whose command printed `printed`, in a run with no private value."""
    def attached(engine, box, handle, *_args, **_options):
        handle.write(printed)
        return 0

    monkeypatch.setattr(container, "cli", lambda *_args, **_options: subprocess.CompletedProcess([], 0, b"", b""))
    monkeypatch.setattr(container, "attached", attached)
    (folder / "scratch").mkdir()
    active = container.RUN_OUTPUT.set(container.RunOutput(folder / "scratch", {}, None, [], private=False))
    try:
        row = container.phase(types.SimpleNamespace(name="fake", argv=["fake"], check=lambda: None), "execute",
                              image="image", command=["print"], network="none", env={}, timeout=5, copy=None,
                              limits={"memory": 1, "pids": 1}, outputs=[], out_dir=folder)
    finally:
        container.RUN_OUTPUT.reset(active)
    assert row["outcome"] == "exited", row
    return (folder / "execute.log").read_bytes()


# -- the formats in a text: masked -----------------------------------------------------------------------------------

@text_formats
def test_a_prompt_to_the_model_holds_the_value_masked(path, before, value, after):
    text, sent, following = before + value + after, [], iter([before + value + after, None])
    engine = types.SimpleNamespace(run=lambda task, *_args: sent.append(task["prompt"]) or {"state": "done"})
    first = {"prompt": llm_orchestrator.mask_prompt(text)}  # as `App._engage` gives it
    llm_orchestrator.run_task(engine, first, lambda *_args, **_data: None, lambda: False,
                              next_prompt=lambda _outcome: next(following))
    sent += [llm_orchestrator.mask_prompt(text, path), delegated_tasks._masked(text)]
    assert sent == [before + "*" * len(value) + after] * 4


@text_formats
def test_the_source_read_through_mcp_holds_the_value_masked(analysed, path, before, value, after):
    packet = analysed.service.read("r1", [{"path": path, "full_file": True}])
    answer = secret_mask.tool_result(packet)  # what `mcp_server._invoke` sends
    [block] = answer["files"][0]["blocks"]
    lines = (before + "*" * len(value) + after).split("\n")
    assert block["source"] == "".join(f"{number}: {line}\n" for number, line in enumerate(lines, 1))
    assert in_clear(value, json.dumps(packet)) and not in_clear(value, json.dumps(answer))


@text_formats
def test_the_mcp_server_masks_the_value_in_a_result_and_in_an_error(path, before, value, after):
    pytest.importorskip("mcp")
    from daodan.core import mcp_server
    context = types.SimpleNamespace(report_progress=mock.AsyncMock())

    def refused():
        raise ValueError(f"cannot read {value}")
    answer = asyncio.run(mcp_server._invoke(context, lambda: {"source": before + value + after}))
    assert answer == {"source": before + "*" * len(value) + after, "masked_secrets": 1}
    with pytest.raises(mcp_server.ToolError) as said:
        asyncio.run(mcp_server._invoke(context, refused))
    assert str(said.value) == "cannot read " + "*" * len(value)


@text_formats
def test_the_log_of_a_run_holds_the_value_masked(monkeypatch, tmp_path, path, before, value, after):
    printed = (before + value + after).encode()
    assert _logged(monkeypatch, tmp_path, printed) == (before + "*" * len(value) + after).encode()


@text_formats
def test_the_review_page_holds_the_value_masked_in_the_cited_lines_and_in_the_record(analysed, path, before, value, after):
    finding = {"severity": "high", "title": "a key in the repository", "file": path, "line": before.count("\n") + 1,
               "evidence": f"the file holds {value}", "fix": "rotate it"}
    page = review_html.render([finding], [f"not checked: {value}"], root=analysed.root)
    assert "<mark>" in page and page.count("*" * len(value)) == 3  # the cited line, the evidence and the gap
    assert not in_clear(value, page)


@pytest.mark.parametrize("place", ["saved", "copied", "exported"])
@text_formats
def test_the_project_file_its_copy_and_the_export_do_not_hold_the_value(analysed, path, before, value, after, place):
    kept = getattr(analysed, place)
    text = kept.read_text(encoding="utf-8") if place == "exported" else _dump(kept)
    assert path in text  # the analysis recorded the file
    assert not in_clear(value, text)


# -- the key store: withheld whole ------------------------------------------------------------------------------------

def _event(root, tool, **given):
    return {"tool_name": tool, "cwd": str(root), "tool_input": given}


@pytest.mark.parametrize("name", ["certs/store.p12", "certs/release.pfx", "certs/debug.keystore", "certs/data"])
def test_a_review_does_not_read_a_key_store_whatever_its_name_and_searches_around_it(tmp_path, name):
    root = tmp_path / "shop"
    (root / name).parent.mkdir(parents=True)
    (root / name).write_bytes(store())
    (root / "certs/README.md").write_text("The store is made by the tests.\n", encoding="utf-8")
    guard = tmp_path / "review/.team-review/guard.json"
    policy = review_guard.write_policy(guard, root, [guard.parent])
    assert policy["forbidden_paths"] == [] and name not in policy["scanned_files"]
    assert policy["secretlint"]["findings"] == [{"path": name, "kinds": [secret_mask.KEY_STORE]}]
    env = {"DAODAN_REVIEW_GUARD": str(guard)}
    assert "is withheld whole" in review_guard.evaluate(_event(root, "Read", file_path=str(root / name)), env=env)
    assert review_guard.evaluate(_event(root, "Read", file_path=str(root / "certs/README.md")), env=env) is None
    # ripgrep prints no line of a binary, so a search of the whole project goes on. A store with no NUL among its first
    # bytes is searched as text, and refused.
    assert review_guard.evaluate(_event(root, "Grep", path=str(root), pattern="x"), env=env) is None
    with mock.patch.object(review_guard, "_searchable", lambda _path: True):
        assert name in review_guard.evaluate(_event(root, "Grep", path=str(root), pattern="x"), env=env)

    # A store the review's start did not see, a link to it, and a worker with no scan of the start.
    (root / "later").write_bytes(store())
    (root / "link.txt").symlink_to(root / "later")
    worker = {"agent_type": "senior-review:isolated-worker"}
    for event, given in ((_event(root, "Read", file_path=str(root / "later")), env),
                         (_event(root, "Read", file_path=str(root / "link.txt")), env),
                         ({**_event(root, "Read", file_path=str(root / name)), **worker}, {})):
        assert "is withheld whole" in review_guard.evaluate(event, env=given)


def test_mcp_gives_no_source_of_a_key_store(analysed):
    with pytest.raises(ValueError, match=f"path is not inventoried: {STORE}"):
        analysed.service.read("r1", [{"path": STORE, "full_file": True}])


def test_a_key_store_a_command_prints_does_not_open_from_the_log(monkeypatch, tmp_path):
    """A log is text: each byte that is no UTF-8 is lost before the log is written, so what stays is not the store."""
    assert pkcs12.load_pkcs12(store(), PASSWORD).key is not None
    log = _logged(monkeypatch, tmp_path, store())
    assert store() not in log
    with pytest.raises(ValueError):
        pkcs12.load_pkcs12(log, PASSWORD)


def test_the_review_page_shows_no_line_of_a_key_store(analysed):
    finding = {"severity": "high", "title": "a key store in the repository", "file": STORE, "line": 1}
    page = review_html.render([finding], [], root=analysed.root)
    assert "Not shown: a PKCS#12 key store is withheld whole." in page and "<mark>" not in page


@pytest.mark.parametrize("place", ["saved", "copied", "exported"])
def test_the_project_file_its_copy_and_the_export_hold_nothing_of_a_key_store(analysed, place):
    kept = getattr(analysed, place)
    text = kept.read_text(encoding="utf-8") if place == "exported" else _dump(kept)
    assert store()[:PIECE] not in kept.read_bytes()
    for form in (store().hex(), base64.b64encode(store()).decode()):
        assert not in_clear(form, text) and not in_clear(form.upper(), text)


# -- what tells a key store, and what stays unread --------------------------------------------------------------------

def _der(tag: int, *parts: bytes) -> bytes:
    body = b"".join(parts)
    size = len(body).to_bytes(max(1, (len(body).bit_length() + 7) // 8), "big")
    return bytes([tag]) + (size if len(body) < 0x80 else bytes([0x80 | len(size)]) + size) + body


VERSION, DATA = b"\x02\x01\x03", bytes.fromhex("06092a864886f70d010701")
SIGNED = DATA[:-1] + b"\x02"


def test_a_key_store_is_told_by_how_it_opens():
    key = ec.generate_private_key(ec.SECP256R1())
    old = (serialization.PrivateFormat.PKCS12.encryption_builder().kdf_rounds(1)
           .key_cert_algorithm(pkcs12.PBES.PBESv1SHA1And3KeyTripleDESCBC).build(PASSWORD))
    for encryption in (serialization.NoEncryption(), serialization.BestAvailableEncryption(PASSWORD), old):
        assert secret_mask.key_store(pkcs12.serialize_key_and_certificates(None, key, None, None, encryption))
    for size in (1, 200, 1000, 70_000, 17_000_000):  # each length of DER, in one to five bytes
        assert secret_mask.key_store(_der(0x30, VERSION, _der(0x30, DATA, b"\0" * size)))
    assert secret_mask.key_store(_der(0x30, VERSION, _der(0x30, SIGNED, b"\0" * 9)))
    assert secret_mask.key_store(b"\x30\x80" + VERSION + b"\x30\x80" + DATA + b"\xa0\x80")  # BER without a length


def test_other_files_are_no_key_store():
    key = ec.generate_private_key(ec.SECP256R1())
    der = [key.private_bytes(serialization.Encoding.DER, form, serialization.NoEncryption())
           for form in (serialization.PrivateFormat.PKCS8, serialization.PrivateFormat.TraditionalOpenSSL)]
    public = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    signed = _der(0x30, SIGNED, _der(0xa0, _der(0x30, VERSION)))  # a CMS message: its version is inside its content
    other_version = _der(0x30, b"\x02\x01\x02", _der(0x30, DATA, b"\0" * 9))
    for data in (b"", b"0", b"\x30", b"\x30\x85" + bytes(20), other_version, b"text\n", b"\x89PNG\r\n\x1a\n\0\0", b"PK\x03\x04\0\0", *der, public, signed, store()[:12],
                 b"\n" + store(), base64.b64encode(store())):
        assert not secret_mask.key_store(data)


def test_a_text_file_with_a_key_store_s_name_is_read_as_any_other(tmp_path):
    (tmp_path / "keystore.p12").write_text("a placeholder of the build\n", encoding="utf-8")
    assert review_guard._scan_read_live("keystore.p12", tmp_path / "keystore.p12") is None


def test_stores_in_base64_and_of_another_format_are_a_known_gap(tmp_path):
    """The benchmark's README lists both with their cause: no rule of the pinned catalogues reads a PKCS#12 store in
    base64, and the corpus measure counted no other format of store."""
    encoded = base64.b64encode(store()).decode()
    assert secret_mask.masked(f"kind: Secret\ndata:\n  keystore.p12: {encoded}\n", "k8s/tls.yaml")["found"] == 0
    java = b"\xfe\xed\xfe\xed\0\0\0\x02\0\0\0\x01"  # how a Java KeyStore (JKS) opens
    (tmp_path / "debug.jks").write_bytes(java + bytes(range(256)))
    assert review_guard._scan_read_live("debug.jks", tmp_path / "debug.jks") is None


def test_a_pem_key_in_base64_wrapped_over_lines_is_a_known_gap():
    """The benchmark's README lists it with its cause: the engine decodes each line of base64 alone, so the header and
    the body of the key never meet. `base64` wraps at 76 columns, and a YAML block scalar keeps the lines."""
    _path, before, value, _after = TEXTS["kubernetes-pem"]
    lines = "".join(f"    {value[at:at + 76]}\n" for at in range(0, len(value), 76))
    assert secret_mask.masked(f"{before}|\n{lines}", "k8s/jwt-secret.yaml")["found"] == 0
