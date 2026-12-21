"""D01.1. Compare two walks of small source extracts. Never read or print a private value."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(HERE.parent / "module-discovery")]

import discovery  # noqa: E402
from daodan.core import file_inventory, tree_scope  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402


def git(root, *args):
    return subprocess.check_output(["git", *tree_scope.GIT_OPTIONS, "-C", str(root), *args], timeout=60)


def table(name):
    with (HERE / name).open(encoding="utf-8") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def put(root, path, data):
    target = root / path
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_bytes(data)


def pinned_checkout(directory, case, commit):
    checkout = directory / f"{case}-{commit[:8]}"
    if not checkout.exists():
        source = json.loads((REPO / "examples" / case / "source.json").read_bytes())
        discovery.checkout(checkout, {"repo": source["repo"], "commit": commit})
    if git(checkout, "rev-parse", "HEAD").decode().strip() != commit:
        raise ValueError(f"{case}: wrong checkout at {checkout}")
    return checkout


def prepare(root, checkout, commit, cases):
    git(root, "init", "-q")
    for row in cases:
        if row["change"] in {"original", "unreadable"}:
            path = row["path"]
            put(root, path, git(checkout, "show", f"{commit}:{path}"))
    if cases[0]["case"] == "normcap":
        # Extract just the .env rule. The original also ignores build/, an independent control here.
        rules = git(checkout, "show", f"{commit}:.gitignore").splitlines()
        if b".env" not in rules:
            raise ValueError("the reference no longer ignores .env")
        put(root, ".gitignore", b".env\n")
        put(root, ".gitattributes", b"src/build -linguist-vendored\nsrc/build/** -linguist-vendored\n")
        put(root, "src/build/release.py", b"release = 1\n")
    git(root, "add", "-f", ".")
    if cases[0]["case"] == "normcap":
        for path in (".env", "private.env"):
            put(root, path, b"APP_PASSWORD=fictional-example-only\n")
        for path in ("src/build/helper.py", "untracked/build/helper.py"):
            put(root, path, b"def helper(): pass\n")
    if cases[0]["case"] == "geolibre":
        put(root, "i18n/it.ts", b'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE TS>\n<TS version="2.1"/>\n')


def measure(root, cases, commit, second):
    if second:
        for row in cases:
            if row["change"] == "rename":
                (root / "normcap/__init__.py").rename(root / row["path"])
            if row["change"] == "attributed":
                put(root, ".gitattributes", (row["path"] + " linguist-generated\n").encode())
    read = file_inventory.confinement.read_source

    def selective_read(base, path, *args, **kwargs):
        if path == root / "normcap/app.py":
            raise PermissionError("fixture")
        return read(base, path, *args, **kwargs)

    store = root.parent / "inventory.sqlite"
    with patch.object(file_inventory.confinement, "read_source", selective_read):
        file_inventory.write(root, store)
    yield from compare(store, cases, commit, second)


def compare(store, cases, commit, second=None):
    """With a saved project snapshot only unmodified rows are comparable."""
    with open_snapshot(store) as data:
        if second is None:
            revision = data.get("git") or {}
            if revision.get("commit") != commit[:12] or revision.get("dirty") is not False:
                raise ValueError(f"{store}: need the clean reference at {commit}")
        files = dict(data.iter_listed())
        excluded = data["excluded"]
        gaps = {gap["path"]: gap["kind"] for gap in data.get("gaps", [])}
    for row in cases:
        if second is None:
            if row["change"] != "original":
                continue
        elif (row["change"] in {"rename", "removed", "attributed"}) != second:
            continue
        path = row["path"]
        why = next((e["why"] for e in excluded if e["path"] == path or
                    (e["path"].endswith("/") and path.startswith(e["path"]))), "-")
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
    pins = {row["case"]: row["commit"] for row in table("cases.tsv") if row["languages"] != "-"}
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
            for second in (False, True):
                for record in measure(root, rows, commit, second):
                    print(json.dumps(record))


if __name__ == "__main__":
    main()
