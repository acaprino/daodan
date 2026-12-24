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


# -- D16.4: a private value given in the conversation across every guarded channel and the two sealed files -----------

CONVERSATION_CANARIES = {
    **TEXTS,
    "opaque-user-secret": ("config/runtime.txt", "connecting with token=", "shop-vault-" + _hex("conversation-only")[:32], "\n"),
}


@pytest.mark.parametrize("path, before, value, after", CONVERSATION_CANARIES.values(), ids=CONVERSATION_CANARIES)
def test_a_value_given_in_the_conversation_never_leaves_any_channel_or_sealed_file_in_clear(
    monkeypatch, tmp_path, path, before, value, after,
):
    """D16.4. Follow a value entered in the conversation through vault, dialogue, container logs, run records,
    `attempts.jsonl`, prompts, review reports, `.daodan` project file, plain copy, export, and password-protected copy."""
    import threading
    import time
    from daodan.core import commands, egress, sealing, vault
    from daodan.core.delegated_tasks import module_commands
    from daodan.core.dynamic import app as dyn_app, recipe, start_dialogue, ui_dialogue

    vault_phrase = _hex(f"vault:{path}")[:20]
    copy_phrase = _hex(f"copy:{path}")[:20]
    shared = tmp_path / "shared"
    for mod in (egress, ui_dialogue, commands):
        monkeypatch.setattr(mod, "shared_cache_dir", lambda: shared, raising=False)
    monkeypatch.setenv(egress.ANSWERS, "app")
    monkeypatch.setattr(ui_dialogue, "POLL", 0.01)
    monkeypatch.setattr(sealing, "COST", {"n": 2**4, "r": 8, "p": 1})
    monkeypatch.delenv(vault.KEY_ENV, raising=False)
    vault.close()

    root = tmp_path / "shop"
    (root / "api").mkdir(parents=True)
    (root / "api/package.json").write_text("{}", encoding="utf-8")
    (root / "app.py").write_text("import os\nSECRET = os.environ.get('SHOP_JWT_SECRET')\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    project_key = str(root)

    start_entry = {
        "kind": "starts", "root": "api", "mode": "start", "runner": "npm", "port": None, "needs_build": False,
        "source": "project", "declared_in": "api/package.json#scripts.start", "argv": ["npm", "run", "start"],
    }
    premap_record = {"starts": [start_entry], "units": [{"root": "api", "kind": "npm-package"}]}

    stop_answering = False

    def responder():
        while not stop_answering:
            for item in ui_dialogue.messages(project_key)["messages"]:
                if item["kind"] == "ask" and item["state"] == "waiting" and item.get("id"):
                    given = vault_phrase if (item.get("ask") or {}).get("password") else value
                    ui_dialogue.reply(project_key, item["id"], given)
            time.sleep(0.01)

    worker = threading.Thread(target=responder, daemon=True)
    apps_dir = tmp_path / "apps-out"
    log_dir = tmp_path / "phase-log"
    log_dir.mkdir()
    call_count = 0

    def fake_run(picks, choices, _again=False):
        nonlocal call_count
        call_count += 1
        planned = dyn_app.plan(premap_record, project=root, picked=picks, choices=choices, verify=False, explore=False)
        attempts = recipe.predict(apps_dir, premap_record, planned, root, picks, choices)

        def execute_once():
            if call_count == 1:
                return {
                    "state": "ran", "kept": 0,
                    "apps": [{**start_entry, "state": "not_started", "exit": 1}],
                    "gaps": [{"kind": "app_not_started", "path": start_entry["declared_in"],
                              "detail": "npm run start in api ended: set SHOP_JWT_SECRET first"}],
                }
            slot = commands.env_slot_key("starts", "api")
            user_vals = commands.env_values(project_key).get(slot) or {}
            assert user_vals == {"SHOP_JWT_SECRET": value}
            hidden = {"user": dict(user_vals)}
            hide = container.masker(hidden)
            withheld: list[dict] = []

            def attached(_engine, _box, handle, *_args, **_opts):
                handle.write(f"error in api with {before}{value}{after}".encode())
                return 1

            monkeypatch.setattr(container, "cli", lambda *_a, **_kw: subprocess.CompletedProcess([], 0, b"", b""))
            monkeypatch.setattr(container, "attached", attached)
            scratch = tmp_path / f"scratch-{call_count}"
            scratch.mkdir(exist_ok=True)
            token = container.RUN_OUTPUT.set(container.RunOutput(scratch, hidden, hide, withheld, private=True))
            try:
                phase_row = container.phase(
                    types.SimpleNamespace(name="fake", argv=["fake"], check=lambda: None), "execute",
                    image="image", command=["print"], network="none", env=dict(user_vals), timeout=5,
                    copy=None, limits={"memory": 1, "pids": 1}, outputs=[], out_dir=log_dir,
                )
                raw_gap = f"npm run start in api exited 1: {before}{value}{after}"
                checked_gap = container._checked_output([raw_gap], hide, withheld)
                safe_detail = checked_gap[0] if checked_gap else "output withheld"
            finally:
                container.RUN_OUTPUT.reset(token)
            assert phase_row["outcome"] == "exited"
            return {
                "state": "ran", "kept": 0,
                "apps": [{**start_entry, "state": "not_started", "exit": 1,
                          "voices": [{"voice": "start", "state": "failed", "exit_code": 1, "gap": "app_not_started"}]}],
                "gaps": [*withheld, {"kind": "app_not_started", "path": start_entry["declared_in"], "detail": safe_detail}],
            }

        return recipe.recorded(apps_dir, attempts, planned, execute_once)

    try:
        worker.start()
        try:
            seen, last = start_dialogue.explore(
                fake_run, premap_record, [start_entry], None, project_key,
                lambda: ["SECRET = os.environ.get('SHOP_JWT_SECRET')"],
            )
        finally:
            stop_answering = True
            worker.join(5)

        assert call_count == 2 and vault.state() == "open"

        # 1. Vault and conversation files: encrypted in vault, masked in dialogue, no plain env-values file
        vault_raw = vault.path().read_text(encoding="utf-8")
        dialogue_raw = (shared / ui_dialogue.FILE).read_text(encoding="utf-8")
        dialogue_view = json.dumps(ui_dialogue.messages(project_key))
        assert not (shared / commands.PLAIN["values"]).exists()
        for text in (vault_raw, dialogue_raw, dialogue_view):
            assert not in_clear(value, text) and vault_phrase not in text
        assert "SHOP_JWT_SECRET" not in vault_raw

        # 2. Container log and run records
        log_text = (log_dir / "execute.log").read_text(encoding="utf-8")
        assert "[user:SHOP_JWT_SECRET]" in log_text and not in_clear(value, log_text)
        record_text = json.dumps({"seen": seen, "last": last})
        assert not in_clear(value, record_text)

        # 3. Start recipe record (`attempts.jsonl`)
        attempts_path = apps_dir / recipe.FILE
        attempts_rows = recipe.read(apps_dir)
        attempts_text = attempts_path.read_text(encoding="utf-8")
        assert [row["event"] for row in attempts_rows] == ["predicted", "ended", "predicted", "ended"]
        assert not in_clear(value, attempts_text)

        # 4. Prompts to the model (both diagnostic report from the run and direct prompt masking)
        diag = module_commands.report(seen["apps"][0], seen["gaps"], lambda _voice: log_text) or {}
        prompt_inputs = [
            llm_orchestrator.mask_prompt(json.dumps(diag), path),
            delegated_tasks._masked(log_text),
        ]
        if path in dict(val[:2] for val in TEXTS.values()):
            prompt_inputs.append(llm_orchestrator.mask_prompt(before + value + after, path))
        for sent in prompt_inputs:
            assert not in_clear(value, sent)

        # 5. HTML review report
        finding = {"severity": "high", "title": "startup failure", "file": "app.py", "line": 2,
                   "evidence": seen["gaps"][-1]["detail"], "fix": "configure vault"}
        report_html = review_html.render([finding], [g["detail"] for g in seen["gaps"]], root=root)
        assert not in_clear(value, report_html)

        # 6. Project file (`.daodan`), plain copy, visual export, and password-protected copy
        service = mcp_service.MapService(root)
        service.create_run(".", "r1", engine=False)
        run_dir = root / ".daodan/map/runs/r1"
        (run_dir / "dynamic-runs/app").mkdir(parents=True, exist_ok=True)
        (run_dir / "dynamic-runs/app" / recipe.FILE).write_text(attempts_text, encoding="utf-8")
        saved = tmp_path / "out/shop.daodan"
        copied = tmp_path / "out/copy.daodan"
        protected = tmp_path / "out/protected.daodan"
        project_recording.record(run_dir, visual.build_envelope(run_dir, symbols=False),
                                 path=saved, name="shop", via="app", initiated_by=None)
        project_file.copy(saved, copied)
        exported = (visual.export(run_dir, tmp_path / "export") / "visual.json").read_text(encoding="utf-8")

        project_file.copy(saved, protected, sealed_with=sealing.key_of(copy_phrase))

        assert project_file.protected(protected)
        protected_raw = protected.read_text(encoding="utf-8")
        assert not in_clear(value, protected_raw) and copy_phrase not in protected_raw and "app.py" not in protected_raw
        key = project_file.unlock(protected, copy_phrase)
        with closing(project_file.open_project(protected, key=key)) as db:
            unlocked_dump = "\n".join(db.iterdump())
        assert "app.py" in unlocked_dump
        for channel_dump in (_dump(saved), _dump(copied), exported, unlocked_dump):
            assert not in_clear(value, channel_dump)
    finally:
        vault.close()
