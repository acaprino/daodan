"""Levels of a flow of the system map, on the flow-model fixture."""

import copy
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_codebase_map_system_map import TEST_MAP, fixture  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import system_levels  # noqa: E402
from daodan.core import system_map  # noqa: E402

PAY = "Pagare un ordine"


def names(view) -> set[str]:
    return {n["name"] for n in view["nodes"]}


def arrow_states(view) -> set[tuple]:
    return {(a["from"], a["to"], a["status"]) for a in view["arrows"]}


class LevelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture(cls)
        system_map.record(cls.manifest, cls.rules, TEST_MAP)
        cls.m = system_map.load(cls.manifest, cls.rules)
        cls.links = flows.cached_links(cls.manifest, cls.rules)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, True)

    def view(self, levels, flow=PAY, links=None):
        return system_levels.view(self.m, flow, levels, links)

    def test_each_level_shows_its_node_types(self):
        self.assertEqual(names(self.view(["persone"])), {"Cliente", "Checkout", "Badge pagamento"})
        self.assertEqual(names(self.view(["dati"])), {"Pagamento"})
        self.assertEqual(self.view(["persone"], "pagare-un-ordine"), self.view(["persone"]))

    def test_an_arrow_keeps_its_state_and_proof(self):
        people = self.view(["persone"])
        self.assertIn(("Checkout", "Badge pagamento", "proved"), arrow_states(people))
        self.assertIn(("Cliente", "Checkout", "declared"), arrow_states(people))
        kept = next(a for a in people["arrows"] if (a["from"], a["to"]) == ("Checkout", "Badge pagamento"))
        self.assertEqual(kept["via"], ["web state/payment"])
        self.assertTrue(kept["proof"])

    def test_infrastructure_puts_a_node_on_what_it_runs_on(self):
        infra = self.view(["fisico"])
        with self.assertRaisesRegex(ValueError, "'infrastruttura' ora si chiama 'fisico'"):
            self.view(["infrastruttura"])
        with self.assertRaisesRegex(ValueError, "'funzioni' ora si chiama 'logico'"):
            self.view(["funzioni"])
        self.assertIn(("Server shop", "Stripe", "declared"), arrow_states(infra))
        self.assertIn("API pagamenti", next(a for a in infra["arrows"] if a["from"] == "Server shop")["through"])

    def test_a_refused_step_is_a_gap_never_an_arrow(self):
        broken = copy.deepcopy(self.m)
        flow = next(f for f in broken["flows"] if f["name"] == PAY)
        for arrow in flow["arrows"]:
            if (arrow["from"], arrow["to"]) in {("API pagamenti", "Stripe"), ("Cliente", "Checkout")}:
                arrow["status"] = "refused"
        infra = system_levels.view(broken, PAY, ["fisico"])
        self.assertEqual(infra["arrows"], [])
        self.assertIn("refused", infra["gaps"][0]["reason"])
        people = system_levels.view(broken, PAY, ["persone"])
        self.assertNotIn(("Cliente", "Checkout"), {(a["from"], a["to"]) for a in people["arrows"]})
        self.assertIn(("Cliente", "Checkout"), {(g["from"], g["to"]) for g in people["gaps"]})

    def test_repeated_alternatives_do_not_cut_off_the_other_end_of_the_flow(self):
        expanded = copy.deepcopy(self.m)
        flow = next(f for f in expanded["flows"] if f["name"] == PAY)
        flow["arrows"] *= 2100
        assert system_levels.view(expanded, PAY, ["persone"]) == self.view(["persone"])

    def test_an_external_node_with_a_registry_logo_carries_its_mark(self):
        marked = system_levels.service_registry.marked()
        plain = next(e["id"] for e in system_levels.service_registry.load()["entries"] if e["id"] not in marked)
        changed = copy.deepcopy(self.m)
        for record in changed["nodes"]:
            record.update({"Stripe": {"registry": "stripe"}, "Server shop": {"registry": plain}}.get(record["name"], {}))
        shown = {n["name"]: n for n in system_levels.view(changed, PAY, ["persone", "fisico"])["nodes"]}
        self.assertIn("stripe", marked)
        self.assertEqual(shown["Stripe"]["mark"], "stripe")
        self.assertNotIn("mark", shown["Server shop"])
        self.assertNotIn("mark", shown["Checkout"])

    def test_code_shows_files_from_the_links(self):
        code = self.view(["codice"], links=self.links)
        self.assertIn("server/payments.py", names(code))
        self.assertIn(("server/payments.py", "server/gateway.py", "proved"), arrow_states(code))
        self.assertFalse(any("::" in name for name in names(code)))
        with self.assertRaisesRegex(ValueError, "links"):
            self.view(["codice"])

    def test_two_copies_of_an_entity_are_a_gap_not_an_arrow(self):
        mixed = self.view(["persone", "logico"])
        self.assertNotIn(("API pagamenti", "Badge pagamento"), {(a["from"], a["to"]) for a in mixed["arrows"]})
        gap = next(g for g in mixed["gaps"] if (g["from"], g["to"]) == ("API pagamenti", "Badge pagamento"))
        self.assertIn("db/payments", gap["reason"])
        self.assertIn("web state/payment", gap["reason"])
        self.assertEqual(gap["through"], ["Pagamento"])

    def test_a_flow_exists_at_the_levels_where_it_has_nodes(self):
        self.assertEqual(self.view(["persone"], "Riprova dei pagamenti")["absent"], ["persone"])
        everything = self.view(list(system_levels.NATURES), links=self.links)
        self.assertEqual((everything["flow_status"], everything["fresh"]), ("incomplete", False))
        self.assertTrue(everything["reason"])
        self.assertTrue(everything["nodes"][0]["also"])
        badge = next(n for n in everything["nodes"] if n["name"] == "Badge pagamento")
        self.assertEqual(badge["also"], {"codice": ["web/badge.ts"]})
        with self.assertRaisesRegex(ValueError, "no level 'physical': levels are one or more of persone, logico"):
            self.view(["physical"])

    def test_the_home_level_of_the_new_types_and_of_a_queue(self):
        homes = {kind: system_levels._natures({"type": kind, "position": "internal"})
                 for kind in ("filesystem", "coda", "applicazione", "lavoro a orario")}
        self.assertEqual(homes, {"filesystem": ["fisico"], "coda": ["fisico"],
                                 "applicazione": ["persone"], "lavoro a orario": ["logico"]})
        self.assertEqual(system_levels._natures({"type": "gateway", "position": "external"}), ["logico", "fisico"])

    def test_inside_a_node(self):
        opened = system_levels.inside(self.m, "Pagamento", self.links)
        self.assertEqual({r["id"] for r in opened["members"]}, {"store:db/payments", "store:web state/payment"})
        self.assertEqual(opened["relations"], [])
        self.assertIn("db/payments", opened["gaps"][0]["reason"])
        written = next(r for r in opened["members"] if r["id"] == "store:db/payments")
        self.assertEqual(written["writes"], ["server/payments.py::charge_order"])
        self.assertEqual(system_levels.inside(self.m, "Stripe")["detail"], "none")
        checkout = system_levels.inside(self.m, "checkout", self.links)
        self.assertEqual((checkout["detail"], [r["id"] for r in checkout["members"]]), ("available", ["web/checkout.ts"]))
        self.assertTrue(checkout["relations"])

    def test_declared_citations_cohosted_refusals_entity_splits_and_transitive_on_at_fisico(self):
        doc = {
            "nodes": [
                {"name": "Browser", "type": "dispositivo", "position": "external", "members": [], "on": [], "files": []},
                {"name": "GatewaySvc", "type": "gateway", "position": "internal", "members": ["g.py"], "on": ["AppPod"], "files": ["g.py"]},
                {"name": "PaySvc", "type": "servizio o API", "position": "internal", "members": ["p.py"], "on": ["AppPod"], "files": ["p.py"]},
                {"name": "AppPod", "type": "container", "position": "internal", "members": ["Dockerfile"], "on": ["NodeVM"], "files": ["Dockerfile"]},
                {"name": "NodeVM", "type": "dispositivo", "position": "external", "members": [], "on": [], "files": []},
                {"name": "Ordine", "type": "entità", "position": "internal", "members": ["store:s1", "store:s2"], "on": ["PgDB"], "files": []},
                {"name": "PgDB", "type": "database", "position": "external", "members": [], "on": [], "files": []},
                {"name": "Stripe", "type": "servizio o API", "position": "external", "members": [], "on": [], "files": []},
            ],
            "flows": [
                {
                    "id": "f-refused", "name": "Pagare", "status": "incomplete", "fresh": True,
                    "nodes": ["Browser", "GatewaySvc", "PaySvc", "AppPod", "Stripe"],
                    "arrows": [
                        {"from": "Browser", "to": "GatewaySvc", "data": "req", "status": "declared",
                         "asserts": ["chiama"], "via": [], "proof": [], "cite": "g.py:1"},
                        {"from": "GatewaySvc", "to": "PaySvc", "data": "call", "status": "refused", "reason": "no link"},
                        {"from": "PaySvc", "to": "Stripe", "data": "charge", "status": "declared",
                         "asserts": ["chiama"], "via": [], "proof": [], "cite": "p.py:2"},
                    ],
                },
                {
                    "id": "f-entity", "name": "Salvare", "status": "accepted", "fresh": True,
                    "nodes": ["Browser", "GatewaySvc", "Ordine", "PaySvc", "Stripe"],
                    "arrows": [
                        {"from": "Browser", "to": "GatewaySvc", "data": "req", "status": "declared",
                         "asserts": ["chiama"], "via": [], "proof": [], "cite": "g.py:1"},
                        {"from": "GatewaySvc", "to": "Ordine", "data": "w", "status": "proved",
                         "asserts": ["scrive"], "via": ["s1"], "proof": [{"site": "g.py:3"}]},
                        {"from": "Ordine", "to": "PaySvc", "data": "r", "status": "proved",
                         "asserts": ["legge"], "via": ["s2"], "proof": [{"site": "p.py:4"}]},
                    ],
                },
            ],
        }
        full = system_levels.view(doc, "Pagare", ["persone", "logico", "fisico"])
        self.assertEqual(full["arrows"][0].get("cite"), "g.py:1")

        fisico_refused = system_levels.view(doc, "Pagare", ["fisico"])
        self.assertTrue(any("GatewaySvc -> PaySvc is refused" in g["reason"] for g in fisico_refused["gaps"]))

        fisico_entity = system_levels.view(doc, "Salvare", ["fisico"])
        self.assertTrue(any("s1 is written and s2 is read" in g["reason"] for g in fisico_entity["gaps"]))

        two_hop = copy.deepcopy(doc)
        for node in two_hop["nodes"]:
            if node["name"] == "AppPod":
                node["type"] = "servizio o API"
        two_hop["flows"][0]["arrows"][1].update(status="proved", proof=[{"site": "g.py:2"}])
        two_hop["flows"][0]["nodes"] = ["Browser", "GatewaySvc", "PaySvc", "AppPod", "NodeVM", "Stripe"]
        order_a = system_levels.view(two_hop, "Pagare", ["fisico"])
        two_hop["flows"][0]["nodes"] = ["Browser", "AppPod", "GatewaySvc", "PaySvc", "NodeVM", "Stripe"]
        order_b = system_levels.view(two_hop, "Pagare", ["fisico"])
        self.assertEqual(order_a, order_b)
        self.assertIn(("Browser", "NodeVM", "declared"), arrow_states(order_a))
        self.assertIn(("NodeVM", "Stripe", "declared"), arrow_states(order_a))


if __name__ == "__main__":
    unittest.main()
