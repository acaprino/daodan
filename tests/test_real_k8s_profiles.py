"""Render pinned upstream Kubernetes profiles offline in Daodan's engine (Skaffold, Kustomize, Helm) and tie what they
deploy to the modules Step 4 derives.

    modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_k8s_profiles.py -q" \
        --report benchmarks/tool-coverage/results/k8s-profiles.json
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil

import pytest

from daodan.core import container_runner, module_derive, premap, profile_flows, snapshot
from daodan.core.premap import profiles
from daodan.core.snapshot_store import open_snapshot
from real_build_tools import checkout, report


pytestmark = pytest.mark.skipif(os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1",
                                reason="requires Daodan's container engine on Modal")
ANTHOS = ("GoogleCloudPlatform/bank-of-anthos", "db35fea9fd090150e2398106aadb475576f80d94")
SKAFFOLD = ("GoogleContainerTools/skaffold", "d915e113210eb7590ccbc8363aeab38053172ab3")  # v2.25.0
LINKERD = ("linkerd/linkerd2", "1ea6b271718f90182bdf747490895784988e980e")  # stable-2.14.10
ECK = ("elastic/cloud-on-k8s", "fea1947f389ea80d6d65986a2659987438afec2d")  # v2.16.0


def _rendered(tmp_path: Path, repository: str, commit: str, keep: tuple[str, ...] = (),
              example: str = "") -> tuple[Path, Path, dict]:
    """The project (the checkout, only its `keep` folders copied with their layout, or its `example` folder as a
    project of its own) and its `profiles` record."""
    project = tmp_path / "project"
    if keep or example:
        checkout(tmp_path / "checkout", repository, commit)
        for folder in keep:
            shutil.copytree(tmp_path / "checkout" / folder, project / folder)
        if example:
            shutil.copytree(tmp_path / "checkout" / example, project)
    else:
        checkout(project, repository, commit)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(profiles,), runner=container_runner.runner(manifest))
    return project, manifest, record


def _deployments(manifest: Path, record: dict, tool: str) -> dict[str, dict]:
    """Each `tool` profile's deployment, tied to the modules `module_derive` finds in the same snapshot."""
    with open_snapshot(manifest) as store:
        modules = module_derive.derive(store, edges=False)["modules"]
    ref_of = {module["id"]: module["id"] for module in modules}
    return {row["profile"]: profile_flows.deployment(row, modules, ref_of)
            for row in record.get("profiles") or () if row["tool"] == tool}


def _gaps(record: dict) -> str:
    return json.dumps([gap for gap in record.get("gaps") or () if gap["kind"] != "no_analyzer"])[-2400:]


def test_skaffold_renders_each_profile_and_ties_its_artifacts_to_the_modules_that_build_them(tmp_path):
    """bank-of-anthos: `development` needs a secret the user generates (a gap); `production` and `staging` render,
    and the artifacts built from a Dockerfile, and the workloads running them, are tied to their modules."""
    _, manifest, record = _rendered(tmp_path, *ANTHOS)
    deployed = _deployments(manifest, record, "skaffold")
    tied = {name: {item["image"]: item["module"] for item in found.get("artifacts") or () if item.get("module")}
            for name, found in deployed.items()}
    running = {name: {item["name"]: item["module"] for item in found.get("workloads") or () if item.get("module")}
               for name, found in deployed.items()}
    wanted = {"contacts": "contacts", "frontend": "frontend", "userservice": "userservice"}
    failed = [gap["detail"][:120] for gap in record.get("gaps") or () if gap["kind"] == "model_failed"
              and "skaffold profile development" in gap.get("detail", "")]
    ok = {"default", "production", "staging"} <= set(deployed) and all(
        wanted.items() <= tied[name].items() and wanted.items() <= running[name].items()
        for name in ("production", "staging"))
    report("skaffold", *ANTHOS, "render", ["skaffold", "render", "-p", "<profile>", "&&", "skaffold", "diagnose"],
           returncode=0 if ok else None, verified=ok,
           evidence=f"profiles {sorted(deployed)}; production artifacts tied {tied['production']}, workloads tied "
                    f"{running['production']}; services {[s['name'] for s in deployed['production']['services']]}; "
                    f"development: {failed}" if ok else "",
           gap="" if ok else _gaps(record) + json.dumps(deployed)[-1200:])
    assert ok, (deployed, record.get("gaps"))


