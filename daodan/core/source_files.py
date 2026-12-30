"""What enters a snapshot's inventory: the file kinds it records, the files it never
reads, the walk of the perimeter, and the identity of the tree that holds it."""
from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path, PurePath, PurePosixPath, PureWindowsPath
from typing import Iterator
from urllib.parse import urlsplit

from daodan import secrets
from daodan.core.languages import SUPPORTED_EXTENSIONS
from daodan.core.tree_scope import GIT_OPTIONS, Perimeter, git_executable, work_tree
from daodan.formats import register as file_formats


# Hashed but never parsed above this size; recorded with no symbols.
MAX_PARSE_BYTES = 2_000_000
# Not recorded at all above this size: a file this large is not what a claim cites.
MAX_FILE_BYTES = 20_000_000


# Non-source files a phase file legitimately cites. API contracts (protobuf,
# GraphQL, Prisma, XML schemas and WSDL), build files (Gradle, CMake, make,
# .NET project files), infrastructure as code (Terraform, `.tfvars`) and
# application config (`.properties`, `.config`) are inventoried as file-level
# entries: a claim can cite them and a diff notices their edits, with no symbols
# invented for them. Outbound reads and reviews pass through the secret check
# (`secret_mask` / `review_guard`).
DOC_EXTENSIONS = file_formats.DOCUMENTS

# Build manifests without an extension of their own. They declare the modules
# of a project (modules.py reads them), or how it runs (a Dockerfile), so they
# enter the manifest as file-level entries like any other configuration file.
MANIFEST_FILES = file_formats.MANIFESTS
# Makefiles: the ones GNU Make reads, and the other dialects and templates, which the pre-map names as gaps
MAKEFILES = file_formats.MAKEFILES


BUILD_FOLDERS = file_formats.BUILD_FOLDERS  # folders whose files without a suffix are build files: Conan's profiles


def is_build_file(name: str) -> bool:
    """A build file without a suffix the snapshot records by its name."""
    return name in MANIFEST_FILES or bool(MAKEFILES.match(name))

# Presentation files no adapter parses: Pug and Stylus. They carry no symbols,
# but they decide whether a screen renders, scrolls and can be completed, so
# they enter the manifest as file-level entries: a phase file can cite them and
# an incremental run notices when one changes. The set exists because a run
# once held not one `.css` path while a global dark-theme rule was overriding a
# consent modal's positioning and locking users out. Stylesheets and the style
# blocks of markup and components left it for their adapters, which record
# every rule as a symbol.
PRESENTATION_EXTENSIONS = file_formats.PRESENTATION  # `.jade`: Pug's name before 2016

# File-level sources whose explicit module references are read by the stack checker.
STACK_SOURCE_LANGUAGES = file_formats.STACK_SOURCES


def is_stack_file(path: PurePath) -> bool:
    """A file a rule or reader of Stack Analyzer selects by name: one of the release's file names, a last suffix
    or a compound one (`.rs.in`) among its extensions, with their case as the release compares them, or one of its
    file-name expressions. The release tests some expressions on the path from the project's root, which is not known
    here: an expression is tried on the name and on every trailing part of the path, so the answer can be yes for a
    file the rule then does not match, never no for one it does. The names are data written from the release's own
    inventory export (`daodan.formats.scanner`). A reader may need the file without treating its name as evidence."""
    name = path.name
    if name in file_formats.STACK_FILES:
        return True
    # Node's path.extname ignores the first dot only. splitext strips all leading dots, losing e.g. `..m`.
    end = len(name)
    for _ in range(2):  # matchAllFiles also checks the previous suffix, as in .rs.in
        end = name.rfind(".", 1, end)
        if end < 0:
            break
        if name[end:] in file_formats.STACK_EXTENSIONS:
            return True
    parts = path.parts
    trailing = ["/".join(parts[start:]) for start in range(len(parts) - 1, -1, -1)]
    return any(pattern.search(rel) for pattern in file_formats.STACK_PATTERNS for rel in trailing)


