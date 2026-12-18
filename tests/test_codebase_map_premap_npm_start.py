"""The pre-map's `starts` and `builds` facets for a Node package: the commands it declares, read from the syntax
tree of each script (tree-sitter bash), never run (`docs/reference/build-tools/families/node.md`, «Model (step 4)»).

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_premap_npm_start.py
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import premap  # noqa: E402
from daodan.core.premap import npm_start, shell  # noqa: E402
from daodan.core import snapshot  # noqa: E402

READERS = tuple(source for source in premap.SOURCES if not hasattr(source, "commands"))
FIXTURES = Path(__file__).resolve().parents[1] / "tests/fixtures/benchmarks/project-model/fixtures"


def premapped(tmp_path, files: dict) -> dict:
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=READERS)
    assert not [gap for gap in record["gaps"] if gap["kind"] == "source_failed"]
    return record


def plain(entries: list[dict]) -> list[dict]:
    return [{key: value for key, value in entry.items() if key != "sources"} for entry in entries]


def package(**scripts: str) -> str:
    return json.dumps({"name": "p", "scripts": scripts})


def starts(tmp_path, files: dict) -> list[dict]:
    return plain(premapped(tmp_path, files).get("starts", []))


def test_the_reader_is_a_source_of_the_pre_map():
    assert npm_start in premap.SOURCES and npm_start.RANK == "reader"
    assert premap.IDENTITY["starts"] == premap.IDENTITY["builds"] == (("root", "declared_in"),)


def test_a_vite_app_declares_its_dev_server_and_its_build(tmp_path):
    files = {"package.json": (FIXTURES / "js-vite-react-ts/package.json").read_text(encoding="utf-8")}
    record = premapped(tmp_path, files)
    assert plain(record["starts"]) == [
        {"root": ".", "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"],  # no surface: the module's
         "declared_in": "package.json#scripts.dev", "port": None, "needs_build": False}]
    assert plain(record["builds"]) == [{"root": ".", "runner": "npm", "argv": ["npm", "run", "build"],
                                        "declared_in": "package.json#scripts.build"}]


def test_a_production_server_of_the_closed_table_needs_the_build(tmp_path):
    files = {"package.json": (FIXTURES / "js-nextjs/package.json").read_text(encoding="utf-8")}
    found = {entry["mode"]: entry["needs_build"] for entry in starts(tmp_path, files)}
    assert found == {"dev": False, "start": True}
    record = premapped(tmp_path / "again", {"package.json": package(start="node server.js", preview="vite preview"),
                                            "server.js": ""})
    assert plain(record["starts"]) == [
        {"root": ".", "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"],
         "declared_in": "package.json#scripts.start", "port": None, "needs_build": False}]


def test_a_start_that_runs_a_file_the_snapshot_does_not_hold_needs_the_build(tmp_path):
    """A built file is no part of the checkout (`dist/` is ignored): a start that points at one needs `build` first."""
    found = starts(tmp_path, {
        "a/package.json": package(start="node dist/server.js", dev="vite", build="tsc"),
        "b/package.json": package(start="node ./lib/server.js"), "b/lib/server.js": "// held",
        "c/package.json": package(start="node $ENTRY"),
        "d/package.json": package(start="node --enable-source-maps lib/main.js", build="tsc")})
    assert {(entry["root"], entry["mode"]): entry["needs_build"] for entry in found} == {
        ("a", "start"): True, ("a", "dev"): False, ("b", "start"): False, ("c", "start"): False,
        ("d", "start"): True}


def test_a_start_that_needs_a_build_the_package_does_not_declare_is_a_gap(tmp_path):
    record = premapped(tmp_path, {"package.json": package(start="next start")})
    [missing] = [gap for gap in record["gaps"] if gap["kind"] == "build_command_missing"]
    assert missing["path"] == "package.json"
    assert missing["remedy"] == premap._REMEDIES["build_command_missing"] and missing["cause"] == missing["detail"]
    assert "builds" not in record


def test_the_port_comes_only_from_a_literal(tmp_path):
    found = starts(tmp_path, {
        "a/package.json": package(dev="next dev -p 3001"),
        "b/package.json": package(dev="vite --port 4000"),
        "c/package.json": package(dev="vite --port=4100"),
        "d/package.json": package(start="PORT=3002 node server.js"),
        "e/package.json": package(dev="vite --port $PORT"),
        "f/package.json": package(dev="PORT=$PORT node server.js"),
        "g/package.json": package(dev="vite --port abc")})
    assert {entry["root"]: entry["port"] for entry in found} == {
        "a": 3001, "b": 4000, "c": 4100, "d": 3002, "e": None, "f": None, "g": None}


def test_the_script_is_read_from_the_syntax_not_from_its_words(tmp_path):
    """A quoted word or a comment is not a command: it does not make a production server of `node`."""
    found = starts(tmp_path, {
        "q/package.json": package(start="node server.js 'next start'"), "q/server.js": "",
        "c/package.json": package(start="node server.js # next start"), "c/server.js": ""})
    assert [(entry["root"], entry["needs_build"]) for entry in found] == [("c", False), ("q", False)]


def test_a_script_that_only_tests_checks_or_names_no_subcommand_is_not_a_start(tmp_path):
    record = premapped(tmp_path, {
        "t/package.json": package(dev="vitest"),
        "w/package.json": package(dev="tsc --watch"),
        "b/package.json": package(dev="tauri"),
        "ok/package.json": package(dev="tauri dev"),
        "mix/package.json": package(dev="tsc -b && vite")})
    assert [entry["root"] for entry in plain(record["starts"])] == ["mix", "ok"]
    assert sorted(gap["path"] for gap in record["gaps"] if gap["kind"] == "no_start_command") == [
        "b/package.json", "t/package.json", "w/package.json"]
    assert {gap["remedy"] for gap in record["gaps"] if gap["kind"] == "no_start_command"} == {
        premap._REMEDIES["no_start_command"]}


def test_the_executor_is_the_one_of_the_lockfile_of_the_folder_or_above(tmp_path):
    found = starts(tmp_path, {
        "package.json": package(dev="vite"), "pnpm-lock.yaml": "",
        "web/package.json": package(dev="vite"), "web/yarn.lock": "",
        "app/package.json": package(dev="vite"), "app/bun.lockb": "",
        "plain/package.json": package(dev="vite"), "plain/package-lock.json": "{}"})
    assert {entry["root"]: entry["runner"] for entry in found} == {
        ".": "pnpm", "web": "yarn", "app": "bun", "plain": "npm"}
    assert {entry["root"]: entry["argv"] for entry in found}["web"] == ["yarn", "run", "dev"]  # the declared words


def test_without_a_lockfile_the_executor_is_the_one_the_nearest_package_manager_field_names(tmp_path):
    """`packageManager`, the field corepack reads, as the restore reads it (`preparation.node_restores`): of the folder
    or the nearest above it, after the lockfiles of each folder, the manager's name as written (a manager the
    exploration has no preparation for is its gap, `dynamic.app`)."""
    found = starts(tmp_path, {
        "package.json": json.dumps({"packageManager": "pnpm@9.12.2", "scripts": {"dev": "vite"}}),
        "apps/web/package.json": package(dev="vite"),
        "own/package.json": package(dev="vite"), "own/package-lock.json": "{}",
        "yarn/package.json": json.dumps({"packageManager": "yarn@4.5.0+sha512.abc", "scripts": {"dev": "vite"}}),
        "odd/package.json": json.dumps({"packageManager": "deno@2.1.0", "scripts": {"dev": "vite"}})})
    assert {entry["root"]: entry["argv"] for entry in found} == {
        ".": ["pnpm", "run", "dev"], "apps/web": ["pnpm", "run", "dev"], "own": ["npm", "run", "dev"],
        "yarn": ["yarn", "run", "dev"], "odd": ["deno", "run", "dev"]}


def test_a_package_without_scripts_or_with_none_of_them_states_nothing(tmp_path):
    record = premapped(tmp_path, {"package.json": json.dumps({"name": "p"}), "lib/package.json": package(lint="eslint .")})
    assert "starts" not in record and "builds" not in record
    assert not [gap for gap in record["gaps"] if gap["kind"] in ("no_start_command", "build_command_missing")]


def test_the_shell_reader_gives_each_simple_command_from_the_syntax_tree():
    """One reader for every shell text of the pre-map: the commands inside `if`, `&&` and a substitution, the
    variables before a program, quotes removed and expansions as written, a continuation joined, a comment none."""
    script = ('if true; then PORT=3000 NODE_ENV="a b" next start \\\n  --port \'4000\'; fi # npm test\n'
              'cd web && echo "x $(pwd)" > out.txt\n')
    assert shell.commands(script) == [
        ({}, ["true"]), ({"PORT": "3000", "NODE_ENV": "a b"}, ["next", "start", "--port", "4000"]),
        ({}, ["cd", "web"]), ({}, ["echo", "x $(pwd)"]), ({}, ["pwd"])]
    [(_, words, line, whole)] = shell.written("docker compose \\\n  up -d")
    assert (words, line, whole) == (["docker", "compose", "up", "-d"], "docker compose    up -d", True)


def test_no_module_of_the_pre_map_splits_shell_text_with_shlex():
    """`shlex` splits words, not commands: in the pre-map it only writes an argv back as a line."""
    import ast
    for path in sorted((SCRIPTS / "premap").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        used = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name) and node.value.id == "shlex"}
        assert used <= {"join", "quote"}, (path.name, used)


def test_an_electron_package_is_a_webview_start_of_its_main(tmp_path):
    """Electron's own command, `electron .`, in the folder of a package that declares `main` and the `electron`
    dependency, through the package's manager; piloted, not waited for at a port. The built file of `main` needs the
    package's build. One that only names `main`, or `electron` without it, is none."""
    files = {"app/package.json": json.dumps({"main": "./main.js", "devDependencies": {"electron": "45.3.2"}}),
             "app/main.js": "", "app/pnpm-lock.yaml": "",
             "built/package.json": json.dumps({"main": "dist/main.js", "dependencies": {"electron": "^45"},
                                               "scripts": {"build": "tsc"}}),
             "unbuilt/package.json": json.dumps({"main": "out/main", "devDependencies": {"electron": "1"}}),
             "bare/package.json": json.dumps({"main": "src/index", "devDependencies": {"electron": "1"}}),
             "bare/src/index.js": "", "bare/bun.lock": "",
             "library/package.json": json.dumps({"main": "index.js"}), "library/index.js": "",
             "types/package.json": json.dumps({"devDependencies": {"electron": "1"}, "scripts": {"lint": "eslint"}})}
    record = premapped(tmp_path, files)
    shown = {entry["root"]: (entry["argv"], entry["surface"], entry["pilot"], entry["needs_build"], entry["declared_in"])
             for entry in record["starts"]}
    assert shown == {
        "app": (["pnpm", "exec", "electron", "."], "webview", "electron", False, "app/package.json#main"),
        "built": (["npm", "exec", "electron", "."], "webview", "electron", True, "built/package.json#main"),
        "unbuilt": (["npm", "exec", "electron", "."], "webview", "electron", True, "unbuilt/package.json#main"),
        "bare": (["bun", "x", "electron", "."], "webview", "electron", False, "bare/package.json#main")}
    assert [gap["path"] for gap in record["gaps"] if gap["kind"] == "build_command_missing"] == ["unbuilt/package.json"]


