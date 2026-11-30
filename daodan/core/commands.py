"""The commands the user and the assistant state for a folder of the project: what runs its tests, starts or builds it.

They live in the project's file, the `.daodan` the app keeps beside a checkout of its own (`egress.project_file_of`,
named `FILE`), never in the analysed project, beside its network answers: one row a command
(`project_file.commands_kept`) with who stated it, its author (`egress.person`, as for a manual edit) and its instant.
A project with no project file (MCP and the command line, on a folder of their own) keeps them in this process alone
(`HELD`): they hold for its run and are not saved. An entry is `{kind, root, argv, by, author, stated_at}`, with
`port`, `surface` (one of `registry_build.SURFACES`) and, for `tests`, the `runner` where given: `kind` one of
`KINDS`, `root` the folder from the project's root (`.` the root), `argv` the command's words. `by` says who stated
it, `user` or `assistant`; an entry the user confirmed keeps `proposed_by`. One entry per kind, folder and, for
`tests`, runner: a new one takes its place, but the assistant never takes the place of the user's.

`listed` gives each its `grade`: `confermato` for the user's of the person who runs Daodan, `proposto` for the
assistant's and for any of another author (a file received from someone), which is listed with its author and never
preselected (`dynamic.preselected`, `dynamic.app.chosen`), so that MCP and the command line never run it, until the
person confirms it (`confirm`) and it is theirs.

`merged` puts them before the pre-map's entries of the same kind, which `dynamic.declared` and `dynamic.app.plan` rank
by `dynamic.PRECEDENCE` (user, assistant, CI). A command runs only in the container, as every other does, and the hosts
it reaches are approved only in the app (`egress`). The app sets, confirms and removes (`/api/app/command`, `user`);
MCP only proposes (`codebase_map_set_command`, always `assistant`).

What the person chose to run lives beside them, one row with its author and instant (`choose`, `chosen`,
`project_file.choice_kept`): a list of choices `{kind, root, runner, source, declared_in, argv}`, one a slot
(`dynamic.slot`), `source` None for none of its alternatives. A project with no choice never pressed the button, `[]`
pressed it with nothing ticked; the choice of another author is none, until the person presses the button.
"""
from __future__ import annotations

import contextlib
import posixpath
import sqlite3
import sys
import threading
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import egress  # noqa: E402
from daodan.core import project_file  # noqa: E402
from daodan.core import repository  # noqa: E402

FILE = repository.PROJECT  # where a command is kept, its `declared_in` (`merged`): the project file
KINDS = ("tests", "starts", "builds")
GRADES = {"user": "confermato", "assistant": "proposto"}
HELD: dict[str, dict] = {}  # {<project>: {"commands": [entry], "choice": {choices, author} | None}}, with no file
_HELD_LOCK = threading.Lock()


def _root(project: str, root) -> str:
    """`root` as the folder from the project's root, refused when it is no relative path inside the project."""
    if not isinstance(root, str) or not root.strip() or Path(root).is_absolute() or root.startswith(("/", "\\")):
        raise ValueError(f"root must be a folder of the project, relative to its root: {root!r}")
    rel = posixpath.normpath(root.replace("\\", "/"))
    base = Path(project).resolve()
    if rel == ".." or rel.startswith("../") or not (base / rel).resolve().is_relative_to(base):
        raise ValueError(f"root is outside the project: {root!r}")
    return rel


def _runner(argv: list[str]) -> str:
    """The test runner a command starts: the longest an observer declares that its words begin with (the CI's rule,
    `premap.renovate._runners`), else its first word."""
    from daodan.core.premap import renovate
    return next((name for name in renovate._runners() if argv[:len(name.split())] == name.split()), argv[0])


def _words(argv) -> bool:
    return isinstance(argv, list) and bool(argv) and all(isinstance(word, str) and word for word in argv)