def is_document(path: PurePath) -> bool:
    """A file of the register's `documents`: by its suffix, or as the template a build fills (`shop.desktop.in`), whose
    second `.in` is a second pass over the same file (translated, then configured)."""
    suffix, name = path.suffix.lower(), path.name.lower()
    if suffix != ".in":
        return suffix in DOC_EXTENSIONS
    while name.endswith(".in"):
        name = name.removesuffix(".in")
    return f"{PurePath(name).suffix}.in" in DOC_EXTENSIONS


def is_inventory_path(path: PurePath) -> bool:
    """Whether the snapshot records this kind of file, independent of its contents and perimeter. An environment
    file is one by its name (`secrets.is_env_file`: `.env.local` has no extension of a kind): a file of the project as
    any other (the owner's rule of 10 December 2026), and where `compose.env_examples` finds which ones it holds. A file
    a rule of Stack Analyzer names is one too (`is_stack_file`), whatever Daodan's own register says of its kind."""
    suffix = path.suffix.lower()
    return (suffix in SUPPORTED_EXTENSIONS or is_document(path) or suffix in PRESENTATION_EXTENSIONS
            or suffix in STACK_SOURCE_LANGUAGES or is_build_file(path.name)
            or not suffix and path.parent.name in BUILD_FOLDERS or secrets.is_env_file(path.name)
            or is_stack_file(path))


def iter_walked(target: Path, perimeter: Perimeter | None = None) -> Iterator[Path]:
    """Every file the walk of the perimeter allows, whether or not the snapshot records its kind, in a stable order:
    none is left out for its name (the owner's rule of 10 December 2026, `daodan.secrets`)."""
    perimeter = perimeter or Perimeter(target)
    if target.is_file():
        if not target.is_symlink() and perimeter.covers(target):
            yield target
        return
    for directory, filenames in perimeter.walk():
        for name in filenames:
            yield directory / name


def iter_files(target: Path, perimeter: Perimeter | None = None) -> Iterator[Path]:
    """
    Every file in the target the snapshot records, in a stable order.

    Which directories are descended into is the perimeter's rule, in
    tree_scope.py, and not this function's: nothing Git ignores, no directory
    whose name starts with a dot but those the stack tool reads, no dependency or build output. Pass a
    perimeter to read back afterwards what the walk left out.
    """
    for path in iter_walked(target, perimeter):
        if is_inventory_path(path):
            yield path


def read_text(path: Path) -> str:
    """File content with newlines normalized, so a line-ending change is not an edit."""
    data = path.read_bytes()
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")


def hash_text(text: str) -> str:
    """Short content hash. 16 hex characters: readable in a manifest, ample here."""
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def repo_root(target: Path) -> Path:
    """
    The base every manifest path is relative to: the top level of the work
    tree that holds the target, otherwise the target itself. A work tree that
    ignores the target does not hold it.
    """
    base = target.parent if target.is_file() else target
    return work_tree(base) or base


def _git(git: str, at: Path, *args: str, given: bytes | None = None, seconds: int = 10,
         answers: tuple[int, ...] = (0,)) -> bytes | None:
    """The output of Daodan's own `git` (no fsmonitor, no hooks: `GIT_OPTIONS`) in `at`; None when it does not answer
    (exits with a code outside `answers`, or not in `seconds`)."""
    try:
        proc = subprocess.run([git, *GIT_OPTIONS, "-C", str(at), *args], input=given, capture_output=True,
                              timeout=seconds)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode in answers else None


NO_ATTRIBUTES = "no Git work tree holds the project: its .gitattributes are not read"


def git_attributes(root: Path, paths: list[str], names) -> tuple[dict[str, dict[str, str]], str | None]:
    """
    The value of each attribute of `names` that `.gitattributes` gives each of
    `paths` (relative to `root`), as `git check-attr` reads them: it reads the
    attributes and runs nothing (`GIT_OPTIONS` keeps fsmonitor and hooks off).
    `unspecified` is left out. With why Git did not say, when a `.gitattributes`
    is among the paths and no work tree holds the root or Git did not answer.
    """
    git = git_executable()
    top = work_tree(root) if git is not None else None
    declared = any(PurePath(rel).name == ".gitattributes" for rel in paths)
    if top is None:
        return {}, NO_ATTRIBUTES if declared else None
    said = _git(git, root, "check-attr", "--stdin", "-z", *names, given=b"".join(os.fsencode(p) + b"\0" for p in paths))
    if said is None:
        return {}, "git check-attr did not answer" if declared else None
    found: dict[str, dict[str, str]] = {}
    fields = said.split(b"\0")
    for path, name, value in zip(fields[0::3], fields[1::3], fields[2::3]):
        if value != b"unspecified":
            found.setdefault(path.decode("utf-8", errors="surrogateescape"), {})[
                name.decode("utf-8", "replace")] = value.decode("utf-8", "replace")
    return found, None


