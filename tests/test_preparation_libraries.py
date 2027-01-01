"""The system libraries of a desktop start: the table of Ubuntu's packages built from the official indexes, and the
preparation lines that install what the environment's shared objects need and the loader does not find."""
from __future__ import annotations

import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

from daodan.core import preparation
from daodan.core.dynamic import runner
from daodan.core.preparation import desktop_wheels, display, dotnet, libraries

CONTENTS = """\
usr/lib/x86_64-linux-gnu/libdbus-1.so.3                     libs/libdbus-1-3
usr/lib/x86_64-linux-gnu/libasound.so.2                     libs/libasound2t64,universe/libs/liboss4-salsa-asound2
usr/lib/x86_64-linux-gnu/libtwice.so.1                      universe/libs/libtwice1,universe/libs/libtwice1-alt
lib/x86_64-linux-gnu/libz.so.1                              libs/zlib1g
usr/lib/x86_64-linux-gnu/libz.so                            libdevel/zlib1g-dev
usr/lib/x86_64-linux-gnu/pulseaudio/libpulsecommon-16.1.so  libs/libpulse0
usr/lib/x86_64-linux-gnu/.libkcapi.so.1.hmac                libs/libkcapi1
usr/share/doc/libdbus-1-3/copyright                         doc/libdbus-1-3
usr/lib/x86_64-linux-gnu/libdbus-1.so.3                     libs/libdbus-1-3
usr/lib/x86_64-linux-gnu/girepository-1.0/Gtk-3.0.typelib   introspection/gir1.2-gtk-3.0
usr/lib/girepository-1.0/Old-1.0.typelib                    universe/introspection/gir1.2-old-1.0
usr/lib/x86_64-linux-gnu/girepository-1.0/README            introspection/gir1.2-gtk-3.0
usr/share/app/girepository-1.0/Own-1.0.typelib              universe/gnome/app
usr/lib/x86_64-linux-gnu/pkgconfig/dbus-1.pc                libdevel/libdbus-1-dev
usr/lib/x86_64-linux-gnu/pkgconfig/gdk-3.0.pc               libdevel/libgtk-3-dev
usr/share/pkgconfig/alsa.pc                                 libdevel/libasound2-dev
usr/lib/x86_64-linux-gnu/pkgconfig/README.pc.txt            doc/libfoo-dev
usr/share/doc/libgtk-3-dev/gdk-3.0.pc                       doc/libgtk-3-doc
usr/lib/x86_64-linux-gnu/cmake/Qt5/Qt5Config.cmake          libdevel/qtbase5-dev,libdevel/qtbase5-gles-dev
usr/lib/x86_64-linux-gnu/cmake/Qt5/Qt5ModuleLocation.cmake  libdevel/qtbase5-dev
usr/lib/cmake/fmt/fmt-config.cmake                          libdevel/libfmt-dev
usr/share/Twice/cmake/TwiceConfig.cmake                     libdevel/libtwice-dev,libdevel/libtwice-alt-dev
usr/share/doc/libfmt-dev/examples/fmt-config.cmake          doc/libfmt-doc
"""
# Paragraphs of a Packages index: a program of another source is built with `qtbase5-dev`, and only its own source names
# `qtbase5-gles-dev`.
CONTROL = """\
Package: qtbase5-dev
Source: qtbase-opensource-src (5.15.13)
Depends: libgl-dev, qt5-qmake (= 5.15.13)

Package: qtbase5-gles-dev
Source: qtbase-opensource-src-gles

Package: qtbase5-gles-extra
Source: qtbase-opensource-src-gles
Depends: qtbase5-gles-dev (= 5.15.13)

Package: libtill-dev
Depends: libc6-dev, qtbase5-dev (>= 5.12) | qtbase5-gles-dev, libtwice-dev

Package: libshop-dev
Recommends: libtwice-alt-dev:any

"""
PC_PATH = "/usr/local/lib/x86_64-linux-gnu/pkgconfig:/usr/lib/x86_64-linux-gnu/pkgconfig:/usr/share/pkgconfig"
LOADER = """\
Shared library search path:
  (libraries located via /etc/ld.so.cache)
  /lib/x86_64-linux-gnu (system search path)
  /usr/lib/x86_64-linux-gnu (system search path)
  /lib (system search path)
  /usr/lib (system search path)

Subdirectories of glibc-hwcaps directories, in priority order:
  x86-64-v3 (supported, searched)
"""
TABLE = """\
# a header line
libasound.so.2\tlibasound2t64
libdbus-1.so.3\tlibdbus-1-3
libtwice.so.1\tlibtwice1 libtwice1-alt
cairo-1.0.typelib\tgir1.2-freedesktop
"""
# What glibc's ldd writes for an object with libraries the loader does not find. On an object the loader cannot read (a
# truncated one: `ld.so --verify` dies) it stops, and the files after it in the same call are lost.
LDD = """\
#!/bin/sh
for f in "$@"; do
  case "$f" in *truncated*) echo "ldd: exited with unknown exit code (135)" >&2; exit 1;; esac
  printf '%s:\\n\\tlibdbus-1.so.3 => not found\\n\\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x7f)\\n' "$f"
  printf '\\tlibtwice.so.1 => not found\\n\\tlibmimerapi.so => not found\\n'
done
"""
DESKTOP = {"root": ".", "surface": "desktop", "family": "python", "runner": "python", "argv": ["python", "main.py"]}


