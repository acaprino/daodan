"""Relative POSIX paths of a project: whether one sits in a folder, and which of some folders no other holds."""
from __future__ import annotations

from pathlib import PurePosixPath


def inside(rel: str, parent: str) -> bool:
    """Whether relative POSIX path `rel` equals or sits below `parent` (`''` or `'.'` for the root)."""
    clean = parent.rstrip("/")
    return not clean or clean == "." or rel.rstrip("/") == clean or rel.startswith(f"{clean}/")


def holders(rel: str) -> set[str]:
    """`rel` and every folder `inside(rel, folder)` is true of: those above it, and the root as '.' and ''."""
    return {rel, ".", "", *(folder.as_posix() for folder in PurePosixPath(rel).parents)}


def outermost(folders) -> list[str]:
    """The members of `folders`, in their order, that no other member holds (`holders`)."""
    given = set(folders)
    return [folder for folder in folders if not (holders(folder) - {folder}) & given]


def is_template_path(rel: str) -> bool:
    """Whether any path segment holds an unrendered template placeholder (e.g. `{{cookiecutter.project_name}}`)."""
    return any(("{{" in part and "}}" in part) or ("{%" in part and "%}" in part)
               for part in PurePosixPath(rel).parts)
