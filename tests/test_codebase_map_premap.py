"""The pre-map: its record, the join of sources, model commands read from stored outputs, the declared gaps."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

from jvm_answers import gradle_answer

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core.pipeline import FindModules  # noqa: E402
from daodan.core import premap  # noqa: E402
from daodan.core.premap import cargo, go, module_graph, npm, renovate, tsc, uv  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.module_inventory import StaleSource  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from tests.fixtures.premap.outputs import record as outputs_record  # noqa: E402
from tests.fixtures.premap.recording import answers  # noqa: E402

FIXTURES = Path(__file__).with_name("fixtures") / "premap"
PROJECTS = json.loads((FIXTURES / "projects.json").read_text(encoding="utf-8"))


def build(tmp_path, name, *, sources=None, extra=None, runner=None):
    project = tmp_path / "proj"
    for rel, text in {**PROJECTS[name], **(extra or {})}.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return project, manifest, premap.write(manifest, sources=sources, runner=runner)


def replay(name):
    """The runner of the case's recorded answers (`recording.answers`: `outputs/record.py` records each tool's again
    but those it refuses, `OWN`, with the same answers for the other tools)."""
    table = answers(name)
    return lambda commands: [table[json.dumps(command, sort_keys=True)] for command in commands]


def test_the_tests_replay_the_answers_of_typescript_only_at_tsc_version(monkeypatch, tmp_path):
    """After a bump of TypeScript the tests refuse the recording, and the outputs recorder still plans TypeScript's
    commands on the case, the getPathsBasePath script last (`tsc.BASES`): it reads the other tools' answers unchecked,
    as it records TypeScript's again first."""
    monkeypatch.setattr(tsc, "VERSION", "0.0.0")
    with pytest.raises(AssertionError, match="record it again, tests/fixtures/premap/outputs/record.py tsc tsc_alias"):
        answers("tsc_alias")
    monkeypatch.setattr(outputs_record, "WORK", tmp_path / "work")
    commands, _, _ = outputs_record._asked("tsc", "tsc_alias", *outputs_record._case("tsc_alias"))
    assert len(commands) == 5 and commands[-1]["argv"][:len(tsc.BASES)] == tsc.BASES


def test_the_outputs_recorder_refuses_a_tool_the_pre_map_does_not_ask(monkeypatch, tmp_path):
    """A tool of the entry points, which `premap.write` never asks, stops the outputs recorder with the reason."""
    monkeypatch.setattr(outputs_record, "WORK", tmp_path / "work")
    with pytest.raises(SystemExit, match="tsc_alias: the pre-map asks next nothing here: a framework tool of the entry"):
        outputs_record._asked("next", "tsc_alias", *outputs_record._case("tsc_alias"))


def part(source, rank, **facts):
    return {"source": source, "rank": rank, "facts": facts}


def unit(root, kind, name, **fields):
    return {"root": root, "kind": kind, "name": name, **fields}


def by_root(record, kind):
    return {u["root"]: u for u in record["units"] if u["kind"] == kind}


def origins(record, eco):
    return {row["path"]: row["origins"] for row in record.get("package_origins", ()) if row["ecosystem"] == eco}


def gaps(record, kind):
    return [g for g in record["gaps"] if g["kind"] == kind]


class Missing(Exception):
    def __init__(self):
        super().__init__("no tool")
        self.reason, self.install = "tool not installed", "install the tool"


def fake(name, rank, run):
    return SimpleNamespace(NAME=name, VERSION="1", RANK=rank, run=run)


# ------------------------------------------------------------------ record

def test_premap_beside_the_manifest_every_fact_with_its_source(tmp_path):
    _, manifest, record = build(tmp_path, "mixed")
    on_disk = json.loads(premap.path(manifest).read_text(encoding="utf-8"))
    assert premap.path(manifest).parent == manifest.parent
    assert on_disk == record and record["schema"] == premap.SCHEMA
    assert {(u["root"], u["kind"], u["name"]) for u in record["units"]} == {
        (".", "python-project", "acme")}
    assert any(g["path"] == "web/package.json" for g in gaps(record, "model_unit_missing"))
    assert all(item["sources"] and all("@" in s for s in item["sources"]) for item in record["units"])
    assert {s["source"].split("@")[0]: s["state"] for s in record["sources"]} == {
        "documented-setup": "not_needed",
        "modules.py": "ran", "python-build": "not_needed", "requirements": "not_needed", "npm-files": "ran", "jvm-files": "not_needed",
        "gitmodules": "not_needed", "python-tests": "not_needed", "npm-tests": "not_needed", "npm-start": "not_needed", "composer-scripts": "not_needed", "procfile": "not_needed", "devcontainer": "not_needed", "autotools": "not_needed",
        "vcpkg": "not_needed", "renovate": "not_run", "compose": "not_needed", "profiles": "not_needed", "profiles-files": "not_needed",
        "buildkit": "not_needed", "stack-analyser": "not_needed",
        "go": "not_needed", "cargo": "not_needed", "nextest": "not_needed",
        "uv": "not_needed", "poetry": "not_needed", "uv-pip": "not_needed", "tox": "not_needed",
        "tsc": "not_needed", "angular-workspace": "not_needed", "npm": "not_run", "npm-installed": "not_run", "nx": "not_needed", "lerna": "not_needed", "turbo": "not_needed", "cmake": "not_needed",
        "meson": "not_needed", "bazel": "not_needed",
        "make": "not_needed", "autotools-model": "not_needed", "ant": "not_needed", "zig": "not_needed", "clojure": "not_needed",
        "project-files": "not_needed",
        "gradle": "not_needed", "maven": "not_needed",
        "just": "not_needed", "mise": "not_needed", "task": "not_needed",
        "sbt": "not_needed", "dotnet": "not_needed"}
    assert all(u["run"] == {"executes_project_code": False, "reason": ""} for u in record["units"])
    assert "needs" not in record


def test_fresh_until_the_snapshot_changes(tmp_path):
    project, manifest, _ = build(tmp_path, "mixed")
    assert premap.state(manifest)["state"] == "fresh"
    (project / "web" / "index.js").write_text("export const b = 2;\n", encoding="utf-8")
    snapshot.read_project(project, manifest)
    assert premap.state(manifest)["state"] == "stale"
    assert FindModules.ensure_premap(manifest)["schema"] == premap.SCHEMA
    assert premap.state(manifest)["state"] == "fresh"


def test_a_lockfile_edit_invalidates_the_pre_map(tmp_path):
    project, manifest, _ = build(tmp_path, "mixed", extra={"web/yarn.lock": "# first\n"})
    assert premap.state(manifest)["state"] == "fresh"
    (project / "web/yarn.lock").write_text("# second\n", encoding="utf-8")
    snapshot.read_project(project, manifest)
    assert premap.state(manifest)["state"] == "stale"


def test_a_failed_source_is_retried_with_a_runner(tmp_path):
    attempts = []

    def read(_context):
        attempts.append(1)
        if len(attempts) == 1:
            raise TimeoutError("temporary failure")
        return {"facts": {}}

    sources = [fake("reader", "reader", read)]
    _, manifest, before = build(tmp_path, "mixed", sources=sources)
    assert before["sources"][0]["state"] == "failed"
    after = FindModules.ensure_premap(manifest, sources=sources, runner=lambda _commands: [])
    assert after["sources"][0]["state"] == "ran"


def test_an_added_file_no_reader_reads_makes_the_premap_stale(tmp_path):
    """Unread files are no inventory rows, so the digest alone would keep a `no_analyzer` gap fresh and old."""
    project, manifest, _ = build(tmp_path, "mixed")
    assert premap.state(manifest)["state"] == "fresh"
    (project / "extra.rb").write_text("puts 1\n", encoding="utf-8")
    snapshot.read_project(project, manifest)
    assert premap.state(manifest)["state"] == "stale"
    assert FindModules.ensure_premap(manifest)["schema"] == premap.SCHEMA
    assert premap.state(manifest)["state"] == "fresh"


def test_a_record_holds_no_dependencies_whatever_the_sources_say(tmp_path):
    """The libraries a unit uses are its analyzer's, resolved by the build tool while it indexes: a source that
    states them fails, and the record keeps the structure of the others."""
    stating = fake("lister", "reader", lambda context: {"facts": {
        "units": [unit(".", "python-project", "acme")],
        "dependencies": [{"unit": "acme", "name": "requests", "declared": ">=2", "declared_in": "pyproject.toml"}]}})
    _, _, record = build(tmp_path, "mixed", sources=[*premap.SOURCES, stating])
    assert "dependencies" not in record and record["units"]
    assert {s["source"]: s["state"] for s in record["sources"]}["lister@1"] == "failed"
    [gap] = [g for g in gaps(record, "source_failed") if g["source"] == "lister@1"]
    assert "dependencies" in gap["detail"]
    assert not any("lister@1" in u["sources"] for u in record["units"])


# -------------------------------------------------------------------- join

def test_two_sources_agreeing_make_one_fact_with_both_sources():
    joined = premap.join([part("a@1", "reader", units=[unit(".", "go-module", "example.com/m", manifest="go.mod")]),
                          part("b@2", "model", units=[unit(".", "go-module", "example.com/m", source_roots=["."])])])
    assert joined["units"] == [{"root": ".", "kind": "go-module", "name": "example.com/m", "source_roots": ["."],
                                "manifest": "go.mod", "sources": ["b@2", "a@1"]}]


def test_the_model_value_stays_and_the_reader_value_goes_to_conflicts():
    joined = premap.join([part("reader@1", "reader", units=[unit(".", "gradle-project", "shop")]),
                          part("gradle@9", "model", units=[unit(".", "gradle-project", ":")])])
    [only] = joined["units"]
    assert only["name"] == ":" and only["sources"] == ["gradle@9", "reader@1"]
    assert only["conflicts"] == [{"field": "name", "value": "shop", "source": "reader@1", "kept_from": "gradle@9"}]


def test_two_model_commands_disagreeing_keep_the_first_declared():
    joined = premap.join([part("cargo@1", "model", toolchains=[{"tool": "rust", "version": "1.80", "declared_in": "Cargo.toml"}]),
                          part("rustup@1", "model", toolchains=[{"tool": "rust", "version": "1.80.0", "declared_in": "Cargo.toml"}])])
    [only] = joined["toolchains"]
    assert only["version"] == "1.80" and only["sources"] == ["cargo@1", "rustup@1"]
    assert only["conflicts"] == [{"field": "version", "value": "1.80.0", "source": "rustup@1", "kept_from": "cargo@1"}]


def test_a_field_one_source_does_not_give_is_no_conflict():
    reader = unit(".", "python-project", "Acme_Cli", manifest="pyproject.toml")
    model = unit(".", "python-project", "acme-cli", manifest="pyproject.toml", source_roots=["src"])
    joined = premap.join([part("a@1", "reader", units=[reader]), part("b@1", "model", units=[model])])
    [only] = joined["units"]  # names fold as PEP 503 does
    assert only["source_roots"] == ["src"] and "conflicts" not in only and only["sources"] == ["b@1", "a@1"]


def test_the_origins_two_sources_state_for_one_folder_add_up():
    """`registries` is where some of a unit's dependencies come from, as each source reads it (a lock's indexes, a
    manifest's VCS URLs): two sources add up, and neither is a conflict."""
    git, index = "https://github.com", "https://pypi.example.org"
    pypi = "https://pypi.org"
    def said(**names):
        return [{"ecosystem": "pypi", "path": ".", "origins": names}]
    reader = part("a@1", "reader", units=[unit(".", "python-project", None, registries=[git])],
                  package_origins=said(tool=git, lib=git, six=pypi, other=index, near=index, far="?"))
    model = part("b@1", "model", units=[unit(".", "python-project", None, registries=[git, index])],
                 package_origins=said(lib=index, six=index, other=pypi, near="?", far=pypi, **{"==": pypi}))
    joined = premap.join([reader, model])
    [only], [row] = joined["units"], joined["package_origins"]
    assert only["registries"] == [git, index] and "conflicts" not in only and "conflicts" not in row
    # Of two, the model's word on one package, unless it alone says that the package is a public one.
    assert row["origins"] == {"tool": git, "lib": index, "six": index, "other": index, "==": pypi, "near": index,
                              "far": pypi}  # any says more than `?`, a lock that does not say
    with pytest.raises(TypeError, match="package_origins: invalid origins"):
        premap._check_rows({"package_origins": said(lib=None)})


def test_a_start_without_what_the_plan_reads_is_refused_where_it_is_said():
    """The start plan reads these fields with no default: a source that leaves one out is said there, not in the run."""
    command = {"root": ".", "declared_in": "package.json#scripts.start", "argv": ["npm", "start"], "port": None,
               "needs_build": False}
    image = {**command, "argv": None, "image": {"dockerfile": "Dockerfile"}, "port": 8080}
    premap._check_rows({"starts": [command, image]})
    for wrong in ({"root": ""}, {"declared_in": None}, {"needs_build": None}, {"port": "8080"}, {"argv": None}):
        with pytest.raises((TypeError, ValueError), match="starts: "):
            premap._check_rows({"starts": [{**command, **wrong}]})


def test_config_keys_join_one_by_one():
    joined = premap.join([part("a@1", "reader", units=[unit("app", "npm-package", "app", config={"tsconfig": ["app/tsconfig.json"]})]),
                          part("b@1", "model", units=[unit("app", "npm-package", "app", config={"paths": {"@/*": ["app/src/*"]},
                                                                                             "tsconfig": ["app/tsconfig.json"]})])])
    [only] = joined["units"]
    assert only["config"] == {"paths": {"@/*": ["app/src/*"]}, "tsconfig": ["app/tsconfig.json"]}
    assert "conflicts" not in only


def test_a_source_that_covers_a_folder_supersedes_the_units_it_does_not_state_there():
    model = {**part("cmake@4", "model", units=[unit("core", "cmake-target", "calc_core")]),
             "covers": {"cmake-target": [".", "core"]}}
    reader = part("modules.py@1", "reader", units=[unit(".", "cmake-target", "calc"), unit("core", "cmake-target", None),
                                                   unit("tools", "cmake-target", "gen"), unit(".", "npm-package", "web")])
    joined = premap.join([reader, model])
    assert sorted((u["root"], u["kind"], u["name"]) for u in joined["units"]) == [
        (".", "npm-package", "web"), ("core", "cmake-target", "calc_core"), ("tools", "cmake-target", "gen")]
    [gap] = joined["superseded"]
    assert gap["path"] == "." and "calc" in gap["detail"] and "cmake@4" in gap["detail"]


def test_a_source_that_covers_a_kind_at_a_path_closes_the_other_sources_gaps_of_that_kind_there(tmp_path):
    """`covers` holds for gaps as for units: a gap of that kind at that path that another source states goes; the
    covering source's own gap, a gap at another path and one of another kind stay; with the model deferred, nothing
    goes."""
    stated = [{"kind": "toolchain_undeclared", "path": ".", "detail": "read"},
              {"kind": "toolchain_undeclared", "path": "api/pom.xml", "detail": "read"},
              {"kind": "manifest_partial", "path": ".", "detail": "read"}]
    files = fake("files", "reader", lambda context: {"facts": {}, "gaps": stated})
    answered = model("answered", lambda context: [{"tool": "go", "argv": ["go"], "cwd": ".", "env": {}}],
                     lambda context, commands, results: {
                         "facts": {}, "covers": {"toolchain_undeclared": ["."]},
                         "gaps": [{"kind": "toolchain_undeclared", "path": ".", "detail": "its own"}]})
    _, _, record = build(tmp_path, "mixed", sources=(files, answered), runner=lambda commands: [
        {"returncode": 0, "stdout": "", "stderr": "", "root": "/p"} for _ in commands])
    assert sorted((g["kind"], g["path"], g["source"]) for g in record["gaps"]
                  if g["kind"] in ("toolchain_undeclared", "manifest_partial")) == [
        ("manifest_partial", ".", "files@1"), ("toolchain_undeclared", ".", "answered@1"),
        ("toolchain_undeclared", "api/pom.xml", "files@1")]
    _, _, fast = build(tmp_path / "fast", "mixed", sources=(files, answered))
    assert ("toolchain_undeclared", ".", "files@1") in {(g["kind"], g.get("path"), g["source"]) for g in fast["gaps"]}


def test_two_entries_of_one_source_never_merge():
    joined = premap.join([part("cmake@3", "model", units=[unit("lib", "cmake-target", "core"), unit("lib", "cmake-target", "cli")]),
                          part("reader@1", "reader", units=[unit("lib", "cmake-target", "core")])])
    assert sorted((u["name"], tuple(u["sources"])) for u in joined["units"]) == [
        ("cli", ("cmake@3",)), ("core", ("cmake@3", "reader@1"))]


