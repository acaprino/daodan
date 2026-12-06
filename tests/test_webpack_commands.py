"""Exercise native npm discovery and Webpack builds followed by Daodan's HTTP readiness check."""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from daodan.core import container_runner, premap, snapshot
from daodan.core.dynamic import app
from daodan.core.premap import npm, npm_start

PORT = 41234
WEBPACK = {"webpack": "5.101.3", "webpack-cli": "6.0.1"}


@pytest.mark.skipif(os.environ.get("DAODAN_PREMAP_SMOKE") != "1", reason="requires Daodan's container engine")
@pytest.mark.parametrize("folder", [".", "apps/demo"], ids=["root", "workspace"])
def test_webpack_build_and_bundled_app_start(tmp_path: Path, folder: str):
    project = tmp_path / "project"
    module = project / folder
    (module / "src").mkdir(parents=True)
    if folder == ".":
        scripts = {"build": "webpack"}
        target = "build"
        config = "webpack.config.cjs"
    else:
        (project / "package.json").write_text(json.dumps({"name": "fixture", "private": True, "workspaces": [folder]}),
                                              encoding="utf-8")
        scripts = {"build": "npm run bundle:node", "bundle:node": "webpack --config server.config.cjs"}
        target = "bundle:node"
        config = "server.config.cjs"
    scripts["start"] = f"node ./dist/server.cjs --port {PORT}"
    (module / "package.json").write_text(json.dumps({"name": "bundled-server", "private": True,
                                                    "scripts": scripts, "devDependencies": WEBPACK}, indent=2),
                                         encoding="utf-8")
    (module / config).write_text(
        "require('node:fs').writeFileSync('config-loaded', 'webpack loaded the config');\n"
        "module.exports = {mode: 'development', target: 'node', entry: './src/server.cjs',\n"
        "  output: {filename: 'server.cjs'}};\n",
        encoding="utf-8",
    )
    (module / "src/server.cjs").write_text(
        "const {createServer} = require('node:http');\n"
        f"createServer((req, res) => res.end('webpack bundle')).listen({PORT}, '127.0.0.1');\n",
        encoding="utf-8",
    )

    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    run = container_runner.runner(manifest)
    if folder != ".":
        # npm's virtual tree needs a real lockfile to include workspace members.
        install, lock = run([
            {"tool": "npm", "phase": "prepare", "argv": ["npm", "install", "--package-lock-only",
                                                          "--ignore-scripts", "--no-audit", "--no-fund"]},
            {"tool": "npm", "argv": ["cat", "package-lock.json"]},
        ])
        assert install["returncode"] == lock["returncode"] == 0, (install, lock)
        (project / "package-lock.json").write_text(lock["stdout"], encoding="utf-8")
        snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(npm, npm_start), runner=run)
    package = (Path(folder) / "package.json").as_posix()
    [listing] = [row for row in record["command_files"] if row["path"] == package]
    [node] = [node for node in listing["nodes"] if node["name"] == target]
    assert (node["by"], node["root"], node["call"]) == ("tool", folder, ["npm", "run", target])
    assert any(script == scripts[target] for _, script in node["runs"])
    assert not (module / "config-loaded").exists()

    planned = app.plan(record, project=project)
    [started] = planned["apps"]
    assert started["root"] == folder and started["build"]["argv"] == ["npm", "run", "build"]
    observed = app.observe(project, planned, tmp_path / "run")
    assert observed["state"] == "ran", observed
    [result] = observed["apps"]
    assert (result["root"], result["state"], result.get("port")) == (folder, "ready", PORT), observed
    assert not (module / "config-loaded").exists()
    assert not (module / "dist/server.cjs").exists()
