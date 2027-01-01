"""The stylesheet analyzer in the engine pass: one `stylesheet` entry written from the graph's own rows.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_css_stage.py

The engines replay the runs recorded for the fixture `css` (`test_codebase_map_css_graph.py`) through the runner the
analyzer builds (`css.node_runner`), patched here.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from unittest import mock

import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "daodan/core"
for path in (str(HERE),):
    if path not in sys.path:
        sys.path.insert(0, path)
from daodan.core import analyzer_strategy, code_graph, premap, resolve_edges  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.indexers import css, runtime  # noqa: E402
from test_codebase_map_css_graph import (ICONS, csstree, project_copy, replayer, sheet_import,  # noqa: E402
                                         sheet_rule)

SPEC = next(spec for spec in resolve_edges.ENGINES if spec.name == "stylesheet")


def stage_project(tmp_path):
    """Replay the recorded Icons Kit tree in the input batch. The original parser read the same bytes on import."""
    root, recording = project_copy("css", tmp_path)
    batches = [call for call in recording["calls"] if call["script"] == "css_csstree"]
    icons = next(call for call in batches if ICONS in call["data"]["sheets"])
    assert icons["payload"]["items"] == [{"key": ICONS, "text": (root / ICONS).read_text(encoding="utf-8")}]
    batch = batches[0]
    items = batch["payload"]["items"]
    first_inline = next(i for i, item in enumerate(items) if "text" in item)
    items.insert(first_inline, {"key": ICONS, "path": ICONS, "words": False})
    batch["data"]["sheets"][ICONS] = icons["data"]["sheets"][ICONS]
    recording["calls"].remove(icons)
    return root, recording


@pytest.fixture()
def project(tmp_path):
    """The fixture `css` with the package files its recording holds, its snapshot and its recorded runs."""
    root, recording = stage_project(tmp_path)
    manifest = tmp_path / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    premap.write(manifest)
    return root, manifest, replayer(recording)


def stage(root, manifest, runner):
    """The stage with `runner` for the stylesheet parsers and Tailwind, both containerized (`SPEC.needs_container`)."""
    from daodan.core import container
    with mock.patch.object(container, "find_engine", return_value=container.Engine("fake", ("x",))), \
            mock.patch.object(css, "node_runner", return_value=runner), \
            mock.patch.object(css, "tailwind_runner", return_value=runner):
        return resolve_edges.index_stage(SPEC, manifest, root)


def test_stylesheet_stage_requires_container_engine(project):
    from daodan.core import container
    root, manifest, _runner = project
    assert SPEC.needs_container is True and css.NEEDS_CONTAINER is True

    def no_engine(*_args, **_kwargs):
        raise container.Gap("no container engine answers", "start Kiri")

    with mock.patch.object(container, "find_engine", side_effect=no_engine):
        report = resolve_edges.index_stage(SPEC, manifest, root)
    assert not report["available"]
    assert "runs only in a container" in report["reason"]
    assert report["install"] == "start Kiri"


def test_the_pass_serves_stylesheets_the_snapshot_reads_lexically(project):
    _root, manifest, _runner = project
    plan, _fresh, _digest = resolve_edges.pass_plan(manifest)
    assert [(spec.name, languages) for spec, languages in plan if "stylesheet" in languages] == [
        ("stylesheet", ["stylesheet"])]


def test_bundled_scripts_markup_and_sheets_reach_the_stylesheet_reader(tmp_path):
    root = tmp_path / "source"
    library = root / "vendor" / "widget"
    library.mkdir(parents=True)
    files = {"index.html": '<script src="panel.js"></script>', "panel.js": 'import "./theme.css";',
             "panel.ts": 'document.body.classList.add("panel");', "theme.css": ".panel { color: red }"}
    for name, content in files.items():
        (library / name).write_text(content, encoding="utf-8")
    manifest = tmp_path / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    with code_graph.Snapshot(manifest) as saved:
        paths = analyzer_strategy.adapter_for("css").snapshot_options(saved)["files"]
    assert set(paths) == {f"vendor/widget/{name}" for name in files}


def test_vendored_sources_keep_the_same_incoming_and_outgoing_links(project):
    root, manifest, runner = project

    def links():
        assert stage(root, manifest, runner)["available"]
        with snapshot.open_snapshot(manifest) as store:
            edges, _, reason = resolve_edges.read_edge_store(resolve_edges.default_edge_store(manifest), store)
        assert reason is None
        return {(e["file"], e["l0"], e["kind"], e["symbol"]): e["verdict"] for e in edges}

    original = links()
    usage = ("src/App.tsx", 9, "class", "src/styles/theme.css:10 .dark")
    assert original[usage] == "project-value"
    assert ("src/App.tsx", 3, "import", "src/styles/theme.css") in original
    assert ("src/styles/theme.css", 1, "import", "src/styles/base.css") in original
    assert ("src/index.html", 4, "import", "src/styles/theme.css") in original
    subprocess.run(["git", "init", "-q"], cwd=root, check=True, timeout=30)
    (root / ".gitattributes").write_text(
        "src/App.tsx linguist-vendored\nsrc/index.html linguist-vendored\nsrc/styles/theme.css linguist-vendored\n",
        encoding="utf-8")
    snapshot.read_project(root, manifest)
    premap.write(manifest)
    bundled = links()
    assert bundled.keys() == original.keys()
    assert bundled[usage] == "external"
    assert bundled["src/styles/theme.css", 1, "import", "src/styles/base.css"] == "namespace"


def test_the_stage_writes_one_stylesheet_entry_with_its_coverage(project):
    root, manifest, runner = project
    report = stage(root, manifest, runner)
    assert report["available"], report
    assert report["languages"] == {"stylesheet": {"state": "fresh"}}
    assert report["engine"].startswith("stylesheet@")
    state = resolve_edges.edge_state(manifest)["languages"]["stylesheet"]
    assert state["state"] == "fresh" and state["engine"] == report["engine"]
    coverage = state["coverage"]
    assert "violations" not in coverage and coverage["sites"] > 0
    assert coverage["sites"] == sum(coverage["answered"].values()) + sum(
        item["count"] for item in coverage["holes"].values())
    with snapshot.open_snapshot(manifest) as store:
        edges, _binding, reason = resolve_edges.read_edge_store(resolve_edges.default_edge_store(manifest), store)
        holes = resolve_edges.read_edge_holes(resolve_edges.default_edge_store(manifest))
    assert reason is None and edges and {edge["language"] for edge in edges} == {"stylesheet"}
    assert holes and {hole["language"] for hole in holes} == {"stylesheet"}
    assert any(edge["symbol"] == "src/styles/base.css" and edge["kind"] == "import" for edge in edges)
    # A library copied into `vendor/` (Linguist: vendored) stays in the snapshot (D01.2), and its names are a package's
    with snapshot.open_snapshot(manifest) as store:
        assert "src/vendor/icons/icons.min.css" in dict(store.iter_listed())
    icons = [edge for edge in edges if edge["symbol"] == f"{ICONS}:1 .ic-star:before"]
    assert icons and all(edge["verdict"] == "external" and edge["external"] == {
        "manager": "checkout", "package": "Icons Kit", "version": "2.1.0"} for edge in icons)
    assert {(e["file"], e["l0"], e["kind"]) for e in icons} == {("src/index.html", 15, "class")}
    assert not any("ic-spin" in e["symbol"] for e in edges)  # declared, never used


def test_an_engine_that_cannot_run_leaves_the_entry_unavailable(project):
    root, manifest, _runner = project

    def runner(script, payload):
        raise runtime.Unavailable("Node could not be downloaded", "check the network")
    report = stage(root, manifest, runner)
    assert not report["available"] and report["reason"] == "Node could not be downloaded"
    assert report["install"] == "check the network"
    assert not resolve_edges.default_edge_store(manifest).exists()


def test_a_language_whose_engine_gave_no_answer_is_partial_and_read_again(project):
    """The time ran out while the shop's Tailwind answered. The map keeps every link its sheets give and says
    `partial` with the cause, never `fresh`; nothing of it is cached, so the next analysis asks Tailwind again."""
    root, manifest, runner = project

    def without_tailwind(script, payload):
        if Path(script).stem == "css_tailwind":
            return None, {"seconds": 3600, "state": "failed", "reason": "the container run ended timeout: ",
                          "cause": "execute: cut off at its time limit (3600 s)"}
        return runner(script, payload)
    report = stage(root, manifest, without_tailwind)
    said = "the stylesheet engine css_tailwind.js gave no answer: execute: cut off at its time limit (3600 s)"
    assert report["available"] and report["languages"] == {"stylesheet": {"state": "partial", "reason": said}}
    assert report["gaps"] == [{"kind": "analysis_failed", "detail": said}]
    assert resolve_edges.edge_state(manifest)["languages"]["stylesheet"]["state"] == "partial"
    assert stage(root, manifest, runner)["languages"] == {"stylesheet": {"state": "fresh"}}


SHOP = {
    "package.json": '{"devDependencies": {"tailwindcss": "^3.4.0"}}',
    "src/shop.css": ".price { color: red }\n",
    "src/cart.scss": ".cart { color: blue }\n",
    "src/Menu.tsx": 'export const Menu = () => <p className="price cart" />;\n',
}
ANSWERS = {  # what each engine writes about the shop
    "css_csstree": {"version": "4.1.3", "sheets": {"src/shop.css": {"tree": sheet_rule("price", "color", "red")}}},
    "css_sass": {"version": "0.5.6", "sheets": {"src/cart.scss": {"tree": sheet_rule("cart", "color", "blue")}}},
    "css_typescript": {"typescript": "6.0.3", "files": ["src/Menu.tsx"], "records": [
        {"t": "classes", "kind": "class", "file": "src/Menu.tsx", "line": 1, "from": "src/Menu.tsx", "chain": [],
         "alts": [[{"s": "price cart"}]]}]},
    "css_tailwind": {"version": "3.4.19", "valid": {}, "error": None},
}
PRICE, CART = "src/shop.css:1 .price", "src/cart.scss:1 .cart"
NO_MEMORY = {"state": "gap", "cause": "0.9 GB of memory free; the container's limit is 3.0 GB",
             "remedy": "close programs or lower the memory limit"}


@pytest.fixture()
def shop(tmp_path):
    root = tmp_path / "shop"
    for rel, text in SHOP.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


def indexed(shop, written=(), ends=(), log=""):
    """`css.index` of the shop over a container whose engines write `ANSWERS`: first the two parsers in one run, then
    the scripts' program, then Tailwind. `written`: what an engine leaves instead (None: no file); `ends`: how the run
    that holds an engine ends, where not with exit code 0; `log`: what every run prints."""
    from daodan.core import container
    written, ends = dict(written), dict(ends)

    def run_in_container(_project, command, **options):
        outputs = {name: name.rpartition("-")[2] for name in re.findall(r"/([\w-]+)-out\.json", command[-1])}
        end = next((ends[engine] for engine in outputs.values() if engine in ends), {"state": "done", "exit_code": 0})
        if end["state"] != "gap":
            box = Path(options["out_dir"])
            (box / "out").mkdir(parents=True)
            (box / "execute.log").write_text(log, encoding="utf-8")
            for name, engine in outputs.items():
                text = written.get(engine, json.dumps(ANSWERS[engine]))
                if text is not None:
                    (box / "out" / f"{name}-out.json").write_text(text, encoding="utf-8")
        return dict(end)
    with mock.patch.object(runtime, "memory"), mock.patch.object(container, "run_in_container", run_in_container):
        return css.index(shop, shop.parent / "work", files=css.walk(shop), engine=container.Engine("fake", ("x",)))


def used(graph):
    """The rules the shop's classes reach."""
    return {edge["to"] for edge in graph["edges"] if edge["kind"] == "class"}


