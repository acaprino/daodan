"""I1: check reviewed coordinates and keep the shipped scanner's evidence as a separate control."""
import hashlib
import json
import shutil

import pytest

from corpus import CASES
from judgement import read_source
from measure import BASELINE, EXPECTED, read_once, sample
from daodan.core import file_inventory, pipeline, premap, snapshot


def test_evidence_scoring():
    case = {"path": "api.py", "line": 10, "proof": [8, 40], "proof_hosts": ["a.example", "b.example"]}
    site = {"line": 10, "end_line": 10, "pattern": "https://${}/x",
            "parts": [[{"file": "other.py", "line": 8}, {"file": "api.py", "line": 40}]]}
    assert evidence(case, [site], "https://a.example/x") == ("unanswered", "wrong", False, False, True)
    assert evidence(case, [site, site], None)[:2] == ("ambiguous", "ambiguous")
    assert evidence(case, [dict(site, pattern=None)], "https://a.example/x")[:2] == ("withheld", "withheld")
    assert evidence(dict(case, proof=10, proof_hosts=["a.example"]), [dict(site, pattern="https://a.example/${}")],
                    None) == ("exact", "unanswered", True, True, True)


@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_candidate(tmp_path, number):
    from daodan.core import address_sites

    case = CASES[number - 1]
    project = tmp_path / "input"
    source = project / case["path"]
    source.parent.mkdir(parents=True)
    source.write_text(read_source(number, case), encoding="utf-8", newline="")

    manifest = tmp_path / "out/manifest.sqlite"
    snapshot.read_project(project, manifest)
    digest = premap.write(manifest)["binding"]["inventory_digest"]
    result = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points", fast_scan=True)
    assert "failed" not in result["find_entry_points"]
    record = address_sites.for_inventory(manifest, digest)
    hit = any(site["file"] == case["path"] and site["line"] <= case["line"] <= site["end_line"]
              for site in record["sites"])
    print("I1", number, "hit", hit, "candidates", len(record["sites"]), "gaps", len(record["gaps"]))
    assert hit


@pytest.mark.parametrize("name", ["literals", *BASELINE])
def test_scanner(tmp_path, name):
    project = tmp_path / "input"
    project.mkdir()
    sample(name, project)
    manifest = tmp_path / "inventory.sqlite"
    file_inventory.write(project, manifest)
    reading = read_once(manifest, shutil.which("node"))
    sites = reading["sites"]
    digest = hashlib.sha256(json.dumps(sites).encode()).hexdigest()
    print("SCANNER", reading["version"], name, "sites", len(sites), "digest", digest)
    assert not {"host_contract_missing", "checker_failed"}.intersection(reading["gaps"])
    if name == "literals":
        assert sites == sorted(["telegram", "api.telegram.org", path, line] for path, line in EXPECTED)
    else:
        assert digest == BASELINE[name]
