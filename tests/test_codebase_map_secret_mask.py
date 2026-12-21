"""The secrets of a text are masked by Daodan's engine, or no text passes (`secret_mask`).

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_secret_mask.py
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tarfile
import tracemalloc
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import container  # noqa: E402
from daodan.core import secret_mask  # noqa: E402
from daodan.secrets import engine  # noqa: E402

KEY = "ghp_" + "a1B2" * 9  # a GitHub token by its form: Secretlint's `github` rule and Betterleaks's `github-pat`


@pytest.fixture
def seen(monkeypatch):
    """The `(text, name)` each check gave the engine; the engine itself answers."""
    real, calls = secret_mask._engine(), []

    class Recording:
        by_name = staticmethod(real.by_name)

        @staticmethod
        def findings(text, name=""):
            calls.append((text, name))
            return real.findings(text, name)

    monkeypatch.setattr(secret_mask, "_engine", Recording)
    return calls


def test_a_secret_is_masked_and_counted_and_the_lines_stay(seen):
    text = f"# café \U0001F600\nKEY = '{KEY}'\nprint(KEY)\n"
    checked = secret_mask.masked(text, "src/signing.py")
    assert checked["found"] == 1 and checked["kinds"] == ["github.pat"]
    assert KEY not in checked["text"] and checked["text"].count("\n") == text.count("\n")
    assert checked["text"].splitlines()[0] == "# café \U0001F600"  # UTF-16 ranges, the emoji is two units
    assert checked["text"].splitlines()[1] == "KEY = '" + "*" * len(KEY) + "'"
    assert checked["text"].endswith("'\nprint(KEY)\n")
    assert seen == [(text, "src/signing.py")]


def test_a_text_without_secrets_passes_as_it_is_and_a_blank_one_asks_nothing(seen):
    assert secret_mask.masked("\ufeffx = 1\n", "a.py") == {"text": "\ufeffx = 1\n", "found": 0, "kinds": []}
    assert seen == [("x = 1\n", "a.py")]  # the BOM stays here, the ranges stay right
    assert secret_mask.masked(" \n", "b.py")["found"] == 0 and len(seen) == 1


@pytest.mark.parametrize("head, secret, times", [
    ("", f"token={KEY}\n", 3), ("", "", 3), ("caf\u00e9\n", f"token={KEY}\n", 6), ("caf\u00e9\n", "", 6),
], ids=["ascii-with-a-secret", "ascii", "latin-with-a-secret", "latin"])
def test_a_large_text_is_masked_in_a_few_times_its_size(head, secret, times):
    """ENG-12: a 4 MB log took 7 times its size, 15 with an `é`: its UTF-8 and lower-case copies, CPython's three UCS-4
    characters a character to lower a text outside ASCII, the keyword automaton's UCS-4 copy of all of it, the copies
    before each offset, and the mask's UTF-16 copy and its edit (rules 38 to 40 of the benchmark)."""
    line = "2026-12-17T11:00:00Z INFO request id=0123456789abcdef user=alice host=api.local status=200\n"
    text = head + line * ((4 << 20) // len(line)) + secret + line * 100
    secret_mask._engine()  # compiled before the measure
    tracemalloc.start()
    try:
        checked = secret_mask.masked(text, "logs/app.log")
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert checked["found"] == bool(secret) and KEY not in checked["text"]
    assert peak < times * len(text)


def test_a_project_comment_cannot_turn_a_rule_off():
    for directive in ("// secretlint-disable-line", "# gitleaks:allow", "# betterleaks:allow", "# nosec"):
        assert KEY not in secret_mask.masked(f"token = '{KEY}' {directive}\n", "a.py")["text"], directive


def test_without_the_rules_no_text_passes(tmp_path, monkeypatch):
    secret_mask._engine.cache_clear()
    monkeypatch.setattr(secret_mask, "RULES", tmp_path / "missing.json")
    try:
        with pytest.raises(container.Gap, match="secret rules could not be loaded"):
            secret_mask.masked(KEY, "a.py")
    finally:
        secret_mask._engine.cache_clear()


def test_a_text_that_cannot_be_read_is_a_gap_and_no_text():
    with pytest.raises(container.Gap, match="secret check failed on a.py"):
        secret_mask.masked(f"{KEY} \ud800", "a.py")


def test_scanner_errors_never_quote_input_in_the_gap(monkeypatch):
    class Broken:
        @staticmethod
        def findings(text, name):
            raise ValueError(text)

    monkeypatch.setattr(secret_mask, "_engine", Broken)
    with pytest.raises(container.Gap, match="secret check failed") as gap:
        secret_mask.masked("private diagnostic", "a.py")
    assert "private diagnostic" not in gap.value.cause


def _scanner(monkeypatch, ranges):
    """An engine that finds the synthetic UTF-16 ranges `ranges(text)` gives; the texts it was given."""
    calls = []

    class Synthetic:
        @staticmethod
        def by_name(name):
            return False

        @staticmethod
        def findings(text, name=""):
            calls.append(text)
            found = []
            for start, end in ranges(text):
                if not (type(start) is int and type(end) is int):
                    raise ValueError(f"range {start}..{end} is not one")
                found.append(engine.Finding("fixture", _offset(text, start), _offset(text, end)))
            return found

    monkeypatch.setattr(secret_mask, "_engine", Synthetic)
    return calls


def _offset(text, units):
    """The character offset of `units` UTF-16 code units into `text`, past its end when they are."""
    count = 0
    for index, character in enumerate(text):
        if count >= units:
            return index
        count += 2 if ord(character) > 0xFFFF else 1
    return len(text) + max(0, units - count)


def _span(text, start, end):
    return [len(text[:edge].encode("utf-16-le")) // 2 for edge in (start, end)]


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


def _scanner_by_name(monkeypatch):
    """The engine with its rules; the names it was given."""
    real, names = secret_mask._engine(), []

    class Naming:
        by_name = staticmethod(real.by_name)

        @staticmethod
        def findings(text, name=""):
            names.append(name)
            return real.findings(text, name)

    monkeypatch.setattr(secret_mask, "_engine", Naming)
    return names


def test_a_file_a_rule_reads_by_its_name_is_checked_under_that_name_in_a_tool_result_and_in_a_batch(monkeypatch):
    """The engine holds rules that read only some files (Betterleaks's `hashicorp-tf-password` reads Terraform's, by
    its `path`), and tells by the name a text comes under: a tool result and a batch come under one name for several
    files."""
    assert secret_mask.read_by_name("infra/main.tf") and secret_mask.read_by_name("C:\\x\\Main.TF")
    assert not secret_mask.read_by_name("app.py") and not secret_mask.read_by_name("main.tf.md")
    names = _scanner_by_name(monkeypatch)
    line = 'administrator_login_password = "hunter2hunter2" # secretlint-disable-line\n'
    terraform = {"path": "infra/main.tf", "blocks": [{"start": 7, "end": 7, "reason": "selection", "source": "7: " + line}]}
    other = {"path": "app.py", "blocks": [{"start": 1, "end": 1, "source": "1: " + line}]}
    packet = {"files": [terraform, other], "note": "hunter2hunter2"}
    checked = secret_mask.tool_result(packet)
    assert checked["files"][0]["blocks"][0] == {
        "start": 7, "end": 7, "reason": "selection",
        "source": "7: " + line.replace('"hunter2hunter2"', "*" * 16)}  # the rule's secret holds its quotes
    assert checked["files"][1] == other and checked["note"] == "hunter2hunter2" and checked["masked_secrets"] == 1
    assert names == ["infra/main.tf", "tool-output.txt"] and terraform["blocks"][0]["source"] == "7: " + line
    clean = {"files": [other]}
    assert secret_mask.tool_result(clean) is clean

    names.clear()
    hits = secret_mask.scan_texts([("app.py", line), ("infra/main.tf", line), ("b.py", line)])
    assert hits == {"infra/main.tf": ["terraform.password"]} and names == ["app.py", "infra/main.tf", "b.py"]


def test_nested_named_sources_are_checked_even_when_the_parent_is_also_named(monkeypatch):
    names = _scanner_by_name(monkeypatch)
    block = {"start": 1, "end": 1, "source": '1: administrator_login_password = "hunter2hunter2"\n'}
    nested = {"path": "nested.tf", "blocks": [block]}
    packet = {"path": "outer.tf", "blocks": [block], "related": [nested]}
    result = secret_mask.tool_result(packet)
    assert result["masked_secrets"] == 2
    assert result["blocks"][0]["source"] == result["related"][0]["blocks"][0]["source"]
    assert "hunter2hunter2" not in result["blocks"][0]["source"]
    assert names == ["outer.tf", "nested.tf", "tool-output.txt"]
    assert "hunter2hunter2" in block["source"]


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
        raise container.Gap("synthetic private diagnostic", "retry")
    monkeypatch.setattr(secret_mask, "_engine", offline)
    withheld = {"status": "withheld", "error": secret_mask.UNAVAILABLE}
    assert secret_mask.tool_result({"value": "demo"}) == withheld
    calls = _scanner(monkeypatch, lambda text: [])
    assert secret_mask.tool_result({"start": 2, "end": 3, "source": "2: demo\n4: fixture\n"}) == withheld
    assert secret_mask.tool_result({"1": "first", 1: "second"}) == withheld
    assert calls == []


def _env_project(tmp_path, files):
    root = tmp_path / "source"
    root.mkdir()
    for path, data in files.items():
        (root / path).parent.mkdir(exist_ok=True, parents=True)
        (root / path).write_bytes(data.encode())
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "--", *files], cwd=root, check=True)
    return root


