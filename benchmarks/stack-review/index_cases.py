"""Freeze one indexed comparison on Windows Actions, before any model, observation or security scan."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import traceback

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "step4-baseline"), str(HERE.parents[1] / "tests")]

import baseline  # noqa: E402
from corpus import CASES, frozen, source  # noqa: E402
from discover import _answering  # noqa: E402
from real_build_tools import checkout_source  # noqa: E402


def test_complete_index_requires_every_expected_language_and_current_dependencies():
    edges = {"state": "fresh", "languages": {"python": {"state": "fresh"}}}
    assert coverage(edges, {"python"}, False) == "fresh"
    assert coverage(edges, {"python"}, True) == "partial"
    assert coverage(edges, {"python", "typescript"}, False) == "partial"
    assert coverage({**edges, "no_analyzer": {"ruby": 2}}, {"python"}, False) == "partial"
    assert coverage({**edges, "state": "stale"}, {"python"}, False) == "missing"
    assert coverage({"state": "fresh", "languages": {}}, set(), False) == "missing"


def coverage(edges: dict, expected: set[str], missing: bool) -> str:
    languages = edges.get("languages", {})
    states = {one["state"] for one in languages.values()}
    if edges["state"] in {"stale", "running", "stopped"} or not states & {"fresh", "partial"}:
        return "missing"
    if (missing or edges.get("no_analyzer") or edges["state"] != "fresh"
            or states != {"fresh"} or languages.keys() != expected):
        return "partial"
    return "fresh"


def index(manifest: Path) -> tuple[dict, list[dict]]:
    from daodan.core import egress, pipeline

    project = egress.project_of(manifest)
    asked, stop = [], threading.Event()
    answer = None

    def started(event):
        nonlocal answer
        # pipeline.run creates the analysis ID in a ContextVar. A thread started earlier sees no requests.
        if answer is None and egress.analysis_id(project):
            answer = pool.submit(copy_context().run, _answering, project, asked, stop)

    os.environ[egress.ANSWERS] = "app"
    with ThreadPoolExecutor(max_workers=1) as pool:
        try:
            # The default engine-report is for a whole pass through assembly, which this measure omits.
            steps = pipeline.run(manifest, listeners=[started], stop="link_calls", run_commands="none",
                                 report_path=manifest.with_name("index-report.json"))
        finally:
            stop.set()
        if answer is None:
            raise RuntimeError("no analysis scope for network decisions")
        answer.result()
    return steps["link_calls"], [{"host": row["host"], "reply": row["reply"]} for row in asked]


def capture(case: str, output: Path, folder: Path) -> dict:
    from daodan.core import container, engine_pass, premap, run_store, secret_mask, snapshot
    from indexed_questions import prepare

    pin = source(case)
    if pin["commit"] != frozen(case)["commit"]:
        raise ValueError("the assignment and the index require the same commit")
    container.find_engine()
    project, manifest = folder / "project", folder / "snapshot" / "manifest.sqlite"
    checkout_source(project, pin)
    snapshot.read_project(project, manifest)
    report, network = index(manifest)
    baseline.verify_stubs(manifest.parent)
    if not any(row["source"].partition("@")[0] == "stack-analyser" and row["state"] == "ran"
               for row in premap.current(manifest)["sources"]):
        raise RuntimeError("stack scan unavailable")
    edges = engine_pass.edge_state(manifest)
    _, references, missing = engine_pass.indexed_dependencies(manifest)
    expected = report.get("languages", {})
    state = coverage(edges, set(expected), missing or not report.get("available"))
    data = prepare(manifest, case)
    data = {field: data[field] for field in ("case", "commit", "A", "B", "modules")}
    data.update(index=state, network=network)
    stats = {"case": case, "index": state, "decisions": len(network),
             "languages": {lang: row["state"] for lang, row in expected.items()},
             "unserved": len(edges.get("no_analyzer", {})),
             "references": Counter(f"{row['source']}/{row['language']}" for row in references),
             "questions": {arm: sum(len(call["questions"]) for call in data[arm]["calls"]) for arm in ("A", "B")}}
    if secret_mask.tool_result({"data": data, "stats": stats}) != {"data": data, "stats": stats}:
        raise ValueError("unsafe replay withheld")
    output.parent.mkdir(parents=True, exist_ok=True)
    run_store._write_json_atomic(output, data)
    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("output", type=Path)
    parser.add_argument("--stats", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("RUNNER_OS") != "Windows":
        parser.error("requires a Windows Actions runner")
    if args.stats:
        try:
            with baseline.no_model(), tempfile.TemporaryDirectory() as work:
                stats = capture(args.case, args.output, Path(work))
        except Exception as error:  # Messages from parsers or tools can quote the project.
            stats = {"case": args.case, "error": type(error).__name__,
                     "frames": [(frame.name, frame.lineno) for frame in traceback.extract_tb(error.__traceback__)]}
        args.stats.write_text(json.dumps(stats), encoding="utf-8")
        return int("error" in stats)

    # Indexer subprocesses inherit standard handles. Only publish the checked counts to the job log.
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "counts.json"
        result = subprocess.run([sys.executable, "-B", __file__, args.case, args.output, "--stats", path],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("STACK-INDEX", path.read_text(encoding="utf-8"), flush=True)
        return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
