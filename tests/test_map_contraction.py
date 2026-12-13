"""The hidden parts of a view must not consume the work of unrelated parts."""
from collections import defaultdict
import json
from pathlib import Path
from random import Random
from time import perf_counter
import tracemalloc

import pytest

from daodan.core import app_view, graph_algorithms, system_levels


def step(a, b, status="proved", via=()):
    return {"from": a, "to": b, "status": status, "via": list(via), "through": [],
            "data": "", "asserts": [], "proof": [{"edge": (a, b)}]}


def measure(label, visible, steps):
    start = perf_counter()
    arrows, gaps = system_levels._contract(visible, steps, set())
    elapsed = (perf_counter() - start) * 1000
    outgoing = defaultdict(set)
    for edge in steps:
        outgoing[edge["from"]].add(edge["to"])
    expected = {(a, b) for a in visible for b in visible & graph_algorithms.reachable(
        outgoing[a], lambda n: () if n in visible else outgoing[n]) if a != b}
    actual = {(a["from"], a["to"]) for a in arrows}
    print(f"{label} edges={len(steps)} expected={len(expected)} missing={len(expected - actual)} "
          f"extra={len(actual - expected)} gaps={len(gaps)} ms={elapsed:.2f}")
    assert actual == expected
    return arrows, gaps


@pytest.mark.parametrize("case", ["yazi", "antennapod", "mantine", "yaak", "nowinandroid", "iced-lib",
                                  "blueprint", "jellyfin", "pdfsam", "netnewswire", "eshop", "icecubesapp"])
@pytest.mark.parametrize("stride", [2, 3, 5, 7])
def test_reference_module_graph(case, stride):
    graph = Path(__file__).resolve().parents[1] / "examples" / case / "graph.json"
    steps = [step(e["from"], e["to"]) for e in json.loads(graph.read_text(encoding="utf-8"))["module_edges"]]
    nodes = sorted({s[k] for s in steps for k in ("from", "to")})
    _, gaps = measure(f"{case}/{stride}", set(nodes[::stride]), steps)
    assert not gaps


def test_many_diamonds_keep_every_proof_and_leave_other_subgraphs_independent():
    steps = []
    for i in range(40):
        for side in ("left", "right"):
            via = f"{side}{i}"
            steps.extend([step(f"n{i}", via), step(via, f"n{i+1}")])
    steps.extend([step("x", "hidden"), step("hidden", "y")])
    arrows, gaps = measure("diamonds", {"n0", "n40", "x", "y"}, steps)
    assert not gaps
    assert [len(a["proof"]) for a in arrows] == [160, 2]


def test_deep_graph_requires_neither_a_recursion_limit_nor_a_step_limit():
    steps = [step(str(i), str(i+1)) for i in range(10000)]
    arrows, gaps = measure("chain", {"0", "10000"}, steps)
    assert not gaps
    assert arrows[0]["proof"] == [s["proof"][0] for s in steps]


def assert_exact(steps, shown, entities, grades=system_levels.GRADES):
    """Exhaustive oracle on small graphs. Enumerate paths independently of the service."""
    expected, outgoing = defaultdict(set), defaultdict(list)
    for i, edge in enumerate(steps):
        edge["proof"] = [{"edge": i}]
        outgoing[edge["from"]].append((i, edge))

    def visit(path, grade, proof, via=(), profile=None, conflict=False):
        for i, edge in outgoing[path[-1]]:
            target = edge["to"]
            if target in path or edge["status"] == "refused":
                continue
            if path[-1] in entities and via and edge["via"] and set(via).isdisjoint(edge["via"]):
                continue
            if profile and edge.get("profile") and edge["profile"] != profile:
                continue
            scope = profile or edge.get("profile")
            disputed = conflict or edge.get("conflict", False)
            weakest = min(grade, grades.index(edge["status"]))
            if target in shown:
                expected[path[0], target, grades[weakest], scope, disputed].update(proof + [i])
            else:
                visit(path + [target], weakest, proof + [i], edge["via"], scope, disputed)

    for node in shown:
        visit([node], len(grades), [])
    arrows, gaps = system_levels._contract(shown, steps, entities, grades)
    if not entities:
        assert not gaps
    assert len(arrows) == len(expected)
    assert {(a["from"], a["to"], a["status"], a.get("profile"), a.get("conflict", False)):
            {p["edge"] for p in a["proof"]} for a in arrows} == expected


def test_random_small_graphs_match_all_simple_paths_by_endpoint_grade_and_proof():
    random = Random(36)
    labels = Random(37)
    grades = ("uncertain", "declared", "proved")
    for _ in range(250):
        steps = [step(random.randrange(7), random.randrange(7), random.choice(grades))
                 for _ in range(random.randrange(6, 24))]
        assert_exact(steps, {0, 1, 2}, set(), grades)
        for edge in steps:
            edge.update(profile=labels.choice([None, "dev", "prod"]), conflict=labels.random() < .25)
        assert_exact(steps, {0, 1, 2}, set(), grades)


