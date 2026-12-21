"""Compare the projection change in one Modal process on the reference views.

    modal run benchmarks/codebase-explorer/modal_projection.py --out benchmarks/codebase-explorer/results/projection.json
"""
import gc
import importlib
import json
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

import modal

REVISIONS = {"before": "72cb979cadb793e80e10b5b5c856c4ece101ec18", "after": "6477fdd87c2ad54f14c0bb807bf24eaeb201a793"}
ROUNDS = 20
CPU, MEMORY = 2, 4096

if modal.is_local():
    ROOT = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(ROOT / "tests"))
    from modal_pytest import image
else:
    image = None

app = modal.App("daodan-projection", image=image)


def _projection(folder: Path, label: str, archive: bytes):
    path = folder / f"{label}.zip"
    path.write_bytes(archive)
    sys.path.insert(0, str(path))
    try:
        levels = importlib.import_module(f"{label}.system_levels")
        # Both revisions import this dependency by its absolute package name.
        levels.graph_algorithms = importlib.import_module(f"{label}.graph_algorithms")
        return levels._contract
    finally:
        sys.path.pop(0)


def _proofs(result: tuple, expected: set, name: str) -> dict:
    arrows, gaps = result
    assert not gaps and len(arrows) == len(expected), name
    proofs = {}
    for arrow in arrows:
        pair = arrow["from"], arrow["to"]
        assert arrow["status"] == "proved" and pair in expected and pair not in proofs, (name, pair)
        proofs[pair] = {proof["edge"] for proof in arrow["proof"]}
        assert len(proofs[pair]) == len(arrow["proof"]), (name, pair)
    return proofs


def _peak(project, visible: set, steps: list) -> int:
    gc.collect()
    tracemalloc.start()
    try:
        project(visible, steps, set())
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def _measure(projectors: dict, views: dict) -> dict:
    samples = {label: {name: [] for name in views} for label in projectors}
    for index in range(ROUNDS):
        order = list(projectors) if index % 2 == 0 else list(reversed(projectors))
        for label in order:
            project = projectors[label]
            gc.collect()
            for name, (visible, steps) in views.items():
                start = time.perf_counter_ns()
                project(visible, steps, set())
                samples[label][name].append(time.perf_counter_ns() - start)
    results = {}
    for label, timings in samples.items():
        totals = [sum(row) for row in zip(*timings.values())]
        results[label] = {
            "median_round_ms": round(statistics.median(totals) / 1e6, 3),
            "views": {name: {"median_us": round(statistics.median(ns) / 1000, 2),
                             "peak_bytes": _peak(projectors[label], *views[name])}
                      for name, ns in timings.items()},
        }
    return results


@app.function(cpu=(CPU, CPU), memory=(MEMORY, MEMORY), timeout=600)
def run(archives: dict[str, bytes]) -> dict:
    sys.path[:0] = ["/repo", "/repo/tests"]
    import networkx
    from test_map_contraction import REFERENCE_CASES, STRIDES, expected_pairs, reference_view

    views = {f"{case}/{stride}": reference_view(case, stride) for case in REFERENCE_CASES for stride in STRIDES}
    with tempfile.TemporaryDirectory() as folder:
        projectors = {key: _projection(Path(folder), key, data) for key, data in archives.items()}
        pairs = 0
        for name, (visible, steps) in views.items():
            expected = expected_pairs(visible, steps)
            before, after = [_proofs(project(visible, steps, set()), expected, name) for project in projectors.values()]
            assert before == after, name
            pairs += len(expected)
        assert len(views) == 48 and pairs == 1153
        return {"revisions": REVISIONS, "python": sys.version.split()[0], "networkx": networkx.__version__,
                "cpu": CPU, "memory_mb": MEMORY, "rounds": ROUNDS, "pairs": pairs, **_measure(projectors, views)}


@app.local_entrypoint()
def main(out: str = "") -> None:
    """Git exports source only. Both implementations load and execute inside Modal."""
    archives = {key: subprocess.check_output(
        ["git", "archive", "--format=zip", f"--prefix={key}/", f"{rev}:daodan/core",
         "__init__.py", "graph_algorithms.py", "system_levels.py"], cwd=ROOT, timeout=30)
        for key, rev in REVISIONS.items()}
    rendered = json.dumps(run.remote(archives), indent=2)
    if out:
        target = Path(out)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
