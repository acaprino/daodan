"""The sample of the reviewers' notes on the limits of the reference format, and what its classification adds up to.

    python benchmarks/format-limits/limits.py sample                      # writes sample.jsonl again, from git history
    python benchmarks/format-limits/limits.py check --checkouts DIR       # the cited lines, in DIR/<case>
    python benchmarks/format-limits/limits.py tally                       # the figures of the README
    python benchmarks/format-limits/limits.py wide --checkouts DIR        # some causes counted on every case
"""
from __future__ import annotations

import argparse
import io
import json
import random
import re
import subprocess
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# The last revision that held the review's working notes. The commit after it removed them.
NOTES = "1e8ce5a3^"
FOLDER = "docs/plans/revisione-corpus"
SEED, SIZE, SECOND = 20261223, 120, (40, 20, 20)
# The revision of Daodan the notes were read against, for the citations of its own files.
READ_AT = "8b51a965"
OUTCOMES = {"reference", "vocabulary", "checker", "pipeline", "excluded", "unprovable", "tool", "none"}
LOST = {"json", "file", "api", "screen", "nowhere"}
HARM = {"access", "secret", "production", "no"}


def notes() -> list[dict]:
    """Every note once: the same project, words and example written by two reviewers count as one."""
    def show(path: str) -> bytes:
        return subprocess.run(["git", "show", f"{NOTES}:{FOLDER}/{path}"], cwd=ROOT, check=True, capture_output=True).stdout

    tiers, found = json.loads(show("strumenti/tiers.json")), {}
    with tarfile.open(fileobj=io.BytesIO(show("materiale.tar.gz"))) as archive:
        reports = {m.name: m for m in archive if m.isfile() and Path(m.name).match("work/*/report-*.json")}
        for name in sorted(reports):
            _, case, report = Path(name).parts[-3:]
            for index, note in enumerate(json.load(archive.extractfile(reports[name])).get("format_limits") or []):
                limit, example = (note, "") if isinstance(note, str) else (note["limit"].strip(), note["example"].strip())
                found.setdefault((case, limit, example), {
                    "case": case, "size": tiers[case], "report": f"{report}#{index}", "limit": limit, "example": example})
    return list(found.values())


def sample() -> list[dict]:
    """Three draws without repetition, each with every size of project in proportion to its notes. Part of each is read twice."""
    strata, draw, drawn = defaultdict(list), random.Random(SEED), []
    for note in notes():
        strata[note["size"]].append(note)
    for number, second in enumerate(SECOND, 1):
        total, chosen = sum(map(len, strata.values())), []
        share = {size: SIZE * len(rows) / total for size, rows in strata.items()}
        # Largest remainder: the whole parts first, then the notes left over where the most was cut off.
        extra = sorted(share, key=lambda size: int(share[size]) - share[size])[:SIZE - sum(map(int, share.values()))]
        for size in sorted(strata):
            chosen += draw.sample(strata[size], int(share[size]) + (size in extra))
        twice, taken = {id(n) for n in draw.sample(chosen, second)}, {id(n) for n in chosen}
        strata = {size: [n for n in rows if id(n) not in taken] for size, rows in strata.items()}
        chosen.sort(key=lambda n: (n["case"], n["report"]))
        drawn += [{"id": len(drawn) + i, "draw": number, **n, "twice": id(n) in twice} for i, n in enumerate(chosen, 1)]
    return drawn


def check(rows: list[dict], checkouts: Path) -> list[str]:
    """The cited lines that do not hold the words quoted from them, and the answers outside the fields' values."""
    case, causes, bad = {r["id"]: r["case"] for r in load("sample.jsonl")}, json.loads((HERE / "causes.json").read_text("utf-8")), []
    for row in rows:
        for read in (row, *([row["second"]] if "second" in row else [])):
            for field, values in (("outcome", OUTCOMES), ("lost_at", LOST), ("harm", HARM), ("misleads", {True, False}),
                                  ("proven", {"yes", "no", "unprovable"})):
                if read[field] not in values:
                    bad.append(f"{row['id']}: {field} {read[field]!r}")
        if row["cause"] not in causes:
            bad.append(f"{row['id']}: cause {row['cause']!r}")
        for cite in row["source"]:
            path, _, line = cite["at"].rpartition(":")
            if cite.get("in") == "daodan":
                text = subprocess.run(["git", "show", f"{READ_AT}:{path}"], cwd=ROOT, check=True, capture_output=True).stdout
            else:
                text = (checkouts / case[row["id"]] / path).read_bytes()
            lines = text.decode("utf-8", "replace").splitlines()
            if not cite["has"] or int(line) > len(lines) or cite["has"] not in lines[int(line) - 1]:
                bad.append(f"{row['id']}: {cite['at']}")
    return bad


