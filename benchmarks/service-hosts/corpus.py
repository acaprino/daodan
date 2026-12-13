"""One annotated site per pinned public project. Run through modal.yml, never in the LLM worker."""
import json
from pathlib import Path

import pytest

CASES = json.loads(Path(__file__).with_name("cases.json").read_bytes())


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
    site = [case[key] for key in ("tech", "host", "path", "line")]
    literal = site in record["sites"]
    hint = [case["basis"], *site] in record["hints"]
    print("HOST-CASE", case["repo"], len(files), record["ms"], record["node_kib"], len(record["sites"]),
          len(record["hints"]), "literal" if literal else case["basis"] if hint else "missing", flush=True)
    assert literal == (case["basis"] == "literal")
    assert hint == (case["basis"] != "literal")