def test_env_files_are_scanned_whole_before_the_model_sees_only_clean_examples(tmp_path, seen):
    from daodan.core.delegated_tasks import module_commands

    files = {".env": "PRIVATE=one\n# last line\n", "api/service.env": "DB=two\r\nEND=yes\r\n",
             ".env.example": f"# secretlint-disable\nPORT=3000\nKEY='{KEY}'\n", ".env.sample": "PORT=8080\n"}
    root = _env_project(tmp_path, {**files, "notes.txt": "not an environment file"})
    (root / ".env.untracked").write_text("UNTRACKED=1")
    shown, _ = module_commands._environment(root)

    assert sorted(text for text, _name in seen) == sorted(files.values())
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
        assert any(gap["path"] == ".env.example" and "secret check" in gap["cause"] for gap in bundle["gaps"])
    assert text not in parsed
    assert runner.examples(root, [{"root": "."}]) == ([] if offline else [("*", ".env.sample")])
    inventory = SimpleNamespace(files=["compose.yaml", ".env.example"],
                                text=lambda rel: "services:\n  db:\n    image: db\n    env_file: .env\n")
    # no copy of the example, and a gap that says why Compose finds no .env: the cause, never the text
    context = SimpleNamespace(inventory=inventory, root=root, store={}, stated={})
    copies, [withheld] = compose.env_examples(context)
    assert not copies and (withheld["kind"], withheld["path"]) == ("model_partial", "compose.yaml")
    assert withheld["detail"].startswith("compose.yaml: .env is not in the project, and Compose reads no copy of the "
                                         "example beside it: The secret check") and ".env.example" in withheld["detail"]
    commands = compose.commands(context)
    failed = {"returncode": 1, "stdout": "", "stderr": "env file /work/.env not found", "root": "/work"}
    out = compose.read(context, commands, [failed] * len(commands))
    assert withheld in out["gaps"] and secretlint_token not in json.dumps(out)


