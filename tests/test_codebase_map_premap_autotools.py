"""The Autotools model in the pre-map and the reader for orphan Makefile.am files.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_premap_autotools.py
"""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.premap import autotools, make  # noqa: E402
from daodan.core import snapshot  # noqa: E402

# zlib's contrib/minizip at 51b7f2a, shortened: a GNU makefile of its own beside the Autotools build that also
# compiles mztools.c, and iowin32.c only for Windows hosts.
MINIZIP = {
    "contrib/minizip/configure.ac": "dnl AC_INIT([decoy], [1])\nAC_INIT([minizip], [1.3.1], [bugzilla.redhat.com])\n"
                                    "AC_CONFIG_SRCDIR([minizip.c])\nAM_INIT_AUTOMAKE([foreign])\nLT_INIT\n"
                                    "AC_CONFIG_FILES([Makefile minizip.pc])\nAC_OUTPUT\n",
    "contrib/minizip/Makefile.am": "lib_LTLIBRARIES = libminizip.la\n\nif WIN32\niowin32_src = iowin32.c\nendif\n\n"
                                   "libminizip_la_SOURCES = \\\n\tioapi.c \\\n\tmztools.c \\\n\tunzip.c \\\n"
                                   "\tzip.c \\\n\t${iowin32_src}\n\nminizip_SOURCES = minizip.c\n",
    "contrib/minizip/Makefile": "all: minizip\nminizip: minizip.o\n\t$(CC) -o $@ minizip.o\n",
    **{f"contrib/minizip/{name}": "int f(void) { return 0; }\n"
       for name in ("ioapi.c", "mztools.c", "unzip.c", "zip.c", "iowin32.c", "minizip.c")},
    "contrib/minizip/sub/configure.ac": "AC_INIT([inner], [1])\n",  # configured by the outer one's configure
    "examples/Makefile.am": "demo_SOURCES = demo.c\n",
    "win32/Makefile.msc": "all:\n",
    "zlib.c": "int z(void) { return 0; }\n"}


def record(tmp_path, sources, runner=None):
    project = tmp_path / "proj"
    for rel, text in MINIZIP.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=sources, runner=runner)


def test_only_the_model_supplies_an_autotools_project(tmp_path):
    pending = record(tmp_path, (autotools, autotools.MODEL))
    assert not pending.get("units")
    assert any(g["kind"] == "model_not_run" and g["source"] == premap.label(autotools.MODEL)
               for g in pending["gaps"])
    [orphan] = [g for g in pending["gaps"] if g["kind"] == "not_executed"]
    assert orphan["path"] == "examples/Makefile.am" and "configure.ac" in orphan["detail"] and orphan["remedy"]


def test_a_failed_configure_never_falls_back_to_guessing_the_unit(tmp_path):
    rec = record(tmp_path, (autotools, autotools.MODEL), lambda commands: [
        {"returncode": 2, "stdout": "", "stderr": "missing lib"} for _ in commands])
    assert not rec.get("units")
    [failure] = [g for g in rec["gaps"] if g["kind"] == "model_failed"]
    assert "missing lib" in failure["detail"] and failure["remedy"]


def test_a_missing_trace_or_make_answer_explains_the_missing_name_and_sources(tmp_path):
    rec = record(tmp_path, (autotools.MODEL,), lambda commands: [
        {"returncode": 0, "stdout": "===DAODAN-MAKE===\nall: all-am\n", "stderr": ""} for _ in commands])
    gaps = [g for g in rec["gaps"] if g["kind"] == "model_partial"]
    assert any("AC_INIT" in g["detail"] and g["remedy"] for g in gaps)
    assert any(g["path"] == "contrib/minizip/Makefile.am" and "sources" in g["detail"] and g["remedy"] for g in gaps)


def test_a_makefile_am_beside_a_configure_ac_is_no_gap_and_another_dialect_still_is(tmp_path):
    """Make does not read `Makefile.am`; the Autotools build does, so it is no `not_executed` gap of make's."""
    rec = record(tmp_path, (make, autotools), lambda commands: [
        {"returncode": 2, "stdout": "", "stderr": "no"} for _ in commands])
    assert sorted(g["path"] for g in rec["gaps"] if g["kind"] == "not_executed") == [
        "examples/Makefile.am", "win32/Makefile.msc"]


