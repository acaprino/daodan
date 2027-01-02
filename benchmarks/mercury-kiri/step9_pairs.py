"""Step 9 on the pairs of a candidate: what the person would see change between the two revisions, and what caused it.

python -B benchmarks/mercury-kiri/step9_pairs.py --a CHECKOUT --b CHECKOUT --catalogue advisories.sqlite3 --out DIR LOGS

LOGS holds what the driver kept of each side, `<case>.step9-a.log` and `<case>.step9-b.log`, in any folder. Nothing is
collected, installed or resolved again, and the catalogue must be the edition that `catalogue.json` identifies. Each
pair is compared at three levels: `engine` (the record of `a` read by the step 9 of the two revisions), `collection`
(both records read by that of `b`) and `product` (each record read by its own). `pairs.csv` has the counts of each
level, with the seconds of step 9 alone, and `changes.csv` every change of the product with the level it comes from.
The exit code is 0 only when every pair was compared and no change speaks against `b` (`step9.doubts`).
"""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]

import step9  # noqa: E402

EDITION = HERE / "catalogue.json"
LEVELS = {"engine": ("aa", "ab"), "collection": ("ab", "bb"), "product": ("aa", "bb")}  # the record, then who reads it
KINDS = ("asked", "advisories", "possible", "undecided", "cycles")
COUNTS = [f"{kind}_{what}" for kind in KINDS for what in ("a", "b", "lost", "added")]
PAIRS = ["case", "order", "level", "state", "cause", *COUNTS, "reclassified", "records_a", "records_b", "doubts"]
PAIRS += ["step9_seconds_a", "step9_seconds_b"]
IDENTITY = ("ecosystem", "name", "purl", "version", "requirement", "origin", "state", "id")
CHANGES = ["case", "comes_from", "kind", "change", *IDENTITY, "records", "scope", "sites", "there", "elsewhere"]
CHANGES += ["answered", "doubt"]


def pairs(folder):
    """The two sides of each case, from the folder where both ran. A case measured again counts once."""
    runs = defaultdict(lambda: defaultdict(dict))
    for path in sorted(Path(folder).rglob("*.step9-[ab].log")):
        try:
            side = json.loads(path.read_bytes())
        except ValueError as error:
            case, _, arm = path.name.removesuffix(".log").rpartition(".step9-")
            side = {"case": case, "arm": arm, "state": "unreadable", "cause": f"{path.name}: {error}"}
        runs[side["case"]][path.parent][side["arm"]] = side
    for case, tries in sorted(runs.items()):
        whole = [sides for sides in tries.values() if all(sides.get(arm, {}).get("state") == "ran" for arm in "ab")]
        if len(whole) > 1:
            raise ValueError(f"{case}: {len(whole)} complete pairs, give the logs of one run")
        yield case, whole[0] if whole else [*tries.values()][-1]


def refused(sides, commits):
    """Why a pair cannot be compared, or nothing."""
    for arm in "ab":
        side = sides.get(arm) or {"state": "no record"}
        if side["state"] != "ran":
            return f"{arm}: {side['state']} {side.get('cause', '')}".strip()
        if side["pin"]["commit"] != commits[arm]:
            return f"{arm}: measured at {side['pin']['commit']}"
    return None if sides["a"]["project"] == sides["b"]["project"] else "two commits of the project"


def compared(sides, roots, catalogue):
    """The delta of each level, with the seconds of its two sides."""
    ran = {
        record + reader: step9.timed(sides[record]["inputs"], roots[reader], catalogue)
        for record, reader in ("aa", "ab", "bb")
    }
    return {
        level: (step9.compare(*(ran[key]["report"] for key in two)), [ran[key]["seconds"] for key in two])
        for level, two in LEVELS.items()
    }


def _identity(row):
    return tuple(row.get(name) for name in IDENTITY)


def counts(delta, seconds):
    row = {"reclassified": len(delta["advisories"]["reclassified"]), "doubts": len(list(step9.doubts(delta)))}
    row |= dict(zip(("records_a", "records_b"), delta["records"], strict=True))
    row |= dict(zip(("step9_seconds_a", "step9_seconds_b"), seconds, strict=True))
    for kind in KINDS:
        found = delta[kind]
        row |= dict(zip((f"{kind}_a", f"{kind}_b"), found["sides"], strict=True))
        row |= {f"{kind}_{way}": len(found[way]) for way in ("lost", "added")}
    return row


def changes(levels):
    """Each change of the product, with which of the other two levels has it."""
    product = levels["product"][0]
    why = {id(row): reason for reason, row in step9.doubts(product)}
    for kind in KINDS:
        for way in ("lost", "added", "reclassified"):
            at = {name: {*map(_identity, levels[name][0][kind].get(way, ()))} for name in ("engine", "collection")}
            for row in product[kind].get(way, ()):
                causes = [name for name, found in at.items() if _identity(row) in found]
                about = {"comes_from": "+".join(causes), "kind": kind, "change": way, "doubt": why.get(id(row), "")}
                yield {**about, **{name: row.get(name, "") for name in IDENTITY}, **_words(row, way)}


