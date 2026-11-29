"""The comparison of two `modal_stack.py` runs: a name found before and missed after is a loss, the other way a gain."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import compare_stack_runs  # noqa: E402


def _fixture(missed_fw, missed_sv, ids, found=1):
    score = {m: {"expected": 2, "found": found, "missed": list(missed_fw)} for m in ("frameworks_by_name", "frameworks")}
    score["services"] = {"expected": 1, "found": found, "missed": list(missed_sv)}
    return {"score": score, "ids": list(ids)}


def test_a_name_missed_only_after_is_lost_and_one_missed_only_before_is_gained():
    before = {"fixtures": {"a": _fixture(["vue"], [], ["react"]), "b": _fixture([], ["redis"], ["redis-x"]),
                           "c": _fixture([], [], [])}}
    after = {"fixtures": {"a": _fixture([], [], ["react", "lodash"]), "b": _fixture(["django"], ["redis"], []),
                          "c": {"error": "no answer"}}}
    result = compare_stack_runs.compare(before, after)
    assert result["lost"] == {"b": {"frameworks_by_name": ["django"], "frameworks": ["django"]}}
    assert result["gained"] == {"a": {"frameworks_by_name": ["vue"], "frameworks": ["vue"]}}
    assert (result["new_ids"], result["gone_ids"]) == ({"a": ["lodash"]}, {"b": ["redis-x"]})
    assert result["fixtures"]["both_scored"] == 2 and result["fixtures"]["errors_after"] == ["c"]
    assert result["totals"]["services"] == {"expected": 2, "found_before": 2, "found_after": 2}