def test_the_table_keeps_the_loader_s_folders_and_the_packages_of_the_first_component():
    folders = libraries.search_path(LOADER)
    assert folders == ["lib/x86_64-linux-gnu", "usr/lib/x86_64-linux-gnu", "lib", "usr/lib"]
    assert libraries.table(CONTENTS.splitlines(keepends=True), folders) == [
        "Gtk-3.0.typelib\tgir1.2-gtk-3.0",  # a typelib in the girepository-1.0 folder of a loader's folder
        "Old-1.0.typelib\tgir1.2-old-1.0",
        "libasound.so.2\tlibasound2t64",  # main before universe
        "libdbus-1.so.3\tlibdbus-1-3",  # once, though two pockets ship it
        "libtwice.so.1\tlibtwice1 libtwice1-alt",  # two in the same component: no choice made
        "libz.so\tzlib1g-dev",
        "libz.so.1\tzlib1g",
    ]


def built(monkeypatch) -> dict[Path, list[str]]:
    lines = CONTENTS.splitlines(keepends=True)
    monkeypatch.setattr(libraries, "contents", lambda archive, suite, arch: iter(lines if suite == "noble" else ()))
    monkeypatch.setattr(libraries, "control", lambda archive, suite, arch: iter(CONTROL.splitlines(keepends=True)))
    return libraries.build("buildpack-deps:noble@sha256:0", f"amd64\nnoble\n{PC_PATH}\n{LOADER}")


def test_the_second_table_gives_the_package_of_each_module_in_pkg_config_s_search_path(monkeypatch):
    tables = built(monkeypatch)
    assert "Gtk-3.0.typelib\tgir1.2-gtk-3.0" in tables[libraries.TABLE]
    assert [row for row in tables[libraries.PKGCONFIG] if not row.startswith("#")] == [
        "alsa.pc\tlibasound2-dev",
        "dbus-1.pc\tlibdbus-1-dev",
        "gdk-3.0.pc\tlibgtk-3-dev",  # not the copy under /usr/share/doc, outside the search path
    ]
    assert not any(row.endswith(".pc") or ".pc\t" in row for row in tables[libraries.TABLE])
    assert any("/usr/share/pkgconfig" in row for row in tables[libraries.PKGCONFIG] if row.startswith("#"))