def test_the_join_of_several_sources_keeps_its_entries_values_and_order():
    """The join's every rule at once, its whole answer pinned: a looser identity level where a stricter one has no field,
    PEP 503 names, a file's line, argv in any order; several entries at the first level that matches are none, two
    of one source never merge, a source matches an entry once; `null` is not the name of a unit without one."""
    parts = [
        part("scan@1", "scanner", units=[unit("web", "npm-package", "web"), unit("lib", "python-project", "acme.lib")]),
        part("files@1", "reader",
             units=[unit("lib", "python-project", "Acme_Lib", manifest="lib/pyproject.toml"),
                    unit("web", "npm-package", "web", manifest="web/package.json", registries=["https://a.example"]),
                    unit("app", "cargo-crate", "app"), unit("app", "cargo-crate", "app-cli")],
             toolchains=[{"tool": "node", "declared_in": "web/.nvmrc", "version": "20"}],
             prepares=[{"root": "web", "argv": ["npm", "ci"], "declared_in": "ci.yml#L3"}],
             command_files=[{"path": "Makefile", "nodes": [{"id": "Makefile:a"}], "partial": False}]),
        part("npm@10", "model",
             units=[unit("web", "npm-package", "@acme/web", manifest="web/package.json", source_roots=["web/src"],
                         registries=["https://b.example", "https://a.example"],
                         config={"tsconfig": ["web/tsconfig.json"]})],
             toolchains=[{"tool": "node", "declared_in": "web/.nvmrc#L1", "version": "20.1"}],
             prepares=[{"root": "web", "argv": ["ci", "npm"], "declared_in": "ci.yml#L3"}],
             command_files=[{"path": "Makefile", "nodes": [{"id": "Makefile:b"}, {"id": "Makefile:a"}], "partial": True}]),
        {**part("cargo@1", "model", units=[unit("app", "cargo-crate", None), unit("tools", "cargo-crate", "gen"),
                                           unit("tools", "cargo-crate", "gen2"), unit("x", "cargo-crate", None),
                                           unit("x", "cargo-crate", "other")]),
         "covers": {"cargo-crate": ["tools"]}},
        part("uv@1", "model", units=[unit("lib", "python-project", "acme-lib", source_roots=["lib/src"]),
                                     unit("lib", "python-project", "acme-lib", source_roots=["lib/other"])]),
        part("old@1", "reader", units=[unit("tools", "cargo-crate", "tools"), unit("x", "cargo-crate", "null")]),
    ]
    assert premap.join(parts) == {
        "units": [
            {"sources": ["npm@10", "files@1", "scan@1"], "root": "web", "kind": "npm-package", "name": "@acme/web",
             "manifest": "web/package.json", "source_roots": ["web/src"],
             "registries": ["https://a.example", "https://b.example"], "config": {"tsconfig": ["web/tsconfig.json"]},
             "conflicts": [{"field": "name", "value": "web", "source": "files@1", "kept_from": "npm@10"},
                           {"field": "name", "value": "web", "source": "scan@1", "kept_from": "npm@10"}]},
            {"sources": ["cargo@1", "files@1"], "root": "app", "kind": "cargo-crate", "name": None,
             "conflicts": [{"field": "name", "value": "app", "source": "files@1", "kept_from": "cargo@1"}]},
            {"sources": ["cargo@1"], "root": "tools", "kind": "cargo-crate", "name": "gen"},
            {"sources": ["cargo@1"], "root": "tools", "kind": "cargo-crate", "name": "gen2"},
            {"sources": ["cargo@1"], "root": "x", "kind": "cargo-crate", "name": None},
            {"sources": ["cargo@1"], "root": "x", "kind": "cargo-crate", "name": "other"},
            {"sources": ["uv@1"], "root": "lib", "kind": "python-project", "name": "acme-lib", "source_roots": ["lib/src"]},
            {"sources": ["uv@1"], "root": "lib", "kind": "python-project", "name": "acme-lib",
             "source_roots": ["lib/other"]},
            {"sources": ["files@1"], "root": "lib", "kind": "python-project", "name": "Acme_Lib",
             "manifest": "lib/pyproject.toml"},
            {"sources": ["files@1"], "root": "app", "kind": "cargo-crate", "name": "app-cli"},
            {"sources": ["old@1"], "root": "x", "kind": "cargo-crate", "name": "null"},
            {"sources": ["scan@1"], "root": "lib", "kind": "python-project", "name": "acme.lib"}],
        "toolchains": [{"sources": ["npm@10", "files@1"], "tool": "node", "declared_in": "web/.nvmrc#L1",
                        "version": "20.1",
                        "conflicts": [{"field": "version", "value": "20", "source": "files@1", "kept_from": "npm@10"}]}],
        "prepares": [{"sources": ["npm@10", "files@1"], "root": "web", "argv": ["ci", "npm"], "declared_in": "ci.yml#L3"}],
        "command_files": [{"sources": ["npm@10", "files@1"], "path": "Makefile",
                           "nodes": [{"id": "Makefile:b"}, {"id": "Makefile:a"}], "partial": True}],
        "superseded": [{"kind": "superseded", "path": "tools", "source": premap.RULE,
                        "detail": "cargo-crate tools of old@1: cargo@1 answers for this folder without it"}]}


def test_a_facet_no_source_gives_is_absent():
    joined = premap.join([part("a@1", "reader", units=[unit(".", "go-module", "m")])])
    assert "toolchains" not in joined and "excluded" not in joined


# ----------------------------------------------------------------- sources

def test_an_unavailable_or_failing_source_is_a_gap_and_states_nothing(tmp_path):
    def missing(context):
        raise Missing()

    def broken(context):
        raise RuntimeError("exit 2: bad flag")

    sources = [*premap.SOURCES, fake("tool", "model", missing), fake("other", "model", broken)]
    _, _, record = build(tmp_path, "mixed", sources=sources)
    states = {s["source"]: s for s in record["sources"]}
    assert states["tool@1"]["state"] == "unavailable" and states["other@1"]["state"] == "failed"
    found = {g["source"]: g for g in record["gaps"] if g["kind"] in ("source_unavailable", "source_failed")}
    assert found["tool@1"] == {"kind": "source_unavailable", "source": "tool@1", "detail": "tool not installed",
                               "cause": "tool not installed", "remedy": "install the tool"}
    assert found["other@1"]["kind"] == "source_failed" and "bad flag" in found["other@1"]["detail"]
    assert "bad flag" in found["other@1"]["cause"] and found["other@1"]["remedy"]
    assert not any(s in ("tool@1", "other@1") for item in record["units"] for s in item["sources"])


@pytest.mark.parametrize("kind", ["command_origin_missing", "config_outside_units", "no_start_command",
                                  "build_command_missing"])
def test_a_source_gap_with_no_remedy_takes_the_one_of_its_kind_and_a_stated_one_stays(kind):
    """`_explain`: a source's gap that states no remedy takes its kind's (`_REMEDIES`), its detail the cause; a remedy
    or cause the source states is kept. A kind whose remedy depends on the site is not in the table."""
    bare = {"kind": kind, "path": "a/b.json", "detail": "why", "source": "s@1"}
    assert premap._explain(bare) == {**bare, "cause": "why", "remedy": premap._REMEDIES[kind]}
    stated = {**bare, "cause": "its cause", "remedy": "its remedy"}
    assert premap._explain(stated) == stated
    assert not {"toolchain_undeclared", "model_not_run"} & set(premap._REMEDIES)


def test_no_source_of_the_premap_writes_the_rows_of_the_entry_points(tmp_path):
    """Noir and the frameworks' own tools are `find_entry_points`' (`entry_points.SOURCES`, `entry-points.json`): the pre-map has
    no facet for their rows, so a source of it that stated one fails as a source does, and the pre-map holds none."""
    from daodan.core import entry_points
    rows = {"noir_entries", "framework_entries", "tool_versions"}
    assert not rows & set(premap.IDENTITY) and set(entry_points.IDENTITY) == rows
    assert not set(premap.SOURCES) & set(entry_points.SOURCES)
    stray = fake("stray", "reader", lambda context: {"facts": {"noir_entries": [{"site": "app.py:1"}]}})
    _, _, record = build(tmp_path, "mixed", sources=[*premap.SOURCES, stray])
    assert {s["source"]: s["state"] for s in record["sources"]}["stray@1"] == "failed" and not rows & set(record)


def test_a_source_with_nothing_to_read_is_not_needed(tmp_path):
    sources = [*premap.SOURCES, fake("extra", "reader", lambda context: None)]
    _, _, record = build(tmp_path, "mixed", sources=sources)
    assert {s["source"]: s["state"] for s in record["sources"]}["extra@1"] == "not_needed"


@pytest.mark.parametrize("kind", ["model_failed", "system_packages_failed"])
def test_a_model_that_failed_or_ran_without_its_packages_is_read_again_with_a_container(kind):
    """An archive of Ubuntu that did not answer is no answer to keep."""
    record = {"sources": [{"source": "cmake@1", "state": "ran"}], "gaps": [{"kind": kind, "source": "cmake@1", "detail": "why"}]}
    assert premap.freshness(record, runner=object())["state"] == "stale"
    assert premap.freshness({**record, "gaps": []}, runner=object())["state"] != "stale"


def test_a_manifest_its_failed_model_names_is_one_gap_and_the_remedy_follows_the_state():
    inventory = SimpleNamespace(files=["api/App.csproj", "web/package.json", "go.mod"], headers={}, _uv_manifests=set())
    record = {"units": [], "sources": [{"source": "dotnet@1", "state": "ran"}, {"source": "npm@1", "state": "not_run"}]}
    failed = [{"kind": "model_failed", "source": "dotnet@1", "path": "api/App.csproj", "detail": "dotnet msbuild: error"}]
    missing = {gap["path"]: gap for gap in module_graph.missing_units(record, inventory, failed)}
    assert set(missing) == {"web/package.json", "go.mod"}  # the csproj's cause is the model's own gap
    assert missing["web/package.json"]["remedy"] == module_graph.REMEDIES["not_run"]
    assert missing["go.mod"]["remedy"] == module_graph.REMEDIES["not selected"]


def test_a_manifest_a_source_cannot_read_is_that_gap_until_its_build_tool_answers():
    """While the build tool has not answered, a `manifest_unreadable` of any source at the file is its cause; once it ran,
    its own answer decides. A declaration inside the file (`#`) or another file of its folder is not the manifest."""
    inventory = SimpleNamespace(files=["web/package.json", "app/package.json", "lib/package.json", "pom.xml",
                                       "core/pom.xml", "Cargo.toml"], headers={}, _uv_manifests=set())
    record = {"units": [], "sources": [{"source": "npm@1", "state": "not_run"}, {"source": "maven@1", "state": "ran"}]}
    unread = [{"kind": "manifest_unreadable", "source": source, "path": path, "detail": "does not parse"}
              for source, path in (("npm-files@1", "web/package.json"), ("npm-files@1", "app/package-lock.json"),
                                   ("npm-start@1", "lib/package.json#scripts.dev"), ("jvm-files@1", "core/pom.xml"),
                                   ("modules.py@1", "Cargo.toml"))]
    missing = {gap["path"]: gap for gap in module_graph.missing_units(record, inventory, unread)}
    assert set(missing) == {"app/package.json", "lib/package.json", "pom.xml", "core/pom.xml"}
    assert missing["core/pom.xml"]["remedy"] == module_graph.REMEDIES["ran"]  # Maven ran: its answer decides
    assert missing["app/package.json"]["remedy"] == module_graph.REMEDIES["not_run"]


def test_model_commands_without_a_runner_are_not_run_and_a_gap(tmp_path):
    _, manifest, record = build(tmp_path, "go_nested")
    states = {s["source"].split("@")[0]: s for s in record["sources"]}
    assert states["go"]["state"] == "not_run" and states["go"]["commands"] > 0
    [gap] = [g for g in gaps(record, "model_not_run") if g["source"] == premap.label(go)]
    assert "container" in gap["detail"] and gap["cause"] == premap.DEFERRED_CAUSE
    assert gap["remedy"] == module_graph.REMEDIES["not_run"] and gap["remedy"] not in gap["detail"]
    assert not by_root(record, "go-module")
    assert any(g.get("remedy") and g["path"] == "go.mod" for g in gaps(record, "model_unit_missing"))
    fresh = premap.state(manifest)
    assert fresh["state"] == "fresh" and fresh["pending_sources"] == len(gaps(record, "model_not_run"))
    assert premap.state(manifest, runner=replay("go_nested"))["state"] == "stale"


def test_ensure_with_a_runner_runs_the_model_commands_a_fresh_premap_left_not_run(tmp_path):
    """Without a runner the pre-map stays as it is; with one, the sources left `not_run` run (the whole pre-map is
    derived again: the join needs every source's part), and the next `ensure` with a runner keeps it."""
    _, manifest, record = build(tmp_path, "go_nested")
    assert premap.load_record(manifest) == record
    asked = []
    runner = replay("go_nested")
    again = FindModules.ensure_premap(manifest, runner=lambda commands: asked.append(len(commands)) or runner(commands))
    states = {s["source"].split("@")[0]: s["state"] for s in again["sources"]}
    assert states["go"] == "ran" and asked and not gaps(again, "model_not_run")
    assert FindModules.ensure_premap(manifest, runner=lambda commands: pytest.fail("ran twice")) == again


def test_a_premap_whose_run_asked_the_user_about_a_host_is_stale_only_when_the_answer_changes(tmp_path, monkeypatch):
    """`T0.C.10`, the owner's decision of 28 November 2026: the record keeps what `egress` says of each host its sources
    asked about (`egress`, `premap.egress_state`), and with a runner it is stale only when that changes. A request that
    waits keeps it fresh (MCP and the command line, where nobody answers, do not run it again at each analysis), and
    the user's answer makes it stale, so the next analysis runs with it; a host refused for one analysis ("no") is
    stale once that analysis has ended (it asks again) and fresh again once blocked; an allowed host the proxy refused
    at a port other than 443 stays fresh. Without a runner it stays as it is."""
    from daodan.core import egress
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(egress, "project_file_of", lambda project: tmp_path / "project.daodan")  # the project's lists
    monkeypatch.setattr(egress, "REGISTRIES", (*egress.REGISTRIES, "http://apt.example.org"))
    runner = lambda commands: []  # noqa: E731 - any runner
    for case, gap in (("asked", {"kind": "approval_required", "hosts": ["api.github.com"], "detail": "asked"}),
                      ("archive_http", {"kind": "approval_required", "hosts": ["apt.example.org"],
                                        "requests": [{"host": "apt.example.org", "port": "80"}],
                                        "detail": "asked"}),
                      ("port", {"kind": "host_denied", "host": "pypi.org", "port": "80",
                                "requests": [{"host": "pypi.org", "port": "80"}], "detail": "443 only"}),
                      ("refused", {"kind": "host_denied", "host": "api.github.com", "port": "443", "detail": "no"})):
        sources = [fake("asker", "reader", lambda context, gap=gap: {"facts": {}, "gaps": [gap]})]
        name = str((tmp_path / case / "proj").resolve())  # `build`'s project
        if case == "refused":
            egress.respond("api.github.com", name, "no")  # refused in this analysis, before its record is written
        project, manifest, record = build(tmp_path / case, "mixed", sources=sources)
        assert str(project.resolve()) == name
        assert premap.state(manifest, sources=sources)["state"] == "fresh"
        if case in ("asked", "archive_http"):
            asked_host = gap["hosts"][0]
            assert record["egress"] == {asked_host: "ask"}
            assert premap.state(manifest, sources=sources, runner=runner)["state"] == "fresh"  # it waits
            egress.respond(asked_host, name, "always")
            assert premap.state(manifest, sources=sources, runner=runner)["state"] == "stale"  # answered
            continue
        if case == "port":  # an allowed host the proxy opens at 443 only stays refused at 80
            assert record["egress"] == {"pypi.org": "allow"}
            assert premap.state(manifest, sources=sources, runner=runner)["state"] == "fresh"
            continue
        assert record["egress"] == {"api.github.com": "deny"}
        assert premap.state(manifest, sources=sources, runner=runner)["state"] == "fresh"  # what it said stands
        egress.end(name)  # the analysis ended, and its "no" with it: the next one asks again
        assert premap.state(manifest, sources=sources, runner=runner)["state"] == "stale"
        egress.respond("api.github.com", name, "block")
        assert premap.state(manifest, sources=sources, runner=runner)["state"] == "fresh"


@pytest.mark.parametrize(("host", "port"), [("api.github.com", None), ("api.github.com", "80"),
                                            ("apt.example.org", "80")])
def test_a_premap_kept_with_a_request_that_waits_asks_it_again_in_the_next_analysis(tmp_path, monkeypatch, host, port):
    """`egress.begin` empties the requests when an analysis starts, and a pre-map whose request still waits is kept as it
    is: `ensure` with a runner makes the request pending again, under the tool of the source that asked, so MCP and the
    app show it until the user answers."""
    from daodan.core import egress
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(egress, "resolve", lambda rows, *_: [{**row, "address": None, "network": False} for row in rows])
    monkeypatch.setattr(egress, "REGISTRIES", (*egress.REGISTRIES, "http://apt.example.org"))
    gap = {"kind": "approval_required", "hosts": [host], "detail": "asked"}
    if port:
        gap["requests"] = [{"host": host, "port": port, "tool": "model-tool"}]
    sources = [fake("asker", "reader", lambda context: {"facts": {}, "gaps": [gap]})]
    project, manifest, record = build(tmp_path, "mixed", sources=sources)
    name = str(project.resolve())
    egress.begin(name)  # the next analysis
    assert egress.pending(name) == []
    kept = FindModules.ensure_premap(manifest, sources=sources, runner=lambda commands: pytest.fail("ran again"))
    assert kept == record
    [pending] = egress.pending(name)
    assert (pending["host"], pending["port"]) == (host, port or "443")
    if port:
        assert pending["tool"] == "model-tool"
    assert FindModules.ensure_premap(manifest, sources=sources) == record  # without a runner nothing is asked
    assert len(egress.pending(name)) == 1


def test_every_command_is_data_with_its_network():
    for source in (go, cargo, uv, renovate, tsc, npm):
        assert hasattr(source, "commands") and hasattr(source, "read")
    assert all(source.RANK == "model" for source in (go, cargo, uv, tsc, npm)) and renovate.RANK == "reader"
    from daodan.core import resolve_edges as rx
    assert (go.VERSION, cargo.VERSION) == (rx.GO_VERSION, rx.RUST_VERSION)


# -------------------------------------------------------- what the run needs

def test_a_build_that_runs_project_code_says_so_with_its_reason(tmp_path):
    _, _, record = build(tmp_path, "gradle", sources=(premap.gradle,),
                         runner=gradle_answer("shop", {":": "build.gradle"}))
    [shop] = [u for u in record["units"] if u["kind"] == "gradle-project"]
    assert shop["run"]["executes_project_code"] is True and shop["run"]["reason"].startswith("build.gradle")


def test_setup_py_read_and_not_run_is_a_gap(tmp_path):
    from daodan.core.delegated_tasks import commands
    _, _, record = build(tmp_path, "setup_py")
    [legacy] = [u for u in record["units"] if u["kind"] == "python-project"]
    assert legacy["run"]["executes_project_code"] is False
    [gap] = gaps(record, "not_executed")
    assert gap["unit"] == "legacy" and gap["path"] == "setup.py"
    [missing] = commands.declared(record)["prepares"]
    assert missing["partial"] and missing["path"] == "setup.py" and "install_requires" in missing["cause"]


def test_install_scripts_not_run_are_a_gap_and_the_lock_names_the_registry(tmp_path):
    _, _, record = build(tmp_path, "npm_scripts")
    assert not record["units"]
    [site] = record["node_declarations"]
    assert site["registries"] == ["https://registry.npmjs.org"]
    [gap] = gaps(record, "not_executed")
    assert gap["path"] == "package.json" and "scripts.postinstall, esbuild" in gap["detail"]
    assert gap["source"].startswith("npm-files@")


