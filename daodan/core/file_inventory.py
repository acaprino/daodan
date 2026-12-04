"""The file inventory, the first write of a snapshot (spec 8.6): every file of the perimeter, once, as read.

One row per file, `{size, mtime, raw_hash, language}`, in walk order, in a SQLite store with no file entries.
`snapshot.write_reading` reads the files it lists, in this order and language. The header counts, by Linguist's name
and type, the files of the perimeter no reader reads (`unread`), from their names alone, and names the files of the
perimeter that are not the project's own code (`excluded`, `{path, why}`): vendored or documentation by Linguist's
expressions on the path (`vendor`, `documentation` of `linguist-catalog.json`), or as `.gitattributes` says
(`linguist-vendored`, `linguist-generated`, `linguist-documentation`, read by `git check-attr`); else binary, as Git
tells it (`source_files.git_binary`). A dependency folder the walk never enters (`vendor/`, `node_modules/`, a
committed `dist/`) is named by the same expressions and attributes. A generated file is known only from
`.gitattributes`: Linguist's `generated.rb` is code, not data. A file whose name `file-formats.json` forbids is
`forbidden`, named by its path alone: nothing opens it (`source_files.iter_walked`, `source_files.git_binary`). Where
Git cannot read the attributes the project declares, or tell binary files apart, `excluded_unknown` says why.
"""
from __future__ import annotations

import collections
import functools
import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path

from daodan.core.languages import detect_language
from daodan.core.snapshot_store import SnapshotWriter, _plain
from daodan.formats import catalog as format_catalog, linguist_name, linguist_type
from daodan.core.source_files import (git_attributes, git_binary, git_info, is_inventory_path, iter_walked, MAX_FILE_BYTES,
                          relative_to_root, repo_root, scope_record)
from daodan.core.tree_scope import READ_DOT_DIRECTORIES, Perimeter

SCHEMA = 1  # the only header schema `SnapshotWriter.finish` accepts
WHY = ("vendored", "generated", "documentation")  # the first that holds is the file's reason
ATTRIBUTES = {"vendored": "linguist-vendored", "generated": "linguist-generated",
              "documentation": "linguist-documentation"}
EXPRESSIONS = {"vendored": "vendor", "documentation": "documentation"}  # the catalogue's table of each reason


@functools.cache
def _expressions() -> dict[str, re.Pattern]:
    """Linguist's expressions of each reason, joined as Linguist joins them (`Regexp.union`). A path is text with no
    grammar, so an expression is allowed on it (`AGENTS.md`); `format_catalog.check` proves each compiles with `re`.
    An expression that holds for a dot directory the perimeter enters (`READ_DOT_DIRECTORIES`) is left out: Linguist's
    `(^|/)\\.github/` keeps CI configuration out of its language statistics, and that configuration is the project's own,
    the stack tool's evidence (`.gitattributes` still decides)."""
    catalogue = json.loads(format_catalog.PATH.read_text(encoding="utf-8"))
    return {why: re.compile("|".join(expression for expression in catalogue[table]
                                     if not any(re.search(expression, name + "/") for name in READ_DOT_DIRECTORIES)))
            for why, table in EXPRESSIONS.items()}


def _holds(why: str, rel: str, value: str | None) -> bool:
    """Whether `rel` is `why`: as `.gitattributes` says when it sets or unsets the attribute, else by Linguist's
    expressions (a generated file has none)."""
    if value in ("set", "true"):
        return True
    if value in ("unset", "false"):
        return False
    return why in EXPRESSIONS and _expressions()[why].search(rel) is not None


def grouped(reasons: dict[str, str | None]) -> list[dict]:
    """`[{path, why}]` of the files with a reason: a folder whose every file has one reason is one entry, `folder/`;
    the files of a mixed folder stay apart."""
    under: dict[str, set] = collections.defaultdict(set)
    for path, why in reasons.items():
        parts = path.split("/")
        for depth in range(1, len(parts)):
            under["/".join(parts[:depth])].add(why)
    excluded = {}
    for path, why in sorted(reasons.items()):
        if why is None:
            continue
        parts, entry = path.split("/"), path
        for depth in range(1, len(parts)):
            if under["/".join(parts[:depth])] == {why}:
                entry = "/".join(parts[:depth]) + "/"
                break
        excluded[entry] = why
    return [{"path": path, "why": why} for path, why in excluded.items()]


def excluded(root: Path, paths: list[str], folders: list[str] = (),
             forbidden: list[str] = ()) -> tuple[list[dict], str | None]:
    """The files of `paths` and the folders of `folders` the walk did not enter (relative to `root`) that are not the
    project's own code, and the files of `forbidden` (the names the walk forbids, by their paths alone), grouped by
    folder, and why the attributes the project declares were not read, or binary files not told apart, if they were
    not."""
    said, unknown = git_attributes(root, [*paths, *folders], ATTRIBUTES.values())
    binary, untold = git_binary(root, paths)

    def reason(rel: str, key: str) -> str | None:
        return next((why for why in WHY if _holds(why, key, said.get(rel, {}).get(ATTRIBUTES[why]))), None)

    reasons = {rel: reason(rel, rel) or ("binary" if rel in binary else None) for rel in paths}
    reasons.update({f"{rel}/": reason(rel, f"{rel}/") for rel in folders})  # Linguist's expressions end a folder in `/`
    reasons.update(dict.fromkeys(forbidden, "forbidden"))
    return grouped(reasons), "; ".join(filter(None, (unknown, untold))) or None


def _text(data: bytes) -> str:
    """The text a parser reads: decoded, its line ends `\\n`."""
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")


