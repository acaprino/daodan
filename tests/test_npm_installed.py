"""The installed Node graph uses npm's own readers in the Modal image and synthetic manifests only."""
import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest

from daodan.core import premap, snapshot, technologies
from daodan.core.premap import npm_installed as source


def write(root, path, **pkg):
    target = root / path / "package.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(pkg), encoding="utf-8")


def observe(root, roots):
    if not shutil.which("npm"):
        pytest.skip("needs Node and npm")
    npm = Path(shutil.which("npm")).resolve().parents[1]
    helper = Path(source.__file__).with_suffix(".cjs")
    inputs = root / "roots.json"
    inputs.write_text(json.dumps(roots))
    ran = subprocess.run(["node", str(helper), str(npm), str(inputs)], cwd=root, text=True,
                         capture_output=True, timeout=70, check=True)
    return {entry["root"]: entry for entry in json.loads(ran.stdout)}


def test_workspace_ownership_alias_transitives_and_no_execution(tmp_path):
    write(tmp_path, ".", name="project", workspaces=["apps/*"])
    write(tmp_path, "apps/a", name="a", dependencies={"alias": "npm:lib-ciao@latest"},
          scripts={"postinstall": "touch ../../executed"})
    write(tmp_path, "apps/b", name="b", dependencies={"lib-ciao": "^19"})
    for member in ("a", "b"):
        (tmp_path / "node_modules").mkdir(exist_ok=True)
        (tmp_path / "node_modules" / member).symlink_to(tmp_path / "apps" / member, target_is_directory=True)
    write(tmp_path, "node_modules/alias", name="lib-ciao", version="20.1.7", dependencies={"helper": "^2"})
    (tmp_path / "node_modules/alias/index.js").write_text("require('node:fs').writeFileSync('executed', '1')")
    write(tmp_path, "node_modules/helper", name="helper", version="2.1.0", dependencies={"alias": "npm:lib-ciao@*"})
    write(tmp_path, "apps/b/node_modules/lib-ciao", name="lib-ciao", version="19.0.0")
    write(tmp_path, "node_modules/unrelated", name="unrelated", version="4.0.0")
    result = observe(tmp_path, [".", "apps/a", "apps/b"])
    assert not (tmp_path / "executed").exists()
    assert result["."]["installed"] == []
    a, b = result["apps/a"]["installed"], result["apps/b"]["installed"]
    assert [(row["name"], row["version"], row["direct"]) for row in a] == [
        ("lib-ciao", "20.1.7", True), ("helper", "2.1.0", False)]
    assert a[0]["alias"] == "alias" and a[0]["tag"] == "latest"
    assert "available" not in a[0]  # no confirmed public origin
    assert [(row["name"], row["version"]) for row in b] == [("lib-ciao", "19.0.0")]