def test_the_origins_of_git_and_url_dependencies_are_registries_from_the_lockfiles_and_the_manifest(tmp_path):
    """Keep parsed registry fields and explicit dependency URLs. Yarn locks and Git shorthands await the tools."""
    def package(name, dependencies=None):
        return json.dumps({"name": name, "dependencies": dependencies or {}})
    lock = {"lockfileVersion": 3, "packages": {"": {"name": "a"}, "node_modules/tool": {
        "resolved": "git+ssh://git@github.com/acme/tool.git#0123"}, "node_modules/x": {
        "resolved": "https://user:token@npm.example.org/x/-/x-1.0.0.tgz", "funding": {"url": "https://fund.example"}}}}
    _, _, record = build(tmp_path, "npm_scripts", extra={
        "a/package.json": package("a"), "a/package-lock.json": json.dumps(lock),
        "b/package.json": package("b"), "b/pnpm-lock.yaml": (
            "# https://comment.example\n"
            "packages:\n  tool@https://codeload.github.com/acme/tool/tar.gz/0123:\n"
            "    resolution: {tarball: https://codeload.github.com/acme/tool/tar.gz/0123}\n"
            "  lib@git+https://gitlab.com/acme/lib.git#4567:\n"
            "    resolution: {commit: 4567, repo: https://gitlab.com/acme/lib.git, type: git}\n"),
        "c/package.json": package("c"), "c/yarn.lock": (
            '# yarn lockfile v1\n\n"x@^1.0.0":\n  version "1.0.0"\n'
            '  resolved "https://npm.corp.example/x/-/x-1.0.0.tgz#abc"\n'),
        "d/package.json": package("d"), "d/.yarnrc.yml": (
            '# npmRegistryServer: https://comment.example\n'
            'npmRegistryServer: "https://registry.corp.example"\nnpmScopes:\n  acme:\n'
            '    npmRegistryServer: "https://acme.example/npm"\n'),
        "d/yarn.lock": ('__metadata:\n  version: 8\n\n"y@https://github.com/acme/y.git#commit=89ab":\n'
                        '  resolution: "y@https://github.com/acme/y.git#commit=89ab"\n'),
        "f/package.json": package("f"), "f/bun.lock": (
            '{ // https://comment.example\n "packages": {"pkg": ["pkg@1", "https://abc:secret@bun.example/tool",'
            ' {"description": "https://other.example/"}, "sha",],},}'),
        "e/package.json": package("e", {"a": "github:acme/a#v1", "b": "acme/b", "c": "gitlab:acme/c",
                                         "d": "bitbucket:acme/d", "e": "git+https://git.example.org/e.git",
                                         "f": "https://cdn.example.com/f.tgz", "g": "^1.0.0", "h": "file:../h",
                                         "i": "npm:other@1", "j": "workspace:*"})})
    declarations = {row["root"]: row["registries"] for row in record["node_declarations"] if "registries" in row}
    assert "c" not in declarations
    assert {root: declarations[root] for root in "abdef"} == {
        "a": ["https://npm.example.org", "ssh://github.com"],
        "b": ["https://codeload.github.com", "https://gitlab.com"],
        "d": ["https://acme.example", "https://registry.corp.example"],
        "e": ["https://cdn.example.com", "https://git.example.org"],
        "f": ["https://bun.example"]}
    assert origins(record, "npm") == {
        ".": {"==": "https://registry.npmjs.org", "@scope/tool": "?"},  # the lock holds it without an address
        "a": {"tool": "ssh://github.com", "x": "https://npm.example.org"},
        "b": {"lib": "https://gitlab.com", "tool": "https://codeload.github.com"},
        "d": {"*": "https://registry.corp.example", "@acme/": "https://acme.example"},
        "e": {"e": "https://git.example.org", "f": "https://cdn.example.com", "h": "file:"},
        "f": {"pkg": "https://bun.example"}}


def test_package_folders_come_only_from_what_a_build_configuration_declares(tmp_path):
    _, _, record = build(tmp_path, "declared_package_dirs")
    units = by_root(record, "python-project")
    assert units["."]["source_roots"] == ["src"] and units["tools"]["source_roots"] == ["tools/lib"]
    assert all(any(s.startswith("python-build@") for s in u["sources"]) for u in units.values())
    _, _, plain = build(tmp_path / "plain", "mixed")
    assert all("source_roots" not in u for u in plain["units"] if u["kind"] == "python-project")


def test_the_indexes_and_the_url_dependencies_a_python_build_configuration_declares_are_registries(tmp_path):
    """pyproject.toml's direct references (dependencies, extras, groups), uv's and Poetry's indexes and their git
    and URL sources, setup.cfg's requirements: where the restore fetches from, credentials left out. The setup.cfg
    whose requirements setuptools reads goes to step 5's environment, with the fields it reads there alone, and one
    setuptools' versions read differently is a gap."""
    pyproject = """[project]
name = "svc"
dependencies = ["mylib @ git+https://github.com/acme/mylib.git@v1", "click"]
[project.optional-dependencies]
fast = ["wheel1 @ https://files.example.net/w-1.0-py3-none-any.whl"]
[dependency-groups]
dev = ["tool @ git+ssh://git@gitlab.example.com/acme/tool.git", {include-group = "fast"}]
[tool.uv]
extra-index-url = ["https://user:secret@extra.example/simple"]
[[tool.uv.index]]
name = "internal"
url = "https://pypi.internal.example/simple"
[tool.uv.sources]
fast2 = { git = "https://git.example.org/fast2", tag = "v1" }
local = { path = "../local" }
[[tool.poetry.source]]
name = "corp"
url = "https://corp.example/simple"
[tool.poetry.dependencies]
pkg = { git = "https://git.corp.example/pkg.git" }
"""
    setup = "[metadata]\nname = old\n\n[options]\ninstall_requires =\n    old @ git+https://user:secret@hg.example.org/old\n    git+https://user:secret@hg.example.org/x\n"
    backend = '[build-system]\nrequires = ["setuptools>=77"]\nbuild-backend = "setuptools.build_meta"\n'
    extras = f"{setup}\n[options.extras_require]\ngui = PySide6\n"
    dynamic = '[project]\nname = "{}"\ndynamic = ["dependencies"]\n[project.optional-dependencies]\ndev = ["pytest"]\n'
    _, _, record = build(tmp_path, "python_nested", extra={
        "svc/pyproject.toml": pyproject, "svc/app.py": "X = 1\n", "old/setup.cfg": extras, "old/old.py": "Y = 2\n",
        "tap/pyproject.toml": backend, "tap/setup.cfg": setup, "tap/tap.py": "Z = 3\n",
        "new/pyproject.toml": '[project]\nname = "new"\ndependencies = ["click"]\n', "new/setup.cfg": setup,
        "dyn/pyproject.toml": dynamic.format("dyn"), "dyn/setup.cfg": extras,
        "pydyn/pyproject.toml": dynamic.format("pydyn"),
        "pydyn/setup.py": "from setuptools import setup\nsetup(install_requires=['dearpygui'], extras_require={'gui': ['PySide6']})\n",
        "pysetup/setup.py": (
            "from setuptools import setup\n"
            "setup(name='pysetup', extras_require={'gui': ['PySide6'], \"gui:sys_platform=='linux'\": ['PyQt6'],"
            " \":python_version<'3.11'\": ['tomli']})\n"
        ),
        "pybare/pyproject.toml": '[project]\nname = "pybare"\n',
        "pybare/setup.py": "from setuptools import setup\nsetup(install_requires=['dearpygui'])\n",
        "filed/pyproject.toml": dynamic.format("filed") + '[tool.setuptools.dynamic]\ndependencies = {file = ["r.txt"]}\n',
        "filed/setup.cfg": setup, "hatch/pyproject.toml": '[build-system]\nbuild-backend = "hatchling.build"\n',
        "hatch/setup.cfg": setup, "bare/pyproject.toml": '[project]\nname = "bare"\n', "bare/setup.cfg": setup})
    units = by_root(record, "python-project")
    # step 5's environment gets the setup.cfg and setup.py setuptools reads: alone, or beside a pyproject.toml with no [project]
    runs = {run["root"]: run for run in premap.python_runs(record)}
    assert "old/setup.cfg" in runs["old"]["manifests"] and runs["tap"]["manifests"] == ["tap/pyproject.toml", "tap/setup.cfg"]
    # a URL gives no wheel of an index, and can hold a credential
    assert runs["old"]["wheel_requirements"]["old/setup.cfg"] == ["PySide6"] and "secret" not in json.dumps(record)
    assert runs["pysetup"]["wheel_requirements"] == {"pysetup/setup.py": ["PyQt6", "PySide6", "tomli"]}
    # [project.optional-dependencies] replaces setup.cfg/setup.py extras; `dynamic` lets them give dependencies alone
    assert runs["dyn"]["wheel_requirements"] == {"dyn/setup.cfg": []}
    assert "pydyn/setup.py" in runs["pydyn"]["manifests"] and runs["pydyn"]["wheel_requirements"] == {"pydyn/setup.py": ["dearpygui"]}
    for root in ("new", "filed", "hatch", "bare"):  # [project]'s own, a file of tool.setuptools.dynamic, another backend
        assert f"{root}/setup.cfg" not in runs[root]["manifests"]
    assert "pybare/setup.py" not in runs["pybare"]["manifests"]
    # each extra's distributions: [project.optional-dependencies]'s, or the extras_require setuptools reads (markers stripped)
    assert (units["old"]["config"]["extras"], units["dyn"]["config"]["extras"], units["pysetup"]["config"]["extras"]) == (
        {"gui": ["pyside6"]}, {"dev": ["pytest"]}, {"gui": ["pyqt6", "pyside6"]})
    # beside a [project] that neither declares nor names them, setuptools 61 to 68 install them, 69 onward do not
    assert sorted(gap["path"] for gap in gaps(record, "manifest_partial") if gap["cause"] == "requirements not read") == [
        "bare/setup.cfg", "pybare/setup.py"]
    assert units["svc"]["registries"] == [
        "https://corp.example", "https://extra.example", "https://files.example.net", "https://git.corp.example",
        "https://git.example.org", "https://github.com", "https://pypi.internal.example", "ssh://gitlab.example.com"]
    assert origins(record, "pypi")["svc"] == {
        "*": "https://pypi.internal.example", "fast2": "https://git.example.org", "local": "file:",
        "mylib": "https://github.com", "pkg": "https://git.corp.example", "tool": "ssh://gitlab.example.com",
        "wheel1": "https://files.example.net"}
    assert units["old"]["registries"] == ["https://hg.example.org"]
    assert "registries" not in units["utils/arena"]


def test_the_jvm_files_give_the_wrapper_and_the_java_a_pom_declares(tmp_path):
    _, manifest, record = build(tmp_path, "jvm_files")
    assert not by_root(record, "gradle-project")
    [gap] = [g for g in gaps(record, "model_not_run") if g["source"] == premap.label(premap.gradle)]
    assert "container" in gap["detail"]
    # Gradle evaluated the settings and configured no project (an included build the root build did not need)
    unconfigured = premap.write(manifest, sources=(premap.jvm_files, premap.gradle),
                                runner=gradle_answer("shop", {":": "build.gradle.kts"}))
    assert {g["path"] for g in gaps(unconfigured, "toolchain_undeclared")} == {"api/pom.xml", "."}
    loaded = premap.write(manifest, sources=(premap.jvm_files, premap.gradle),
                          runner=gradle_answer("shop", {":": "build.gradle.kts"}, configured=True))
    [shop] = [u for u in loaded["units"] if u["kind"] == "gradle-project"]
    assert shop["name"] == ":" and shop["display_name"] == "shop"
    assert shop["sources"] == [premap.label(premap.gradle)]
    assert shop["config"]["wrapper"] == {
        "file": "gradle/wrapper/gradle-wrapper.properties",
        "distribution_url": "https://services.gradle.org/distributions/gradle-8.10.2-bin.zip",
        "distribution_sha256": "31c55713e40233a8303827ceb42ca48a47267a0ad4bab9177123121e71524c26"}
    versions = {(t["tool"], t["declared_in"]): (t["version"], t["line"]) for t in record["toolchains"]}
    assert versions[("gradle", "gradle/wrapper/gradle-wrapper.properties#distributionUrl")] == ("8.10.2", 2)
    assert versions[("java", "api/pom.xml#properties.maven.compiler.release")] == ("17", 7)
    undeclared = {g["path"]: g["detail"] for g in gaps(record, "toolchain_undeclared")}
    assert "${jdk}" in undeclared["api/pom.xml"] and "Gradle" in undeclared["."]
    remedies = {g["path"]: g["remedy"] for g in gaps(record, "toolchain_undeclared")}  # each the source's own
    assert remedies["api/pom.xml"].endswith("in this POM.") and "daemon JVM" in remedies["."]
    # Gradle's model configured the build: it answers for the build's Java version, and the reader's gap there goes
    assert {g["path"] for g in gaps(loaded, "toolchain_undeclared")} == {"api/pom.xml"}


DAEMON_JVM = ("#This file is generated by updateDaemonJvm\n"
              "toolchainUrl.FREE_BSD.AARCH64=https\\://api.foojay.io/disco/v3.0/ids/0a1b/redirect\n"
              "toolchainUrl.LINUX.X86_64=https\\://api.foojay.io/disco/v3.0/ids/398ffe3949748bfb1d5636f023d228fd/redirect\n"
              "toolchainVendor=JETBRAINS\n"
              "toolchainVersion=21\n")
DAEMON_FILE = "gradle/gradle-daemon-jvm.properties"


def test_a_gradle_build_s_daemon_jvm_file_states_its_java_with_the_vendor_and_the_gap_does_not_apply(tmp_path):
    """`gradle/gradle-daemon-jvm.properties`, which `updateDaemonJvm` writes, is the JDK the build runs on:
    `toolchainVersion` and `toolchainVendor` (Gradle's name for the vendor), on the line of the version. The
    `toolchainUrl` lines are where Gradle would download it: no part of the fact, Daodan installs through mise."""
    _, _, record = build(tmp_path, "jvm_files", extra={DAEMON_FILE: DAEMON_JVM})
    [java] = [t for t in record["toolchains"] if t["declared_in"].startswith(DAEMON_FILE)]
    assert {k: v for k, v in java.items() if k != "sources"} == {
        "tool": "java", "version": "21", "vendor": "JETBRAINS", "declared_in": f"{DAEMON_FILE}#toolchainVersion", "line": 5}
    assert "foojay" not in json.dumps(record["toolchains"])
    assert "." not in {g["path"] for g in gaps(record, "toolchain_undeclared")}


def test_a_nested_gradle_build_s_daemon_jvm_file_states_the_java_of_that_build_only(tmp_path):
    """A build below the project's root (an Android shell in `src-tauri/gen/android`) has its own `gradle/` folder."""
    nested = {"android/settings.gradle": "rootProject.name = 'android'\n", "android/build.gradle": "plugins {}\n",
              f"android/{DAEMON_FILE}": DAEMON_JVM}
    _, _, record = build(tmp_path, "jvm_files", extra=nested)
    [java] = [t for t in record["toolchains"] if t["declared_in"].startswith(f"android/{DAEMON_FILE}")]
    assert (java["version"], java["vendor"], java["line"]) == ("21", "JETBRAINS", 5)
    undeclared = {g["path"] for g in gaps(record, "toolchain_undeclared")}
    assert "android" not in undeclared and "." in undeclared  # the root build states none


def test_a_daemon_jvm_file_with_no_vendor_states_none_and_one_with_no_version_states_nothing(tmp_path):
    _, _, record = build(tmp_path, "jvm_files", extra={DAEMON_FILE: "toolchainVersion=17\n"})
    [java] = [t for t in record["toolchains"] if t["declared_in"].startswith(DAEMON_FILE)]
    assert (java["version"], "vendor" in java) == ("17", False)
    _, _, record = build(tmp_path / "again", "jvm_files", extra={DAEMON_FILE: "toolchainVendor=JETBRAINS\n"})
    assert not [t for t in record["toolchains"] if t["declared_in"].startswith(DAEMON_FILE)]
    assert "." in {g["path"] for g in gaps(record, "toolchain_undeclared")}


def test_a_daemon_jvm_file_line_the_grammar_does_not_read_leaves_the_version_stated(tmp_path):
    """`Properties.load`, Gradle's reader, takes an unclosed `${` as text; the grammar does not read that line, which is
    a gap of its own, and the version on the next line is stated."""
    _, _, record = build(tmp_path, "jvm_files", extra={DAEMON_FILE: "toolchainUrl.LINUX.X86_64=${\ntoolchainVersion=21\n"})
    [java] = [t for t in record["toolchains"] if t["declared_in"].startswith(DAEMON_FILE)]
    assert (java["version"], java["line"]) == ("21", 2)
    assert [(g["path"], g["detail"]) for g in gaps(record, "manifest_unreadable")] == [
        (DAEMON_FILE, "properties: syntax error: line 1")]


def test_a_compiler_plugin_setting_is_named_by_its_path_in_the_pom(tmp_path):
    """D-226: a toolchain's field is its path in the pom, as `properties.maven.compiler.release` is, the plugin
    named by its artifactId: `<configuration><source>` of maven-compiler-plugin is
    `maven-compiler-plugin.configuration.source` (jvm-ver-mvn-cfg6's expected.json)."""
    pom = ('<project xmlns="http://maven.apache.org/POM/4.0.0">\n  <modelVersion>4.0.0</modelVersion>\n'
           '  <groupId>acme</groupId>\n  <artifactId>legacy</artifactId>\n  <version>1</version>\n  <build>\n'
           '    <plugins>\n      <plugin>\n        <artifactId>maven-compiler-plugin</artifactId>\n'
           '        <configuration>\n          <source>1.6</source>\n          <target>1.6</target>\n'
           '        </configuration>\n      </plugin>\n    </plugins>\n  </build>\n</project>\n')
    _, _, record = build(tmp_path, "jvm_files", extra={"legacy/pom.xml": pom})
    versions = {(t["tool"], t["declared_in"]): (t["version"], t["line"]) for t in record["toolchains"]}
    assert versions[("java", "legacy/pom.xml#maven-compiler-plugin.configuration.source")] == ("1.6", 11)
    assert versions[("java", "legacy/pom.xml#maven-compiler-plugin.configuration.target")] == ("1.6", 12)


def test_the_jvm_target_kotlin_compiles_to_is_a_java_toolchain_of_the_pom(tmp_path):
    """jvm-mixed-java-kotlin: `<kotlin.compiler.jvmTarget>17</kotlin.compiler.jvmTarget>`, the property
    kotlin-maven-plugin reads for the bytecode level it writes, is a Java release the pom states, beside
    `maven.compiler.release` (its expected.json: `pom.xml#properties.kotlin.compiler.jvmTarget`)."""
    pom = ('<project xmlns="http://maven.apache.org/POM/4.0.0">\n  <modelVersion>4.0.0</modelVersion>\n'
           '  <groupId>acme</groupId>\n  <artifactId>mixed</artifactId>\n  <version>1</version>\n  <properties>\n'
           '    <kotlin.compiler.jvmTarget>17</kotlin.compiler.jvmTarget>\n'
           '    <maven.compiler.release>17</maven.compiler.release>\n  </properties>\n</project>\n')
    _, _, record = build(tmp_path, "jvm_files", extra={"mixed/pom.xml": pom})
    versions = {(t["tool"], t["declared_in"]): (t["version"], t["line"]) for t in record["toolchains"]}
    assert versions[("java", "mixed/pom.xml#properties.kotlin.compiler.jvmTarget")] == ("17", 7)
    assert versions[("java", "mixed/pom.xml#properties.maven.compiler.release")] == ("17", 8)


