"""The window of a C or C++ program, from the libraries its link line names.

CMake's file API (`link.commandFragments` of an executable target) and Meson's introspection (the `linker` parameters of
an executable) give the line the program is linked with, as the project's own configure resolved it: the libraries of
the static ones it links are on it too. A program linked with a library of `WINDOWS` starts on the `desktop` surface.
The library can be there and the program show no window, so `reaches` says the surface is inferred
(`dynamic.app.stated`). `find_package` and `dependency()` calls are not read: they say what a project looks for, not
which program uses it. A toolkit only a shared library of the project links is not on the program's line, so that
program stays as it was.
"""
from __future__ import annotations

from fnmatch import fnmatchcase
from pathlib import PurePosixPath
from typing import Iterable

# The library each toolkit makes its windows with, as Linux links it. QtCore, QtNetwork or wx's base do not count: a
# program without a window uses them too.
WINDOWS = {"Qt[56]Widgets": "qt", "Qt[56]Quick": "qt", "gtk-[34]": "gtk", "wx_*_core-*": "wxwidgets",
           "SDL[23]": "sdl", "SDL2-2.0": "sdl", "glfw": "glfw", "glfw3": "glfw"}


def _library(word: str) -> str:
    """The library a word of a link line names: `z` for `-lz`, `/usr/lib/libz.so.1` and `out/libz.a`; else ''."""
    if word.startswith("-l"):
        return word[2:]
    name = PurePosixPath(word).name
    end = max(name.find(".so"), name.find(".a"))  # a file's name has no grammar; a version can hold dots before it
    return name[3:end] if name.startswith("lib") and end > 3 else ""


def surface(words: Iterable[str], site: str) -> dict:
    """The surface of the program linked with `words` and declared in the file `site`; {} with no window library."""
    for library in map(_library, words):
        for pattern, tech in WINDOWS.items():
            if fnmatchcase(library, pattern):
                return {"surface": "desktop", "reaches": {"chain": [site], "tech": tech, "import": library}}
    return {}
