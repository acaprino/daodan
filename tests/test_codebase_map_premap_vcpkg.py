"""The vcpkg source of the pre-map: `vcpkg.json` read as the JSON it is, never run.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_premap_vcpkg.py
"""
from __future__ import annotations

import json

from daodan.core import premap, snapshot
from daodan.core.premap import vcpkg

MANIFEST = {"name": "imgtool", "version": "0.4.0",
            "dependencies": ["fmt", {"name": "zlib", "version>=": "1.3.1"},
                             {"name": "openssl", "features": ["tools"]}, {"host": True}],
            "overrides": [{"name": "fmt", "version": "10.1.1"}, {"name": "absent", "version-semver": "1.0.0"}],
            "builtin-baseline": "01f602195983451bc83e72f4214af2cbc495aa94"}


def test_each_dependency_is_declared_with_the_version_its_override_or_its_minimum_writes():
    assert vcpkg.declared(json.dumps(MANIFEST)) == [("fmt", "10.1.1"), ("zlib", "1.3.1"), ("openssl", None)]
    assert vcpkg.declared('{"name": "empty"}') == []


def test_the_packages_of_every_manifest_are_facts_and_one_that_is_no_json_is_a_gap(tmp_path):
    project = tmp_path / "proj"
    (project / "tools").mkdir(parents=True)
    (project / "vcpkg.json").write_text(json.dumps(MANIFEST), encoding="utf-8")
    (project / "tools" / "vcpkg.json").write_text("[1, 2]", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(vcpkg,), runner=lambda commands: [])
    assert sorted((p["name"], p.get("version"), p["declared_in"]) for p in record["packages"]) == [
        ("fmt", "10.1.1", "vcpkg.json"), ("openssl", None, "vcpkg.json"), ("zlib", "1.3.1", "vcpkg.json")]
    assert {p["ecosystem"] for p in record["packages"]} == {"vcpkg"}
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert gap["path"] == "tools/vcpkg.json"