def entry(project: str, given: dict, by: str) -> dict:
    """The entry `given` as it is kept, stated now by the person who runs Daodan, checked: a ValueError names what is
    wrong."""
    if by not in GRADES:
        raise ValueError(f"by must be one of {', '.join(GRADES)}: {by!r}")
    if not isinstance(given, dict):
        raise ValueError("a command is an object")
    kind, argv = given.get("kind"), given.get("argv")
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}: {kind!r}")
    if not _words(argv):
        raise ValueError("argv must be a nonempty list of nonempty strings")
    from daodan.core.registry_build import SURFACES
    port, surface = given.get("port"), given.get("surface")
    if port is not None and (type(port) is not int or not 0 < port < 65536):
        raise ValueError(f"port must be a number from 1 to 65535: {port!r}")
    if surface is not None and surface not in SURFACES:
        raise ValueError(f"surface must be one of {', '.join(SURFACES)}: {surface!r}")
    kept = {"kind": kind, "root": _root(project, given.get("root", ".")), "argv": list(argv), "by": by,
            "author": egress.person(), "stated_at": project_file._now()}
    if kind == "tests":
        kept["runner"] = given["runner"] if isinstance(given.get("runner"), str) and given["runner"] else _runner(argv)
    return {**kept, **({"port": port} if port is not None else {}), **({"surface": surface} if surface else {})}


def _key(entry: dict) -> tuple:
    return entry["kind"], entry["root"], entry.get("runner")


def _graded(row: dict, person: str) -> dict:
    """The entry with its `grade`: `proposto` for the assistant's, and for any of another author than `person`."""
    return {**row, "grade": GRADES[row["by"]] if row.get("author") == person else GRADES["assistant"]}


@contextlib.contextmanager
def _file(project: str, write: bool = False):
    """The project file of `project`, open; to `write`, made with the schema alone where there is none yet
    (`project_file.ensure`). None where the project has none, and, to read, where it is not there yet."""
    path = egress.project_file_of(project)
    if path is None or not (write or path.exists()):
        yield None
        return
    if write:
        project_file.ensure(path)
    with contextlib.closing(project_file.open_project(path, write=write)) as db:
        yield db


def _stored(project: str) -> list[dict]:
    """The project's commands as kept; none where its file cannot be read."""
    try:
        with _file(project) as db:
            if db is None:
                return [dict(row) for row in HELD.get(project, {}).get("commands", ())]
            return project_file.commands_kept(db)
    except (sqlite3.Error, ValueError, OSError):  # `ProjectError` is a ValueError
        return []


def listed(project: str) -> list[dict]:
    """The project's commands, as kept, each with its `grade` (see the module's docstring)."""
    person = egress.person()
    return [_graded(row, person) for row in _stored(project)]


def _change(project: str, change) -> list[dict]:
    """The project's commands after `change(rows) -> rows`, written whole, all or nothing
    (`project_file.change_commands`, else `HELD`), each with its `grade`."""
    with _file(project, write=True) as db:
        if db is not None:
            rows = project_file.change_commands(db, change)
        else:
            with _HELD_LOCK:
                held = HELD.setdefault(project, {})
                rows = held["commands"] = change([dict(row) for row in held.get("commands", ())])
    person = egress.person()
    return [_graded(row, person) for row in rows]


def set(project: str, given: dict, by: str) -> list[dict]:  # noqa: A001 - the module's verb, `commands.set`
    """Keep the command `given`, stated `by` the user or the assistant, in place of the one of the same kind, folder
    and runner; the assistant's never replaces the user's. The project's commands after it."""
    kept = entry(project, given, by)

    def change(rows: list[dict]) -> list[dict]:
        there = next((row for row in rows if _key(row) == _key(kept)), None)
        if there is not None and there["by"] == "user" and by == "assistant":
            raise ValueError(f"the user set the {kept['kind']} command of {kept['root']}: the assistant does not "
                             "replace it")
        return [*(row for row in rows if _key(row) != _key(kept)), kept]
    return _change(project, change)


def _match(rows: list[dict], kind: str, root: str, runner: str | None) -> dict:
    found = [row for row in rows if row["kind"] == kind and row["root"] == root
             and (runner is None or row.get("runner") == runner)]
    if len(found) != 1:
        raise ValueError(f"no single {kind} command of {root} is kept" + (f" for {runner}" if runner else ""))
    return found[0]


def confirm(project: str, kind: str, root: str, runner: str | None = None) -> list[dict]:
    """The person confirms a command that is `proposto`, the assistant's or another author's: it is the person's, the
    user's (`confermato`), given now, and the assistant's keeps who proposed it."""
    root, person = _root(project, root), egress.person()

    def change(rows: list[dict]) -> list[dict]:
        row = _match(rows, kind, root, runner)
        if row["by"] == "user" and row.get("author") == person:
            raise ValueError(f"the {kind} command of {root} is the user's: there is nothing to confirm")
        mine = {**row, "by": "user", "author": person, "stated_at": project_file._now(),
                **({"proposed_by": "assistant"} if row["by"] == "assistant" else {})}
        return [mine if other is row else other for other in rows]
    return _change(project, change)


