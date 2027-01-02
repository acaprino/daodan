#!/usr/bin/env python3
"""
The perimeter of a Codebase Map: what no script descends into.

One rule, owned here, for every script that walks a tree:

- what Git ignores, when the target is inside a work tree that does not
  ignore it and git answers;
- every directory whose name starts with a dot, but those the register of
  step 1 has a criterion for (`daodan.formats.register.READ_DOT_DIRECTORIES`).
  Of one it has none for, only pip's requirements files are read, directly in
  it or in its `requirements/`, and only those Git tracks: pip fixes neither
  their name nor their place, a command gives the path, so no criterion can
  name the folder. tqdm keeps those of its build and tests in `.meta/`;
- dependency and build directories, by name, but those Git tracks a file in and
  Linguist does not call vendored: pypa/build keeps its own code in `src/build/`,
  a Go project its packaging in `build/package/`, and the name is no reason to
  drop what the project commits. A bundled `vendor/` tree is walked even
  without Git. Its files can identify dependencies and contribute to the graph.
- every link, to a file or to a directory, whether or not its target exists.

All four apply below the target. The target itself is analyzed as given, so
naming a dot directory is how its content gets a Codebase Map of its own. A dot file
beside analyzed source is not a directory, and stays. A target that its work
tree ignores, itself or through a directory above it, is not that work tree's:
it is analyzed whole, as its own root.

The rule exists because tools write beside the code they work on. A lifecycle
campaign left its run records under `.daodan/` and its review under
`.team-review/`; the next snapshot counted them as project files, and an
incremental update of an untouched project asked for a full analysis.

A link is a name for a place that is not there. Git records it as a link,
never as what it points to. Read through, a link to a file of the project gave
one path twice, and a link out of the project put a file from outside in the
snapshot: a repository that tracks two tests as links into its documentation
could not have its snapshot written.

A script may read less than the perimeter. None reads more: a usage found in a
file the snapshot never recorded is a citation no phase file can carry.

Standard library only, the register of the files step 1 collects (`daodan.formats.register`), Linguist's expressions
of vendored paths (`daodan.formats.detection.linguist_expressions`) and what a requirements file is (`python_manifests`).
"""

from __future__ import annotations

import os
import re
import secrets
import stat
import subprocess
from pathlib import Path
from typing import Iterator

from daodan.formats import detection, register as file_formats

__all__ = ["DEPENDENCY_DIRS", "GIT_OPTIONS", "Perimeter", "READ_DOT_DIRECTORIES", "git_executable", "run_git",
           "work_tree", "workspace_glob"]

# First on every command line of Git on the host (`run_git`): a work tree's own configuration, and what it includes, can
# name programs Git runs, and the analyzed project's code runs only in Daodan's container: core.fsmonitor wherever Git
# reads the index (check-ignore, ls-files, status), and the hooks of core.hooksPath (post-index-change where a
# command writes the index). A setting given here wins over every configuration file, and Git passes it on to the
# commands it starts, a submodule's among them. Before Git 2.36 core.fsmonitor is the name of a program and nothing else,
# `false` too: an empty one is none in every release. A filter is a program the checkout names too: `source_files.git_info`
# asks Git which ones it declares before any command that reads a file's content, and Git answers `unspecified` and `unset`
# both where there is none and for one of that name, which has no program here. `git fetch` asks for the bundle of
# fetch.bundleURI, with the configuration's credential helper, before it checks a transport: an empty address is none.
# A repository that a project keeps among its files, configuration included, arrives with a clone: from Git 2.38 on none
# is taken for the project's (safe.bareRepository).
GIT_OPTIONS = ("-c", "core.fsmonitor=", "-c", "core.hooksPath=/dev/null", "-c", "fetch.bundleURI=",
               "-c", "safe.bareRepository=explicit",
               "-c", "filter.unspecified.clean=", "-c", "filter.unspecified.process=",
               "-c", "filter.unset.clean=", "-c", "filter.unset.process=")
