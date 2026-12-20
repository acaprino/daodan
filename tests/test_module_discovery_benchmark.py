"""The scoring of `benchmarks/module-discovery`: how a run of Step 4 is matched to the reference corpus (units by
folder and ecosystem family, files by the most specific folder, build edges by their two ends), how deviations are
named, and that a run's signature does not depend on the checkout's folder. No project and no container: the inputs
are small graphs written here and the corpus's own `graph.json` files."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmarks" / "module-discovery"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"module_discovery_{name}", BENCH / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


compare = _load("compare")
discovery = _load("discovery")
SCOPE = {"npm", "python", "maven", "gradle"}


def _module(name, root, tool, manifest):
    return {"name": name, "root": root, "tool": tool, "manifest": manifest}


GRAPH = {"modules": [_module("shop", ".", "pnpm", "package.json"),
                     _module("@shop/web", "apps/web", "pnpm", "apps/web/package.json"),
                     _module("@shop/ui", "packages/ui", "pnpm", "packages/ui/package.json"),
                     _module("api", "services/api", "uv", "services/api/pyproject.toml"),
                     _module("chart", "deploy/chart", "helm", "deploy/chart/Chart.yaml")],
         "module_edges": [
             {"from": "shop", "to": "@shop/web", "kind": "workspace-member", "at": "pnpm-workspace.yaml:2"},
             {"from": "shop", "to": "@shop/ui", "kind": "workspace-member", "at": "pnpm-workspace.yaml:3"},
             {"from": "@shop/web", "to": "@shop/ui", "kind": "dependency", "at": "apps/web/package.json:9"},
             {"from": "@shop/web", "to": "api", "kind": "http", "at": "apps/web/src/client.ts:4"},
             {"from": "api", "to": "@shop/ui", "kind": "dependency", "at": "services/api/app.py:3",
              "via": "imports"},
             {"from": "@shop/ui", "to": "api", "kind": "dev-dependency", "declared_in": ["packages/ui/package.json:12"]}]}


def _found(ident, root, ecosystems, manifests, files, provenance="build", name=None, named=True):
    return {"id": ident, "name": name or ident, "named": named, "root": root, "provenance": provenance,
            "kind": "npm-package", "ecosystems": ecosystems, "manifests": manifests, "files": files}


def _result(modules, edges=()):
    return {"state": "ran", "modules": modules, "edges": [list(edge) for edge in edges],
            "premap": {"sources": {}, "units": [], "gaps": []}, "module_gaps": []}


PERFECT = _result([
    _found("shop", ".", ["pnpm"], ["package.json"], ["package.json", "README.md"]),
    _found("shop-web", "apps/web", ["npm"], ["apps/web/package.json"], ["apps/web/package.json", "apps/web/a.ts"],
           name="@shop/web"),
    _found("shop-ui", "packages/ui", ["npm"], ["packages/ui/package.json"], ["packages/ui/b.ts"], name="@shop/ui"),
    _found("api", "services/api", ["python"], ["services/api/pyproject.toml"], ["services/api/app.py"])],
    [("contains", "shop", "shop-web"), ("contains", "shop", "shop-ui"), ("declares", "shop-web", "shop-ui"),
     ("declares", "shop-ui", "api")])


def test_the_reference_asks_only_build_edges_cited_in_a_build_file():
    units, edges, from_code = compare.reference(GRAPH)
    assert {unit.key for unit in units} == {"shop", "@shop/web", "@shop/ui", "api", "chart"}
    assert edges == {("shop", "@shop/web", "member"), ("shop", "@shop/ui", "member"),
                     ("@shop/web", "@shop/ui", "depends"), ("@shop/ui", "api", "depends")}
    assert from_code == 1  # the dependency taken from an import; the http call is no build kind at all


def test_a_terraform_module_call_in_any_tf_file_is_a_build_edge():
    graph = {"modules": [_module("prod", "infra/prod", "terraform", "infra/prod/main.tf"),
                         _module("network", "infra/modules/network", "terraform", "infra/modules/network/main.tf")],
             "module_edges": [{"from": "prod", "to": "network", "kind": "dependency", "at": "infra/prod/network.tf:3"}]}
    assert compare.reference(graph)[1:] == ({("prod", "network", "depends")}, 0)


def test_a_run_that_states_the_reference_scores_everything_found_but_the_unit_outside_the_scope():
    scored = compare.score(GRAPH, PERFECT, SCOPE)
    assert scored["units"] | {"virtual": []} == {
        "expected": 5, "detected": 4, "correct": 4, "missing": 1, "extra": 0, "duplicate": 0, "precision": 1.0,
        "recall": 0.8, "expected_in_scope": 4, "recall_in_scope": 1.0, "virtual": []}
    assert scored["deviations"]["missing"] == [{"unit": "chart", "root": "deploy/chart", "family": "helm",
                                                "manifest": "deploy/chart/Chart.yaml", "in_scope": False,
                                                "gaps": []}]
    assert scored["files"]["accuracy"] == 1.0
    assert (scored["edges"]["precision"], scored["edges"]["recall"]) == (1.0, 1.0)


def test_a_unit_of_another_family_in_the_same_folder_is_no_match_and_a_second_one_is_a_duplicate():
    modules = [dict(one) for one in PERFECT["modules"]]
    modules[3] = _found("api", "services/api", ["npm"], ["services/api/package.json"], ["services/api/app.py"])
    modules.append(_found("ui-again", "packages/ui", ["pnpm"], ["packages/ui/package.json"], [], name="@shop/ui"))
    scored = compare.score(GRAPH, _result(modules, [("declares", "shop-web", "shop-ui")]), SCOPE)
    assert [one["unit"] for one in scored["deviations"]["missing"]] == ["api", "chart"]
    assert [one["root"] for one in scored["deviations"]["extra"]] == ["services/api"]
    assert [one["root"] for one in scored["deviations"]["duplicate"]] == ["packages/ui"]
    assert scored["units"]["precision"] == 0.6  # 3 correct of 5 detected


def test_two_units_with_one_name_from_two_manifests_are_two_extras_not_a_duplicate():
    modules = [dict(one) for one in PERFECT["modules"]]
    modules += [_found("db", ".", ["docker-compose"], ["compose.yml"], [], name="db"),
                _found("db-2", ".", ["docker-compose"], ["dev/compose.yml"], [], name="db")]
    scored = compare.score(GRAPH, _result(modules, []), SCOPE)
    assert [one["manifests"] for one in scored["deviations"]["extra"]] == [["compose.yml"], ["dev/compose.yml"]]
    assert scored["deviations"]["duplicate"] == []


def test_the_manifest_then_the_name_choose_between_two_candidates():
    units = [compare.Unit("b", "b", "x", "dotnet", "x/b.csproj"), compare.Unit("a", "a", "x", "dotnet", "x/a.csproj")]
    found = [compare.Detected("one", "a", "x", frozenset({"dotnet"}), ("x/a.csproj",), (), True, True),
             compare.Detected("two", "b", "x", frozenset({"dotnet"}), ("x/b.csproj",), (), True, True)]
    assert compare.match(units, found) == ({"a": "one", "b": "two"}, [], [])


def test_files_are_owned_by_the_most_specific_expected_folder():
    modules = [_found("shop", ".", ["pnpm"], ["package.json"],
                      ["package.json", "apps/web/a.ts", "docs/x.md", "deploy/chart/Chart.yaml"]),
               _found("tree", ".", [], [], ["services/api/app.py"], provenance="virtual", name="project")]
    scored = compare.score(GRAPH, _result(modules), SCOPE)
    assert scored["files"] == {"files": 5, "correct": 2, "shared": 0, "wrong": 3, "wrong_outside_scope": 1,
                               "accuracy": 0.4}
    assert [(row["expected"], row["detected"], row["in_scope"], row["count"])
            for row in scored["deviations"]["files"]] == [
        ("@shop/web", "shop", True, 1), ("api", "(virtual)", True, 1), ("chart", "shop", False, 1)]


def test_edges_tell_a_missing_end_from_a_missing_declaration_and_the_other_relation():
    edges = [("declares", "shop", "shop-web"), ("contains", "shop", "shop-ui"), ("declares", "shop-web", "ghost")]
    modules = [*[one for one in PERFECT["modules"] if one["id"] != "api"],
               _found("ghost", "tools", ["npm"], ["tools/package.json"], [])]
    scored = compare.score(GRAPH, _result(modules, edges), SCOPE)
    dev = scored["deviations"]
    assert dev["edges_missing_ends_found"] == [["@shop/web", "@shop/ui", "depends"], ["shop", "@shop/web", "member"]]
    assert dev["edges_missing_end_absent"] == [["@shop/ui", "api", "depends"]]
    assert dev["edges_other_relation"] == [["shop", "@shop/web", "depends"]]
    assert dev["edges_extra_unexpected_end"] == ["declares shop-web (apps/web) -> ghost (tools)"]
    assert scored["edges"] | {"from_code_not_asked": 0} == {
        "expected": 4, "detected": 3, "correct": 1, "from_code_not_asked": 0, "precision": 0.333, "recall": 0.25,
        "recall_ends_found": 0.333}


def test_the_signature_ignores_ids_and_the_folder_name_of_an_unnamed_unit_but_not_an_owner_change():
    moved = json.loads(json.dumps(PERFECT))
    for module in moved["modules"]:
        module["id"] = "x-" + module["id"]
    moved["modules"][0].update(name="checkout-folder", named=False)
    moved["edges"] = [[kind, "x-" + source, "x-" + target] for kind, source, target in moved["edges"]]
    unnamed = json.loads(json.dumps(PERFECT))
    unnamed["modules"][0]["named"] = False
    assert compare.signature(moved) == compare.signature(unnamed)
    changed = json.loads(json.dumps(unnamed))
    changed["modules"][1]["files"].remove("apps/web/a.ts")
    changed["modules"][0]["files"].append("apps/web/a.ts")
    differs = {part for part, digest in compare.signature(changed).items() if digest != compare.signature(unnamed)[part]}
    assert differs == {"files"}


def test_a_case_report_counts_runs_per_deviation_and_says_which_part_changed():
    second = json.loads(json.dumps(PERFECT))
    second["modules"] = second["modules"][:3]
    rows = [{**PERFECT, "run": 1, "commit": "c"}, {**second, "run": 2, "commit": "c"},
            {"state": "blocked", "cause": "VM lost", "run": 3, "commit": "c"}]
    case = compare.case_report(GRAPH, rows, SCOPE)
    assert case["repeatability"] == {"runs": 3, "ran": 2, "identical": False, "differing": ["edges", "files", "units"]}
    assert {(one["unit"], one["runs"]) for one in case["deviations"]["missing"]} == {("chart", 2), ("api", 1)}
    assert case["runs"][2] | {"seconds": None} == {"run": 3, "state": "blocked", "seconds": None, "vm_seconds": None,
                                                   "daodan": None, "cause": "VM lost"}
    text = compare.markdown({"modes": {"full": {"cases": {"shop": {**case, "groups": ["node"]}},
                                                "totals": compare.totals({"shop": case}), "groups": {}}}})
    assert "| shop | 2/3 | 5 / 4 |" in text and "run 3: **blocked**: VM lost" in text
    assert "| shop | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |" in text  # the matrix row of run 1: the chart is outside


def test_the_driver_reduces_modules_and_premap_to_what_the_scoring_reads(tmp_path):
    (tmp_path / "modules.json").write_text(json.dumps({"modules": [
        {"id": "web", "name": "web", "named": True, "provenance": "build", "kind": "npm-package",
         "ecosystems": ["npm"], "manifests": ["web/package.json"], "files": ["web/b.ts", "web/a.ts"],
         "members": [{"kind": "directory", "path": "web"}]},
        {"id": "idea", "name": "Idea", "provenance": "proposed", "members": [{"kind": "file", "path": "x.py"}]}],
        "edges": [{"kind": "declares", "source": "web", "target": "web"}, {"kind": "imports", "source": "a",
                                                                           "target": "b"}],
        "gaps": [{"kind": "member_missing", "path": "lib", "remedy": "r"}]}))
    (tmp_path / "premap.json").write_text(json.dumps({"sources": [{"source": "npm@1", "state": "failed",
                                                                   "seconds": 2.0}],
                                                      "units": [{"root": "web", "kind": "npm", "manifest": "m",
                                                                 "extra": 1}],
                                                      "gaps": [{"kind": "source_failed", "source": "npm@1",
                                                                "cause": "c" * 400}]}))
    reduced = discovery.reduce(tmp_path)
    assert [one["id"] for one in reduced["modules"]] == ["web"]
    assert reduced["modules"][0]["root"] == "web" and reduced["modules"][0]["files"] == ["web/a.ts", "web/b.ts"]
    assert reduced["edges"] == [["declares", "web", "web"]]
    assert reduced["premap"]["sources"] == {"npm@1": {"state": "failed", "seconds": 2.0}}
    assert reduced["premap"]["units"] == [{"root": "web", "kind": "npm", "name": None, "manifest": "m"}]
    assert len(reduced["premap"]["gaps"][0]["cause"]) == 300
    assert reduced["module_gaps"] == [{"kind": "member_missing", "path": "lib"}]


CASES = [one["case"] for one in json.loads((BENCH / "cases.json").read_text(encoding="utf-8"))["cases"]]


@pytest.mark.parametrize("case", CASES)
def test_a_run_that_states_a_corpus_case_exactly_scores_every_unit_and_build_edge(case):
    """The reference parsing on the real cases: every build edge of `graph.json` resolves to two of its units, and
    a run made of those units and edges is scored as found whole."""
    graph = json.loads((ROOT / "examples" / case / "graph.json").read_text(encoding="utf-8"))
    units, edges, _ = compare.reference(graph)
    ident = {unit.key: f"m{index}" for index, unit in enumerate(units)}
    kinds = {"member": "contains", "depends": "declares"}
    run = _result([_found(ident[unit.key], unit.root, [unit.family], [unit.manifest], [], name=unit.name or "x",
                          named=unit.name is not None) for unit in units],
                  [(kinds[relation], ident[a], ident[b]) for a, b, relation in edges])
    scored = compare.score(graph, run, SCOPE)
    assert (scored["units"]["recall"], scored["units"]["precision"]) == (1.0, 1.0)
    assert scored["edges"]["recall"] in (1.0, None) and scored["edges"]["precision"] in (1.0, None)
