"""A manifest alone cannot certify the wrong package, or hide the failure of another reader."""
import json
from unittest.mock import Mock

import pytest

from test_codebase_map_container_runner import manifest_of, entry_points, premap
from daodan.core import flows
from daodan.core.premap import cargo, python_build, renovate
from daodan.core.entry_points import nextjs, noir, react_router
from daodan.core.entry_points.flow_entries import evidence


@pytest.mark.parametrize("extra", [
    {"pyproject.toml": '[tool.setuptools.package-dir]\n""="lib"\npkg="src/real"\n"pkg.deep"="relocated"\n'},
    {"setup.cfg": "[options]\npackage_dir =\n    =lib\n    pkg=src/real\n    pkg.deep=relocated\n"},
])
def test_setuptools_uses_the_longest_package_mapping_after_reopen(tmp_path, extra, monkeypatch):
    scripts = '[project.scripts]\nrun="pkg.cli:main"\ninside="pkg.deep:main"\nother="pkgx.cli:main"\nmissing="pkg.ghost:main"\n'
    files = {"sub/" + p: "def main(): pass\n" for p in (
        "src/real/cli.py", "pkg/cli.py", "lib/pkg/cli.py", "lib/pkg/ghost.py",
        "relocated/__init__.py", "relocated.py", "lib/pkgx/cli.py")}
    files.update({"sub/" + p: value for p, value in extra.items()})
    files["sub/pyproject.toml"] = scripts + files.get("sub/pyproject.toml", "")
    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest, sources=(python_build,))
    monkeypatch.setattr(premap.modules._Inventory, "text", Mock(side_effect=AssertionError("source reread")))
    rows, _ = evidence(manifest)
    assert {r["label"]: r["symbol"] for r in rows if not r.get("gap")} == {
        "run": "sub/src/real/cli.py::main", "inside": "sub/relocated/__init__.py::main",
        "other": "sub/lib/pkgx/cli.py::main"}
    assert [r["label"] for r in rows if r.get("gap")] == ["missing"]


def test_legacy_python_entries_wait_for_refresh_but_cargo_stays_available(tmp_path):
    _, manifest = manifest_of(tmp_path, {"pkg/cli.py": "def main(): pass\n", "pyproject.toml":
        '[project.scripts]\nrun="pkg.cli:main"\n[tool.setuptools.package-dir]\npkg="src/real"\n'})
    report = premap.write(manifest, sources=(python_build,))
    report["sources"][0]["source"] = "python-build@daodan/premap/v2"
    from daodan.core.entry_points.flow_entries import declarations
    from daodan.core.snapshot_store import open_snapshot
    with open_snapshot(manifest) as store:  # an older pre-map carried the declared entries, bound to the symbols
        report["declared_entries"] = declarations(report["units"], store)
    report["declared_entries"][0].update(symbol="pkg/cli.py::main", site="pkg/cli.py:1")
    report["declared_entries"][0].pop("gap", None)
    report["declared_entries"].append({"reader": "manifesto", "shape": "cargo.bin", "label": "worker",
                                      "site": "bin.rs:1", "symbol": "bin.rs::main", "declared_in": "Cargo.toml"})
    premap.path(manifest).write_text(json.dumps(report))
    rows, gaps = evidence(manifest)
    assert [r["symbol"] for r in rows if not r.get("gap")] == ["bin.rs::main"]
    assert any(g["kind"] == "declared_entries_unavailable" and g["source"] == "python-build" for g in gaps)


def test_failed_cargo_and_yaml_return_the_original_gaps_without_rerunning(tmp_path):
    workflow = ".github/workflows/task.yml"
    _, manifest = manifest_of(tmp_path, {"Cargo.toml": "[package]\nname='sample'\nversion='0.1.0'\n",
                                         "src/main.rs": "fn main() {}\n", workflow: "on: [\n"})
    def run(commands):
        return [{"root": "/work", **({"returncode": 1, "stdout": "", "stderr": "invalid Cargo manifest"}
                if cmd["tool"] == "cargo" else {"returncode": 0, "stdout": "{}", "stderr": ""}
                if cmd["argv"][0] == "renovate" else {"returncode": 0, "stdout": f"{workflow}\nnull\n",
                 "stderr": f"{workflow}: YAMLParseError: expected a closing bracket"})} for cmd in commands]
    record = premap.write(manifest, sources=(cargo, renovate), runner=run)
    failed = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert {g["path"] for g in failed} == {".", workflow}
    for _ in range(2):
        _, gaps = evidence(manifest)
        assert all(g in gaps for g in failed)
        links = flows.cached_links(manifest, [])
        assert all(g in links["source_gaps"] for g in failed)


