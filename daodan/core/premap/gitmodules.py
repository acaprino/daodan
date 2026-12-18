"""Source: the Git submodules `.gitmodules` declares, read from the file, never run.

The file is Git's configuration format: `[submodule "name"]` sections of `key = value` lines. Each submodule is
an excluded folder: another repository, not code of the project. A submodule whose
folder is missing or empty is a `submodule_absent` gap: its code is not in the project. The commit a gitlink
pins is Git's index, not this file: it stays absent.
"""
from __future__ import annotations

import json

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core import confinement
from daodan.core.manifest_syntax import tree

NAME, VERSION, RANK = "gitmodules", "daodan/premap/v2", "reader"


def _paths(text: str) -> dict[str, str | None]:
    """Git config sections own their variables. Only a submodule's path can exclude a folder."""
    root, said, picked = tree("git_config", text)
    found = {}
    for section in picked(root, ["section"]):
        names = picked(section, ["section_name"])
        if not names or said(names[0]).casefold() != "submodule":
            continue
        subsections = picked(section, ["subsection_name"])
        if not subsections:
            raise ValueError(f"line {section.start_point[0] + 1} has no submodule name")
        name = said(subsections[0])
        found.setdefault(name, None)
        for variable in picked(section, ["variable"]):
            keys = picked(variable, ["name"])
            if not keys or said(keys[0]).casefold() != "path":
                continue
            value = variable.child_by_field_name("value")
            raw = said(value).strip() if value is not None else ""
            # A single quoted Git string uses JSON-compatible escapes. Do not join mixed literal fragments.
            if raw.startswith('"'):
                try:
                    raw = json.loads(raw)
                except ValueError:
                    raw = None
            elif '"' in raw or "\\" in raw:
                raw = None
            found[name] = raw
    return found


def run(context: FactContext) -> FactResult | None:
    path = context.root / ".gitmodules"
    confinement.reject_link_chain(path)
    if not path.is_file():
        return None
    excluded, gaps = [], []

    def unread(detail: str) -> None:
        gaps.append({"kind": "manifest_unreadable", "path": ".gitmodules", "detail": detail,
                     "remedy": "Check the Git config grammar installation and give each submodule a literal path."})

    try:
        paths = _paths(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        unread(str(error))
        paths = {}
    for name, folder in sorted(paths.items()):
        if not folder:
            unread(f"submodule {name} has no readable literal path")
            continue
        try:
            disk = confinement.safe_subpath(context.root, folder)
            if disk == context.root.resolve():
                raise confinement.ConfinementError("a submodule cannot be the project root")
        except confinement.ConfinementError as error:
            gaps.append({"kind": "submodule_outside_project", "path": folder,
                         "detail": f"invalid project path for submodule {name}. {error}",
                         "remedy": "Use a relative folder inside the project without symbolic links."})
            continue
        folder = disk.relative_to(context.root.resolve()).as_posix()
        excluded.append({"path": folder + "/", "why": "submodule"})
        if not disk.is_dir() or not any(disk.iterdir()):
            gaps.append({"kind": "submodule_absent", "path": folder,
                         "detail": f"submodule {name} is not checked out. Its code is missing from the project.",
                         "remedy": "Check out this submodule and rescan the project."})
    return {"facts": {"excluded": excluded}, "gaps": gaps}