def test_the_third_table_gives_the_package_of_each_configuration_file_find_package_finds(monkeypatch):
    assert [row for row in built(monkeypatch)[libraries.CMAKE] if not row.startswith("#")] == [
        "Qt5Config.cmake\tqtbase5-dev",  # the one another source of the archive is built with
        "TwiceConfig.cmake\tlibtwice-alt-dev libtwice-dev",  # others are built with each: no choice made
        "fmt-config.cmake\tlibfmt-dev",  # not the copy under /usr/share/doc, which find_package does not look at
    ]


def test_find_package_looks_in_the_folders_its_reference_names_under_usr():
    search = ["lib/x86_64-linux-gnu", "usr/lib/x86_64-linux-gnu", "usr/lib"]
    for folder, name in (("usr/lib/x86_64-linux-gnu/cmake/Qt6", "Qt6Config.cmake"), ("usr/lib/cmake/SDL2", "sdl2-config.cmake"),
                         ("usr/share/eigen3/cmake", "Eigen3Config.cmake"), ("usr/lib/x86_64-linux-gnu/cmake/fmt-9", "fmt-config.cmake"),
                         ("usr/share/ECM/cmake", "ECMConfig.cmake")):
        assert libraries.configures(folder, name, search), (folder, name)
    for folder, name in (("usr/share/doc/libfmt-dev/examples", "fmt-config.cmake"), ("usr/lib/cmake/Qt6", "Qt6Targets.cmake"),
                         ("usr/lib/cmake/Qt6", "Config.cmake"), ("opt/lib/cmake/Qt6", "Qt6Config.cmake"),
                         ("usr/lib/cmake/Other", "Qt6Config.cmake"),
                         ("usr/lib/llvm-18/lib/cmake/llvm", "LLVMConfig.cmake")):  # CMake gets there through a link
        assert not libraries.configures(folder, name, search), (folder, name)


def test_the_committed_cmake_table_names_the_packages_of_the_desktop_toolkits():
    rows = [line.split("\t") for line in libraries.CMAKE.read_text(encoding="utf-8").splitlines()
            if not line.startswith("#")]
    assert all(len(row) == 2 and row[1] for row in rows)
    packages = dict(rows)
    assert packages["Qt5Config.cmake"] == "qtbase5-dev" and packages["Qt6Config.cmake"] == "qt6-base-dev"
    assert packages["ECMConfig.cmake"] == "extra-cmake-modules" and packages["sdl2-config.cmake"] == "libsdl2-dev"


def test_the_committed_pkg_config_table_names_the_modules_that_stopped_the_builds():
    rows = [line.split("\t") for line in libraries.PKGCONFIG.read_text(encoding="utf-8").splitlines()
            if not line.startswith("#")]
    assert all(len(row) == 2 and row[1] for row in rows)
    packages = dict(rows)
    assert packages["dbus-1.pc"] == "libdbus-1-dev" and packages["gdk-3.0.pc"] == "libgtk-3-dev"
    assert packages["alsa.pc"] == "libasound2-dev" and packages["gpg-error.pc"] == "libgpg-error-dev"


def test_a_library_s_name_has_numbers_after_so_and_may_carry_a_suffix():
    assert all(map(libraries.library, ("libz.so", "libz.so.1", "libstdc++.so.6.0.33", "libaio.so.1t64",
                                       "libstemmer.so.0d", "libpython3.12.so.1.0")))
    assert not any(map(libraries.library, (".libkcapi.so.1.hmac", "libfoo.sources", ".so.1", "libz.so.x")))


