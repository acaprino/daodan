"""The reference checker accepts a map whose citations hold and names each one that does not."""
from __future__ import annotations

import copy
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reference  # noqa: E402
from daodan.core import system_map  # noqa: E402

GOOD = {
    "case": "shop", "nodes": [
        {"name": "Negozio", "type": "altro", "members": ["api"], "what": "Tutto il sistema.",
         "proof": [{"at": "api/app.py:1", "has": "def orders"}]},
        {"name": "API ordini", "type": "servizio o API", "inside": "Negozio", "members": ["api/app.py::orders"],
         "what": "Riceve gli ordini.", "routes": ["POST /orders"], "proof": [{"at": "api/app.py:1", "has": "def orders"}]},
        {"name": "Archivio ordini", "type": "filesystem", "position": "external", "evidence": ["api/app.py:2"],
         "what": "Il file degli ordini.", "proof": [{"at": "api/app.py:2", "has": "orders.json"}]},
    ],
    "flows": [{"name": "Nuovo ordine", "area": "funzioni principali", "types": ["funzionale"],
               "nodes": ["API ordini", "Archivio ordini"],
               "arrows": [{"from": "API ordini", "to": "Archivio ordini", "data": "l'ordine", "kind": "scrive",
                           "cite": "api/app.py:2", "has": "open("}],
               "entries": [{"node": "API ordini", "kind": "rotta", "what": "POST /orders"}],
               "effects": [{"node": "Archivio ordini", "what": "l'ordine salvato"}]}],
    "areas": [{"name": area, "present": area == "funzioni principali"} for area in system_map.AREAS],
    "packages": [{"path": "api", "manifest": "api/pyproject.toml", "kind": "python-package"}], "gaps": [],
}


def project(tmp_path: Path) -> Path:
    (tmp_path / "api").mkdir()
    (tmp_path / "api" / "app.py").write_text('def orders():\n    open("orders.json", "a")\n', encoding="utf-8")
    (tmp_path / "api" / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    (tmp_path / "secrets.json").write_text("{}", encoding="utf-8")
    return tmp_path


def problems(tmp_path: Path, change) -> list[str]:
    value = copy.deepcopy(GOOD)
    change(value)
    return reference.check(value, project(tmp_path))["problems"]


def test_a_map_whose_citations_hold_has_no_problem(tmp_path):
    report = reference.check(GOOD, project(tmp_path))
    assert report["problems"] == []
    assert report["by_depth"] == {0: 2, 1: 1}


def test_each_wrong_citation_is_named(tmp_path):
    cases = {
        "outside the file": lambda v: v["nodes"][1]["proof"].__setitem__(0, {"at": "api/app.py:9", "has": "def orders"}),
        "is not within": lambda v: v["flows"][0]["arrows"][0].__setitem__("has", "requests.post"),
        "is not in the project": lambda v: v["nodes"][1]["members"].append("api/gone.py"),
        "does not name": lambda v: v["nodes"][1]["members"].append("api/app.py::refunds"),
        "file of secrets": lambda v: v["nodes"][2]["proof"].__setitem__(0, {"at": "secrets.json:1", "has": "{"}),
        "is not a node": lambda v: v["nodes"][1].__setitem__("inside", "Magazzino"),
        "only an internal node has members": lambda v: v["nodes"][2].__setitem__("members", ["api"]),
        "not declared present": lambda v: v["flows"][0].__setitem__("area", "comunicazioni"),
        "an end is not a node of the flow": lambda v: v["flows"][0]["arrows"][0].__setitem__("to", "Negozio"),
    }
    for expected, change in cases.items():
        folder = tmp_path / expected.replace(" ", "-")
        folder.mkdir()
        found = problems(folder, change)
        assert any(expected in problem for problem in found), (expected, found)


PAYMENTS = {"name": "Pagamenti", "type": "gateway", "position": "external", "evidence": ["api/app.py:1"],
            "what": "Incassa gli ordini.", "proof": [{"at": "api/app.py:1", "has": "def orders"}],
            "family": "provider", "role": "processore dei pagamenti", "mode": "chiamate API e avvisi di ritorno"}


def test_an_external_service_says_its_family_role_and_mode(tmp_path):
    value = copy.deepcopy(GOOD)
    value["nodes"].append(copy.deepcopy(PAYMENTS))
    assert reference.check(value, project(tmp_path))["problems"] == []
    cases = {
        "missing family": lambda v: v["nodes"][3].pop("family"),
        "unknown family": lambda v: v["nodes"][3].__setitem__("family", "fornitore"),
        "empty role": lambda v: v["nodes"][3].__setitem__("role", ""),
        "missing mode": lambda v: v["nodes"][3].pop("mode"),
        "fields on an internal node": lambda v: v["nodes"][1].__setitem__("role", "le rotte"),
        "fields on a filesystem": lambda v: v["nodes"][2].__setitem__("family", "provider"),
    }
    for label, change in cases.items():
        folder = tmp_path / label.replace(" ", "-")
        folder.mkdir()
        found = problems(folder, lambda v: (v["nodes"].append(copy.deepcopy(PAYMENTS)), change(v)))
        assert len(found) == 1 and "family, role and mode" in found[0], (label, found)


def test_registry_names_an_entry_of_the_registry_on_an_external_node(tmp_path):
    value = copy.deepcopy(GOOD)
    value["nodes"].append({**value["nodes"][2], "name": "Stripe · pagamenti", "registry": "stripe"})
    value["nodes"].append({**value["nodes"][2], "name": "Futuro", "registry": "not-yet-in-the-registry"})
    report = reference.check(value, project(tmp_path))
    assert report["problems"] == []
    assert report["notes"] == ["node Futuro: registry not-yet-in-the-registry is not in the registry yet"]
    (tmp_path / "internal").mkdir()
    found = problems(tmp_path / "internal", lambda v: v["nodes"][1].__setitem__("registry", "stripe"))
    assert found == ["node API ordini: only an external node has a registry id"]


def test_a_flow_named_by_an_empty_word_and_a_service_not_by_its_registry_name_are_problems(tmp_path):
    found = problems(tmp_path, lambda v: (v["flows"][0].__setitem__("name", "Gestione degli ordini"),
                                          v["nodes"].append({**copy.deepcopy(PAYMENTS), "registry": "stripe"})))
    assert found == [f"flow Gestione degli ordini: {system_map.flow_name_problem('Gestione degli ordini')}",
                     f"node Pagamenti: {system_map.registry_name_problem('Pagamenti', 'stripe')}"]


def test_a_reference_bound_to_a_commit_is_checked_on_that_commit(tmp_path):
    (tmp_path / "shop").mkdir()
    root = project(tmp_path / "shop")
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "x"], check=True)
    commit = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    (root / "api" / "app.py").write_text("\n" * 9 + 'def orders():\n    open("orders.json", "a")\n', encoding="utf-8")
    assert reference.check(GOOD, root)["problems"] != []                      # the project went on
    assert reference.check({**GOOD, "commit": commit}, root)["problems"] == []  # the reference stays on its commit
    spanning = reference.Committed(tmp_path, {"shop": commit})                # a case over repositories, each in its folder
    assert (spanning.kind("shop/api"), spanning.kind("shop/api/app.py"), spanning.kind("shop/gone.py")) == ("dir", "file", None)
    assert spanning.text("shop/api/app.py")[0] == "def orders():"


