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


def expected_pairs(visible, steps):
    outgoing = defaultdict(set)
    for edge in steps:
        outgoing[edge["from"]].add(edge["to"])
    return {(a, b) for a in visible for b in visible & graph_algorithms.reachable(
        outgoing[a], lambda n: () if n in visible else outgoing[n]) if a != b}


def measure(label, visible, steps):
    start = perf_counter()
    arrows, gaps = system_levels._contract(visible, steps, set())
    elapsed = (perf_counter() - start) * 1000
    expected = expected_pairs(visible, steps)
    actual = {(a["from"], a["to"]) for a in arrows}
    print(f"{label} edges={len(steps)} expected={len(expected)} missing={len(expected - actual)} "
          f"extra={len(actual - expected)} gaps={len(gaps)} ms={elapsed:.2f}")
    assert actual == expected
    return arrows, gaps


REFERENCE_CASES = ("yazi", "antennapod", "mantine", "yaak", "nowinandroid", "iced-lib",
                   "blueprint", "jellyfin", "pdfsam", "netnewswire", "eshop", "icecubesapp")
STRIDES = (2, 3, 5, 7)


def reference_view(case, stride):
    graph = Path(__file__).resolve().parents[1] / "examples" / case / "graph.json"
    steps = [step(e["from"], e["to"]) for e in json.loads(graph.read_text(encoding="utf-8"))["module_edges"]]
    nodes = sorted({s[k] for s in steps for k in ("from", "to")})
    return set(nodes[::stride]), steps


@pytest.mark.parametrize("case", REFERENCE_CASES)
@pytest.mark.parametrize("stride", STRIDES)
def test_reference_module_graph(case, stride):
    _, gaps = measure(f"{case}/{stride}", *reference_view(case, stride))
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


def test_optional_conditions_do_not_multiply_states_on_rejoining_paths(monkeypatch):
    steps = []
    for i in range(40):
        steps.extend([{**step(i, f"a{i}"), "condition": f"flag{i}"}, step(f"a{i}", i + 1),
                      step(i, f"b{i}"), step(f"b{i}", i + 1)])
    search = graph_algorithms.breadth_first_search

    def bounded(starts, successors, **kwargs):
        # Stop a regression before allocating all 2**40 combinations of flags.
        expanded = 0

        def count(node):
            nonlocal expanded
            expanded += 1
            assert expanded <= len(steps)
            return successors(node)

        return search(starts, count, **kwargs)

    monkeypatch.setattr(graph_algorithms, "breadth_first_search", bounded)
    [arrow], gaps = system_levels._contract({0, 40}, steps, set())
    assert not gaps and "condition" not in arrow and len(arrow["proof"]) == 160


def test_conditions_can_rejoin_on_a_later_step_and_ignore_cyclic_detours():
    steps = [{**step("s", "a"), "condition": "X"}, step("s", "b"), step("b", "a"),
             {**step("a", "t"), "condition": "X"}, step("a", "c"), step("c", "a", "declared")]
    [arrow], gaps = system_levels._contract({"s", "t"}, steps, set())
    assert not gaps and arrow["condition"] == "X"
    # Avoiding X on a declared path would require visiting a twice.
    steps = [step("s", "a"), {**step("s", "b"), "condition": "X"}, step("a", "b"),
             step("b", "c"), step("c", "a", "declared"), step("a", "t"), step("c", "t")]
    arrows, gaps = system_levels._contract({"s", "t"}, steps, set())
    assert not gaps
    assert {a["status"]: a.get("condition") for a in arrows} == {"declared": "X", "proved": None}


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


def _bottlenecked_diamond_scc(k: int) -> tuple[set[str], list[dict]]:
    steps = [step("s", "x"), step("x", "u0"), step("s2", "q"), step("u0", "t2")]
    for i in range(k):
        a, b = f"a{i}", f"b{i}"
        steps.extend([step(f"u{i}", a), step(f"u{i}", b), step(a, f"u{i+1}"), step(b, f"u{i+1}")])
    steps.append(step(f"u{k}", "q"))
    cur = "q"
    for i in range(k):
        a, b, nxt = f"a{i}", f"b{i}", f"w{i+1}"
        steps.extend([step(cur, a), step(cur, b), step(a, nxt), step(b, nxt)])
        cur = nxt
    steps.extend([step(cur, "x"), step("x", "t")])
    return {"s", "s2", "t", "t2"}, steps