@pytest.mark.parametrize("representations", [False, True])
def test_cyclic_proofs_match_exhaustive_enumeration(representations):
    random = Random(3613)
    for _ in range(2500):
        names = "abcdefghijk"[:random.randint(6, 11)]
        density = random.uniform(.16, .53)
        steps = [step("s", "a")]
        steps.extend(step(a, b, "proved" if random.random() < .84 else "declared")
                     for a in names for b in names if a != b and random.random() < density)
        steps.extend(step(n, "t") for n in random.sample(names[1:], random.randint(1, 3)))
        if representations:
            for edge in steps:
                if random.random() < .28:
                    edge["status"] = "refused"
                if random.random() < .6:
                    edge["via"] = [random.choice("12")]
        assert_exact(steps, {"s", "t"}, set(names) if representations else set())


def test_an_entity_must_not_let_an_incompatible_or_refused_prefix_borrow_a_good_suffix():
    steps = [step("s", "a"), step("a", "db", via=["write"]), step("s", "b", "declared"),
             step("b", "db", via=["read"]), step("db", "t", via=["read"]),
             step("s", "r", "refused"), step("r", "b"), step("t", "u")]
    arrows, gaps = system_levels._contract({"s", "t", "u"}, steps, {"db"})
    assert [(a["from"], a["to"], a["status"]) for a in arrows] == [("s", "t", "declared"), ("t", "u", "proved")]
    assert arrows[0]["through"] == ["b", "db"]
    assert {tuple(g["through"]) for g in gaps} == {("a", "db"), ("r", "b", "db")}
    assert any("refused" in g["reason"] for g in gaps)
    assert any("write" in g["reason"] for g in gaps)


def test_a_cycle_cannot_create_a_weak_path_or_lend_its_proof_to_a_real_one():
    steps = [step("a", "p"), step("p", "q"), step("q", "r", "declared"),
             step("r", "p"), step("p", "b"), step("p", "p", "refused")]
    arrows, gaps = system_levels._contract({"a", "b"}, steps, set())
    assert not gaps
    assert [(a["status"], a["through"]) for a in arrows] == [("proved", ["p"])]
    assert [p["edge"] for p in arrows[0]["proof"]] == [("a", "p"), ("p", "b")]


def test_shortcuts_do_not_put_a_step_before_the_one_that_reached_its_source():
    steps = [step("s", "p"), step("p", "q"), step("q", "r"), step("r", "t"),
             step("p", "t"), step("q", "t")]
    arrows, gaps = system_levels._contract({"s", "t"}, steps, set())
    assert not gaps and arrows[0]["through"] == ["p", "q", "r"]
    reached = {"s"}
    for proof in arrows[0]["proof"]:
        a, b = proof["edge"]
        assert a in reached
        reached.add(b)


def test_shared_proof_uses_earliest_valid_depth_across_grades():
    steps = [step("s", "p", "declared"), step("p", "q"), step("q", "x"), step("s", "x"),
             step("x", "y"), step("y", "t"), step("y", "z", "declared"), step("z", "t")]
    arrows, gaps = system_levels._contract({"s", "t"}, steps, set())
    assert not gaps
    declared = next(a for a in arrows if a["status"] == "declared")
    assert declared["proof"].index(steps[4]["proof"][0]) < declared["proof"].index(steps[6]["proof"][0])


def test_a_long_refused_path_reports_all_causes_on_one_witness():
    steps = [step(i, i + 1, "refused") for i in range(3000)]
    arrows, gaps = system_levels._contract({0, 3000}, steps, set())
    assert not arrows and len(gaps) == 1
    assert gaps[0]["through"] == list(range(1, 3000))
    assert gaps[0]["reason"].count("refused") == 3000


def test_dense_component_does_not_starve_its_exits_or_a_separate_subgraph():
    cycle = [f"h{i}" for i in range(50)]
    steps = [step(a, b) for a in cycle for b in cycle if a != b]
    steps += [step("a", "h0"), step("h0", "b"), step("h49", "c"), step("x", "z"), step("z", "y")]
    shown = {"a", "b", "c", "x", "y"}
    arrows, gaps = measure("dense", shown, steps)
    assert [(a["from"], a["to"]) for a in arrows] == [("a", "b"), ("a", "c"), ("x", "y")]
    assert arrows[0]["through"] == ["h0"]
    assert not gaps
    expected = {(a, b) for a in cycle if a != "h49" for b in cycle if b != "h0" and a != b}
    assert {p["edge"] for p in arrows[1]["proof"]} == expected | {("a", "h0"), ("h49", "c")}
    assert system_levels._contract(shown, steps, set()) == (arrows, gaps)
    assert system_levels._contract({"a"}, steps + [step("h49", "a"), step("h0", "a")], set()) == ([], [])

    nodes = {n: {"kind": "file", "location": "internal"} for n in cycle + ["z"]}
    edges = [{"source": s["from"], "target": s["to"], "id": str(i), "relations": [str(i)],
              "counts": {"calls": 1}, "status": "confirmed", "evidence": [], "conflict": s["from"] == "z"}
             for i, s in enumerate(steps)]
    _, projected, _, lost = app_view._filter(nodes, edges, shown, {}, ["logico"], "hide")
    assert not lost
    assert projected[-1]["conflict"] and projected[-1]["counts"] == {"calls": 2}
    for edge in projected:
        assert edge["counts"]["calls"] == len(edge["relations"]) == len(edge["steps"])


