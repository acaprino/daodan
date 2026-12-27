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

from daodan.core.premap import meson
from daodan.core.preparation import configure_packages, libraries

LOGS = Path(__file__).with_name("fixtures") / "configure-packages"


def logged(tmp_path, name, passed=False):
    """The lookups of a log the File API's index points to, its error index where the configure failed (CMake 4.4.5)."""
    reply = tmp_path / "build" / ".cmake" / "api" / "v1" / "reply"
    reply.mkdir(parents=True)
    log = shutil.copy(LOGS / f"{name}.yaml", tmp_path / "wherever.yaml")
    (reply / "log.json").write_text(json.dumps({"kind": "configureLog", "path": str(log)}))
    (reply / f"{'index' if passed else 'error'}-2026-12-27T09-54-08-0318.json").write_text(json.dumps(
        {"objects": [{"kind": "configureLog", "jsonFile": "log.json"}], "reply": {}}))
    return list(configure_packages.cmake_lookups(configure_packages.events(tmp_path), passed))


def test_cmake_s_log_gives_the_files_of_a_package_and_the_programs_of_the_last_search(tmp_path):
    assert logged(tmp_path / "a", "package") == [["Qt6.cps", "qt6.cps", "Qt6Config.cmake", "qt6-config.cmake"]]
    # the program of an earlier call did not stop the configure: the one of the last call did
    assert logged(tmp_path / "b", "program") == [["gperf4", "gperf"]]
    assert configure_packages.events(tmp_path / "none") == []  # Meson, or a CMake before 4.1
    # Nothing stopped a configure that passes: each search counts, as that of wxWidgets, whose only trace is `wx-config`
    assert logged(tmp_path / "c", "program", passed=True) == [["ccache-nope"], ["gperf4", "gperf"]]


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


def test_a_package_is_a_toolkit_s_where_it_brings_one_or_a_library_made_with_one(monkeypatch):
    """What `apt-cache depends --important` of Ubuntu 24.04 says of four packages, shortened. Qt keeps its SVG images in
    packages that name no other of its development packages: the library of its widgets says whose they are."""
    said = {"libgtk-4-dev": "  Depends: libgtk-4-1\n  Depends: pkgconf\n",
            "libgtkmm-4.0-dev": "  Depends: libgtk-4-dev\n  Depends: libpangomm-2.48-dev\n",
            "qt6-svg-dev": "  Depends: libqt6svgwidgets6\n",
            "libqt6svgwidgets6": " |Depends: <libqt6gui6>\n    libqt6gui6t64\n  Depends: <qt6-base-abi>\n    libqt6core6t64\n",
            "libcups2-dev": "  Depends: libcups2t64\n", "libcups2t64": "  Depends: libgnutls30t64\n"}
    monkeypatch.setattr(configure_packages, "run", lambda argv, **_: SimpleNamespace(
        stdout="".join(f"{name}\n{said.get(name, '')}" for name in argv[4:])))
    assert configure_packages.needs("libqt6svgwidgets6") == {"libqt6gui6t64", "libqt6core6t64"}
    assert [name for name in said if configure_packages.toolkit(name)] == [
        "libgtk-4-dev", "libgtkmm-4.0-dev", "qt6-svg-dev", "libqt6svgwidgets6"]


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


def test_the_private_headers_ubuntu_keeps_apart_are_those_of_the_libraries_there(monkeypatch):
    """Qt gives `Qt6::GuiPrivate` with its modules. Ubuntu has its headers in a package of their own."""
    monkeypatch.setattr(configure_packages, "on_image", lambda: {
        "qt6-base-dev", "qt6-tools-dev", "qt6-tools-private-dev", "zlib1g-dev", "libqt6core6t64"})
    monkeypatch.setattr(configure_packages, "run", lambda argv, **_: SimpleNamespace(
        stdout="qt6-base-private-dev\nqt6-tools-private-dev\nqt6-declarative-private-dev\n" if argv[1] == "pkgnames" else ""))
    assert configure_packages.private() == ["qt6-base-private-dev"]


