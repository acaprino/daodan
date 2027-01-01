"""One masked batch per arm. Source and provider text stay on the worker."""
import json
from pathlib import Path
import time

import pytest

from corpus import CASES
from judgement import ORDER, excerpt, grade, live_runner, read_source
from review import guard_batch
from sites import site_snapshot
from daodan.core import delegated_tasks


def inputs(tmp_path, arm):
    from daodan.core.delegated_tasks import addresses

    rows, missing = {}, []
    # Read the mixed case first. Restore the frozen presentation order only after selection.
    for number in [8, *(n for n in ORDER if n != 8)]:
        case = CASES[number - 1]
        file, line = case["path"], case["line"]
        if arm == "annotated":
            local = excerpt(number, case, read_source(number, case))
            row = {"file": file, "line": line, "column": 1, "nth": 0,
                   "lines": [{"file": file, "line": int(i), "text": text} for i, text in local["lines"].items()]}
        else:
            manifest, _ = site_snapshot(tmp_path / str(number), number, case)
            data = addresses.given(manifest)
            hits = [s for s in data["sites"] if s["file"] == file and s["line"] == line]
            if len(hits) != 1:
                pytest.fail(f"site {number} yielded {len(hits)} questions", pytrace=False)
            row = hits[0]
        rows[number] = row
        proof = case["proof"]
        if set(proof if isinstance(proof, list) else [proof]) - {r["line"] for r in row["lines"] if r["file"] == file}:
            missing.append(number)
    result = [rows[n] for n in ORDER]
    for method, path in (("POST", "/api/orders"), ("GET", "/api/twin")):
        result.append({"file": "local.py", "line": 2, "column": 1, "nth": 0, "lines": [
            {"file": "local.py", "line": 1, "text": f'@app.route("{path}", methods=["{method}"])'},
            {"file": "local.py", "line": 2, "text": f'client.request("{method}", "http://localhost{path}")'}]})
    return {"sites": result}, missing


def test_cold_packets(tmp_path):
    from daodan.core.delegated_tasks import addresses
    for arm in ("annotated", "cold"):
        data, missing = inputs(tmp_path / arm, arm)
        assert addresses.TASK.accepts(data)
        rows = addresses.questions(data)
        print("CITED", arm, len(rows), "missing", missing, "bytes", len(json.dumps(rows).encode()))
        assert len(rows) == 22


@pytest.mark.live_llm
@pytest.mark.parametrize("arm", ["annotated", "cold"])
def test_cited(tmp_path, monkeypatch, live_runner, arm):
    from daodan.core.delegated_tasks import addresses
    monkeypatch.syspath_prepend(Path(__file__).resolve().parents[2] / "tests")
    import llm_gateway
    if not llm_gateway.live_enabled():
        pytest.fail("Janura key unavailable")
    data, missing = inputs(tmp_path, arm)
    profile = llm_gateway.BENCH_PROFILE
    engine = llm_gateway.remote_engine(profile, seconds=300, data_dir=tmp_path / "profiles")
    metrics = {"profile": profile, "arm": arm, "missing_lines": missing}
    guard_batch(monkeypatch, addresses.questions(data), metrics)
    started = time.monotonic()
    record = delegated_tasks.run(addresses.TASK, data, engine)
    metrics.update(ms=round(1000 * (time.monotonic() - started)), state=record["state"],
                   gaps=[gap["kind"] for gap in record["gaps"]])
    print("CITED", json.dumps(metrics), flush=True)
    assert metrics["calls"] == 1 and record["state"] == "ran"
    answers = {r["site"]: r for r in record["output"]["proposals"]}
    scores = grade([r for i, r in answers.items() if i <= 20])
    scores["internal"] = [i for i, (method, path) in enumerate((("POST", "/api/orders"), ("GET", "/api/twin")), 21)
                          if i in answers and answers[i]["target"] == "internal" and answers[i]["method"] == method
                          and answers[i]["path"] == path]
    print("SCORES", arm, json.dumps(scores), flush=True)
