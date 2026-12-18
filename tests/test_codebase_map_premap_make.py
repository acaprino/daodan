"""The GNU Make source of the pre-map: `make -pn` answers, recorded once in a Linux container, read into units.

The answers are in `tests/fixtures/premap/make/<case>.json`, captured with GNU Make 4.3 in `buildpack-deps:noble`
from the benchmark fixture of the same name (`tests/fixtures/benchmarks/project-model/fixtures/`) or from the project beside
the answers (`tests/fixtures/premap/make/<case>/`).
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.premap import make  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import source_files  # noqa: E402

CORPUS = ROOT / "tests/fixtures/benchmarks/project-model/fixtures"
ANSWERS = Path(__file__).with_name("fixtures") / "premap" / "make"
LABEL = "make@4.3"


def replay(name):
    stored = json.loads((ANSWERS / f"{name}.json").read_text(encoding="utf-8"))
    table = {json.dumps(run["command"], sort_keys=True): run["result"] for run in stored["runs"]}
    return lambda commands: [table[json.dumps(command, sort_keys=True)] for command in commands]


def build(tmp_path, name):
    project = tmp_path / "proj"
    own = ANSWERS / name
    shutil.copytree(own if own.is_dir() else CORPUS / name, project, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=(make,), runner=replay(name))


def targets(record):
    return {u["name"]: u for u in record["units"] if u["kind"] == "make-target"}


def test_each_file_a_rule_writes_is_a_unit_with_its_sources_and_edges(tmp_path):
    record = build(tmp_path, "sys-make-plain")
    units = targets(record)
    assert set(units) == {"build/mini", "build/libmini.a"}
    app, lib = units["build/mini"], units["build/libmini.a"]
    assert (app["root"], app["manifest"], app["depends_on"]) == (".", "Makefile", ["build/libmini.a"])
    assert lib["depends_on"] == [] and lib["source_roots"] == ["include", "lib"]
    assert lib["config"]["sources"] == ["include/mini.h", "lib/log.c", "lib/vec.c"]
    assert app["config"]["sources"] == ["app/main.c"]
    assert all(u["sources"] == [LABEL] and u["run"]["executes_project_code"] for u in units.values())
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def test_native_goals_include_actions_and_a_target_computed_by_make(tmp_path):
    [command_file] = build(tmp_path, "sys-make-plain")["command_files"]
    assert command_file["path"] == "Makefile"
    nodes = {node["name"]: node for node in command_file["nodes"]}
    test = nodes["test"]
    assert (test["id"], test["by"], test["root"], test["call"]) == ("Makefile:test", "tool", ".", ["make", "test"])
    assert (test["file"], test["line"], test["runs"], test["needs"]) == (
        "Makefile", 27, [[28, "./$(APP) --self-test"]], ["build/mini"])
    assert (nodes["all"]["line"], nodes["all"]["needs"]) == (14, ["build/mini"])
    app = nodes["build/mini"]
    assert (app["file"], app["line"], app["call"]) == ("Makefile", 17, ["make", "build/mini"])


def test_actions_and_steps_are_no_units_and_other_dialects_are_gaps(tmp_path):
    """`prog` links through GNU Make's built-in rule; `all`, `test` and `sublib` write no file of their name, the
    objects are steps of `prog`; `sub/` is its own folder's unit, the recursive make's database left aside;
    `win32/Makefile.msc` is nmake's."""
    record = build(tmp_path, "dialects")
    units = targets(record)
    assert {n: (u["root"], u["config"]["sources"]) for n, u in units.items()} == {
        "prog": (".", ["prog.c", "util.c"]),
        "libsub.a": ("sub", ["sub/sub.c"])}
    [gap] = [g for g in record["gaps"] if g["kind"] == "not_executed"]
    assert gap["path"] == "win32/Makefile.msc" and gap["source"] == LABEL


