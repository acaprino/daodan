"""Size the Kiri matrix independently of the Janura request budget, over the catalogue of the run."""
import json
import math
import os
from pathlib import Path


def catalogue(root: Path, folders: str | None = None) -> dict[str, Path]:
    """Each case's folder, by name, from `folders` or the ones `KIRI_CATALOGUE` names (spaces between, `examples` when
    neither): a case is a folder holding its `source.json`, and its name is the same in every folder."""
    found = {}
    for folder in (folders or os.environ.get("KIRI_CATALOGUE") or "examples").split():
        for path in sorted((root / folder).glob("*/source.json")):
            if found.setdefault(path.parent.name, path.parent) != path.parent:
                raise ValueError(f"case {path.parent.name} is in two folders of the catalogue")
    return found


def plan(projects: int, *, discovery: bool, wide: bool, bounded_reader: bool) -> tuple[int, int, int]:
    if not projects:
        raise ValueError("no pinned cases in the checkout")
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
    catalog = set(catalogue(Path(".")))
    selected = set(filter(None, os.environ["ONLY"].split(","))) or catalog
    if unknown := selected - catalog:
        raise SystemExit(f"unknown cases: {', '.join(sorted(unknown))}")
    # Revisions that shipped this planner also shipped admission control in the corpus runner.
    groups, workers, limit = plan(len(selected), discovery=os.environ["DISCOVERY"] == "true",
                                 wide=os.environ["WIDE"] == "true",
                                 bounded_reader=Path("benchmarks/module-runtime/plan.py").is_file())
    print(f"shards={json.dumps(list(range(groups)))}")
    print(f"count={groups}")
    print(f"workers={workers}")
    print(f"job_limit={limit}")