# The `git fetch` that Git starts by itself for a missing object reads its settings before anything else, and ends there
# at a number it refuses (`git_fetch_config` of builtin/fetch.c, from 2.29 on, where that fetch became a process).
NO_FETCH = ("-c", "fetch.parallel=-1")


def run_git(git: str, *arguments: str, transports: tuple[str, ...] = (), environment: dict[str, str] | None = None,
            **options) -> subprocess.CompletedProcess:
    """
    Git on the host, started here and nowhere else, its output captured. What `GIT_OPTIONS` cannot close is in the
    environment, which goes before every configuration:

    - a partial clone fetches an object its store does not hold for any command that needs it, and the configuration
      names what that fetch starts (core.sshCommand, an upload-pack, an `ext::` address). GIT_NO_LAZY_FETCH fetches
      nothing, in Git 2.45 and in the security releases 2.39.4 to 2.44.1. In an older Git that fetch ends at its first
      step, for a question, which names no `transports` (`NO_FETCH`). Before Git 2.29 there was no such step, and
      GIT_ALLOW_PROTOCOL refuses the transport before its program starts. It holds a name that no configuration can know:
      an empty list allows the transport without a name (`::x`), a fixed name the one it says, and an alias
      `remote-<name>` of the configuration answers for either with a program;
    - since Git 2.54 the configuration can define a hook itself (`hook.<name>.command`), which core.hooksPath does not
      reach: with GIT_OPTIONAL_LOCKS off no question writes the index, whose hook it would be.
    """
    return subprocess.run([git, *GIT_OPTIONS, *(() if transports else NO_FETCH), *arguments], capture_output=True, env={
        **os.environ, **(environment or {}), "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
        "GIT_ALLOW_PROTOCOL": ":".join(transports) or secrets.token_hex(16)}, **options)


def workspace_glob(pattern: str) -> re.Pattern:
    """Match a workspace path; **/ includes zero directories. Python 3.12 lacks glob.translate."""
    tokens = {"**/": "(?:[^/]+/)*", "**": ".*", "*": "[^/]*", "?": "[^/]"}
    return re.compile("".join(tokens.get(part, re.escape(part)) for part in re.split(r"(\*\*/|\*\*|\*|\?)", pattern)))


def git_executable() -> str | None:
    return program("git")


def program(name: str, *, path: str | None = None) -> str | None:
    """
    The absolute path of `name` from absolute PATH entries only. Windows process
    creation and `shutil.which` search the working directory before PATH, and a
    server's working directory is the analyzed project, so a bare `git`, `docker`
    or `uv` could run the project's own.
    """
    names = [name + suffix for suffix in (".exe", ".cmd", ".bat")] if os.name == "nt" and "." not in name else [name]
    search = os.environ.get("PATH", "") if path is None else path
    for entry in search.split(os.pathsep):
        entry = entry.strip('"')
        if not entry or not os.path.isabs(entry):
            continue
        for candidate_name in names:
            candidate = os.path.join(entry, candidate_name)
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                return candidate
    return None

# Dependency and build output. Git usually ignores these too. They are named
# here because a project with no repository has no ignore rule to consult, and
# because a build left untracked where no rule ignores it is not the project's.
DEPENDENCY_DIRS = frozenset({"__pycache__", "build", "dist", "node_modules", "target", "vendor", "venv"})
# Keep the full set for dependency attribution (for example imported CSS).
# Bundled sources are inventory inputs even when Linguist marks them vendored.
_PRUNABLE_DIRS = DEPENDENCY_DIRS - {"vendor"}
# The dot directories that are the project's own configuration: a CI workflow once never reached the stack, and with it
# 31 of 88 technologies of the corpus.
READ_DOT_DIRECTORIES = file_formats.READ_DOT_DIRECTORIES

# Dot directories a reader does not need named back: the repository's own
# store, and the Codebase Map's own output.
_UNREPORTED = frozenset({".git", ".daodan"})

GIT_TIMEOUT_SECONDS = 30

# A Windows junction: a directory link that `lstat` does not report as a
# symbolic link (IO_REPARSE_TAG_MOUNT_POINT).
_JUNCTION = 0xA0000003