def test_the_index_is_taken_by_the_digest_its_release_file_gives(monkeypatch):
    index = gzip.compress(b"usr/lib/x86_64-linux-gnu/libdbus-1.so.3   libs/libdbus-1-3\n")
    sha256 = hashlib.sha256(index).hexdigest()
    archive = "https://archive.example/ubuntu"
    served = {f"{archive}/dists/noble/Release": f"SHA256:\n {sha256} {len(index)} Contents-amd64.gz\n".encode(),
              f"{archive}/dists/noble/by-hash/SHA256/{sha256}": index}
    monkeypatch.setattr(libraries, "fetched", served.__getitem__)
    assert list(libraries.contents(archive, "noble", "amd64")) == [
        "usr/lib/x86_64-linux-gnu/libdbus-1.so.3   libs/libdbus-1-3\n"]
    served[f"{archive}/dists/noble/by-hash/SHA256/{sha256}"] = gzip.compress(b"changed\n")
    try:
        list(libraries.contents(archive, "noble", "amd64"))
    except ValueError as said:
        assert "does not match" in str(said)
    else:
        raise AssertionError("an index that is not the one its Release names is taken")


def test_the_release_file_gives_the_digest_of_each_index():
    release = ("Origin: Ubuntu\nSuite: noble\nSHA256:\n"
               " 0a1b 51301092 Contents-amd64.gz\n 2c3d 40000000 Contents-arm64.gz\n")
    assert libraries.digest(release, "Contents-amd64.gz") == "0a1b"
    try:
        libraries.digest(release, "Contents-i386.gz")
    except ValueError as said:
        assert "Contents-i386.gz" in str(said)
    else:
        raise AssertionError("a file the Release does not list has no digest")


def scan(tmp_path: Path, install: str, asked=()) -> subprocess.CompletedProcess:
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "ldd").write_text(LDD, encoding="utf-8")
    (tmp_path / "bin" / "ldd").chmod(0o755)
    (tmp_path / "env" / "pkg").mkdir(parents=True, exist_ok=True)
    (tmp_path / "env" / "pkg" / "core.abi3.so").write_bytes(b"\x7fELF")
    (tmp_path / "table.tsv").write_text(TABLE, encoding="utf-8")
    script = "\n".join(libraries.lines([str(tmp_path / "env")], install, str(tmp_path / "table.tsv"), asked=asked))
    environment = {**os.environ, "PATH": f"{tmp_path / 'bin'}:{os.environ['PATH']}", "TMPDIR": str(tmp_path)}
    return subprocess.run(["sh", "-c", script], capture_output=True, text=True, env=environment, timeout=60)


def test_a_library_the_loader_does_not_find_is_installed_by_its_package(tmp_path):
    said = scan(tmp_path, "echo INSTALLED").stderr
    assert "DAODAN-LIBRARIES install libdbus-1-3" in said and "INSTALLED libdbus-1-3\n" in said
    assert "DAODAN-LIBRARIES libtwice.so.1 is in more than one package: libtwice1 libtwice1-alt" in said
    assert "DAODAN-LIBRARIES libmimerapi.so is in no package that puts it in the search path" in said
    assert "DAODAN-MISSING" not in said and preparation.missing(said) == []


def test_an_object_the_loader_cannot_read_loses_only_itself(tmp_path):
    (tmp_path / "env" / "pkg").mkdir(parents=True)
    for name in ("good.so", *(f"truncated-{n}.so" for n in range(9))):  # find's order is the folder's
        (tmp_path / "env" / "pkg" / name).write_bytes(b"\x7fELF")
    said = scan(tmp_path, "echo INSTALLED").stderr
    assert "INSTALLED libdbus-1-3" in said


def test_a_failed_install_is_the_gap_of_the_libraries(tmp_path):
    [gap] = preparation.missing(scan(tmp_path, "false").stderr)
    assert (gap["kind"], gap["tool"], gap["version"]) == ("toolchain_unavailable", "libraries", "ubuntu")
    assert "did not install" in gap["detail"]


def test_the_names_a_program_asks_for_are_installed_with_those_its_objects_need(tmp_path):
    said = scan(tmp_path, "echo INSTALLED", ["printf '%s\\n' libasound.so.2 Cairo-1.0.typelib", "false"]).stderr
    installed = next(line.split()[1:] for line in said.splitlines() if line.startswith("INSTALLED "))
    assert set(installed) >= {"libasound2t64", "gir1.2-freedesktop"} and "Cairo" not in said
    assert "DAODAN-LIBRARIES the names a program asks for were not read" in said and preparation.missing(said) == []


