"""Exercise uv's frozen export and tree on pinned project manifests in Kiri."""
from __future__ import annotations

import json
import os
import subprocess
import tomllib

from packaging.utils import canonicalize_name
import pytest

from daodan.core import container_runner, egress, modules, premap, snapshot
from real_build_tools import checkout_source


@pytest.mark.skipif(os.getenv("DAODAN_UV_PATHS_SMOKE") != "1", reason="set DAODAN_UV_PATHS_SMOKE=1 to run a real container")
@pytest.mark.parametrize("repo, commit, caller, target, other", [
    ("polarsource/polar", "ee8e1c01492eeeb6bd773d35a51a01ed53e613dc",
     "sdk/e2e", "sdk/python", "sdk/generator/python/template"),
    ("dagster-io/dagster", "c3dc062102f203f52053d742a557c301b6adcb9c",
     "ty/airflow", "python_modules/libraries/dagster-airlift/kitchen-sink",
     "examples/experimental/dagster-airlift/examples/kitchen-sink"),
])
def test_real_kiri_uv_local_dependency_with_a_namesake(tmp_path, repo, commit, caller, target, other):
    """Keep only the three manifests and the caller's lock. Inventory both same-name targets."""
    checkout, project = tmp_path / "checkout", tmp_path / "project"
    checkout_source(checkout, {"repo": f"https://github.com/{repo}", "commit": commit})
    names = {}
    for folder in (caller, target, other):
        (project / folder).mkdir(parents=True)
        for name in (("pyproject.toml", "uv.lock") if folder == caller else ("pyproject.toml",)):
            content = subprocess.check_output(["git", "cat-file", "blob", f"{commit}:{folder}/{name}"],
                                              cwd=checkout, timeout=30)
            (project / folder / name).write_bytes(content)
        doc = tomllib.loads((project / folder / "pyproject.toml").read_text(encoding="utf-8"))
        names[folder] = canonicalize_name(doc["project"]["name"])
    assert names[target] == names[other] != names[caller]

    manifest = tmp_path / "map/manifest.sqlite"
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        record = premap.write(manifest, sources=(premap.module_graph, premap.python_build, premap.uv),
                              runner=container_runner.runner(manifest))
        answers = egress.answered(str(project))
    graph = modules.sync_with_premap(manifest, record)
    roots = {m["id"]: m["members"][0]["path"] for m in graph["modules"] if m["provenance"] == "build"}
    deps = sorted(roots[e["target"]] for e in graph["edges"]
                  if e["kind"] == "declares" and roots.get(e["source"]) == caller)
    matching = sorted(u["root"] for u in record["units"] if u.get("name") == names[target])
    local = [u for u in record["units"] if u["root"] == caller]
    print("UV_PATH " + json.dumps({"repo": repo, "commit": commit, "caller": caller, "name": names[target],
                                   "candidates": matching,
                                   "tree": bool(local and names[target] in local[0]["depends_on"]),
                                   "links": deps, "network": answers,
                                   "gaps": sorted({g["kind"] for g in record["gaps"]})}))
    assert {caller, target, other} <= set(roots.values())
    assert matching == sorted([target, other])
    assert local and names[target] in local[0]["depends_on"]
    assert target in deps and other not in deps
