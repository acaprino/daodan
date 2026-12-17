"""Negative controls for the pinned benchmark. No browser, model or application."""
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import convertx_probe as probe  # noqa: E402


def test_unknown_source_is_rejected_before_extraction_or_launch(tmp_path, monkeypatch):
    launch = Mock()
    monkeypatch.setattr(probe.container, "run_in_container", launch)
    archive = tmp_path / "source.tgz"
    archive.write_bytes(b"unexpected archive")
    with pytest.raises(ValueError, match="Unexpected ConvertX"):
        probe.run(archive, "script")
    launch.assert_not_called()


@pytest.mark.parametrize("fault", ["navigation", "count", "missing", "extra", "wrong_action", "replay", "unclosed"])
def test_visible_success_alone_does_not_prove_coverage(fault):
    origin = "http://localhost:3000"
    calls = [{"source": path, "line": line, "count": 1} for path, line in probe.LOCATIONS]
    link = {"state": "pressed", "role": "link", "name": "History", "navigated": origin + "/history"}
    checkbox = {"state": "pressed", "role": "checkbox", "name": "Select all", "calls": calls[1:]}
    form = {"state": "pressed", "role": "button", "calls": calls[:1], "revealed": [link, checkbox],
            "arrival": {"login": False, "controls": [{"role": "link", "name": "History"}]}}
    report = {"origin": origin, "pages": [{"controls": [form]}], "totals": {"failed": 0, "pressed": 3},
              "visits": {"opened": 3, "closed": 3}}
    proof = {"history": True, "selected": True, "users": 1, "jobs": 1, "file_names": 0}
    assert probe.evidence(report, proof, "native")["verified"]
    if fault == "navigation":
        checkbox["navigated"] = link["navigated"]
    elif fault == "count":
        calls[-1]["count"] = 0
    elif fault == "missing":
        checkbox["calls"].pop()
    elif fault == "extra":
        checkbox["calls"].append({"source": "/private", "line": 2, "count": 1})
    elif fault == "wrong_action":
        link["calls"] = [checkbox["calls"].pop()]
    elif fault == "replay":
        proof["users"] = 2
    else:
        report["visits"]["closed"] -= 1
    result = probe.evidence(report, proof, "native")
    assert not result["verified"] and "/private" not in str(result)
