"""D01.1. Compare two walks of small source extracts. Never read or print a private value."""
from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath
import sys
import tempfile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO), str(HERE.parent / "module-discovery")]

from _meter import git, load_pins, load_tsv, open_verified_snapshot, pinned_checkout, put  # noqa: E402,F401
from daodan.core import file_inventory  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402

SECOND_WALK_CHANGES = frozenset({"rename", "removed", "attributed"})
SYNTHETIC_UNTRACKED = {
    "ignored": b"APP_PASSWORD=fictional-example-only\n",
    "private": b"APP_PASSWORD=fictional-example-only\n",
    "sibling": b"def helper(): pass\n",
    "untracked": b"def helper(): pass\n",
    "translation": b'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE TS>\n<TS version="2.1"/>\n',
}


def table(name):
    return load_tsv(name)


def append_bytes(root, rel, data):
    target = root / rel
    target.parent.mkdir(exist_ok=True, parents=True)
    existing = target.read_bytes() if target.exists() else b""
    target.write_bytes(existing + data)


def prepare(root, checkout, commit, cases):
    """Build one disposable Git tree solely from declarative `inventory.tsv` rows."""
    git(root, "init", "-q")
    gitignore_lines = None
    for row in cases:
        change, path = row["change"], row["path"]
        if change in {"original", "unreadable"}:
            put(root, path, git(checkout, "show", f"{commit}:{path}"))
        elif change == "ignored":
            if gitignore_lines is None:
                gitignore_lines = set(git(checkout, "show", f"{commit}:.gitignore").splitlines())
            if path.encode() not in gitignore_lines:
                raise ValueError(f"{row['case']}: reference .gitignore no longer ignores {path}")
            append_bytes(root, ".gitignore", f"{path}\n".encode())
        elif change == "tracked":
            parent = PurePosixPath(path).parent.as_posix()
            if parent and parent != ".":
                append_bytes(root, ".gitattributes", f"{parent} -linguist-vendored\n{parent}/** -linguist-vendored\n".encode())
            put(root, path, b"release = 1\n")
    git(root, "add", "-f", ".")
    for row in cases:
        if (content := SYNTHETIC_UNTRACKED.get(row["change"])) is not None:
            put(root, row["path"], content)


def exclusion_why(excluded, path):
    """Prefer an exact path match; otherwise return the deepest enclosing directory prefix."""
    for entry in excluded:
        if entry["path"] == path:
            return entry["why"]
    prefixes = [entry for entry in excluded if entry["path"].endswith("/") and path.startswith(entry["path"])]
    return max(prefixes, key=lambda entry: len(entry["path"]))["why"] if prefixes else "-"


def measure(root, cases, commit, second):
    if second:
        for row in cases:
            if row["change"] == "rename":
                source = row.get("source")
                if not source or source == "-":
                    raise ValueError(f"{row['case']}: rename row {row['path']} requires a source path")
                (root / source).rename(root / row["path"])
            if row["change"] == "attributed":
                append_bytes(root, ".gitattributes", (row["path"] + " linguist-generated\n").encode())
    unreadable = {root / row["path"] for row in cases if row["change"] == "unreadable"}
    read = file_inventory.confinement.read_source

    def selective_read(base, path, *args, **kwargs):
        if path in unreadable:
            raise PermissionError("fixture")
        return read(base, path, *args, **kwargs)

    store = root.parent / "inventory.sqlite"
    with patch.object(file_inventory.confinement, "read_source", selective_read):
        file_inventory.write(root, store)
    yield from compare(store, cases, commit, second)


def compare(store, cases, commit, second=None):
    """With a saved project snapshot only unmodified rows are comparable."""
    ctx = open_verified_snapshot(store, commit, dirty=False) if second is None else open_snapshot(store)
    with ctx as data:
        files = dict(data.iter_listed())
        excluded = data["excluded"]
        gaps = {gap["path"]: gap["kind"] for gap in data.get("gaps", [])}
    for row in cases:
        if second is None:
            if row["change"] != "original":
                continue
        elif (row["change"] in SECOND_WALK_CHANGES) != second:
            continue
        path = row["path"]
        why = exclusion_why(excluded, path)
        observed = ["yes" if path in files else "no", files.get(path, {}).get("language") or "-", why,
                    gaps.get(path, "-")]
        expected = [row[k] for k in ("row", "language", "excluded", "gap")]
        yield {"case": row["case"], "commit": commit, "path": path, "change": row["change"],
               "expected": expected, "observed": observed, "match": expected == observed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--checkouts", type=Path, help="extract fixtures from pinned sources")
    source.add_argument("--snapshots", type=Path, help="read only the original sites in existing fast snapshots")
    args = parser.parse_args()
    if args.checkouts:
        args.checkouts.mkdir(exist_ok=True, parents=True)
    cases = table("inventory.tsv")
    pins = load_pins()
    for case in sorted({row["case"] for row in cases}):
        rows = [row for row in cases if row["case"] == case]
        commit = pins[case]
        if args.snapshots:
            store = args.snapshots / case / "run-1" / "manifest.sqlite"
            if not store.is_file():
                print(json.dumps({"case": case, "commit": commit, "pending": "snapshot"}))
                continue
            for record in compare(store, rows, commit):
                print(json.dumps(record))
            continue
        checkout = pinned_checkout(args.checkouts, case, commit)
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve() / case
            root.mkdir()
            prepare(root, checkout, commit, rows)
            walks = (False, True) if any(row["change"] in SECOND_WALK_CHANGES for row in rows) else (False,)
            for second in walks:
                for record in measure(root, rows, commit, second):
                    print(json.dumps(record))


if __name__ == "__main__":
    main()
