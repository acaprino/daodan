"""The window a desktop menu entry declares for a program the pre-map already starts.

A project that ships a program with windows for Linux writes a Desktop Entry for it (`*.desktop`, freedesktop's
specification): the menu shows the entry, and its `Exec` runs the program. `attach` reads the project's entries and
their templates (`shop.desktop.in`) and puts a start on the `desktop` surface where an entry runs that start's program
with no word of its own (`surface_declared_in` names the file). No start comes from an entry: what builds the program,
and how it runs in the container, is what each build tool's source states.

An entry says so when its group `[Desktop Entry]` is an application (`Type`) that the menu shows (neither `Hidden` nor
`NoDisplay`, which background services have), and `Exec` holds the program alone, the codes the menu fills aside (`%F`,
`%u`, a document to open). It says nothing where `Terminal` is true (the program writes in a terminal), and where `Exec`
has another word: with an option or a subcommand the program can do something else than the start does, and `env`, `sh`
or `flatpak` run another program. A template whose program is a variable (`Exec=@BIN@`, `${BIN}`) names no program. Two entries
of one program that disagree about the terminal say nothing. `programs` is the same reading for a build tool that says
which programs it installs (`meson`): the entry tells those with a window among them.

A surface a source states stays. One inferred from the program's imports (`reaches`) becomes declared: the file is the
project's own word. A program with windows and no entry keeps its start as it was.

Evaluated and not used: `desktop-file-validate`, which prints errors and no command; GLib's `Gio.DesktopAppInfo`, a
native library the host may lack; PyXDG, one more dependency for the same INI file. `configparser` reads the file and
`shlex.split` the command, whose quoting is the shell's and nothing else of it is (GLib reads it with
`g_shell_parse_argv`). Nothing runs, so no CPU or memory of its own.
"""
from __future__ import annotations

import configparser
import posixpath
import shlex

from daodan.core.paths import inside

GROUP = "Desktop Entry"
PROJECT_FILES = {None: r"/\.desktop(?:\.in)*$/"}  # an entry and its templates, as `programs` takes them


def programs(inventory) -> dict[str, str]:
    """The entry that opens each program in a window, by the program's file name."""
    said: dict[str, dict[bool, str]] = {}
    for rel in inventory.files:
        name = posixpath.basename(rel)
        while name.endswith(".in"):  # `shop.desktop.in.in`: translated, then configured
            name = name.removesuffix(".in")
        if not name.endswith(".desktop"):
            continue
        entry = configparser.ConfigParser(allow_no_value=True, comment_prefixes=("#",), delimiters=("=",),
                                          interpolation=None, strict=False)
        try:
            entry.read_string(inventory.text(rel))
            held = entry[GROUP] if entry.has_section(GROUP) else {}
            if held.get("type") != "Application" or any(held.get(key) == "true" for key in ("hidden", "nodisplay")):
                continue
            program, *words = shlex.split(held.get("exec") or "")
        except (configparser.Error, ValueError):  # no entry, a changed file, or a template's own syntax
            continue
        name = posixpath.basename(program)
        if all(len(word) == 2 and word[0] == "%" for word in words) and not {"@", "$"} & set(name):
            said.setdefault(name, {}).setdefault(held.get("terminal") == "true", rel)
    return {program: entries[False] for program, entries in said.items() if len(entries) == 1 and False in entries}


def opens(opened: dict[str, str], folder: str) -> dict:
    """What a configure command of `folder` carries for its runner: the programs of `opened` (`programs`) whose entry is in
    that folder. A configure that passes and builds none of a name can have left it out (`configure_packages`)."""
    names = [program for program, entry in opened.items() if inside(entry, folder)]
    return {"opens": names} if names else {}


def _program(start: dict) -> str | None:
    """The file name of the program `start` runs with no word of its own: the one its source states (`program`), the
    binary Cargo or the target Bazel runs, or the command itself. None where the command runs something else."""
    match start.get("argv"):
        case ["go", "run", _] | ["dotnet", "run", *_]:
            return start.get("program")
        case ["cargo", "run", "--bin", name]:
            return name
        case ["bazel", "run", label]:
            return label.rpartition(":")[2]
        case [program]:
            return posixpath.basename(program)
    return None


def attach(record: dict, inventory) -> None:
    """Put each start of `record` a desktop entry opens on the `desktop` surface."""
    starts = record.get("starts") or ()
    if not starts or not (opened := programs(inventory)):
        return
    for index, start in enumerate(starts):
        entry = opened.get(_program(start))
        if entry and (start.get("reaches") or not start.get("surface")):
            starts[index] = {**{key: value for key, value in start.items() if key != "reaches"},
                             "surface": "desktop", "surface_declared_in": entry}