BINARY_SECONDS = 300  # `git grep` reads every file of the perimeter once
PATHSPECS_PER_CALL = 250 if os.name == "nt" else 2000  # stay well under Windows 32 KB CreateProcessW argv limit


def _pathspecs(root: Path, paths: list[str]) -> list[str]:
    """What `git grep` is asked for to read the files of `paths` and no other: a folder, for its own files only
    (`--max-depth=0`), when each regular file in it is one of `paths`, else each of its files of `paths`. A file the
    walk left out beside them (for example, a file Git ignores) is never opened."""
    asked: dict[str, set[str]] = {}
    for rel in paths:
        asked.setdefault(PurePath(rel).parent.as_posix(), set()).add(rel)
    specs = []
    for folder, files in sorted(asked.items()):
        try:
            with os.scandir(root / folder) as listing:
                whole = all(PurePosixPath(folder, entry.name).as_posix() in files for entry in listing
                            if not entry.is_dir(follow_symlinks=False))
        except OSError:
            whole = False
        specs += [folder] if whole else sorted(files)
    return specs


def git_binary(root: Path, paths: list[str]) -> tuple[set[str], str | None]:
    """
    The files of `paths` (relative to `root`) that Git calls binary, and why
    Git did not say, if it did not. `git grep -I` tells them apart as Git does
    everywhere (a `binary` or `-diff` attribute, else a NUL byte in the first
    8000 bytes): a non-empty file it does not list as text is binary. Linguist's
    own test is Ruby code (`blob_helper.rb`, a MIME table and an encoding
    detector), not data. `--no-index` reads the files where they stand, with or
    without a work tree, and reads no index; `--no-textconv` and `GIT_OPTIONS`
    leave every program of the checkout unrun. Git reads the files of `paths`
    and no other (`_pathspecs`), by their literal names.
    """
    git = git_executable()
    if git is None:
        return set(), "git is not available: binary files are not told apart"
    specs = _pathspecs(root, paths)
    text: set[str] = set()
    for start in range(0, len(specs), PATHSPECS_PER_CALL):
        said = _git(git, root, "--literal-pathspecs", "grep", "--no-index", "--no-exclude-standard", "--no-textconv",
                    "-I", "-l", "-z", "--max-depth=0", "-e", "", "--", *specs[start:start + PATHSPECS_PER_CALL],
                    seconds=BINARY_SECONDS, answers=(0, 1))  # 1: no file of these paths is text
        if said is None:
            return set(), "git grep did not answer: binary files are not told apart"
        text.update(name.decode("utf-8", errors="surrogateescape") for name in said.split(b"\0") if name)
    binary = set()
    for rel in paths:
        try:
            if rel not in text and (root / rel).stat().st_size:
                binary.add(rel)
        except OSError:
            continue
    return binary, None



def git_tracked(root: Path) -> tuple[list[str], str | None]:
    """
    The files Git tracks below `root` (relative to it), and why Git did not
    say, if it did not. `git ls-files` reads the index and opens no file of
    the work tree; `GIT_OPTIONS` leaves every program of the checkout unrun.
    A name that is not UTF-8 is left out.
    """
    git = git_executable()
    if git is None or work_tree(root) is None:
        return [], "no Git work tree holds the project: the files it tracks are not known"
    said = _git(git, root, "ls-files", "-z")
    if said is None:
        return [], "git ls-files did not answer: the files Git tracks are not known"
    names = []
    for raw in said.split(b"\0"):
        try:
            names += [raw.decode("utf-8")] if raw else []
        except UnicodeDecodeError:
            continue
    return names, None

FILTERED = "the checkout declares a Git filter, which Daodan does not run on the host"
UNASKED = "Git did not say which filters the checkout declares"