@pytest.mark.parametrize("k", [6, 12])
def test_bottlenecked_diamond_scc_terminates_fast_via_menger_disjoint_paths(k):
    visible, steps = _bottlenecked_diamond_scc(k)
    started = perf_counter()
    arrows, gaps = system_levels._contract(visible, steps, set())
    elapsed_ms = (perf_counter() - started) * 1000
    assert not gaps
    assert elapsed_ms < 5000
    s_to_t = [a for a in arrows if (a["from"], a["to"]) == ("s", "t")]
    assert len(s_to_t) == 1 and s_to_t[0]["through"] == ["x"]


def test_witness_budget_exhaustion_emits_explicit_gap_instead_of_hanging(monkeypatch):
    # With no budget, every transition the two BFS trees cannot certify alone stops at once with a gap.
    visible, steps = _bottlenecked_diamond_scc(2)
    monkeypatch.setattr(system_levels, "WITNESS_BUDGET", 0)
    _, gaps = system_levels._contract(visible, steps, set())
    assert any("exceeded 0 expansions" in g["reason"] for g in gaps)


def test_flow_can_certify_a_detour_when_the_two_shortest_halves_overlap(monkeypatch):
    # The shortest paths to q and from q both visit x. The edge q -> x needs the longer prefix.
    steps = [step(a, b) for a, b in ("sx", "xp", "pq", "qx", "xt", "sa", "ab", "bp", "qu", "uv", "vt")]
    monkeypatch.setattr(system_levels, "CBS_BEFORE_FLOW", 0)
    monkeypatch.setattr(system_levels, "WITNESS_BUDGET", 1)
    assert_exact(steps, {"s", "t"}, set())


def test_a_refusal_with_a_clean_suffix_keeps_its_own_witness():
    steps = [step("s", "a", "refused"), step("a", "t", "refused"), step("a", "b"), step("b", "t")]
    arrows, gaps = system_levels._contract({"s", "t"}, steps, set())
    assert not arrows
    assert [(g["reason"], tuple(g["through"])) for g in gaps] == [
        ("step s -> a is refused", ("a", "b")),
        ("step s -> a is refused; step a -> t is refused", ("a",)),
    ]


def test_contraction_arrows_and_gaps_are_independent_of_step_order_and_deduplicated():
    # CE1a: minimal 1-refusal gap is never suppressed by a 2-refusal upstream branch regardless of edge order.
    dag_steps = [
        step("s", "a", "proved"),
        step("a", "b", "refused"),
        step("s", "c", "proved"),
        step("c", "b", "proved"),
        step("b", "t", "refused"),
    ]
    _, gaps_1 = system_levels._contract({"s", "t"}, [dag_steps[2], dag_steps[3], dag_steps[0], dag_steps[1], dag_steps[4]], set())
    _, gaps_2 = system_levels._contract({"s", "t"}, dag_steps, set())
    assert gaps_1 == gaps_2
    assert len(gaps_1) == 2
    assert any(g["reason"] == "step b -> t is refused" and g["through"] == ["c", "b"] for g in gaps_1)

    # CE1b: parallel refused steps differing only by conflict/profile do not emit duplicate identical gap dicts.
    dup_steps = [
        {**step("s", "a", "refused"), "conflict": False},
        {**step("s", "a", "refused"), "conflict": True},
        step("a", "t", "proved"),
    ]
    _, deduped_gaps = system_levels._contract({"s", "t"}, dup_steps, set())
    assert deduped_gaps == [{"from": "s", "to": "t", "reason": "step s -> a is refused", "through": ["a"]}]

    # CE2a & CE2b: arrow `through`, `data`, and `proof` are invariant under step reversal on diamonds and cycles.
    diamond = [
        {**step("s", "a"), "data": "alpha"},
        {**step("a", "t"), "data": "end"},
        {**step("s", "b"), "data": "beta"},
        {**step("b", "t"), "data": "end"},
    ]
    assert system_levels._contract({"s", "t"}, diamond, set()) == system_levels._contract({"s", "t"}, diamond[::-1], set())
    cyclic = [step("s", "a"), step("a", "b"), step("b", "c"), step("c", "a"), step("s", "c"), step("c", "t"), step("b", "t")]
    assert system_levels._contract({"s", "t"}, cyclic, set()) == system_levels._contract({"s", "t"}, cyclic[::-1], set())