def tally(rows: list[dict]) -> None:
    """The figures of the README. The outcome of a cause is the one most of its notes have; a tie takes the one asking less."""
    case, draw = ({r["id"]: r[k] for r in load("sample.jsonl")} for k in ("case", "draw"))
    least = ("none", "tool", "excluded", "unprovable", "reference", "pipeline", "checker", "vocabulary")
    for number in range(1, len(SECOND) + 1):
        part = [r for r in rows if draw[r["id"]] == number]
        before = {r["cause"] for r in rows if draw[r["id"]] < number}
        twice = [r for r in part if "second" in r]
        print(f"draw {number}:", dict(Counter(r["outcome"] for r in part).most_common()),
              "| cause not seen before", sum(r["cause"] not in before for r in part), "| same in the second reading",
              {f: f"{sum(r[f] == r['second'][f] for r in twice)}/{len(twice)}" for f in ("outcome", "proven", "lost_at", "misleads", "harm")})
        seen = Counter(r["cause"] for r in rows if draw[r["id"]] <= number)
        print(f"  causes so far {len(seen)}, seen once {sum(n == 1 for n in seen.values())}, notes {SIZE * number}")
    causes = defaultdict(list)
    for row in rows:
        causes[row["cause"]].append(row)
    settled = {}
    for cause, notes_ in causes.items():
        count = Counter(r["outcome"] for r in notes_)
        settled[cause] = min(count, key=lambda o: (-count[o], least.index(o)))
    print("notes by reader's outcome", dict(Counter(r["outcome"] for r in rows).most_common()))
    print("notes by the outcome of their cause", dict(Counter(settled[r["cause"]] for r in rows).most_common()))
    print("causes by outcome", dict(Counter(settled.values()).most_common()))
    print("misleads", sum(r["misleads"] for r in rows), "harm", dict(Counter(r["harm"] for r in rows)),
          "proven", dict(Counter(r["proven"] for r in rows)), "lost_at", dict(Counter(r["lost_at"] for r in rows)))
    for outcome in ("vocabulary", "checker", "pipeline"):
        print(f"\n{outcome}: notes, projects, misleading, harm")
        for cause, notes_ in sorted(causes.items(), key=lambda c: -len(c[1])):
            proven = [r for r in notes_ if r["proven"] == "yes"]
            projects = len({case[r["id"]] for r in proven})
            harm = sorted({r["harm"] for r in proven} - {"no"})
            if settled[cause] == outcome and (projects > 1 or harm):
                print(f"  {cause}: {len(notes_)}, {projects}, {sum(r['misleads'] for r in notes_)}, {'/'.join(harm) or 'no'}")
    print("\ncases to correct:", " ".join(sorted({case[r["id"]] for r in rows if r["outcome"] == "reference"})))


def wide(checkouts: Path) -> None:
    """How often some causes return in every case of the corpus, read from the case files."""
    def names(value) -> list:
        return [value] if isinstance(value, str) else value or []

    found, variables, checked = defaultdict(list), 0, 0
    cases = sorted(p.parent for p in (ROOT / "examples").glob("*/source.json"))
    for folder in cases:
        commands = json.loads((folder / "commands.json").read_text("utf-8"))
        for entry in commands.get("environment", []):
            read, written = set(names(entry.get("read_in"))), {s["at"] for s in entry.get("set_in") or []}
            if not entry.get("used_for"):
                found["variable with no used_for"].append(folder.name)
            if read and read <= written:
                found["variable read only where it is set"].append(folder.name)
            if (checkouts / folder.name).is_dir():
                variables += 1
                if read and read <= written:
                    # A line of a shell, workflow, build or source file has no single grammar: a name after $, %, env,
                    # var or secrets counts as a read, so this is an estimate and the README says so.
                    name = re.escape(entry["name"])
                    reads = re.compile(rf"\$\{{?{name}\b|\$env:{name}\b|%{name}%|"
                                       rf"(env|ENV|[Ee]nviron|getenv|var|secrets|vars|inputs)\W{{1,4}}[\"']?{name}\b")
                    lines = []
                    for at in read:
                        path, _, line = at.rpartition(":")
                        lines.append((checkouts / folder.name / path).read_text("utf-8", "replace").split("\n")[int(line) - 1])
                    if not any(map(reads.search, lines)):
                        found["variable whose cited line does not read it (estimate, in the checkouts)"].append(folder.name)
        for gap in commands.get("gaps", []):
            if gap.get("class") == "other_kind":
                found["gap for a command of another kind"].append(folder.name)
        for entry in commands.get("commands", []):
            if entry.get("whole_system") and entry.get("unit") is None:
                found["whole-system command with no unit"].append(folder.name)
            if any(("<" in word and ">" in word) or "{{" in word for word in entry.get("argv") or []):
                found["command with a word to replace"].append(folder.name)
        checked += (checkouts / folder.name).is_dir()
    print(len(cases), "cases,", checked, "checkouts with", variables, "variables")
    for what, where in found.items():
        print(f"{what}: {len(where)} in {len(set(where))} cases")


def load(name: str) -> list[dict]:
    return [json.loads(line) for line in (HERE / name).read_text(encoding="utf-8").splitlines()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("sample", "check", "tally", "wide"))
    parser.add_argument("--checkouts", type=Path)
    args = parser.parse_args()
    if args.command == "sample":
        rows = sample()
        (HERE / "sample.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        print(len(notes()), "notes,", len(rows), "drawn from", len({r["case"] for r in rows}), "projects,",
              dict(Counter(r["size"] for r in rows)))
    elif args.command != "tally" and not args.checkouts:
        parser.error(f"{args.command} needs --checkouts")
    elif args.command == "wide":
        wide(args.checkouts)
    elif args.command == "check":
        bad = check(load("classified.jsonl"), args.checkouts)
        print("\n".join(bad) or "every citation holds")
        raise SystemExit(bool(bad))
    else:
        tally(load("classified.jsonl"))