def test_a_single_exit_prunes_dead_detours_even_in_a_dense_cycle():
    nodes = [f"h{i}" for i in range(50)]
    steps = [step(a, b) for a in nodes for b in nodes if a != b]
    steps += [step("s", "h0"), step("h0", "t")]
    arrows, gaps = measure("one-exit", {"s", "t"}, steps)
    assert not gaps and arrows[0]["through"] == ["h0"]


def test_a_ring_and_a_long_chain_of_cycles_do_not_multiply_histories():
    steps = [step("s", 0), step(9999, "t"), step(9999, 0)]
    steps.extend(step(i, i + 1) for i in range(9999))
    arrows, gaps = measure("ring", {"s", "t"}, steps)
    assert not gaps and arrows[0]["through"] == list(range(10000))
    steps = [step("s", "a0"), step("b99", "t")]
    for i in range(100):
        steps.extend([step(f"a{i}", f"b{i}"), step(f"a{i}", f"c{i}"), step(f"c{i}", f"b{i}"),
                      step(f"b{i}", f"a{i}"), step(f"b{i}", f"d{i}"), step(f"d{i}", f"a{i}")])
        if i < 99:
            steps.append(step(f"b{i}", f"a{i+1}"))
    arrows, gaps = measure("cycles", {"s", "t"}, steps)
    assert not gaps and len(arrows[0]["proof"]) == 401


@pytest.mark.parametrize("exit_step", [step("c", "s"), step("c", "t", "refused")])
def test_earlier_incompatible_prefix_cannot_block_the_only_valid_path(exit_step):
    steps = [step("s", "a", via=["x"]), step("a", "t", via=["y"]), step("a", "b"),
             step("b", "a", via=["y"]), exit_step]
    steps.extend(step(a, b) for a in "bcdef" for b in "bcdef" if a != b)
    chain = "s012345678b"
    steps.extend(step(a, b) for a, b in zip(chain, chain[1:]))
    for order in (steps, steps[::-1]):
        arrows, gaps = system_levels._contract({"s", "t"}, order, {"a"})
        assert [(a["status"], a["through"]) for a in arrows] == [("proved", list("012345678ba"))]
        assert any("no link joins" in g["reason"] for g in gaps)


def test_directed_cycle_with_tree_edge_count_is_not_a_bidirectional_tree():
    steps = [step("s", "a"), step("a", "f"), step("f", "c", "declared"), step("c", "t"),
             step("c", "a"), step("c", "f", "declared")]
    arrows, gaps = system_levels._contract({"s", "t"}, steps, set())
    assert not gaps and len(arrows) == 1
    assert arrows[0]["proof"] == [s["proof"][0] for s in steps[:4]]


def test_bidirectional_chain_keeps_one_witness_per_step():
    n = 32000
    steps = [step("s", 0), step(n - 1, "t")]
    steps.extend(step(i, i + 1) for i in range(n - 1))
    steps.extend(step(i + 1, i) for i in range(n - 1))
    tracemalloc.start()
    try:
        arrows, gaps = system_levels._contract({"s", "t"}, steps, set())
        print(f"bidirectional peak={tracemalloc.get_traced_memory()[1] / 2**20:.2f} MiB")
    finally:
        tracemalloc.stop()
    assert not gaps and arrows[0]["through"] == list(range(n))
    assert len(arrows[0]["proof"]) == n + 1


def test_shared_hub_stays_explicit_instead_of_copying_every_pair():
    frames = {f"{k}{i}" for k in ("a", "b") for i in range(200)}
    nodes = {"h": {"kind": "file", "location": "internal"}}
    edges = [dict(source=s, target=t, id=f"{s}->{t}", relations=[f"{s}->{t}"], counts={"calls": 1},
                  status="confirmed", evidence=[]) for i in range(200) for s, t in [(f"a{i}", "h"), ("h", f"b{i}")]]
    shown, projected, _, lost = app_view._filter(nodes, edges, frames, {}, ["logico"], "hide")
    assert shown["h"]["dim"] and not lost
    assert projected == sorted(edges, key=lambda edge: edge["id"])
    print(f"hub edges={len(projected)} bytes={len(json.dumps(projected))}")


def test_a_shared_chain_stays_compact_only_for_compatible_profiles():
    frames = {f"{k}{i}" for k in ("a", "b") for i in range(20)}
    incoming = [dict(source=f"a{i}", target="x", profile="dev") for i in range(20)]
    outgoing = [dict(source="y", target=f"b{i}", profile="prod") for i in range(20)]
    common = [dict(source="x", target="via"), dict(source="via", target="y")]
    assert not set(app_view._junctions(incoming + common + outgoing, frames))
    for edge in outgoing:
        del edge["profile"]
    assert set(app_view._junctions(incoming + common + outgoing, frames)) == {"x", "y"}
