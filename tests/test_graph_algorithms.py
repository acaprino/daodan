"""The shared graph algorithms, on small graphs whose answers are known by hand."""
from random import Random
import unittest

from daodan.core import graph_algorithms as algorithms


def successors(graph):
    return lambda node: graph.get(node, ())


class GraphAlgorithmsTest(unittest.TestCase):
    def test_reachable_includes_the_starts_and_follows_cycles_once(self):
        graph = {"a": ["b"], "b": ["c", "a"], "c": [], "d": ["a"]}
        self.assertEqual(algorithms.reachable(["a"], successors(graph)), {"a", "b", "c"})
        self.assertEqual(algorithms.reachable([], successors(graph)), set())
        self.assertEqual(algorithms.reachable(["missing"], successors(graph)), {"missing"})

    def test_breadth_first_search_gives_shortest_depth_and_parent_in_discovery_order(self):
        graph = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": ["e"]}
        found = algorithms.breadth_first_search(["a"], successors(graph))
        self.assertEqual(found, {"a": (0, None), "b": (1, "a"), "c": (1, "a"), "d": (2, "b"), "e": (3, "d")})
        self.assertEqual(list(found), ["a", "b", "c", "d", "e"])

    def test_breadth_first_search_stops_expanding_at_the_limit(self):
        graph = {"a": ["b"]}
        self.assertEqual(algorithms.breadth_first_search(["a"], graph.__getitem__, limit=1), {"a": (0, None), "b": (1, "a")})
        self.assertEqual(algorithms.breadth_first_search(["a"], successors(graph), limit=0), {"a": (0, None)})

    def test_breadth_first_search_to_a_goal_stops_at_discovery(self):
        graph = {"a": ["b", "c"], "b": ["d", "e"]}
        found = algorithms.breadth_first_search(["a"], graph.__getitem__, goal="d")
        self.assertEqual(found, {"a": (0, None), "b": (1, "a"), "c": (1, "a"), "d": (2, "b")})
        self.assertEqual(algorithms.breadth_first_search(["a", "b"], graph.__getitem__, goal="b"),
                         {"a": (0, None), "b": (0, None)})

    def test_breadth_first_search_from_several_starts_keeps_the_nearest(self):
        graph = {"a": ["x"], "x": ["y"], "b": ["y"]}
        found = algorithms.breadth_first_search(["a", "b"], successors(graph))
        self.assertEqual(found["y"], (1, "b"))

    def test_least_cost_with_costs_zero_and_one_gives_the_totals_of_a_zero_one_bfs(self):
        # a -0-> b -1-> d and a -1-> c -0-> d: d costs 1 either way; the cheaper of two parallel edges counts.
        edges = [("a", "b", 0), ("b", "d", 1), ("a", "c", 1), ("c", "d", 0), ("a", "e", 1), ("a", "e", 0), ("d", "a", 0)]
        totals = algorithms.least_cost(["a"], edges)
        self.assertEqual(totals, {"a": 0, "b": 0, "e": 0, "c": 1, "d": 1})
        self.assertEqual(list(totals.values()), sorted(totals.values()))
        self.assertEqual(algorithms.least_cost([], edges), {})
        self.assertEqual(algorithms.least_cost(["z"], edges), {"z": 0})

    def test_the_searches_answer_as_the_queues_they_replaced_did_on_random_graphs(self):
        # The callers moved onto these functions kept their own queue before: one that drops what it already
        # took when it takes it (the order of the Sass and Less import groups, of a Compose service's images),
        # and a pile for a plain closure. The order and the set must be the ones those loops gave.
        random = Random(0)
        for _ in range(300):
            nodes = list(range(random.randint(1, 9)))
            graph = {node: [random.choice(nodes) for _ in range(random.randint(0, 3))] for node in nodes}
            starts = random.sample(nodes, random.randint(1, len(nodes)))
            seen, queue = [], list(starts)
            while queue:
                current = queue.pop(0)
                if current not in seen:
                    seen.append(current)
                    queue += graph[current]
            self.assertEqual(list(algorithms.breadth_first_search(starts, graph.__getitem__)), seen)
            self.assertEqual(algorithms.reachable(starts, graph.__getitem__), set(seen))

    def test_strongly_connected_components_ignore_outside_edges_and_come_after_what_they_reach(self):
        graph = {"a": ["b"], "b": ["c"], "c": ["a", "d"], "d": ["e"], "e": ["d"], "f": ["f", "outside"], "g": []}
        self.assertEqual(algorithms.strongly_connected_components(graph, successors(graph)),
                         [["d", "e"], ["a", "b", "c"], ["f"], ["g"]])
        chain = {"top": ["middle"], "middle": ["bottom"], "bottom": []}
        self.assertEqual(algorithms.strongly_connected_components(chain, successors(chain)),
                         [["bottom"], ["middle"], ["top"]])
        self.assertEqual(algorithms.strongly_connected_components(["a", "b"], successors(graph)), [["b"], ["a"]])

    def test_reach_counts_are_the_sizes_of_what_each_node_reaches_through_cycles_and_shared_parts(self):
        graph = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": ["e"], "e": ["d"], "f": ["outside"], "g": []}
        self.assertEqual(algorithms.reach_counts(graph, successors(graph)),
                         {"a": 5, "b": 3, "c": 3, "d": 2, "e": 2, "f": 1, "g": 1})
        self.assertEqual(algorithms.reach_counts([], successors(graph)), {})
        random = Random(1)
        for _ in range(200):
            nodes = list(range(random.randint(1, 12)))
            graph = {node: [random.choice(nodes) for _ in range(random.randint(0, 3))] for node in nodes}
            self.assertEqual(algorithms.reach_counts(nodes, graph.__getitem__),
                             {node: len(algorithms.reachable([node], graph.__getitem__)) for node in nodes})

    def test_closure_unites_the_seeds_of_what_each_node_reaches_or_what_reaches_it(self):
        graph = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": ["e"], "e": ["d"], "f": ["outside"], "g": []}
        bits = {node: 1 << index for index, node in enumerate(sorted(graph))}
        self.assertEqual(algorithms.closure(graph, successors(graph), {"e"}.__contains__),
                         {"a": True, "b": True, "c": True, "d": True, "e": True, "f": False, "g": False})
        self.assertEqual(algorithms.closure(graph, successors(graph), bits.__getitem__, backward=True)["d"],
                         bits["a"] | bits["b"] | bits["c"] | bits["d"] | bits["e"])
        self.assertEqual(algorithms.closure([], successors(graph), bits.__getitem__), {})
        random = Random(2)
        for _ in range(200):
            nodes = list(range(random.randint(1, 12)))
            graph = {node: [random.choice(nodes) for _ in range(random.randint(0, 3))] for node in nodes}
            self.assertEqual(algorithms.closure(nodes, graph.__getitem__, lambda node: {node}),
                             {node: algorithms.reachable([node], graph.__getitem__) for node in nodes})

    def test_strongly_connected_components_survive_a_chain_deeper_than_the_recursion_limit(self):
        graph = {index: [index + 1] for index in range(5000)}
        graph[5000] = [0]
        self.assertEqual(algorithms.strongly_connected_components(graph, successors(graph)), [list(range(5001))])

    def test_pagerank_sums_to_one_and_ranks_the_most_imported_first(self):
        adjacency = {"a": ["hub"], "b": ["hub"], "c": ["hub"], "hub": []}
        ranks, converged, iterations = algorithms.pagerank(adjacency, damping=0.85, tolerance=1e-12, max_iterations=200)
        self.assertTrue(converged)
        self.assertGreater(iterations, 0)
        self.assertAlmostEqual(sum(ranks.values()), 1.0)
        self.assertEqual(max(ranks, key=ranks.get), "hub")
        self.assertAlmostEqual(ranks["a"], ranks["b"])

    def test_personalized_pagerank_restarts_only_on_the_weighted_nodes(self):
        adjacency = {"a": ["b"], "b": [], "x": ["y"], "y": []}
        ranks, _converged, _iterations = algorithms.pagerank(
            adjacency, damping=0.85, tolerance=1e-12, max_iterations=200, weights={"a": 1.0, "b": 0.0, "x": 0.0, "y": 0.0})
        self.assertEqual(ranks["x"], 0.0)
        self.assertEqual(ranks["y"], 0.0)
        self.assertAlmostEqual(ranks["a"] + ranks["b"], 1.0)

    def test_pagerank_of_no_nodes_is_empty_and_converged(self):
        self.assertEqual(algorithms.pagerank({}, damping=0.85, tolerance=1e-10, max_iterations=5), ({}, True, 0))

    def test_pagerank_reports_when_the_iterations_ran_out(self):
        _ranks, converged, iterations = algorithms.pagerank({"a": ["b"], "b": []}, damping=0.85, tolerance=1e-15, max_iterations=1)
        self.assertFalse(converged)
        self.assertEqual(iterations, 1)

    def test_strongly_connected_components_accept_mixed_hashable_node_types(self):
        graph = {"s": [0], 0: [1], 1: [0, ("end", 2)], ("end", 2): []}
        comps = algorithms.strongly_connected_components(graph, successors(graph))
        self.assertEqual(comps, [[("end", 2)], [0, 1], ["s"]])

    def test_lexicographical_topological_sort_breaks_ties_by_key(self):
        graph = {0: [2], 1: [2], 2: []}
        names = {0: ["z.py"], 1: ["a.py"], 2: ["m.py"]}
        self.assertEqual(
            algorithms.lexicographical_topological_sort(graph, graph.__getitem__, key=names.__getitem__),
            [1, 0, 2],
        )

    def test_condensation_reachability_propagates_visible_ends_across_hidden_layers_and_cycles(self):
        hidden_nodes = {"u1", "u2", "hub1", "hub2", "w1", "w2"}
        hidden_edges = [("u1", "hub1"), ("u2", "hub1"), ("hub1", "hub2"), ("hub2", "hub1"), ("hub2", "w1"), ("hub2", "w2")]
        vis_in, vis_out = algorithms.condensation_reachability(
            hidden_nodes,
            hidden_edges,
            {"u1": {"in1"}, "u2": {"in2"}},
            {"w1": {"out1"}, "w2": {"out2"}},
        )
        self.assertEqual(vis_in["hub1"], {"in1", "in2"})
        self.assertEqual(vis_out["hub1"], {"out1", "out2"})
        self.assertEqual(vis_in["u1"], {"in1"})
        self.assertEqual(vis_out["w2"], {"out2"})

    def test_disjoint_step_paths_rejects_bottleneck_and_extracts_uncrossed_witness(self):
        bottleneck = [("s", "x"), ("x", "p"), ("q", "x"), ("x", "t"), ("s2", "q"), ("p", "t2")]
        self.assertEqual(algorithms.disjoint_step_paths(bottleneck, "s", "p", "q", "t"), (False, None))
        disjoint = [("s", "a"), ("a", "p"), ("q", "b"), ("b", "t")]
        ok, paths = algorithms.disjoint_step_paths(disjoint, "s", "p", "q", "t")
        self.assertTrue(ok)
        self.assertEqual(paths, (["s", "a", "p"], ["q", "b", "t"]))

    def test_disjoint_step_paths_rejects_a_crossed_flow_when_both_halves_share_a_dominator(self):
        # s->x->t and q->p are disjoint (crossed), but s~>p and q~>t both need x: no aligned pair.
        crossed = [("s", "x"), ("x", "p"), ("x", "t"), ("q", "p"), ("q", "x")]
        self.assertEqual(algorithms.disjoint_step_paths(crossed, "s", "p", "q", "t"), (False, None))


if __name__ == "__main__":
    unittest.main()