# ------------------------------------------------- model readers, stored outputs

def test_go_reader_gives_the_nested_module_and_what_the_build_leaves_out(tmp_path):
    _, _, record = build(tmp_path, "go_nested", runner=replay("go_nested"))
    label = premap.label(go)
    units = by_root(record, "go-module")
    assert set(units) == {".", "_examples/demo"} and all(label in u["sources"] for u in units.values())
    assert units["_examples/demo"]["depends_on"] == ["example.com/app"]
    assert units["."]["config"]["ignored_files"] == ["gen.go"]
    assert {"tool": "go", "version": "1.22", "declared_in": "go.mod",
            "sources": [label, premap.label(renovate)]} in record["toolchains"]  # the model first, Renovate agrees
    assert not gaps(record, "model_failed") and not gaps(record, "model_not_run")


def test_a_nested_go_module_without_a_replace_depends_on_the_published_module(tmp_path):
    """Without a `replace` to the folder or a `go.work` that lists both, Go builds the nested module against the
    module it requires as published, not against the folder beside it: never an edge."""
    _, _, record = build(tmp_path, "go_published", runner=replay("go_published"))
    units = by_root(record, "go-module")
    assert set(units) == {".", "_examples/use"} and units["_examples/use"]["depends_on"] == []
    assert any(p["name"] == "example.com/app" and p.get("version") and premap.label(go) in p["sources"]
               for p in record["packages"])


def test_cargo_reader_gives_crates_and_the_build_script_as_a_fact(tmp_path):
    _, _, fast = build(tmp_path / "fast", "rust_buildrs", sources=(module_graph, cargo))
    assert not by_root(fast, "cargo-crate") and gaps(fast, "model_unit_missing")
    _, _, record = build(tmp_path, "rust_buildrs", runner=replay("rust_buildrs"))
    crates = by_root(record, "cargo-crate")
    assert set(crates) == {"gen", "flags"} and all(premap.label(module_graph) not in c["sources"] and premap.label(cargo) in c["sources"]
                                                for c in crates.values())
    assert crates["gen"]["config"]["build_script"] == "gen/build.rs" and crates["gen"]["source_roots"] == ["gen/src"]
    assert all(c["run"]["executes_project_code"] is False for c in crates.values())
    assert sorted(g["path"] for g in gaps(record, "not_executed")) == ["flags/build.rs", "gen/build.rs"]
    assert [(t["tool"], t["version"]) for t in record["toolchains"] if t["declared_in"] == "flags/Cargo.toml"] == [
        ("rust", "1.80"), ("rust-edition", "2021")]  # the compiler it asks for and the language edition it writes
    assert [sorted(w["members"]) for w in record["workspace"] if w["root"] == "."] == [["flags", "gen"]]
    assert not gaps(record, "model_failed") and not gaps(record, "model_partial")
    assert "starts" not in record and "builds" not in record  # libraries and build scripts: nothing starts


def plain(entries: list[dict]) -> list[dict]:
    return [{key: value for key, value in entry.items() if key != "sources"} for entry in entries]


def test_each_binary_cargo_metadata_gives_is_a_start_with_the_crate_s_build_first(tmp_path):
    """A `bin` target of `cargo metadata`, the implicit `src/main.rs` and one under `src/bin/`: `cargo run --bin <name>` in the
    crate's folder, declared by its file, after `cargo build`; the library is no start."""
    _, _, record = build(tmp_path, "rust_bin", runner=replay("rust_bin"))
    assert plain(record["starts"]) == [
        {"root": ".", "mode": "run", "runner": "cargo", "argv": ["cargo", "run", "--bin", "tool"],
         "declared_in": "src/bin/tool.rs", "port": None, "needs_build": True},
        {"root": ".", "mode": "run", "runner": "cargo", "argv": ["cargo", "run", "--bin", "hello"],
         "declared_in": "src/main.rs", "port": None, "needs_build": True}]
    assert plain(record["builds"]) == [{"root": ".", "runner": "cargo", "argv": ["cargo", "build"],
                                        "declared_in": "Cargo.toml"}]
    assert all(entry["sources"] == [premap.label(cargo)] for entry in [*record["starts"], *record["builds"]])


def service(command: str, more: str = "", install: str = "[Install]\nWantedBy=multi-user.target\n") -> str:
    return f"[Service]\n{more}ExecStart={command}\n{install}"


SERVE = service("/a/hello serve")


@pytest.mark.parametrize("units, given", [
    # Cargo names the program, the service the word it starts with
    ({"packaging/hello.service": "[Unit]\nAfter=network.target\n" + service("/opt/demo/hello run")},
     {"packaging/hello.service": "run"}),
    ({"a.service": service("-/usr/bin/hello serve \\\n--config-file /etc/hello.toml")}, {"a.service": "serve"}),
    ({"a.service": service("-hello serve-all hunter2 %i")}, {"a.service": "serve-all"}),  # no word that can be a secret
    ({"a.service": service("/a/hello old", more="ExecStart=\n") + service("/a/hello run")}, {"a.service": "run"}),
    ({"b.service": service("/b/hello serve -v"), "a.service": SERVE}, {"a.service": "serve"}),
    ({"a.service": service("/a/hello serve", install="[Install]\nAlso=hello.socket\n")}, {"a.service": "serve"}),
    # systemd ignores a comment inside a command, an indentation and a line that sets nothing
    ({"a.service": "\t[Service]\nnothing\n ExecStart=/a/hello \\\n; --debug\n  # -v\n  serve \\\n -v\n"
                   "[Install]\nWantedBy=a.target"}, {"a.service": "serve"}),
    ({"a.service": service("/a/hello serve --url http://a/?b=1&c=(2) # -v; ")}, {"a.service": "serve"}),
    # a job is no start of the app: one that ends, or that only another unit starts, such as a timer
    ({"a.service": SERVE, "b.service": service("/a/hello purge", more="Type=oneshot\n RemainAfterExit=yes\n")},
     {"a.service": "serve"}),
    ({"a.service": SERVE, "b.service": service("/a/hello purge", install="")}, {"a.service": "serve"}),
    ({"a.service": service("/a/hello purge", more="Type=oneshot\n RemainAfterExit=yes\n")}, {}),
    ({"a.service": service("/a/hello purge", install="")}, {}),
    # no start is added for another program, a missing word, an installed system's paths and values, a credential
    ({"a.service": service("/usr/bin/other run")}, {}),
    ({"a.service": service("/usr/bin/sh -c 'hello run'")}, {}),
    ({"a.service": service("/usr/bin/hello --config /etc/hello.toml run")}, {}),
    ({"a.service": service("/usr/bin/hello /etc/hello.toml")}, {}),
    ({"a.service": service("/usr/bin/hello $ARGS 8080")}, {}),
    ({"a.service": service("/usr/bin/hello ghp_" + "a1B2" * 9)}, {}),
    # nor where two services differ, or one gives no word Daodan can read
    ({"a.service": SERVE, "b.service": service("/a/hello worker")}, {}),
    ({"a.service": SERVE, "b.service": service("/a/hello")}, {}),
    ({"a.service": SERVE, "b.service": service("-@/a/hello hello worker")}, {}),
    ({"a.service": SERVE, "b.service": service("'/a/hello worker")}, {}),
    # no service of systemd, or one it would refuse
    ({"a.service": SERVE, "b.service": "<service-group/>\n"}, {"a.service": "serve"}),
    ({"a.service": "[D-BUS Service]\nName=org.demo\nExec=/usr/bin/hello run\n"}, {}),
    ({"a.service": "[Service]\nExecStop=/usr/bin/hello stop\n[Install]\nWantedBy=a.target\n"}, {}),
    ({"a.service": service("/usr/bin/hello 'run")}, {}),
    ({"a.service": "ExecStart=/usr/bin/hello run\n"}, {}),
    ({"a.txt": SERVE}, {}),
])
def test_a_binary_also_starts_with_the_subcommand_the_projects_own_systemd_service_gives_it(tmp_path, units, given):
    """Cargo names a binary and not its arguments: one that asks for a subcommand prints its usage and ends. The start
    with the word is the one Daodan runs, and Cargo's own stays for the person to choose, whether chosen before or not."""
    from daodan.core.dynamic import app

    _, _, record = build(tmp_path, "rust_bin", extra=units, runner=replay("rust_bin"))
    starts = {one["declared_in"]: one for one in record["starts"]}
    assert {place: one["argv"] for place, one in starts.items()} == {
        "src/bin/tool.rs": ["cargo", "run", "--bin", "tool"], "src/main.rs": ["cargo", "run", "--bin", "hello"],
        **{place: ["cargo", "run", "--bin", "hello", "--", word] for place, word in given.items()}}
    assert all(one["needs_build"] and one["root"] == "." for one in starts.values())
    assert app.chosen(record) == {".": starts[next(iter(given), "src/bin/tool.rs")]}
    kept = {"kind": "starts", "root": ".", "source": "project", "declared_in": "src/main.rs"}
    assert app._picked(record, [kept]) == {".": starts["src/main.rs"]}


def test_a_service_that_changed_after_the_snapshot_gives_no_subcommand():
    def text(rel):
        raise StaleSource(rel)

    assert cargo._service_words(SimpleNamespace(headers={"a.service": SERVE}, text=lambda rel: SERVE)) == {
        "hello": ("serve", "a.service")}
    assert cargo._service_words(SimpleNamespace(headers={"a.service": SERVE}, text=text)) == {}


def test_cargo_desktop_requires_a_runtime_dependency_and_the_binarys_own_event_loop_import():
    from daodan.core.dynamic import app

    sources = {
        "main.rs": "use screen::event_loop::{EventLoop as Loop, EventLoopProxy};\nfn main() {}",
        "tool.rs": "use screen::dpi::PhysicalPosition;\nfn main() {}",
        "test.rs": "#[cfg(test)]\nuse screen::event_loop::EventLoop;\nfn main() {}",
        "other.rs": "mod screen {}\nuse screen::event_loop::EventLoop;\nfn main() {}",
        "note.rs": "// use screen::event_loop::EventLoop;\nfn main() {}",
    }
    inventory = SimpleNamespace(files=sources, headers=sources, text=sources.__getitem__)
    context = SimpleNamespace(inventory=inventory)
    dep = {"name": "winit", "source": "registry+https://example.org", "rename": "screen"}
    targets = [{"kind": ["bin"], "name": path[:-3], "src_path": "/work/" + path} for path in sources]

    def launches(dependency):
        package = {"id": "local", "name": "local", "manifest_path": "/work/Cargo.toml",
                   "dependencies": [dependency], "targets": targets}
        data = {"packages": [package], "workspace_members": ["local"], "workspace_root": "/work"}
        result = {"returncode": 0, "root": "/work", "stdout": json.dumps(data)}
        return cargo.read(context, [{"cwd": ".", "argv": ["cargo", "metadata", "--no-deps"]}], [result])["facts"]

    facts = launches(dep)
    [window] = [one for one in facts["starts"] if one.get("surface") == "desktop"]
    assert window["declared_in"] == "main.rs" and window["reaches"] == {
        "chain": ["main.rs"], "tech": "winit", "import": "screen::event_loop::EventLoop", "line": 1}
    assert app.stated(window, {}) is None
    sources["a.service"] = service("/usr/bin/main daemon")  # the window opens without the service's word
    assert launches(dep) == facts
    del sources["a.service"]
    from daodan.core.preparation import display
    desktop = {"root": ".", "family": "cargo", "surface": "desktop"}
    prepare = " ".join(display.after_prepare([desktop]))
    assert all(pkg in prepare for pkg in ("xvfb", "libx11-xcb1", "libxcursor1", "libxi6", "libegl1"))
    assert not display.after_prepare([{**desktop, "surface": "web"}])
    sources["main.rs"] = "// entry\nuse screen::event_loop::EventLoopProxy;\nfn main() {}"
    [proxy] = [one for one in launches(dep)["starts"] if one.get("surface")]
    assert proxy["reaches"]["line"] == 2 and proxy["reaches"]["import"] == "screen::event_loop::EventLoopProxy"
    for change in ({"optional": True}, {"target": "cfg(windows)"}, {"kind": "dev"}, {"kind": "build"},
                   {"name": "other"}, {"path": "/work/local"}, {"rename": None}):
        assert not any(one.get("surface") for one in launches({**dep, **change})["starts"])
    sources["main.rs"] += "\nfn broken("
    gaps = []
    assert not cargo._display(inventory, "main.rs", {"screen": ("screen::event_loop", "winit")}, gaps)
    assert gaps[0]["path"] == "main.rs" and gaps[0]["kind"] == "model_partial"


ALWAYS, ON_WINDOWS = {"kind": None, "target": None}, {"kind": None, "target": "cfg(windows)"}


@pytest.mark.parametrize("source, kinds, seen", [
    ("use iced::widget::text;\nfn main() {}", ALWAYS, "iced::widget::text"),
    ("fn main() { iced::run(update, view) }", ALWAYS, "iced::run"),
    ("iced::include_views!();\nfn main() {}", ALWAYS, "iced::include_views"),
    ("fn main() { till::open() }", ALWAYS, "till::open"),  # the package's own library, which the toolkit is in
    ("fn main() { colors::print() }", ALWAYS, None),  # a crate with no window below it
    ("fn main() { println!(\"iced::run\") }", ALWAYS, None),
    ("mod iced;\nfn main() { iced::run() }", ALWAYS, None),  # the program's own module of that name
    ("use other as iced;\nfn main() { iced::run() }", ALWAYS, None),
    ("#[cfg(test)]\nuse iced::widget::text;\nfn main() {}", ALWAYS, None),
    ("fn main() { #[cfg(windows)] iced::run(); }", ALWAYS, None),
    ("fn main() { iced::run() }", ON_WINDOWS, None),
    ("fn main() { iced::run() }", {**ALWAYS, "kind": "dev"}, None),
])
def test_cargo_desktop_reads_the_toolkit_whose_own_dependencies_open_windows(source, kinds, seen):
    """`iced` leads to winit through a crate that needs it on every platform but the web, as eframe does. The server of
    the same package names none of them, so it stays on its port."""
    sources = {"src/main.rs": source, "src/bin/api.rs": "fn main() { println!(\"open\") }"}
    inventory = SimpleNamespace(files=sources, headers=sources, text=sources.__getitem__)
    edges = {"till": [("iced", [kinds]), ("colors", [ALWAYS])], "colors": [], "winit": [],
             "iced": [("iced_winit", [ALWAYS]), ("colors", [ALWAYS])],
             "iced_winit": [("winit", [{"kind": None, "target": "cfg(not(target_arch = \"wasm32\"))"}])]}
    targets = [{"kind": ["lib"], "name": "till", "src_path": "/work/src/lib.rs"},
               *({"kind": ["bin"], "name": path[4:-3], "src_path": "/work/" + path} for path in sources)]
    data = {"workspace_members": ["till"], "workspace_root": "/work",
            "packages": [{"id": name, "name": name, "version": "1.0.0", "manifest_path": f"/work/{name}.toml",
                          "source": None if name == "till" else "registry+https://example.org", "dependencies": [],
                          "targets": targets if name == "till" else []} for name in edges],
            "resolve": {"nodes": [{"id": name, "deps": [{"name": to, "pkg": to, "dep_kinds": held} for to, held in deps]}
                                  for name, deps in edges.items()]}}
    facts = cargo.read(SimpleNamespace(inventory=inventory), [{"cwd": ".", "argv": ["cargo", "metadata", "--locked"]}],
                       [{"returncode": 0, "root": "/work", "stdout": json.dumps(data)}])["facts"]
    starts = {one["declared_in"]: one for one in facts["starts"]}
    assert "surface" not in starts["src/bin/api.rs"]
    assert (starts["src/main.rs"].get("reaches") or {}).get("import") == seen
    if seen:
        assert starts["src/main.rs"]["surface"] == "desktop"
        assert starts["src/main.rs"]["reaches"] == {"chain": ["src/main.rs"], "tech": "winit", "import": seen, "line": 1}


def test_a_cargo_program_with_a_window_gets_the_libraries_its_crates_declare():
    """**Example.** The shop's till is written in Rust with GTK 4. `gdk4-sys` declares `gtk4` for system-deps, so Daodan
    installs `libgtk-4-dev` before it builds the till and before the workspace's tests, which build it too. `labels` has
    its window in a module of its own, and the menu's entry tells. `stock`, which has no window, gets nothing."""
    system = {"gdk4-sys": {"gtk4": {"name": "gtk4", "version": "4.0.0", "v4_10": {"version": "4.10"}}},
              "cairo-sys-rs": {"cairo": "1.14", "gobject": {"name": "gtk+-3.0", "feature": "use_glib"},
                               "extra": {"name": "alsa", "optional": True}, "cfg(target_os = \"macos\")": {"alsa": "1"}},
              "colors": {"alsa": {"feature": "sound"}, "unknown-module": "1"},
              "tester": {"alsa": "1"}, "odd": ["alsa"]}  # and `loose`, whose whole metadata is no table
    edges = {"till": [("gtk4", ALWAYS), ("colors", ALWAYS), ("tester", {**ALWAYS, "kind": "dev"}), ("odd", ALWAYS),
                      ("loose", ALWAYS)], "stock": [("cairo-sys-rs", ALWAYS)], "labels": [("cairo-sys-rs", ALWAYS)], "gtk4": [("gtk4-sys", ALWAYS)], "gtk4-sys": [("gdk4-sys", ALWAYS)],
             "gdk4-sys": [("cairo-sys-rs", ALWAYS)], **dict.fromkeys(("cairo-sys-rs", "colors", "tester", "odd", "loose"), [])}
    sources = {"till/src/main.rs": "use gtk4::prelude::*;\nfn main() {}", "stock/src/main.rs": "fn main() {}",
               "labels/src/main.rs": "mod app;\nfn main() { app::run() }",
               "labels/labels.desktop": "[Desktop Entry]\nType=Application\nName=Labels\nExec=labels %U\n"}
    members = ["till", "stock", "labels"]
    data = {"workspace_members": members, "workspace_root": "/work", "packages": [
        {"id": name, "name": name, "version": "1.0.0", "manifest_path": f"/work/{name}/Cargo.toml", "dependencies": [],
         "source": None if name in members else "registry+https://example.org",
         "metadata": {"system-deps": system[name]} if name in system else "x" if name == "loose" else None,
         "targets": [{"kind": ["bin"], "name": name, "src_path": f"/work/{name}/src/main.rs"}]} for name in edges],
        "resolve": {"nodes": [{"id": name, "features": ["use_glib"] if name == "cairo-sys-rs" else [], "deps": [
            {"name": to.replace("-", "_"), "pkg": to, "dep_kinds": [held]} for to, held in deps]}
            for name, deps in edges.items()]}}
    facts = cargo.read(SimpleNamespace(inventory=SimpleNamespace(files=sources, headers=sources, text=sources.__getitem__)),
                       [{"cwd": ".", "argv": ["cargo", "metadata", "--locked"]}],
                       [{"returncode": 0, "root": "/work", "stdout": json.dumps(data)}])["facts"]
    # the entry's window comes after the join (`desktop_entries.attach`)
    assert {one["root"]: one.get("surface") for one in facts["starts"]} == {"till": "desktop", "stock": None, "labels": None}
    till, labels = ["libcairo2-dev", "libgtk-3-dev", "libgtk-4-dev"], ["libcairo2-dev", "libgtk-3-dev"]
    assert all(step["needed"] for step in facts["ci_steps"]) and [test["root"] for test in facts["tests"]] == ["."]
    assert sorted((step["cwd"], step["site"], step["packages"]) for step in facts["ci_steps"]) == [
        (".", "labels/Cargo.toml", labels), (".", "till/Cargo.toml", till),
        ("labels", "labels/Cargo.toml", labels), ("till", "till/Cargo.toml", till)]
    assert {one["root"] for one in facts["packages"]} == {"till", "labels"}


