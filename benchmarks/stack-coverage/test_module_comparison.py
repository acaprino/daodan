"""D03.2 separates attribution, inventory admission and scanner success."""
import pytest

from module_comparison import HERE, compare, native_assignment, read
from module_tools import observe


SITE = "tests/compose.yml"
ROW = {"root": "tests", "technology": "docker", "sites": [f"{SITE}:4"], "expected": True,
       "scanner": "confirmed", "signs": [{"path": SITE}]}


def test_tool_evidence_requires_the_scanner_and_an_admitted_site():
    project = {"inventory": {SITE: False}, "excluded": {}, "checkers": []}
    negative = {**ROW, "expected": False, "signs": []}
    assert observe(project, negative) == "outside inventory"
    project["inventory"][SITE] = True
    assert observe(project, negative) == "scanner unavailable"
    project["checkers"].append({"checker": "stack-analyser", "state": "ran"})
    assert observe(project, negative) == "correct absence"
    project["excluded"][SITE] = "vendored"
    assert observe(project, {**ROW, "signs": [{"line": 2}]}) == "wrong line"
    assert observe(project, {**ROW, "signs": [{"line": 4}]}) == "found"
    assert observe(project, {**ROW, "technology": "xcode", "signs": [{"line": None}]}) == "found"
    assert observe(project, {**ROW, "signs": [{"line": None}]}, require_line=False) == "found"
    assert observe(project, {**ROW, "technology": "xcode", "signs": [{"line": None}]}, require_line=True) == "wrong line"
    package = {**ROW, "signs": [{"value": "@radix-ui/react-label", "line": None}]}
    assert observe(project, package, "@radix-ui/react-label") == "found"
    assert observe(project, package, "@radix-ui/react-tooltip") == "missing value"


def test_locked_index_is_a_service_of_its_owner_without_an_installed_version(tmp_path):
    from daodan.core import app_view, service_registry, technologies

    registry = service_registry.load()
    index = next(item for item in registry["entries"] if item["id"] == "pypi")
    site = {"sign": "file", "path": "api/uv.lock", "line": None, "value": "pypi.org",
            "strength": "declared", "source": "stack-analyser"}
    recognized = {"found": [{**index, "signs": [site]}], "ran": ["stack-analyser"],
                  "inputs_digest": "stack", "gaps": [], "checkers": []}
    owners = [{"id": name, "name": name, "kind": "python-package", "provenance": "build",
               "paths": [name], "files": [f"{name}/uv.lock"]} for name in ("api", "worker")]
    stack = technologies.derive(tmp_path / "manifest.sqlite", registry, {"packages": []},
                                recognized=recognized, inputs=("digest", "project", ".", {"modules": owners}))
    assert [m["services"] for m in stack["modules"]] == [["pypi"], []]
    rows = app_view.premap(stack, {}, {})["technologies"]
    assert [(r["name"], r["category"], r["source"], r["unit"], r["state"]) for r in rows] == [
        ("PyPI", "service", "api/uv.lock", "api", "recognized")]
    assert not rows[0].get("version")


def test_service_needs_its_own_manifest_and_evidence():
    project = {
        "state": "ran", "excluded": {},
        "units": [{"kind": "compose-service", "root": "tests", "manifest": SITE}],
        "owners": [{"id": name, "provenance": "build", "kind": "compose-service", "paths": [], "files": [file]}
                   for name, file in (("app", "compose.yml"), ("test-app", SITE))],
        "modules": [{"id": name, "evidence": {"docker": {"path": file}}}
                    for name, file in (("app", "compose.yml"), ("test-app", SITE))],
    }
    assert native_assignment(project, ROW) == {
        "assignment": "confirmed", "checked": ["test-app"], "recipients": {"test-app": {"path": SITE}}}
    project["modules"][1]["evidence"]["docker"]["path"] = "compose.yml"
    assert native_assignment(project, ROW)["assignment"] == "contradicted"
    project["units"].clear()
    assert native_assignment(project, ROW)["assignment"] == "pending"


def test_negative_needs_a_build_unit_and_available_inputs():
    row = {**ROW, "expected": False, "signs": []}
    owner = {"id": "tree", "kind": "source-tree", "paths": ["tests"], "provenance": "virtual"}
    project = {"state": "ran", "owners": [owner], "units": [], "modules": [], "excluded": {}}
    assert native_assignment(project, row)["assignment"] == "pending"
    owner["provenance"] = "build"
    assert native_assignment(project, row)["assignment"] == "confirmed"
    project["excluded"][SITE] = "documentation"
    assert native_assignment(project, row)["assignment"] == "pending"


def test_different_revisions_and_changed_expectations_cannot_be_joined():
    base = {"commit": "first", "rows": [ROW]}
    for changed in ({"commit": "other"}, {"rows": [{**ROW, "expected": False}]}):
        with pytest.raises(ValueError, match="mismatched pin or sites"):
            compare("fixture", {"base": base, "fixed": {**base, **changed}}, None)


@pytest.mark.parametrize("phase,expected", [("base", set()), ("fixed", {"mkdocs", "mkdocs-material"})])
def test_atuin_signs_on_the_saved_native_owners(tmp_path, phase, expected):
    """Replay only the attribution step. This cannot tell whether a future build would change the graph."""
    from daodan.core import technologies

    sample = read(HERE / "module-comparison.json")["projects"]["atuin"]
    owners = [{**m, "name": m["id"]} for m in sample["native"]["owners"]]
    entries = [{"id": row["technology"], "signs": row[phase]["signs"]}
               for row in sample["rows"] if row["root"] == "docs" and row[phase]["signs"]]
    recognized = {"found": entries, "ran": ["stack-analyser"], "inputs_digest": "stack", "gaps": [], "checkers": []}
    # An omitted package list requests a fresh read of a checkout. Only saved signs and owners enter this replay.
    record = technologies.derive(tmp_path / "manifest.sqlite", {"entries": []}, {"packages": []},
                                 recognized=recognized, inputs=("digest", "project", ".", {"modules": owners}))
    by_root = {tuple(m["paths"]): set(m["technologies"]) for m in record["units"]}
    assert by_root == {("docs",): expected, (".",): set()}