def test_pinning_moves_a_citation_to_where_its_text_went_and_names_the_one_that_is_gone(tmp_path):
    root = project(tmp_path)
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / "api" / "app.py").write_text("\n" * 9 + 'def orders():\n    open("orders.json", "a")\n', encoding="utf-8")
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "x"], check=True)
    commit = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    value = copy.deepcopy(GOOD)
    value["nodes"][1]["proof"].append({"at": "api/app.py:1", "has": "def refunds"})
    report = reference.pin(value, root, commit)
    assert value["commit"] == commit and report["moved"] == 4
    assert value["nodes"][1]["proof"][0] == {"at": "api/app.py:10", "has": "def orders"}
    assert value["flows"][0]["arrows"][0]["cite"] == "api/app.py:11"
    assert report["problems"] == ["node API ordini: «def refunds» is not within 3 lines of api/app.py:1"]


def test_parse_place_shared_with_real_references_and_pin_handles_spaces(tmp_path):
    import real_references

    assert reference.parse_place is real_references.parse_place
    root = project(tmp_path)
    spaced = root / "View Controllers"
    spaced.mkdir()
    (spaced / "Main View.py").write_text("\n" * 4 + "def render_main():\n    pass\n", encoding="utf-8")
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "x"], check=True)
    commit = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    value = copy.deepcopy(GOOD)
    value["nodes"][1]["proof"].append({"at": "View Controllers/Main View.py:1", "has": "def render_main"})
    report = reference.pin(value, root, commit)
    assert report["problems"] == [] and report["moved"] == 1
    assert value["nodes"][1]["proof"][-1] == {"at": "View Controllers/Main View.py:5", "has": "def render_main"}


