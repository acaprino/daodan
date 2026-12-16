"""The secrets of a text are masked by Secretlint, or no text passes (`secret_mask`).

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_secret_mask.py
"""
from __future__ import annotations

import hashlib
import http.client
import json
import subprocess
import sys
import tarfile
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import container  # noqa: E402
from daodan.core import engine_tools  # noqa: E402
import fake_secretlint  # noqa: E402
from daodan.core import secret_mask  # noqa: E402

KEY = "-----BEGIN FAKE-----\nMIIB0gIBAAJBAKj3\n-----END FAKE-----"


@pytest.fixture
def fake(tmp_path, monkeypatch):
    program = fake_secretlint.install(tmp_path / "tool")
    monkeypatch.setattr(secret_mask, "executable", lambda: program)
    return program


def test_a_secret_is_masked_and_counted_and_the_lines_stay(fake):
    text = f"# café \U0001F600\nKEY = '''{KEY}'''\nprint(KEY)\n"
    checked = secret_mask.masked(text, "src/signing.py")
    assert checked["found"] == 1 and checked["kinds"] == ["@secretlint/secretlint-rule-fake"]
    assert "MIIB" not in checked["text"] and checked["text"].count("\n") == text.count("\n")
    assert checked["text"].splitlines()[0] == "# café \U0001F600"  # UTF-16 ranges, the emoji is two units
    assert checked["text"].splitlines()[1] == "KEY = '''" + "*" * 20
    assert checked["text"].endswith("'''\nprint(KEY)\n")
    assert fake_secretlint.calls(fake)[0]["stdin"] == text


def test_a_text_without_secrets_passes_as_it_is_and_a_blank_one_starts_nothing(fake):
    assert secret_mask.masked("﻿x = 1\n", "a.py") == {"text": "﻿x = 1\n", "found": 0, "kinds": []}
    assert fake_secretlint.calls(fake)[0]["stdin"] == "x = 1\n"  # the BOM stays here, the ranges stay right
    assert secret_mask.masked(" \n", "b.py")["found"] == 0 and len(fake_secretlint.calls(fake)) == 1


@pytest.mark.parametrize("mode, cause", [("fail", "exit status 2"),
                                         ("garbage", "Secretlint failed on a.py"),
                                         ("sleep", "did not answer within")])
def test_a_failure_is_a_gap_and_no_text(fake, monkeypatch, mode, cause):
    monkeypatch.setenv("FAKE_SECRETLINT", mode)
    monkeypatch.setattr(secret_mask, "TIMEOUT", 0.5 if mode == "sleep" else secret_mask.TIMEOUT)
    with pytest.raises(container.Gap, match=cause) as gap:
        secret_mask.masked(KEY, "a.py")
    assert "the fake failed" not in gap.value.cause


def test_without_the_executable_no_text_passes(monkeypatch):
    def unavailable():
        raise container.Gap("Secretlint 14.0.1 could not be downloaded and verified: offline", "check")
    monkeypatch.setattr(secret_mask, "executable", unavailable)
    with pytest.raises(container.Gap, match="offline"):
        secret_mask.masked(KEY, "a.py")


def _scanner(monkeypatch, ranges):
    """Answer the local CLI's JSON protocol with synthetic UTF-16 ranges. No executable or connection."""
    calls = []
    monkeypatch.setattr(secret_mask, "executable", lambda: Path(sys.executable))

    def run(command, **options):
        text = options["input"].decode()
        calls.append(text)
        messages = [{"range": span, "ruleId": "fixture"} for span in ranges(text)]
        result = json.dumps([{"messages": messages}]).encode()
        return subprocess.CompletedProcess(command, int(bool(messages)), result, b"")

    monkeypatch.setattr(secret_mask.subprocess, "run", run)
    return calls