def test_a_tauri_package_starts_its_development_window_by_the_script_of_its_cli(tmp_path):
    """`T3.B.16.4`: Tauri's template declares a `tauri` script that is its CLI, and a configuration in `src-tauri` beside a
    `Cargo.toml`: its development command, through the package's manager (npm alone wants `--` before the words), on
    `webview` with its pilot. A script that is another command, or no configuration, is none."""
    tauri = {"scripts": {"tauri": "tauri", "dev": "vite"}}
    core = lambda root, name="tauri.conf.json": {f"{root}/src-tauri/Cargo.toml": "[package]\nname = 'x'\n", f"{root}/src-tauri/{name}": "{}\n"}  # noqa: E731
    files = {"app/package.json": json.dumps(tauri), "app/pnpm-lock.yaml": "", **core("app"),
             "npm/package.json": json.dumps(tauri), **core("npm", "Tauri.toml"),
             "bare/package.json": json.dumps(tauri), "bare/src-tauri/Cargo.toml": "[package]\nname = 'x'\n",
             "other/package.json": json.dumps({"scripts": {"tauri": "tauri build"}}), **core("other"),
             "none/package.json": json.dumps({"scripts": {"dev": "vite"}}), **core("none")}
    record = premapped(tmp_path, files)
    found = {item["root"]: item for item in record["starts"] if item.get("pilot")}
    assert {root: (item["argv"], item["surface"], item["pilot"], item["mode"], item["needs_build"], item["declared_in"])
            for root, item in found.items()} == {
        "app": (["pnpm", "run", "tauri", "dev", "--no-watch"], "webview", "tauri", "dev", False, "app/package.json#scripts.tauri"),
        "npm": (["npm", "run", "tauri", "--", "dev", "--no-watch"], "webview", "tauri", "dev", False, "npm/package.json#scripts.tauri")}


