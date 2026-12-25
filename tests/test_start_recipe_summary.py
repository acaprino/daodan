"""The summary of the recorded attempts (`benchmarks/start-recipe/summary.py`)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "benchmarks/start-recipe/summary.py"
spec = importlib.util.spec_from_file_location("start_recipe_summary", SCRIPT)
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)


def attempt(number: int, state: str, reasons=(), ended: dict | None = None) -> list[dict]:
    rows = [{"event": "predicted", "attempt": f"a{number}", "state": state, "reasons": [{"kind": one} for one in reasons]}]
    if ended is not None:
        rows.append({"event": "ended", "attempt": f"a{number}", "causes": [], "environment": [], "reused": False,
                     "stopped_at": None, **ended})
    return rows


def failed(stopped_at: str, cause: str, *environment: str) -> dict:
    return {"state": "not_started", "stopped_at": stopped_at, "causes": [cause], "environment": list(environment)}


SHOP = [
    *attempt(1, "ready", ended={"state": "ready"}),
    *attempt(2, "to_verify", ["image_port", "variable_not_selected"], failed("build", "image_port_missing")),
    *attempt(3, "to_verify", ["variable_not_selected"], failed("launch", "app_not_started")),
    *attempt(4, "to_verify", ["process_port"], {"state": "not_verified", "stopped_at": "verification"}),
    *attempt(5, "incomplete", ["build_command_missing"], failed("plan", "build_command_missing")),
    *attempt(6, "ready"),  # interrupted
    *attempt(7, "ready", ended={"state": "ready", "reused": True}),
]
CAFE = [
    *attempt(1, "to_verify", ["image_port"], failed("build", "image_build_failed", "host_unreachable")),
    *attempt(2, "to_verify", ["process_port"], {"state": "gap"}),
    *attempt(3, "to_verify", ["image_port"], failed("launch", "app_not_started")),
]


def test_each_attempt_counts_once_in_the_matrix_and_once_under_each_reason():
    found = summary.summary({"shop": SHOP, "cafe": CAFE})
    assert found["attempts"] == [9, 2] and found["reused"] == [1, 1]
    assert found["interrupted"] == [1, 1] and found["refused"] == [1, 1]
    assert found["matrix"] == {
        "ready": {"started": [1, 1], "failed": [0, 0], "inconclusive": [1, 1]},
        "to_verify": {"started": [1, 1], "failed": [4, 2], "inconclusive": [1, 1]},
        "incomplete": {"started": [0, 0], "failed": [1, 1], "inconclusive": [0, 0]},
    }
    said = {kind: {one: figure[0] for one, figure in row.items() if figure[0]} for kind, row in found["reasons"].items()}
    assert said == {
        "image_port": {"stopped by it": 1, "external cause": 1, "another cause": 1},
        "variable_not_selected": {"another cause": 1, "unknown": 1},
        "process_port": {"started": 1, "inconclusive": 1},
        "build_command_missing": {"stopped by it": 1},
    }
    assert sum(row[-2] for row in found["causes"]) == 5
    printed = summary.text(found)
    assert "- to verify: 6 of 9, 67%" in printed and "| to_verify | 1 (1) | 4 (2) | 1 (1) |" in printed


def test_it_reads_a_record_and_a_corpus_report_and_prints_an_empty_one(tmp_path):
    record, report = tmp_path / "attempts.jsonl", tmp_path / "report.json"
    record.write_text("".join(json.dumps(row) + "\n" for row in SHOP), encoding="utf-8")
    report.write_text(json.dumps({"projects": {"cafe": {"attempts": CAFE}, "old": {}}}), encoding="utf-8")
    assert summary.read([f"shop={record}", str(report)]) == {"shop": SHOP, "cafe": CAFE, "old": []}
    assert "- to verify: 0 of 0" in summary.text(summary.summary({}))