def test_a_configure_that_passes_says_its_answer_and_what_it_looked_for_in_vain(monkeypatch):
    """Meson's messages are on the standard error, where they are not taken for the answer."""
    def run(argv, **options):
        Path(options["env"]["DAODAN_PKG_CONFIG_MISSING"]).write_text("gtk4\ngtk4\n")
        return SimpleNamespace(returncode=0, stdout='{"targets": []}', stderr="Program sassc found: NO\n")
    monkeypatch.setattr(configure_packages, "run", run)
    monkeypatch.setattr(configure_packages.shutil, "chown", lambda *_: None)
    assert configure_packages.configure(["meson"]) == (0, '{"targets": []}', [["gtk4.pc"], ["sassc"]])


def rounds(monkeypatch, needs, *, refused=(), killed=False, brings={}, opened=(), optional=None, apart=()):
    """`main` on a configure that stops at each of `needs` in turn, a name or several that it says together; what APT is
    asked, and the answer. `brings` is what a package has installed with it, `apart` the packages of private headers that
    a need of no lookup (`.h`) waits for. Once it passes, the configure builds the
    program `optional` gives only with GTK, and then needs what it says too, and looks for gtkmm in vain."""
    has, asked = set(), []
    owners = {"a.pc": ["a-dev"], "b.pc": ["b-dev"], "two.pc": ["x-dev", "y-dev"], "there.pc": ["there-dev"],
              "gtk4.pc": ["libgtk-4-dev"], "gtkmm-4.0.pc": ["libgtkmm-4.0-dev"], "qpa.h": ["qt6-base-private-dev"]}

    def install(*packages):
        asked.append(packages)
        if set(packages) & set(refused):
            return False
        has.update(packages, (brings[one] for one in packages if one in brings))
        return True

    def configure(argv):
        assert argv == ["cmake", "-S", "."]
        def missing(names):
            return next((need for need in names if not set(owners.get(need[0], need)) & has), ())
        if lost := missing(needs):
            return 137 if killed else 1, "stopped", [[name] for name in lost if name.endswith(".pc")]
        toolkit, also = optional or ([], [])
        if lost := missing(toolkit):
            return 0, "", [[name] for name in ("b.pc", "two.pc", *lost)]
        if lost := missing(also):
            return 1, "stopped", [[name] for name in lost]
        return (0, replies("till"), [["gtkmm-4.0.pc"]]) if optional else (0, replies(), [])

    def apt(*words):
        asked.append(words)
        has.difference_update(words[2:])

    monkeypatch.setattr(configure_packages, "prepare", lambda: None)
    monkeypatch.setattr(configure_packages, "apt", apt)
    monkeypatch.setattr(configure_packages, "on_image", lambda: set(has))
    monkeypatch.setattr(configure_packages, "run", lambda argv, **_: SimpleNamespace(
        stdout="x\n  Depends: libgtk-4-1\n" if {*argv} & {"libgtk-4-dev", "libgtkmm-4.0-dev"} else ""))
    monkeypatch.setattr(configure_packages, "private", lambda: sorted(set(apart) - has))
    monkeypatch.setattr(configure_packages, "present", lambda package: package == "there-dev" or package in has)
    monkeypatch.setattr(configure_packages, "install", install)
    monkeypatch.setattr(configure_packages, "configure", configure)
    monkeypatch.setattr(configure_packages.Owners, "of", lambda self, name: owners.get(name, []))
    return asked, configure_packages.main("/work", str(libraries.DATA), set(opened), ["cmake", "-S", "."])


def replies(*names):
    """A configure's answer as `premap.cmake.SCRIPT` prints it: the reply files of CMake's File API."""
    return "".join(f"\x1etarget-{name}.json\n" + json.dumps({"type": kind, "nameOnDisk": name})
                   for name, kind in (*((name, "EXECUTABLE") for name in names), ("libtill.a", "STATIC_LIBRARY")))


def test_the_programs_of_a_configure_are_its_executables_and_what_meson_installs():
    assert configure_packages.programs(replies("till") + "\x1ectest.json\nnull") == {"till"}
    assert configure_packages.programs(json.dumps({"targets": [
        {"type": "executable", "filename": ["/b/src/till"]}, {"type": "shared library", "filename": ["/b/libtill.so"]}],
        "installed": {"/w/labels.py": "/usr/bin/labels", "/w/stock.bash": "/usr/share/bash-completion/completions/stock",
                      "/w/data": "/usr/share/stock"}})) == {"till", "labels"}
    # what `install(PROGRAMS shop.py DESTINATION bin RENAME stock)` gives, a file of data, and a program of the system's
    assert configure_packages.programs("\x1edirectory-..json\n" + json.dumps({"installers": [
        {"type": "file", "destination": "bin", "paths": [{"from": "shop.py", "to": "stock"}, "labels"]},
        {"type": "file", "destination": "share/shop", "paths": ["till"]}, {"type": "target", "destination": "bin"}]})
        + "\x1etarget-git.json\n" + json.dumps({"type": "EXECUTABLE", "nameOnDisk": "git", "imported": True})
    ) == {"stock", "labels"}
    assert configure_packages.PROGRAMS == meson.PROGRAMS
    assert configure_packages.programs("") == set()  # a preset's listing, or nothing