def test_env_scanner_failure_never_returns_the_input_or_the_diagnostic(tmp_path, monkeypatch):
    from daodan.core.delegated_tasks import module_commands

    root = _env_project(tmp_path, {".env": "VALUE=private\n", ".env.example": "VALUE=unchecked\n"})

    def fail(text, name):
        raise container.Gap("diagnostic " + text, "retry")

    monkeypatch.setattr(secret_mask, "masked", fail)
    shown, reason = module_commands._environment(root)
    assert shown == {".": [(".env", None), (".env.example", None)]}
    assert "secret check" in reason and "VALUE=" not in reason
    with pytest.raises(container.Gap, match="secret check") as error:
        container.copy_perimeter(root, tmp_path / "copy.tar")
    assert "VALUE=" not in str(error.value)


def test_env_archive_checks_the_bytes_it_copies_and_never_supplies_a_flagged_example(tmp_path, secretlint_token):
    root = _env_project(tmp_path, {".env": "PRIVATE=kept\n", ".env.example": f"ACCESS={secretlint_token}\n",
                                   ".env.sample": "PORT=8080\n"})
    archive = tmp_path / "copy.tar"
    digest = container.copy_perimeter(root, archive)
    assert digest["dotenv"] == [".env", ".env.sample"]
    assert any(gap["path"] == ".env.example" and "secret check" in gap["cause"] for gap in digest["gaps"])
    assert secretlint_token not in json.dumps(digest) and secretlint_token.encode() not in archive.read_bytes()
    with tarfile.open(archive) as bundle:
        assert bundle.extractfile("work/.env.example").read() == b""
        assert bundle.extractfile("work/.env.sample").read() == b"PORT=8080\n"
    assert (root / ".env.example").read_text() == f"ACCESS={secretlint_token}\n"


