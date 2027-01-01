"""Parse the historical and extracted drivers without importing clients or starting a job."""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BENCHMARKS = ROOT / "benchmarks"
DRIVERS = [
    *sorted(BENCHMARKS.glob("*/modal_*.py")),
    BENCHMARKS / "codebase-explorer" / "page_scale.py",
    BENCHMARKS / "codebase-explorer" / "projection.py",
]


def test_the_scan_includes_the_drivers_used_for_offline_replay():
    assert {path.name for path in DRIVERS} >= {"modal_measure.py", "modal_corpus.py"}


@pytest.mark.parametrize("path", DRIVERS, ids=lambda path: path.relative_to(ROOT).as_posix())
def test_a_benchmark_driver_parses(path):
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