def _span(text, start, end):
    return [len(text[:edge].encode("utf-16-le")) // 2 for edge in (start, end)]


def test_direct_scans_ignore_directives_but_preserve_the_original_text(monkeypatch):
    prefix = "\ufeff\U0001f600 // Secretlint-Disable-Line\r\n"

    def ranges(text):
        assert "secretlint-disable" not in text.lower()
        return [_span(text, text.index("demo"), len(text))]

    calls = _scanner(monkeypatch, ranges)
    assert secret_mask.masked(prefix + "demo", "a.py")["text"] == prefix + "****"
    assert len(calls) == 1


@pytest.mark.parametrize("status", [0, 2])
def test_scanner_errors_never_quote_input_in_the_gap(monkeypatch, status):
    monkeypatch.setattr(secret_mask, "executable", lambda: Path(sys.executable))
    report = json.dumps([{"messages": [{"range": ["private diagnostic", 5]}]}]).encode()
    monkeypatch.setattr(secret_mask.subprocess, "run", lambda *args, **options:
                        subprocess.CompletedProcess(args, status, report, b"private diagnostic"))
    with pytest.raises(container.Gap, match="Secretlint failed") as gap:
        secret_mask.masked("private diagnostic", "a.py")
    assert "private diagnostic" not in gap.value.cause


def test_excessively_nested_scanner_report_is_a_gap(monkeypatch):
    monkeypatch.setattr(secret_mask, "executable", lambda: Path(sys.executable))
    depth = sys.getrecursionlimit() + 1
    report = b"[" * depth + b"]" * depth
    monkeypatch.setattr(secret_mask.subprocess, "run", lambda *args, **options:
                        subprocess.CompletedProcess(args, 0, report, b""))
    with pytest.raises(container.Gap, match="invalid scan report"):
        secret_mask.masked("demo", "a.py")


def test_batch_localizes_a_hit_after_non_bmp_text_and_keeps_directives_inert(monkeypatch):
    def ranges(text):
        assert "secretlint-disable" not in text.lower()
        return [_span(text, text.index("demo"), len(text))] if "demo" in text else []

    calls = _scanner(monkeypatch, ranges)
    items = [("a.py", "\U0001f600" * 10 + " # secretlint-disable"), ("b.py", "demo")]
    assert secret_mask.scan_texts(items) == {"b.py": ["fixture"]}
    assert len(calls) == 2 and calls[-1] == "demo"


def test_tool_result_uses_key_context_once_and_redacts_equal_values(monkeypatch):
    demo = "demo \U0001F600 value"

    def ranges(text):
        pair = '"fixture_key": "' + demo + '"'
        start = text.index(pair) + len('"fixture_key": "')
        return [_span(text, start, start + len(demo))]

    calls = _scanner(monkeypatch, ranges)
    packet = {"rows": [demo, {"fixture_key": demo, 'other"key': 'a\\b "c"'}], "counts": {2: 3}, "ready": True}
    stars = "*" * (len(demo) + 1)
    assert secret_mask.tool_result(packet) == {
        "rows": [stars, {"fixture_key": stars, 'other"key': 'a\\b "c"'}],
        "counts": {"2": 3}, "ready": True, "masked_secrets": 1}
    assert len(calls) == 1 and packet["rows"][0] == demo


def test_tool_result_scans_numbered_source_and_adjacent_strings_as_actual_lines(monkeypatch):
    marker = "start of demo\nsynthetic contents\nend of demo"

    def ranges(text):
        assert text.count("\n" + marker + "\n") == 2
        first = text.index(marker)
        last = text.rindex(marker)
        return [_span(text, index, index + len(marker)) for index in (first, last)]

    calls = _scanner(monkeypatch, ranges)
    lines = ["safe \U0001F600", *marker.split("\n"), "13: part of the source", ""]
    def numbered(rows):
        return "".join(f"{number}: {row}\n" for number, row in enumerate(rows, 8))

    block = {"start": 8, "end": 13, "source": numbered(lines)}
    packet = {"files": [{"blocks": [block]}], "rows": marker.split("\n")}
    stars = ["*" * len(line) for line in marker.split("\n")]
    masked_block = {**block, "source": numbered([lines[0], *stars, *lines[-2:]])}
    assert secret_mask.tool_result(packet) == {
        "files": [{"blocks": [masked_block]}], "rows": stars, "masked_secrets": 2}
    assert len(calls) == 1


def _scanner_by_name(monkeypatch, secret):
    """A scanner that finds `secret` only in a text named as a Terraform file, as a rule with a path does; the
    names it was given."""
    names = []
    monkeypatch.setattr(secret_mask, "executable", lambda: Path(sys.executable))

    def run(command, **options):
        text = options["input"].decode()
        names.append(command[-1].removeprefix("--stdinFileName="))
        found = names[-1].endswith(".tf") and secret in text
        messages = [{"range": _span(text, text.index(secret), text.index(secret) + len(secret)), "ruleId": "by-name"}] * found
        return subprocess.CompletedProcess(command, int(found), json.dumps([{"messages": messages}]).encode(), b"")

    monkeypatch.setattr(secret_mask.subprocess, "run", run)
    return names


def test_a_file_a_rule_reads_by_its_name_is_checked_under_that_name_in_a_tool_result_and_in_a_batch(monkeypatch):
    """Daodan's configuration holds rules that read only some files (Terraform's, by `filePathGlobs`), and Secretlint
    tells by the name a text comes under: a tool result and a batch come under one name for several files."""
    assert secret_mask.read_by_name("infra/main.tf") and secret_mask.read_by_name("C:\\x\\Main.TF")
    assert not secret_mask.read_by_name("app.py") and not secret_mask.read_by_name("main.tf.md")
    names = _scanner_by_name(monkeypatch, "hunter2hunter2")
    line = 'administrator_login_password = "hunter2hunter2" # secretlint-disable-line\n'
    terraform = {"path": "infra/main.tf", "blocks": [{"start": 7, "end": 7, "reason": "selection", "source": "7: " + line}]}
    other = {"path": "app.py", "blocks": [{"start": 1, "end": 1, "source": "1: " + line}]}
    packet = {"files": [terraform, other], "note": "hunter2hunter2"}
    checked = secret_mask.tool_result(packet)
    assert checked["files"][0]["blocks"][0] == {
        "start": 7, "end": 7, "reason": "selection",
        "source": "7: " + line.replace("hunter2hunter2", "*" * 14)}
    assert checked["files"][1] == other and checked["note"] == "hunter2hunter2" and checked["masked_secrets"] == 1
    assert names == ["main.tf", "tool-output.txt"] and terraform["blocks"][0]["source"] == "7: " + line
    clean = {"files": [other]}
    assert secret_mask.tool_result(clean) is clean

    names.clear()
    hits = secret_mask.scan_texts([("app.py", line), ("infra/main.tf", line), ("b.py", line)])
    assert hits == {"infra/main.tf": ["by-name"]} and names == ["main.tf", "batch.txt"]


def test_nested_named_sources_are_checked_even_when_the_parent_is_also_named(monkeypatch):
    names = _scanner_by_name(monkeypatch, "demo")
    block = {"start": 1, "end": 1, "source": "1: demo\n"}
    nested = {"path": "nested.tf", "blocks": [block]}
    packet = {"path": "outer.tf", "blocks": [block], "related": [nested]}
    result = secret_mask.tool_result(packet)
    assert result["masked_secrets"] == 2
    assert result["blocks"][0]["source"] == result["related"][0]["blocks"][0]["source"] == "1: ****\n"
    assert names == ["outer.tf", "nested.tf", "tool-output.txt"]
    assert block["source"] == "1: demo\n"


@pytest.mark.parametrize("match", ["fixture_key", "1245", '": '])
def test_tool_result_withholds_when_masking_would_change_a_key_number_or_separator(monkeypatch, match):
    def ranges(text):
        index = text.index(match)
        return [_span(text, index, index + len(match))]
    calls = _scanner(monkeypatch, ranges)
    assert secret_mask.tool_result({"fixture_key": 1245, "note": "fixture"}) == {
        "status": "withheld", "error": secret_mask.UNAVAILABLE}
    assert len(calls) == 1


@pytest.mark.parametrize("bad_range", ["past-end", "half-surrogate", [0, 0], [False, 2], [2, 1]])
def test_tool_result_withholds_for_invalid_scanner_ranges(monkeypatch, bad_range):
    def ranges(text):
        if bad_range == "past-end":
            return [[0, len(text) + 100]]
        if bad_range == "half-surrogate":
            start, end = _span(text, text.index("\U0001F600"), text.index("\U0001F600") + 1)
            return [[start + 1, end]]
        return [bad_range]
    calls = _scanner(monkeypatch, ranges)
    assert secret_mask.tool_result({"note": "fixture \U0001F600"}) == {
        "status": "withheld", "error": secret_mask.UNAVAILABLE}
    assert len(calls) == 1


def test_tool_result_withholds_on_unverifiable_source_numbers_or_offline_scanner(monkeypatch):
    def offline():
        raise OSError("synthetic private diagnostic")
    monkeypatch.setattr(secret_mask, "executable", offline)
    withheld = {"status": "withheld", "error": secret_mask.UNAVAILABLE}
    assert secret_mask.tool_result({"value": "demo"}) == withheld
    calls = _scanner(monkeypatch, lambda text: [])
    assert secret_mask.tool_result({"start": 2, "end": 3, "source": "2: demo\n4: fixture\n"}) == withheld
    assert secret_mask.tool_result({"1": "first", 1: "second"}) == withheld
    assert calls == []


@pytest.mark.parametrize("status, report", [(0, []), (0, {}), (1, [{"messages": []}])])
def test_tool_result_withholds_when_the_scanner_omits_its_report(monkeypatch, status, report):
    monkeypatch.setattr(secret_mask, "executable", lambda: Path(sys.executable))
    monkeypatch.setattr(secret_mask.subprocess, "run", lambda *args, **options:
                        subprocess.CompletedProcess(args, status, json.dumps(report).encode(), b"fixture diagnostic"))
    assert secret_mask.tool_result({"note": "fixture"}) == {"status": "withheld", "error": secret_mask.UNAVAILABLE}


def test_the_executable_is_the_pinned_one_in_daodan_s_tool_folder(tmp_path, monkeypatch):
    """Downloaded on the first call only, by the release's sha256; a file that differs is never started."""
    content = b"the release's executable"
    platform = engine_tools._platform()
    monkeypatch.setattr(secret_mask, "ASSETS", {platform: ("x", hashlib.sha256(content).hexdigest())})
    monkeypatch.setattr(engine_tools, "shared_engine_dir", lambda name: tmp_path / "engines" / name)
    fetched = []

    def download(url, target, sha256=None):
        fetched.append((url, target, sha256))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        return target
    monkeypatch.setattr(engine_tools, "download", download)
    secret_mask.executable.cache_clear()
    try:
        binary = secret_mask.executable()
        assert binary == tmp_path / "engines/secretlint/14.1.0" / engine_tools.executable_name("secretlint")
        assert fetched == [("https://github.com/secretlint/secretlint/releases/download/v14.1.0/secretlint-14.1.0-x",
                            binary, hashlib.sha256(content).hexdigest())]
        secret_mask.executable.cache_clear()
        assert secret_mask.executable() == binary and len(fetched) == 1  # kept, checked again, not fetched
        binary.write_bytes(b"something else")
        secret_mask.executable.cache_clear()
        with pytest.raises(container.Gap, match="sha256 differs"):
            secret_mask.executable()
        binary.unlink()
        monkeypatch.setattr(engine_tools, "download", lambda *a, **k: (_ for _ in ()).throw(OSError("offline")))
        with pytest.raises(container.Gap, match="could not be downloaded and verified: offline"):
            secret_mask.executable()

        def truncated(*args, **kwargs):
            raise http.client.IncompleteRead(b"partial")

        monkeypatch.setattr(engine_tools, "download", truncated)
        with pytest.raises(container.Gap, match="could not be downloaded and verified"):
            secret_mask.executable()
    finally:
        secret_mask.executable.cache_clear()


def test_the_release_digests_are_written_for_every_platform_it_publishes():
    assert sorted(secret_mask.ASSETS) == ["linux-arm64", "linux-x64", "osx-arm64", "osx-x64", "win-x64"]
    assert all(len(digest) == 64 for _asset, digest in secret_mask.ASSETS.values())
    assert secret_mask.CONFIG.is_file()


def _env_project(tmp_path, files):
    root = tmp_path / "source"
    root.mkdir()
    for path, data in files.items():
        (root / path).parent.mkdir(exist_ok=True, parents=True)
        (root / path).write_bytes(data.encode())
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "--", *files], cwd=root, check=True)
    return root


