"""The file inventory, the first write of a snapshot (`docs/architecture/steps/01-list-files.md`): every file of the perimeter, once, as read.

One row per file, `{size, mtime, raw_hash, language}`, in walk order, in a SQLite store with no file entries.
`snapshot.write_reading` reads the files it lists, in this order and language. The header counts, by Linguist's name
and type, the files of the perimeter no reader reads (`unread`), from their names alone, and names the files of the
perimeter labelled for statistics (`excluded`, `{path, why}`): vendored or documentation by Linguist's
expressions on the path (`vendor`, `documentation` of `linguist-catalog.json`), or as `.gitattributes` says
(`linguist-vendored`, `linguist-generated`, `linguist-documentation`, read by `git check-attr`). Git's binary verdict
(`source_files.git_binary`) takes priority, but on a file collected by its whole name (`bun.lockb`). A dependency
folder the walk never enters (`node_modules/`, a committed `dist/`) is named by the same expressions and attributes. A
generated file is known only from `.gitattributes`: Linguist's `generated.rb` is code, not data. No file is left out
for its name (the owner's rule of 10 December 2026, `daodan.secrets`); an environment file is recorded by its name.
Where Git cannot read the attributes the project declares, or tell binary files apart, `excluded_unknown` says why.
"""
from __future__ import annotations

import collections
import hashlib
import os
import stat
import tempfile
from pathlib import Path, PurePosixPath

from daodan.core import confinement, python_manifests
from daodan.core.languages import detect_language
from daodan.core.snapshot_store import SnapshotWriter, _plain
from daodan.formats import detection, linguist_name, linguist_type
from daodan.core.source_files import (git_attributes, git_binary, git_info, is_collected_by_name, is_inventory_path,
                                      iter_files, iter_walked, MAX_FILE_BYTES, relative_to_root, repo_root,
                                      scope_record, shown)
from daodan.core.tree_scope import Perimeter

SCHEMA = 1  # the only header schema `SnapshotWriter.finish` accepts
WHY = ("generated", "documentation", "vendored")  # vendored: statistics and origin, never a reason to drop links
ATTRIBUTES = {"vendored": "linguist-vendored", "generated": "linguist-generated",
              "documentation": "linguist-documentation"}
EXPRESSIONS = {"vendored": "vendor", "documentation": "documentation"}  # the catalogue's table of each reason
# Documents and configuration that no parser reads: a phase file, a review or the person can cite them.
CITED_FILES = (
    "*.bat", "*.cabal", "*.cfg", "*.cmake", "*.cmd", "*.config", "*.containerfile", "*.csproj", "*.desktop",
    "*.desktop.in", "*.dockerfile", "*.fsproj", "*.gemspec", "*.gql", "*.gradle", "*.graphql", "*.groovy", "*.hcl",
    "*.ini", "*.json", "*.json5", "*.jsonc", "*.just", "*.md", "*.mk", "*.nix", "*.pbxproj", "*.plist", "*.prisma",
    "*.properties", "*.props", "*.proto", "*.ps1", "*.rst", "*.service", "*.sh", "*.sln", "*.slnx", "*.targets",
    "*.tf", "*.tfvars", "*.toml", "*.txt", "*.vbproj", "*.vcproj", "*.vcxproj", "*.wsdl", "*.xml", "*.xsd", "*.xsl",
    "*.xslt", "*.yaml", "*.yml",
    r"/\.desktop(?:\.in)+$/i",  # a template filled twice, translated and then configured: `shop.desktop.in.in`
)
PROJECT_FILES = {None: CITED_FILES}