def test_a_package_the_go_command_names_main_is_a_start_of_its_module_and_another_package_is_none(tmp_path):
    """`Name` and `Dir` of `go list`: the root's `package main` runs as `go run .` there, declared by its go.mod and its
    import path; the nested module's package `demo` is no start."""
    _, _, record = build(tmp_path, "go_nested", runner=replay("go_nested"))
    assert plain(record["starts"]) == [{"root": ".", "mode": "run", "runner": "go", "argv": ["go", "run", "."],
                                        "declared_in": "go.mod#example.com/app", "program": "app", "port": None,
                                        "needs_build": False}]
    assert record["starts"][0]["sources"] == [premap.label(go)] and "builds" not in record
    _, _, published = build(tmp_path / "published", "go_published", runner=replay("go_published"))
    assert "starts" not in published  # packages `app` and `use`


def test_a_go_program_that_depends_on_a_toolkit_s_application_package_is_on_the_desktop_surface():
    """`Deps` of `go list`: the Fyne and the Gio program open their windows there; the command of the same module that
    uses neither keeps no surface. `reaches` names the import, so the UI detector can say otherwise. The records are
    those Go 1.27.5 printed for such a module, cut to the fields the source reads."""
    def package(folder, *deps):
        path = f"/work/{folder}"
        return {"ImportPath": f"example.com/shop/{folder}", "Name": "main", "Dir": path, "GoFiles": ["main.go"],
                "Target": f"/go/bin/{Path(folder).name}", "Deps": ["fmt", *deps]}

    said = {"go mod edit -json": {"Module": {"Path": "example.com/shop"}},
            "go list -m -json": {"Path": "example.com/shop", "Dir": "/work", "GoMod": "/work/go.mod"}}
    listed = [package("cmd/desk", "fyne.io/fyne/v2", "fyne.io/fyne/v2/app"), package("cmd/gio", "gioui.org/app"),
              package("cmd/stock", "fyne.io/fyne/v2")]
    said["go list -e -json ./..."] = listed
    context = SimpleNamespace(inventory=SimpleNamespace(files=["go.mod"]))
    commands = go.commands(context)
    results = [{"returncode": 0, "stderr": "", "root": "/work", "stdout": "\n".join(
        json.dumps(one) for one in (held if isinstance(held, list) else [held]))}
        for held in (said.get(" ".join(command["argv"]), {}) for command in commands)]
    facts = go.read(context, commands, results)["facts"]
    starts = {start["program"]: start for start in facts["starts"]}
    assert starts["desk"]["surface"] == starts["gio"]["surface"] == "desktop"
    assert starts["desk"]["reaches"] == {"chain": ["cmd/desk"], "tech": "fyne", "import": "fyne.io/fyne/v2/app"}
    # the toolkits' C code is compiled before the start, whose wait is for a window, and no program is left behind
    assert starts["desk"]["needs_build"] and facts["builds"] == [
        {"root": ".", "runner": "go", "argv": ["go", "build", "-o", "/dev/null", "./cmd/desk", "./cmd/gio"],
         "declared_in": "go.mod"}]
    assert starts["stock"] == {"root": ".", "mode": "run", "runner": "go", "argv": ["go", "run", "./cmd/stock"],
                               "declared_in": "go.mod#example.com/shop/cmd/stock", "program": "stock", "port": None,
                               "needs_build": False}