def _is_link(path: Path) -> bool:
    """True for a symbolic link or a junction, whether or not its target exists."""
    try:
        status = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISLNK(status.st_mode) or getattr(status, "st_reparse_tag", 0) == _JUNCTION


def _key(relative: str) -> str:
    """One spelling per path: Git prints forward slashes, Windows does not."""
    return os.path.normcase(relative.replace("\\", "/").rstrip("/"))


def _dot_folder(folder: str) -> str | None:
    """The outermost dot folder on the way to `folder`, itself included, that the register has no criterion for."""
    parts = folder.split("/")
    return next(("/".join(parts[:depth]) for depth, part in enumerate(parts, 1)
                 if part.startswith(".") and part != "." and part not in READ_DOT_DIRECTORIES), None)


def _held(git: str, base: Path) -> bool:
    """
    True when the base is inside a work tree that does not ignore it.
    `check-ignore` matches the directory and every directory above it up to
    the top level: it exits 0 when a rule applies, 1 when none does, and 128
    outside every work tree.
    """
    try:
        proc = run_git(git, "-C", str(base), "check-ignore", "-q", ".", timeout=GIT_TIMEOUT_SECONDS)
    except (OSError, subprocess.SubprocessError):
        return False
    return proc.returncode == 1


def work_tree(base: Path) -> Path | None:
    """
    The top level of the work tree that holds a directory, or None: outside
    every work tree, when git does not answer, and when the work tree ignores
    the directory. A repository that ignores a directory neither tracks nor
    describes it: a project placed under a tool's ignored run directory once
    took that tool's paths, commit and dirty flag.
    """
    git = git_executable()
    if git is None or not _held(git, base):
        return None
    try:
        proc = run_git(git, "-C", str(base), "rev-parse", "--show-toplevel", text=True, timeout=GIT_TIMEOUT_SECONDS)
    except (OSError, subprocess.SubprocessError):
        return None
    top = proc.stdout.strip()
    return Path(top) if proc.returncode == 0 and top else None