def _holds(why: str, rel: str, value: str | None) -> bool:
    """Whether `rel` is `why`: as `.gitattributes` says when it sets or unsets the attribute, else by Linguist's
    expressions (`detection.linguist_expressions`; a generated file has none)."""
    if value in ("set", "true"):
        return True
    if value in ("unset", "false"):
        return False
    if why not in EXPRESSIONS or not detection.linguist_expressions()[EXPRESSIONS[why]].search(rel):
        return False
    if why == "documentation":
        # Linguist groups documentation projects, examples and prose together. A Python dependency
        # manifest directly in the documentation root describes its build. Keep examples below it out.
        path = PurePosixPath(rel)
        if (str(path.parent).casefold() in {"doc", "docs", "documentation"}
                and (path.name in {"pyproject.toml", "uv.lock", "poetry.lock", "pdm.lock", "pylock.toml"}
                     or path.match("pylock.*.toml") or python_manifests.is_requirements(rel))):
            return False
    return True


def grouped(reasons: dict[str, str | None]) -> list[dict]:
    """`[{path, why}]` of the files with a reason: a folder whose every file has one reason is one entry, `folder/`;
    the files of a mixed folder stay apart. So does a generated lockfile, which is still evidence (`_left_out`)."""
    from daodan.core.stack_recognition import _is_lockfile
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
        for depth in () if why == "generated" and _is_lockfile(path) else range(1, len(parts)):
            if under["/".join(parts[:depth])] == {why}:
                entry = "/".join(parts[:depth]) + "/"
                break
        excluded[entry] = why
    return [{"path": path, "why": why} for path, why in excluded.items()]


def excluded(root: Path, paths: list[str], folders: list[str] = ()) -> tuple[list[dict], str | None]:
    """The files of `paths` and the folders of `folders` the walk did not enter (relative to `root`) that are not the
    project's own code, grouped by folder, and why the attributes the project declares were not read, or binary files
    not told apart, if they were not."""
    said, unknown = git_attributes(root, [*paths, *folders, *(f"{rel}/probe" for rel in folders)], ATTRIBUTES.values())
    binary, untold = git_binary(root, paths)

    def reason(rel: str, key: str, fallback: str | None = None) -> str | None:
        attrs = said.get(rel) or {}
        probe = (said.get(fallback) or {}) if fallback is not None else {}
        return next((why for why in WHY if _holds(why, key, attrs.get(ATTRIBUTES[why], probe.get(ATTRIBUTES[why])))), None)

    reasons = {rel: "binary" if rel in binary and not is_collected_by_name(PurePosixPath(rel)) else reason(rel, rel)
               for rel in paths}
    reasons.update({f"{rel}/": reason(rel, f"{rel}/", f"{rel}/probe") for rel in folders})  # Linguist's expressions end a folder in `/`
    return grouped(reasons), "; ".join(filter(None, (unknown, untold))) or None


def _text(data: bytes) -> str:
    """The text a parser reads: decoded, its line ends `\\n`."""
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")


def inventory_language(rel: str, path: Path, content: str = "") -> str | None:
    """The snapshot language of `rel`: None inside `.teamcity/` (CI settings DSL, Linguist's `(^|/)\\.teamcity/`)."""
    return None if ".teamcity" in PurePosixPath(rel).parts[:-1] else detect_language(path, content)


def _read_source(root: Path, path: Path, supplied: dict, metrics: dict):
    """The stat, bytes and supplied parse of one walked file; None for a file above the size limit. Only a regular
    file is read: a FIFO never answers its reader, so anything else is an `OSError`, like a file that cannot be read."""
    content, parsed = supplied.get(path, (None, None))
    read = confinement.read_source(root, path, MAX_FILE_BYTES, data=content.encode("utf-8") if content is not None else None)
    if read is None:
        return None
    st, data = read
    if content is None:
        metrics["files_read"] += 1
        metrics["source_bytes_read"] += len(data)
    return st, data, parsed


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