@pytest.mark.parametrize("cut", [1, 4, 20])
def test_a_token_that_a_go_gap_s_cut_falls_in_is_masked_whole(tmp_path, cut):
    """A failed go command's gap keeps the last 400 characters of what it printed. A cut inside a token leaves a part of
    it that no rule reads, so the source checks the whole output before it cuts it (`analysis_services.quoted`)."""
    from secret_formats import BY_NAME

    token = BY_NAME["github-classic-pat"].value(f"go-cut/{cut}")
    tail = " while resolving the module proxy"
    said = "go: " + "w" * 600 + " GOPROXY=https://x:" + token + tail + "." * (400 - len(token) + cut - len(tail))
    assert said.strip()[-400:].startswith(token[cut:])
    project = tmp_path / "project"
    project.mkdir()
    (project / "go.mod").write_text("module example.com/m\n\ngo 1.22\n", encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    ctx = premap.Context(manifest, open_snapshot(manifest))

    def runner(commands):
        return [{"returncode": 1, "stdout": "", "stderr": said, "root": "/work"} for _ in commands]

    status, _, gaps = premap._run(go, ctx, runner)
    quoting = [gap for gap in gaps if gap["detail"].endswith(said[-60:])]
    assert quoting and all("*" * (len(token) - cut) + tail in gap["detail"] for gap in quoting)
    assert token[cut:][:24] not in repr((status, gaps)) and token[-12:] not in repr((status, gaps))


def test_the_scripts_of_a_pyproject_are_starts_of_its_folder_and_a_gui_script_is_on_the_desktop_surface(tmp_path):
    """PEP 621's `[project.scripts]` and `[project.gui-scripts]`, read with `tomllib`: the script by its name, the program the
    project's install puts in its environment."""
    pyproject = ('[project]\nname = "svc"\nversion = "1"\n[project.scripts]\nserve = "svc.web:main"\ncli = "svc.cli:run"\n'
                 '[project.gui-scripts]\ndesk = "svc.gui:main"\n')
    _, _, record = build(tmp_path, "python_nested", sources=(premap.python_build,),
                         extra={"svc/pyproject.toml": pyproject, "svc/svc/__init__.py": ""})
    assert plain(record["starts"]) == [
        {"root": "svc", "mode": "run", "runner": "desk", "argv": ["desk"], "surface": "desktop",
         "declared_in": "svc/pyproject.toml#project.gui-scripts.desk", "port": None, "needs_build": False},
        {"root": "svc", "mode": "run", "runner": "cli", "argv": ["cli"], "declared_in": "svc/pyproject.toml#project.scripts.cli",
         "port": None, "needs_build": False},
        {"root": "svc", "mode": "run", "runner": "serve", "argv": ["serve"], "declared_in": "svc/pyproject.toml#project.scripts.serve",
         "port": None, "needs_build": False}]
    _, _, none = build(tmp_path / "none", "python_nested", sources=(premap.python_build,))
    assert "starts" not in none


def test_uv_reader_gives_members_and_their_edges(tmp_path):
    _, _, record = build(tmp_path, "uv_workspace", runner=replay("uv_workspace"))
    units = by_root(record, "python-project")
    assert set(units) == {"packages/core", "packages/app"}
    assert all(premap.label(uv) in u["sources"] for u in units.values())
    assert units["packages/app"]["depends_on"] == ["ws-core"]
    [workspace] = record["workspace"]
    assert workspace["tool"] == "uv" and sorted(workspace["members"]) == ["packages/app", "packages/core"]
    assert not gaps(record, "model_failed")


def test_uv_reader_gives_every_origin_the_lock_fetches_from():
    """The exported lock names where each package comes from: its index, its files, a git source, an archive."""
    lock = """lock-version = "1.0"
[[packages]]
name = "app"
directory = { path = ".", editable = true }
[[packages]]
name = "six"
index = "https://pypi.org/simple"
sdist = { url = "https://files.pythonhosted.org/packages/six-1.16.0.tar.gz" }
[[packages]]
name = "mylib"
vcs = { type = "git", url = "https://github.com/acme/mylib", commit-id = "0123" }
[[packages]]
name = "corp"
index = "https://pypi.corp.example/simple"
wheels = [{ url = "https://files.corp.example/corp-1.0-py3-none-any.whl" }]
[[packages]]
name = "direct"
archive = { url = "https://user:token@archive.example.org/direct-1.0.tar.gz" }
"""
    commands = [{"tool": "uv", "argv": argv, "cwd": ".", "env": uv.ENV, "phase": "execute"}
                for argv in (uv.EXPORT, uv.TREE)]
    answers = [{"returncode": 0, "stdout": text, "stderr": ""} for text in (lock, "app v0.1.0\n")]
    facts = uv.read(None, commands, answers)["facts"]
    [app] = facts["units"]
    assert "package_origins" not in facts  # an export leaves out extras: `python_build` reads `uv.lock` itself
    assert app["registries"] == ["https://archive.example.org", "https://files.corp.example",
                                 "https://files.pythonhosted.org", "https://github.com", "https://pypi.corp.example",
                                 "https://pypi.org"]


def test_uv_reader_makes_one_unit_without_a_name_of_a_root_that_is_no_package():
    """A workspace root with no `[project]` lists its dependency groups as roots of `uv tree` (`zizmor v1 (group: dev)`):
    they are dependencies, not packages, and the root is one unit with no name (the fastapi template)."""
    lock = ('lock-version = "1.0"\n[[packages]]\nname = "app"\ndirectory = { path = "backend", editable = true }\n'
            '[[packages]]\nname = "zizmor"\nindex = "https://pypi.org/simple"\n')
    tree = ("zizmor v1.30.1 (group: dev)\ntyper v0.27.2 (group: dev)\n├── rich v15.0.0\nprek v0.5.3 (group: dev)\n"
            "app v0.1.0\n├── alembic v1.20.0\n├── coverage v7.16.1 (group: dev)\n")
    commands = [{"tool": "uv", "argv": argv, "cwd": ".", "env": uv.ENV, "phase": "execute"} for argv in (uv.EXPORT, uv.TREE)]
    answers = [{"returncode": 0, "stdout": text, "stderr": ""} for text in (lock, tree)]
    facts = uv.read(None, commands, answers)["facts"]
    assert [(u.get("name"), u["root"]) for u in facts["units"]] == [("app", "backend"), (None, ".")]
    assert facts["workspace"] == [{"tool": "uv", "root": ".", "members": ["backend"]}]


def test_a_failed_uv_export_is_the_cause_of_the_projects_of_its_root_alone(monkeypatch):
    """The projects under a root whose export failed have that failure as their cause; a project that a root which
    answered does not report is missing from it."""
    from daodan.core import python_manifests
    monkeypatch.setattr(python_manifests, "uv_manifests", lambda inventory: {
        "pyproject.toml", "pkg/pyproject.toml", "nested/pyproject.toml", "nested/inner/pyproject.toml"})
    commands = [{"tool": "uv", "argv": argv, "cwd": cwd, "env": uv.ENV, "phase": "execute"}
                for cwd in (".", "nested") for argv in (uv.EXPORT, uv.TREE)]
    lock = 'lock-version = "1.0"\n[[packages]]\nname = "nested"\ndirectory = { path = ".", editable = true }\n'
    failed = {"returncode": 1, "stdout": "", "stderr": "uv.lock needs to be updated"}
    answers = [failed, failed, {"returncode": 0, "stdout": lock, "stderr": ""},
               {"returncode": 0, "stdout": "nested v0.1.0\n", "stderr": ""}]
    gaps = uv.read(SimpleNamespace(inventory=None), commands, answers)["gaps"]
    assert [(g["path"], g["cause"]) for g in gaps] == [(".", "uv command failed"),
                                                       ("nested/inner/pyproject.toml", "missing uv project")]


def test_tsc_reader_gives_the_tsconfigs_in_reference_order_and_their_aliases(tmp_path):
    _, _, record = build(tmp_path, "tsc_alias", runner=replay("tsc_alias"))
    [web] = by_root(record, "npm-package").values()
    assert premap.label(tsc) in web["sources"]
    assert web["config"]["tsconfig"] == ["tsconfig.json", "tsconfig.app.json", "tsconfig.node.json", "tools/tsconfig.json"]
    assert web["config"]["paths"] == {"@/*": ["src/*"]}
    [failed] = [g for g in gaps(record, "model_failed") if g["source"] == premap.label(tsc)]
    assert failed["path"] == "tools/tsconfig.json"


def test_the_files_to_leave_out_come_from_list_files_with_why(tmp_path):
    """The snapshot's header leaves out what Linguist's expressions say (`file_inventory.excluded`), and the pre-map
    holds it with no command: the walk lists `vendor/` and Linguist labels its contents for statistics,
    `gen/` is generated only where `.gitattributes` says so, and a dot folder is outside the perimeter."""
    _, _, record = build(tmp_path, "enry_files")
    assert {(e["path"], e["why"]) for e in record["excluded"]} == {("docs/", "documentation"),
                                                                   ("README.md", "documentation"),
                                                                   ("vendor/", "vendored")}
    assert all(e["sources"] == [premap.LISTED] for e in record["excluded"])
    assert record["binding"]["excluded"] == [{"path": "README.md", "why": "documentation"},
                                             {"path": "docs/", "why": "documentation"},
                                             {"path": "vendor/", "why": "vendored"}]


def _stated_empty(facts) -> set:
    """Every list or mapping a source states empty, as (facet, entry identity, field)."""
    found = set()
    for facet, entries in (facts or {}).items():
        for entry in entries:
            identity = (facet, *(json.dumps(entry.get(k)) for k in ("root", "kind", "tool", "name", "path", "unit")))
            fields = {k: v for k, v in entry.items() if k != "config"}
            fields.update({f"config.{k}": v for k, v in (entry.get("config") or {}).items()})
            if "config" in entry and not entry["config"]:
                fields["config"] = entry["config"]
            found |= {(identity, field) for field, value in fields.items() if value in ([], {})}
    return found


def test_each_recording_answers_every_command_the_pre_map_sends(tmp_path):
    """A recording that lacks the answer to a command the pre-map sends now would leave its source failed in every test
    that replays it, its facts never read from a real answer: record it again (`outputs/record.py <tool> <case>`)."""
    for case in sorted(p.stem for p in (FIXTURES / "outputs").glob("*.json")):
        _, _, record = build(tmp_path / case, case, runner=replay(case))
        assert [g["source"] for g in record["gaps"] if g["kind"] == "source_failed"] == [], case


def test_a_command_that_did_not_answer_never_states_a_fact_empty(tmp_path):
    """A failed command takes away the facts it gives; it never turns one into "none", which would win the join."""
    checked = 0
    for case in sorted(p.stem for p in (FIXTURES / "outputs").glob("*.json")):
        _, manifest, _ = build(tmp_path / case, case, sources=())
        runner = replay(case)
        with open_snapshot(manifest) as store:
            context = premap.Context(manifest, store)
            for source in (go, cargo, uv, tsc, npm, renovate):
                commands = source.commands(context)
                if not commands:
                    continue
                results = runner(commands)
                answered = _stated_empty(source.read(context, commands, results).get("facts"))
                # One command failing, and one kind of command failing in every folder (a project without the
                # lockfile the command reads).
                kinds = {tuple(c["argv"]) + (c["env"].get("GOWORK"),) for c in commands}
                groups = [{i} for i in range(len(commands))] + [
                    {i for i, c in enumerate(commands) if tuple(c["argv"]) + (c["env"].get("GOWORK"),) == kind}
                    for kind in sorted(kinds, key=str)]
                for group in groups:
                    broken = [{**r, "returncode": 1, "stdout": "", "stderr": "failed"} if i in group else r
                              for i, r in enumerate(results)]
                    stated = _stated_empty(source.read(context, commands, broken).get("facts"))
                    assert stated <= answered, (case, source.NAME, [commands[i]["argv"] for i in sorted(group)],
                                                sorted(stated - answered))
                    checked += 1
                if source is npm:  # the queries of `npm.MODEL`, the same way: one, and one kind in every folder
                    at = next(i for i, c in enumerate(commands) if c["argv"][:len(npm.MODEL)] == npm.MODEL)
                    said = json.loads(results[at]["stdout"])
                    asked = [(f, q) for f, answers in said.items() if isinstance(answers, dict) for q in answers]
                    for group in [{one} for one in asked] + [{one for one in asked if one[1] == q} for q in npm.QUERIES]:
                        answer = {f: {q: {"returncode": 1, "stdout": "", "stderr": "failed"} if (f, q) in group else r
                                      for q, r in a.items()} if isinstance(a, dict) else a for f, a in said.items()}
                        broken = [{**r, "stdout": json.dumps(answer)} if i == at else r for i, r in enumerate(results)]
                        stated = _stated_empty(source.read(context, commands, broken).get("facts"))
                        assert stated <= answered, (case, source.NAME, sorted(group), sorted(stated - answered))
                        checked += 1
    assert checked >= 80


def _module(ident, root, kind, ecosystem, name, *, named=True, aliases=(), manifests=(), external=()):
    return {"id": ident, "name": name, "named": named, "kind": kind, "ecosystems": [ecosystem],
            "aliases": list(aliases), "members": [{"path": root}], "manifests": list(manifests),
            "provenance": "build", "external": list(external)}


def test_the_graph_keeps_file_names_and_refers_to_unnamed_or_ambiguous_units_by_root():
    graph = {"modules": [
        _module("a", "apps/a", "python-package", "python", "same", manifests=["apps/a/pyproject.toml"]),
        _module("b", "apps/b", "python-package", "python", "same", manifests=["apps/b/pyproject.toml"]),
        _module("p", "scripts", "python-package", "python", "scripts", named=False,
                manifests=["scripts/requirements.txt"], external=["requests"]),
    ], "edges": [{"source": "a", "target": "b", "kind": "declares"}]}
    facts = module_graph.facts(graph)
    by_root = {u["root"]: u for u in facts["units"]}
    assert by_root["apps/a"]["depends_on"] == ["apps/b"]
    assert by_root["scripts"]["name"] is None
    assert {(d["unit"], d["name"]) for d in facts["dependencies"]} == {("scripts", "requests")}
    assert module_graph.references(graph) == {"a": "apps/a", "b": "apps/b", "p": "scripts"}


def test_writing_a_snapshot_derives_the_pre_map_before_anything_reads_the_project(tmp_path, monkeypatch):
    """The pre-map is the first thing an analysis knows about a project: `snapshot.py write` leaves it beside the
    manifest with the module graph it is built on, and fresh."""
    import subprocess
    # --no-engine controls the background indexer. Keep the module probes offline as well.
    monkeypatch.setenv("DAODAN_CONTAINER", "off")
    project = tmp_path / "proj"
    for rel, text in PROJECTS["go_nested"].items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    package_root = Path(premap.__file__).resolve().parents[3]
    for name, options, expected in (("with", [], True), ("without", ["--no-modules"], False)):
        manifest = tmp_path / name / "manifest.sqlite"
        done = subprocess.run([sys.executable, "-B", "-m", "daodan.core.snapshot", "write", str(project), "--out",
                               str(manifest), "--no-engine", "--no-index", *options], cwd=package_root,
                              capture_output=True, text=True, timeout=300)
        assert done.returncode == 0, done.stderr
        assert premap.path(manifest).is_file() is expected
        if expected:
            assert premap.state(manifest)["state"] == "fresh"
            assert "premap:" in done.stdout
            record = FindModules.ensure_premap(manifest)
            assert not premap.roots(record, {"go-module"}, {"go"})
            assert gaps(record, "model_unit_missing")


def test_the_folders_an_indexer_runs_in_come_from_the_units_and_the_workspaces(tmp_path):
    """Nothing downstream looks for manifests on its own: the roots of the units of the indexer's kinds, and of
    the workspaces of its tools (a virtual Cargo workspace is no crate, yet rust-analyzer starts there)."""
    _, _, go_record = build(tmp_path / "go", "go_nested", runner=replay("go_nested"))
    assert premap.roots(go_record, {"go-module"}, {"go"}) == {"", "_examples/demo"}
    _, _, rust_record = build(tmp_path / "rust", "rust_buildrs", runner=replay("rust_buildrs"))
    assert premap.roots(rust_record, {"cargo-crate"}, {"cargo"}) == {"", "flags", "gen"}
    assert premap.roots(rust_record, {"go-module"}, {"go"}) == set()
    _, _, mixed = build(tmp_path / "mixed", "mixed", sources=(module_graph,))
    assert not premap.roots(mixed, {"npm-package"}, {"npm", "pnpm", "lerna"})
    assert premap.roots(mixed, {"python-project"}, {"uv"}) == {""}


def test_npm_reader_gives_workspace_members_and_entry_files(tmp_path):
    _, _, record = build(tmp_path, "npm_workspace", runner=replay("npm_workspace"))
    units = by_root(record, "npm-package")
    assert set(units) == {".", "packages/a", "packages/b"}
    assert all(any(s.startswith("npm@") for s in u["sources"]) for u in units.values())
    assert units["packages/a"]["config"]["entry_files"] == [
        "packages/a/bin/a.js", "packages/a/dist/index.js", "packages/a/esm/index.mjs"]
    assert units["packages/b"]["depends_on"] == ["a"]
    assert [sorted(w["members"]) for w in record["workspace"] if w["tool"] == "npm"] == [["packages/a", "packages/b"]]


def test_npm_is_asked_once_for_a_workspace_in_its_root(tmp_path):
    """`npm.MODEL` over the three folders of `npm_workspace`: npm's config names the root as the prefix of both
    members, so npm query runs in the root alone and each member prints the root's folder."""
    _, manifest, _ = build(tmp_path, "npm_workspace", sources=())
    with open_snapshot(manifest) as store:
        commands = npm.commands(premap.Context(manifest, store))
    [model] = [c for c in commands if c["argv"][:len(npm.MODEL)] == npm.MODEL]
    assert model["argv"][len(npm.MODEL):] == [".", "packages/a", "packages/b"]
    [answer] = replay("npm_workspace")([model])
    said = json.loads(answer["stdout"])
    assert (sorted(said["."]), said["packages/a"], said["packages/b"]) == (sorted(npm.QUERIES), ".", ".")


def test_npm_reader_links_a_package_to_the_local_folder_a_file_dependency_names(tmp_path):
    """The lockfile's npm query supplies the edge for a local file link outside a workspace."""
    _, _, record = build(tmp_path, "npm_local_link", runner=replay("npm_local_link"))
    units = by_root(record, "npm-package")
    assert set(units) == {"packages/app", "packages/lib"}
    assert units["packages/app"]["depends_on"] == ["@acme/lib"]
    assert units["packages/app"]["path_dependencies"] == [{"name": "@acme/lib", "path": "packages/lib"}]
    assert all(all(not source.startswith("modules.py@") for source in unit["sources"]) for unit in units.values())
    assert units["packages/lib"]["depends_on"] == []
    assert [w for w in record["workspace"] if w["tool"] == "npm"] == []


def _renovate(tmp_path, files: dict, package_files: dict) -> dict:
    """What the Renovate reader keeps of a report, on a project of `files`."""
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    report = {"repositories": {"local": {"packageFiles": package_files}}}
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        return renovate.read(context, [], [{"returncode": 0, "stdout": json.dumps(report), "stderr": ""}])["facts"]


def test_a_constraint_renovate_extracts_from_the_file_is_a_toolchain_not_a_package(tmp_path):
    """Poetry's `python`, Composer's `php`, pub's `dart` and `flutter`, global.json's SDK: the same file states
    them as constraints. Not packages a unit uses: `rich` is one. Renovate's poetry manager reports no constraint for
    a `[project]` table's `requires-python` and supersedes the manager that does (as on Gaphor): the reader states it
    from the file; a poetry file without the field states none."""
    files = {"pyproject.toml": '[tool.poetry]\nname = "app"\n[tool.poetry.dependencies]\npython = "^3.10"\nrich = "^13"\n',
             "gui/pyproject.toml": '[project]\nname = "gui"\nrequires-python = ">=3.13,<3.16"\ndependencies = ["rich"]\n',
             "old/pyproject.toml": '[tool.poetry]\nname = "old"\n[tool.poetry.dependencies]\nrich = "^13"\n'}
    facts = _renovate(tmp_path, files, {"poetry": [
        {"packageFile": "pyproject.toml", "extractedConstraints": {"python": "^3.10"},
         "deps": [{"depName": "python", "currentValue": "^3.10", "depType": "dependencies"},
                  {"depName": "rich", "currentValue": "^13", "depType": "dependencies"}]},
        {"packageFile": "gui/pyproject.toml", "extractedConstraints": {}, "deps": []},
        {"packageFile": "old/pyproject.toml", "extractedConstraints": {}, "deps": []}]})
    assert facts == {"toolchains": [{"tool": "python", "version": "^3.10", "declared_in": "pyproject.toml"},
                                    {"tool": "python", "version": ">=3.13,<3.16", "declared_in": "gui/pyproject.toml"}],
                     "packages": [{"ecosystem": "pypi", "name": "rich", "declared_in": "pyproject.toml",
                                   "version": "^13"}]}


def test_a_deno_task_is_no_package_and_the_npm_package_it_runs_is_one(tmp_path):
    """Renovate 44.239.1's own answer for this file: a task whose command names no package is a dependency named by the
    whole command, password included. One that runs `npm:vite@5.4.0` names Vite, without the rest of the command."""
    word = "hunter2"  # invented, and out of the commands: a scanner of secrets reads this file
    text = json.dumps({"tasks": {"start": f"API_PASSWORD={word} deno run -A main.ts",
                                 "seed": {"command": f"deno run seed.ts --token {word}"},
                                 "build": f"TOKEN={word} deno run -A npm:vite@5.4.0 build"},
                       "imports": {"preact": "npm:preact@^10.19.0"}})
    unsupported = {"skipStage": "extract", "skipReason": "unsupported"}
    facts = _renovate(tmp_path, {"web/deno.json": text}, {"deno": [{"packageFile": "web/deno.json", "deps": [
        {"datasource": "npm", "versioning": "deno", "depName": "preact", "currentValue": "^10.19.0",
         "depType": "imports", "currentRawValue": "npm:preact@^10.19.0", "packageName": "preact"},
        *({"depType": kind, "depName": command, "packageName": command, **unsupported} for kind, command in (
            ("tasks", f"API_PASSWORD={word} deno run -A main.ts"),
            ("tasks.command", f"deno run seed.ts --token {word}"))),
        {"datasource": "npm", "versioning": "deno", "depName": "vite", "currentValue": "5.4.0", "depType": "tasks",
         "currentRawValue": "npm:vite@5.4.0", "packageName": "vite"}]}]})
    assert [(p["ecosystem"], p["name"]) for p in facts["packages"]] == [("npm", "preact"), ("npm", "vite")]
    assert word not in json.dumps(facts)


def test_a_pub_sdk_is_the_module_graph_s_toolchain_and_no_package(tmp_path):
    """`flutter: {sdk: flutter}` is the Flutter SDK, which the pubspec's `sdk:` names: a toolchain, not the package
    Renovate's pub manager reports; `flutter_test`, a package the SDK ships, stays one."""
    files = {"pubspec.yaml": "name: app\ndependencies:\n  flutter:\n    sdk: flutter\n  dio: ^5.0.0\n"
                             "dev_dependencies:\n  flutter_test:\n    sdk: flutter\n"}
    facts = _renovate(tmp_path, files, {"pub": [{"packageFile": "pubspec.yaml", "deps": [
        {"depName": "flutter", "depType": "dependencies", "currentValue": "", "datasource": "dart"},
        {"depName": "dio", "depType": "dependencies", "currentValue": "^5.0.0", "datasource": "dart"},
        {"depName": "flutter_test", "depType": "dev_dependencies", "currentValue": "", "datasource": "dart"}],
        "extractedConstraints": {}}]})
    assert [p["name"] for p in facts["packages"]] == ["dio", "flutter_test"]
    with open_snapshot(tmp_path / "out" / "manifest.sqlite") as store:
        found = module_graph.run(premap.Context(tmp_path / "out" / "manifest.sqlite", store))["facts"]
    assert found["toolchains"] == [{"tool": "flutter", "declared_in": "pubspec.yaml"}]
    assert {p["name"] for p in found["packages"]} == {"dio", "flutter_test"}


def test_the_sdk_of_global_json_is_the_dotnet_toolchain(tmp_path):
    """Renovate names it `dotnet-sdk`: the tool the build runs on is `dotnet`, the name the preparation installs."""
    files = {"global.json": '{"sdk": {"version": "8.0.404", "rollForward": "latestFeature"}}\n'}
    facts = _renovate(tmp_path, files, {"nuget": [{"packageFile": "global.json", "deps": [
        {"depName": "dotnet-sdk", "depType": "dotnet-sdk", "currentValue": "8.0.404"}],
        "extractedConstraints": {"dotnet-sdk": "8.0.404"}}]})
    assert facts == {"toolchains": [{"tool": "dotnet", "version": "8.0.404", "declared_in": "global.json"}]}


def test_the_bun_a_workflow_sets_up_is_the_bun_toolchain(tmp_path):
    """full-stack-fastapi: Bun's version is only in its workflows, `oven-sh/setup-bun` with
    `bun-version`, which Renovate's github-actions manager reports as the npm package `bun` (`uses-with`,
    known-actions/npm.ts); the action itself is no toolchain."""
    files = {"package.json": '{"name": "a", "scripts": {"test": "bun run --filter frontend test"}}\n'}
    facts = _renovate(tmp_path, files, {"github-actions": [{"packageFile": ".github/workflows/playwright.yml", "deps": [
        {"depName": "oven-sh/setup-bun", "currentValue": "v2.2.0", "depType": "action"},
        {"depName": "bun", "packageName": "bun", "datasource": "npm", "currentValue": "1.3.12", "depType": "uses-with"},
        {"depName": "@biomejs/biome", "packageName": "@biomejs/biome", "currentValue": "2.6.3",
         "depType": "uses-with"}]}]})
    assert facts["toolchains"] == [{"tool": "bun", "version": "1.3.12",
                                    "declared_in": ".github/workflows/playwright.yml"}]


def test_a_constraint_no_file_writes_is_left_out_and_a_written_one_stays(tmp_path):
    """Renovate derives `npm >=7` from the lockfile's format and repeats the root's `packageManager` on every
    member: a toolchain is what a file writes."""
    files = {"package.json": '{"name": "a", "engines": {"node": ">=18"}}\n', "web/package.json": '{"name": "w"}\n'}
    facts = _renovate(tmp_path, files, {"npm": [
        {"packageFile": "package.json", "extractedConstraints": {"node": ">=18", "npm": ">=7"}, "deps": []},
        {"packageFile": "web/package.json", "extractedConstraints": {"npm": "10.8.2"}, "deps": []}]})
    assert facts["toolchains"] == [{"tool": "node", "version": ">=18", "declared_in": "package.json"}]


def test_the_maven_wrapper_gives_maven_and_not_its_own_version(tmp_path):
    files = {"pom.xml": "<project/>\n", ".mvn/wrapper/maven-wrapper.properties": "distributionUrl=x\n"}
    facts = _renovate(tmp_path, files, {"maven-wrapper": [{"packageFile": ".mvn/wrapper/maven-wrapper.properties", "deps": [
        {"depName": "maven", "currentValue": "3.9.9"}, {"depName": "maven-wrapper", "currentValue": "3.3.2"}]}]})
    assert [(t["tool"], t["version"]) for t in facts["toolchains"]] == [("maven", "3.9.9")]


def test_the_packages_a_file_declares_give_no_fact_and_its_runtime_is_a_toolchain(tmp_path):
    """A Bazel module, a Helm chart, a Terraform module: their packages are each analyzer's; the Terraform release a
    file requires is a toolchain. A Conan file's requirements are packages of ecosystem `conan`."""
    files = {"MODULE.bazel": 'bazel_dep(name = "rules_cc", version = "0.0.9")\n', "conanfile.txt": "[requires]\nfmt/10.2.1\n",
             "main.tf": 'terraform {\n  required_version = ">= 1.6.0"\n}\n', "charts/shop/Chart.yaml": "name: shop\n"}
    facts = _renovate(tmp_path, files, {
        "bazel-module": [{"packageFile": "MODULE.bazel", "deps": [{"depName": "rules_cc", "currentValue": "0.0.9", "depType": "bazel_dep"}]}],
        "conan": [{"packageFile": "conanfile.txt", "deps": [{"depName": "fmt", "currentValue": "10.2.1", "depType": "requires"}]}],
        "terraform": [{"packageFile": "main.tf", "deps": [
            {"depName": "cloudposse/label/null", "currentValue": "0.25.0", "depType": "module"},
            {"depName": "hashicorp/terraform", "currentValue": ">= 1.6.0", "depType": "required_version"}]}],
        "helmv3": [{"packageFile": "charts/shop/Chart.yaml", "deps": [{"depName": "postgresql", "currentValue": "16.2.1"}]}]})
    assert facts == {"toolchains": [{"tool": "terraform", "version": ">= 1.6.0", "declared_in": "main.tf"}],
                     "packages": [{"ecosystem": "conan", "name": "fmt", "version": "10.2.1",
                                   "declared_in": "conanfile.txt"}]}


def test_an_image_tag_gives_the_version_renovates_docker_versioning_reads_and_one_without_stays_a_gap(tmp_path):
    """tududi's `FROM node:22-alpine`: Renovate's docker versioning reads a tag as a version, past a `v`, up
    to the first hyphen, and a compatibility suffix, the image's variant: Node 22 on Alpine. A tag whose first part
    is no version, or that looks like a commit hash, stays as the file writes it, which no preparation installs."""
    from daodan.core import preparation

    def image(name, tag):
        return {"depName": name, "currentValue": tag, "datasource": "docker", "depType": "final"}
    facts = _renovate(tmp_path, {"Dockerfile": "FROM node:22-alpine\n"}, {
        "dockerfile": [{"packageFile": "Dockerfile", "deps": [
            image("node", "22-alpine"), image("python", "v3.12.4-slim-bookworm"), image("eclipse-temurin", "21.0.5_11-jdk"),
            image("ruby", "alpine"), image("golang", "deadbee")]}],
        "docker-compose": [{"packageFile": "docker-compose.yml", "deps": [image("node", "lts-alpine")]}]})
    assert [(t["tool"], t["version"], t["declared_in"]) for t in facts["toolchains"]] == [
        ("node", "22", "Dockerfile"), ("python", "3.12.4", "Dockerfile"), ("java", "21.0.5_11", "Dockerfile"),
        ("ruby", "alpine", "Dockerfile"), ("go", "deadbee", "Dockerfile"), ("node", "lts-alpine", "docker-compose.yml")]
    plan = preparation.toolchains(facts["toolchains"])
    assert [line.split(" install ")[1].split(" ")[0] for line in plan["lines"] if " install " in line] == [
        "node@22", "python@3.12.4"]
    assert [(g["tool"], g["version"]) for g in plan["gaps"]] == [
        ("java", "21.0.5_11"), ("ruby", "alpine"), ("go", "deadbee"), ("node", "lts-alpine")]


def test_a_dev_container_image_s_tag_gives_its_language_s_version_by_that_image_family_s_scheme(tmp_path):
    """kotlinconf's devcontainer starts from mcr.microsoft.com/devcontainers/java:1-21. That family's tags
    are `<image version>-<Java version>[-<OS>]` or `<Java version>[-<OS>]` (devcontainers/images, src/java/README.md:
    `3.1.9-11-bookworm`, `25-trixie`): Java 21, not the image's own 1."""
    def image(tag):
        return {"depName": "mcr.microsoft.com/devcontainers/java", "currentValue": tag, "datasource": "docker",
                "depType": "image"}
    facts = _renovate(tmp_path, {".devcontainer/devcontainer.json": "{}\n"}, {"devcontainer": [
        {"packageFile": ".devcontainer/devcontainer.json",
         "deps": [image(tag) for tag in ("1-21", "3.1.9-11-bookworm", "25-trixie", "17", "latest")]}]})
    assert [t["version"] for t in facts["toolchains"]] == ["21", "11", "25", "17", "latest"]
    assert {t["tool"] for t in facts["toolchains"]} == {"java"}


def test_the_same_toolchain_in_one_file_is_one_fact_with_or_without_a_fragment():
    parts = [part("jvm-files", "reader", toolchains=[{"tool": "gradle", "version": "8.11.1",
                                                      "declared_in": "gradle/wrapper/gradle-wrapper.properties#distributionUrl"}]),
             part("renovate", "reader", toolchains=[{"tool": "gradle", "version": "8.11.1",
                                                     "declared_in": "gradle/wrapper/gradle-wrapper.properties"}])]
    [entry] = premap.join(parts)["toolchains"]
    assert entry["sources"] == ["jvm-files", "renovate"]


def test_renovate_reader_gives_declared_toolchains(tmp_path):
    _, _, record = build(tmp_path, "versions", runner=replay("versions"))
    label = premap.label(renovate)
    node = {(t["declared_in"], t["version"]) for t in record["toolchains"] if t["tool"] == "node" and label in t["sources"]}
    assert node >= {(".nvmrc", "20.11.0"), ("package.json", ">=20")}
    assert "dependencies" not in record


def test_a_ci_step_that_runs_a_jvm_or_dotnet_build_s_tests_is_a_tests_entry_of_the_ci(tmp_path):
    """`./gradlew test --info`, `mvn -B -Pci verify` and `dotnet test -c Release` in workflow steps: runners the JVM
    and .NET observers declare (`dynamic.jvm.RUNNERS`, the wrapper under its own name, its folder aside;
    `dynamic.dotnet.RUNNER`), so each is a `tests` entry of the CI in its step's folder with its words, by the
    reader's one rule (`renovate._runners`, T3.B.27)."""
    workflow = {"jobs": {
        "jvm": {"steps": [{"uses": "actions/checkout@v5"}, {"run": "./gradlew test --info"},
                          {"run": "mvn -B -Pci verify", "working-directory": "api"}]},
        "dotnet": {"defaults": {"run": {"working-directory": "tests/Shop.Tests"}},
                   "steps": [{"run": "dotnet test -c Release"}]}}}
    project = tmp_path / "proj"
    for rel, text in {"build.gradle.kts": "plugins { java }\n", ".github/workflows/ci.yml": "jobs: {}\n"}.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    report = {"repositories": {"local": {"packageFiles": {}}}}
    printed = f".github/workflows/ci.yml\n{json.dumps(workflow)}\n"
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        context.stated = {"tests": []}
        facts = renovate.read(context, renovate.commands(context),
                              [{"returncode": 0, "stdout": json.dumps(report), "stderr": ""},
                               {"returncode": 0, "stdout": printed, "stderr": ""}])["facts"]
    path = ".github/workflows/ci.yml#jobs."
    assert facts["tests"] == [
        {"root": ".", "runner": "gradlew", "argv": ["./gradlew", "test", "--info"], "declared_in": path + "jvm.steps.1",
         "source": "ci"},
        {"root": "api", "runner": "mvn", "argv": ["mvn", "-B", "-Pci", "verify"], "declared_in": path + "jvm.steps.2",
         "source": "ci"},
        {"root": "tests/Shop.Tests", "runner": "dotnet test", "argv": ["dotnet", "test", "-c", "Release"],
         "declared_in": path + "dotnet.steps.0", "source": "ci"}]
    assert {"gradle", "gradlew", "mvn", "mvnw", "dotnet test"} <= set(renovate._runners())


def test_a_repository_renovate_ends_before_reading_its_files_is_a_gap_not_an_empty_answer(tmp_path):
    """Renovate's local platform reads the project's config and resolves the presets it extends: with the network
    blocked one of GitHub's ends the repository, and so does a config that disables Renovate, each with exit 0 and no
    file read (answers recorded on Modal, `fixtures/premap/renovate/ended.json`). Each is a `model_failed` gap that says
    why, not an extraction that found nothing."""
    recorded = json.loads((FIXTURES / "renovate" / "ended.json").read_text(encoding="utf-8"))
    files = {"pyproject.toml": '[project]\nname = "syn"\nversion = "0"\nrequires-python = ">=3.12"\n',
             ".python-version": "3.12\n", "main.py": "print(1)\n"}
    for case, said in (("preset", "Host error: getaddrinfo EAI_AGAIN api.github.com: https://api.github.com/repos/"
                                  "GoogleCloudPlatform/kubernetes-engine-samples/contents/.github/renovate-configs/"
                                  "dee-platform-ops.json5"), ("disabled", "(disabled)")):
        project, manifest = tmp_path / case / "proj", tmp_path / case / "out" / "manifest.sqlite"
        for rel, text in {**files, "renovate.json": json.dumps(recorded[case]["renovate.json"])}.items():
            (project / rel).parent.mkdir(parents=True, exist_ok=True)
            (project / rel).write_text(text, encoding="utf-8", newline="\n")
        snapshot.read_project(project, manifest)
        answer = recorded[case]["answer"]
        assert answer["returncode"] == 0
        with open_snapshot(manifest) as store:
            result = renovate.read(premap.Context(manifest, store), [], [answer])
        assert "toolchains" not in result["facts"] and "packages" not in result["facts"]
        [gap] = [g for g in result["gaps"] if g["kind"] == "model_failed"]
        assert gap["detail"].startswith("renovate ended the repository (") and said in gap["detail"], gap
        # the host of the URL the preset was asked at, which the runner asks the user about (`container_runner.reach`)
        assert renovate.asked(answer) == (["api.github.com"] if case == "preset" else [])
    for other in ({"stdout": '{"yarn.lock": {"descriptors": [], "origins": []}}'}, {"stdout": ".github/workflows/ci.yml\nnull\n"}, {"stdout": ""}):
        assert renovate.asked(other) == []  # the answers of the other commands name no host


# -------------------------------------------------------- requirements files

def test_a_requirements_file_alone_makes_a_unit_and_its_includes_belong_to_it(tmp_path):
    _, _, record = build(tmp_path, "req_includes")
    units = by_root(record, "python-project")
    assert set(units) == {".", "libs/localpkg"}
    root = units["."]
    assert (root["name"], root["manifest"], root["depends_on"]) == (None, "requirements.txt", ["localpkg"])
    assert root["config"]["requirements"] == ["requirements-dev.txt", "requirements.txt", "requirements/base.txt"]
    assert root["registries"] == ["https://github.com", "https://pypi.example.org"]  # an index, a VCS requirement
    installed = {"*": "https://pypi.example.org", "mylib": "https://github.com"}  # by each run that installs the file
    assert origins(record, "pypi") == {".": {"mylib": "https://github.com"}, "requirements-dev.txt": installed,
                                       "requirements.txt": installed, "requirements/base.txt": installed}


def test_the_links_and_url_requirements_of_a_requirements_file_are_registries(tmp_path):
    extra = ("-f https://download.example.com/wheels\n-f ./wheels\n"
             "pkg @ https://user:secret@files.example.net/pkg-1.0-py3-none-any.whl\n"
             "-e git+ssh://git@gitlab.example.com/acme/tool.git#egg=tool\nhttps://archive.example.org/p-1.0.tar.gz\n")
    _, _, record = build(tmp_path, "req_includes", extra={"requirements-urls.txt": extra})
    assert by_root(record, "python-project")["."]["registries"] == [
        "https://archive.example.org", "https://download.example.com", "https://files.example.net",
        "https://github.com", "https://pypi.example.org", "ssh://gitlab.example.com"]
    assert origins(record, "pypi")["requirements-urls.txt"] == {
        "*": "https://download.example.com", "pkg": "https://files.example.net", "tool": "ssh://gitlab.example.com"}
    assert "*" not in origins(record, "pypi")["."]  # what one file sets is not the folder's


def test_a_requirement_path_outside_the_copy_is_refused_and_one_inside_is_unresolved(tmp_path):
    """The preparation's rule (`preparation.refusal`): a path outside the copy or absolute is
    `local_dependency_refused`; one inside the copy with no build unit there stays `dependency_unresolved`."""
    extra = {"requirements-local.txt": "../outside/pkg\n/srv/abs/pkg\n./missing\n"}
    _, _, record = build(tmp_path, "req_includes", extra=extra)
    assert {(g["entry"], g["file"], g["path"]) for g in gaps(record, "local_dependency_refused")} == {
        ("../outside/pkg", "requirements-local.txt", "."), ("/srv/abs/pkg", "requirements-local.txt", ".")}
    assert [g["detail"] for g in gaps(record, "dependency_unresolved")] == ["./missing: no build unit at missing"]


def test_a_pip_compile_output_is_the_lock_of_its_in_file(tmp_path):
    _, _, record = build(tmp_path, "req_pip_tools")
    [unit] = by_root(record, "python-project").values()
    assert unit["manifest"] == "requirements.in"
    assert unit["config"]["requirements"] == ["dev-requirements.in", "dev-requirements.txt", "requirements.in",
                                              "requirements.txt"]


def test_service_folders_with_requirements_are_units_and_one_beside_a_pyproject_joins_it(tmp_path):
    _, _, record = build(tmp_path, "req_services")
    units = by_root(record, "python-project")
    assert set(units) == {"vote", "load-gen", "functions-python"}
    assert units["vote"]["manifest"] == "vote/requirements.txt" and units["vote"]["name"] is None
    assert units["functions-python"]["manifest"] == "functions-python/pyproject.toml"
    assert units["functions-python"]["config"]["requirements"] == ["functions-python/requirements-test.txt"]
    assert [r["root"] for r in premap.python_runs(record)] == ["functions-python", "load-gen", "vote"]
    assert "functions-python/requirements-test.txt" in premap.python_runs(record)[0]["manifests"]
    assert not [g for g in gaps(record, "code_outside_units") if g["language"] == "Python"]


# ---------------------------------------------------------- the stage's views

def test_python_runs_are_the_outermost_python_roots_with_their_manifests(tmp_path):
    _, _, record = build(tmp_path, "python_nested")
    assert premap.python_runs(record) == [
        {"root": "functions-python", "name": "shop-functions",
         "manifests": ["functions-python/pyproject.toml", "functions-python/tools/probe/pyproject.toml"],
         "source_roots": ["tools/probe/src"]},
        {"root": "utils/arena", "name": "arena", "manifests": ["utils/arena/pyproject.toml"], "source_roots": []}]


def test_a_uv_workspace_is_one_python_run_at_its_root(tmp_path):
    _, _, record = build(tmp_path, "uv_workspace", runner=replay("uv_workspace"))
    assert premap.python_runs(record) == [
        {"root": "", "name": None, "source_roots": [],
         "manifests": ["packages/app/pyproject.toml", "packages/core/pyproject.toml", "pyproject.toml", "uv.lock"]}]


# -------------------------------------------------------------------- gaps

def test_an_absent_submodule_is_excluded_and_a_gap(tmp_path):
    _, _, record = build(tmp_path, "submodule_absent")
    [excluded] = [e for e in record["excluded"] if e["why"] == "submodule"]  # `.gitmodules` is Linguist's vendored
    assert excluded["path"] == "vendor/logfmt/" and excluded["why"] == "submodule"
    [gap] = gaps(record, "submodule_absent")
    assert gap["path"] == "vendor/logfmt" and gap["source"].startswith("gitmodules@")


def test_python_code_without_a_manifest_is_a_gap_not_a_unit(tmp_path):
    _, _, record = build(tmp_path, "loose_python")
    assert not record["units"]
    [gap] = [row for row in gaps(record, "code_outside_units") if row["language"] == "Python"]
    assert gap["path"] == "scripts" and gap["language"] == "Python" and gap["files"] == 2


def test_code_no_unit_holds_is_a_gap_of_each_outermost_folder_with_the_files_inside_it(tmp_path):
    """A unit's folder and an excluded one (a submodule) hold their files; `scriptsX` is no folder of `scripts`; the
    files of `tools/a/b` count in `tools/a`, which holds it, beside `tools/e`."""
    extra = {".gitmodules": '[submodule "lib"]\n\tpath = ext/lib\n\turl = https://github.com/example/lib.git\n',
             "ext/lib/v.py": "V = 1\n", "pkg/pyproject.toml": '[project]\nname = "pkg"\n', "pkg/m.py": "M = 1\n",
             "pkg/sub/n.py": "N = 1\n", "scriptsX/y.py": "Y = 1\n", "tools/a/d.py": "D = 1\n",
             "tools/a/b/c.py": "C = 1\n", "tools/e/f.py": "F = 1\n"}
    _, _, record = build(tmp_path, "loose_python", extra=extra)
    assert [(g["path"], g["files"], g["detail"]) for g in gaps(record, "code_outside_units") if g["language"] == "Python"] == [
        ("scripts", 2, "2 Python files that no unit of kind python-project holds"),
        ("scriptsX", 1, "1 Python files that no unit of kind python-project holds"),
        ("tools/a", 2, "2 Python files that no unit of kind python-project holds"),
        ("tools/e", 1, "1 Python files that no unit of kind python-project holds")]


def test_an_unreadable_package_manifest_names_its_reader(tmp_path):
    _, _, record = build(tmp_path, "mixed", extra={"broken/package.json": "{not json"})
    [gap] = gaps(record, "manifest_unreadable")
    assert gap["path"] == "broken/package.json" and gap["source"].startswith("npm-files@")
    assert gap["cause"] and gap["remedy"]
    assert {g["path"] for g in gaps(record, "model_unit_missing")} == {"web/package.json"}  # broken's cause is its gap


def test_a_unit_another_source_states_never_comes_back_as_a_fact_of_the_module_graph(tmp_path):
    """`modules.sync_with_premap` writes the pre-map's units into modules.json: the pre-map derived again states
    only what the manifests and its sources state, not what the previous pre-map put there."""
    from daodan.core import modules
    stating = fake("model-units", "model", lambda _: {"facts": {"units": [unit("lib", "cargo-crate", "gen")]}})
    _, manifest, first = build(tmp_path, "mixed", sources=(module_graph, stating), extra={"lib/src/lib.rs": "pub fn a() {}\n"})
    assert ("lib", "cargo-crate") in {(u["root"], u["kind"]) for u in first["units"]}
    modules.sync_with_premap(manifest, first)
    again = premap.write(manifest, sources=(module_graph,))
    assert {(u["root"], u["kind"]) for u in again["units"]} == {(".", "python-project")}


def test_the_build_units_come_from_the_snapshot_never_from_modules_json(tmp_path, monkeypatch):
    """The pre-map derives the build units in memory (`module_derive.build_graph`): the units and workspaces of
    the module graph, no `modules.json` read or written, and no gap of the declared or proposed modules."""
    from daodan.core import module_derive
    from daodan.core import modules

    def refused(*_, **__):
        raise AssertionError("the pre-map reads modules.json")

    monkeypatch.setattr(modules, "ensure_graph", refused)
    shape = lambda u: json.dumps({k: u.get(k) for k in ("root", "kind", "name", "manifest", "depends_on")})  # noqa: E731
    members = lambda w: (w["tool"], w["root"], sorted(w["members"]))  # noqa: E731
    for name in ("mixed", "gradle", "npm_workspace", "uv_workspace", "go_nested", "jvm_files", "req_services"):
        extra = {"codebase-modules.json": "{not json"} if name == "mixed" else None
        _, manifest, record = build(tmp_path / name, name, sources=(module_graph,), extra=extra)
        with open_snapshot(manifest) as store:
            graph = module_graph.facts(module_derive.derive(store, ledger=[]))
        assert record["units"] or gaps(record, "model_unit_missing"), name
        assert sorted(map(shape, record["units"])) == sorted(map(shape, graph["units"])), name
        assert sorted(map(members, record.get("workspace", []))) == sorted(map(members, graph["workspace"])), name
        assert not modules.graph_name(manifest).exists(), name
        assert name != "mixed" or not gaps(record, "modules_unreadable")


def test_two_build_units_in_one_folder_keep_their_ambiguous_ownership_as_a_gap(tmp_path):
    """Which of two units in one folder owns its files the build tells apart, not the folder: a fact of the build
    units that the pre-map keeps as the module graph states it."""
    extra = {"deno.json": '{"name": "site"}', "main.py": "VALUE = 1\n"}
    _, _, record = build(tmp_path, "mixed", sources=(module_graph,), extra=extra)
    [gap] = gaps(record, "ownership_ambiguous")
    assert gap["path"] == "." and gap["source"].startswith("modules.py@")
    assert gap["detail"] == "Directory scope cannot distinguish build ownership: acme, site"


# ------------------------------------------------------------------ preparation

def model(name, commands, read):
    return SimpleNamespace(NAME=name, VERSION="1", RANK="model", commands=commands, read=read)


def test_the_readers_run_first_and_their_toolchains_go_to_the_runner(tmp_path):
    """The model source comes first in the sources, the reader stating Go 1.22.4 after it: the runner still gets
    that version, and the statuses keep the sources' order."""
    asked = []

    def runner(commands, toolchains=()):
        asked.append([(t["tool"], t["version"]) for t in toolchains])
        return [{"returncode": 0, "stdout": "", "stderr": "", "root": "/p"} for _ in commands]

    built = model("built", lambda context: [{"tool": "go", "argv": ["go"], "cwd": ".", "env": {}}],
                  lambda context, commands, results: {"facts": {}})
    declared = fake("declared", "reader", lambda context: {"facts": {"toolchains": [
        {"tool": "go", "version": "1.22.4", "declared_in": "go.mod#go"}]}})
    _, _, record = build(tmp_path, "mixed", sources=(built, declared), runner=runner)
    assert asked == [[("go", "1.22.4")]]
    assert [s["source"] for s in record["sources"]] == ["built@1", "declared@1"]


def test_a_runner_that_takes_no_toolchains_still_runs(tmp_path):
    built = model("built", lambda context: [{"tool": "go", "argv": ["go"], "cwd": ".", "env": {}}],
                  lambda context, commands, results: {"facts": {}})
    _, _, record = build(tmp_path, "mixed", sources=(built,), runner=lambda commands: [
        {"returncode": 0, "stdout": "", "stderr": "", "root": "/p"} for _ in commands])
    assert record["sources"][0]["state"] == "ran"


def test_the_gaps_the_runner_hands_back_are_the_sources_gaps(tmp_path):
    """The runner's preparation could not install Go 1.22.4: the gap rides on the answers and lands in the record
    with the source's label; the commands' answers still reach `read`."""
    gap = {"kind": "toolchain_unavailable", "tool": "go", "version": "1.22.4", "detail": "mise install failed"}

    def runner(commands, toolchains=()):
        return [{"returncode": 0, "stdout": "x", "stderr": "", "root": "/p", "gaps": [gap] if n == 0 else []}
                for n, _ in enumerate(commands)]

    read = []
    built = model("built", lambda context: [{"tool": "go", "argv": ["go"], "cwd": ".", "env": {}}] * 2,
                  lambda context, commands, results: read.append([r["stdout"] for r in results]) or {"facts": {}})
    _, _, record = build(tmp_path, "mixed", sources=(built,), runner=runner)
    assert read == [["x", "x"]]
    assert [g for g in record["gaps"] if g["kind"] == "toolchain_unavailable"] == [{**gap, "source": "built@1"}]


def test_a_model_command_the_memory_limit_of_its_run_killed_is_a_gap_that_names_the_limit(tmp_path):
    """The runner puts the memory of its run on each answer (`container_runner`). A command the kernel killed there exits
    with 137, or gives no status where the kill ended the run's shell first: a gap of the source names the limit, beside
    what the source read. A 137 under the source's own `timeout` is the source's to read, a failure with its words. A
    runner that does not say the limit has a gap with no number: none is the run's."""
    commands = [{"tool": "gradle", "argv": argv, "cwd": cwd, "env": {}} for argv, cwd in (
        (["sh", "-c", "gradle projects"], "app"), (["gradle", "tasks"], "lib"), (["timeout", "9", "gradle"], "web"),
        (["gradle", "help"], "."), (["gradle", "tasks"], "tools"))]
    answers = [{"returncode": code, "stdout": "", "stderr": "", "root": "/p", "memory": 3 * 2**30}
               for code in (137, None, 137, 1)] + [{"returncode": 137, "stdout": "", "stderr": "", "root": "/p"}]
    built = model("built", lambda context: commands, lambda context, commands, results: {"facts": {}})
    _, _, record = build(tmp_path, "mixed", sources=(built,), runner=lambda commands: answers)
    remedy = "Free memory on this machine, then analyze again: a run takes the memory that is free over its tool's least."
    assert [g for g in record["gaps"] if g["source"] == "built@1"] == [
        {"kind": "model_failed", "path": "app", "cause": "killed at the memory limit of its run (3 GB)",
         "detail": "gradle exited with 137: killed at the memory limit of its run (3 GB)", "remedy": remedy,
         "source": "built@1"},
        {"kind": "model_failed", "path": "lib", "cause": "killed at the memory limit of its run (3 GB)",
         "detail": "gradle gave no exit status: killed at the memory limit of its run (3 GB)", "remedy": remedy,
         "source": "built@1"},
        {"kind": "model_failed", "path": "tools", "cause": "killed at the memory limit of its run",
         "detail": "gradle exited with 137: killed at the memory limit of its run", "remedy": remedy,
         "source": "built@1"}]


def test_only_the_command_whose_kill_ended_the_run_s_shell_is_killed_and_at_the_cap_freeing_memory_does_not_help(
        tmp_path):
    """The kill of `lib` ended the run's shell: `docs` and `web` never started and give no status either, and have no
    gap of their own. The run had the most memory a pre-map run gets (`container.MEMORY`): memory freed on the machine
    gives the tool no more."""
    from daodan.core import container
    commands = [{"tool": "gradle", "argv": ["gradle", "tasks"], "cwd": cwd, "env": {}}
                for cwd in (".", "lib", "docs", "web")]
    answers = [{"returncode": code, "stdout": "", "stderr": "", "root": "/p", "memory": container.MEMORY}
               for code in (0, None, None, None)]
    built = model("built", lambda context: commands, lambda context, commands, results: {"facts": {}})
    _, _, record = build(tmp_path, "mixed", sources=(built,), runner=lambda commands: answers)
    assert [g for g in record["gaps"] if g["source"] == "built@1"] == [
        {"kind": "model_failed", "path": "lib", "cause": "killed at the memory limit of its run (16 GB)",
         "detail": "gradle gave no exit status: killed at the memory limit of its run (16 GB)",
         "remedy": "Nothing on this machine helps: the tool needs more than the 16 GB a pre-map run gets at most.",
         "source": "built@1"}]


# ------------------------------------------------------------------ analyzers

def test_files_no_reader_reads_are_a_no_analyzer_gap_from_linguists_catalogue(tmp_path):
    """A Ruby file and a PHP file are counted by name and type from the catalogue alone; Markdown and JSON are not
    programming languages."""
    extra = {"lib/a.rb": "puts 1\n", "lib/b.rb": "puts 2\n", "web/index.php": "<?php\n", "NOTES.md": "# n\n",
             "data.json": "{}\n"}
    _, _, record = build(tmp_path, "mixed", extra=extra)
    assert "languages" not in record
    found = {gap["language"]: gap for gap in gaps(record, "no_analyzer")}
    assert found["Ruby"]["files"] == 2 and found["Ruby"]["source"] == premap.RULE
    assert found["Hack / PHP"]["files"] == 1  # `.php` is listed by two languages: Linguist's order, no guess
    assert set(found) == {"Ruby", "Hack / PHP"}  # `.md` is Markdown or GCC Machine Description: two types, no gap


def test_the_unit_kinds_able_to_index_a_language_are_the_ones_its_analyzer_declares(tmp_path):
    """The pre-map keeps no table of its own: a language is indexed by the unit kinds its analyzer declares, so a
    Java file whose only unit is of a kind no analyzer takes (sbt) is code outside the units; a language without
    an analyzer is no row (its gap is `no_analyzer`), nor is one whose analyzer takes no unit."""
    from daodan.core import indexers
    from daodan.core.premap import suffix_table
    table = premap.indexed_by()
    for analyzer in indexers.analyzers():
        for language in analyzer.LANGUAGES:
            name = suffix_table.NAMES.get(language, language)
            assert table.get(name, frozenset()) == frozenset(analyzer.UNIT_KINDS), name
    assert "SQL" not in table and table["Vue"] == table["Svelte"] == frozenset({"npm-package", "nx-project"})
    def loaded(commands):
        return [{"returncode": 0, "root": "/work", "stderr": "",
                 "stdout": "[info] Project(id legacy, base: /work/legacy, dependencies: List())\n"}]

    _, _, record = build(tmp_path, "mixed", sources=(premap.sbt,), runner=loaded,
                         extra={"legacy/build.sbt": 'name := "legacy"\n',
                                "legacy/src/main/java/A.java": "class A {}\n"})
    assert "legacy" in by_root(record, "sbt-project")
    [gap] = [g for g in gaps(record, "code_outside_units") if g["language"] == "Java"]
    assert gap["path"] == "legacy/src/main/java" and "sbt-project" not in gap["detail"]


def test_python_code_outside_every_project_makes_the_checkout_one_run():
    """Tests and scripts beside a Python project are code too: when the pre-map finds Python files no unit
    holds, the checkout is the run, and each project inside keeps its folder as the root of its own imports."""
    record = {"units": [{"kind": "python-project", "root": "pkg", "name": "pkg", "manifest": "pkg/pyproject.toml",
                         "sources": [], "source_roots": ["pkg/src"]}], "workspace": [],
              "gaps": [{"kind": "code_outside_units", "language": "Python", "path": "tests", "files": 3}]}
    assert premap.python_runs(record) == [{"root": "", "name": None, "manifests": ["pkg/pyproject.toml"],
                                           "source_roots": ["pkg/src"], "unit_roots": ["pkg"]}]
    record["gaps"] = [{"kind": "code_outside_units", "language": "Go", "path": "tools", "files": 1}]
    assert [run["root"] for run in premap.python_runs(record)] == ["pkg"]


def test_a_gradle_project_that_applies_spring_boot_or_application_starts_by_the_plugin_s_task_from_its_folder():
    """The init script's `applies` (`pluginManager.hasPlugin` of the ids `gradle.STARTS` names): the first one applied
    gives the task, run by the project's path in its own build (an included build's too) from the project's folder; a
    configure that failed states none. Written from the records the script prints, as the platform tests write them:
    `tests/fixtures/premap/versions/gradle/record.py` records them on Modal."""
    from daodan.core.premap import gradle
    assert all(f"'{plugin}'" in gradle.INIT for plugin, _ in gradle.STARTS)

    def project(path, folder, applies, build=None):
        return {"kind": "project", "build": build, "path": path, "buildFile": f"/w{folder}/build.gradle.kts", "uses": [],
                "facts": {}, "applies": applies}
    shop = {"kind": "build", "root": "/w", "name": "shop", "nested": False, "gradle": "9.9.1", "projects": [
        {"path": path, "dir": f"/w{folder}", "buildFile": f"/w{folder}/build.gradle.kts", "buildFileExists": True}
        for path, folder in ((":", ""), (":api", "/api"), (":cli", "/cli"), (":lib", "/lib"))]}
    tools = {"kind": "build", "root": "/w/tools", "name": "tools", "nested": True, "gradle": "9.9.1", "projects": [
        {"path": ":", "dir": "/w/tools", "buildFile": "/w/tools/build.gradle.kts", "buildFileExists": True}]}
    records = [shop, tools, project(":", "", []), project(":api", "/api", ["org.springframework.boot", "application"]),
               project(":cli", "/cli", ["application"]), project(":lib", "/lib", []),
               project(":", "/tools", ["application"], "tools")]
    stdout = "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in records)
    read = gradle.read(None, [{"cwd": "."}], [{"root": "/w", "returncode": 0, "stdout": stdout, "stderr": ""}])
    start = {"mode": "start", "runner": "gradle", "port": None, "needs_build": False}
    assert read["facts"]["starts"] == [
        {**start, "root": "api", "argv": ["gradle", ":api:bootRun"],
         "declared_in": "api/build.gradle.kts#plugins.org.springframework.boot"},
        {**start, "root": "cli", "argv": ["gradle", ":cli:run"], "declared_in": "cli/build.gradle.kts#plugins.application"},
        {**start, "root": "tools", "argv": ["gradle", ":run"], "declared_in": "tools/build.gradle.kts#plugins.application"}]
    failed = gradle.read(None, [{"cwd": "."}], [{"root": "/w", "returncode": 1, "stdout": stdout, "stderr": "x"}])
    assert "starts" not in failed["facts"]


def test_a_gradle_project_that_starts_a_window_is_on_the_desktop_surface():
    """Compose's plugin gives `run` to a project with a desktop application, whose window the plugin's own model states;
    `application` beside JavaFX's plugin or Compose's is inferred (`reaches`), because `run` is then `application`'s;
    JavaFX's plugin alone, in a library, starts nothing."""
    from daodan.core.premap import gradle

    folders = {":desk": ["org.jetbrains.compose"], ":fx": ["application", gradle.JAVAFX], ":ui": [gradle.JAVAFX],
               ":mix": ["application", gradle.COMPOSE]}
    tree = {"kind": "build", "root": "/w", "name": "shop", "nested": False, "gradle": "9.9.1", "projects": [
        {"path": path, "dir": f"/w/{path[1:]}", "buildFile": f"/w/{path[1:]}/build.gradle", "buildFileExists": True}
        for path in folders]}
    projects = [{"kind": "project", "build": None, "path": path, "buildFile": f"/w/{path[1:]}/build.gradle", "uses": [],
                 "facts": {}, "applies": applies} for path, applies in folders.items()]
    stdout = "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in [tree, *projects])
    read = gradle.read(None, [{"cwd": "."}], [{"root": "/w", "returncode": 0, "stdout": stdout, "stderr": ""}])
    start = {"mode": "start", "runner": "gradle", "port": None, "needs_build": False, "surface": "desktop"}
    assert read["facts"]["starts"] == [
        {**start, "root": "desk", "argv": ["gradle", ":desk:run"],
         "declared_in": "desk/build.gradle#plugins.org.jetbrains.compose"},
        {**start, "root": "fx", "argv": ["gradle", ":fx:run"], "declared_in": "fx/build.gradle#plugins.application",
         "reaches": {"chain": ["fx/build.gradle"], "tech": "javafx", "import": gradle.JAVAFX}},
        {**start, "root": "mix", "argv": ["gradle", ":mix:run"], "declared_in": "mix/build.gradle#plugins.application",
         "reaches": {"chain": ["mix/build.gradle"], "tech": "compose-multiplatform", "import": gradle.COMPOSE}}]


# The sources with model commands that no build tool of the registry names, each with why.
# A build tool with its entry whose source still runs on every project: step 4 has two owners for it.
UNGATED = "it looks for its own manifests whatever step 3 found (04-find-modules.md, «Contract departures»)"
STACK_INDEPENDENT_MODELS = {
    "renovate": "the declared files of every manager, not one build tool's model",
    "compose": "the services Compose declares, not a build",
    "profiles": "deployment and runtime profiles (Skaffold, Kustomize, Helm), not a build tool",
    "buildkit": "the stages of a Dockerfile, the images: the stack's services",
    "cmake": UNGATED,
    "meson": UNGATED,
    "bazel": UNGATED,
    "make": "a Makefile.in beside configure selects it too, which no rule of Stack Analyzer reads",
    "autotools-model": UNGATED,
    "just": UNGATED,
    "mise": "its configurations in the mise, .mise and .config folders select it too, which the mise rule leaves out",
    "task": UNGATED,
    "ant": UNGATED,
    "zig": "build.zig selects the compiler even when the stack has no Zig evidence",
    "clojure": "deps.edn selects the CLI before the checkout supplies any Clojure source evidence",
    "nx": "nx.json selects the workspace CLI even when the stack has no Nx evidence",
    "lerna": "lerna.json selects the workspace CLI even when the stack has no Lerna evidence",
    "turbo": "turbo.json/turbo.jsonc selects the workspace CLI even when the stack has no Turborepo evidence",
    "sbt": UNGATED,
    "dotnet": UNGATED,
    "angular-workspace": "the workspace of a framework (Angular, a `framework` of the registry), read where angular.json is",
}


def test_premap_model_sources_have_a_stack_route_or_run_independently():
    from daodan.core import service_registry
    tools = {e["id"] for e in service_registry.load()["entries"] if service_registry.entry_category(e) == "tool"}
    named = {name for names in premap.BUILD_TOOLS.values() for name in names}
    assert set(premap.BUILD_TOOLS) <= tools
    assert named <= {source.NAME for source in premap.SOURCES}
    modelled = {source.NAME for source in premap.SOURCES if hasattr(source, "commands")}
    assert modelled - named == set(STACK_INDEPENDENT_MODELS)


def test_a_source_build_tools_names_runs_only_for_a_tool_the_stack_found():
    """`find_modules` follows the stack: a source of `build-tools.json` runs for a tool the stack found, one it does not
    name runs on every project, and without the stack's tools (None) every source runs."""
    named = {name for names in premap.BUILD_TOOLS.values() for name in names}
    kept = {source.NAME for source in premap._chosen(None, ["cargo"])}
    assert "cargo" in kept and not (named - {"cargo"}) & kept
    assert {source.NAME for source in premap.SOURCES} - named <= kept  # renovate, compose, noir, cmake...
    assert premap._chosen(None, None) == premap.SOURCES
    assert {source.NAME for source in premap._chosen(None, ["nodejs"])} & named == {"npm", "npm-files", "npm-tests",
                                                                                   "npm-start", "npm-installed"}


def test_the_pre_map_follows_the_build_tools_of_the_stack_record_of_its_inventory(tmp_path):
    """A stack record of this inventory chooses the sources, and the pre-map is stale once it names other tools; a
    record of another inventory chooses nothing."""
    from daodan.core import stack_recognition
    from daodan.core.snapshot_store import inventory_digest
    _, manifest, everything = build(tmp_path, "npm_workspace")
    assert "npm-files" in {s["source"].partition("@")[0] for s in everything["sources"]}
    with open_snapshot(manifest) as store:
        digest = inventory_digest(store)

    def stack(tools, inventory=digest):
        stack_recognition._publish(manifest, {
            "schema": stack_recognition.SCHEMA, "inventory_digest": inventory, "tools": tools})

    stack(["golang"])
    assert premap.state(manifest)["state"] == "stale"
    record = FindModules.ensure_premap(manifest)
    stated = {s["source"].partition("@")[0] for s in record["sources"]}
    assert not {"npm", "npm-files", "npm-tests", "npm-start", "npm-installed"} & stated and {"go", "renovate"} <= stated
    assert premap.state(manifest)["state"] == "fresh"
    stack(["golang"], inventory="another")
    assert premap.state(manifest)["state"] == "stale"  # every source again


def test_an_inventoried_pyproject_declares_its_cli_when_the_stack_only_finds_setuptools(tmp_path, real_stack):
    from daodan.core import file_inventory, stack_recognition
    project = tmp_path / "proj"
    project.mkdir()
    (project / "pyproject.toml").write_text(
        '[build-system]\nrequires = ["setuptools"]\nbuild-backend = "setuptools.build_meta"\n'
        '[project]\nname = "sample"\nversion = "1"\n[project.scripts]\nsample = "sample.cli:main"\n',
        encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    file_inventory.write(project, manifest)
    assert stack_recognition.ensure(manifest)["tools"] == ["setuptools"]

    [start] = FindModules.ensure_premap(manifest)["starts"]
    assert start["argv"] == ["sample"]
    assert start["declared_in"] == "pyproject.toml#project.scripts.sample"
    assert start["sources"] == [premap.label(premap.python_build)]


def test_a_bom_and_a_pom_parent_are_dependencies_with_their_role(tmp_path):
    """Renovate's maven depTypes: `import` is a BOM of `dependencyManagement`, `parent` and `parent-root` the POM parent;
    both stay dependencies, with `role`; a dependency to compile with has none."""
    files = {"pom.xml": "<project/>\n"}
    facts = _renovate(tmp_path, files, {"maven": [{"packageFile": "pom.xml", "deps": [
        {"depName": "org.springframework.boot:spring-boot-starter-parent", "currentValue": "3.4.0", "depType": "parent"},
        {"depName": "org.acme:root", "currentValue": "1", "depType": "parent-root"},
        {"depName": "org.springframework.cloud:spring-cloud-dependencies", "currentValue": "2025.1.0", "depType": "import",
         "sharedVariableName": "spring-cloud.version"},
        {"depName": "junit:junit", "currentValue": "4.13.2", "depType": "test"}]}]})
    assert [(p["name"], p.get("role")) for p in facts["packages"]] == [
        ("org.springframework.boot:spring-boot-starter-parent", "parent"), ("org.acme:root", "parent"),
        ("org.springframework.cloud:spring-cloud-dependencies", "bom"), ("junit:junit", None)]


def test_a_composer_platform_requirement_is_no_package(tmp_path):
    """`php`, `ext-*` and `lib-*` are what the PHP running the project has (Composer's platform packages): no package a
    unit downloads. A vendor's package whose name starts the same way stays."""
    files = {"composer.json": '{"require": {"php": "^8.2", "ext-json": "*", "lib-icu": "*", "monolog/monolog": "^3"}}\n'}
    facts = _renovate(tmp_path, files, {"composer": [{"packageFile": "composer.json", "deps": [
        {"depName": "php", "currentValue": "^8.2", "depType": "require", "datasource": "github-tags"},
        {"depName": "ext-json", "currentValue": "*", "depType": "require", "skipReason": "unsupported"},
        {"depName": "lib-icu", "currentValue": "*", "depType": "require"},
        {"depName": "phpunit/phpunit", "currentValue": "^11", "depType": "require-dev"},
        {"depName": "php-http/client", "currentValue": "^1", "depType": "require"}]}]})
    assert [p["name"] for p in facts["packages"]] == ["phpunit/phpunit", "php-http/client"]


def test_what_the_inventory_could_not_read_is_a_gap_of_the_premap(tmp_path, monkeypatch):
    from daodan.core import file_inventory
    project = tmp_path / "proj"
    project.mkdir()
    (project / "app.py").write_text("x = 1\n", encoding="utf-8")
    (project / "big.py").write_text("y = 1\n" + "# padding\n" * 50, encoding="utf-8")
    monkeypatch.setattr(file_inventory, "MAX_FILE_BYTES", 200)
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    [gap] = gaps(premap.write(manifest, sources=[]), "file_too_large")
    assert (gap["path"], gap["source"], gap["limit_bytes"]) == ("big.py", premap.LISTED, 200)
