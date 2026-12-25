"""The investigation subgraph of `docs/specs/proposed/uncertain-paths.md`: `flows.investigate` crosses what
`flows.trace` stops at, cheapest first, and leaves `trace` as it was."""
import unittest

from daodan.core import flows


def call(source, target, **facts):
    return {"from": source, "to": target, "type": "chiama", "site": f"{source.split('::')[0]}:1", **facts}


def ends(flow):
    return {(edge["from"], edge["to"]): edge["uncertain_steps"] for edge in flow["edges"]}


class InvestigateTest(unittest.TestCase):
    def test_a_conflict_is_crossed_at_one_uncertain_step_even_where_a_run_saw_it(self):
        links = {"gaps": [], "edges": [
            call("a.py::pay", "a.py::euro", conflict=True, confidence="observed"),
            call("a.py::pay", "a.py::crypto", conflict=True),
            call("a.py::crypto", "a.py::wallet"),
        ]}
        flow = flows.investigate(links, "a.py::pay")
        self.assertEqual(ends(flow), {("a.py::pay", "a.py::euro"): 1, ("a.py::pay", "a.py::crypto"): 1,
                                      ("a.py::crypto", "a.py::wallet"): 1})
        self.assertEqual({edge["uncertain"] for edge in flow["edges"][:2]}, {"conflicting destinations at the same call site"})
        self.assertNotIn("uncertain", flow["edges"][2])
        self.assertEqual(flow["nodes"], ["a.py::crypto", "a.py::euro", "a.py::pay", "a.py::wallet"])
        trace = flows.trace(links, "a.py::pay", "from")
        self.assertEqual((trace["nodes"], trace["complete"]), (["a.py::pay"], False))

    def test_the_candidates_of_a_tied_route_are_links_and_a_gap_without_them_ends_the_branch(self):
        links = {"edges": [call("web.ts::send", "api.py::create_order"), call("web.ts::send", "web.ts::retry")], "gaps": [
            {"site": "api.py:9", "symbol": "api.py::create_order", "reason": "route POST /orders: several handlers",
             "candidates": ["api.py::queue_order", "api.py::store_order"]},
            {"site": "web.ts:4", "symbol": "web.ts::retry", "reason": "route GET /x: no handler"},
        ]}
        flow = flows.investigate(links, "web.ts::send")
        candidates = [edge for edge in flow["edges"] if edge.get("candidate")]
        self.assertEqual([(edge["to"], edge["uncertain_steps"], edge["uncertain"]) for edge in candidates],
                         [("api.py::queue_order", 1, "route POST /orders: several handlers"),
                          ("api.py::store_order", 1, "route POST /orders: several handlers")])
        self.assertEqual(len(flow["gaps"]), 2)
        self.assertNotIn("web.ts::retry", {edge["from"] for edge in flow["edges"]})

    def test_two_calls_that_leave_the_same_candidate_open_are_two_links(self):
        gap = {"symbol": "a.py::f", "reason": "call to run: undecided destination", "candidates": ["b.py::run"]}
        links = {"edges": [], "gaps": [], "undecided": [
            {**gap, "site": "a.py:2"}, {**gap, "site": "a.py:9"}, {**gap, "site": "a.py:9", "reason": "seen in a run"}]}
        self.assertEqual([(edge["site"], edge["to"]) for edge in flows.investigate(links, "a.py::f")["edges"]],
                         [("a.py:2", "b.py::run"), ("a.py:9", "b.py::run")])

    def test_the_budget_keeps_the_cheapest_links_and_reports_the_cut(self):
        links = {"gaps": [], "edges": [
            call("a.py::f", "a.py::maybe", conflict=True), call("a.py::f", "a.py::g"), call("a.py::g", "a.py::h"),
        ]}
        flow = flows.investigate(links, "a.py::f", max_edges=2)
        self.assertEqual(ends(flow), {("a.py::f", "a.py::g"): 0, ("a.py::g", "a.py::h"): 0})
        self.assertEqual((flow["stopped"], flow["cut"], flow["stopped_at"]["to"]), ("budget", 1, "a.py::maybe"))
        self.assertNotIn("a.py::maybe", flow["nodes"])

    def test_an_alternative_to_a_node_reached_for_free_stays(self):
        links = {"gaps": [], "edges": [
            call("a.py::f", "a.py::g", conflict=True), call("a.py::f", "a.py::h"), call("a.py::h", "a.py::g"),
            call("a.py::g", "a.py::end"),
        ]}
        self.assertEqual(ends(flows.investigate(links, "a.py::f")), {
            ("a.py::f", "a.py::h"): 0, ("a.py::h", "a.py::g"): 0, ("a.py::g", "a.py::end"): 0, ("a.py::f", "a.py::g"): 1})

    def test_a_store_reader_ends_its_path_until_a_call_reaches_it(self):
        links = {"gaps": [], "edges": [
            {"from": "a.py::save", "to": "store:orders", "type": "scrive", "site": "a.py:2"},
            {"from": "store:orders", "to": "b.py::report", "type": "legge", "site": "b.py:3"},
            call("b.py::report", "b.py::mail"),
            call("a.py::save", "b.py::report", conflict=True),
        ]}
        self.assertEqual(ends(flows.investigate(links, "a.py::save")), {
            ("a.py::save", "store:orders"): 0, ("store:orders", "b.py::report"): 0,
            ("a.py::save", "b.py::report"): 1, ("b.py::report", "b.py::mail"): 1})

    def test_a_static_and_an_observed_gap_of_one_call_give_each_candidate_once(self):
        gap = {"site": "web.ts:2", "symbol": "web.ts::send", "candidates": ["api.py::a", "api.py::b"]}
        links = {"edges": [], "gaps": [{**gap, "reason": "route POST /x: several handlers"},
                                       {**gap, "reason": "observed route POST /x: several handlers",
                                        "origin": "osservato", "confidence": "observed"}]}
        flow = flows.investigate(links, "web.ts::send")
        self.assertEqual([edge["to"] for edge in flow["edges"]], ["api.py::a", "api.py::b"])
        self.assertEqual(flow["schema"], flows.INVESTIGATION_SCHEMA)
        self.assertNotIn("complete", flow)

    def test_the_boundary_lists_only_links_of_nodes_the_budget_keeps(self):
        links = {"gaps": [], "edges": [
            call("app/a.py::f", "app/a.py::g"), call("app/a.py::f", "app/a.py::maybe", conflict=True),
            call("app/a.py::g", "lib/x.py::kept"), call("app/a.py::maybe", "lib/x.py::dropped"),
        ]}
        whole = flows.investigate(links, "app/a.py::f", boundary=["app"])
        self.assertEqual([edge["to"] for edge in whole["outside_boundary"]], ["lib/x.py::kept", "lib/x.py::dropped"])
        cut = flows.investigate(links, "app/a.py::f", boundary=["app"], max_edges=1)
        self.assertEqual(([edge["to"] for edge in cut["edges"]], cut["cut"]), (["app/a.py::g"], 1))
        self.assertEqual([edge["to"] for edge in cut["outside_boundary"]], ["lib/x.py::kept"])

    def test_to_follows_where_the_data_comes_from_across_a_conflict(self):
        links = {"gaps": [], "edges": [
            {"from": "store:orders", "to": "b.py::show", "type": "legge", "site": "b.py:1"},
            {"from": "a.py::save", "to": "store:orders", "type": "scrive", "site": "a.py:2"},
            call("a.py::save", "a.py::audit", conflict=True),
        ]}
        flow = flows.investigate(links, "b.py::show", "to")
        self.assertEqual(ends(flow), {("store:orders", "b.py::show"): 0, ("a.py::save", "store:orders"): 0,
                                      ("a.py::save", "a.py::audit"): 1})


if __name__ == "__main__":
    unittest.main()
