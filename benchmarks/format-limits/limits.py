"""The sample of the reviewers' notes on the limits of the reference format, and what its classification adds up to.

    python benchmarks/format-limits/limits.py sample                      # writes sample.jsonl again, from git history
    python benchmarks/format-limits/limits.py check --checkouts DIR       # the cited lines, in DIR/<case>
    python benchmarks/format-limits/limits.py tally                       # the figures of the README
"""
from __future__ import annotations

import argparse
import io
import json
import random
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


def load(name: str) -> list[dict]:
    return [json.loads(line) for line in (HERE / name).read_text(encoding="utf-8").splitlines()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("sample", "check", "tally"))
    parser.add_argument("--checkouts", type=Path)
    args = parser.parse_args()
    if args.command == "sample":
        rows = sample()
        (HERE / "sample.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        print(len(notes()), "notes,", len(rows), "drawn from", len({r["case"] for r in rows}), "projects,",
              dict(Counter(r["size"] for r in rows)))