@pytest.mark.skipif(os.environ.get("DAODAN_NPM_LIVE") != "1", reason="set DAODAN_NPM_LIVE=1 to ask the public npm")
def test_public_dist_tag_is_independent_of_installed_version(tmp_path):
    write(tmp_path, ".", name="project", dependencies={"semver": "latest"})
    entry = {"version": "6.0.0", "resolved": "https://registry.npmjs.org/semver/-/semver-6.0.0.tgz"}
    write(tmp_path, "node_modules/semver", name="semver", version=entry["version"])
    (tmp_path / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3, "packages": {
        "": {"name": "project", "dependencies": {"semver": "latest"}}, "node_modules/semver": entry}}))
    row, = observe(tmp_path, ["."])["."]["installed"]
    assert row["version"] == "6.0.0"
    assert row.get("tag") == "latest", row
    assert row.get("available") and row["available"] != row["version"], row

    # A fresh synthetic restore, using the same npm flags as Kiri. Parse the selected package as data only.
    fresh = tmp_path / "fresh"
    write(fresh, ".", name="project", dependencies={"semver": "latest"}, scripts={"prepare": "touch executed"})
    subprocess.run(["npm", "install", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=fresh,
                   timeout=90, check=True, capture_output=True)
    package = json.loads((fresh / "node_modules/semver/package.json").read_text())
    actual = next(item for item in observe(fresh, ["."])["."]["installed"] if item["direct"])
    assert actual["version"] == package["version"]
    assert actual["tag"] == "latest" and actual["available"]
    assert not (fresh / "executed").exists()


def test_a_catalog_gives_the_package_that_stands_there_and_a_git_package_is_counted_as_missing(tmp_path):
    """npm's parser refuses `catalog:` and `workspace:`. Neither a linked folder nor pnpm's copy of a member is missing. A
    published package can still ask for `workspace:*`, and npm throws for an override that names no package."""
    write(tmp_path, ".", name="project", dependencies={
        "kit": "catalog:", "pretty": "catalog:tools", "absent": "catalog:", "fork": "git+https://git.example/fork.git",
        "local": "file:lib", "member": "workspace:*", "plain": "^1"}, overrides={"ghost": "$ghost"})
    write(tmp_path, "lib", name="local", version="1.0.0")
    for place, name, asks in (
            ("kit", "kit", {"helper": "^2", "stray": "workspace:*", "ghost": "^1"}), ("pretty", "plain", {}),
            ("fork", "fork", {"hidden": "^1"}), ("member", "member", {}), ("plain", "plain", {}),
            ("helper", "helper", {}), ("hidden", "hidden", {}), ("stray", "stray", {})):
        write(tmp_path, f"node_modules/{place}", name=name, version="1.0.0" if name != "helper" else "2.1.0", dependencies=asks)
    (tmp_path / "node_modules/local").symlink_to(tmp_path / "lib", target_is_directory=True)
    result = observe(tmp_path, ["."])["."]
    assert {(item["name"], item.get("alias"), item["direct"]) for item in result["installed"]} == {
        ("kit", None, True), ("helper", None, False), ("plain", "pretty", True), ("plain", None, True)}
    assert result["missing"] == 3  # `absent`, `fork` and `stray`


def test_reader_rejects_bad_rows_and_keeps_actual_when_registry_fails():
    commands = [{"inputs": {source.ROOTS: '[".", "web"]'}}]
    row = {"name": "lib-ciao", "version": "20.1.7", "location": "node_modules/lib-ciao",
           "direct": True, "tag": "latest", "available": "bogus"}
    data = [{"root": ".", "installed": [row, {**row, "version": "20.x"}, {**row, "location": "../node_modules/x"}]},
            {"root": "/etc", "installed": [row]}]
    response = source.read(None, commands, [{"returncode": 0, "stdout": json.dumps(data)}])
    unit, = response["facts"]["node_installations"]
    assert unit["root"] == "." and unit["installed"] == [{k: v for k, v in row.items() if k != "available"}]
    assert [gap["kind"] for gap in response["gaps"]] == ["model_partial", "model_partial", "model_failed"]
    unit["observed_at"] -= source.REFRESH_SECONDS
    assert premap.freshness(response["facts"], None)["state"] == "fresh"
    assert premap.freshness(response["facts"], object())["state"] == "stale"
    failed = source.read(None, commands, [{"returncode": 1, "stdout": "secret"}])
    assert len(failed["gaps"]) == 2 and "secret" not in repr(failed)


def test_module_stack_refreshes_without_replacing_the_request(tmp_path):
    project = tmp_path / "source"
    manifest = tmp_path / "map/manifest.sqlite"
    pkg = {"name": "web", "dependencies": {"react": "latest"}}
    write(project, ".", **pkg)
    (project / "index.js").write_text("export const a = 1")
    (project / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3,
        "packages": {"node_modules/react": {"version": "18.3.1"}}}))
    snapshot.read_project(project, manifest)

    def runner(queries):
        tree = {"root": ".", "installed": [{"name": "react", "version": release, "direct": True,
                                            "location": "node_modules/react", "tag": "latest", "available": "19.0.0"}]}
        if queries[0]["tool"] == source.NAME:
            return [{"returncode": 0, "stdout": json.dumps([tree]), "stderr": ""}]
        said = {"returncode": 0, "stdout": json.dumps([{**pkg, "location": ""}]), "stderr": ""}
        model = json.dumps({".": {"lock": said, "tree": said, "links": {**said, "stdout": "[]"}}})  # `npm.MODEL`
        return [{"returncode": 0, "stdout": "11.6.0" if query["argv"][-1] == "--version" else model, "stderr": ""}
                for query in queries]

    sources = (premap.module_graph, premap.npm_lock, premap.npm, source)
    for release in ("18.3.1", "19.0.0"):
        facts = premap.write(manifest, sources=sources, runner=runner)
        assert technologies.state(manifest, facts=facts) != "fresh"
        record = technologies.ensure(manifest, facts=facts)
        unit, = [unit for unit in record["units"] if unit["name"] == "web"]
        from daodan.core import app_view
        row, = app_view._dependencies(unit)
        assert row["version"] == "latest" and row["resolved_version"] == "18.3.1"
        assert row["installed_version"] == release and row["available_version"] == "19.0.0"
        assert unit["installed_libraries"][0]["version"] == release
        assert unit["installed_libraries"][0]["available"] == "19.0.0"
        assert technologies.state(manifest, facts=facts) == "fresh"


def test_lock_alone_is_never_an_installation_and_metadata_cannot_override_the_files(tmp_path):
    write(tmp_path, ".", name="project", dependencies={"lib-ciao": "^20.0.0", "missing": "latest"})
    write(tmp_path, "node_modules/lib-ciao", name="lib-ciao", version="20.1.7")
    lock = {"lockfileVersion": 3, "packages": {"node_modules/lib-ciao": {"version": "20.1.8"},
                                              "node_modules/missing": {"version": "1.0.0"}}}
    (tmp_path / "package-lock.json").write_text(json.dumps(lock))
    (tmp_path / "node_modules/.package-lock.json").write_text(json.dumps(lock))
    result = observe(tmp_path, ["."])["."]
    assert result["missing"] == 1
    assert [(item["name"], item["version"]) for item in result["installed"]] == [("lib-ciao", "20.1.7")]