def _read_source(path: Path, supplied: dict, metrics: dict):
    """The stat, bytes and supplied parse of one walked file; None for a file above the size limit. Only a regular
    file is read: a FIFO never answers its reader, so anything else is an `OSError`, like a file that cannot be read."""
    st = path.stat()
    if not stat.S_ISREG(st.st_mode):
        raise OSError("not a regular file")
    observed = supplied.get(path.resolve())
    if observed is None and st.st_size > MAX_FILE_BYTES:
        return None
    if observed is not None:
        content, parsed = observed
        data = content.encode("utf-8")
    else:
        data = path.read_bytes()
        parsed = None
        metrics["files_read"] += 1
        metrics["source_bytes_read"] += len(data)
    if len(data) > MAX_FILE_BYTES:
        return None
    return st, data, parsed


def _shown(rel: str) -> str:
    """`rel` as text a store and a report can hold: itself, unless its name is not UTF-8. Such a name reaches Python
    with surrogates, which SQLite does not bind and UTF-8 does not write: each is spelled as its escape."""
    return rel.encode("utf-8", "backslashreplace").decode("utf-8")


def _temporary_beside(out: Path) -> Path:
    """A fresh, absent path beside `out` to write into before replacing it."""
    out.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=f".{out.name}.", dir=out.parent)
    os.close(descriptor)
    temporary = Path(name)
    temporary.unlink()
    return temporary


def _unread(counts: dict[str, list]) -> dict:
    """`{name: {"type", "files"}}` of the files counted by `_count`: a suffix several languages list stays under the
    suffix with its `candidates`, of their type if they share one (`.md` is Markdown, prose, and GCC Machine
    Description, programming: no type, so no gap); a name Linguist does not give is `Unknown`."""
    found = {}
    for key, (names, files) in sorted(counts.items()):
        types = {linguist_type(name) for name in names}
        kind = types.pop() if len(types) == 1 else "Unknown"  # candidates of two types: no type is guessed
        found[key] = {"type": kind, "files": files, **({"candidates": names} if len(names) > 1 else {})}
    return found


def _count(counts: dict[str, list], path: Path) -> None:
    """Count one file by the name Linguist gives it: its own name, the suffix when several, `Unknown` when none."""
    names = linguist_name(path)
    key = names[0] if len(names) == 1 else path.suffix.lower() or path.name if names else "Unknown"
    counts.setdefault(key, [names, 0])[1] += 1


def write(target: Path, out: Path, *, parse_results: dict | None = None, progress=None) -> dict:
    """Walk the perimeter of `target` once and publish its inventory at `out`; returns the header."""
    target = Path(target).resolve()
    out = Path(out)
    _plain(out)
    if not (target.is_dir() or target.is_file()):
        raise ValueError(f"snapshot target does not exist: {target}")
    root = repo_root(target).resolve()
    perimeter = Perimeter(target)
    supplied = {Path(path).resolve(): value for path, value in (parse_results or {}).items()}
    metrics = {"files_read": 0, "source_bytes_read": 0}
    temporary = _temporary_beside(out)
    try:
        with SnapshotWriter(temporary, "sqlite") as writer:
            count = 0
            counts: dict[str, list] = {}
            walked: list[str] = []
            forbidden: list[Path] = []
            gaps: list[dict] = []
            for path in iter_walked(target, perimeter, forbidden):
                rel = relative_to_root(path, root)
                named = _shown(rel) == rel
                if named:
                    walked.append(rel)
                if not is_inventory_path(path):
                    _count(counts, path)  # nothing of it is read
                    continue
                if not named:
                    gaps.append({"kind": "file_name_not_utf8", "path": _shown(rel),
                                 "detail": f"{_shown(rel)} is not named in UTF-8 and was not inventoried"})
                    continue
                try:
                    read = _read_source(path, supplied, metrics)
                except OSError as error:
                    gaps.append({"kind": "file_unreadable", "path": rel,
                                 "detail": f"{rel} could not be read: {error}"})
                    continue
                if read is None:
                    gaps.append({"kind": "file_too_large", "path": rel, "limit_bytes": MAX_FILE_BYTES,
                                 "detail": f"{rel} exceeds {MAX_FILE_BYTES} bytes and was not inventoried"})
                    continue
                st, data, _parsed = read
                del read
                count += 1
                if progress is not None:
                    progress("reading", count)
                writer.put_inventory(rel, {
                    "size": len(data), "mtime": round(st.st_mtime, 3),
                    "raw_hash": hashlib.sha256(data).hexdigest(), "language": (
                        language := detect_language(path, _text(data)))})
                if language is None:
                    _count(counts, path)
                del data
            for path in perimeter.unlisted_directories:
                rel = _shown(relative_to_root(path, root))
                gaps.append({"kind": "directory_unreadable", "path": rel,
                             "detail": f"{rel} could not be listed: its files were not inventoried"})
            left_out, unknown = excluded(root, walked, [relative_to_root(path, root)
                                                        for path in perimeter.dependency_directories
                                                        if target.is_dir()],
                                         [relative_to_root(path, root) for path in forbidden])
            header = {"schema": SCHEMA, "target": relative_to_root(target, root) or ".", "root": root.as_posix(),
                      "scope": scope_record(perimeter, root), "git": git_info(root), "metrics": metrics,
                      "unread": _unread(counts),
                      "excluded": [{**entry, "path": _shown(entry["path"])} for entry in left_out],
                      **({"gaps": gaps} if gaps else {}),
                      **({"excluded_unknown": unknown} if unknown else {}), "reading": "not-started"}
            writer.finish(header)
        os.replace(temporary, out)
        return header
    finally:
        temporary.unlink(missing_ok=True)
        Path(str(temporary) + "-journal").unlink(missing_ok=True)
