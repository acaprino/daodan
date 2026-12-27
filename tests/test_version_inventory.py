"""The inventory of the technologies to review by version (`benchmarks/tool-coverage/version_inventory.py`): each ID of the catalogue
and each registered integration has one destination, and one without it stops the script.

The rules of the bundled Stack Analyzer are written here for a few IDs: the whole export starts Daodan's Node.
"""
import importlib.util
import json
from pathlib import Path
import sys

import pytest

from daodan.core import versions

BENCH = Path(__file__).resolve().parents[1] / "benchmarks/tool-coverage"
sys.path.insert(0, str(BENCH))
spec = importlib.util.spec_from_file_location("version_inventory", BENCH / "version_inventory.py")
inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inventory)
CASES = json.loads(inventory.CASES.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def rules():
    """One rule for each ID the registry says a rule recognizes: what the export would give, with the dependencies of three."""
    given = {"nextjs": [{"type": "npm", "name": "next"}], "stripe": [{"type": "npm", "name": "stripe"}, {"type": "ruby", "name": "stripe"}],
             "buildkite": []}
    return [{"tech": entry["id"], "name": entry["name"], "type": "tool", "dependencies": given.get(entry["id"], [])}
            for entry in inventory.catalog.service_registry.load()["entries"] if "stack-analyser" in entry["from"]]


@pytest.fixture(scope="module")
def result(rules):
    return inventory.inventory(rules, CASES)


def test_every_id_has_one_destination_and_every_integration_its_owner(result):
    rows = [row["id"] for row in result["review"]] + [ident for idents in result["excluded"].values() for ident in idents]
    assert len(rows) == len(set(rows)) == result["summary"]["ids"]
    by_id = {row["id"]: row for row in result["review"]}
    assert by_id["nextjs"]["operations"]["list-entries"] == ["next"] and by_id["nextjs"]["resolved_by"] == ["npm"]
    assert by_id["bunsh"]["operations"]["restore"] == ["bun"] and by_id["bunsh"]["resolved_by"] == ["toolchains"]
    assert by_id["stripe"]["kind"] == "client" and by_id["stripe"]["resolved_by"] == ["npm"]  # no reader resolves a gem
    assert by_id["poethepoet"]["operations"]["read-commands"] == ["_poe", "_pyproject"]  # `poe` is an AI service
    assert by_id["hatch"]["operations"]["read-commands"] == ["_hatch", "_pyproject"]
    assert by_id["pdm"]["operations"]["read-commands"] == ["_pyproject"]
    assert by_id["taskipy"]["operations"]["read-commands"] == ["_pyproject"]
    assert by_id["pipenv"]["operations"]["read-commands"] == ["_pipenv"]
    assert by_id["cargo-nextest"]["operations"]["read-model"] == ["nextest"]
    assert by_id["phpcomposer"]["operations"]["read-commands"] == ["_composer"]
    assert by_id["phpcomposer"]["operations"]["read-model"] == ["composer-scripts"]
    for proc_id in ("foreman-procfile", "honcho", "overmind"):
        assert by_id[proc_id]["operations"]["read-commands"] == ["_procfile"]
        assert by_id[proc_id]["operations"]["read-model"] == ["procfile"]
    assert "buildkite" not in by_id  # a service recognized by a file: no package, no version in the project
    assert {"vcpkg", "conan", "lerna"} <= {row["name"] for row in result["additional"]}


def test_a_new_integration_or_case_without_a_destination_stops_the_inventory(rules, monkeypatch):
    monkeypatch.delitem(inventory.ADDITIONAL, "lerna")
    with pytest.raises(ValueError, match="no destination: .*lerna"):
        inventory.inventory(rules, CASES)
    monkeypatch.undo()
    with pytest.raises(ValueError, match="no destination: case nextjss"):
        inventory.inventory(rules, {**CASES, "technologies": {"nextjss": {}}})


def test_each_case_of_the_first_group_says_what_is_expected_and_where_its_proof_is():
    """Whether the proof exists is part of the case: an empty list is a case still to run."""
    technologies = CASES["technologies"]
    assert set(technologies) == {"nodejs", "npm", "pnpm", "yarn", "bunsh", "typescript", "nextjs"}
    for ident, technology in technologies.items():
        operations = {operation["id"]: operation for operation in technology["operations"]}
        assert {boundary["operation"] for boundary in technology["boundaries"]} <= operations.keys(), ident
        for operation in operations.values():
            assert all(operation[key] for key in ("owner", "expected", "negative", "criterion", "cases")), (ident, operation["id"])
            assert (inventory.catalog.ROOT / operation["owner"]).is_file(), operation["owner"]
            for case in operation["cases"]:
                assert isinstance(case["evidence"], list) and (case.get("versions") or case["id"]), case


def test_each_measured_case_of_next_has_its_line_with_the_version_that_ran():
    """A case that cites the retained runs is one of them, on a release its version admits; the ones with a gap ran none."""
    runs = "benchmarks/tool-coverage/results/next-versions.jsonl"
    lines = {row["case"]: row for row in map(json.loads, (inventory.catalog.ROOT / runs).read_text(encoding="utf-8").splitlines())}
    [routes] = [operation for operation in CASES["technologies"]["nextjs"]["operations"] if operation["id"] == "list-routes"]
    measured = [case for case in routes["cases"] if runs in case["evidence"]]
    assert measured and {case["id"] for case in measured} == lines.keys()
    for case in measured:
        [version] = [row for row in lines[case["id"]]["versions"] if row["root"] == case.get("folder", ".")]
        stopped = "routes" in {stage for _, stage, folder in case.get("gaps", ()) if folder == version["root"]}
        assert stopped == ("executed" not in version), case["id"]
        assert stopped or versions.admits("npm", case["next"], version["executed"]["version"]), case["id"]
