"""Step 9 on the manifests and lockfiles of each project, and the comparison of two revisions. README says how to run it.

`run CHECKOUTS DATABASE OUT` writes one report for each project with the Daodan that PYTHONPATH names.
`compare BEFORE AFTER` counts what two such runs hold. Both must read the same edition of the advisories.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys
import tempfile


def report(source: Path, database: Path, out: Path) -> str:
    from daodan.security import scan

    from node_overrides import derive

    with tempfile.TemporaryDirectory() as work:
        _, _, _, facts, _, view = derive(source, work, whole=True)
        found = scan.report(database, view, facts)
    (out / f"{source.name}.json").write_text(json.dumps(found, sort_keys=True, default=str), encoding="utf-8")
    return source.name


def release(row: dict) -> tuple:
    return row["ecosystem"], row["name"], row.get("version")


def scoped(components: list) -> dict:
    """Who needs each release, over every row that holds it."""
    found: dict = {}
    for row in components:
        found.setdefault(release(row), set()).update(row.get("scope") or ())
    return found


def compare(before: Path, after: Path) -> None:
    views = {"components": release, "findings": lambda row: (*release(row), row["id"]),
             "open requests": lambda row: (row["ecosystem"], row["name"], row.get("requirement"))}
    totals, scopes, files = Counter(), Counter(), sorted(before.glob("*.json"))
    for file in files:
        old, new = (json.loads((folder / file.name).read_text(encoding="utf-8")) for folder in (before, after))
        for name, key in views.items():
            field = "unresolved" if name == "open requests" else name
            was, now = {key(row) for row in old[field]}, {key(row) for row in new[field]}
            totals.update({(name, "before"): len(was), (name, "after"): len(now)})
            for sign, rows in (("-", was - now), ("+", now - was)):
                if rows:
                    print(file.stem, name, sign, len(rows), *sorted(map(str, rows))[:3])
        was, now = scoped(old["components"]), scoped(new["components"])
        scopes.update((str(sorted(was[key])), str(sorted(now[key]))) for key in was.keys() & now.keys() if was[key] != now[key])
    print(len(files), "projects", dict(totals))
    for change, count in scopes.most_common():
        print("scope", *change, count, sep="\t")


def main(action: str, *paths: str) -> None:
    folders = [Path(path).resolve() for path in paths]
    if action == "compare":
        return compare(*folders)
    checkouts, database, out = folders
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        names = list(pool.map(partial(report, database=database, out=out), sorted(p for p in checkouts.iterdir() if p.is_dir())))
    print(len(names), "reports")


if __name__ == "__main__":
    main(*sys.argv[1:])
