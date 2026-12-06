"""Verify that Ant's own configured project supplies command nodes and their provenance."""
from __future__ import annotations

import os

import pytest

from daodan.core import container, container_runner, premap, snapshot
from daodan.core.dynamic import app
from daodan.core.premap import ant


NEEDS_ENGINE = pytest.mark.skipif(os.environ.get("DAODAN_PREMAP_SMOKE") != "1",
                                 reason="requires Daodan's container engine")


def test_ant_model_keeps_only_origins_in_the_snapshot(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "build.xml").write_text("<project>\n    <target name=\"build\"/>\n</project>\n", encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    def runner(commands):
        assert [(command["tool"], command["cwd"], command["phase"]) for command in commands] == [
            ("ant", ".", "execute")]
        return [{"returncode": 0, "stdout": f"""
            <targets>
              <target line="2"><name>build</name><file>{container.WORKDIR}/build.xml</file></target>
              <target line="5"><name>generated</name><file>{container.WORKDIR}/generated.xml</file></target>
            </targets>
        """}]

    record = premap.write(manifest, sources=(ant,), runner=runner)
    unit, = record["units"]
    assert (unit["kind"], unit["root"], unit["manifest"]) == ("ant-project", ".", "build.xml")
    listing, = record["command_files"]
    assert listing["partial"]
    node, = listing["nodes"]
    assert (node["file"], node["line"], node["call"]) == ("build.xml", 2, ["ant", "build"])
    assert any(gap["kind"] == "command_origin_missing" and "generated" in gap["detail"] for gap in record["gaps"])


def test_ant_model_reports_why_a_build_xml_could_not_load(tmp_path):
    project = tmp_path / "project"
    (project / "nested").mkdir(parents=True)
    for rel in ("build.xml", "nested/build.xml"):
        (project / rel).write_text("<project/>", encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    def runner(commands):
        assert [command["cwd"] for command in commands] == [".", "nested"]
        return [{"returncode": 1, "stderr": "Picked up JAVA_TOOL_OPTIONS: -Duser.home=/daodan/state/home\n"
                                            "missing imported file\n\tat AntModel.main(AntModel.java:21)\n"},
                {"returncode": 1, "stderr": "\n"}]

    record = premap.write(manifest, sources=(ant,), runner=runner)
    assert [(gap["path"], gap["detail"]) for gap in record["gaps"] if gap["kind"] == "model_failed"] == [
        ("build.xml", "ant listing exited with status 1: missing imported file"),
        ("nested/build.xml", "ant listing exited with status 1"),
    ]


@NEEDS_ENGINE
def test_ant_lists_imports_and_includes_without_requesting_targets(tmp_path):
    project = tmp_path / "project"
    files = {
        "build.xml": """<project default="build" name="main">
    <touch file="configuration-ran"/>
    <available file="configuration-ran" property="configuration.finished"/>
    <fail unless="configuration.finished" message="Expected configuration marker"/>
    <import file="shared targets.xml"/>
    <target name="build" depends="prepare,-internal">
        <touch file="target-ran"/><fail message="Discovery ran the build target"/>
    </target>
    <target name="prepare"/>
    <target name="-internal"/>
</project>
""",
        "shared targets.xml": """<project name="shared">
    <target name="prepare"/>
    <target name="verify" depends="prepare"/>
</project>
""",
        "apps/demo/build.xml": """<project default="run" name="demo">
    <include file="features.xml" as="tool" prefixSeparator=":"/>
    <target name="run" depends="tool:assemble"><fail message="Discovery ran the run target"/></target>
    <target name="a&amp;b"/>
</project>
""",
        "apps/demo/features.xml": """<project name="features">
    <target name="assemble" depends="prepare"/>
    <target name="prepare"/>
</project>
""",
    }
    for rel, text in files.items():
        file = project / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    record = premap.write(manifest, sources=(ant,), runner=container_runner.runner(manifest))
    failures = [gap for gap in record["gaps"] if gap["kind"] in {"model_not_run", "model_failed", "source_failed"}]
    assert not failures, failures
    assert [(unit["root"], unit["kind"], unit["name"], unit["manifest"]) for unit in record["units"]] == [
        (".", "ant-project", "main", "build.xml"),
        ("apps/demo", "ant-project", "demo", "apps/demo/build.xml"),
    ]
    listings = {listing["path"]: listing for listing in record["command_files"]}
    assert set(listings) == {"build.xml", "apps/demo/build.xml"}
    assert all(not listing["partial"] for listing in listings.values())

    root_nodes = {node["name"]: node for node in listings["build.xml"]["nodes"]}
    assert set(root_nodes) == {"build", "prepare", "shared.prepare", "shared.verify", "verify"}
    assert (root_nodes["build"]["line"], root_nodes["build"]["needs"]) == (6, ["prepare", "-internal"])
    assert (root_nodes["prepare"]["file"], root_nodes["prepare"]["line"]) == ("build.xml", 9)
    for alias in ("verify", "shared.verify"):
        node = root_nodes[alias]
        assert (node["file"], node["line"], node["root"], node["call"], node["needs"]) == (
            "shared targets.xml", 3, ".", ["ant", alias], ["prepare"])

    nested_nodes = {node["name"]: node for node in listings["apps/demo/build.xml"]["nodes"]}
    assert set(nested_nodes) == {"run", "a&b", "tool:assemble", "tool:prepare"}
    assert nested_nodes["run"]["needs"] == ["tool:assemble"]
    node = nested_nodes["tool:assemble"]
    assert (node["file"], node["line"], node["root"], node["call"], node["needs"]) == (
        "apps/demo/features.xml", 2, "apps/demo", ["ant", "tool:assemble"], ["tool:prepare"])
    assert not (project / "configuration-ran").exists()
    assert not (project / "target-ran").exists()


@NEEDS_ENGINE
def test_selected_ant_build_and_start_run_in_the_module_container(tmp_path):
    project = tmp_path / "project"
    module = project / "apps" / "cart"
    module.mkdir(parents=True)
    build_file = "apps/cart/build.xml"
    (module / "build.xml").write_text("""<project name="cart">
    <target name="assemble">
        <echo file="ready.txt" message="built"/>
    </target>
    <target name="serve">
        <available file="ready.txt" property="assembled"/>
        <fail unless="assembled" message="The selected build did not run in this module"/>
        <exec executable="node" failonerror="true"><arg value="server.cjs"/></exec>
    </target>
</project>
""", encoding="utf-8")
    (module / "server.cjs").write_text(
        "require('node:http').createServer((req, res) => res.end('cart')).listen(8423, '127.0.0.1');\n",
        encoding="utf-8",
    )
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(ant,), runner=container_runner.runner(manifest))
    listing, = record["command_files"]
    targets = {node["name"]: node for node in listing["nodes"]}
    assert app.plan(record)["apps"] == []

    def selected(name):
        target = targets[name]
        return {"root": target["root"], "runner": "ant", "argv": target["call"],
                "declared_in": f"{build_file}#L{target['line']}"}

    record = {**record, "builds": [selected("assemble")],
              "starts": [{**selected("serve"), "mode": "run", "port": 8423, "needs_build": True}]}
    seen = app.observe(project, app.plan(record, project=project), tmp_path / "run")
    assert seen["state"] == "ran" and not seen["gaps"], seen
    started, = seen["apps"]
    assert (started["root"], started["state"], started["port"]) == ("apps/cart", "ready", 8423)
    assert started["stopped"] in {"term", "kill"}
    assert not (module / "ready.txt").exists()
