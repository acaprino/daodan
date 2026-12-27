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


def nearest_first(folders) -> list[str]:
    """The deepest first, the root last."""
    return sorted(folders, key=lambda folder: (folder == ".", -len(folder), folder))


def folder_of(folders, file: str) -> str | None:
    """The first of `folders` that holds `file` (the nearest, when they are `nearest_first`)."""
    return next((folder for folder in folders if inside(file, folder)), None)


def is_template_path(rel: str) -> bool:
    """Whether any path segment holds an unrendered template placeholder (e.g. `{{cookiecutter.project_name}}`)."""
    return any(("{{" in part and "}}" in part) or ("{%" in part and "%}" in part)
               for part in PurePosixPath(rel).parts)


def in_dev_container(rel: str) -> bool:
    """Whether `rel` is a file of a `.devcontainer` folder: a Dockerfile or a Compose file there builds the environment
    the developer works in (containers.dev), never the application."""
    return ".devcontainer" in PurePosixPath(rel).parts[:-1]


def is_dev_container_config(rel: str) -> bool:
    """Whether `rel` is at one of the places the Dev Container specification gives a configuration."""
    path = PurePosixPath(rel)
    if path.name == ".devcontainer.json":
        return not in_dev_container(rel)
    return path.name == "devcontainer.json" and ".devcontainer" in path.parts[:-1][-2:]