def remove(project: str, kind: str, root: str, runner: str | None = None) -> list[dict]:
    """The command is no longer kept: the pre-map's, or the tool's convention, run again."""
    root = _root(project, root)

    def change(rows: list[dict]) -> list[dict]:
        row = _match(rows, kind, root, runner)
        return [other for other in rows if other is not row]
    return _change(project, change)


def _choice(project: str, given: dict) -> dict:
    """The choice `given` as it is kept, checked: a ValueError names what is wrong."""
    from daodan.core.dynamic import SOURCES
    if not isinstance(given, dict):
        raise ValueError("a choice is an object")
    kind, source, argv = given.get("kind"), given.get("source"), given.get("argv")
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}: {kind!r}")
    if source is not None and source not in SOURCES:
        raise ValueError(f"source must be one of {', '.join(SOURCES)}, or null for none: {source!r}")
    if argv is not None and not _words(argv):
        raise ValueError("argv must be a nonempty list of nonempty strings, or null")
    for key in ("runner", "declared_in"):
        if given.get(key) is not None and not (isinstance(given[key], str) and given[key]):
            raise ValueError(f"{key} must be a nonempty string, or null: {given[key]!r}")
    return {"kind": kind, "root": _root(project, given.get("root", ".")), "runner": given.get("runner"),
            "source": source, "declared_in": given.get("declared_in"), "argv": None if argv is None else list(argv)}


def chosen(project: str) -> list[dict] | None:
    """What the person chose to run for the project (`choose`): None where they never pressed the button, or the
    choice kept is another author's; `[]` where they pressed it with nothing ticked. A choice that is not well formed
    is left out."""
    try:
        with _file(project) as db:
            held = HELD.get(project, {}).get("choice") if db is None else project_file.choice_kept(db)
    except (sqlite3.Error, ValueError, OSError):  # `ProjectError` is a ValueError
        return None
    if not held or held.get("author") != egress.person() or not isinstance(held.get("choices"), list):
        return None
    kept = []
    for row in held["choices"]:
        try:
            kept.append(_choice(project, row))
        except ValueError:
            continue
    return kept


def choose(project: str, choices: list[dict] | None) -> list[dict] | None:
    """Keep `choices` as the person's, whole, in place of the earlier ones; None forgets them, as if the button was
    never pressed. All are checked first: a ValueError names what is wrong, and nothing changes."""
    if choices is not None and not isinstance(choices, list):
        raise ValueError("the choices are a list, or null")
    kept = None if choices is None else [_choice(project, one) for one in choices]
    person = egress.person()
    with _file(project, write=True) as db:
        if db is not None:
            project_file.keep_choice(db, kept, person)
        else:
            with _HELD_LOCK:
                HELD.setdefault(project, {})["choice"] = None if kept is None else {"choices": kept, "author": person}
    return kept


def merged(record: dict, project: str) -> dict:
    """The pre-map `record` with the project's commands before its own entries of the same kind, in the pre-map's form:
    a `starts` or `builds` entry runs its `argv` (`mode` `start` or `build`, `runner` its first word, no build before
    it), a start with its `surface` where the row states one (else its module's decides, `dynamic.app.surface`), and
    `declared_in` names the project file (`FILE`); each keeps its `grade` and `author`. The record itself is not
    changed."""
    rows = sorted(listed(project), key=lambda row: list(GRADES).index(row["by"]))
    if not rows:
        return record
    merged = dict(record)
    for kind in KINDS:
        mine = [row for row in rows if row["kind"] == kind]
        if not mine:
            continue
        shaped = [{key: value for key, value in row.items() if key not in ("kind", "stated_at")}
                  | {"declared_in": FILE} |
                  ({} if kind == "tests" else {"mode": "start" if kind == "starts" else "build",
                                               "runner": row["argv"][0], "port": row.get("port"),
                                               "needs_build": False})
                  | ({"surface": row["surface"]} if kind == "starts" and row.get("surface") else {})
                  for row in mine]
        merged[kind] = [*shaped, *(record.get(kind) or ())]
    return merged
