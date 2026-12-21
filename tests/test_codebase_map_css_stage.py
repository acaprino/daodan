"""The stylesheet analyzer in the engine pass: one `stylesheet` entry written from the graph's own rows.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_css_stage.py

The engines replay the runs recorded for the fixture `css` (`test_codebase_map_css_graph.py`) through the runner the
analyzer builds (`css.node_runner`), patched here.
"""
from __future__ import annotations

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
from test_codebase_map_css_graph import ICONS, project_copy, replayer  # noqa: E402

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
