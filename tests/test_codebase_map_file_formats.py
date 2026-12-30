"""The register of file formats and the catalogue of Linguist's names for them agree, and the catalogue is what
Linguist's own `languages.yml` says of the formats Daodan accepts."""
import ast
import hashlib
import io
import json
import sys
import tarfile
from pathlib import Path

import pytest

from daodan.core import languages, parser_identity
from daodan.formats import catalog as format_catalog, detection, linguist_name, register as file_formats, unambiguous_formats

LANGUAGES = """
C: {type: programming, extensions: [".c", ".h"]}
C++: {type: programming, extensions: [".cpp", ".H"]}
Markdown: {type: prose, extensions: [".MD"], filenames: [README]}
Dockerfile: {type: programming, filenames: [Dockerfile]}
Starlark: {type: programming, extensions: [".bzl"], filenames: [BUILD, Tiltfile]}
Zig: {type: programming, extensions: [".zig"]}
"""


PATHS = {"vendor": "- (^|/)vendor/\n- ^deps/\n", "documentation": "- ^[Dd]ocs?/\n"}


def _gem(folder: Path) -> Path:
    """A gem as RubyGems packs one: a tar holding `data.tar.gz`, which holds the files."""
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as inner:
        for name, text in ((format_catalog.MEMBER, LANGUAGES),
                           *((format_catalog.PATHS[table], text) for table, text in PATHS.items())):
            body = text.encode()
            member = tarfile.TarInfo(name)
            member.size = len(body)
            inner.addfile(member, io.BytesIO(body))
    gem = folder / "linguist.gem"
    with tarfile.open(gem, "w") as outer:
        member = tarfile.TarInfo("data.tar.gz")
        member.size = len(data.getvalue())
        outer.addfile(member, io.BytesIO(data.getvalue()))
    return gem


def test_register_and_catalogue_hold():
    assert format_catalog.check(supported=languages.SUPPORTED_LANGUAGES) == []
    assert format_catalog.main(["check"]) == 0


def test_formats_package_is_standalone_and_never_imports_daodan_core():
    formats_dir = file_formats.DATA_DIR.parent
    offenders: list[str] = []
    for py_file in sorted(formats_dir.rglob("*.py")):
        rel = py_file.relative_to(formats_dir)
        max_level = len(rel.parts)  # inside daodan/formats/, level > len(rel.parts) escapes into daodan.*
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "daodan.core" or alias.name.startswith("daodan.core."):
                        offenders.append(f"{rel.as_posix()}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if (node.level > max_level or mod == "daodan.core" or mod.startswith("daodan.core.")
                        or (mod == "daodan" and any(a.name == "core" for a in node.names))):
                    offenders.append(f"{rel.as_posix()}: from {'.' * node.level}{mod} import ...")
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and node.func.attr == "import_module" and node.args
                  and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)
                  and node.args[0].value.startswith("daodan.core")):
                offenders.append(f"{rel.as_posix()}: import_module({node.args[0].value!r})")
    assert offenders == []


