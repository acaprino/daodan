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
        graph = {"a": ["b"], "b": ["c"], "c": ["d"]}
        self.assertEqual(algorithms.breadth_first_search(["a"], successors(graph), limit=1), {"a": (0, None), "b": (1, "a")})
        self.assertEqual(algorithms.breadth_first_search(["a"], successors(graph), limit=0), {"a": (0, None)})

    def test_breadth_first_search_from_several_starts_keeps_the_nearest(self):
        graph = {"a": ["x"], "x": ["y"], "b": ["y"]}
        found = algorithms.breadth_first_search(["a", "b"], successors(graph))
        self.assertEqual(found["y"], (1, "b"))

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


if __name__ == "__main__":
    unittest.main()