def test_a_makefile_a_dry_run_read_is_no_gap_and_another_dialect_still_is(tmp_path):
    """GNU Make reads `Makefile.common` and `build/common.mak` through `include`, and the recursive make in `sub/` reads
    `rules.mak` (`$(MAKE) -C sub -f rules.mak`): each database names them in `MAKEFILE_LIST`, against its own
    `CURDIR`. Only nmake's `win32/Makefile.msc` keeps its gap."""
    files = {"Makefile": "include Makefile.common build/common.mak\nall:\n\t$(MAKE) -C sub -f rules.mak\n",
             "Makefile.common": "CFLAGS = -O2\n", "build/common.mak": "LDFLAGS =\n", "sub/rules.mak": "all:\n",
             "win32/Makefile.msc": "all:\n"}
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    def base(folder, makefiles):  # the lines GNU Make 4.3 prints for them, as the recorded answers hold them
        return (f"{make.START} Thu Dec 18 10:00:00 2026\n\n# Variables\n\n# makefile\nCURDIR := /work{folder}\n"
                f"# makefile (from '{makefiles[0]}', line 1)\nMAKEFILE_LIST :=  {' '.join(makefiles)}\n\n# Files\n\n"
                f"{make.END} Thu Dec 18 10:00:00 2026\n")

    stdout = base("/sub", ["rules.mak"]) + base("", ["Makefile", "Makefile.common", "build/common.mak"])
    record = premap.write(manifest, sources=(make,), runner=lambda commands: [
        {"returncode": 0, "stdout": stdout, "stderr": "", "root": "/work"} for _ in commands])
    assert [g["path"] for g in record["gaps"] if g["kind"] == "not_executed"] == ["win32/Makefile.msc"]


def test_a_makefile_the_projects_own_configure_writes_is_read_once_the_configure_ran(tmp_path):
    """zlib's root: a `configure` of the project's own, no Autotools', writes Makefile from Makefile.in,
    and the checked-in Makefile only says to run it. In the container the configure runs first, with its defaults,
    then the dry run reads the Makefile it wrote: each unit's manifest is Makefile.in, and it says the configure
    comes first (`indexers/clang_run.py` runs it before make)."""
    record = build(tmp_path, "configured")
    units = targets(record)
    assert {n: (u["root"], u["manifest"], u["config"]["sources"], u["depends_on"]) for n, u in units.items()} == {
        "libdemo.a": (".", "Makefile.in", ["lib.c"], []), "demo": (".", "Makefile.in", ["main.c"], ["libdemo.a"])}
    assert {u["config"]["configure"] for u in units.values()} == {"configure"}
    assert not [g for g in record["gaps"] if g.get("path") == "Makefile.in" or g["kind"].startswith("model_")]
    assert not [g for g in record["gaps"] if g["kind"] == "command_origin_missing"]


def test_the_goals_of_a_makefile_a_configure_writes_are_cited_in_its_makefile_in(tmp_path):
    """The written Makefile is not in the snapshot: each goal of make's database is the Makefile.in's node at its
    name's declaration, run as `make <goal>` in the folder."""
    [listing] = build(tmp_path, "configured")["command_files"]
    nodes = {node["name"]: node for node in listing["nodes"]}
    assert (listing["path"], listing["partial"]) == ("Makefile.in", False)
    assert {name: (nodes[name]["file"], nodes[name]["line"]) for name in ("all", "libdemo.a", "demo", "clean")} == {
        "all": ("Makefile.in", 3), "libdemo.a": ("Makefile.in", 5), "demo": ("Makefile.in", 11),
        "clean": ("Makefile.in", 14)}
    assert (nodes["demo"]["id"], nodes["demo"]["root"], nodes["demo"]["call"]) == (
        "Makefile.in:demo", ".", ["make", "demo"])


