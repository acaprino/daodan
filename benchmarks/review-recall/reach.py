"""How many of the listed commits one reviewer would read: each goes whole through the roster of a light review.

    PYTHONPATH=. python -B benchmarks/review-recall/reach.py REPO COMMITS.json senior-review:ui-layering-auditor

COMMITS is {"commit": "kind"}. A required composition counts for each of its members.
"""

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from daodan.core import composition, review_roster


def main(repo: str, commits: str, reviewer: str) -> None:
    entries = {row["id"]: row for row in composition.load_catalog(composition.DEFAULT_ROOT)["entries"]}
    total, read = Counter(), Counter()
    for sha, kind in json.loads(Path(commits).read_text(encoding="utf-8")).items():
        diff = subprocess.run(["git", "-C", repo, "show", "--format=", "--no-ext-diff", "--no-textconv", sha],
                              capture_output=True, check=True).stdout.decode("utf-8", "replace")
        required = review_roster.compute("light", diff, None, None, False)["required_specialists"]
        total[kind] += 1
        read[kind] += any(reviewer in composition.leaf_roles(row["specialist_id"], entries) for row in required)
    for kind, count in sorted(total.items()):
        print(f"{kind}: {read[kind]}/{count}")
    print(f"all: {read.total()}/{total.total()}")


if __name__ == "__main__":
    main(*sys.argv[1:])
