"""review_html.py renders findings as one standalone page.

Pinned: every finding has an index entry and an anchored article, ordered by
severity; each finding opens with its plain example; a missing field reads `unknown`; an unplaced field is kept; text from a
record is escaped, and masked where the secret check finds a secret, or `Not shown` when it cannot read it; `--root` adds the
cited source line and never reads outside the root, shows an environment file like any other, masks the secrets the check
finds and shows no line it could not check; an input without a findings list fails; a final report adds its degraded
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

FIXTURE = REPO_ROOT / "tests/fixtures/benchmarks/flow-model/app"
LOW = {"file": "server/jobs.py", "line": 8, "severity": "Low", "confidence": 60, "premise": "low premise",
       "premise_provenance": "independent", "evidence": "db.find(...)"}
HIGH = {"file": "server/orders.py", "line": 6, "severity": "High", "confidence": 90,
        "premise": "<img src=x onerror=1>", "premise_provenance": "independent", "evidence": "db.get(...)",
        "trigger": "any paid order", "example": "Anna pays order 42 and still sees it unpaid.", "counterevidence_checked": ["no second writer"], "fix": "read by field",
        "lens_votes": {"1": "REAL"}}


class RenderTests(unittest.TestCase):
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
            with mock.patch.object(secret_mask, "masked", wraps=secret_mask.masked) as scan:
                page = review_html.render(findings, [], root=root)
            # One scan of the cited file for both citations (the records' texts have their own, `checked_records`).
            self.assertEqual([call for call in scan.call_args_list if call.args[1] == path.name],
                             [mock.call("before\nsecond\n", path.name, secrets=set())])
            self.assertIn("<mark>   1  before</mark>", page)
            self.assertIn("<mark>   2  second</mark>", page)
            path.write_text("after\nsecond\n", encoding="utf-8")
            self.assertIn("<mark>   1  after</mark>", review_html.render(findings, [], root=root))
            with mock.patch.object(secret_mask, "_engine", side_effect=Gap("offline", "retry")) as failed:
                page = review_html.render(findings, [], root=root)
            self.assertEqual(failed.call_count, 2)  # one failed scan for both citations, then the records' scan
            self.assertEqual(page.count("Not shown: offline"), 2)
            self.assertNotIn("<mark>", page)

    def test_the_cited_lines_never_carry_a_secret_into_the_page(self):
        key = "ghp_" + "a1B2" * 9
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / ".env").write_text("PORT=8000\n", encoding="utf-8")
            (root / "signing.py").write_text(f"KEY = \'\'\'{key}\'\'\'\nprint(KEY)\n", encoding="utf-8")
            # no file is withheld for its name (the owner's rule of 10 December 2026): the secret check masks each one alike
            env = review_html.render([{**HIGH, "file": ".env", "line": 1}], [], root=root)
            self.assertIn("<mark>   1  PORT=8000</mark>", env)
            masked = review_html.render([{**HIGH, "file": "signing.py", "line": 2}], [], root=root)
            self.assertNotIn(key, masked)
            self.assertIn("   1  KEY = &#x27;&#x27;&#x27;" + "*" * len(key), masked)
            self.assertIn("<mark>   2  print(KEY)</mark>", masked)
            with mock.patch.object(secret_mask, "_engine", side_effect=Gap("no secret rules here", "build them")):
                unchecked = review_html.render([{**HIGH, "file": "signing.py", "line": 2}], [], root=root)
            self.assertNotIn(key, unchecked)
            self.assertIn("Not shown: no secret rules here", unchecked)

    def test_a_link_s_cited_lines_are_checked_under_its_name_and_the_name_of_the_file_it_is(self):
        """A rule can read a file for its name (an environment file's named settings): a `.env` that is a link to
        `settings.conf`, or the reverse, is checked under the name it is cited by and the name of the file it is."""
        from secret_formats import ALNUM, Draw

        draw = Draw("review-page-env-link")  # values built at run time, never operative
        values = {"DB_PASSWORD": draw.chars(ALNUM, 24), "POSTGRES_PASSWORD": draw.chars(ALNUM, 24),
                  "SECRET_KEY": draw.chars(ALNUM, 40)}
        text = "".join(f"{name}={value}\n" for name, value in values.items())
        self.assertEqual(secret_mask.masked(text, ".env")["found"], 3)  # the rules read these for the file's name
        self.assertEqual(secret_mask.masked(text, "settings.conf")["found"], 0)
        for real, link in (("settings.conf", ".env"), (".env", "settings.conf")):
            with self.subTest(link=f"{link} -> {real}"), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                (root / real).write_text(text, encoding="utf-8")
                (root / link).symlink_to(real)
                for number, value in enumerate(values.values(), 1):
                    page = review_html.render([{**HIGH, "file": link, "line": number}], [], root=root)
                    self.assertNotIn(value, page)
                    self.assertIn("*" * len(value) + "</mark>", page)

    def test_a_named_setting_the_cited_lines_mask_is_masked_where_a_record_quotes_it(self):
        """A rule that reads a file for its name (an environment file's or a Compose file's named settings) finds the
        value in the cited lines only: the page masks it there, and so wherever a reviewer's text, another finding or a
        gap quotes it, which the check of the records under one name does not read as a setting."""
        from secret_formats import ALNUM, Draw

        for name, setting, cited in ((".env", "DB_PASSWORD", 1), ("compose.yaml", "POSTGRES_PASSWORD", 4)):
            value = Draw(f"review-page-quoted/{name}").chars(ALNUM, 24)  # built at run time, never operative
            line = (f"{setting}={value}" if name == ".env"
                    else f"services:\n  db:\n    environment:\n      {setting}: {value}")
            quoted = line.splitlines()[-1].strip()
            self.assertEqual(secret_mask.masked(quoted, "tool-output.txt")["found"], 0)  # a setting for its file only
            with self.subTest(file=name), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                (root / name).write_text(line + "\n", encoding="utf-8")
                finding = {**HIGH, "file": name, "line": cited, "evidence": f"{name}:{cited} sets `{quoted}`",
                           "fix": f"Remove `{quoted}` and rotate it.", "counterevidence_checked": [f"no use of {value}"]}
                other = {**LOW, "evidence": f"the same password ({value}) in a test"}
                page = review_html.render([finding, other], [f"gap quoting {quoted}"], root=root)
                self.assertNotIn(value, page)
                self.assertIn("*" * len(value) + "</mark>", page)  # the cited line
                self.assertIn(f"sets `{quoted.replace(value, '*' * len(value))}`</pre>", page)  # its evidence
                self.assertGreaterEqual(page.count("*" * len(value)), 6)

    def test_the_reviewer_s_texts_and_the_gaps_never_carry_a_secret_into_the_page(self):
        """A reviewer quotes what it read (its evidence, its fix) and a tool's gap can quote a line: the page is a file a
        person shares, so each text goes through the secret check, as the cited lines do."""
        from secret_formats import BY_NAME

        token = BY_NAME["github-classic-pat"].value("review-page")  # built at run time, never operative
        quoted = {**HIGH, "file": f"keys/{token}.txt", "title": f"hard-coded {token}", "example": f"Anna reads {token}",
                  "evidence": f"app.py:1 TOKEN = '{token}'", "counterevidence_checked": [f"no rotation of {token}"],
                  "fix": f"rotate {token}", "lens_votes": {"quote": token}}
        page = review_html.render([quoted, LOW], [f"gap quoting {token}", f"coverage: {token}"])
        self.assertNotIn(token, page)
        self.assertGreaterEqual(page.count("*" * len(token)), 10)
        self.assertIn("Anna reads " + "*" * len(token), page)
        self.assertIn("low premise", page)  # a text without a secret is shown as written
        self.assertIn("2 findings (1 High, 1 Low) · 2 gaps", page)
        with self.subTest("a field name that holds a secret"):
            page = review_html.render([{**LOW, token: "named by the secret"}], [])
            self.assertNotIn(token, page)
            self.assertIn(review_html.NOT_SHOWN, page)
        with self.subTest("the check cannot read the records"):
            with mock.patch.object(secret_mask, "_engine", side_effect=Gap("no secret rules here", "build them")):
                page = review_html.render([quoted], [f"gap quoting {token}"])
            self.assertNotIn(token, page)
            self.assertNotIn("Anna reads", page)
            self.assertIn(f"<h3>Premise</h3><p>{review_html.NOT_SHOWN}</p>", page)
            self.assertIn("F-01 · High", page)  # the page still lists the finding, by its severity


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
            accounting = []
            findings, gaps, final = review_html.load([final], accounting=accounting)
            self.assertTrue(final)
            self.assertEqual(gaps, ["python not covered", {"degraded dimension": "security"}])
            self.assertEqual(accounting, [{"filtered by verification": 2, "coverage": {"files": 11}}])
            page = review_html.render(findings, gaps, verified=final, accounting=accounting)
            self.assertNotIn("before verification", page)
            self.assertIn("2 gaps", page)
            self.assertIn("filtered by verification", page)
            self.assertNotIn("&amp;quot;", page)

    def test_clean_report_and_private_totals_do_not_create_gaps(self):
        from secret_formats import BY_NAME
        token = BY_NAME["github-classic-pat"].value("coverage")
        with tempfile.TemporaryDirectory() as folder:
            final, out = Path(folder, "final.json"), Path(folder, "report.html")
            final.write_text(json.dumps({"retained_findings": [], "filtered_findings": [],
                                         "coverage": {"open": 0, "comment": f"<script>{token}"}}))
            with mock.patch("builtins.print") as printed:
                self.assertEqual(review_html.main(["render", str(final), "--out", str(out)]), 0)
            self.assertEqual(json.loads(printed.call_args.args[0])["gaps"], 0)
            page = out.read_text()
            self.assertIn("0 findings · 0 gaps", page)
            self.assertIn("filtered by verification</dt><dd>0", page)
            self.assertIn("&lt;script&gt;", page)
            self.assertNotIn(token, page)

    def test_member_gaps_are_visible_once_per_report(self):
        with tempfile.TemporaryDirectory() as folder:
            result = Path(folder, "result.json")
            gap = {"impact": "required", "path": "a.py", "reason": "missing", "remedy": "restore"}
            result.write_text(json.dumps({"findings": [], "gaps": [gap], "member_results": [
                {"gaps": [gap, "another check"]}]}))
            accounting = []
            _, gaps, _ = review_html.load([result], accounting=accounting)
            self.assertEqual(gaps, [gap, "another check"])
            page = review_html.render([], gaps, verified=False, accounting=accounting)
            self.assertIn("required checks remain open", page)
            self.assertIn("incomplete members", page)
            self.assertIn("remedy</dt><dd>restore", page)

    def test_input_without_findings_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder, "bad.json")
            bad.write_text("{}", encoding="utf-8")
            self.assertEqual(review_html.main(["render", str(bad), "--out", str(Path(folder, "o.html"))]), 1)
            self.assertFalse(Path(folder, "o.html").exists())


if __name__ == "__main__":
    unittest.main()
