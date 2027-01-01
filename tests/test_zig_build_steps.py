"""Probe Zig's native build steps and their delivery to Daodan's command boxes."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest

from daodan.core import container, container_runner, modules, premap, preparation, snapshot
from daodan.core.delegated_tasks import commands as command_box
from daodan.core.delegated_tasks import module_commands, runnable
from real_build_tools import report


VERSION = "0.16.0"
ARCHIVE = f"zig-x86_64-linux-{VERSION}.tar.xz"
URL = f"https://ziglang.org/download/{VERSION}/{ARCHIVE}"
SHA256 = "70e49664a74374b48b51e6f3fdfbf437f6395d42509050588bd49abe52ba3d00"
CASES = (
    ("mitchellh/libxev", "05c89fbbb140254510fa812dce1a35c289bec4ca", {"test"}),
    ("ziglibs/ini", "d5b82337a2a61fd5c985e126ab5e8739660a0e94", {"example", "test"}),
)
NEEDS_ENGINE = pytest.mark.skipif(os.environ.get("DAODAN_ZIG_SMOKE") != "1",
                                 reason="set DAODAN_ZIG_SMOKE=1 to run a real container")


def _checkout(project: Path, repository: str, commit: str) -> None:
    project.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=project, check=True, timeout=30)
    subprocess.run(["git", "fetch", "-q", "--depth=1", f"https://github.com/{repository}.git", commit],
                   cwd=project, check=True, timeout=120)
    subprocess.run(["git", "checkout", "-q", "--detach", commit], cwd=project, check=True, timeout=30)


@NEEDS_ENGINE
@pytest.mark.parametrize(("repository", "commit", "expected"), CASES, ids=["libxev", "ini"])
def test_zig_lists_the_project_steps_without_installing_artifacts(tmp_path: Path, repository, commit, expected):
    project = tmp_path / "project"
    _checkout(project, repository, commit)
    assert (project / "build.zig").is_file()
    assert not (project / "zig-out").exists()

    tools = preparation.T
    zig = f"{tools}/{ARCHIVE.removesuffix('.tar.xz')}/zig"
    carried = f"{preparation.IN}/{ARCHIVE}"
    commands = [
        {"tool": "zig", "phase": "prepare", "argv": ["sh", "-c", f"mkdir -p {tools} && tar -xJf {carried} -C {tools}"]},
        {"tool": "zig", "argv": [zig, "version"]},
        {"tool": "zig", "argv": [zig, "build", "--list-steps"],
         "env": {"NO_COLOR": "1", "ZIG_GLOBAL_CACHE_DIR": f"{preparation.STATE}/zig-cache"}},
        {"tool": "zig", "argv": ["test", "!", "-e", "zig-out"]},
    ]
    run = container.run_commands(
        project, commands, image=container_runner.IMAGE, out_dir=tmp_path / "out",
        inputs=lambda: {carried: preparation.fetched(URL, SHA256, ARCHIVE)},
        memory=4 * 2**30, timeout=240, registries=(),
    )
    assert run["state"] == "done", run
    setup, version, listing, prefix = run["results"]
    print("ZIG_STEPS " + json.dumps({"repository": repository, "commit": commit, "version": version["stdout"].strip(),
                                     "stdout": listing["stdout"], "stderr": listing["stderr"],
                                     "returncode": listing["returncode"], "zig_out_absent": prefix["returncode"] == 0}))
    assert setup["returncode"] == version["returncode"] == listing["returncode"] == prefix["returncode"] == 0, (
        run["results"])
    assert version["stdout"].strip() == VERSION
    names = {line.split()[0] for line in listing["stdout"].splitlines() if line.startswith("  ") and line.split()}
    assert {"install", "uninstall", *expected} <= names, listing["stdout"]
    assert not (project / ".zig-cache").exists()


def test_zig_reports_missing_container_instead_of_guessing_targets(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "build.zig").write_text(
        'const std = @import("std");\npub fn build(b: *std.Build) void {\n'
        '    _ = b.step("example", "Build the example");\n}\n',
        encoding="utf-8",
    )
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.zig,))
    assert not record.get("command_files")
    assert any(gap["kind"] == "model_not_run" for gap in record["gaps"])


def test_zig_reads_the_name_column_and_reports_a_partial_listing(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "build.zig").write_text("pub fn build(_: *@import(\"std\").Build) void {}\n", encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    widest = "x" * 28
    names = ("install (default)", "uninstall", "test examples", widest, "over-" + "z" * 26, "--flag")

    def replay(queries):
        assert [query["argv"] for query in queries] == [["zig", "version"], ["zig", "build", "--list-steps"]]
        said = "".join(f"  {name:<28} Description\n" for name in names)
        return [{"returncode": 0, "stdout": version, "stderr": ""} for version in (VERSION, said)]

    record = premap.write(manifest, sources=(premap.zig,), runner=replay)
    unit, = record["units"]
    assert (unit["kind"], unit["root"], unit["manifest"]) == ("zig-package", ".", "build.zig")
    listing, = record["command_files"]
    assert listing["partial"]
    assert {node["call"][-1] for node in listing["nodes"]} == {"install", "uninstall", "test examples", widest}
    assert any(gap["kind"] == "model_partial" and gap["path"] == "build.zig" for gap in record["gaps"])


@NEEDS_ENGINE
@pytest.mark.parametrize(("case", "folder"), [(CASES[0], "."), (CASES[1], "tools/ini")],
                         ids=["libxev-root", "ini-nested"])
def test_native_zig_targets_reach_the_module_command_boxes(tmp_path, case, folder):
    repository, commit, expected = case
    project = tmp_path / "project"
    if folder == ".":
        _checkout(project, repository, commit)
    else:
        checkout = tmp_path / "checkout"
        _checkout(checkout, repository, commit)
        shutil.copytree(checkout, project / folder, ignore=shutil.ignore_patterns(".git"))

    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    assert premap.zig in premap.SOURCES
    record = premap.write(manifest, sources=(premap.module_graph, premap.zig),
                          runner=container_runner.runner(manifest))
    invocation = (Path(folder) / "build.zig").as_posix()
    listing, = [file for file in record.get("command_files", ()) if file["path"] == invocation]
    nodes = {node["name"]: node for node in listing["nodes"]}
    assert expected <= nodes.keys(), record
    for name in expected:
        node = nodes[name]
        assert (node["call"], node["root"], node["file"], node["line"], node["by"]) == (
            ["zig", "build", name], folder, invocation, None, "tool")

    graph = modules.sync_with_premap(manifest, record)
    owner, = modules.owners_of(graph, invocation)
    unit = command_box._units(graph)[owner]
    given = command_box.given(manifest)
    calls = [json.loads(line.removeprefix("CALL: ")) for line in command_box.header(given, unit).splitlines()
             if line.startswith("CALL: ")]
    assert expected <= {call["argv"][-1] for call in calls
                        if call["root"] == folder and call["declared_in"] == invocation}
    complete = {"kind": "tests", "unit": unit, "root": folder, "argv": ["zig", "build", "test"],
                "source": "project", "declared_in": invocation, "has": None, "port": None}
    invented = {**complete, "argv": ["zig", "build", "invented"]}
    checked, _ = command_box.check(given, {"commands": [complete, invented], "gaps": []}, command_box.project(project))
    assert checked["commands"] == [complete]
    row, = [row for row in runnable.given(manifest)["modules"] if row["unit"] == unit]
    assert expected <= set(row["commands"])
    with module_commands.prepared(manifest) as (prepared, _):
        citable = prepared["modules"][unit]["nodes"]
        for name in expected:
            target = citable[f"{invocation}:{name}"]
            assert (target["root"], target["call"], target["declared_in"]) == (
                folder, ["zig", "build", name], invocation)
    assert not (project / folder / ".zig-cache").exists()
    assert not (project / folder / "zig-out").exists()

    target = citable[f"{invocation}:test"]
    run = container_runner.runner(manifest)

    def execute(*options):
        argv = [*target["call"], "--summary", "all", *options]
        result, = run([{"tool": "zig", "cwd": target["root"], "argv": argv, "phase": "execute"}])
        said = result["stderr"]
        build_summary = next((line for line in said.splitlines() if line.startswith("Build Summary: ")), "")
        gap = ("PermissionDenied in Linux IoUring.init_params"
               if "error.PermissionDenied" in said and "IoUring.zig" in said else
               next((line for line in said.splitlines() if line.startswith("error:")), "")[:220])
        report("zig", repository, commit, "test", argv, cwd=target["root"], returncode=result["returncode"],
               evidence=build_summary or said[-1200:], gap=gap)
        assert build_summary and "tests passed" in build_summary, said[-1200:]
        return result["returncode"], gap

    code, gap = execute()
    if repository == "mitchellh/libxev" and "IoUring" in gap:
        assert code != 0
        code, _ = execute("-Dtest-filter=backend.epoll.test.")
    assert code == 0
    assert not (project / folder / ".zig-cache").exists()
    assert not (project / folder / "zig-out").exists()


def test_zig_read_emits_builds_starts_tests_and_runner_family(tmp_path):
    from daodan.core.dynamic import runner as dynamic_runner

    project = tmp_path / "project"
    project.mkdir()
    (project / "build.zig").write_text("pub fn build(_: *@import(\"std\").Build) void {}\n", encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    listing = "".join(f"  {name:<28} Desc\n" for name in ("install (default)", "uninstall", "run", "test"))
    rec = premap.write(manifest, sources=(premap.zig,),
                       runner=lambda q: [{"returncode": 0, "stdout": v, "stderr": ""} for v in (VERSION, listing)])
    assert [b["argv"] for b in rec["builds"]] == [["zig", "build"]]
    assert [s["argv"] for s in rec["starts"]] == [["zig", "build", "run"]]
    assert [t["argv"] for t in rec["tests"]] == [["zig", "build", "test"]]
    assert dynamic_runner.family({"runner": "zig"}, {}) == "zig"
    _, exec_sh = dynamic_runner.build_scripts({"apps": [{**rec["starts"][0], "family": "zig"}]}, [])
    assert "ZIG_GLOBAL_CACHE_DIR=" in exec_sh


@pytest.mark.skipif(os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1",
                    reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")
def test_real_zig_facets_and_runner_execute(tmp_path):
    """ziglibs/ini: `premap.zig` discovers `builds`, `tests` and `command_files` in `prepare`, and `dynamic/runner`
    (`family="zig"`) builds and executes `zig build example` offline in Step 7."""
    from daodan.core.dynamic import app as dynamic_app

    repository, commit, _ = CASES[1]
    project = tmp_path / "project"
    _checkout(project, repository, commit)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.zig,), runner=container_runner.runner(manifest))
    modeled = bool(record.get("builds") and record.get("tests") and record.get("command_files"))
    report("zig", repository, commit, "model-facets", ["zig", "build", "--list-steps"],
           returncode=0 if modeled else None, verified=modeled,
           evidence=f"builds={len(record.get('builds') or ())}, tests={len(record.get('tests') or ())}" if modeled else "",
           gap="" if modeled else json.dumps(record.get("gaps") or [])[-1500:])
    assert modeled, record

    start_example = {"root": ".", "mode": "run", "runner": "zig", "argv": ["zig", "build", "example"],
                     "declared_in": "build.zig", "port": None, "needs_build": False}
    planned = dynamic_app.plan({**record, "starts": [start_example]}, project=project)
    assert [one["family"] for one in planned["apps"]] == ["zig"], planned
    observed = dynamic_app.observe(project, planned, tmp_path / "zig-observe")
    said = json.dumps(observed.get("gaps") or [])
    ran = bool(observed.get("apps")) and "build_failed" not in said and "exited with code 0" in said
    report("zig", repository, commit, "runner", start_example["argv"],
           returncode=0 if ran else None, verified=ran,
           evidence="family=zig executed `zig build example` offline (exit 0)" if ran else "",
           gap="" if ran else said[-1500:])
    assert ran, observed
