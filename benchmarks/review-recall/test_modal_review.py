"""The launcher's validity check (`map_use`, `as_claimed`) on a hand-made prepared review and stream, without Modal.

    python -m pytest benchmarks/review-recall -q
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import types
from pathlib import Path


class Anything(types.ModuleType):
    """Stands for `modal`: the launcher builds its image and app at import, and this test calls neither."""

    def __getattr__(self, name):
        return self

    def __call__(self, *args, **kwargs):
        return self


sys.modules.setdefault("modal", Anything("modal"))
SPEC = importlib.util.spec_from_file_location("review_recall_launcher", Path(__file__).with_name("modal_review.py"))
launcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher)

DOCUMENTS = [".daodan/map/runs/review/02-interfaces.md", ".daodan/map/runs/review/05-risks.md"]


def prepared(root: Path, bound: bool) -> dict:
    listed = [{"path": path, "sha256": "0" * 64, "bytes": 64} for path in DOCUMENTS]
    jobs = [{"job_id": f"job-0{n}", "input_mode": "independent", "paths": [f"app/{n}.py"],
             "output_path": f".team-review/jobs/job-0{n}.json", **({"map": listed} if bound else {})} for n in (1, 2)]
    jobs.append({"job_id": "job-03", "input_mode": "verification", "output_path": ".team-review/jobs/job-03.md"})
    return {"schema": launcher.PREPARED, "coverage": {"root": root.as_posix()}, "jobs": jobs,
            "map": {"run_id": "review", "recommendation": "none", "documents": listed} if bound else None}


def stream(path: Path, calls: list[tuple[str, str, str]]) -> Path:
    """One event per call: (the worker's starting call, the tool, the file it names)."""
    path.write_text("".join(json.dumps({"type": "assistant", "parent_tool_use_id": worker, "message": {"content": [
        {"type": "tool_use", "name": tool, "input": {"file_path": target}}]}}) + "\n"
        for worker, tool, target in calls), encoding="utf-8")
    return path


def test_b_counts_the_workers_that_read_every_document_and_a_skipped_read_leaves_it_valid(tmp_path):
    root = tmp_path / "project"
    both = [("w1", "Read", str(root / path)) for path in DOCUMENTS] + [("w2", "Read", DOCUMENTS[0])]
    calls = both + [("w1", "Write", str(root / ".team-review/jobs/job-01.json")),
                    ("w2", "Write", ".team-review/jobs/job-02.json"),
                    ("v1", "Read", DOCUMENTS[1]), ("v1", "Write", str(root / ".team-review/jobs/job-03.md"))]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", calls), prepared(root, bound=True))
    assert (use["discovery_workers"], use["map_reads"]) == (2, 3)
    # The verifier's read of 05-risks.md stands for no discovery worker; a skipped read is an outcome, not a mismatch.
    assert [job["unread"] for job in use["jobs"]] == [{}, {"w2": [DOCUMENTS[1]]}]
    assert (use["map_read_rate"], launcher.as_claimed("B", use)) == (0.5, [])
    calls.insert(0, ("w2", "Read", str(root / DOCUMENTS[1])))
    assert launcher.map_use(stream(tmp_path / "review.jsonl", calls), prepared(root, bound=True))["map_read_rate"] == 1


def test_b_refuses_a_job_without_the_map_and_a_review_without_a_prepared_record(tmp_path):
    root = tmp_path / "project"
    record = prepared(root, bound=True)
    del record["jobs"][1]["map"]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", []), record)
    # No worker wrote job-01's result: the review's outcome, left to the coverage, with no rate to give.
    assert (launcher.as_claimed("B", use), use["map_read_rate"]) == (["job-02 carries no map"], None)
    assert launcher.as_claimed("B", launcher.map_use(stream(tmp_path / "review.jsonl", []), None)) == [
        "no prepared review was written after the review started"]


def test_a_refuses_a_bound_map_and_a_discovery_workers_read_of_the_mirror_but_not_a_verifiers(tmp_path):
    root = tmp_path / "project"
    calls = [("v1", "Read", str(root / ".daodan/map/05-risks.md")), ("w1", "Write", ".team-review/jobs/job-01.json")]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", calls), prepared(root, bound=False))
    assert launcher.as_claimed("A", use) == []
    calls.append(("w1", "Read", ".daodan/map/05-risks.md"))
    use = launcher.map_use(stream(tmp_path / "review.jsonl", calls), prepared(root, bound=False))
    assert launcher.as_claimed("A", use) == ["discovery workers read the map 1 times"]
    use = launcher.map_use(stream(tmp_path / "review.jsonl", []), prepared(root, bound=True))
    assert launcher.as_claimed("A", use) == ["the bind bound map run review"]


def test_the_prepared_review_is_the_newest_file_of_its_schema_written_after_the_start(tmp_path):
    def write(name: str, payload: dict, when: float) -> None:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding="utf-8")
        os.utime(path, (when, when))

    write("old/PREPARED-REVIEW.json", {"schema": launcher.PREPARED, "jobs": "before"}, 100)
    write("rv/prepared.json", {"schema": launcher.PREPARED, "jobs": "first"}, 300)
    write("rv/again.json", {"schema": launcher.PREPARED, "jobs": "second"}, 400)
    write("rv/ROSTER.json", {"schema": "daodan/review-roster/v1"}, 500)
    assert launcher.prepared_review((tmp_path,), 200)["jobs"] == "second"
    assert launcher.prepared_review((tmp_path,), 600) is None