class _LookedUp(dict):
    """An inventory a reader may look a file up in, never scan: a scan for each package costs files times packages."""

    def __iter__(self):
        raise AssertionError("the inventory was scanned")


def test_the_tauri_check_looks_its_files_up_without_scanning_the_inventory():
    from types import SimpleNamespace

    context = SimpleNamespace(inventory=SimpleNamespace(headers=_LookedUp.fromkeys(
        ["app/src-tauri/Cargo.toml", "app/src-tauri/Tauri.toml"], {})))
    start = npm_start._tauri("app", "app/package.json", {"tauri": "tauri"}, "npm", context, [])
    assert (start["argv"], start["pilot"]) == (["npm", "run", "tauri", "--", "dev", "--no-watch"], "tauri")
    assert npm_start._tauri("app", "app/package.json", {"dev": "vite"}, "npm", context, []) is None


def test_a_tauri_window_comes_after_the_page_its_folder_serves_and_alone_where_it_serves_none(tmp_path):
    from daodan.core.dynamic import app
    core = {"src-tauri/Cargo.toml": "[package]\nname = 'x'\n", "src-tauri/tauri.conf.json": "{}\n"}
    both = premapped(tmp_path / "both", {"package.json": json.dumps({"scripts": {"tauri": "tauri", "dev": "vite"}}), **core})
    alone = premapped(tmp_path / "alone", {"package.json": json.dumps({"scripts": {"tauri": "tauri"}}), **core})
    assert app.chosen(both)["."]["declared_in"] == "package.json#scripts.dev"
    assert app.chosen(alone)["."]["pilot"] == "tauri"