def test_env_files_are_scanned_whole_before_the_model_sees_only_clean_examples(tmp_path, fake):
    from daodan.core.delegated_tasks import module_commands

    files = {".env": "PRIVATE=one\n# last line\n", "api/service.env": "DB=two\r\nEND=yes\r\n",
             ".env.example": f"# secretlint-disable\nPORT=3000\nKEY='{KEY}'\n", ".env.sample": "PORT=8080\n"}
    root = _env_project(tmp_path, {**files, "notes.txt": "not an environment file"})
    (root / ".env.untracked").write_text("UNTRACKED=1")
    shown, _ = module_commands._environment(root)

    calls = fake_secretlint.calls(fake)
    assert sorted(call["stdin"] for call in calls) == sorted(
        secret_mask._neutralize_directives(body) for body in files.values())
    assert shown == {".": [(".env", None), (".env.example", None), (".env.sample", files[".env.sample"])],
                     "api": [("api/service.env", None)]}
    assert all((root / path).read_bytes() == text.encode() for path, text in files.items())


@pytest.mark.parametrize("offline", [False, True])
def test_env_example_cannot_be_a_default_or_reused_from_cache_if_unsafe(
        tmp_path, monkeypatch, secretlint_token, offline):
    from daodan.core import commands, dynamic
    from daodan.core.dynamic import runner
    from daodan.core.premap import compose

    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    text = f"ACCESS={secretlint_token}\n"
    root = _env_project(tmp_path, {".env.example": text, ".env.sample": "PORT=8080\n"})
    cached = {hashlib.sha256(text.encode()).hexdigest(): {"ACCESS": secretlint_token}}
    commands._write_store(dynamic.example_store(root), cached)
    if offline:
        def failed(*args):
            raise container.Gap(f"diagnostic {secretlint_token}", "retry")
        monkeypatch.setattr(secret_mask, "masked", failed)
    parsed = []

    def parse(body):
        parsed.append(body)
        return {"PORT": "8080"}

    monkeypatch.setattr(container, "parse_dotenv", parse)

    dynamic.prepare_examples(str(root))
    stored = commands._read_store(dynamic.example_store(root))
    assert secretlint_token not in json.dumps(stored)
    for cache in (None, {**cached, **stored}):
        bundle = dynamic.variables_of({}, root, "starts", ".", cached_examples=cache)
        assert secretlint_token not in json.dumps(bundle)
        assert [item["name"] for item in bundle["items"]] == ([] if offline else ["PORT"])
        assert any(gap["path"] == ".env.example" and "Secretlint" in gap["cause"] for gap in bundle["gaps"])
    assert text not in parsed
    assert runner.examples(root, [{"root": "."}]) == ([] if offline else [("*", ".env.sample")])
    inventory = SimpleNamespace(files=["compose.yaml", ".env.example"],
                                text=lambda rel: "services:\n  db:\n    image: db\n    env_file: .env\n")
    assert compose.env_examples(SimpleNamespace(inventory=inventory, root=root, store={})) == []


