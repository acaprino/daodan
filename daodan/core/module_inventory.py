"""The snapshot as module derivation reads it: files and directories, source text
verified against the snapshot hash, and the path and digest helpers every module
step shares."""
from __future__ import annotations

from functools import cached_property
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re

from daodan.core import confinement
from daodan.core import source_files
from daodan.core.paths import inside
from daodan.core.tree_scope import DEPENDENCY_DIRS, READ_DOT_DIRECTORIES, Perimeter, workspace_glob

EMPTY_DIRECTORY = "directory holds no inventoried file"


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode("utf-8")).hexdigest()


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(name).casefold()).strip("-")


def _posix(value: str) -> str:
    return str(value).replace("\\", "/").strip().strip("/")


def _dirname(rel: str) -> str:
    return rel.rsplit("/", 1)[0] if "/" in rel else "."


def _join(base: str, relative: str) -> str:
    joined = os.path.normpath(os.path.join("" if base == "." else base, relative)).replace(os.sep, "/")
    return "." if joined in ("", ".") else joined.strip("/")


def _is_address(path: str) -> bool:
    """Whether what a manifest gives as a path is an address, as written or after `_join`, which leaves one slash of its
    `://`. It is no folder of the project, and no record repeats it: it can hold a password, and the secret check knows
    the one of an address with both slashes, and not under every scheme."""
    return ":/" in path


def _decoded(data: bytes, encoding: str = "utf-8") -> str:
    """`data` as text, each line ending with a line feed."""
    return data.decode(encoding, errors="replace").replace("\r\n", "\n").replace("\r", "\n")


class StaleSource(ValueError):
    """A file on disk no longer matches the snapshot; nothing derived from it is evidence."""


class _Inventory:
    """Snapshot files and directories, with source text verified against the snapshot hash."""

    def __init__(self, store):
        self.store = store
        self.root = Path(store["root"])
        self.target = store.get("target") or "."
        self.headers = dict(store.iter_listed())  # the inventory's rows: `scan` and `stack` run before `parse`
        self.files = sorted(self.headers)
        self.directories: set[str] = {"."}
        for rel in self.files:
            parts = rel.split("/")
            for depth in range(1, len(parts)):
                self.directories.add("/".join(parts[:depth]))
        self._text: dict[str, str] = {}
        self._lines: dict[str, dict[str, int]] = {}

    @cached_property
    def digest(self) -> str:
        from daodan.core.snapshot_store import inventory_digest
        return inventory_digest(self.store, listed=self.headers.items())

    @cached_property
    def perimeter(self) -> Perimeter | None:
        """Where the walk of step 1 goes, for a path the snapshot lacks; None when the target is one file."""
        target = (self.root / self.target).resolve()
        return Perimeter(target) if target.is_dir() else None

    def exists(self, path: str) -> bool:
        return path in self.headers or path in self.directories

    def hash(self, rel: str) -> str | None:
        header = self.headers.get(rel)
        return header.get("raw_hash") if header else None

    def data(self, rel: str) -> bytes:
        """The bytes of `rel`, which the snapshot has seen."""
        expected = self.hash(rel)
        if not expected:
            raise StaleSource(f"{rel} has no raw source hash in the inventory; refresh the manifest")
        path = self.root / rel
        try:
            read = confinement.read_source(self.root, path, source_files.MAX_FILE_BYTES)
        except OSError as error:
            raise ValueError(f"cannot read {rel}; refresh the manifest") from error
        if read is None:
            raise ValueError(f"source exceeds the inventory size limit: {rel}; refresh the manifest")
        _, data = read
        if hashlib.sha256(data).hexdigest() != expected:
            raise StaleSource(f"source changed since the snapshot: {rel}; refresh the manifest")
        return data

    def text(self, rel: str, *, cache: bool = True) -> str:
        if rel not in self._text:
            text = _decoded(self.data(rel))
            if not cache:
                return text
            self._text[rel] = text
        return self._text[rel]

    def line_of(self, path: str, value: str) -> int | None:
        from daodan.core.manifest_syntax import literal_lines
        if not value or path not in self.headers:
            return None
        if path not in self._lines:
            self._lines[path] = literal_lines(path, self.text(path))
        return self._lines[path].get(value)

    def files_under(self, paths: list[str], excluded: list[str] = ()) -> list[str]:
        return [rel for rel in self.files if any(inside(rel, p) for p in paths)
                and not any(inside(rel, p) for p in excluded)]

    def glob_directories(self, base: str, pattern: str) -> list[str]:
        """Directories matching a workspace pattern: `*` stays inside one segment, `**` crosses segments."""
        relative = _join(base, pattern.rstrip("/"))
        matcher = workspace_glob(relative)
        return sorted(d for d in self.directories if d != "." and matcher.fullmatch(d))

    def absence(self, rel: str) -> str:
        """Why a cited path is not in the snapshot."""
        rel = _posix(rel)
        parts = PurePosixPath(rel).parts
        if not parts or ".." in parts or PurePosixPath(rel).is_absolute() or ":" in parts[0]:
            return "not a project-relative path"
        if any(part.startswith(".") and part not in READ_DOT_DIRECTORIES for part in parts[:-1]):
            return "inside a dot directory, outside the map perimeter"
        path, perimeter = self.root / rel, self.perimeter
        # a folder of such a name that Git tracks a file in is the project's own (`tree_scope`): asked of the deepest,
        # when the perimeter holds it; outside the target its name prunes it
        named = [depth for depth, part in enumerate(parts, 1) if part in DEPENDENCY_DIRS]
        folder = self.root.joinpath(*parts[:named[-1]]) if named else None
        if named and not (perimeter and folder.resolve().is_relative_to(perimeter.base)
                          and perimeter.covers(folder / "probe")):
            return "inside a dependency or build directory, outside the map perimeter"
        try:
            exists, is_dir = path.exists(), path.is_dir()
        except OSError:
            exists, is_dir = False, False
        if not exists:
            return "absent from the tree"
        if is_dir and parts[-1].startswith(".") and parts[-1] not in READ_DOT_DIRECTORIES:
            return "inside a dot directory, outside the map perimeter"
        probe = path / "probe" if is_dir else path
        if perimeter and perimeter.git_ignore == "applied" and not perimeter.covers(probe):
            return "ignored by Git, outside the map perimeter"
        if is_dir:
            return EMPTY_DIRECTORY
        if not source_files.is_inventory_path(path):
            return "file type the map does not inventory"
        return "present on disk but not in this snapshot; refresh the snapshot"


def _plain(path: Path) -> None:
    confinement.reject_link_chain(path)
    if path.exists() and not path.is_file():
        raise ValueError(f"artifact must be a regular file: {path}")
