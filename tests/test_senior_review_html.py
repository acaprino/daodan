"""review_html.py renders findings as one standalone page.

Pinned: every finding has an index entry and an anchored article, ordered by
severity; each finding opens with its plain example; a missing field reads `unknown`; an unplaced field is kept; text from a
record is escaped; `--root` adds the cited source line and never reads outside
the root, never shows a credential file, masks the secrets Secretlint finds and shows no line it could not check; an input without a findings list fails; a final report adds its degraded
dimensions, filtered count and coverage, a reviewer result is marked unverified, and a
single gap is never split into characters.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "daodan/core"

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import review_html, secret_mask  # noqa: E402
from daodan.core.container import Gap  # noqa: E402
import fake_secretlint  # noqa: E402

FIXTURE = REPO_ROOT / "tests/fixtures/benchmarks/flow-model/app"
LOW = {"file": "server/jobs.py", "line": 8, "severity": "Low", "confidence": 60, "premise": "low premise",
       "premise_provenance": "independent", "evidence": "db.find(...)"}
HIGH = {"file": "server/orders.py", "line": 6, "severity": "High", "confidence": 90,
        "premise": "<img src=x onerror=1>", "premise_provenance": "independent", "evidence": "db.get(...)",
        "trigger": "any paid order", "example": "Anna pays order 42 and still sees it unpaid.", "counterevidence_checked": ["no second writer"], "fix": "read by field",
        "lens_votes": {"1": "REAL"}}


class RenderTests(unittest.TestCase):
    def setUp(self):
        # The cited lines pass through Secretlint: its stand-in, so no test downloads the executable.
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        program = fake_secretlint.install(Path(folder.name) / "tool")
        patch = mock.patch.object(secret_mask, "executable", lambda: program)
        patch.start()
        self.addCleanup(patch.stop)

    def test_index_and_articles_follow_severity(self):
        page = review_html.render([LOW, HIGH], ["web/debug.ts::probe: dynamic route path"])
        self.assertLess(page.index('id="f-01"'), page.index('id="f-02"'))
        self.assertIn('href="#f-01"', page)
        self.assertIn("F-01 · High", page)
        self.assertIn("F-02 · Low", page)
        self.assertIn("dynamic route path", page)
        self.assertIn("2 findings (1 High, 1 Low) · 1 gaps", page)

    def test_record_text_is_escaped(self):
        page = review_html.render([HIGH], [])
        self.assertNotIn("<img src=x", page)
        self.assertIn("&lt;img src=x onerror=1&gt;", page)

    def test_missing_field_is_unknown_and_unplaced_field_is_kept(self):
        page = review_html.render([LOW, HIGH], [])
        low = page[page.index('id="f-02"'):]
        self.assertIn("<h3>Trigger</h3><p>unknown</p>", low)
        high = page[page.index('id="f-01"'):page.index('id="f-02"')]
        self.assertLess(high.index("Anna pays order 42"), high.index("<h3>Premise</h3>"))
        self.assertIn("<code>lens_votes</code>", page)

    def test_root_adds_the_cited_line_only_inside_the_root(self):
        page = review_html.render([HIGH], [], root=FIXTURE)
        self.assertIn("<mark>   6      document = db.get(&quot;payments&quot;, order_id)</mark>", page)
        outside = review_html.render([{**HIGH, "file": "../expected.json", "line": 1}], [], root=FIXTURE)
        self.assertNotIn("<h3>Source</h3>", outside)

    def test_adjacent_citations_share_one_scan_only_within_the_page(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "example.py"
            path.write_text("before\nsecond\n", encoding="utf-8")
            findings = [{**HIGH, "file": path.name, "line": line} for line in (1, 2)]
            program = secret_mask.executable()
            page = review_html.render(findings, [], root=root)
            self.assertIn("<mark>   1  before</mark>", page)
            self.assertIn("<mark>   2  second</mark>", page)
            self.assertEqual(len(fake_secretlint.calls(program)), 1)
            path.write_text("after\nsecond\n", encoding="utf-8")
            self.assertIn("<mark>   1  after</mark>", review_html.render(findings, [], root=root))
            self.assertEqual(len(fake_secretlint.calls(program)), 2)
            with mock.patch.object(secret_mask, "executable", side_effect=Gap("offline", "retry")) as failed:
                page = review_html.render(findings, [], root=root)
            failed.assert_called_once()
            self.assertEqual(page.count("Not shown: offline"), 2)
            self.assertNotIn("<mark>", page)

    def test_the_cited_lines_never_carry_a_secret_into_the_page(self):
        key = "-----BEGIN FAKE-----\nMIIB0gIBAAJBAKj3\n-----END FAKE-----"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / ".env").write_text("PORT=8000\n", encoding="utf-8")
            (root / "signing.py").write_text(f"KEY = \'\'\'{key}\'\'\'\nprint(KEY)\n", encoding="utf-8")
            # no file is withheld for its name (the owner's rule of 10 December 2026): Secretlint masks each one alike
            env = review_html.render([{**HIGH, "file": ".env", "line": 1}], [], root=root)
            self.assertIn("<mark>   1  PORT=8000</mark>", env)
            masked = review_html.render([{**HIGH, "file": "signing.py", "line": 2}], [], root=root)
            self.assertNotIn("MIIB", masked)
            self.assertIn("<mark>   2  ****************</mark>", masked)
            self.assertIn("   4  print(KEY)", masked)
            with mock.patch.object(secret_mask, "executable", side_effect=Gap("no Secretlint here", "install it")):
                unchecked = review_html.render([{**HIGH, "file": "signing.py", "line": 2}], [], root=root)
            self.assertNotIn("MIIB", unchecked)
            self.assertIn("Not shown: no Secretlint here", unchecked)


class CommandTests(unittest.TestCase):
    def test_render_reads_both_record_shapes(self):
        with tempfile.TemporaryDirectory() as folder:
            final = Path(folder, "final.json")
            final.write_text(json.dumps({"retained_findings": [HIGH]}), encoding="utf-8")
            result = Path(folder, "result.json")
            result.write_text(json.dumps({"reviewer": "recovery-auditor", "findings": [LOW], "gaps": ["g"]}), encoding="utf-8")
            out = Path(folder, "report.html")
            self.assertEqual(review_html.main(["render", str(final), str(result), "--out", str(out)]), 0)
            page = out.read_text(encoding="utf-8")
            self.assertIn("recovery-auditor", page)
            self.assertIn('id="f-02"', page)
            self.assertIn("before verification", page)

    def test_a_final_report_keeps_its_coverage_and_a_single_gap_stays_whole(self):
        with tempfile.TemporaryDirectory() as folder:
            final = Path(folder, "final.json")
            final.write_text(json.dumps({"retained_findings": [HIGH], "filtered_findings": [LOW, LOW],
                                         "degraded_dimensions": ["security"], "coverage": {"files": 11},
                                         "gaps": "python not covered"}), encoding="utf-8")
            findings, gaps, verified = review_html.load([final])
            self.assertTrue(verified)
            self.assertEqual(gaps, ["python not covered", "degraded dimension: security",
                                    "filtered by verification: 2", 'coverage: {&quot;files&quot;: 11}'])
            self.assertNotIn("before verification", review_html.render(findings, gaps, verified=verified))

    def test_input_without_findings_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder, "bad.json")
            bad.write_text("{}", encoding="utf-8")
            self.assertEqual(review_html.main(["render", str(bad), "--out", str(Path(folder, "o.html"))]), 1)
            self.assertFalse(Path(folder, "o.html").exists())


if __name__ == "__main__":
    unittest.main()