def test_a_linked_configure_ac_is_an_autotools_build_for_make_the_reader_and_the_model(tmp_path):
    """`libs/x/configure.ac` is a link, beside `Makefile.am`, `Makefile.in` and a generated `configure`. Nothing reads
    the file, so it is no gap: the folder is Autotools', as the preparation finds it (`make.own_configure` with
    `is_file`). Make runs no `./configure` there, its `Makefile.am` is no orphan and its `Makefile.in` no template of
    Make's, and the model configures it."""
    (tmp_path / "elsewhere.ac").write_text("AC_INIT([x], [1])\n", encoding="utf-8")
    lib = tmp_path / "proj" / "libs/x"
    lib.mkdir(parents=True)
    for name, text in {"x.c": "int x(void) { return 0; }\n", "Makefile.am": "x_SOURCES = x.c\n",
                       "Makefile.in": "all:\n", "configure": "#!/bin/sh\n"}.items():
        (lib / name).write_text(text, encoding="utf-8")
    (lib / "configure.ac").symlink_to(tmp_path / "elsewhere.ac")
    ran = []

    def runner(commands):
        ran.extend(commands)
        return [{"returncode": 2, "stdout": "", "stderr": "no"} for _ in commands]

    rec = record(tmp_path, (make, autotools, autotools.MODEL), runner)
    assert not [g for g in rec["gaps"] if g["kind"] in ("source_failed", "manifest_unreadable")]
    assert sorted(g["path"] for g in rec["gaps"] if g["kind"] == "not_executed") == [
        "examples/Makefile.am", "win32/Makefile.msc"]
    assert [c["cwd"] for c in ran if c["tool"] == autotools.MODEL.NAME] == ["contrib/minizip", "libs/x"]
    assert [c["argv"] for c in ran if c["tool"] == "make"] == [list(make.DRY_RUN)]  # contrib/minizip's own Makefile
    assert not make.own_configure(lambda name: (lib / name).is_file())  # the preparation's answer for the folder


def test_autotools_model_parses_autoconf_trace_and_expanded_make_lists(tmp_path):
    stdout = (
        "===DAODAN-INIT===\nminizip|1.3.1\n"
        "===DAODAN-SUBDIRS===\nsub\n"
        "===DAODAN-CONFIGURE===\n"
        "===DAODAN-MAKE===\n"
        "all: all-am\ncheck: check-am\ninstall: install-am\n"
        "===DAODAN-SOURCES===\n.\tioapi.c mztools.c unzip.c zip.c minizip.c ioapi.c iowin32.c generated.c\n"
        "===DAODAN-PROGRAMS===\n.\tminizip tools/helper\n"
    )

    def reply(commands):
        [query] = commands
        assert query["argv"][4:] == ["."] and "$(DIST_SOURCES)" in query["argv"][2] and "$(bin_PROGRAMS)" in query["argv"][2]
        return [{"returncode": 0, "stdout": stdout, "stderr": ""}]

    rec = record(tmp_path, (autotools, autotools.MODEL), reply)
    [unit] = [u for u in rec["units"] if u["kind"] == "autotools-project"]
    assert unit["name"] == "minizip" and unit["config"]["subdirs"] == ["sub"]
    assert unit["sources"] == [premap.label(autotools.MODEL)] and unit["run"]["executes_project_code"]
    assert unit["manifest"] == "contrib/minizip/configure.ac" and unit["source_roots"] == ["contrib/minizip"]
    assert unit["config"]["sources"] == [f"contrib/minizip/{name}" for name in (
        "ioapi.c", "iowin32.c", "minizip.c", "mztools.c", "unzip.c", "zip.c")]
    assert rec["builds"] == [{"root": "contrib/minizip", "runner": "autotools",
                              "argv": ["make", "-C", autotools.build_folder("contrib/minizip"), "all"],
                              "declared_in": "contrib/minizip/configure.ac", "sources": [premap.label(autotools.MODEL)]}]
    built = autotools.build_folder("contrib/minizip")
    assert [s["argv"] for s in rec["starts"]] == [[f"{built}/minizip"], [f"{built}/tools/helper"]]
    assert [t["argv"] for t in rec["tests"]] == [["make", "check"]]
    nodes = {n["name"] for cf in rec["command_files"] for n in cf["nodes"]}
    assert {"all", "check", "install"} <= nodes
