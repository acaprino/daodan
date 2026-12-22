"""How often `ui_layering` selects its reviewer on real commits, and the lines that matched, for reading by hand.

    python -B benchmarks/review-dependencies/layering.py REPO[=REVISION] ... [--sample N]
"""

import argparse
import random
import re
import subprocess

from daodan.core import review_diff, review_roster

UI_FILE = re.compile(r"\.(?:html?|jsx|tsx|vue|svelte|css|scss|less)$", re.IGNORECASE)
MARK = "\x01"
BUILT = [f":(exclude,glob)**/{name}/**" for name in ("dist", "assets", "agents", "vendor", "release")]


def production(diff: str) -> tuple[str, list[str]]:
    """The production files only: tests and documents are left out."""
    kept: list[str] = []
    names: list[str] = []
    for part in re.split(r"(?m)^(?=diff --git )", diff):
        if not part.startswith("diff --git "):
            continue
        entries = review_diff.numstat_from_diff(part)
        if entries and review_roster.classify_path(entries[0]["path"]) == "production":
            kept.append(part)
            names.append(entries[0]["path"])
    return "".join(kept), names


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repositories", nargs="+")
    parser.add_argument("--sample", type=int, default=0)
    args = parser.parse_args()
    if args.sample < 0:
        parser.error("--sample must be non-negative")
    pattern = review_roster.SIGNAL_PATTERNS["ui_layering"]
    for item in args.repositories:
        repo, _, revision = item.partition("=")
        log = subprocess.run(["git", "-C", repo, "log", "--min-parents=1", "--max-parents=1", "-p", "--no-ext-diff",
                              "--no-textconv", "--no-renames", "--unified=0", f"--format={MARK}%h", revision or "HEAD", "--", ".", *BUILT],
                             capture_output=True, check=True).stdout.decode("utf-8", "replace")
        rows = {"ui": [0, 0], "other": [0, 0]}
        hits: list[tuple[str, list[tuple[str, str, re.Match[str]]]]] = []
        for commit in log.split(MARK)[1:]:
            sha, _, diff = commit.partition("\n")
            diff, names = production(diff)
            changed = [line for line in diff.splitlines() if review_roster.CHANGED_LINE.match(line)]
            if not changed:
                continue
            selected = review_roster.content_signals(diff)["ui_layering"]
            row = rows["ui" if any(map(UI_FILE.search, names)) else "other"]
            row[0] += 1
            row[1] += selected
            if selected:
                found = [(line[0], body, match)
                         for line in changed if (match := pattern.search(body := line[1:].rstrip()))]
                hits.append((sha, found))
        print(f"{repo}: interface commits {rows['ui'][1]}/{rows['ui'][0]}, other commits {rows['other'][1]}/{rows['other'][0]}")
        for sha, found in random.Random(1).sample(hits, min(args.sample, len(hits))):
            if not found:
                print(f"  {sha} <multiline match>")
                continue
            sign, body, match = random.Random(sha).choice(found)
            print(f"  {sha} {sign}{body[max(0, match.start() - 60):match.end() + 80]}")


if __name__ == "__main__":
    main()