def test_exhaustive_simple_path_oracle_and_permutations_match_on_random_multigraphs():
    from daodan.core import node_model
    rng = Random(20261214)
    labels = Random(613)
    grades = node_model.STATUSES
    profiles = (None, "dev", "prod")
    for case_id in range(150):
        nodes = [f"n{i}" for i in range(rng.randint(4, 8))]
        visible = set(rng.sample(nodes, rng.randint(2, min(4, len(nodes) - 1))))
        hidden = [x for x in nodes if x not in visible]
        use_ent = (case_id % 3 == 0) and bool(hidden)
        entities = set(rng.sample(hidden, rng.randint(1, len(hidden)))) if use_ent else set()
        steps = []
        for idx in range(rng.randint(5, 18)):
            a, b = rng.choice(nodes), rng.choice(nodes)
            st = "refused" if (use_ent and rng.random() < 0.2) else rng.choice(grades)
            via = [rng.choice(["s1", "s2"])] if (use_ent and rng.random() < 0.5) else []
            prof = rng.choice(profiles) if rng.random() < 0.4 else None
            conf = rng.random() < 0.2
            steps.append({
                "from": a, "to": b, "status": st, "via": via, "through": [],
                "data": f"d{idx}", "asserts": [], "proof": [{"idx": idx}],
                **({"profile": prof} if prof else {}),
                **({"conflict": True} if conf else {}),
            })
            if labels.random() < .5:
                steps[-1]["condition"] = labels.choice(("X", "Y"))
        outgoing = defaultdict(list)
        for idx, edge in enumerate(steps):
            if edge["from"] != edge["to"]:
                outgoing[edge["from"]].append((idx, edge))
        expected = defaultdict(set)
        conditions = defaultdict(set)

        def dfs(path, g_idx, idxs, prev_via, prof, conf):
            u = path[-1]
            for idx, e in outgoing[u]:
                v = e["to"]
                if v in path or e["status"] == "refused":
                    continue
                if prof and e.get("profile") and prof != e["profile"]:
                    continue
                if u in entities and u not in visible and prev_via and e["via"] and set(prev_via).isdisjoint(e["via"]):
                    continue
                n_prof = prof or e.get("profile")
                n_conf = conf or bool(e.get("conflict"))
                n_grade = min(g_idx, grades.index(e["status"]))
                if v in visible:
                    key = (path[0], v, grades[n_grade], n_prof, n_conf)
                    route = [*idxs, idx]
                    expected[key].update(route)
                    conditions[key].add(frozenset(steps[i]["condition"] for i in route if "condition" in steps[i]))
                else:
                    dfs([*path, v], n_grade, [*idxs, idx], tuple(e["via"]) if v in entities else (), n_prof, n_conf)

        for start in sorted(visible):
            dfs([start], len(grades) - 1, [], (), None, False)

        arrows, gaps = system_levels._contract(visible, steps, entities, grades)
        got = {
            (a["from"], a["to"], a["status"], a.get("profile"), a.get("conflict", False)):
            {p["idx"] for p in a["proof"]}
            for a in arrows
        }
        assert got == expected
        for arrow in arrows:
            key = (arrow["from"], arrow["to"], arrow["status"], arrow.get("profile"), arrow.get("conflict", False))
            variants = conditions[key]
            shared = " && ".join(sorted(next(iter(variants)))) if len(variants) == 1 else ""
            assert arrow.get("condition") == (shared or None)
        arrows_rev, gaps_rev = system_levels._contract(visible, list(reversed(steps)), entities, grades)
        assert arrows == arrows_rev and gaps == gaps_rev


def test_multi_hop_hidden_adapter_hub_is_retained_as_dim_junction():
    m = 150
    frames = {f"in_{i}" for i in range(m)} | {f"out_{i}" for i in range(m)}
    nodes = (
        {"hub": {"kind": "file", "location": "internal"}}
        | {f"u_{i}": {"kind": "file", "location": "internal"} for i in range(m)}
        | {f"w_{i}": {"kind": "file", "location": "internal"} for i in range(m)}
    )
    edges = []
    for i in range(m):
        for s, t in ((f"in_{i}", f"u_{i}"), (f"u_{i}", "hub"), ("hub", f"w_{i}"), (f"w_{i}", f"out_{i}")):
            edges.append({"source": s, "target": t, "id": f"{s}->{t}", "relations": [f"{s}->{t}"],
                          "counts": {"calls": 1}, "status": "confirmed", "evidence": []})
    assert set(app_view._junctions(edges, frames)) == {"hub"}
    shown, projected, _, lost = app_view._filter(nodes, edges, frames, {}, ["logico"], "hide")
    assert shown["hub"]["dim"] and not lost
    assert len(projected) == 2 * m
