"""The typelibs a program in Python or JavaScript asks of GObject Introspection, and their Ubuntu packages: what lets
it load a library such as GTK, which no linker checks. `Gtk-4.0.typelib` is `gir1.2-gtk-4.0`'s.

**Example.** `main.py` says `gi.require_version("Gtk", "4.0")`, or `main.js` says `import Gtk from
'gi://Gtk?version=4.0'`. The preparation installs `gir1.2-gtk-4.0`, and the window opens.

Evaluated: PyGObject and GJS resolve a namespace only when the line runs, and no tool of theirs or of GObject
Introspection was found that lists the namespaces a program asks, so the lines are read from the syntax tree. A file
that cannot be read or parsed asks none here: the start then names the typelib it lacks. Nothing runs, so no CPU or
memory of its own.
"""
from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
import posixpath
import re
import shlex
from urllib.parse import parse_qs, urlsplit

from . import libraries

REQUIRE_VERSION = "require_version"
PART = re.compile(r"[A-Za-z0-9_.-]+")  # GI namespace / version identifier (no whitespace or newlines)


def _python(root) -> Iterator[tuple[str, str]]:
    """The calls `gi.require_version(<string>, <string>)`: PyGObject's «Ensures the namespace gets loaded with the
    given version» (https://pygobject.gnome.org/guide/api/api.html). The bare name counts too (`from gi import
    require_version`); it is not resolved, so a project's own function of that name counts as well (gtimelog's wraps
    PyGObject's), and a name that is no typelib ends as a line of the log."""
    # shortcut: two plain strings alone, not `require_versions` or a call through another name; read them when a case
    # has one.
    from daodan.core.languages._treesitter import nodes_of_types

    for call in nodes_of_types("python", root, ["call"]):
        function, arguments = call.child_by_field_name("function"), call.child_by_field_name("arguments")
        if function is None or arguments is None:
            continue
        named = function
        if function.type == "attribute":  # gi.require_version
            owner, named = function.child_by_field_name("object"), function.child_by_field_name("attribute")
            if owner is None or owner.type != "identifier" or owner.text != b"gi":
                continue
        if named is None or named.type != "identifier" or named.text != REQUIRE_VERSION.encode():
            continue
        texts = []
        for one in arguments.named_children[:2]:
            if [child.type for child in one.children] != ["string_start", "string_content", "string_end"]:
                continue
            prefix = (one.children[0].text or b"").decode("ascii", "ignore").lower().rstrip("'\"")
            if "b" not in prefix:  # bytes literals are not GI namespace/version strings
                texts.append(one.children[1].text.decode("utf-8", "replace"))
        if len(texts) == 2:
            yield texts[0], texts[1]


def _javascript(root) -> Iterator[tuple[str, str | None]]:
    """The imports `gi://<namespace>?version=<version>` (https://gitlab.gnome.org/GNOME/gjs/-/blob/master/doc/ESModules.md).
    One with no version (None) takes the newest installed."""
    # shortcut: not the scripts written before GJS 1.68 (`imports.gi.versions.Gtk = '3.0'`, `pkg.require`); read them
    # when a case's build asks for no development package of the library.
    from daodan.core.languages._treesitter import nodes_of_types

    for statement in nodes_of_types("javascript", root, ["import_statement"]):
        source = statement.child_by_field_name("source")
        if source is None or [child.type for child in source.children[1:-1]] != ["string_fragment"]:
            continue
        try:
            url = urlsplit(source.children[1].text.decode("utf-8", "replace"))
            versions = parse_qs(url.query).get("version", [None])
        except ValueError:  # no URL
            continue
        if url.scheme == "gi":
            yield url.netloc, versions[0]


READERS = {".py": ("python", REQUIRE_VERSION.encode(), _python), ".js": ("javascript", b"gi://", _javascript)}
PROJECT_FILES = {language: f"*{suffix}" for suffix, (language, _mark, _read) in READERS.items()}


def asked(project: Path, sources) -> list[str]:
    """The typelib files the `sources` ask, by name (`libraries.TYPELIBS`). A namespace asked with no version
    is the one Ubuntu has; where it has several, the program takes what the others bring (Gtk 4's package brings
    `Gdk-4.0.typelib`)."""
    from daodan.core import confinement, source_files
    from daodan.core.languages._treesitter import get_parser

    root, found = Path(project).resolve(), set()
    for rel in sources:
        language, mark, read = READERS.get(posixpath.splitext(rel)[1], (None, None, None))
        if read is None:
            continue
        try:
            loaded = confinement.read_source(root, confinement.safe_subpath(root, rel), source_files.MAX_PARSE_BYTES)
        except (OSError, confinement.ConfinementError):
            continue
        if loaded is None or mark not in loaded[1] or (pair := get_parser(language)) is None:
            continue
        found.update((name, version) for name, version in read(pair[0].parse(loaded[1]).root_node)
                     if PART.fullmatch(name) and (version is None or PART.fullmatch(version)))
    files = set()
    for name, version in found:
        held = [f"{name}-{version}.typelib"] if version is not None else libraries.typelibs(name)
        files.update(held if len(held) == 1 else ())
    return sorted(files)


def packages(project: Path, files) -> tuple[list[str], list[str]]:
    """The packages of the typelibs the sources among `files` ask, and the shell lines that name those in no single
    package of the table."""
    owners = libraries.packages(asked(project, files))
    return (sorted({held[0] for held in owners.values() if len(held) == 1}),
            [f"echo {shlex.quote(f'DAODAN-LIBRARIES {name} is in no single package of the table')} >&2"
             for name in sorted(name for name, held in owners.items() if len(held) != 1)])
