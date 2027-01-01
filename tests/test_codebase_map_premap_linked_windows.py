"""The window of a C or C++ program from its link line (`daodan/core/premap/linked_windows.py`): the words both tools
write for the same library, then the answers of CMake 4.4.5 and Meson 1.12.1 for a project with two programs
(`tests/fixtures/premap/<tool>/window-programs/`, recorded with GTK 4.8.3 on Debian 12)."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from daodan.core.premap import cmake, linked_windows, meson

FIXTURES = Path(__file__).with_name("fixtures") / "premap"
MULTIARCH = "/usr/lib/x86_64-linux-gnu"


@pytest.mark.parametrize("word, tech, library", [
    (f"{MULTIARCH}/libQt6Widgets.so.6.4.2", "qt", "Qt6Widgets"),  # CMake 4.4.5 on Debian 12's Qt
    (f"{MULTIARCH}/libQt5Quick.so.5.15.13", "qt", "Qt5Quick"),
    ("vcpkg_installed/x64-linux/lib/libQt6Widgets.a", "qt", "Qt6Widgets"),
    (f"{MULTIARCH}/libgtk-3.so", "gtk", "gtk-3"),
    ("-lwx_gtk3u_core-3.2", "wxwidgets", "wx_gtk3u_core-3.2"),
    (f"{MULTIARCH}/libwx_gtk3u_core-3.2.so.0.2.2", "wxwidgets", "wx_gtk3u_core-3.2"),
    ("-lSDL2", "sdl", "SDL2"),
    (f"{MULTIARCH}/libSDL2-2.0.so.0.3000.0", "sdl", "SDL2-2.0"),
    ("third_party/glfw/src/libglfw3.a", "glfw", "glfw3"),
])
def test_a_library_that_makes_windows_is_known_by_each_word_that_links_it(word, tech, library):
    assert linked_windows.surface(["-lz", word, "-lm"], "app/CMakeLists.txt") == {
        "surface": "desktop", "reaches": {"chain": ["app/CMakeLists.txt"], "tech": tech, "import": library}}


@pytest.mark.parametrize("word", [
    f"{MULTIARCH}/libQt6Core.so.6.4.2", f"{MULTIARCH}/libQt6QuickTest.so", "-lwx_baseu-3.2", "-lwx_gtk3u_core_test",
    "-lSDL2_mixer", "-lgtk-4-unix-print", "-L/opt/gtk-4/lib", "-Wl,-rpath,/opt/Qt6Widgets", "Qt6Widgets.o", ""])
def test_a_library_a_program_without_a_window_uses_too_says_nothing(word):
    assert linked_windows.surface([word], "CMakeLists.txt") == {}


@pytest.mark.parametrize("tool, build_file", [(cmake, "CMakeLists.txt"), (meson, "meson.build")])
def test_the_program_linked_with_a_toolkit_starts_on_the_desktop_and_the_other_does_not(tool, build_file):
    """CMake's `shop-till` has GTK only through the project's own static library. `stock-sync` links GIO, GTK's base."""
    folder = FIXTURES / tool.NAME / "window-programs"
    files = sorted(path.name for path in folder.iterdir())
    inventory = SimpleNamespace(files=files, headers=dict.fromkeys(files),
                                text=lambda rel: (folder / rel).read_text(encoding="utf-8"))
    context = SimpleNamespace(inventory=inventory)
    recorded = json.loads(folder.with_suffix(".json").read_text(encoding="utf-8"))["runs"]
    commands = tool.commands(context)
    # what each command asks, not its script's own text (`test_codebase_map_premap_cmake._asked`)
    assert [(run["command"]["cwd"], run["command"]["argv"][3:]) for run in recorded] == [
        (command["cwd"], command["argv"][3:]) for command in commands]
    window, plain = tool.read(context, commands, [run["result"] for run in recorded])["facts"]["starts"]
    assert window["argv"][0].endswith(("/shop-till", "/shop-labels")) and plain["argv"][0].endswith("/stock-sync")
    assert (window["surface"], window["reaches"]) == (
        "desktop", {"chain": [build_file], "tech": "gtk", "import": "gtk-4"})
    assert "surface" not in plain and "reaches" not in plain