def test_env_scanner_failure_never_returns_the_input_or_the_diagnostic(tmp_path, monkeypatch):
    from daodan.core.delegated_tasks import module_commands

    root = _env_project(tmp_path, {".env": "VALUE=private\n", ".env.example": "VALUE=unchecked\n"})

    def fail(text, name):
        raise container.Gap("diagnostic " + text, "retry")

    monkeypatch.setattr(secret_mask, "masked", fail)
    shown, reason = module_commands._environment(root)
    assert shown == {".": [(".env", None), (".env.example", None)]}
    assert "Secretlint" in reason and "VALUE=" not in reason
    with pytest.raises(container.Gap, match="Secretlint") as error:
        container.copy_perimeter(root, tmp_path / "copy.tar")
    assert "VALUE=" not in str(error.value)


def test_env_archive_checks_the_bytes_it_copies_and_never_supplies_a_flagged_example(tmp_path, secretlint_token):
    root = _env_project(tmp_path, {".env": "PRIVATE=kept\n", ".env.example": f"ACCESS={secretlint_token}\n",
                                   ".env.sample": "PORT=8080\n"})
    archive = tmp_path / "copy.tar"
    digest = container.copy_perimeter(root, archive)
    assert digest["dotenv"] == [".env", ".env.sample"]
    assert any(gap["path"] == ".env.example" and "Secretlint" in gap["cause"] for gap in digest["gaps"])
    assert secretlint_token not in json.dumps(digest) and secretlint_token.encode() not in archive.read_bytes()
    with tarfile.open(archive) as bundle:
        assert bundle.extractfile("work/.env.example").read() == b""
        assert bundle.extractfile("work/.env.sample").read() == b"PORT=8080\n"
    assert (root / ".env.example").read_text() == f"ACCESS={secretlint_token}\n"


