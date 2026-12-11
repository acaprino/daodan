"""Replay the npm script listing through the pre-map and the two command boxes."""
from __future__ import annotations

import json

from daodan.core import premap, snapshot
from daodan.core.delegated_tasks import commands, module_commands
from daodan.core.snapshot_store import open_snapshot


def test_native_npm_scripts_keep_their_package_and_declaration(tmp_path):
    project = tmp_path / "project"
    member = project / "packages" / "site"
    member.mkdir(parents=True)
    root = {"name": "root", "workspaces": ["packages/*"], "packageManager": "pnpm@10.0.0",
            "scripts": {"bundle": "webpack --mode production", "verify": "node --test"}}
    site = {"name": "site", "scripts": {"bundle": "webpack serve --port 8081"}}
    root_text = json.dumps(root, indent=2).replace("{\n", '{\n  "scripts": {"old": "echo old"},\n', 1)
    root_text = root_text.replace('"bundle": "webpack', '"bundle": "echo old",\n    "bundle": "webpack', 1)
    (project / "package.json").write_text(root_text, encoding="utf-8")
    (member / "package.json").write_text(json.dumps(site, indent=2), encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    def run(queries):
        packages = [{**root, "location": "", "scripts": {"bundle": root["scripts"]["bundle"], "extra": "exit 1"}},
                    {**site, "location": "packages/site"}]
        return [{"returncode": 0, "stdout": "11.6.0" if query["argv"][-1] == "--version" else
                 json.dumps([] if query["argv"] == premap.npm.LINKS else packages), "stderr": ""}
                for query in queries]

    record = premap.write(manifest, sources=(premap.npm,), runner=run)
    root_listing, member_listing = record["command_files"]
    assert root_listing["sources"] == member_listing["sources"] == ["npm@11.6.0"]
    assert root_listing["partial"] and not member_listing["partial"]
    assert root_listing["nodes"][0]["runs"][0][1] == "webpack --mode production"
    [native] = member_listing["nodes"]
    assert (native["root"], native["line"], native["call"]) == ("packages/site", 4, ["pnpm", "run", "bundle"])

    graph = {"modules": [{"id": "site", "name": "site", "provenance": "build", "paths": ["packages/site"],
                          "manifests": ["packages/site/package.json"], "excluded": []}], "edges": []}
    given = commands.given(manifest, graph=graph, premap_record=record)
    assert '"root":"packages/site","argv":["pnpm","run","bundle"]' in commands.header(given, "site")
    assert "packages/site/package.json" not in commands.header(given, "")
    with commands._read(manifest, graph) as (checked, *_), open_snapshot(manifest) as store:
        nodes, _, _ = module_commands._nodes(checked, manifest, store, record)
        assert {node["id"]: node["by"] for node in nodes} == {
            "package.json:bundle": "tool", "package.json:verify": "static", "packages/site/package.json:bundle": "tool"}
        exact = {"kind": "starts", "unit": "site", "root": "packages/site", "argv": native["call"], "source": "project",
                 "declared_in": "packages/site/package.json:4", "has": None, "port": None}
        different = {**exact, "argv": ["pnpm", "run", "invented"]}
        misplaced = {**exact, "unit": None}
        output, gaps = commands.check(given, {"commands": [exact, different, misplaced], "gaps": []}, checked)
        assert output["commands"] == [exact]
        assert [gap["kind"] for gap in gaps].count("box_commands_dropped") == 2

    (member / "package.json").write_text("{}", encoding="utf-8")
    stale = commands.given(manifest, graph=graph, premap_record=record)
    assert "CALL:" not in commands.header(stale, "site")
