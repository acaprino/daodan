"""Size the Kiri matrix independently of the Janura request budget."""
import json
import math
import os
from pathlib import Path


def plan(projects: int, *, discovery: bool, wide: bool, bounded_reader: bool) -> tuple[int, int, int]:
    if not projects:
        raise ValueError("no pinned examples in the checkout")
    if discovery and not bounded_reader:
        # An older command reader can send four requests for a single project.
        return math.ceil(projects / 6), 1, 1
    if discovery:
        group_size = 30 if wide else 6
        job_limit = 4
    else:
        group_size = 6 if wide else 30
        job_limit = 256 if wide else 8
    groups = math.ceil(projects / group_size)
    # Spread small discovery runs over the available Janura slots, with room for parallel native work.
    if wide and discovery:
        groups = max(groups, min(projects, job_limit))
    workers = math.ceil(projects / groups) if wide else 3
    return groups, workers, job_limit


if __name__ == "__main__":
    catalog = {p.parent.name for p in Path("examples").glob("*/source.json")}
    selected = set(filter(None, os.environ["ONLY"].split(","))) or catalog
    if unknown := selected - catalog:
        raise SystemExit(f"unknown examples: {', '.join(sorted(unknown))}")
    # Revisions that shipped this planner also shipped admission control in the corpus runner.
    groups, workers, limit = plan(len(selected), discovery=os.environ["DISCOVERY"] == "true",
                                 wide=os.environ["WIDE"] == "true",
                                 bounded_reader=Path("benchmarks/module-runtime/plan.py").is_file())
    print(f"shards={json.dumps(list(range(groups)))}")
    print(f"count={groups}")
    print(f"workers={workers}")
    print(f"job_limit={limit}")