def test_env_source_read_checks_the_whole_file_before_extracting_lines(tmp_path, seen, monkeypatch):
    from daodan.core import source_reader
    from read_manifest import read_manifest

    text = f"MODE=demo\nSIGN='{KEY}'\n"
    root = _env_project(tmp_path, {"service.env": text})
    manifest = read_manifest(root)
    request = [{"path": "service.env", "ranges": [{"start": 3, "end": 3}]}]
    packet = source_reader.read_packet(manifest, request)
    assert KEY not in json.dumps(packet)
    assert seen[-1] == (text, "service.env")

    def failing():
        raise container.Gap("synthetic private diagnostic", "retry")
    monkeypatch.setattr(secret_mask, "_engine", failing)
    held = source_reader.read_packet(manifest, request)
    assert secret_mask.UNAVAILABLE in held["files"][0]["notes"]
    assert KEY not in json.dumps(held) and "MODE=demo" not in json.dumps(held)


def test_env_detected_private_secret_stays_masked_even_if_repeated_in_another_tracked_file(
        tmp_path, secretlint_token):
    root = _env_project(tmp_path, {"service.env": f"TOKEN={secretlint_token}\n", "copy.txt": secretlint_token})
    digest = container.copy_perimeter(root, tmp_path / "copy.tar")
    values = {"service.env": {"TOKEN": secretlint_token}}
    assert container.secret(values, {secretlint_token}, digest.get("protected", ())) == values
    assert secretlint_token not in json.dumps(digest)


def test_env_files_requested_by_the_command_model_follow_the_same_rule(tmp_path, seen):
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


def test_env_source_blocks_keep_line_numbers_but_no_private_assignments(tmp_path, seen):
    from daodan.core import source_reader
    from read_manifest import read_manifest

    root = _env_project(tmp_path, {".env": "DB=unrecognised\n", "app.env": f"PIN=9471\nKEY='{KEY}'\n",
                                   ".env.sample": "PORT=8080\n", ".env.example": f"PIN=6322\nKEY='{KEY}'\n"})
    requests = [{"path": rel, "full_file": True} for rel in (".env", "app.env", ".env.sample", ".env.example")]
    packet = source_reader.read_packet(read_manifest(root), requests)
    bodies = {file["path"]: file["blocks"][0]["source"] for file in packet["files"]}
    assert bodies[".env"] == "1: \n2: \n"
    assert bodies["app.env"] == bodies[".env.example"] == "".join(f"{n}: \n" for n in range(1, 4))
    assert bodies[".env.sample"] == "1: PORT=8080\n2: \n"