def _words(row, way):
    if way == "reclassified":
        places = [f"{sign} {_place(one)}" for sign, found in zip("-+", row["sites"], strict=True) for one in found]
        before, after = (_records(one) for one in row["records"])
        return {
            "records": after if before == after else f"{before} -> {after}",
            "scope": " -> ".join(" ".join(one or ["not said"]) for one in row["scope"]),
            "sites": "; ".join(places),
        }
    return {
        "records": _records(row.get("records", {})),
        "scope": " ".join(row.get("scope") or ()),
        "sites": "; ".join(map(_place, row["sites"])),
        "there": "; ".join(" ".join(filter(None, one.values())) for one in row["there"]),
        "elsewhere": " ".join(row["elsewhere"]),
        "answered": "; ".join(f"{file}: {release}" for file, release in row["answered"].items()),
    }


def _place(site):
    at = f"#{site['position']}" if site["position"] else ""
    said = " ".join(filter(None, (site["unit"], site.get("group"))))
    return f"{site['role']} {site['file']}{at}" + (f" ({said})" if said else "")


def _records(records):
    return "; ".join(
        f"{ident} severity {one['severity'] or 'not said'} fixed in {' or '.join(one['fixed']) or 'no release'}"
        for ident, one in records.items()
    )


def outcome(rows):
    """The words of the register on a case."""
    row = rows[-1]
    if row["state"] != "compared":
        return f"incompleto: {row['cause']}"
    shown = [
        f"{name} {row[f'{kind}_a']}->{row[f'{kind}_b']} (-{row[f'{kind}_lost']} +{row[f'{kind}_added']})"
        for kind, name in zip(KINDS[:3], ("componenti", "avvisi", "possibili"), strict=True)
    ]
    return ", ".join(["confrontato", *shown, f"dubbi {row['doubts']}"])


def fill(source, target, digest, found):
    """The register with its two columns of step 9 filled in for the cases at hand, and every other one as it was. Gives
    the cases that have no record."""
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields, rows = reader.fieldnames, list(reader)
    for row in rows:
        if row["caso"] in found:
            row |= {"sha256_catalogo": digest, "esito_passo_9": outcome(found[row["caso"]])}
    with target.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        writer.writerows(rows)
    return [row["caso"] for row in rows if row["caso"] not in found]


def _table(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("logs", type=Path)
    for name in ("--a", "--b", "--catalogue", "--out"):
        parser.add_argument(name, type=Path, required=True)
    parser.add_argument("--register", type=Path, help="the register of the corpus, filled in DIR/register.csv")
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args(argv)
    edition = step9.edition(args.catalogue)
    if edition["feeds"] != json.loads(EDITION.read_bytes())["feeds"]:
        parser.error(f"{args.catalogue} is not the edition of {EDITION.name}")
    roots = {"a": args.a.resolve(), "b": args.b.resolve()}
    commits = {
        arm: subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, encoding="utf-8", check=True
        ).stdout.strip()
        for arm, root in roots.items()
    }

    def measure(pair):
        case, sides = pair
        about = {"case": case, "order": next(iter(sides.values())).get("order", "")}
        cause = refused(sides, commits)
        if not cause:
            try:
                levels = compared(sides, roots, args.catalogue.resolve())
            except (RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
                cause = f"{type(error).__name__}: {str(error).strip().splitlines()[-1]}"
        if cause:
            return [{**about, "level": "product", "state": "incomplete", "cause": cause}], []
        rows = [{**about, "level": level, "state": "compared", **counts(*found)} for level, found in levels.items()]
        return rows, [{"case": case, **row} for row in changes(levels)]

    with ThreadPoolExecutor(args.jobs) as pool:
        found = list(pool.map(measure, pairs(args.logs)))
    args.out.mkdir(parents=True, exist_ok=True)
    _table(args.out / "pairs.csv", PAIRS, [row for rows, _ in found for row in rows])
    _table(args.out / "changes.csv", CHANGES, [row for _, rows in found for row in rows])
    absent = []
    if args.register:
        cases = {rows[0]["case"]: rows for rows, _ in found}
        absent = fill(args.register, args.out / "register.csv", edition["file_sha256"], cases)
    lost = [rows[0]["case"] for rows, _ in found if rows[0]["state"] != "compared"]
    doubts = sum(rows[-1].get("doubts", 0) for rows, _ in found)
    print(f"{len(found) - len(lost)} pairs compared, {doubts} doubts, {len(lost)} incomplete {' '.join(lost)}".strip())
    if absent:
        print(f"{len(absent)} cases of the register have no record: {' '.join(absent)}")
    return 0 if found and not lost and not doubts and not absent else 1


if __name__ == "__main__":
    raise SystemExit(main())