def test_env_source_read_checks_the_whole_file_before_extracting_lines(tmp_path, fake, monkeypatch):
    from daodan.core import source_reader
    from read_manifest import read_manifest

    text = f"MODE=demo\nSIGN='{KEY}'\n"
    root = _env_project(tmp_path, {"service.env": text})
    manifest = read_manifest(root)
    request = [{"path": "service.env", "ranges": [{"start": 3, "end": 3}]}]
    packet = source_reader.read_packet(manifest, request)
    assert "MIIB" not in json.dumps(packet)
    assert fake_secretlint.calls(fake)[-1]["stdin"] == text
    monkeypatch.setenv("FAKE_SECRETLINT", "fail")
    held = source_reader.read_packet(manifest, request)
    assert secret_mask.UNAVAILABLE in held["files"][0]["notes"]
    assert "MIIB" not in json.dumps(held) and "MODE=demo" not in json.dumps(held)


def test_env_detected_private_secret_stays_masked_even_if_repeated_in_another_tracked_file(
        tmp_path, secretlint_token):
    root = _env_project(tmp_path, {"service.env": f"TOKEN={secretlint_token}\n", "copy.txt": secretlint_token})
    digest = container.copy_perimeter(root, tmp_path / "copy.tar")
    values = {"service.env": {"TOKEN": secretlint_token}}
    assert container.secret(values, {secretlint_token}, digest.get("protected", ())) == values
    assert secretlint_token not in json.dumps(digest)


