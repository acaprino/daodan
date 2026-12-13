"""One annotated site per pinned public project. Run through modal.yml, never in the LLM worker."""
import json
from pathlib import Path

import pytest

CASES = json.loads(Path(__file__).with_name("cases.json").read_bytes())
MISSED = set()


@pytest.mark.parametrize("case", CASES, ids=[c["repo"] for c in CASES])
def test_site(tmp_path, case):
    from daodan.core import snapshot
    from daodan.core.indexers import runtime
    from daodan.core.snapshot_store import open_snapshot
    from measure import fetch_sources, read_once

    project = tmp_path / "input"
    project.mkdir()
    fetch_sources(project, case["repo"], case["commit"])
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        files = {path for path, _ in store.iter_listed()}
    assert case["path"] in files
    record = read_once(manifest, runtime.node(project) / "node")
    assert not {"host_contract_missing", "evidence_malformed", "checker_failed"}.intersection(record["gaps"])
    assert case["path"] not in record["unreadable"]
    site = [case[key] for key in ("tech", "host", "path", "line")]
    actual = [["literal", *s] for s in record["sites"] if s[-2:] == site[-2:]]
    actual += [h for h in record["hints"] if h[-2:] == site[-2:]]
    print("HOST-CASE", case["repo"], len(files), record["ms"], record["node_kib"], len(record["sites"]),
          len(record["hints"]), actual[0][0] if actual else "missing", flush=True)
    assert actual == ([] if CASES.index(case) + 1 in MISSED else [[case["basis"], *site]])
