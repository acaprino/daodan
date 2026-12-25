"""Shared helpers for minimum-product benchmark drivers: tables, pins, snapshot checks, and checkout cache."""
from __future__ import annotations

from contextlib import contextmanager
import csv
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def load_tsv(name: str, *, base: Path = HERE) -> list[dict[str, str]]:
    with (base / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def load_pins(*, include_excluded: bool = False) -> dict[str, str]:
    """Pinned commits from `cases.tsv`, excluding out-of-scope (`languages == '-'`) rows by default."""
    return {
        row["case"]: row["commit"]
        for row in load_tsv("cases.tsv")
        if include_excluded or row["languages"] != "-"
    }


@contextmanager
def open_verified_snapshot(manifest: Path, commit: str, *, dirty: bool = False):
    """Open `manifest` and verify its recorded Git commit prefix and clean/dirty flag."""
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from daodan.core.snapshot_store import open_snapshot

    with open_snapshot(manifest) as store:
        git_info = store.get("git") or {}
        if git_info.get("commit") != commit[:12] or git_info.get("dirty") is not dirty:
            raise ValueError(f"{manifest}: expected {commit} with dirty={dirty}")
        yield store


def git(root: Path, *args: str) -> bytes:
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from daodan.core import tree_scope

    return subprocess.check_output(["git", *tree_scope.GIT_OPTIONS, "-C", str(root), *args], timeout=60)


def put(root: Path, rel: str, data: bytes) -> None:
    target = root / rel
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_bytes(data)


def pinned_checkout(directory: Path, case: str, commit: str) -> Path:
    checkout = directory / f"{case}-{commit[:8]}"
    if not checkout.exists():
        discovery_dir = str(HERE.parent / "module-discovery")
        if discovery_dir not in sys.path:
            sys.path.insert(0, discovery_dir)
        import discovery

        source = json.loads((REPO / "examples" / case / "source.json").read_bytes())
        discovery.checkout(checkout, {"repo": source["repo"], "commit": commit})
    if git(checkout, "rev-parse", "HEAD").decode().strip() != commit:
        raise ValueError(f"{case}: wrong checkout at {checkout}")
    return checkout


class CheckoutCache:
    """Memoize pinned checkouts and `git show commit:path` blobs across controls in one run."""

    def __init__(self, directory: Path):
        self.directory = directory
        self._checkouts: dict[tuple[str, str], Path] = {}
        self._blobs: dict[tuple[str, str, str], bytes] = {}

    def checkout(self, case: str, commit: str) -> Path:
        key = (case, commit)
        if key not in self._checkouts:
            self._checkouts[key] = pinned_checkout(self.directory, case, commit)
        return self._checkouts[key]

    def blob(self, case: str, commit: str, rel: str) -> bytes:
        key = (case, commit, rel)
        if key not in self._blobs:
            self._blobs[key] = git(self.checkout(case, commit), "show", f"{commit}:{rel}")
        return self._blobs[key]