def repository_name(address: str) -> str | None:
    """
    The path of the repository `address` names at its host (`owner/name`, or
    deeper), without `.git`. Never the host, nor the user or the password an
    address can hold; None for a folder of this machine, whose path is the
    person's, and where a `:` or an `@` is left, which can belong to a host or
    to another address in the path. The forms are those of git-clone(1), "GIT
    URLS": Git gives an address whole and splits none, and `repository.parse`
    takes GitHub's https form alone.
    """
    if "://" in address:
        try:
            parts = urlsplit(address)
        except ValueError:
            return None
        path = parts.path if parts.netloc and parts.scheme != "file" else ""
    else:  # [user@]host:path, where no slash comes before the first colon
        host, _, path = address.partition(":")
        if "/" in host or path.startswith(":") or PureWindowsPath(address).drive:
            return None
    name = path.strip("/").removesuffix(".git")
    return name if name and not {":", "@"} & set(name) else None


def git_info(root: Path) -> dict | None:
    """
    Commit, branch, the repository's name at its origin (`repository_name`) and
    dirtiness, as metadata, of the work tree that holds the root: none for a
    root no work tree holds. Nothing in the diff depends on it.

    `git status` reads the content of a changed file through the filter the
    checkout declares for it (.gitattributes, its configuration's program),
    which would run the project's code on the host: where a tracked file has
    one (`check-attr`, which reads attributes and runs nothing), or Git does
    not say, `dirty` is None and `dirty_unknown` says why. Status asks no
    submodule (each would run its own filters) and writes no index.
    """
    git = git_executable()
    top = work_tree(root) if git is not None else None
    if top is None:
        return None

    def run(*args: str, at: Path = root, given: bytes | None = None) -> bytes | None:
        return _git(git, at, *args, given=given)

    commit = (run("rev-parse", "HEAD") or b"").decode().strip()
    if not commit:
        return None
    info = {"commit": commit[:12], "branch": (run("rev-parse", "--abbrev-ref", "HEAD") or b"").decode().strip() or None}
    # The project's own configuration alone: `remote get-url` also reads old files beside it, which can link to any
    # file of this machine, and rewrites the address as the person's settings say (`insteadOf`).
    declared = (run("config", "--local", "--get-all", "remote.origin.url") or b"").decode("utf-8", "replace").split("\n")[0]
    if name := repository_name(declared.strip()):
        info["repository"] = name
    listed = run("ls-files", "-z", at=top)
    said = run("check-attr", "--stdin", "-z", "filter", at=top, given=listed) if listed is not None else None
    if said is None or any(value not in (b"unspecified", b"unset") for value in said.split(b"\0")[2::3]):
        return {**info, "dirty": None, "dirty_unknown": UNASKED if said is None else FILTERED}
    status = run("--no-optional-locks", "status", "--porcelain", "--ignore-submodules=all")
    return {**info, "dirty": bool(status.strip()) if status is not None else None,
            **({"dirty_unknown": "git status did not answer"} if status is None else {})}


def relative_to_root(path: Path, root: Path) -> str:
    """
    POSIX path relative to the manifest root, or absolute when outside it.

    A path is named by where it stands. Callers pass a root and a target they
    resolved, and paths walked from them: resolving again here named a link by
    what it points to.
    """
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def shown(rel: str) -> str:
    """`rel` as text a store and a report can hold: itself, unless its name is not UTF-8. Such a name reaches Python
    with surrogates, which SQLite does not bind and UTF-8 does not write: each is spelled as its escape."""
    return rel.encode("utf-8", "backslashreplace").decode("utf-8")


def scope_record(perimeter: Perimeter, root: Path) -> dict:
    """
    What a perimeter left out, in the one shape the manifest and the scope
    command share. `git_ignore` is `unavailable` when no work tree holds the
    target or git did not answer: no ignore rule was applied then, and a reader
    must be able to tell.
    """
    return {
        "git_ignore": perimeter.git_ignore,
        "skipped": {
            "dot_directories": [shown(relative_to_root(path, root)) for path in perimeter.dot_directories],
            "dependency_directories": [shown(relative_to_root(path, root)) for path in perimeter.dependency_directories],
            "links": [shown(relative_to_root(path, root)) for path in perimeter.links],
            "git_ignored": perimeter.git_ignored,
        },
    }
