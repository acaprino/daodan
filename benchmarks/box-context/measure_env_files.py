"""Measure which files of fetched projects are environment files (`daodan/secrets`), and by which sign.
No file of a project is opened but its command files, read as the box reads them; nothing runs and no model is asked.

    python benchmarks/box-context/measure_env_files.py <work> [<work> ...] [--out results/env-files.json]

Each `<work>/<case>/project` is a project. Per project: `files`, the environment files Git tracks, each `example` or
not and recognised by `register` (the names Daodan never reads, `.env.*`) or by `linguist` alone (`*.env`);
`declared`, the files a Compose service's `env_file:` or an `--env-file` of a command node names, each `found`
(recognised by its name), `unrecognised` (tracked, its name no sign) or `untracked` (the project does not carry it);
`shaped`, what a reading of the contents would add: the other tracked files the shell grammar reads as assignments of
variables alone (what an environment file is to the shell that sources it), each with what the recogniser's catalogue
calls its name, none where it knows no such name. A file Daodan never reads is not opened, nor one over `SHAPED_BYTES`.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import posixpath
import shlex
from pathlib import Path

from daodan import secrets
from daodan.core import source_files
from daodan.core.languages import _treesitter
from daodan.core.premap import command_nodes
from daodan.formats import detection

FLAG = "--env-file"
SHAPED_BYTES = 65536
ASSIGNS = {"variable_assignment", "declaration_command", "comment"}  # the shell grammar's: `A=1`, `export A=1`


def shaped(text: str) -> bool:
    """Whether the shell grammar reads `text` as assignments of variables and nothing else."""
    root = _treesitter.get_parser("bash")[0].parse(text.encode("utf-8")).root_node
    kinds = [child.type for child in root.named_children]
    return not root.has_error and "variable_assignment" in kinds + [
        inner.type for child in root.named_children if child.type == "declaration_command"
        for inner in child.named_children] and set(kinds) <= ASSIGNS


def _declared(node: dict) -> list[str]:
    """The environment files a command node names, as written."""
    names = []
    for _line, said in node["runs"]:
        field, _, value = said.partition(": ")
        if field == "env_file":  # a Compose service's: a path, or a list of paths and of mappings with a `path`
            held = json.loads(value) if value.startswith("[") else [value]
            names += [one["path"] if isinstance(one, dict) else one for one in held]
            continue
        try:
            words = shlex.split(said, comments=True)
        except ValueError:
            continue
        names += [word for at, word in enumerate(words[1:]) if words[at] == FLAG]
        names += [word.partition("=")[2] for word in words if word.startswith(FLAG + "=")]
    return [name for name in names if isinstance(name, str) and "$" not in name]  # a variable names no file here


def measured(project: Path) -> dict:
    tracked_list, why = source_files.git_tracked(project)
    tracked = set(tracked_list)
    found = secrets.filter_env_paths(tracked_list)
    files = {rel: {"example": example, "by": "register" if fnmatch.fnmatchcase(posixpath.basename(rel).lower(), ".env*") else "linguist"}
             for rel, example in found}
    declared: dict[str, str] = {}
    for rel in sorted(filter(command_nodes.reader, tracked)):
        try:
            nodes = command_nodes.read(rel, source_files.read_text(project / rel))[0]
        except (OSError, ValueError):
            continue
        for node in nodes:
            for name in _declared(node):
                path = posixpath.normpath(posixpath.join(node["root"], name))
                declared[path] = "found" if path in files else "unrecognised" if path in tracked else "untracked"
    alike = {}
    for rel in sorted(tracked - set(files)):
        path = project / rel
        if (source_files.is_forbidden(posixpath.basename(rel)) or path.is_symlink() or not path.is_file()
                or path.stat().st_size > SHAPED_BYTES):
            continue
        try:
            if shaped(path.read_text(encoding="utf-8")):
                alike[rel] = detection.linguist_name(path)
        except (OSError, UnicodeDecodeError):
            continue
    return {"case": project.parent.name, "files": files, "declared": declared, "shaped": alike,
            **({"gap": why} if why else {})}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, nargs="+")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rows = [measured(project) for work in args.work for project in sorted(work.resolve().glob("*/project"))]
    for row in rows:
        if row["files"] or row["declared"] or row["shaped"]:
            print(row["case"], *(f"{rel}{'*' if one['example'] else ''}" for rel, one in row["files"].items()),
                  *(f"[{state}: {rel}]" for rel, state in row["declared"].items() if state != "found"),
                  *(f"[shaped: {rel} {'/'.join(called) or '?'}]" for rel, called in row["shaped"].items()))
    files = [one for row in rows for one in row["files"].values()]
    states = [state for row in rows for state in row["declared"].values()]
    summary = {"projects": len(rows), "with_files": sum(bool(row["files"]) for row in rows), "files": len(files),
               **{by: sum(one["by"] == by for one in files) for by in ("register", "linguist")},
               "examples": sum(one["example"] for one in files),
               "examples_linguist": sum(one["example"] and one["by"] == "linguist" for one in files),
               **{state: states.count(state) for state in ("found", "unrecognised", "untracked")},
               "shaped_unknown_name": sum(not called for row in rows for called in row["shaped"].values()),
               "shaped_known_name": sum(bool(called) for row in rows for called in row["shaped"].values())}
    print(summary)
    if args.out:
        args.out.write_text(json.dumps({"summary": summary, "projects": rows}, indent=1, ensure_ascii=False) + "\n",
                            encoding="utf-8")