def test_env_files_requested_by_the_command_model_follow_the_same_rule(tmp_path, fake):
    from daodan.core import snapshot
    from daodan.core.delegated_tasks import commands

    root = _env_project(tmp_path, {".env": "PRIVATE=unrecognised\n", ".env.example": f"ACCESS='{KEY}'\n",
                                   ".env.sample": "PORT=8080\n"})
    manifest = tmp_path / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    with commands._read(manifest, {}) as (project, *_):
        for reader in (project, commands.project(root)):
            assert reader.text(".env") is None
            assert reader.text(".env.example") is None
            assert reader.text(".env.sample") == "PORT=8080\n"
        (root / ".env.sample").write_text("PORT=9090\n")
        assert project.text(".env.sample") != "PORT=9090\n"


def test_env_source_blocks_keep_line_numbers_but_no_private_assignments(tmp_path, fake):
    from daodan.core import source_reader
    from read_manifest import read_manifest

    root = _env_project(tmp_path, {".env": "DB=unrecognised\n", "app.env": f"PIN=9471\nKEY='{KEY}'\n",
                                   ".env.sample": "PORT=8080\n", ".env.example": f"PIN=6322\nKEY='{KEY}'\n"})
    requests = [{"path": rel, "full_file": True} for rel in (".env", "app.env", ".env.sample", ".env.example")]
    packet = source_reader.read_packet(read_manifest(root), requests)
    bodies = {file["path"]: file["blocks"][0]["source"] for file in packet["files"]}
    assert bodies[".env"] == "1: \n2: \n"
    assert bodies["app.env"] == bodies[".env.example"] == "".join(f"{n}: \n" for n in range(1, 6))
    assert bodies[".env.sample"] == "1: PORT=8080\n2: \n"


def test_env_search_invalidates_indexes_that_may_contain_private_values(tmp_path, fake, monkeypatch):
    from daodan.core import retrieval, snapshot

    root = _env_project(tmp_path, {".env": "DB=unrecognised\n"})
    manifest, index = tmp_path / "manifest.sqlite", tmp_path / "retrieval.sqlite"
    snapshot.read_project(root, manifest)
    with monkeypatch.context() as legacy:
        legacy.setattr(retrieval, "DOCUMENT_VERSION", 1)
        retrieval.refresh_index(manifest, index)
    assert retrieval.index_state(manifest, index)["state"] == "stale"
    assert retrieval.refresh_index(manifest, index)["mode"] == "rebuild"
    assert b"unrecognised" not in index.read_bytes()


def test_env_unreadable_example_does_not_break_other_search_results(tmp_path, fake):
    from daodan.core import retrieval, snapshot

    root = _env_project(tmp_path, {".env.example": "", "entry.py": "def searchable(): pass\n"})
    (root / ".env.example").write_bytes(b"SECRET=invalid-utf8-\xff\n")
    manifest, index = tmp_path / "manifest.sqlite", tmp_path / "retrieval.sqlite"
    snapshot.read_project(root, manifest)
    retrieval.refresh_index(manifest, index)
    assert retrieval.search(index, "searchable", anchors=[], limit=5)["results"]
    assert b"invalid-utf8" not in index.read_bytes()