def test_skaffold_without_profiles_renders_its_base_configuration(tmp_path):
    _, manifest, record = _rendered(tmp_path, *SKAFFOLD, example="examples/getting-started")
    deployed = _deployments(manifest, record, "skaffold")
    [row] = [row for row in record.get("profiles") or () if row["tool"] == "skaffold"] or [None]
    ok = bool(row) and row["profile"] == "default" and row["units"] == ["getting-started"] and [
        item["image"] for item in deployed["default"].get("artifacts") or ()] == ["skaffold-example"]
    report("skaffold", *SKAFFOLD, "render", ["skaffold", "render", "&&", "skaffold", "diagnose"],
           cwd="examples/getting-started", returncode=0 if ok else None, verified=ok,
           evidence=f"no profiles: base rendered, units {row['units']}, artifacts {deployed['default']['artifacts']}"
           if ok else "", gap="" if ok else _gaps(record))
    assert ok, (row, record.get("gaps"))


def test_kustomize_overlays_give_ports_and_the_workloads_each_service_selects(tmp_path):
    _, _, record = _rendered(tmp_path, *ANTHOS)
    rows = [row for row in record.get("profiles") or () if row["tool"] == "kustomize"]
    served = [row for row in rows if (row.get("config") or {}).get("service_targets")]
    opened = [row for row in served if row["config"].get("ports")]
    ok = len(served) >= 10 and len(opened) >= 3
    sample = opened[0] if opened else {}
    report("kustomize", *ANTHOS, "render", ["kustomize", "build", "<overlay>"], returncode=0 if ok else None,
           verified=ok, evidence=f"{len(rows)} overlays rendered, {len(served)} with Service targets, {len(opened)} also "
                                 f"with container ports; {sample['declared_in']}: ports {sample['config']['ports']}, "
                                 f"Service ports {sample['config']['service_ports']}, targets "
                                 f"{sample['config']['service_targets']}" if ok else "", gap="" if ok else _gaps(record))
    assert ok, ([row["declared_in"] for row in rows], record.get("gaps"))


def test_helm_builds_local_subcharts_offline_and_reads_values_overlays(tmp_path):
    _, _, record = _rendered(tmp_path, *LINKERD, keep=("charts", "viz/charts"))
    missing = [gap for gap in record.get("gaps") or () if "missing in charts/ directory" in gap.get("detail", "")]
    rows = {row["profile"]: row for row in record.get("profiles") or () if row["tool"] == "helm"}
    ok = not missing and "linkerd-viz:default" in rows and "linkerd-viz:ha" in rows
    report("helm", *LINKERD, "render", ["helm", "dependency", "build", "--skip-refresh", "&&", "helm", "template"],
           cwd="charts, viz/charts", returncode=0 if ok else None, verified=ok,
           evidence=f"file:// subcharts built offline; rendered {sorted(rows)}; linkerd-viz ports "
                    f"{rows['linkerd-viz:default']['config'].get('ports')}" if ok else "",
           gap="" if ok else _gaps(record))
    assert ok, (sorted(rows), missing)


def test_helm_gives_container_and_service_ports(tmp_path):
    _, _, record = _rendered(tmp_path, *ECK, keep=("deploy",))
    rows = {row["profile"]: row for row in record.get("profiles") or () if row["tool"] == "helm"}
    config = (rows.get("eck-operator:default") or {}).get("config") or {}
    ok = config.get("ports") == {"elastic-operator": [9443]} and config.get("service_targets") == {
        "elastic-operator-webhook": ["elastic-operator"]}
    report("helm", *ECK, "render", ["helm", "template", "daodan", "deploy/eck-operator"], cwd="deploy",
           returncode=0 if ok else None, verified=ok,
           evidence=f"eck-operator: ports {config['ports']}, Service ports {config.get('service_ports')}, "
                    f"targets {config['service_targets']}" if ok else "", gap="" if ok else _gaps(record))
    assert ok, (sorted(rows), config)