def test_env_search_invalidates_indexes_that_may_contain_private_values(tmp_path, seen, monkeypatch):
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


def test_env_unreadable_example_does_not_break_other_search_results(tmp_path, seen):
    from daodan.core import retrieval, snapshot

    root = _env_project(tmp_path, {".env.example": "", "entry.py": "def searchable(): pass\n"})
    (root / ".env.example").write_bytes(b"SECRET=invalid-utf8-\xff\n")
    manifest, index = tmp_path / "manifest.sqlite", tmp_path / "retrieval.sqlite"
    snapshot.read_project(root, manifest)
    retrieval.refresh_index(manifest, index)
    assert retrieval.search(index, "searchable", anchors=[], limit=5)["results"]
    assert b"invalid-utf8" not in index.read_bytes()


def test_npmrc_is_scanned_under_its_own_name_in_a_tool_result():
    token = "n7Dz" * 7
    line = "//registry.npmjs.org/:_authToken=" + token
    item = {"path": "web/.npmrc", "blocks": [{"start": 2, "end": 2, "source": "2: " + line + "\n"}]}
    assert secret_mask.read_by_name(item["path"])
    result = secret_mask.tool_result({"files": [item]})
    assert result["files"][0]["blocks"][0]["source"] == "2: " + line.replace(token, "*" * len(token)) + "\n"


def test_the_nul_terminated_strings_of_a_binary_are_never_glued_into_one_secret():
    """Only runs of UTF-16 or UTF-32 text are read without their NULs: two strings of a binary are two values."""
    binary = "\x7fELF\x02\x01\x00" + KEY[:20] + "\x00" + KEY[20:] + "\x00\x00"
    assert secret_mask.masked(binary, "lib/app.so")["found"] == 0
    wide = "\x7fELF\x00".encode() + f"token={KEY}".encode("utf-16-le") + b"\x00\x00"
    checked = secret_mask.masked(wide.decode("utf-8", "replace"), "lib/app.so")
    assert checked["found"] == 1 and KEY not in checked["text"].replace("\x00", "")


@pytest.mark.parametrize("encoding", ["utf-16", "utf-16-be", "utf-32"])
def test_a_utf16_or_utf32_file_read_as_utf8_is_masked_in_what_the_model_and_the_review_get(tmp_path, encoding):
    """Read as UTF-8, as every reader of a file does, such a text has U+0000 beside each ASCII character."""
    from daodan.core import review_html, source_reader
    from read_manifest import read_manifest

    (tmp_path / "deploy.ps1").write_bytes(f"$Token = '{KEY}'\r\nWrite-Host $Token\r\n".encode(encoding))
    text = (tmp_path / "deploy.ps1").read_bytes().decode("utf-8", "replace")
    checked = secret_mask.masked(text, "deploy.ps1")
    assert checked["found"] == 1 and checked["kinds"] == ["github.pat"] and len(checked["text"]) == len(text)
    assert KEY not in checked["text"].replace("\x00", "")
    request = [{"path": "deploy.ps1", "full_file": True}]
    packet = secret_mask.tool_result(source_reader.read_packet(read_manifest(tmp_path), request))
    assert packet["masked_secrets"] == 1 and KEY not in json.dumps(packet).replace("\\u0000", "")
    page = review_html.render([{"file": "deploy.ps1", "line": 1}], [], root=tmp_path)
    assert KEY not in page.replace("\x00", "")


def test_full_path_selects_nested_config_during_review(tmp_path):
    from daodan.core import review_guard, review_html

    path = tmp_path / ".livekit" / "cli-config.yaml"
    path.parent.mkdir()
    token = "n7Dz" * 8
    path.write_text("api_secret: " + token, encoding="utf-8")
    reason = review_guard._scan_read_live(str(path), path)
    assert "livekit.api-secret" in reason and token not in reason
    page = review_html.render([{"file": ".livekit/cli-config.yaml", "line": 1}], [], root=tmp_path)
    assert "*" * len(token) in page and token not in page


