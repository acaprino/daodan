"""Contract of the frozen report. No checkout of an example or analyzer runtime required."""
import json
from pathlib import Path
import unittest


class CoverageReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path(__file__).with_name("matrix.json").read_bytes())
        cls.rows = {row["key"]: row for row in cls.data["matrix"]}

    def test_population_and_provenance(self):
        summary = self.data["summary"]
        rows = list(self.rows.values())
        self.assertEqual(len(rows), len(self.data["matrix"]))
        self.assertEqual(sum(r["registry"] for r in rows), summary["registry"])
        self.assertEqual(sum(bool(r["rule"]) for r in rows), summary["registrations"])
        self.assertEqual(sum(bool(r["registry"] and r.get("evidence")) for r in rows),
                         summary["registry_with_reference"])
        for r in rows:
            expected = set(r.get("evidence", {}))
            self.assertEqual(len(expected), r["projects"])
            self.assertTrue(expected <= self.data["projects"].keys())
            for case in r.get("hit_08", ()):
                self.assertIn(case, expected)
                self.assertIn("fixture_08", self.data["projects"][case])
                self.assertNotIn(case, r.get("absent_08", ()))

    def test_statuses_are_independent(self):
        self.assertEqual(self.rows["fabric"]["rule"]["kind"], "catalogueOnly")
        self.assertEqual(self.rows["cargo"]["rule"]["kind"], "sharedReaderIds")
        self.assertEqual(self.rows["pushover"]["rule"]["kind"], "mention_only")
        self.assertIsNone(self.rows["docker-compose"]["rule"])
        self.assertIn("independent_step4", self.rows["docker-compose"])
        self.assertIn("actual", self.rows["reactrouterdom"]["hit_08"])
        self.assertIn("normcap", self.rows["mkdocs"]["assigned_18"])
        self.assertNotIn("normcap", self.rows["mkdocs"]["evidence"])

    def test_review_order_and_controls(self):
        queue = [r for r in self.data["matrix"] if r["queue"] == "D03.2"]
        self.assertEqual([r["key"] for r in queue], self.data["D03.2"])
        self.assertEqual([r["score"] for r in queue], sorted((r["score"] for r in queue), reverse=True))
        for row in queue:
            self.assertTrue(row["projects"] and row["review"])
            for field in ("official", "positive", "negative"):
                self.assertTrue(row["signal"][field])


if __name__ == "__main__":
    unittest.main()