CUT = '{"version": "0.5.6", "sheets": {"src/cart.scss": {"tre'  # the start of an answer
LIMIT = "execute: cut off at its time limit (3600 s)"
HEAP = "FATAL ERROR: JavaScript heap out of memory"


@pytest.mark.parametrize("left, end, cause", [
    (CUT, {"state": "timeout", "exit_code": None, "cause": LIMIT}, LIMIT),
    (None, {"state": "timeout", "exit_code": None}, "cut off at its time limit"),
    (None, {"state": "done", "exit_code": 134}, HEAP),
    (CUT, {"state": "done", "exit_code": 1}, HEAP),
    (None, {"state": "done", "exit_code": 0, "gaps": [
        {"kind": "output_withheld", "detail": "Cannot verify malformed JSON."}]},
     "output withheld: Cannot verify malformed JSON."),
], ids=["cut-while-writing", "cut-before-writing", "crashed", "crashed-while-writing", "withheld"])
def test_an_engine_without_a_whole_answer_is_a_gap_and_the_others_answers_stay(shop, left, end, cause):
    """The shop has one plain sheet and one in Sass. The Sass engine is cut at the time limit, runs out of memory or
    writes a file the check for secrets removes: the plain sheet keeps its link, the Sass one is missing with its
    reason, and one gap that makes the language partial says which engine and why."""
    result = indexed(shop, {"css_sass": left}, {"css_sass": end}, log=HEAP + "\n")
    assert [gap["detail"] for gap in result["gaps"] if gap["kind"] == "analysis_failed"] == [
        f"the stylesheet engine css_sass.js gave no answer: {cause}"]
    assert [gap for gap in result["gaps"] if gap["kind"] != "analysis_failed"] == end.get("gaps", [])
    assert used(result["graph"]) == {PRICE}
    [lost] = result["graph"]["files"]["missing"]
    assert lost["path"] == "src/cart.scss"
    assert lost["reason"].startswith(f"not parsed: the container run ended {end['state']}: ")