class Perimeter:
    """
    The part of one target a script may read.

    `walk` yields it; `covers` answers for a path found some other way, by a
    glob or by a search tool. `dot_directories`, `dependency_directories`,
    `links`, `git_ignored` and `unlisted_directories` say what a walk left out, so that a run can declare it: an exclusion nobody
    reported is how a stylesheet once went missing from every inventory.
    """

    def __init__(self, target: Path) -> None:
        target = Path(target)
        # Walked as given, so a caller can still relate a yielded path to the
        # target it passed. Compared resolved, so a path that reached us
        # through a link or another spelling is still recognized.
        self.base = target if target.is_dir() else target.parent
        self._given_base = Path(os.path.abspath(self.base))
        self._resolved_base = self.base.resolve()
        # What Git said instead, where it holds the base and cannot say what it ignores: in a partial clone the ignore
        # file of a folder outside a sparse checkout can be an object its store lacks, and Git fetches none here.
        self.unanswered = ""
        self._ignored_files, self._ignored_dirs, self.git_ignore = self._ask_git()
        self._dot: set[Path] = set()
        self._dependency: set[Path] = set()
        self._links: set[Path] = set()
        self._ignored_seen: set[Path] = set()
        self._unlisted: set[Path] = set()
        self._listed: list[bytes] | None = None
        self._tracked_dirs: frozenset[str] | None = None
        self._dot_requirements: frozenset[str] | None = None
        self._prefix: str | None = None  # the base's path from the work tree's top, asked once

    def _ask_git(self) -> tuple[frozenset[str], frozenset[str], str]:
        """
        The untracked paths Git ignores below the base, files and directories
        apart, and whether Git answered at all.

        Git is asked, never imitated: nested ignore files, negations and the
        user's own excludes are its to resolve. A tracked file is never in the
        answer, whatever pattern it matches, because Git does not ignore what
        it tracks. A work tree that ignores the base applies no rule below it.
        """
        git = git_executable()
        if git is None or not _held(git, self.base):
            return frozenset(), frozenset(), "unavailable"
        try:
            proc = run_git(git, "-C", str(self.base), "ls-files", "-z", "--others", "--ignored", "--exclude-standard",
                           "--directory", timeout=GIT_TIMEOUT_SECONDS)
        except (OSError, subprocess.SubprocessError):
            return frozenset(), frozenset(), "unavailable"
        if proc.returncode != 0:
            self.unanswered = proc.stderr.decode("utf-8", "replace").strip()[-300:] or f"exit {proc.returncode}"
            return frozenset(), frozenset(), "unavailable"
        files: set[str] = set()
        dirs: set[str] = set()
        for raw in proc.stdout.split(b"\0"):
            entry = raw.decode("utf-8", errors="surrogateescape")
            if not entry:
                continue
            (dirs if entry.endswith("/") else files).add(_key(entry))
        return frozenset(files), frozenset(dirs), "applied"

    def _skips_directory(self, path: Path, relative: str, record: bool) -> bool:
        name = path.name
        dot = _dot_folder(relative)
        if dot is not None:
            if record and dot == relative and name not in _UNREPORTED:
                self._dot.add(path)
            return name in _UNREPORTED or _key(relative) not in self._requirements()
        if name in _PRUNABLE_DIRS and not self._committed(relative):
            if record and _key(relative) not in self._ignored_dirs:
                self._dependency.add(path)
            return True
        if _key(relative) in self._ignored_dirs:
            if record:
                self._ignored_seen.add(path)
            return True
        return False

    def _committed(self, relative: str) -> bool:
        """Whether a dependency or build directory by name is the project's own: Git answered, tracks a file in it,
        and Linguist does not call it vendored (`_vendored`). Without Git nothing says so, and the name prunes it."""
        if self.git_ignore != "applied" or _key(relative) in self._ignored_dirs:
            return False
        return _key(relative) in self._tracked() and not self._vendored(relative)

    def _git(self, *argv: str) -> bytes | None:
        """What Git prints for a read-only question asked at the base, or None when it does not answer."""
        git = git_executable()
        try:
            proc = run_git(git, "-C", str(self.base), *argv, timeout=GIT_TIMEOUT_SECONDS) if git else None
        except (OSError, subprocess.SubprocessError):
            return None
        return proc.stdout if proc is not None and proc.returncode == 0 else None

    def _index(self) -> list[bytes]:
        """The paths Git tracks below the base, asked once and only when a walk meets a directory they decide on.
        Empty when Git does not answer: the name prunes then."""
        if self._listed is None:
            self._listed = (self._git("ls-files", "-z") or b"").split(b"\0") if self.git_ignore == "applied" else []
        return self._listed

    def _requirements(self) -> frozenset[str]:
        """pip's requirements files that Git tracks in a dot folder the register has no criterion for, directly or in
        its `requirements/`, and the folders that lead to them."""
        if self._dot_requirements is None:
            from daodan.core.python_manifests import is_requirements, requirements_home
            found: set[str] = set()
            for raw in self._index():
                if b"/." not in b"/" + raw:
                    continue
                relative = raw.decode("utf-8", errors="surrogateescape")
                if is_requirements(relative) and _dot_folder(home := requirements_home(relative)) == home:
                    found.update(map(_key, (relative, relative.rpartition("/")[0], home)))
            self._dot_requirements = frozenset(found)
        return self._dot_requirements

    def _tracked(self) -> frozenset[str]:
        """The directories below the base that hold a file Git tracks."""
        if self._tracked_dirs is None:
            dirs: set[str] = set()
            for raw in self._index():
                parts = raw.decode("utf-8", errors="surrogateescape").split("/")[:-1]
                dirs.update(_key("/".join(parts[:depth])) for depth in range(1, len(parts) + 1))
            self._tracked_dirs = frozenset(dirs)
        return self._tracked_dirs

    def _vendored(self, relative: str) -> bool:
        """Whether Linguist calls a directory vendored, as the inventory reads a file (`file_inventory._holds`): the
        project's `.gitattributes` when it sets or unsets `linguist-vendored` on the folder or on what it holds
        (`git check-attr`), else Linguist's expressions over the path from the work tree's top, as Linguist reads it."""
        said = (self._git("check-attr", "-z", "linguist-vendored", "--", relative, relative + "/probe") or b"")
        value = next((v for v in said.split(b"\0")[2::3] if v != b"unspecified"), None)
        if value in (b"set", b"true"):
            return True
        if value in (b"unset", b"false"):
            return False
        if self._prefix is None:
            self._prefix = (self._git("rev-parse", "--show-prefix") or b"").decode("utf-8", "surrogateescape").strip()
        return detection.linguist_expressions()["vendor"].search(self._prefix + relative + "/") is not None

    def _ignores_file(self, path: Path, relative: str, record: bool) -> bool:
        if _dot_folder(relative.rpartition("/")[0]) is not None:
            return _key(relative) not in self._requirements()
        if _key(relative) not in self._ignored_files:
            return False
        if record:
            self._ignored_seen.add(path)
        return True

    def _leaves_link(self, path: Path) -> bool:
        """Asked last: a link another rule skips is reported by that rule."""
        if not _is_link(path):
            return False
        self._links.add(path)
        return True

    def _crosses_link(self, given: Path) -> bool:
        """True when a path below the base, as given, is a link or lies under one."""
        for base in (self._given_base, self._resolved_base):
            try:
                parts = given.relative_to(base).parts
            except ValueError:
                continue
            return any(_is_link(base.joinpath(*parts[:depth])) for depth in range(1, len(parts) + 1))
        return False

    def walk(self) -> Iterator[tuple[Path, list[str]]]:
        """Each directory inside the perimeter with its file names, in a stable order."""
        for dirpath, dirnames, filenames in os.walk(
                self.base, onerror=lambda error: self._unlisted.add(Path(error.filename))):
            here = Path(dirpath)
            prefix = here.relative_to(self.base).as_posix()
            prefix = "" if prefix == "." else prefix + "/"
            dirnames[:] = [
                name for name in sorted(dirnames)
                if not self._skips_directory(here / name, prefix + name, record=True)
                and not self._leaves_link(here / name)
            ]
            yield here, [
                name for name in sorted(filenames)
                if not self._ignores_file(here / name, prefix + name, record=True)
                and not self._leaves_link(here / name)
            ]

    def covers(self, path: Path) -> bool:
        """
        True when a file is inside the perimeter. A path outside the target is
        not this perimeter's to judge, and passes. A path that names a link
        below the target, or passes through one, is outside whatever it leads to.
        """
        given = Path(os.path.abspath(path))
        resolved = given.resolve()
        if resolved != given and self._crosses_link(given):
            return False
        try:
            parts = resolved.relative_to(self._resolved_base).parts
        except ValueError:
            return True
        for depth in range(1, len(parts)):
            directory = self._resolved_base.joinpath(*parts[:depth])
            if self._skips_directory(directory, "/".join(parts[:depth]), record=False):
                return False
        return not self._ignores_file(resolved, "/".join(parts), record=False)

    @property
    def dot_directories(self) -> list[Path]:
        """The dot directories the walk left out, all but the requirements files it read there, outermost only, in a
        stable order."""
        return sorted(self._dot)

    @property
    def dependency_directories(self) -> list[Path]:
        """The dependency and build directories the walk pruned by name and Git does not ignore, in a stable order:
        what the project keeps of other people's code or of its builds (a committed `dist/`, a `build/`
        Git tracks nothing in)."""
        return sorted(self._dependency)

    @property
    def links(self) -> list[Path]:
        """The links the walk left out, as they stand in the tree, in a stable order."""
        return sorted(self._links)

    @property
    def unlisted_directories(self) -> list[Path]:
        """The directories the walk could not list (no permission, gone meanwhile), in a stable order."""
        return sorted(self._unlisted)

    @property
    def git_ignored(self) -> int:
        """How many ignored paths the walk met: a pruned directory counts once."""
        return len(self._ignored_seen)