def test_a_gircore_program_asks_for_the_typelibs_of_the_packages_it_is_restored_with(tmp_path, monkeypatch):
    """**Example.** `Till` references `GirCore.Gtk-4.0`, whose own references bring `GirCore.Pango-1.0`. The preparation
    installs `gir1.2-gtk-4.0` and `gir1.2-pango-1.0`, with the libraries GirCore loads as the program runs."""
    said = {"version": 1, "projects": [
        {"path": "/work/Till/Till.csproj", "frameworks": [{
            "framework": "net10.0", "topLevelPackages": [{"id": "gircore.Gtk-4.0"}, {"id": "Serilog"}],
            "transitivePackages": [{"id": "GirCore.Pango-1.0"}, {"id": "GirCore.GObject-2.0.Integration"}]}]},
        {"path": "/work/Core/Core.csproj"}]}  # a project with no package
    (tmp_path / "dotnet").write_text(f"#!/bin/sh\n[ \"$*\" = 'list Till.csproj package --include-transitive --format json' ]"
                                     f" && echo '{json.dumps(said)}'\n", encoding="utf-8")
    (tmp_path / "dotnet").chmod(0o755)
    (tmp_path / "Till").mkdir()
    monkeypatch.setattr(dotnet, "folder", lambda root: str(tmp_path / root))
    till = {"root": "Till", "surface": "desktop", "runner": "dotnet", "argv": ["dotnet", "run", "--project", "Till.csproj"]}
    [command] = dotnet.typelibs([till, till, {**till, "root": "Api", "surface": "web"}, DESKTOP])
    command = command.replace("/usr/bin/python3", sys.executable)  # the container's own
    done = subprocess.run(["sh", "-c", command], capture_output=True, text=True, timeout=60,
                          env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"})
    assert done.stdout.split() == ["Gtk-4.0.typelib", "Pango-1.0.typelib"]
    assert libraries.packages(["Gtk-4.0.typelib"]) == {"Gtk-4.0.typelib": ["gir1.2-gtk-4.0"]}


def test_a_desktop_start_scans_its_environment_after_the_restores_and_gets_the_table():
    planned = display.plan(Path("."), {"apps": [DESKTOP]})
    assert planned["inputs"] == {libraries.TABLE.name: libraries.TABLE, libraries.WHEELS.name: libraries.WHEELS}
    lines = display.after_prepare([DESKTOP])
    assert "python3-tk" in lines[0] and "libxcb" not in lines[0]  # Qt's libraries come from the scan, not a list
    scan, lookup, install = lines[1:]
    assert scan.startswith(f"find /work {preparation.VENVS} {preparation.HOME} ") and "for f do ldd \"$f\"; done" in scan
    assert f" {preparation.IN}/{libraries.TABLE.name} " in lookup
    assert "-q install -y --no-install-recommends $(cat" in install


def test_a_desktop_start_gets_the_libraries_its_family_s_toolkits_name_where_the_scan_cannot_read_them():
    """Fyne and Gio compile against development packages, Avalonia loads its libraries by name, JavaFX and Compose hold
    theirs in a jar: each family has its own, and a start with no window asks for none."""
    asked = {family: display.after_prepare([{**DESKTOP, "family": family}])[0]
             for family in ("go", "dotnet", "gradle", "maven")}
    named = {"go": " xorg-dev", "dotnet": " libice6", "gradle": " libgtk-3-0t64", "maven": " libgtk-3-0t64"}
    for family, line in asked.items():
        assert all((name in line) == (name == named[family]) for name in set(named.values())), family
        assert " python3-tk" in line and " xvfb" in line  # the window reader's and the screen, for every family
    assert "libegl1" in asked["dotnet"].split()  # the only way to draw of an Avalonia program without `Software`
    assert display.after_prepare([{**DESKTOP, "family": "go", "surface": "web"}]) == []


def test_wheel_runtime_libraries_require_an_identical_source_and_project_homepage():
    def dependencies(kind):
        assert kind == "Depends"
        return [SimpleNamespace(or_dependencies=[SimpleNamespace(name=p) for p in names])
                for names in (["libone"], ["libtwo", "libother"], ["libinstalled"], ["python3"], ["libunknown"])]

    dist = SimpleNamespace(metadata={"Name": "PyExample", "Home-page": "http://example.org/team/project"})
    origin = "https://example.org/team/project/"
    candidate = SimpleNamespace(source_name="pyexample", homepage=origin, get_dependencies=dependencies)
    cache = {"python3-example": SimpleNamespace(candidate=candidate),
             "libinstalled": SimpleNamespace(is_installed=True), "libone": SimpleNamespace(is_installed=False),
             "libtwo": SimpleNamespace(is_installed=False), "libunknown": SimpleNamespace(is_installed=False)}
    libraries = {"libone", "libtwo", "libinstalled"}
    assert desktop_wheels.providers(dist, cache, libraries) == {"libone"}
    for url in ("https://example.org/other", None, "file:///team/project", "https://[", origin + "?project=other",
                "https://user@example.org/team/project", origin + "#other"):
        candidate.homepage = url
        assert not desktop_wheels.providers(dist, cache, libraries)
    candidate.homepage, candidate.source_name = origin, "different"
    assert not desktop_wheels.providers(dist, cache, libraries)


def test_a_desktop_lookup_only_receives_paths_of_its_prepared_python():
    paths = {".": f"{preparation.VENVS}/selected/bin/python", "other": f"{preparation.VENVS}/other/bin/python"}
    lines = display.after_prepare([DESKTOP], {"interpreters": paths})
    [probe] = [line for line in lines if libraries.WHEELS.name in line]
    assert paths["."] in probe and paths["other"] not in probe and "python3 -I" in probe
    lines = display.after_prepare([DESKTOP], {"interpreters": {".": "$(poetry env info -e)"}})
    assert not any(libraries.WHEELS.name in line for line in lines)


def test_a_pilot_has_no_scan_and_no_table():
    electron = {"root": ".", "pilot": "electron"}
    assert "inputs" not in display.plan(Path("."), {"apps": [electron]})
    assert not any("ldd" in line for line in display.after_prepare([electron]))


def test_the_runner_gives_a_specialist_s_inputs_to_the_container(tmp_path):
    assert runner.restored(tmp_path, {"apps": [DESKTOP], "toolchains": []})["inputs"] == {
        libraries.TABLE.name: libraries.TABLE, libraries.WHEELS.name: libraries.WHEELS}


def test_the_committed_table_says_its_sources_and_names_qt_s_libraries():
    text = libraries.TABLE.read_text(encoding="utf-8")
    header = [line for line in text.splitlines() if line.startswith("#")]
    rows = [line.split("\t") for line in text.splitlines() if not line.startswith("#")]
    assert any("Contents-amd64.gz" in line for line in header) and any(preparation.IMAGE.split("@")[0] in line
                                                                       for line in header)
    assert all(len(row) == 2 and row[1] for row in rows)
    assert [row[0] for row in rows] == sorted({row[0] for row in rows})
    packages = dict(rows)
    assert packages["libdbus-1.so.3"] == "libdbus-1-3" and packages["libxcb-cursor.so.0"] == "libxcb-cursor0"
    # the typelibs of the two PyGObject cases of benchmarks/gui-python, as the host reads them for a plan
    assert libraries.packages(["Gtk-3.0.typelib", "GtkSource-5.typelib", "Nope-9.typelib"]) == {
        "Gtk-3.0.typelib": ["gir1.2-gtk-3.0"], "GtkSource-5.typelib": ["gir1.2-gtksource-5"], "Nope-9.typelib": []}