def test_one_endpoint_outside_the_project_survives_as_a_gap_beside_the_valid_route(tmp_path):
    _, manifest = manifest_of(tmp_path, {"api.py": "def save(): pass\n"})
    def route(url, file):
        return {"protocol": "http", "method": "POST", "url": url,
                "handler": {"path": file, "name": "save", "line": 1}}
    run = Mock(return_value=[{"root": "/work", "returncode": 0, "stderr": "", "stdout": json.dumps({"endpoints": [
        route("/bad", "/other/api.py"), route("/save", "/work/api.py")]})}])
    premap.write(manifest)
    entry_points.write(manifest, sources=(noir,), runner=run)
    for _ in range(2):
        rows, gaps = evidence(manifest)
        assert [(r["path"], r["symbol"]) for r in rows] == [("/save", "api.py::save")]
        assert [(g["kind"], g.get("path")) for g in gaps] == [("outside_snapshot", "/other/api.py")]
        links = flows.cached_links(manifest, [])
        assert gaps[0] in links["source_gaps"]
        assert any(row["symbol"] == "api.py::save" and row.get("path") == "/save" for row in links["entries"])
    assert run.call_count == 1


def test_a_framework_source_runs_only_for_a_framework_the_stack_found():
    """`find_entry_points` follows the stack: a source `registry_build.READERS` names runs for an id of it the stack found, Noir
    on every project, and without the stack's ids (None) every source runs. Each source READERS names is one of `SOURCES`."""
    from daodan.core.registry_build import READERS
    readers = {entry_points._reader(source) for source in entry_points.SOURCES}
    assert {path for path in READERS.values() if path.startswith("entry_points/")} == readers - {"entry_points/noir.py"}
    assert entry_points._chosen(None, None) == entry_points.SOURCES
    assert entry_points._chosen(None, []) == (noir,)
    assert entry_points._chosen(None, ["remixrun", "tailwind"]) == (noir, react_router)


def test_unknown_method_stays_explicit_and_sibling_modules_keep_their_own_routes():
    endpoint = {"url": "/health", "protocol": "http", "handler": {"path": "/work/shared.py", "name": "health"}}
    [route] = noir.rows({"endpoints": [endpoint]}, "/work")
    assert "method" in route and route["method"] is None
    first = {**route, "reader": "next", "module": "a", "method": "GET", "schema": "/health"}
    second = {**first, "reader": "noir", "module": "b"}
    assert entry_points.one_entry([first, second]) == [first, second]
    unknown = {**second, "method": None, "module": "a"}
    assert entry_points.one_entry([first, unknown]) == [first, unknown]


@pytest.mark.parametrize("expr, expected", [
    ("this.send.bind(this)", True), ("this.send.bind(other)", False), ("this.send.bind(this, 1)", False),
    ("other.send.bind(this)", False), ("this.save.bind(this)", False), ("this.send()", False),
])
def test_bound_method_follows_only_the_same_receiver_and_member(expr, expected):
    from daodan.core import entries
    source = expr.encode()
    value = entries._parse(source, "javascript").named_children[0].named_children[0]
    assert entries._bound_receiver(value, source, "send") is expected


def test_step_six_keeps_declared_starts_across_modules_without_reconstructing_in_flows(tmp_path):
    files = {f"{root}/package.json": '{"scripts":{"start":"node secret-argument.js"}}' for root in ("ui", "tools/ui")}
    _, manifest = manifest_of(tmp_path, files)
    report = premap.write(manifest)
    assert len(report["starts"]) == 2
    record = entry_points.write(manifest, sources=(), stated=report)
    direct, gaps = entry_points.rows(record)
    assert {row["declared_in"] for row in direct} == {start["declared_in"] for start in report["starts"]}
    assert all(row["gap"] and row["reader"] == "manifesto" for row in direct)
    assert "secret-argument" not in json.dumps(direct)
    assert evidence(manifest) == (direct, gaps)
    assert entry_points._premap_inputs({**report, "starts": []}) != record["binding"]["premap"]