def test_reference_git_calls_run_no_fsmonitor_or_hook_on_host(tmp_path):
    import os
    import pytest

    if os.name == "nt":
        pytest.skip("POSIX shell trap")
    marks = tmp_path / "marks"
    marks.mkdir()
    proj_dir = tmp_path / "proj"
    proj_dir.mkdir()
    root = project(proj_dir)
    trap_mon = root / "fsmonitor.sh"
    trap_mon.write_text(f"#!/bin/sh\ntouch '{marks}/fsmonitor'\n", encoding="utf-8")
    trap_mon.chmod(0o755)
    hooks_dir = root / "hooks"
    hooks_dir.mkdir()
    trap_hook = hooks_dir / "post-index-change"
    trap_hook.write_text(f"#!/bin/sh\ntouch '{marks}/hook'\n", encoding="utf-8")
    trap_hook.chmod(0o755)
    extra = root / "extra.gitconfig"
    extra.write_text(f"[core]\n\tfsmonitor = {trap_mon}\n\thooksPath = {hooks_dir}\n", encoding="utf-8")
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run([*git, "add", "api", "secrets.json"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)
    subprocess.run([*git, "config", "include.path", str(extra)], check=True)
    commit = reference._head(root)
    assert reference.check({**GOOD, "commit": commit}, root)["problems"] == []
    assert reference.pin(copy.deepcopy(GOOD), root, commit)["problems"] == []
    assert list(marks.iterdir()) == []


def test_cited_and_member_reject_invalid_symbols_lines_dir_symbols_and_secret_zero_line(tmp_path):
    proj = reference.Project(project(tmp_path))
    assert any("not a valid citation" in e for e in proj.cited("api/app.py::Assente", None, "t"))
    assert any("not a valid citation" in e for e in proj.cited("api::Assente", None, "t"))
    assert any("not a valid citation" in e for e in proj.cited("https://example.invalid:8080", None, "t"))
    # secrets.json:0 must report 'file of secrets' without reading the secret file on disk.
    assert any("file of secrets" in e for e in proj.cited("secrets.json:0", "{", "t"))
    assert "secrets.json" not in proj.lines
    # member() must reject dir::Symbol without crashing (IsADirectoryError) and reject path:line.
    assert any("not in the project" in e for e in proj.member("api::orders", "t"))
    assert any("not in the project" in e for e in proj.member("api/app.py:9999", "t"))
    assert proj.member("api/app.py::orders", "t") == []
    assert proj.member("api", "t") == []


def _branching(value: dict) -> dict:
    """The order handler asks the check, then saves the order when it passes and holds it otherwise."""
    flow = value["flows"][0]
    write = flow["arrows"][0]
    at = {"cite": "api/app.py:2", "has": "open("}
    flow["arrows"] = [{**write, "id": "check", "next": [{"to": "paid", "when": "the check passes", **at},
                                                        {"to": "held", "else": True, **at}]},
                      {**write, "id": "paid", "data": "paid", "next": []}, {**write, "id": "held", "data": "held"}]
    return flow


def test_a_declared_succession_whose_citations_hold_has_no_problem(tmp_path):
    assert problems(tmp_path, _branching) == []


def test_each_wrong_succession_is_named(tmp_path):
    root = project(tmp_path)

    def step(value, **more):
        _branching(value)["arrows"][0]["next"][0].update(more)

    def drop(value, key):
        del _branching(value)["arrows"][0]["next"][0][key]

    def same(value):
        flow = _branching(value)
        flow["arrows"].append({**flow["arrows"][2], "id": "copy", "kind": "stessa informazione"})
        flow["arrows"][0]["next"][0]["to"] = "copy"

    cases = {
        "names no step": lambda v: step(v, to="refund"),
        "'copy' names no step": same,
        "id 'paid' is used twice": lambda v: _branching(v)["arrows"][2].__setitem__("id", "paid"),
        "no cite": lambda v: drop(v, "cite"),
        "no has": lambda v: drop(v, "has"),
        "is not within": lambda v: step(v, has="requests.post"),
        "has a when and an else": lambda v: step(v, **{"else": True}),
        "a when is a text or null": lambda v: step(v, when=" "),
        "names no gap of the map": lambda v: step(v, when=None),
        "a gap goes with an unknown when": lambda v: step(v, gap="x"),
        "more than one else": lambda v: _branching(v)["arrows"][0]["next"].append(
            {"to": "paid", "else": True, "cite": "api/app.py:2", "has": "open("}),
        "an else with no when": lambda v: _branching(v)["arrows"][0]["next"].pop(0),
        "unknown fields ['if']": lambda v: step(v, **{"if": "x"}),
        "next is a list": lambda v: _branching(v)["arrows"][1].__setitem__("next", {"to": "held"}),
    }
    for expected, change in cases.items():
        value = copy.deepcopy(GOOD)
        change(value)
        found = reference.check(value, root)["problems"]
        assert any(expected in problem for problem in found), (expected, found)


def test_an_unknown_condition_names_its_gap(tmp_path):
    def unknown(value):
        _branching(value)["arrows"][0]["next"][0].update(when=None, gap="who decides")
        del value["flows"][0]["arrows"][0]["next"][1]
        value["gaps"] = [{"what": "who decides", "why": "a plugin outside the repository"}]
    assert problems(tmp_path, unknown) == []


def test_pinning_moves_the_citation_of_a_succession(tmp_path):
    root = project(tmp_path)
    value = copy.deepcopy(GOOD)
    _branching(value)
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(root)]
    (root / "api" / "app.py").write_text("\n" * 9 + 'def orders():\n    open("orders.json", "a")\n', encoding="utf-8")
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run([*git, "commit", "-qm", "x"], check=True)
    commit = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    reference.pin(value, root, commit)
    assert [item["cite"] for item in value["flows"][0]["arrows"][0]["next"]] == ["api/app.py:11"] * 2