def test_daodan_formats_cli_runs_in_a_fresh_subprocess(tmp_path):
    import os
    import subprocess
    repo = Path(__file__).resolve().parents[1]
    done = subprocess.run([sys.executable, "-m", "daodan", "formats", "check"], cwd=tmp_path,
                          env={**os.environ, "PYTHONPATH": str(repo)}, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    assert "linguist-catalog.json: holds" in done.stdout


def test_standalone_header_loader_never_executes_project_cwd_module(tmp_path, monkeypatch):
    from daodan.formats.rules import header
    marker = tmp_path / "executed.txt"
    payload = f"from pathlib import Path\nPath({str(marker)!r}).write_text('pwned', encoding='utf-8')\n"
    (tmp_path / "tree_sitter_c.py").write_text(payload, encoding="utf-8")
    (tmp_path / "tree_sitter.py").write_text(payload, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend("")
    monkeypatch.delitem(sys.modules, "tree_sitter", raising=False)
    monkeypatch.setitem(header._LANGUAGES, "c", None)
    monkeypatch.delitem(header._LANGUAGES, "c", raising=False)
    header._standalone_language("c")
    assert not marker.exists()


def test_download_enforces_https_size_cap_and_sha256_and_leaves_no_partial(tmp_path, monkeypatch):
    target = tmp_path / "linguist.gem"
    with pytest.raises(ValueError, match="non-https"):
        format_catalog._download("http://example.com/a.gem", target, sha256="0" * 64)
    with pytest.raises(ValueError, match="non-https"):
        format_catalog._download("file:///etc/passwd", target, sha256="0" * 64)

    class _FakeResp:
        def __init__(self, payload: bytes):
            self._buf = io.BytesIO(payload)
        def read(self, n: int = -1) -> bytes:
            return self._buf.read(n)
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    class _FakeOpener:
        def __init__(self, payload: bytes):
            self.payload = payload
        def open(self, req, timeout=None):
            assert req.get_header("User-agent") == format_catalog.USER_AGENT
            return _FakeResp(self.payload)

    monkeypatch.setattr(format_catalog.urllib.request, "build_opener", lambda *a: _FakeOpener(b"abc"))
    with pytest.raises(ValueError, match="sha256 mismatch"):
        format_catalog._download("https://example.com/a.gem", target, sha256="0" * 64)
    assert not target.exists() and list(tmp_path.iterdir()) == []
    with pytest.raises(ValueError, match="exceeds"):
        format_catalog._download("https://example.com/a.gem", target, sha256="0" * 64, max_bytes=2)
    assert not target.exists() and list(tmp_path.iterdir()) == []
    good = hashlib.sha256(b"abc").hexdigest()
    assert format_catalog._download("https://example.com/a.gem", target, sha256=good) == target
    assert target.read_bytes() == b"abc"


def test_linguist_data_rejects_missing_member_and_build_recovers_from_missing_catalogue(tmp_path, monkeypatch):
    bad_gem = tmp_path / "bad.gem"
    with tarfile.open(bad_gem, "w"):
        pass
    monkeypatch.setattr(format_catalog, "SHA256", hashlib.sha256(bad_gem.read_bytes()).hexdigest())
    with pytest.raises(ValueError, match="missing from archive"):
        format_catalog.linguist_data(bad_gem)

    # Corrupt/missing linguist-catalog.json must not stop `build` from regenerating it
    missing = tmp_path / "linguist-catalog.json"
    monkeypatch.setattr(format_catalog, "PATH", missing)
    monkeypatch.setattr(detection, "CATALOGUE_PATH", missing)
    detection.clear_catalogue_cache()
    try:
        gem = _gem(tmp_path)
        monkeypatch.setattr(format_catalog, "SHA256", hashlib.sha256(gem.read_bytes()).hexdigest())
        written = format_catalog.catalog(*format_catalog.linguist_data(gem))
        format_catalog._write_atomic(missing, format_catalog.text(written))
        detection.clear_catalogue_cache()
        assert detection.linguist_name(Path("a.zig")) == ["Zig"]
    finally:
        detection.clear_catalogue_cache()


def test_catalogue_is_linguists_names_for_the_accepted_formats_only(tmp_path, monkeypatch):
    gem = _gem(tmp_path)
    with pytest.raises(ValueError, match="sha256"):
        format_catalog.linguist_data(gem)  # not the pinned gem
    monkeypatch.setattr(format_catalog, "SHA256", hashlib.sha256(gem.read_bytes()).hexdigest())
    written = format_catalog.catalog(*format_catalog.linguist_data(gem))
    assert written["vendor"] == ["(^|/)vendor/", "^deps/"] and written["documentation"] == ["^[Dd]ocs?/"]
    assert written["extensions"][".h"] == ["C", "C++"]  # `.H` is compared in lower case, as the snapshot reads it
    assert written["extensions"][".py"] == []  # accepted, and unknown to this Linguist
    assert ".zig" not in written["extensions"] and ".bzl" not in written["extensions"]  # not accepted: not listed
    assert written["unread_extensions"] == {".bzl": ["Starlark"], ".zig": ["Zig"]}  # the rest, in lower case
    assert written["unread_filenames"] == {"README": ["Markdown"], "Tiltfile": ["Starlark"]}
    assert written["filenames"]["Dockerfile"] == ["Dockerfile"]  # a manifest Daodan accepts
    assert written["types"] == {"C": "programming", "C++": "programming", "Dockerfile": "programming",
                                "Markdown": "prose", "Starlark": "programming", "Zig": "programming"}
    assert written["filenames"]["BUILD"] == ["Starlark"] and "Tiltfile" not in written["filenames"]
    assert json.loads(format_catalog.text(written)) == written


def test_check_names_a_name_without_a_type_and_a_key_in_both_tables():
    catalogue = json.loads(format_catalog.PATH.read_text(encoding="utf-8"))
    catalogue["unread_extensions"][".zig"] = ["Nothing"]
    catalogue["unread_extensions"][".py"] = ["Python"]
    problems = format_catalog.check(catalogue)
    assert "unread_extensions: .zig names Nothing, which has no type in `types`" in problems
    assert "unread_extensions: .py is also in extensions" in problems


def test_check_names_an_expression_of_linguist_that_re_does_not_compile():
    catalogue = json.loads(format_catalog.PATH.read_text(encoding="utf-8"))
    catalogue["vendor"].append("(?<name>a)\\h")
    catalogue["documentation"] = []
    problems = format_catalog.check(catalogue)
    assert any(line.startswith("vendor: '(?<name>a)\\\\h' does not compile with `re`") for line in problems)
    assert "documentation: no expressions; run `daodan formats build`" in problems


def _checkout(folder: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_text(text, encoding="utf-8", newline="\n")


PNG = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"  # a NUL in its first bytes: binary to Git


def test_list_files_leaves_out_what_linguist_and_gitattributes_say_and_runs_nothing_of_the_checkout(tmp_path):
    """The rule above all others (`AGENTS.md`): reading `.gitattributes` and telling binary files apart run nothing of
    the project. The checkout's Git configuration names its own programs (an fsmonitor hook, a filter and a diff
    textconv on every file, a hooks folder), each of which, run, leaves a mark: `git check-attr` reads the attributes,
    `git grep` the files, and no mark is left."""
    import subprocess
    from daodan.core import file_inventory
    project, marks = tmp_path / "proj", tmp_path / "marks"
    marks.mkdir()
    mark = f"#!/bin/sh\ntouch {marks}/\"$(basename \"$0\")\"\ncat\n"
    _checkout(project, {"app.py": "x = 1\n", "README.md": "# r\n", "third_party/lib.js": "var a;\n",
                        "gen/api_pb2.py": "y = 2\n", "docs/guide.md": "kept\n", "tools/mark.sh": mark,
                        "vendor/lib/x.js": "var x;\n", "node_modules/a/index.js": "var a;\n", "build/out.js": "o;\n",
                        "src/node_modules/b/index.js": "var b;\n", "src/main.py": "m = 1\n", "empty.txt": "",
                        **{f"tools/hooks/{hook}": mark for hook in ("pre-commit", "post-checkout", "post-index-change",
                                                                    "reference-transaction")},
                        ".gitignore": "node_modules/\n",
                        ".gitattributes": "* filter=evil diff=evil\ngen/** linguist-generated\n"
                                          "docs/** -linguist-documentation\nnotes.dat binary\n"})
    (project / "assets").mkdir()
    (project / "assets/logo.png").write_bytes(PNG)
    (project / "notes.dat").write_text("text a Git attribute calls binary\n", encoding="utf-8")
    for script in (project / "tools").rglob("*"):
        script.chmod(0o755)
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    for key, value in (("core.fsmonitor", str(project / "tools/mark.sh")), ("core.hooksPath", str(project / "tools/hooks")),
                       ("filter.evil.clean", str(project / "tools/mark.sh")),
                       ("filter.evil.smudge", str(project / "tools/mark.sh")),
                       ("filter.evil.process", str(project / "tools/mark.sh")), ("filter.evil.required", "true"),
                       ("diff.evil.textconv", str(project / "tools/mark.sh")),
                       ("diff.evil.command", str(project / "tools/mark.sh"))):
        subprocess.run(["git", "-C", str(project), "config", key, value], check=True)
    header = file_inventory.write(project, tmp_path / "inventory.sqlite")
    assert {(entry["path"], entry["why"]) for entry in header["excluded"]} == {
        (".gitattributes", "vendored"), (".gitignore", "vendored"), ("third_party/", "vendored"),
        ("README.md", "documentation"), ("gen/", "generated"), ("assets/", "binary"), ("notes.dat", "binary"),
        ("vendor/", "vendored")}  # node_modules/ is ignored by Git; an empty file is not binary
    # build/, which Git tracks nothing in, has no reason to be excluded: the perimeter names it where it pruned it
    assert header["scope"]["skipped"]["dependency_directories"] == ["build"]
    assert "excluded_unknown" not in header  # docs/ is unset by the attributes, gen/ set: Git answered
    assert list(marks.iterdir()) == []


def test_a_file_named_as_a_secret_is_a_file_of_the_walk_as_any_other(tmp_path, monkeypatch):
    """The owner's rule of 10 December 2026: no file is left out for its name. A keystore (`*.p12`, as jhipster's
    `keystore.p12`), a key and an environment file are not `forbidden` in `excluded`, and `git grep` is asked for
    their folders whole."""
    import subprocess
    from daodan.core import file_inventory
    project = tmp_path / "proj"
    _checkout(project, {"app.py": "x = 1\n", "config/app.yml": "a: 1\n", "config/keystore.p12": "text\n",
                        "tls/server.pem": "text\n", ".env": "PORT=1\n"})
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    run, asked = subprocess.run, []
    monkeypatch.setattr(subprocess, "run", lambda args, *a, **k: asked.append(args) or run(args, *a, **k))
    header = file_inventory.write(project, tmp_path / "inventory.sqlite")
    assert header["excluded"] == []
    [grep] = [args[args.index("--") + 1:] for args in asked if "grep" in args]
    assert grep == [".", "config", "tls"]


def test_without_a_work_tree_the_attributes_are_not_read_and_the_header_says_so(tmp_path):
    from daodan.core import file_inventory
    from daodan.core import source_files
    _checkout(tmp_path / "proj", {"gen/api_pb2.py": "y = 2\n", "docs/a.md": "d\n", "node_modules/a/index.js": "a\n",
                                  ".gitattributes": "gen/** linguist-generated\n"})
    (tmp_path / "proj/logo.png").write_bytes(PNG)
    header = file_inventory.write(tmp_path / "proj", tmp_path / "inventory.sqlite")
    assert {(entry["path"], entry["why"]) for entry in header["excluded"]} == {
        (".gitattributes", "vendored"), ("docs/", "documentation"), ("logo.png", "binary"),
        ("node_modules/", "vendored")}  # Git tells binary files apart without a work tree
    assert header["excluded_unknown"] == source_files.NO_ATTRIBUTES


def test_without_git_binary_files_are_not_told_apart_and_the_header_says_so(tmp_path, monkeypatch):
    from daodan.core import file_inventory
    from daodan.core import source_files
    _checkout(tmp_path / "proj", {"app.py": "x = 1\n"})
    (tmp_path / "proj/logo.png").write_bytes(PNG)
    monkeypatch.setattr(source_files, "git_executable", lambda: None)
    header = file_inventory.write(tmp_path / "proj", tmp_path / "inventory.sqlite")
    assert header["excluded"] == []
    assert header["excluded_unknown"] == "git is not available: binary files are not told apart"


def test_check_names_a_language_linguist_does_not_give_the_extension():
    catalogue = json.loads(format_catalog.PATH.read_text(encoding="utf-8"))
    catalogue["extensions"][".py"] = ["Ruby"]
    del catalogue["extensions"][".md"]
    problems = format_catalog.check(catalogue)
    assert any(line.startswith(".py: read as python") and "Ruby" in line for line in problems)
    assert any(line.startswith("extensions: .md is in the register only") for line in problems)


def test_register_is_part_of_the_parser_fingerprint(tmp_path, monkeypatch):
    before = parser_identity.parser_fingerprint()
    changed_cat = tmp_path / "linguist-catalog.json"
    changed_cat.write_text(format_catalog.PATH.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(format_catalog, "PATH", changed_cat)
    assert parser_identity.parser_fingerprint() == before  # the Linguist catalogue does not invalidate symbol snapshots
    changed = tmp_path / "file-formats.json"
    changed.write_text(file_formats.PATH.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(file_formats, "PATH", changed)
    after_register = parser_identity.parser_fingerprint()
    assert after_register != before
    changed_rules = tmp_path / "language-rules.toml"
    changed_rules.write_text(detection.RULES_PATH.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(detection, "RULES_PATH", changed_rules)
    assert parser_identity.parser_fingerprint() != after_register


# ---------------------------------------------------------------- the rules of the content

CARD = {"id": "ts.sample", "extensions": [".ts"], "language": "XML", "test": "starts-with", "texts": ["<?xml"],
        "why": "a sample", "source": "this test", "yes": ["<?xml?>"], "no": ["let a = 1;"]}


def test_every_rule_holds_on_its_own_samples():
    assert detection.problems() == []
    assert {rule.id for group in detection.RULES.values() for rule in group} >= {
        "ts.xml-document", "sql.oracle-words", "sql.anchored-type", "h.syntax-tree"}


def test_a_shared_extension_is_decided_by_the_rule_that_answers_and_else_by_the_extension():
    xml = detection.detect(Path("app_it.ts"), '<?xml version="1.0"?>\n<!DOCTYPE TS>\n<TS/>\n')
    assert xml == detection.Detection(None, "ts.xml-document")  # XML: a name the register joins to no language
    assert detection.detect(Path("a.ts"), "const a = 1;\n") == detection.Detection("typescript", "extension")
    assert detection.detect(Path("a.DDL"), "x emp.sal%TYPE;") == detection.Detection("plsql", "sql.anchored-type")
    assert detection.detect(Path("a.sql"), "PRAGMA AUTONOMOUS_TRANSACTION;").decided_by == "sql.oracle-words"
    assert detection.detect(Path("a.sql")) == detection.Detection("sql", "extension")  # no text: no rule is asked
    assert detection.detect(Path("a.tsx"), "<?xml?>").language == "typescript"  # the rule is `.ts`'s only
    assert detection.detect(Path("a.zig"), "const a = 1;") == detection.Detection(None, "extension")
    assert languages.detect_language(Path("a.sql"), "begin dbms_output.put_line(1); end;") == "plsql"


@pytest.mark.parametrize("change,field", [
    ({"pattern": "x"}, "pattern"), ({"test": "matches"}, "test"), ({"texts": []}, "texts"), ({"no": [1]}, "no"),
    ({"ignore-case": "yes"}, "ignore-case"), ({"extensions": [".zig"]}, "extensions"), ({"language": None}, "language")])
def test_a_rule_outside_the_schema_does_not_load_and_the_error_names_the_field(change, field):
    with pytest.raises(ValueError, match=f"ts.sample: .*`{field}`"):
        detection.load([{**CARD, **change}], classes=())


def test_two_rules_with_one_id_do_not_load():
    with pytest.raises(ValueError, match="two rules"):
        detection.load([CARD, CARD], classes=())


def test_rules_that_contradict_each_other_or_the_catalogue_are_named():
    first = {**CARD, "id": "ts.first", "language": "TypeScript", "texts": ["<?"]}
    rules = detection.load([first, CARD], classes=())
    assert any(line.startswith("ts.sample: on .ts a `yes` sample is decided by ts.first")
               for line in detection.problems(rules))
    rules = detection.load([{**CARD, "no": ["<?xml too"]}], classes=())
    assert any(line.startswith("ts.sample: answers a `no` sample") for line in detection.problems(rules))
    rules = detection.load([{**CARD, "language": "Ruby"}], classes=())
    assert detection.problems(rules, {".ts": ["TypeScript", "XML"]}) == [
        "ts.sample: Linguist does not list Ruby for .ts (TypeScript, XML)"]


def test_linguist_name_is_read_from_the_catalogue_alone():
    assert linguist_name(Path("src/Dockerfile")) == ["Dockerfile"]  # a file name
    assert linguist_name(Path("lib/a.rb")) == ["Ruby"]  # inventoried for the stack, without symbols
    assert linguist_name(Path("a.PY")) == ["Python"]  # a suffix it reads, in lower case
    assert linguist_name(Path("a.m")) == ["Limbo", "M", "MATLAB", "MUF", "Mercury", "Objective-C", "Wolfram Language"]
    assert linguist_name(Path("a.nothing-of-linguist")) == [] and linguist_name(Path("noname")) == []


def test_unambiguous_formats_follow_the_accepted_catalogue_and_refresh_with_it(tmp_path, monkeypatch):
    assert unambiguous_formats(Path("src/BUILD.XML")) == ("XML", "Ant Build System")
    assert unambiguous_formats(Path("a.h")) == ()  # several languages
    assert unambiguous_formats(Path("a.rb")) == ("Ruby",)
    assert unambiguous_formats(Path("a.dart")) == ("Dart",)
    assert unambiguous_formats(Path("a.pyw")) == ("Python",)
    assert unambiguous_formats(Path("GEMFILE")) == ("Ruby",)

    replacement = tmp_path / "catalogue.json"
    replacement.write_text('{"extensions": {".xml": ["XML", "Other"]}, "filenames": {"build.xml": ["Ant"]}, '
                           '"unread_extensions": {".unread": ["Other"]}}', encoding="utf-8")
    monkeypatch.setattr(detection, "CATALOGUE_PATH", replacement)
    detection.clear_catalogue_cache()
    try:
        assert unambiguous_formats(Path("src/BUILD.XML")) == ("Ant",)
        assert unambiguous_formats(Path("a.unread")) == ()
    finally:
        detection.clear_catalogue_cache()


def test_every_file_linguist_calls_a_dockerfile_is_recorded_by_the_snapshot():
    from daodan.core.source_files import is_inventory_path
    for name in ("Dockerfile", "Containerfile", "api/web.Dockerfile", "x.containerfile"):
        assert linguist_name(Path(name)) == ["Dockerfile"] and is_inventory_path(Path(name)), name
    assert linguist_name(Path("Dockerfile.dev")) != ["Dockerfile"]
    assert is_inventory_path(Path("Dockerfile.dev"))  # The scanner reads it even without a Linguist name


def test_sql_oracle_words_require_identifier_boundaries():
    assert detection.detect(Path("a.sql"), "SELECT nextprocess, textprocessor, subfilename FROM jobs;\n") == (
        detection.Detection("sql", "extension")
    )
    assert detection.detect(Path("a.sql"), "SELECT extproc_id, bfilename_col FROM jobs;\n") == (
        detection.Detection("sql", "extension")
    )
    assert detection.detect(Path("a.sql"), "SELECT bfilename('DIR', 'a.png') FROM dual;\n") == (
        detection.Detection("plsql", "sql.oracle-words")
    )
    assert detection.detect(Path("a.sql"), "CREATE LIBRARY lib AS 'x' AGENT extproc;\n") == (
        detection.Detection("plsql", "sql.oracle-words")
    )
    assert detection.detect(Path("a.sql"), "PRAGMA AUTONOMOUS_TRANSACTION;\n") == (
        detection.Detection("plsql", "sql.oracle-words")
    )


def test_header_raw_string_literals_and_objc_ifdef_guards():
    raw_cpp = (
        'const char *doc = R"delim(\n'
        '@interface NotObjectiveC\n'
        '/* not an unclosed comment\n'
        ')delim";\n'
        'namespace demo { int value = 1; }\n'
    )
    assert detection.detect_language(Path("raw.h"), raw_cpp) == "cpp"

    c_with_objc_guard = (
        "#ifdef __OBJC__\n"
        "@class NSWindow;\n"
        "@protocol MTLDevice;\n"
        "#endif\n"
        "typedef struct Window Window;\n"
        "int open_window(Window *w);\n"
    )
    assert detection.detect_language(Path("window.h"), c_with_objc_guard) == "c"

    cpp_with_objc_guard = (
        "#if defined(__OBJC__)\n"
        "@class NSView;\n"
        "#else\n"
        "class NSView;\n"
        "#endif\n"
        "namespace ui { class Panel { int id; }; }\n"
    )
    assert detection.detect_language(Path("panel.h"), cpp_with_objc_guard) == "cpp"

    assert detection.detect_language(Path("real.h"), "#ifdef __OBJC__\n#endif\n@interface Real : NSObject\n@end\n") is None
