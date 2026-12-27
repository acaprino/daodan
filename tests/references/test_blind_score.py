"""D20.4 uses the published reference trees, never a project checkout or a model."""
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "benchmarks/blind-discovery")]
from project_files import existing_tree  # noqa: E402
from score_blind import compare, score_run, score_system  # noqa: E402


@pytest.mark.parametrize("case, saves, reads", [("bank-of-anthos", 21, 20), ("linkding", 19, 9)])
def test_all_directed_pairs_of_the_reference_recover_all_flows(case, saves, reads):
    folder = ROOT / "examples" / case
    expected = json.loads((folder / "system.json").read_text(encoding="utf-8"))
    files, _, _ = existing_tree(folder / f"{case}.daodan")
    # The published tree can keep just the folder (e.g. docs). For the reference against
    # itself also use its named manifests. A model run must use only its own snapshot.
    files = sorted(set(files) | {package["manifest"] for package in expected["packages"]})
    # A proposal carries a status. Preserve the actual branches, reads and missing returns.
    names = {node["name"]: f"part {i}" for i, node in enumerate(expected["nodes"])}
    nodes = [{**node, "name": names[node["name"]], "inside": names.get(node.get("inside"))}
             for node in expected["nodes"]]
    flows = [
        {"name": str(i), "nodes": [names[n] for n in flow["nodes"]], "types": flow["types"],
         "arrows": [{"from": names[a["from"]], "to": names[a["to"]], "status": "declared",
                     "asserts": [a["kind"]]} for a in flow["arrows"]]}
        for i, flow in enumerate(expected["flows"])
    ]
    result = score_system({"nodes": nodes, "flows": flows}, expected, files)
    assert result["flows"]["found"] == len(flows) > 0, result["flows"]["missing"]
    assert result["flows_by_path"]["found"] + len(result["flows"]["structure_only"]) == len(flows)
    assert result["flows"]["proved_store_writes"] == []
    assert len(flows) == saves + reads
    assert result["flows"]["with_write"] == {"found": saves, "of": saves}
    assert result["flows"]["without_write"] == {"found": reads, "of": reads}


def test_only_captured_files_count_when_scoring_a_run():
    node = {"name": "help", "type": "applicazione", "members": ["manual"]}
    reference = {"commit": "pin", "nodes": [node], "flows": [],
                 "packages": [{"manifest": "manual/package.json"}]}
    session = {"model": "one", "links": {"state": "done"}, "mapped": {"state": "done"}, "map": reference}
    run = {"source": {"commit": "pin"}, "files": ["app.py"], "models": [session]}
    assert score_run(run, reference)["one"]["nodes"]["found"] == 0
    run["files"].append("manual/package.json")
    assert score_run(run, reference)["one"]["nodes"]["found"] == 1


def _shop(arrows):
    nodes = [{"name": n, "type": "altro", "members": [f"{n}.py"]} for n in ("page", "price", "stock")]
    flow = {"name": "lookup", "nodes": ["page", "price", "stock"],
            "entries": [{"node": "page"}], "effects": [{"node": "page"}],
            "arrows": [{"from": "page", "to": "price"}, {"from": "page", "to": "stock"}]}
    proposed = {"nodes": nodes, "flows": [{**flow, "arrows": arrows}]}
    return score_system(proposed, {"nodes": nodes, "flows": [flow]}, [n["members"][0] for n in nodes])


def test_full_structure_never_invents_a_return_or_an_effect():
    arrows = [{"from": "page", "to": "price", "status": "proved"},
              {"from": "page", "to": "stock", "status": "declared"}]
    result = _shop(arrows)
    assert result["flows"]["structure_only"] == ["lookup"]
    assert result["flows_by_path"]["found"] == result["effects"]["found"] == result["entries"]["found"] == 0
    result = _shop([*arrows, {"from": "stock", "to": "page", "status": "proved"}])
    assert result["flows_by_path"]["found"] == result["effects"]["found"] == result["flows"]["found"] == 1
    assert result["flows"]["structure_only"] == []


@pytest.mark.parametrize("change", [None, {"from": "stock", "to": "page"}, {"fresh": False},
                                    {"status": "refused"}, {"status": None}, {"to": "price"}])
def test_shape_alone_or_a_duplicate_does_not_replace_a_branch(change):
    arrows = [{"from": "page", "to": "price", "status": "proved"}]
    if change is not None:
        arrows.append({"from": "page", "to": "stock", "status": "declared", **change})
    result = _shop(arrows)
    assert result["flows_by_nodes"]["found"] == 1
    assert result["flows"]["found"] == 0


