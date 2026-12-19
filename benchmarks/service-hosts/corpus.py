"""One annotated site per pinned public project. Run on Modal (`tests/modal_pytest.py`), never in the LLM worker."""
import json
from pathlib import Path

import pytest

CASES = json.loads(Path(__file__).with_name("cases.json").read_bytes())
PIN = "1.27.6-daodan.15"
# Expected omissions, independent of the labels. Revalidate every coordinate before a live replay.
MISSED = {8, 14, 15}


@pytest.mark.parametrize("case", CASES, ids=[c["repo"] for c in CASES])
def test_site(tmp_path, case):
    from daodan.core import file_inventory, service_registry, stack_recognition
    from daodan.core.indexers import runtime
    from daodan.core.snapshot_store import open_snapshot
    from measure import fetch_sources, read_once

    project = tmp_path / "input"
    project.mkdir()
    fetch_sources(project, case["repo"], case["commit"])
    # Stack recognition reads the first snapshot write. No semantic reading of unrelated files is needed.
    manifest = tmp_path / "inventory.sqlite"
    header = file_inventory.write(project, manifest)
    with open_snapshot(manifest) as store:
        files = {path for path, _ in store.iter_listed()}
    assert case["path"] in files
    assert not service_registry._is_excluded(case["path"], stack_recognition._left_out(header))
    record = read_once(manifest, runtime.node(project) / "node")
    assert record["version"] == PIN
    assert not {"host_contract_missing", "evidence_malformed", "checker_failed"}.intersection(record["gaps"])
    assert case["path"] not in record["unreadable"]
    site = [case[key] for key in ("tech", "host", "path", "line")]
    actual = [["literal", *s] for s in record["sites"] if s[-2:] == site[-2:]]
    actual += [h for h in record["hints"] if h[-2:] == site[-2:]]
    print("HOST-CASE", case["repo"], len(files), record["ms"], record["node_kib"], len(record["sites"]),
          len(record["hints"]), actual[0][0] if actual else "missing", flush=True)
    assert actual == ([] if CASES.index(case) + 1 in MISSED else [[case["basis"], *site]])