def test_what_a_failed_run_left_behind_is_never_read(shop):
    """The copy of the shop's answers out of the container breaks: what arrived may be half of them, so neither sheet
    is read from there, even where a file looks whole."""
    cause = "copy of /daodan/out failed with code 1: no message"
    result = indexed(shop, ends={"css_sass": {"state": "failed", "cause": cause}})
    assert [gap["detail"] for gap in result["gaps"]] == [
        f"the stylesheet engine {engine} gave no answer: {cause}" for engine in ("css_csstree.js", "css_sass.js")]
    assert used(result["graph"]) == set()
    assert {item["path"] for item in result["graph"]["files"]["missing"]} == {"src/shop.css", "src/cart.scss"}


@pytest.mark.parametrize("engine, missing", [("css_typescript", ["src/Menu.tsx"]), ("css_tailwind", [])])
def test_a_later_run_that_cannot_start_keeps_the_sheets_already_read(shop, engine, missing):
    """The shop's sheets are read, then another program takes the memory and the next container does not start: the
    rules already read stay in the graph, and the gap says what is missing, why and what to do."""
    result = indexed(shop, ends={engine: NO_MEMORY})
    assert "state" not in result, result
    assert result["gaps"] == [{
        "kind": "analysis_failed", "remedy": NO_MEMORY["remedy"],
        "detail": f"the stylesheet engine {engine}.js gave no answer: {engine}.js runs only in a container: "
                  f"{NO_MEMORY['cause']}"}]
    assert {PRICE, CART} <= {node["id"] for node in result["graph"]["nodes"]}
    assert [item["path"] for item in result["graph"]["files"]["missing"]] == missing