def test_tauri_mobile_targets_come_from_official_platform_configs_and_gen_folders(tmp_path):
    """Official Tauri v2 mobile signs (`tauri-utils/src/config/parse.rs`, `tauri-cli/src/mobile/mod.rs`): one target per
    `(root, surface)`, preferring the platform config over `gen/`, desktop-only projects emit none, works without a `tauri`
    script and inside a nested folder."""
    files = {
        "package.json": json.dumps({"scripts": {"tauri": "tauri", "dev": "vite"}}),
        "src-tauri/Cargo.toml": "[package]\nname = 'root'\n",
        "src-tauri/tauri.conf.json": "{}\n",
        "src-tauri/tauri.ios.conf.json": "{}\n",
        "src-tauri/gen/apple/Info.plist": "<plist/>\n",
        "apps/geo/package.json": json.dumps({"scripts": {"dev": "vite"}}),
        "apps/geo/src-tauri/Cargo.toml": "[package]\nname = 'geo'\n",
        "apps/geo/src-tauri/Tauri.toml": "productName = 'geo'\n",
        "apps/geo/src-tauri/Tauri.android.toml": "identifier = 'a'\n",
        "apps/geo/src-tauri/tauri.ios.conf.json5": "{}\n",
        "genonly/src-tauri/Cargo.toml": "[package]\nname = 'g'\n",
        "genonly/src-tauri/tauri.conf.json": "{}\n",
        "genonly/src-tauri/gen/android/build.gradle.kts": "// gradle\n",
        "desk/package.json": json.dumps({"scripts": {"tauri": "tauri"}}),
        "desk/src-tauri/Cargo.toml": "[package]\nname = 'd'\n",
        "desk/src-tauri/tauri.conf.json": "{}\n",
        "desk/src-tauri/tauri.linux.conf.json": "{}\n",
    }
    record = premapped(tmp_path, files)
    assert [(one["root"], one["surface"], one["technology"], one["declared_in"]) for one in record["targets"]] == [
        (".", "ios", "tauri", "src-tauri/tauri.ios.conf.json"),
        ("apps/geo", "android", "tauri", "apps/geo/src-tauri/Tauri.android.toml"),
        ("apps/geo", "ios", "tauri", "apps/geo/src-tauri/tauri.ios.conf.json5"),
        ("genonly", "android", "tauri", "genonly/src-tauri/gen/android"),
    ]


def test_electron_s_start_comes_before_a_script_of_its_folder(tmp_path):
    """The folder's scripts stay alternatives; the app itself is what the folder arrives with."""
    from daodan.core import dynamic
    record = premapped(tmp_path, {"package.json": json.dumps({"main": "main.js", "devDependencies": {"electron": "1"},
                                                              "scripts": {"start": "electron .", "dev": "vite"}}),
                                  "main.js": ""})
    offered = dynamic.offered(None, record)
    assert {one["declared_in"] for one in offered} == {"package.json#main", "package.json#scripts.start",
                                                       "package.json#scripts.dev"}
    assert [one["declared_in"] for one in dynamic.preselected(offered)] == ["package.json#main"]