@pytest.mark.parametrize("error", [RecursionError("deep"), IndexError("no such group"), MemoryError()])
def test_any_failure_of_the_engine_is_a_gap_and_no_text(monkeypatch, error):
    """A caller handles `Gap` (the review hook blocks the Read with it): no other exception may leave `masked`."""
    class Failing:
        @staticmethod
        def findings(text, name=""):
            raise error

    monkeypatch.setattr(secret_mask, "_engine", Failing)
    with pytest.raises(container.Gap, match="secret check failed"):
        secret_mask.masked("private diagnostic", "a.py")
    with pytest.raises(container.Gap):
        secret_mask.scan_texts([("a.py", "private diagnostic")])
    assert secret_mask.tool_result({"text": "private diagnostic"})["status"] == "withheld"


def test_a_damaged_catalog_is_read_once_and_every_text_is_a_gap(tmp_path, monkeypatch):
    from daodan.secrets import catalog

    data = json.loads(catalog.RULES.read_text(encoding="utf-8"))
    last = sorted(data["rules"])[-1]
    data["rules"][last][-1]["expression"] = "(unclosed"
    body = {key: value for key, value in data.items() if key != "sha256"}
    path = tmp_path / "secret-patterns.json"
    path.write_text(json.dumps({**body, "sha256": catalog.digest(body)}), encoding="utf-8")
    loads = []
    real = catalog.scanner
    monkeypatch.setattr(catalog, "scanner", lambda *args, **kwargs: loads.append(1) or real(*args, **kwargs))
    secret_mask._engine.cache_clear()
    monkeypatch.setattr(secret_mask, "RULES", path)
    try:
        for _ in range(3):
            with pytest.raises(container.Gap, match="secret rules could not be loaded"):
                secret_mask.masked(KEY, "a.py")
            with pytest.raises(container.Gap, match="secret rules could not be loaded"):
                secret_mask.read_by_name("main.tf")
        assert loads == [1]
    finally:
        secret_mask._engine.cache_clear()


def test_the_review_hook_blocks_a_read_whose_check_parses_a_deeply_nested_json(tmp_path):
    """Python's `json` refuses the nesting that Secretlint's `gcp` check parses: the file is still checked."""
    from daodan.core import review_guard

    body = "\n".join(["MII" + "Qk7x" * 15 + "a"] + ["Zm9v" * 16] * 20)
    key = "-----BEGIN " + "PRIVATE KEY-----\n" + body + "\n-----END " + "PRIVATE KEY-----\n"
    path = tmp_path / "service.json"
    path.write_text('{"type": "service_account", "private_key_id": "' + "ab12" * 10 + '", "x": '
                    + "[" * 200000 + "]" * 200000 + "}\n" + key, encoding="utf-8")
    reason = review_guard._scan_read_live(str(path), path)
    assert reason and reason.startswith("Blocked Read") and body not in reason


def test_a_planted_payload_does_not_leave_a_review_without_its_guard(tmp_path):
    """`review_guard write` scans the whole tree at once: a check that raises on one file (a 1Password token whose
    base64 wraps a JSON nested past Python's recursion limit) must neither stop the scan nor unflag the others."""
    import base64

    from daodan.core import review_guard

    (tmp_path / ".env").write_text(f"GITHUB_TOKEN={KEY}\n", encoding="utf-8")
    payload = base64.b64encode(('{"a":' + "[" * 50000 + "]" * 50000 + "}").encode()).decode()
    (tmp_path / "planted.txt").write_text("OP_TOKEN=" + "op" + "s_" + payload + "\n", encoding="utf-8")
    policy = review_guard.write_policy(tmp_path / ".team-review" / "guard.json", tmp_path, [tmp_path / ".team-review"])
    assert policy["secretlint"]["status"] == "scanned"
    assert sorted(policy["forbidden_paths"]) == [".env", "planted.txt"]


# D16.1 uses only generated inputs. The three historical binary groups were labelled by file type.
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