@pytest.mark.parametrize("files, read", [
    ({"src/app.css": '@import "../vendor/a.css";\n', "vendor/a.css": ".a { color: red }\n"}, "src/app.css"),
    ({"index.html": '<link rel="stylesheet" href="vendor/a.css">\n', "vendor/a.css": ".a { color: red }\n"},
     "index.html"),
    ({"src/Menu.tsx": "const Price = styled.p`color: red`;\n"}, "src/Menu.tsx"),
], ids=["an-imported-sheet", "a-linked-sheet", "css-in-a-script"])
def test_css_met_after_the_projects_files_never_refuses_them(tmp_path, files, read):
    """The shop's page, sheet or script is read and leads to more CSS: an imported or linked sheet of a folder the
    snapshot leaves out, a style written in the script. The container for that CSS does not start: it is a hole and a
    gap, and the file that led to it stays read, also where it is the first CSS the parsers are given."""
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")

    def runner(script, payload):
        if Path(script).stem == "css_typescript":
            return {"typescript": "6.0.3", "files": [read], "records": [
                {"t": "cssinjs-text", "file": read, "line": 1, "text": "color: red", "global": False, "holes": {}}]}, \
                {"seconds": 0}
        if any("text" in item for item in payload["items"]):  # CSS that is no file of the snapshot
            return None, {"seconds": 0, "state": "unavailable", "reason": NO_MEMORY["cause"],
                          "install": NO_MEMORY["remedy"]}
        return csstree({"src/app.css": sheet_import("../vendor/a.css")}, payload), {"seconds": 0}
    graph = css.run(tmp_path, runner, [read])
    assert graph["gaps"] == [{
        "kind": "analysis_failed", "remedy": NO_MEMORY["remedy"],
        "detail": f"the stylesheet engine css_csstree.js gave no answer: {NO_MEMORY['cause']}"}]
    assert graph["files"]["missing"] == []
    assert [hole["class"] for hole in graph["holes"]] == ["not-read"]