def test_a_program_of_the_menu_that_a_configure_leaves_out_gets_its_toolkit(monkeypatch):
    """**Example.** The shop's build makes the server always, and `till` only where it finds GTK. The configure passes on
    an image without GTK, and the project's menu entry opens `till`: Daodan installs GTK, then the library that the
    configure asks for with it. `b.pc`, looked for in vain too, is no toolkit's, and stays out."""
    passed = {"configured": True, "choices": {}, "refused": []}
    for name, package in (("gtk4.pc", "libgtk-4-dev"), ("gtkmm-4.0.pc", "libgtkmm-4.0-dev")):
        assert rounds(monkeypatch, [], opened=["till"], optional=([[name]], [["a.pc"]])) == (
            [(package,), ("a-dev",)], {**passed, "packages": [package, "a-dev"]})
    # a configure that failed first goes on in the same way, and no entry, or one of a program that is built, asks nothing
    assert rounds(monkeypatch, [["a.pc"]], opened=["till"], optional=([["gtk4.pc"]], [])) == (
        [("a-dev",), ("libgtk-4-dev",)], {**passed, "packages": ["a-dev", "libgtk-4-dev"]})
    assert rounds(monkeypatch, [], optional=([["gtk4.pc"]], [])) == ([], {**passed, "packages": []})
    assert rounds(monkeypatch, [], opened=["till"], optional=([], [])) == ([], {**passed, "packages": []})


def test_a_configure_that_asks_for_nothing_more_gets_the_private_headers_once(monkeypatch):
    """**Example.** The shop's `till` draws with a private part of Qt (`Qt6::GuiPrivate`): with Qt there, CMake stops at a
    folder that does not exist, and no search failed. One that stops for something else gets them once, and goes on failing."""
    said = {"configured": True, "packages": ["a-dev", "qt6-base-private-dev"], "choices": {}, "refused": []}
    asked = [("a-dev",), ("qt6-base-private-dev",)]
    assert rounds(monkeypatch, [["a.pc"], ["qpa.h"]], apart=["qt6-base-private-dev"]) == (asked, said)
    assert rounds(monkeypatch, [["a.pc"], ["none.h"]], apart=["qt6-base-private-dev"]) == (asked, {**said, "configured": False})
    assert rounds(monkeypatch, [["a.pc"]], apart=["qt6-base-private-dev"]) == (asked[:1], {**said, "packages": ["a-dev"]})


def test_a_toolkit_that_brings_no_program_goes_away(monkeypatch):
    """The configure with GTK stops at a library that Ubuntu does not have, or has in two packages, or builds no `label`
    that the menu opens: the packages go, with those they brought, and the answer is the configure's that passed, with no
    choice left. Those that brought `till` stay."""
    gtk, gtkmm, cairo = "libgtk-4-dev", "libgtkmm-4.0-dev", "libcairo2-dev"
    for opened, also, asked, kept in ((["till"], [["none.pc"]], [(gtk,), ("purge", "-y", cairo, gtk)], []),
                                      (["till"], [["two.pc"]], [(gtk,), ("purge", "-y", cairo, gtk)], []),
                                      (["label"], [], [(gtk,), (gtkmm,), ("purge", "-y", cairo, gtk, gtkmm)], []),
                                      (["label", "till"], [], [(gtk,), (gtkmm,), ("purge", "-y", gtkmm)], [gtk])):
        assert rounds(monkeypatch, [["a.pc"]], opened=opened, optional=([["gtk4.pc"]], also), brings={gtk: cairo}) == (
            [("a-dev",), *asked], {"configured": True, "packages": ["a-dev", *kept], "choices": {}, "refused": []})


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