def test_the_entry_points_keep_direct_framework_declarations_even_when_the_stack_misses_them(tmp_path):
    """Only a change in effective sources invalidates the record."""
    from daodan.core import stack_recognition
    from daodan.core.snapshot_store import inventory_digest, open_snapshot
    from test_codebase_map_premap_nextjs import listed
    _, manifest = manifest_of(tmp_path, {"web/package.json": '{"dependencies": {"next": "15.0.0"}}\n'})
    with open_snapshot(manifest) as store:
        digest = inventory_digest(store)
    asked = []

    def run(commands):
        asked.extend(command["tool"] for command in commands)
        return [{"root": "/work", **({"returncode": 0, "stdout": '{"endpoints": []}', "stderr": ""} if command["tool"] == "noir"
                                     else listed())} for command in commands]

    def stack(ids, inventory=digest, ran="ran", strength="declared"):
        stack_recognition._publish(manifest, {
            "schema": stack_recognition.SCHEMA, "inventory_digest": inventory,
            "checkers": [{"checker": "stack-analyser", "state": ran}],
            "found": [{"id": ident, "category": "framework",
                       "signs": [{"source": "stack-analyser", "strength": strength}]} for ident in ids]})

    stack(["nodejs"])
    premap.write(manifest)
    record = entry_points.ensure(manifest, sources=(noir, nextjs), runner=run)
    assert [s["source"].partition("@")[0] for s in record["sources"]] == ["noir", "next"] and nextjs.NAME in asked
    assert entry_points.state(manifest, sources=(noir, nextjs), runner=run)["state"] == "fresh"
    stack(["nextjs"], strength="mentioned")
    assert entry_points.state(manifest, sources=(noir, nextjs), runner=run)["state"] == "fresh"
    stack(["nextjs", "nodejs"])
    assert entry_points.state(manifest, sources=(noir, nextjs), runner=run)["state"] == "fresh"
    record = entry_points.ensure(manifest, sources=(noir, nextjs), runner=run)
    assert [s["source"].partition("@")[0] for s in record["sources"]] == ["noir", "next"] and nextjs.NAME in asked
    for other in ({"inventory": "another"}, {"ran": "failed"}):  # every source again
        stack([], **other)
        assert entry_points.state(manifest, sources=(noir, nextjs), runner=run)["state"] == "fresh"


def test_the_entry_points_are_a_step_of_their_own_after_scan(tmp_path):
    """`scan` writes the pre-map and no entry point; `find_entry_points`, the step after it, writes their record and says what
    it does under its own name."""
    from daodan.core import pipeline
    _, manifest = manifest_of(tmp_path, {"api.py": "def submit():\n    pass\n"})
    result = pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    assert "failed" not in result["find_modules"] and not entry_points.path(manifest).exists()
    seen = []
    result = pipeline.run(manifest, listeners=[seen.append], start="find_entry_points", stop="find_entry_points",
                          fast_scan=True)
    assert result["find_entry_points"]["entry_points"] == str(entry_points.path(manifest))
    assert entry_points.state(manifest)["state"] == "fresh"
    assert {event["step"] for event in seen} == {"find_entry_points"}


def test_find_entry_points_reports_declaration_gaps_on_bus_and_in_summary(tmp_path):
    from daodan.core import pipeline

    _, manifest = manifest_of(tmp_path, {
        "package.json": '{"dependencies": {"react-router-dom": "^7.0.0"}}\n',
        "src/app.js": "export function run() {}\n",
    })
    pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    seen = []
    result = pipeline.run(manifest, listeners=[seen.append], start="find_entry_points", stop="find_entry_points",
                          fast_scan=True)
    record = entry_points.read_record(manifest)
    assert record["declaration_gaps"]
    assert any("react-router-dom" in g["detail"] for g in record["declaration_gaps"])
    assert result["find_entry_points"]["gaps"] == (len(record["gaps"]) + len(record["declaration_gaps"])
                                                  + result["find_entry_points"]["address_sites"]["gaps"])
    emitted = [e["data"]["gap"] for e in seen if e["kind"] == "gap" and e["step"] == "find_entry_points"]
    for gap in record["declaration_gaps"]:
        assert gap in emitted
    fresh = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points", fast_scan=True)
    assert fresh["find_entry_points"]["gaps"] == result["find_entry_points"]["gaps"]


