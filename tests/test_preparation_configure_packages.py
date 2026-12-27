"""The packages a configure lacks: what CMake's log and Meson's output say was not found, the Ubuntu package of each name,
and the rounds that install them (`configure_packages.py`, which the preparation runs in the container).

`fixtures/configure-packages/` has the `find_package` and `find_*` events of two logs CMake 4.4.5 wrote in the container,
without the folders it searched: `package.yaml` of a `find_package(Qt6)` that failed, `program.yaml` of a
`find_program(ccache-nope)` the project does without, then a `find_program(NAMES gperf4 gperf REQUIRED)`.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sqlite3
from types import SimpleNamespace

import pytest

from daodan.core.preparation import configure_packages, libraries

LOGS = Path(__file__).with_name("fixtures") / "configure-packages"


def logged(tmp_path, name):
    """The lookups of a log the File API's error index points to, as CMake 4.4.5 writes it for a failed configure."""
    reply = tmp_path / "build" / ".cmake" / "api" / "v1" / "reply"
    reply.mkdir(parents=True)
    log = shutil.copy(LOGS / f"{name}.yaml", tmp_path / "wherever.yaml")
    (reply / "log.json").write_text(json.dumps({"kind": "configureLog", "path": str(log)}))
    (reply / "error-2026-12-27T09-54-08-0318.json").write_text(json.dumps(
        {"objects": [{"kind": "configureLog", "jsonFile": "log.json"}], "reply": {}}))
    return list(configure_packages.cmake_lookups(configure_packages.events(tmp_path)))


def test_cmake_s_log_gives_the_files_of_a_package_and_the_programs_of_the_last_search(tmp_path):
    assert logged(tmp_path / "a", "package") == [["Qt6.cps", "qt6.cps", "Qt6Config.cmake", "qt6-config.cmake"]]
    # the program of an earlier call did not stop the configure: the one of the last call did
    assert logged(tmp_path / "b", "program") == [["gperf4", "gperf"]]
    assert configure_packages.events(tmp_path / "none") == []  # Meson, or a CMake before 4.1


def test_meson_s_output_gives_the_programs_and_the_compiler_it_did_not_find():
    said = ("Program glib-compile-resources found: YES (/usr/bin/glib-compile-resources)\n"
            "Program msgfmt found: NO\nLibrary magic found: NO\nProgram sassc sass found: NO\n"
            "meson.build:1:0: ERROR: Could not execute Vala compiler: valac\n")
    # Meson says the names of one `find_program('sassc', 'sass')` together: one of them is enough
    assert list(configure_packages.meson_lookups(said)) == [["msgfmt"], ["sassc", "sass"], ["valac"]]


@pytest.fixture
def ubuntu(tmp_path, monkeypatch):
    """The tables Daodan carries, and Ubuntu's index of commands with three of its programs."""
    with sqlite3.connect(tmp_path / "commands.db") as db:
        db.executescript("""create table packages (pkgID integer, name text);
            create table commands (pkgID integer, command text);
            insert into packages values (1, 'valac-bin'), (2, 'gettext'), (3, 'mawk'), (4, 'gawk');
            insert into commands values (1, 'valac'), (2, 'msgfmt'), (3, 'awk'), (4, 'awk');""")
    depends = {"valac": "valac\n  Depends: valac-0.56-vapi\n  Depends: valac-bin\n"}
    monkeypatch.setattr(configure_packages, "run", lambda argv, **_: SimpleNamespace(stdout=depends.get(argv[-1], "")))
    return configure_packages.Owners(libraries.DATA, db)


def test_a_name_has_the_package_ubuntu_ships_it_in(ubuntu):
    assert ubuntu.of("Qt6Config.cmake") == ["qt6-base-dev"] and ubuntu.of("gtk4.pc") == ["libgtk-4-dev"]
    assert ubuntu.of("msgfmt") == ["gettext"]
    assert ubuntu.of("valac") == ["valac"]  # the whole program depends on the package that has its executable
    assert ubuntu.of("awk") == ["gawk", "mawk"] and ubuntu.of("nothing") == ubuntu.of("NopeConfig.cmake") == []


def test_the_packages_of_the_program_are_gone_before_the_first_configure(tmp_path, monkeypatch):
    """A configure that asks for `lsb_release`, which comes with `command-not-found`, does not find it by chance: steps 5
    and 7, where nobody installs it, would stop."""
    said, there = [], {"cmake"}

    def apt(*words):
        said.append(words)
        if words[0] == "install":
            there.update(("python3-yaml", "command-not-found", "lsb-release"))
        elif words[0] == "purge":
            there.difference_update(words[2:])
        return True
    with sqlite3.connect(tmp_path / "commands.db") as db:
        db.executescript("create table commands (pkgID integer, command text); insert into commands values (1, 'valac');")
    monkeypatch.setattr(configure_packages, "COMMANDS", tmp_path / "commands.db")
    monkeypatch.setattr(configure_packages, "apt", apt)
    monkeypatch.setattr(configure_packages, "on_image", lambda: set(there))
    index = configure_packages.prepare()
    assert there == {"cmake"} and [words[0] for words in said] == ["update", "install", "update", "purge"]
    (tmp_path / "commands.db").unlink()
    assert index.execute("select command from commands").fetchall() == [("valac",)]  # it stays readable