def test_a_goal_whose_name_a_variable_computes_in_the_template_is_cited_at_its_rule():
    """zlib's Makefile.in writes `$(STATICLIB): $(OBJZ)`, and its configure substitutes line for line: make's rule
    for `libz.a`, whose recipe is at the template's line, is cited at that rule's target; a recipe at a line where the
    template has no such rule stays uncited (the listing is partial)."""
    template = "STATICLIB=libz.a\n\nall: $(STATICLIB)\n\n$(STATICLIB): adler32.o\n\tar rc $@ adler32.o\n"

    class Inventory:
        @staticmethod
        def text(rel):
            return template

    class Context:
        inventory = Inventory()

    def rule(line):
        return {"from": "Makefile", "line": line, "phony": False, "prerequisites": ["adler32.o"], "order_only": [],
                "recipe": ["ar rc $@ adler32.o"]}

    result = {"returncode": 0, "root": "/work", "stdout": f"{make.START}\n# Files\n{make.END}"}
    listing = make._command_file(Context(), "Makefile.in", {"libz.a": rule(6)}, result, {"Makefile.in"},
                                 ("Makefile", "Makefile.in"))
    assert [(node["name"], node["file"], node["line"]) for node in listing["nodes"]] == [("libz.a", "Makefile.in", 5)]
    assert listing["partial"] is False
    listing = make._command_file(Context(), "Makefile.in", {"libz.a": rule(4)}, result, {"Makefile.in"},
                                 ("Makefile", "Makefile.in"))
    assert listing["nodes"] == [] and listing["partial"] is True


def test_a_configure_that_fails_is_the_folders_gap_with_its_own_words():
    context = _configured_context()
    [command] = make.commands(context)
    assert command["argv"][:2] == ["sh", "-c"] and make.CONFIGURE in command["argv"][2]
    result = {"returncode": 3, "stdout": "", "stderr": "Compiler error reporting is too harsh for ./configure\n"}
    assert make.read(context, [command], [result])["gaps"] == [
        {"kind": "model_failed", "path": ".",
         "detail": "./configure, then make -pn: Compiler error reporting is too harsh for ./configure"}]


def _configured_context():
    class Inventory:
        files = ["Makefile", "Makefile.in", "zlib.h"]
        directories = ["."]

    class Context:
        inventory, root = Inventory(), ANSWERS / "configured"
    return Context()


def test_commands_run_a_dry_run_in_each_folder_with_a_makefile():
    class Inventory:
        files = ["Makefile", "lib/GNUmakefile", "win32/Makefile.msc", "doc/rules.mk"]

    class Context:
        inventory = Inventory()

    commands = make.commands(Context())
    assert [c["cwd"] for c in commands] == [".", "lib"] and {c["phase"] for c in commands} == {"execute"}
    assert commands[0]["argv"][:2] == ["make", "-pnk"]


def test_the_snapshot_records_every_makefile_gnu_make_reads_and_the_other_dialects():
    for name in ("Makefile", "makefile", "GNUmakefile", "Makefile.msc", "makefile.wat", "nmake.mak", "descrip.mms",
                 "Makefile.in", "Makefile.am"):
        assert source_files.is_build_file(name), name
    assert not source_files.is_build_file("make.py") and not source_files.is_build_file("rules.mk")


def test_recipe_words_exclude_shell_comments_and_similar_file_names():
    for line in ('cc -o "demo" x.o', 'cat x > demo', '$(CC) $< -o "$@"', '$(CC) $^ -o $(@)', 'cc -o $(@F) x.o',
                 '$(CC) -o$@ x.o', 'cc --output=$@ x.o', '$(CC) -o $@$(EXEEXT) x.o'):
        assert make._writes("demo", {"recipe": [line]})
    for line in ("cp x demo.old # demo", "@echo done # $@", "cat x > other/demo", '@echo "Building $@"',
                 "cc -MF $@.d -c x.c"):
        assert not make._writes("demo", {"recipe": [line]})


def test_an_unreadable_recipe_reports_the_cause_and_keeps_other_units(monkeypatch, tmp_path):
    parse = make.manifest_syntax.tree

    def missing(language, text, **kwargs):
        if language == "make" and "$(AR)" in text and text.startswith("target:"):
            raise ValueError("the make grammar is not available")
        return parse(language, text, **kwargs)

    monkeypatch.setattr(make.manifest_syntax, "tree", missing)
    record = build(tmp_path, "sys-make-plain")
    assert set(targets(record)) == {"build/mini"}
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_partial"]
    assert "build/libmini.a" in gap["detail"] and "make grammar" in gap["detail"] and gap["remedy"]