def test_frameworks_folders_recognizes_npm_aliases_and_ignores_shadowed_names():
    from types import SimpleNamespace
    from daodan.core.entry_points import frameworks

    files = {
        "aliased/package.json": json.dumps({"dependencies": {"my-next": "npm:next@^15.5.0"}}),
        "scoped/package.json": json.dumps({"devDependencies": {"ng": "NpM:@angular/core@^20.0.0"}}),
        "shadowed/package.json": json.dumps({"dependencies": {"next": "npm:other@^1.0.0"}}),
        "invalid/package.json": json.dumps({"dependencies": {"bad": "npm:./local", "nested": "npm:next@npm:other"}}),
        "plain/package.json": json.dumps({"dependencies": {"next": "16.0.0"}}),
        "peer/package.json": json.dumps({"peerDependencies": {"my-next": "npm:next@^15.5.0"}}),
    }
    inventory = SimpleNamespace(files=list(files), text=files.__getitem__)
    context = SimpleNamespace(inventory=inventory, stated={})
    assert frameworks.folders(context, ("next",)) == ["aliased", "plain"]
    assert frameworks.folders(context, ("@angular/core",)) == ["scoped"]
    assert frameworks.package_version(context, "aliased", ("next",)) == "^15.5.0"
    assert frameworks.package_version(context, "plain", ("next",)) == "16.0.0"
    assert frameworks.package_version(context, "shadowed", ("next",)) is None

    catalog_files = {"cat/package.json": json.dumps({"dependencies": {"my-next": "catalog:"}})}
    cat_ctx = SimpleNamespace(
        inventory=SimpleNamespace(files=list(catalog_files), text=catalog_files.__getitem__),
        stated={"packages": [{"ecosystem": "npm", "name": "my-next", "package_name": "next",
                              "group": "dependencies", "declared_in": "cat/package.json#L1", "version": "^15.5.0"}]},
    )
    assert frameworks.folders(cat_ctx, ("next",)) == ["cat"]
    assert frameworks.package_version(cat_ctx, "cat", ("next",)) == "^15.5.0"


def test_inline_bound_method_resolves_and_extra_bound_args_emit_gap(tmp_path):
    from daodan.core import entries

    source = (
        "class Panel {\n"
        "  constructor() {\n"
        "    this.onPartial = this.onPartial.bind(this, 42);\n"
        "  }\n"
        "  init(button, other) {\n"
        "    button.addEventListener('click', this.onClick.bind(this));\n"
        "    button.addEventListener('click', this.onClick.bind(this, 1));\n"
        "    button.addEventListener('click', this.onPartial);\n"
        "    button.addEventListener('click', this.onClick.bind(other));\n"
        "  }\n"
        "  onClick() {}\n"
        "  onPartial(x) {}\n"
        "}\n"
    )
    _, manifest = manifest_of(tmp_path, {"panel.js": source})
    rows = [r for r in entries._stored_rows(manifest) if r.get("event") == "click"]
    by_site = {r["site"]: r for r in rows}
    assert by_site["panel.js:6"]["symbol"] == "panel.js::Panel.onClick"
    assert by_site["panel.js:6"].get("gap") is None
    assert by_site["panel.js:6"]["handler_source"] == "classe"
    assert "extra arguments" in by_site["panel.js:7"]["gap"]
    assert by_site["panel.js:7"]["symbol"] == "panel.js::Panel.init"
    assert "extra arguments" in by_site["panel.js:8"]["gap"]
    assert by_site["panel.js:8"]["symbol"] == "panel.js::Panel.init"
    assert "panel.js:9" not in by_site


def test_entry_points_inputs_track_helper_scripts_and_queries(monkeypatch):
    from pathlib import Path
    from daodan.core.router import CatalogRouter

    assert isinstance(entry_points._READER_ROUTER, CatalogRouter)
    base = entry_points._inputs("d", "/root", "p", entry_points.SOURCES)
    real_read_bytes = Path.read_bytes
    for name in ("angular_templates.mjs", "astro_templates.mjs", "next_routes.mjs", "nuxt_pages.mjs", "entry-queries.json"):
        monkeypatch.setattr(
            Path, "read_bytes",
            lambda self, target=name: b"modified" if self.name == target else real_read_bytes(self),
        )
        assert entry_points._inputs("d", "/root", "p", entry_points.SOURCES) != base, name


def test_ipc_command_adapter_emits_gap_when_target_has_no_graph_node():
    from types import SimpleNamespace
    from daodan.core import link_strategies

    facts = SimpleNamespace(
        declarations={"src-tauri/src/lib.rs::save_item": {"file": "src-tauri/src/lib.rs", "line": 10}},
        node=lambda _ident: None,
    )
    ref = {
        "kind": "call",
        "file": "src/ui.ts",
        "span": [5, 2, 5, 18],
        "target_id": "src-tauri/src/lib.rs::save_item",
        "lexical_target_id": "src-tauri/src/lib.rs::save_item",
        "tauri_command": "save_item",
    }
    match, gap = link_strategies.IpcCommandAdapter().match_ref(ref, facts, "src/ui.ts::save", "src/ui.ts:5")
    assert match is None
    assert gap == {
        "site": "src/ui.ts:5",
        "symbol": "src/ui.ts::save",
        "reason": "Tauri invoke: target function has no graph node",
    }
