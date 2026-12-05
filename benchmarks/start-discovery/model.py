"""The input and output facts of start discovery."""

from __future__ import annotations

import posixpath
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal, Protocol


class Project(Protocol):
    def files(self) -> Iterable[str]: ...

    def read_text(self, path: str) -> str: ...


@dataclass(frozen=True)
class Module:
    folder: str
    manifests: tuple[str, ...] = ()
    technologies: tuple[str, ...] = ()
    runnable: bool = False


Source = Literal["declared", "launcher", "entry_point", "framework_default"]
SOURCE_ORDER: tuple[Source, ...] = ("declared", "launcher", "entry_point", "framework_default")
Kind = Literal["start", "test"]


@dataclass(frozen=True, order=True)
class Place:
    source: Source
    file: str
    line: int


@dataclass(frozen=True)
class Gap:
    code: str
    why: str
    file: str | None = None
    line: int | None = None
    module: str | None = None


@dataclass(frozen=True)
class Hit:
    kind: Kind
    folder: str | None
    port: int | None = None
    surface: str | None = None
    exact_folder: bool = False


@dataclass(frozen=True)
class Candidate:
    cwd: str
    argv: tuple[str, ...]
    place: Place
    script: str | None = None
    hit: Hit | None = None
    body_cwd: str | None = None
    publish: bool = True
    monitored: bool = False


def folder(path: str) -> str:
    return posixpath.dirname(path) or "."


def inside(root: str, path: str) -> bool:
    return root == "." or root == path or path.startswith(root + "/")


def relative(root: str, path: str) -> str | None:
    if "\\" in path or "\0" in path or posixpath.isabs(path) or (len(path) > 1 and path[1] == ":"):
        return None
    joined = posixpath.normpath(posixpath.join(root, path))
    return None if joined == ".." or joined.startswith("../") else joined


def port_number(value: object) -> int | None:
    if not isinstance(value, (str, int)) or not str(value).isascii() or not str(value).isdecimal():
        return None
    text = str(value).lstrip("0") or "0"
    if len(text) > 5:
        return None
    number = int(text)
    return number if 1 <= number <= 65535 else None