def rounds(monkeypatch, needs, *, refused=(), killed=False, brings={}):
    """`main` on a configure that stops at each of `needs` in turn, a name or several that it says together; what APT is
    asked, and the answer. `brings` is what a package has installed with it."""
    has, asked = set(), []
    owners = {"a.pc": ["a-dev"], "b.pc": ["b-dev"], "two.pc": ["x-dev", "y-dev"], "there.pc": ["there-dev"]}

    def install(*packages):
        asked.append(packages)
        if set(packages) & set(refused):
            return False
        has.update(packages, (brings[one] for one in packages if one in brings))
        return True

    def configure(argv):
        assert argv == ["cmake", "-S", "."]
        lost = next((need for need in needs if not set(owners.get(need[0], need)) & has), ())
        return (137 if killed else 1, "stopped", [[name] for name in lost]) if lost else (0, "", [])

    monkeypatch.setattr(configure_packages, "prepare", lambda: None)
    monkeypatch.setattr(configure_packages, "run", lambda argv, **_: None)
    monkeypatch.setattr(configure_packages, "present", lambda package: package == "there-dev" or package in has)
    monkeypatch.setattr(configure_packages, "install", install)
    monkeypatch.setattr(configure_packages, "configure", configure)
    monkeypatch.setattr(configure_packages.Owners, "of", lambda self, name: owners.get(name, []))
    return asked, configure_packages.main("/work", str(libraries.DATA), ["cmake", "-S", "."])


def test_each_round_installs_what_the_configure_asks_until_it_passes(monkeypatch):
    assert rounds(monkeypatch, [["a.pc"], ["b.pc"]]) == (
        [("a-dev",), ("b-dev",)], {"configured": True, "packages": ["a-dev", "b-dev"], "choices": {}, "refused": []})
    # what one configure says together goes in together
    assert rounds(monkeypatch, [["a.pc", "b.pc"]]) == (
        [("a-dev", "b-dev")], {"configured": True, "packages": ["a-dev", "b-dev"], "choices": {}, "refused": []})


def test_the_rounds_end_where_nothing_more_can_be_installed(monkeypatch):
    assert rounds(monkeypatch, [["a.pc"], ["two.pc"]]) == (
        [("a-dev",)], {"configured": False, "packages": ["a-dev"], "choices": {"two.pc": ["x-dev", "y-dev"]}, "refused": []})
    # a name no package has, and one whose package is there already: no other package helps
    assert rounds(monkeypatch, [["none.pc"]]) == ([], {"configured": False, "packages": [], "choices": {}, "refused": []})
    assert rounds(monkeypatch, [["there.pc"]]) == ([], {"configured": False, "packages": [], "choices": {}, "refused": []})
    # a configure killed for memory: the run that follows says it
    assert rounds(monkeypatch, [["a.pc"]], killed=True) == ([], {"configured": False, "packages": [], "choices": {}, "refused": []})


def test_a_choice_a_later_round_no_longer_asks_for_is_no_gap(monkeypatch):
    """The JDK that has `javah` has `java` too, which nine packages ship: the last configure stops at something else."""
    _, said = rounds(monkeypatch, [["two.pc", "a.pc"], ["none.pc"]], brings={"a-dev": "x-dev"})
    assert said == {"configured": False, "packages": ["a-dev"], "choices": {}, "refused": []}


def test_a_package_apt_refuses_keeps_no_other_out(monkeypatch):
    asked, said = rounds(monkeypatch, [["a.pc", "b.pc"]], refused=["b-dev"])
    assert asked == [("a-dev", "b-dev"), ("a-dev",), ("b-dev",)]
    assert said == {"configured": True, "packages": ["a-dev"], "choices": {}, "refused": []}
    # the configure goes on asking for it: the person reads that APT did not install it, and the next analysis tries again
    _, said = rounds(monkeypatch, [["a.pc"], ["b.pc"]], refused=["b-dev"])
    assert said == {"configured": False, "packages": ["a-dev"], "choices": {}, "refused": ["b-dev"]}
    assert configure_packages.gaps("meson", "app", said) == [
        {"kind": "system_packages_failed", "path": "app", "detail": "meson lacks b-dev, which APT did not install"}]


def test_the_answer_is_the_last_line_and_a_name_in_two_packages_is_a_gap():
    said = {"configured": False, "packages": ["a-dev"], "choices": {"two.pc": ["x-dev", "y-dev"]}, "refused": []}
    assert configure_packages.answer(f"configuring\n{configure_packages.MARK}{json.dumps(said)}\n") == said
    assert configure_packages.answer("Traceback") == {"configured": False, "packages": [], "choices": {}, "refused": []}
    [gap] = configure_packages.gaps("cmake", "app", said)
    assert (gap["kind"], gap["path"]) == ("system_package_unavailable", "app")
    assert gap["detail"] == "cmake did not find two.pc: Ubuntu ships it in x-dev or y-dev, a choice Daodan does not make"
