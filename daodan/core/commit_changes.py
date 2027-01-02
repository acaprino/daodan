"""What changed between the analysed commit and an earlier one, as unified patches the page draws.

Git compares the two commits: the parent GitHub gives (one shallow fetch), or another commit of the same repository
analysed on this computer, whose objects are read where its checkout holds them, with no network. The comparison reads
Git's objects alone: no file of the project runs, and neither its text conversions nor an external diff is used.

Each patch leaves here with its secrets masked, by the engine every other reader uses (`secret_mask`), each side of the
patch read without its column of marks. A patch that could not be checked is withheld, with why.

    changes(checkout, work) -> {commit, base, bases, files, total, cause}
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from daodan.core import repository, secret_mask
from daodan.core.container import Gap

DIFF_SECONDS = 60
MAX_FILES = 300  # the files of one answer: the page draws them all
MAX_PATCH, MAX_TOTAL = 200_000, 1_500_000  # the characters of one patch, and of all of them
STATUS = {"A": "added", "D": "deleted", "R": "renamed"}  # Git's letter; any other is a modification
COMMIT = re.compile(r"[0-9a-f]{40,64}")  # a commit's folder: a file name, which no grammar reads


def _run(checkout: Path, work: Path, *arguments: str, seconds: int = DIFF_SECONDS, transports=(), **options) -> bytes:
    """Git on the checkout's own store, never on one of a folder above it; what it answers, or its cause."""
    try:
        done = repository._git([f"--git-dir={checkout / '.git'}", *arguments], work, seconds, transports, cwd=checkout, text=False,
                               **options)
    except subprocess.TimeoutExpired:
        raise ValueError(f"Git did not answer in {seconds} s") from None
    if done.returncode:
        raise ValueError("Git refused the comparison: " + repository._unreached(done.stderr.decode("utf-8", "replace"))[1])
    return done.stdout


def _dated(checkout: Path, work: Path) -> str:
    return _run(checkout, work, "show", "-s", "--format=%cI", checkout.parent.name).decode().strip()


def _parent(checkout: Path, work: Path) -> str | None:
    """The first parent the commit names, also where the shallow store does not hold it; None for a first commit."""
    header = _run(checkout, work, "cat-file", "commit", checkout.parent.name).partition(b"\n\n")[0]
    named = [line[7:].decode() for line in header.split(b"\n") if line.startswith(b"parent ")]
    return named[0] if named else None


def bases(checkout: Path, work: Path) -> list[dict]:
    """The commits this one can be compared with: its parent first, then the others analysed here, the latest first."""
    parent = _parent(checkout, work)
    analysed = []
    for folder in checkout.parent.parent.iterdir():
        other = folder / repository.CHECKOUT
        if COMMIT.fullmatch(folder.name) and folder.name not in (checkout.parent.name, parent) and other.is_dir():
            try:
                analysed.append({"commit": folder.name, "kind": "analysed", "committed_at": _dated(other, work)})
            except ValueError:
                continue  # a checkout Git cannot read is no commit to compare with
    analysed.sort(key=lambda item: item["committed_at"], reverse=True)
    return [*([{"commit": parent, "kind": "parent", "committed_at": None}] if parent else []), *analysed]


def _masked(patch: str, path: str) -> str:
    """`patch` with the secrets of each side masked: a side is the file's text, so a secret of several lines is read
    whole, which the marks at the start of the lines would break."""
    lines = patch.split("\n")
    inside = [line[:1] in (" ", "+", "-") for line in lines]
    for own in ("-", "+"):
        at = [index for index, line in enumerate(lines) if inside[index] and line[0] in (" ", own)]
        if not at:
            continue
        text = secret_mask.masked("\n".join(lines[index][1:] for index in at), path)["text"].split("\n")
        for index, line in zip(at, text, strict=True):  # the mask keeps the line breaks
            lines[index] = lines[index][0] + line
    return "\n".join(lines)


def _named(raw: bytes) -> list[tuple[str, str, str]]:
    """`(letter, old path, path)` of each file of `git diff --raw -z`, in the order the patches come in."""
    fields, found = iter(raw.decode("utf-8", "replace").split("\0")), []
    for head in fields:
        if head:
            letter = head.split(" ")[4][0]
            old = next(fields)
            found.append((letter, old, next(fields) if letter in "RC" else old))
    return found


def _patches(text: str) -> list[str]:
    """The patch of each file, from its first hunk: a line of a hunk starts with its mark, so `diff --git ` at the start
    of a line opens a file and `@@ ` a hunk. A file with no hunk (a mode, a binary) has an empty patch."""
    found: list[list[str]] = []
    for line in text.split("\n")[:-1]:  # Git ends the last line too
        if line.startswith("diff --git "):
            found.append([])
        elif found and (found[-1] or line.startswith("@@ ")):
            # a hunk's heading quotes a line of the file, out of the text the mask reads: only its numbers stay
            found[-1].append("@@".join(line.split("@@", 2)[:2]) + "@@" if line.startswith("@@ ") else line)
    return ["\n".join(lines) for lines in found]


def _compared(checkout: Path, base: str, work: Path, transports) -> list[dict]:
    commit, other = checkout.parent.name, checkout.parent.parent / base / repository.CHECKOUT
    options = {"objects": other / ".git" / "objects"} if other.is_dir() else {}
    if not options:
        try:
            _run(checkout, work, "cat-file", "-e", base)
        except ValueError:
            _run(checkout, work, "fetch", "--quiet", "--depth", "1", "--no-tags", "--no-recurse-submodules",
                 "--no-write-fetch-head", "origin", base, seconds=repository.CLONE_SECONDS, transports=transports)
    compare = ["-c", "core.quotePath=false", "diff", "--no-color", "--no-ext-diff", "--no-textconv", "--find-renames"]
    named = _named(_run(checkout, work, *compare, "--raw", "-z", base, commit, **options))
    # shortcut: every patch is read before the limits apply, read file by file when a repository's comparison is too large
    patches = iter(_patches(_run(checkout, work, *compare, "--patch", base, commit, **options).decode("utf-8", "replace")))
    files, room = [], MAX_TOTAL
    for letter, old, path in named:
        patch = next(patches)
        if letter == "T":  # a file that became a link, or the other way: Git writes one deletion and one addition
            patch = "\n".join(part for part in (patch, next(patches)) if part)
        item = {"path": path, "status": STATUS.get(letter, "modified"), "patch": ""}
        if letter == "R":
            item["old_path"] = old
        if len(patch) > min(MAX_PATCH, room):
            item["omitted"] = "size"
        elif patch and len(files) < MAX_FILES:
            try:
                item["patch"] = _masked(patch, path)
                room -= len(patch)
            except Gap:
                item["omitted"] = "secrets"
        files.append(item)
    return files


def changes(checkout: Path | str, work: Path | str, base: str | None = None, transports=repository.ALLOWED) -> dict:
    """The files that differ between `base` (its parent when none is asked) and the commit checked out at `checkout`.
    `cause` says why the comparison could not be made, with the other commits still there to choose."""
    checkout, work = Path(checkout), Path(work)
    known = bases(checkout, work)
    if base and base not in [item["commit"] for item in known]:
        raise ValueError("the commit to compare with is not one the app offers")
    chosen = base or (known[0]["commit"] if known else None)
    answer = {"commit": checkout.parent.name, "base": chosen, "bases": known, "files": [], "total": 0, "cause": None}
    if chosen:
        try:
            files = _compared(checkout, chosen, work, transports)
            answer |= {"files": files[:MAX_FILES], "total": len(files)}
        except ValueError as error:
            answer["cause"] = str(error)
    return answer