def test_a_first_run_that_cannot_start_leaves_the_stage_unavailable(shop):
    """No container starts for the shop's sheets: nothing is read yet, so there is no graph to call partial, and the
    person is told what to do."""
    result = indexed(shop, ends={"css_sass": NO_MEMORY})
    assert (result["state"], result["install"]) == ("unavailable", NO_MEMORY["remedy"])
    assert NO_MEMORY["cause"] in result["reason"] and "graph" not in result


def test_a_sheet_with_a_syntax_error_is_no_engine_failure(shop):
    """The parser read shop.css and says what is wrong in it: that file is missing with the parser's words, and no gap
    makes the language partial. Neither does Tailwind in a shop that has none."""
    (shop / "package.json").write_text('{"name": "shop"}', encoding="utf-8")
    wrong = {"version": "4.1.3", "sheets": {"src/shop.css": {"error": "SyntaxError: a brace is expected"}}}
    result = indexed(shop, {"css_csstree": json.dumps(wrong)})
    assert "gaps" not in result and used(result["graph"]) == {CART}
    assert result["graph"]["files"]["missing"] == [
        {"path": "src/shop.css", "reason": "not parsed: SyntaxError: a brace is expected"}]


def test_resolve_rejects_import_escaping_project_dir_into_external_node_modules(tmp_path):
    outside = tmp_path / "outside" / "node_modules" / "evil"
    outside.mkdir(parents=True)
    (outside / "package.json").write_text('{"name": "evil", "version": "1.0.0"}', encoding="utf-8")
    (outside / "secret.css").write_text(".secret { color: red; }\n", encoding="utf-8")
    (tmp_path / "outside" / "tsconfig.base.json").write_text(
        '{"compilerOptions": {"paths": {"@ext/*": ["./node_modules/evil/*"]}}}', encoding="utf-8")

    project_dir = tmp_path / "project"
    (project_dir / "src").mkdir(parents=True)
    (project_dir / "src" / "app.css").write_text("", encoding="utf-8")
    (project_dir / "tsconfig.json").write_text(
        '{"extends": "../outside/tsconfig.base.json", "compilerOptions": {"paths": {"@out/*": ["../outside/*"]}}}',
        encoding="utf-8",
    )
    css._ALIASES.pop(project_dir.resolve(), None)
    try:
        found = css.resolve(project_dir, "src/app.css", "../../outside/node_modules/evil/secret.css")
        assert found[:2] == ("hole", "unresolved-import")
        assert css.aliases(project_dir) == []
    finally:
        css._ALIASES.pop(project_dir.resolve(), None)