def test_missing_saves_stay_in_the_write_denominator_and_only_a_proved_write_counts_as_evidence():
    nodes = [{"name": n, "type": "altro", "members": [f"{n}.py"]} for n in ("page", "api", "history")]
    call = {"from": "page", "to": "api", "kind": "chiama", "status": "proved"}
    save = {"from": "api", "to": "history", "kind": "scrive", "asserts": ["scrive"], "via": ["db/log"]}
    lookup = {"name": "lookup", "nodes": ["page", "api"], "entries": [{"node": "page"}],
              "effects": [{"node": "api"}], "arrows": [call]}
    logged = {**lookup, "name": "save", "nodes": [*lookup["nodes"], "history"],
              "effects": [{"node": "history"}], "arrows": [call, save]}
    expected = {"nodes": nodes, "flows": [lookup, logged]}

    def score(*flows):
        return score_system({"nodes": nodes, "flows": flows}, expected, ["page.py", "api.py", "history.py"])["flows"]

    missing = score(lookup)
    assert missing["with_write"] == {"found": 0, "of": 1}
    assert missing["without_write"] == {"found": 1, "of": 1}
    for status in ("declared", "proved"):
        both = score(lookup, {**logged, "arrows": [call, {**save, "status": status}]})
        assert both["found"] == 2
        assert both["with_write"] == both["without_write"] == {"found": 1, "of": 1}
        assert both["proved_store_writes"] == (["save"] if status == "proved" else [])


def test_link_judgements_need_a_citation_and_interrupted_sessions_never_score_zero():
    expected = {"commit": "pin", "nodes": [], "flows": []}
    complete = {"links": {"state": "done"}, "mapped": {"state": "done"}, "map": expected}
    run = {"source": {"commit": "pin"}, "files": ["app.py"], "models": [
        {**complete, "model": "one", "model_edges": [
            {"verdict": "correct", "citation": "app.py:3"}, {"verdict": "wrong", "citation": "app.py:9"},
            {"verdict": "correct"}, {"confidence": "confirmed"}]},
        {**complete, "model": "two", "mapped": {"state": "done", "timed_out": True}},
        {**complete, "model": "old"},
    ]}
    results = score_run(run, expected)
    assert results["one"]["model_edges"] == {"correct": 1, "wrong": 1, "pending": 2}
    assert "gap" in results["two"] and "flows" not in results["two"]
    assert results["old"]["model_edges"] is None
    with pytest.raises(ValueError, match="commit"):
        score_run(run, {**expected, "commit": "other"})


def test_totals_pool_actions_but_never_mix_profiles_or_hide_a_missing_project():
    nodes = [{"name": n, "type": "altro", "members": [f"{n}.py"]} for n in ("api", "store")]
    save = {"from": "api", "to": "store", "kind": "scrive", "asserts": ["scrive"],
            "status": "proved", "via": ["db/log"]}
    flow = {"name": "save", "nodes": ["api", "store"], "entries": [{"node": "api"}],
            "effects": [{"node": "store"}], "arrows": [save]}
    lookup = {**flow, "name": "lookup", "arrows": [{**save, "kind": "chiama", "asserts": ["chiama"]}]}
    small = {"case": "small", "commit": "pin", "nodes": nodes, "flows": [flow]}
    large = {**small, "case": "large", "flows": [flow, lookup]}
    done = {"model": "one", "links": {"state": "done"}, "mapped": {"state": "done"},
            "map": small, "model_edges": []}
    run = {"source": {"commit": "pin"}, "files": ["api.py", "store.py"], "models": [done]}
    other = {**done, "model_edges": [{"verdict": "wrong"}]}
    second = {**run, "models": [other, {**done, "model": "two"}]}
    result = compare((run, small), (second, large))
    assert result["two"] == {"gap": ["small"], "recommendation": "pending"}
    assert result["one"]["flows"] == {"found": 2, "of": 3, "with_write": {"found": 2, "of": 2},
                                      "without_write": {"found": 0, "of": 1}}
    assert result["one"]["recommendation"] == "pending"
    edge = other["model_edges"][0]
    edge["citation"] = "api.py:3"
    assert compare((run, small), (second, large))["one"]["recommendation"] == "on_demand"
    edge["verdict"] = "correct"
    assert compare((run, small), (second, large))["one"]["recommendation"] == "profile"
    other["map"] = {**small, "flows": []}
    assert compare((run, small), (second, large))["one"]["recommendation"] == "on_demand"
    with pytest.raises(ValueError, match="duplicate project"):
        compare((run, small), (run, small))