def inventoried_paths(target: Path, root: Path, gaps=(), perimeter: Perimeter | None = None) -> dict[str, Path]:
    """The files of the perimeter of `target` that `write` records, by their path relative to `root`, in walk order:
    the one rule of every reader that holds an inventory against the tree (`snapshot.compare_files`, the lexical index,
    scope selection, the semantic map, the scope confirmation). `iter_files` walks them, less what `write` leaves out as
    a gap: a file over the size limit, one that is not regular, one whose name is not UTF-8, and a `file_unreadable` of
    `gaps` (the inventory's header) for as long as it still cannot be read. Only that last one is opened."""
    unread = {gap.get("path") for gap in gaps or () if gap.get("kind") == "file_unreadable"}
    found: dict[str, Path] = {}
    for path in iter_files(target, perimeter):
        try:
            status = path.lstat()
        except OSError:
            continue
        if status.st_size > MAX_FILE_BYTES or not stat.S_ISREG(status.st_mode):
            continue
        rel = relative_to_root(path, root)
        if shown(rel) != rel:
            continue
        if rel in unread:
            try:
                if confinement.read_source(root, path, MAX_FILE_BYTES) is None:
                    continue
            except (OSError, ValueError):
                continue
        found[rel] = path
    return found


def _readable_regular(path: Path) -> bool:
    """Whether `path` is a regular readable file, checked without opening FIFOs or special files."""
    try:
        st = path.lstat()
    except OSError:
        return False
    return stat.S_ISREG(st.st_mode) and os.access(path, os.R_OK)


def write(target: Path, out: Path, *, parse_results: dict | None = None, progress=None, capture=None) -> dict:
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
            gaps: list[dict] = []
            for path in iter_walked(target, perimeter):
                rel = relative_to_root(path, root)
                named = shown(rel) == rel
                if not is_inventory_path(path):
                    if named and _readable_regular(path):
                        walked.append(rel)
                    _count(counts, path)  # nothing of it is read
                    continue
                if not named:
                    gaps.append({"kind": "file_name_not_utf8", "path": shown(rel),
                                 "detail": f"{shown(rel)} is not named in UTF-8 and was not inventoried"})
                    continue
                try:
                    read = _read_source(root, path, supplied, metrics)
                except (OSError, ValueError) as error:
                    gaps.append({"kind": "file_unreadable", "path": rel,
                                 "detail": f"{rel} could not be read: {error}"})
                    continue
                if read is None:
                    gaps.append({"kind": "file_too_large", "path": rel, "limit_bytes": MAX_FILE_BYTES,
                                 "detail": f"{rel} exceeds {MAX_FILE_BYTES} bytes and was not inventoried"})
                    continue
                walked.append(rel)
                st, data, _parsed = read
                del read
                count += 1
                if progress is not None:
                    progress("reading", count)
                content = _text(data) if path.suffix.lower() in detection.RULES else ""
                writer.put_inventory(rel, {
                    "size": len(data), "mtime": round(st.st_mtime, 3),
                    "raw_hash": hashlib.sha256(data).hexdigest(), "language": (
                        language := inventory_language(rel, path, content))})
                if capture is not None:
                    capture(rel, st, data, _parsed)
                if language is None:
                    _count(counts, path)
                del data
            for path in perimeter.unlisted_directories:
                rel = shown(relative_to_root(path, root))
                gaps.append({"kind": "directory_unreadable", "path": rel,
                             "detail": f"{rel} could not be listed: its files were not inventoried"})
            left_out, unknown = excluded(root, walked, [relative_to_root(path, root)
                                                        for path in perimeter.dependency_directories
                                                        if target.is_dir()])
            header = {"schema": SCHEMA, "target": relative_to_root(target, root) or ".", "root": root.as_posix(),
                      "scope": scope_record(perimeter, root), "git": git_info(root), "metrics": metrics,
                      "unread": _unread(counts),
                      "excluded": [{**entry, "path": shown(entry["path"])} for entry in left_out],
                      **({"gaps": gaps} if gaps else {}),
                      **({"excluded_unknown": unknown} if unknown else {}), "reading": "not-started"}
            writer.finish(header)
        os.replace(temporary, out)
        return header
    finally:
        temporary.unlink(missing_ok=True)
        Path(str(temporary) + "-journal").unlink(missing_ok=True)