def test_tailwind_runner_preserves_restore_failed_gaps_with_partial_output(tmp_path):
    """The shop's preparation installs part of its packages: each thing its log says did not work (a restore, a
    package's own script, a tool) is a gap beside Tailwind's answer. A container that cannot start is Tailwind's
    failure, with what to do, and refuses nothing of what the parsers read before it."""
    from daodan.core import container, preparation
    from daodan.core.indexers import css_tailwind

    project_dir = tmp_path / "proj"
    project_dir.mkdir()
    (project_dir / "package.json").write_text('{"name": "demo", "dependencies": {"tailwindcss": "3.4.0"}}',
                                             encoding="utf-8")
    work_dir = tmp_path / "work"

    def fake_run(_project, _cmd, **options):
        box = Path(options["out_dir"])
        (box / "out").mkdir(parents=True, exist_ok=True)
        (box / "prepare.log").write_text(
            "DAODAN-RESTORE-FAILED npm .\nnpm error 404 Not Found\nDAODAN-RESTORE-END\n"
            "DAODAN-GENERATE-FAILED npm web\nnpm error command sh -c node install.js\nDAODAN-GENERATE-END\n"
            "DAODAN-MISSING pnpm@10.0.0\n",
            encoding="utf-8",
        )
        (box / "out" / "css_tailwind-out.json").write_text(
            json.dumps({"version": "3.4.0", "valid": {"flex": "3.4.0"}, "error": None}),
            encoding="utf-8",
        )
        return {"state": "done", "exit_code": 0, "outputs": ["out/css_tailwind-out.json"]}

    with mock.patch.object(container, "run_in_container", side_effect=fake_run), \
            mock.patch.object(preparation, "fetched", return_value=tmp_path / "node.tar.gz"):
        runner = css.tailwind_runner(project_dir, work_dir)
        data, _measured = runner(css_tailwind.SCRIPT, {"tailwind": "node_modules/tailwindcss", "tokens": ["flex"]})
    assert data is not None and data["valid"] == {"flex": "3.4.0"}
    assert {"restore_failed", "generation_failed", "toolchain_unavailable"} <= {gap["kind"] for gap in runner.gaps}

    gap_result = {"state": "gap", "cause": "no engine answers", "remedy": "start Kiri"}
    with mock.patch.object(container, "run_in_container", return_value=gap_result), \
            mock.patch.object(preparation, "fetched", return_value=tmp_path / "node.tar.gz"):
        runner2 = css.tailwind_runner(project_dir, work_dir / "gap")
        data2, measured2 = runner2(css_tailwind.SCRIPT, {"tailwind": "node_modules/tailwindcss", "tokens": ["flex"]})
    assert data2 is None and measured2["state"] == "failed" and measured2["install"] == "start Kiri"


def test_external_css_sheets_are_parsed_in_one_wave_per_depth(tmp_path):
    project_dir = tmp_path / "proj"
    (project_dir / "src").mkdir(parents=True)
    (project_dir / "vendor").mkdir(parents=True)
    (project_dir / "src" / "app.css").write_text('@import "../vendor/a.css";\n@import "../vendor/b.css";\n',
                                                 encoding="utf-8")
    (project_dir / "vendor" / "a.css").write_text('@import "./c.css";\n.a { color: red; }\n', encoding="utf-8")
    (project_dir / "vendor" / "b.css").write_text(".b { color: blue; }\n", encoding="utf-8")
    (project_dir / "vendor" / "c.css").write_text(".c { color: green; }\n", encoding="utf-8")

    trees = {
        "vendor/a.css": [
            {"t": "at", "name": "import", "params": '"./c.css"', "line": 1, "facts": {"urls": ["./c.css"]}, "kids": None},
            {"t": "rule", "line": 2, "sel": [".a"], "names": [["class", "a", None]], "kids": []},
        ],
        "vendor/b.css": [{"t": "rule", "line": 1, "sel": [".b"], "names": [["class", "b", None]], "kids": []}],
        "vendor/c.css": [{"t": "rule", "line": 1, "sel": [".c"], "names": [["class", "c", None]], "kids": []}],
    }
    waves = []

    def fake_reader(items):
        waves.append([item["key"] for item in items])
        return {"sheets": {item["key"]: {"tree": trees[item["key"]]} for item in items}}

    records = [
        {"t": "file", "file": "src/app.css"},
        css._ref("import", "../vendor/a.css", "../vendor/a.css", "src/app.css", 1, "src/app.css"),
        css._ref("import", "../vendor/b.css", "../vendor/b.css", "src/app.css", 2, "src/app.css"),
        {"t": "classes", "kind": "class", "file": "src/app.css", "line": 3, "from": "src/app.css",
         "chain": [], "alts": [[{"s": "a b c"}]]},
    ]
    built = css.graph(project_dir, records, None, ["src/app.css"], [], {}, reader=fake_reader)
    assert waves == [["vendor/a.css", "vendor/b.css"], ["vendor/c.css"]]
    targets = {edge["to"] for edge in built["edges"] if edge["kind"] == "class"}
    assert targets == {"vendor/a.css .a", "vendor/b.css .b", "vendor/c.css .c"}
