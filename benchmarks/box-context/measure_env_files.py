"""Measure which files of fetched projects are environment files (`daodan/core/env_files.py`), and by which sign.
No file of a project is opened but its command files, read as the box reads them; nothing runs and no model is asked.

    python benchmarks/box-context/measure_env_files.py <work> [<work> ...] [--out results/env-files.json]

Each `<work>/<case>/project` is a project. Per project: `files`, the environment files Git tracks, each `example` or
not and recognised by `register` (the names Daodan never reads, `.env.*`) or by `linguist` alone (`*.env`);
`declared`, the files a Compose service's `env_file:` or an `--env-file` of a command node names, each `found`
(recognised by its name), `unrecognised` (tracked, its name no sign) or `untracked` (the project does not carry it).
"""
from __future__ import annotations

import argparse
import json
import posixpath
import shlex
from pathlib import Path

from daodan.core import container, env_files, source_files
from daodan.core.premap import command_nodes

FLAG = "--env-file"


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
    tracked = set(source_files.git_tracked(project)[0])
    found, why = env_files.find(project)
    files = {rel: {"example": example, "by": "register" if container.dotenv(posixpath.basename(rel)) else "linguist"}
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
    return {"case": project.parent.name, "files": files, "declared": declared, **({"gap": why} if why else {})}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, nargs="+")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rows = [measured(project) for work in args.work for project in sorted(work.resolve().glob("*/project"))]
    for row in rows:
        if row["files"] or row["declared"]:
            print(row["case"], *(f"{rel}{'*' if one['example'] else ''}" for rel, one in row["files"].items()),
                  *(f"[{state}: {rel}]" for rel, state in row["declared"].items() if state != "found"))
    files = [one for row in rows for one in row["files"].values()]
    states = [state for row in rows for state in row["declared"].values()]
    summary = {"projects": len(rows), "with_files": sum(bool(row["files"]) for row in rows), "files": len(files),
               **{by: sum(one["by"] == by for one in files) for by in ("register", "linguist")},
               "examples": sum(one["example"] for one in files),
               "examples_linguist": sum(one["example"] and one["by"] == "linguist" for one in files),
               **{state: states.count(state) for state in ("found", "unrecognised", "untracked")}}
    print(summary)
    if args.out:
        args.out.write_text(json.dumps({"summary": summary, "projects": rows}, indent=1, ensure_ascii=False) + "\n",
                            encoding="utf-8")
