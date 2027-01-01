"""A configuration TypeScript reads only in part still gives scip-typescript its files (`typescript_config.js`).

    python -B -m pytest -q -p no:cacheprovider tests/test_typescript_config.py

scip-typescript 0.6.2 takes a configuration with any error for none and indexes no file (`loadConfigFile` in its
dist/src/main.js), where `tsc` reports the error and reads on. The script runs here on the viewer's TypeScript
(`cd viewer && npm ci`) over configurations written by these tests. With the indexer's own, in a container, it runs in
`test_codebase_map_indexers_ts_py.py` (`test_typescript_container_smoke…`).
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from daodan.core.indexers import typescript  # noqa: E402

TYPESCRIPT = Path(__file__).resolve().parents[1] / "viewer/node_modules/typescript"
SCRIPT = Path(typescript.__file__).with_name("typescript_config.js")
pytestmark = pytest.mark.skipif(not (shutil.which("node") and (TYPESCRIPT / "package.json").is_file()),
                                reason="the script runs on Node and the viewer's TypeScript (`cd viewer && npm ci`)")
# The configuration as scip-typescript reads it: the errors that cost it every file, its files and its options.
AS_THE_INDEXER = """
const [typescript, file] = process.argv.slice(1);
const ts = require(typescript);
const { config } = ts.readConfigFile(file, (path) => ts.sys.readFile(path));
const read = ts.parseJsonConfigFileContent(config, ts.sys, require('path').dirname(file));
const errors = read.errors.map(({ code }) => code);
console.log(JSON.stringify({ errors, files: read.fileNames, options: read.options }));
"""


def _node(*arguments) -> str:
    done = subprocess.run(["node", *map(str, arguments)], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    return done.stdout


def _in_place(tmp_path: Path, files: dict, aliases: dict | None = None) -> Path:
    """The project's files with Daodan's generated tsconfig in place of its own, as the execution puts it."""
    project = tmp_path / "work"
    for rel, content in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    generated = tmp_path / "generated.json"
    typescript._tsconfig(project, generated, sorted(rel for rel in files if rel.endswith(".ts")), None, aliases)
    if (project / "tsconfig.json").is_file():
        (project / "tsconfig.json").rename(project / "tsconfig.project.json")
    shutil.copyfile(generated, project / "tsconfig.json")
    return project


def _read(project: Path) -> dict:
    return json.loads(_node("-e", AS_THE_INDEXER, TYPESCRIPT, project / "tsconfig.json"))


SOURCES = {"src/a.ts": "export const a = 1;\n", "src/b.ts": 'import { a } from "~/a";\nexport const b = a;\n'}


@pytest.mark.parametrize("extends, code, said", [
    ("./generated/base.json", 5083, "generated/base.json"),  # a file the framework writes, and no step wrote
    ("@acme/tsconfig/base.json", 6053, "@acme/tsconfig/base.json"),  # of a package the restore did not install
])
def test_a_base_that_cannot_be_read_costs_its_own_options_only(tmp_path, extends, code, said):
    project = _in_place(tmp_path, {
        **SOURCES, "config/shared.json": {"compilerOptions": {"target": "es2021", "paths": {"~/*": ["../src/*"]}}},
        "tsconfig.json": {"extends": [extends, "./config/shared.json"], "compilerOptions": {"jsx": "react-jsx"}}})
    before = _read(project)
    assert before["errors"] == [code]  # with which the indexer reads no file
    printed = _node(SCRIPT, project, TYPESCRIPT / "package.json")
    assert f"error TS{code}: " in printed and said in printed
    after = _read(project)
    assert after["errors"] == [] and after["files"] == before["files"] and len(after["files"]) == 2
    for name in ("target", "jsx", "allowJs", "noEmit", "skipLibCheck"):
        assert after["options"][name] == before["options"][name], name
    # A relative target starts at the file that states it, which the written configuration no longer extends.
    assert after["options"]["paths"] == {"~/*": [(project / "src/*").as_posix()]}


def test_an_option_this_typescript_does_not_know_or_take_costs_that_option_only(tmp_path):
    project = _in_place(tmp_path, {**SOURCES, "tsconfig.json": {"compilerOptions": {
        "strict": True, "anOptionOfTomorrow": True, "outDir": 5, "target": "es2099"}}}, {"~/*": ["src/*"]})
    before = _read(project)
    assert sorted(before["errors"]) == [5023, 5024, 6046]
    printed = _node(SCRIPT, project, TYPESCRIPT / "package.json")
    assert "error TS5023: Unknown compiler option 'anOptionOfTomorrow'." in printed
    after = _read(project)
    assert after["errors"] == [] and after["files"] == before["files"] and len(after["files"]) == 2
    assert after["options"]["strict"] is True and not {"outDir", "target"} & set(after["options"])
    assert after["options"]["paths"] == {"~/*": ["/work/src/*"]}  # the pre-map's aliases, absolute already


@pytest.mark.parametrize("files", [
    {**SOURCES, "base.json": {"compilerOptions": {"strict": True}}, "tsconfig.json": {"extends": "./base.json"}},
    {"tsconfig.json": {"compilerOptions": {"strict": True}}},  # no file to read (TS18003): the indexer says it itself
])
def test_a_configuration_typescript_reads_whole_is_left_as_it_is(tmp_path, files):
    project = _in_place(tmp_path, files)
    written = (project / "tsconfig.json").read_bytes()
    assert _node(SCRIPT, project, TYPESCRIPT / "package.json") == ""
    assert (project / "tsconfig.json").read_bytes() == written
