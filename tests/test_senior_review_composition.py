"""composition.py binds a computed roster into jobs made of focused role files.

Pinned behaviours: the catalog is derived from catalog.toml and readable by
review_roster.py; a composition expands to leaf roles without copying prose;
digests are stable and change with a role file; uncovered required specialists
get their own job except in light, which folds them into its single job; an
identity absent from the catalog leaves the job unbound and the exit non-zero;
a cycle, a foreign candidate or a second light job is an error. A branch bind
states its selection: the reviewers Phase 1 chose replace the automatic roster and
its floor, source obligations stay, and a dispatch validates against that result.
A branch bind on content basis with `coverage` gives every perimeter file one cell
per planned reviewer and splits each default-scope job into groups under a byte budget.
It states its `map`: null withholds the map as a gap; a fresh change set of the run its
files came from lists that run's code-review documents on every discovery group job, and
a job that lists them in neither `read` nor `partial`, or whose documents changed since the
bind, closes none of its files.
"""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ROOT = REPO_ROOT / "daodan/review"  # the catalog, its roles and contracts
TAXONOMY_ROOT = REPO_ROOT / "plugins/senior-review/skills/defect-taxonomy/references"
SCRIPTS = REPO_ROOT / "daodan/core"

from daodan.core import composition  # noqa: E402
from daodan.core import review_roster  # noqa: E402

CANDIDATE = {"ref": "abc123", "snapshot": "snap-1"}


def roster(roles, shape="branch", required=(), scope_id="candidate"):
    return {
        "schema": composition.ROSTER_SCHEMA, "shape": shape, "roster": list(roles),
        "support": ["senior-review:premise-auditor"], "required_specialists": list(required),
        "jobs": [], "grounding": {"scope_id": scope_id, "candidate": CANDIDATE}, "gaps": [],
    }


BINDINGS = {"candidate": CANDIDATE, "knowledge_selection": "", "output_dir": ".team-review/jobs", "selection": "automatic"}


class CatalogTest(unittest.TestCase):
    def test_catalog_matches_catalog_toml_and_feeds_review_roster(self):
        catalog = composition.load_catalog(PLUGIN_ROOT)
        entries = {row["id"]: row for row in catalog["entries"]}
        self.assertEqual(len(entries), 85)
        self.assertEqual(entries["senior-review:accessibility-auditor"]["members"],
                         ["senior-review:accessible-navigation-auditor", "senior-review:accessible-perception-auditor",
                          "senior-review:ui-layering-auditor"])
        self.assertEqual(entries["senior-review:authorization-auditor"]["file"], "roles/authorization-auditor.md")
        for row in entries.values():
            if row["kind"] == "role":
                self.assertTrue((PLUGIN_ROOT / row["file"]).is_file(), row["id"])
        obligations = review_roster.specialist_obligations(
            ["senior-review:accessibility-auditor"], {"catalog": catalog, "candidate": CANDIDATE}, "s", 
            {"changed": []}, [])
        self.assertEqual([o["specialist_id"] for o in obligations],
                         entries["senior-review:accessibility-auditor"]["members"])

    def test_roles_and_taxonomy_references_have_no_orphans(self):
        catalog = composition.load_catalog(PLUGIN_ROOT)
        role_files = {row["file"] for row in catalog["entries"] if row["kind"] == "role"}
        disk_roles = {f"roles/{path.name}" for path in (PLUGIN_ROOT / "roles").glob("*.md")}
        self.assertEqual(disk_roles, role_files)
        referenced = set()
        for rel in sorted(role_files):
            text = (PLUGIN_ROOT / rel).read_text(encoding="utf-8")
            referenced.update(re.findall(r"defect-taxonomy/references/([a-z0-9-]+\.md)", text))
        taxonomy_files = {path.name for path in TAXONOMY_ROOT.glob("*.md")}
        self.assertEqual(referenced, taxonomy_files)


class BindTest(unittest.TestCase):
    def test_composition_expands_to_leaf_roles_with_hashes_only(self):
        prepared = composition.bind(roster(["senior-review:code-auditor"]), BINDINGS, PLUGIN_ROOT)
        self.assertEqual(len(prepared["jobs"]), 1)
        job = prepared["jobs"][0]
        self.assertEqual(job["status"], "bound")
        self.assertEqual(len(job["specialist_ids"]), 27)
        self.assertNotIn("senior-review:security-auditor", job["specialist_ids"])
        self.assertIn("senior-review:authorization-auditor", job["specialist_ids"])
        self.assertEqual(set(job["source_bindings"]), set(job["specialist_ids"]))
        self.assertEqual(job["output_path"], ".team-review/jobs/job-01.md")
        self.assertEqual(prepared["common"]["path"], composition.COMMON.as_posix())
        text = json.dumps(prepared)
        self.assertNotIn("Causal checks", text)
        self.assertNotIn("Mandate", text)

    def test_digest_is_stable_and_tracks_role_content(self):
        first = composition.bind(roster(["senior-review:accessibility-auditor"]), BINDINGS, PLUGIN_ROOT)
        second = composition.bind(roster(["senior-review:accessibility-auditor"]), BINDINGS, PLUGIN_ROOT)
        self.assertEqual(first["jobs"][0]["body_sha256"], second["jobs"][0]["body_sha256"])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "roles").mkdir()
            (root / composition.COMMON).parent.mkdir(parents=True, exist_ok=True)
            (root / composition.COMMON).write_text("common\n", encoding="utf-8")
            (root / "catalog.toml").write_text(
                'name = "senior-review"\n[components]\nroles = ["a", "b", "pair"]\n'
                '[reviewers.compositions.pair]\nmembers = ["senior-review:a", "senior-review:b"]\n', encoding="utf-8")
            (root / "roles/a.md").write_text("A\n", encoding="utf-8")
            (root / "roles/b.md").write_text("B\n", encoding="utf-8")
            before = composition.bind(roster(["senior-review:pair"]), BINDINGS, root)["jobs"][0]["body_sha256"]
            (root / "roles/b.md").write_text("B changed\n", encoding="utf-8")
            after = composition.bind(roster(["senior-review:pair"]), BINDINGS, root)["jobs"][0]["body_sha256"]
        self.assertNotEqual(before, after)

    def test_required_specialists_uncovered_get_their_own_job(self):
        required = [{"specialist_id": "senior-review:accessibility-auditor", "scope_id": "candidate", "evidence": ["x"]},
                    {"specialist_id": "senior-review:authorization-auditor", "scope_id": "candidate", "evidence": ["x"]}]
        prepared = composition.bind(roster(["senior-review:security-auditor"], required=required), BINDINGS, PLUGIN_ROOT)
        roles = [job["role"] for job in prepared["jobs"]]
        self.assertEqual(roles, ["senior-review:security-auditor", "senior-review:accessibility-auditor"])
        self.assertEqual([job["job_id"] for job in prepared["jobs"]], ["job-01", "job-02"])

    def test_light_folds_required_specialists_into_its_single_job(self):
        required = [{"specialist_id": "senior-review:ui-race-auditor", "scope_id": "candidate", "evidence": ["x"]}]
        prepared = composition.bind(roster(["senior-review:code-auditor"], shape="light", required=required), BINDINGS, PLUGIN_ROOT)
        self.assertEqual(len(prepared["jobs"]), 1)
        self.assertIn("senior-review:ui-race-auditor", prepared["jobs"][0]["specialist_ids"])

    def test_security_case_owners_reach_the_bound_job(self):
        # Replay the paths only. Recognition of the case facts requires a separate reviewer.
        cases = json.loads((REPO_ROOT / "tests/fixtures/review-security.json").read_text(encoding="utf-8"))
        self.assertTrue(cases)
        context = {"candidate": CANDIDATE, "catalog": composition.load_catalog(PLUGIN_ROOT)}
        code = "senior-review:code-auditor"
        identity = "senior-review:identity-transition-auditor"
        for shape, selection in (("branch", "automatic"), ("branch", [code]), ("light", "automatic")):
            for case in cases:
                path = case["path"]
                owner = f"senior-review:{case['owner']}-auditor"
                with self.subTest(path=path, shape=shape, selection=selection):
                    diff = f"--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n-old\n+new\n"
                    computed = review_roster.compute(shape, diff, None, None, False, context=context)
                    jobs = composition.bind(computed, {**BINDINGS, "selection": selection}, PLUGIN_ROOT)["jobs"]
                    assigned = [job for job in jobs if owner in job["specialist_ids"]]
                    self.assertEqual(len(assigned), 1)
                    self.assertEqual(assigned[0]["status"], "bound")
                    self.assertEqual(assigned[0]["scope_id"], "candidate")
                    self.assertIn(owner, assigned[0]["source_bindings"])
                    if owner != identity:
                        self.assertFalse(any(identity in job["specialist_ids"] for job in jobs))
                    if shape == "light":
                        self.assertEqual([job["role"] for job in jobs], [code])
                    elif owner == identity:
                        self.assertEqual(assigned[0]["role"], identity)

    def test_light_with_two_roster_roles_is_an_error(self):
        with self.assertRaises(ValueError):
            composition.bind(roster(["senior-review:code-auditor", "senior-review:ui-race-auditor"], shape="light"),
                             BINDINGS, PLUGIN_ROOT)

    def test_unknown_identity_leaves_job_unbound_with_gap(self):
        prepared = composition.bind(roster(["senior-review:security-auditor", "nobody:test-auditor"]), BINDINGS, PLUGIN_ROOT)
        statuses = {job["role"]: job["status"] for job in prepared["jobs"]}
        self.assertEqual(statuses["nobody:test-auditor"], "unbound")
        self.assertEqual(statuses["senior-review:security-auditor"], "bound")
        self.assertTrue(any("nobody:test-auditor" in gap for gap in prepared["gaps"]))

    def test_candidate_mismatch_and_cycle_are_errors(self):
        with self.assertRaises(ValueError):
            composition.bind(roster(["senior-review:code-auditor"]), {**BINDINGS, "candidate": {"ref": "other"}}, PLUGIN_ROOT)
        entries = {"senior-review:x": {"id": "senior-review:x", "kind": "composition", "members": ["senior-review:y"]},
                   "senior-review:y": {"id": "senior-review:y", "kind": "composition", "members": ["senior-review:x"]}}
        with self.assertRaises(ValueError):
            composition.leaf_roles("senior-review:x", entries)

    def test_overlapping_compositions_deduplicate_leaf_specialists(self):
        roles = [
            "senior-review:code-auditor",
            "senior-review:performance-auditor",
            "senior-review:operability-auditor",
            "senior-review:cleanup-auditor",
            "senior-review:dependency-auditor",
            "senior-review:tauri-auditor",
        ]
        prepared = composition.bind(roster(roles), BINDINGS, PLUGIN_ROOT)
        by_role = {job["role"]: job["specialist_ids"] for job in prepared["jobs"]}
        all_leaves = [member for members in by_role.values() for member in members]
        self.assertEqual(len(all_leaves), len(set(all_leaves)))
        for leaf in ("senior-review:algorithmic-cost-auditor", "senior-review:resource-lifecycle-auditor",
                     "senior-review:capacity-quota-auditor"):
            self.assertIn(leaf, by_role["senior-review:performance-auditor"])
            self.assertNotIn(leaf, by_role["senior-review:code-auditor"])
        self.assertIn("senior-review:dependency-usage-auditor", by_role["senior-review:dependency-auditor"])
        self.assertNotIn("senior-review:dependency-usage-auditor", by_role["senior-review:cleanup-auditor"])
        # Full-scope operability outranks stack-only tauri for shared build-pruning-auditor.
        self.assertIn("senior-review:build-pruning-auditor", by_role["senior-review:operability-auditor"])
        self.assertNotIn("senior-review:build-pruning-auditor", by_role["senior-review:tauri-auditor"])
        self.assertEqual(len(by_role["senior-review:tauri-auditor"]), 4)
        # A composition completely subsumed by explicit leaf roles is dropped cleanly.
        subsumed = composition.bind(
            roster(["senior-review:dependency-auditor", "senior-review:dependency-usage-auditor",
                    "senior-review:dependency-provenance-auditor"]),
            BINDINGS, PLUGIN_ROOT,
        )
        self.assertEqual([job["role"] for job in subsumed["jobs"]],
                         ["senior-review:dependency-usage-auditor", "senior-review:dependency-provenance-auditor"])


class InputModeTest(unittest.TestCase):
    def test_light_obligation_on_a_second_scope_is_an_error(self):
        required = [{"specialist_id": "senior-review:testing-auditor", "scope_id": "second"}]
        with self.assertRaisesRegex(ValueError, "exactly one discovery job"):
            composition.bind(roster(["senior-review:code-auditor"], shape="light", required=required), BINDINGS, PLUGIN_ROOT)

    def test_unknown_input_modes_are_rejected_in_defaults_and_scopes(self):
        for extra in ({"input_mode": "custom"}, {"scopes": {"candidate": {"input_mode": "custom"}}}):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, "input_mode.*custom"):
                composition.bind(roster(["senior-review:code-auditor"]), {**BINDINGS, **extra}, PLUGIN_ROOT)


class SelectionTest(unittest.TestCase):
    AUTOMATIC = [
        {"specialist_id": "senior-review:authorization-auditor", "scope_id": "candidate",
         "evidence": [{"source": "computed-roster", "role": "senior-review:code-auditor"},
                      {"source": "code-review-floor", "reason": "no evidenced candidate/scope exclusion"}]},
    ]
    FROM_SOURCE = [
        {"specialist_id": "senior-review:ui-race-auditor", "scope_id": "candidate",
         "evidence": [{"source": "computed-roster", "role": "senior-review:code-auditor"},
                      {"source": "requirements", "id": "R1"}]},
    ]

    def bind_selected(self, selection, required=()):
        return composition.bind(roster(["senior-review:code-auditor"], required=required),
                                {**BINDINGS, "selection": selection}, PLUGIN_ROOT)

    def test_selection_replaces_the_automatic_roster_and_its_floor(self):
        chosen = ["senior-review:local-correctness-auditor", "senior-review:logic-integrity-auditor"]
        prepared = self.bind_selected(chosen, self.AUTOMATIC)
        self.assertEqual(prepared["roster"], chosen)
        self.assertEqual(prepared["required_specialists"], [])
        self.assertEqual([job["specialist_ids"] for job in prepared["jobs"]], [[c] for c in chosen])
        self.assertEqual(prepared["selection"], {"reviewers": chosen, "superseded": ["senior-review:code-auditor"]})

    def test_selection_keeps_an_obligation_with_its_own_source(self):
        prepared = self.bind_selected(["senior-review:local-correctness-auditor"], self.FROM_SOURCE)
        self.assertEqual([job["role"] for job in prepared["jobs"]],
                         ["senior-review:local-correctness-auditor", "senior-review:ui-race-auditor"])

    def test_branch_without_a_stated_selection_is_an_error(self):
        bindings = {key: value for key, value in BINDINGS.items() if key != "selection"}
        with self.assertRaises(ValueError):
            composition.bind(roster(["senior-review:code-auditor"]), bindings, PLUGIN_ROOT)

    def test_automatic_keeps_the_computed_roster(self):
        prepared = composition.bind(roster(["senior-review:code-auditor"]), BINDINGS, PLUGIN_ROOT)
        self.assertEqual(prepared["roster"], ["senior-review:code-auditor"])
        self.assertEqual(len(prepared["jobs"][0]["specialist_ids"]), 27)
        self.assertNotIn("selection", prepared)

    def test_empty_or_malformed_selection_is_an_error(self):
        for bad in ([], [""], "local-correctness", [1]):
            with self.assertRaises(ValueError, msg=repr(bad)):
                self.bind_selected(bad)

    def test_light_needs_no_selection_and_refuses_one(self):
        light = roster(["senior-review:code-auditor"], shape="light")
        bindings = {key: value for key, value in BINDINGS.items() if key != "selection"}
        self.assertEqual(len(composition.bind(light, bindings, PLUGIN_ROOT)["jobs"]), 1)
        with self.assertRaises(ValueError):
            composition.bind(light, {**BINDINGS, "selection": ["senior-review:ui-race-auditor"]}, PLUGIN_ROOT)

    def test_dispatch_validates_against_the_prepared_review(self):
        prepared = self.bind_selected(["senior-review:local-correctness-auditor"], self.FROM_SOURCE)
        roles = [job["role"] for job in prepared["jobs"]] + ["senior-review:premise-auditor"]
        self.assertEqual(review_roster.check(prepared, {"jobs": prepared["jobs"], "roles": roles, "critic": False}), [])
        self.assertTrue(review_roster.check(prepared, {"roles": roles, "critic": False}))
        self.assertTrue(review_roster.check(prepared, {"roles": ["senior-review:code-auditor"], "critic": False}))


class CliTest(unittest.TestCase):
    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "roster.json").write_text(json.dumps(roster(["senior-review:accessibility-auditor"])), encoding="utf-8")
            (root / "bad.json").write_text(json.dumps(roster(["nobody:auditor"])), encoding="utf-8")
            (root / "bindings.json").write_text(json.dumps(BINDINGS), encoding="utf-8")
            ok = subprocess.run([sys.executable, "-m", "daodan.core.composition", "bind", "--roster", str(root / "roster.json"),
                                 "--bindings", str(root / "bindings.json"), "--out", str(root / "ok.json")],
                                cwd=SCRIPTS.parents[1], capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertEqual(json.loads(ok.stdout)["jobs"], 1)
            bad = subprocess.run([sys.executable, "-m", "daodan.core.composition", "bind", "--roster", str(root / "bad.json"),
                                  "--bindings", str(root / "bindings.json"), "--out", str(root / "bad-out.json")],
                                 cwd=SCRIPTS.parents[1], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1)
            self.assertEqual(json.loads(bad.stdout)["unbound"], ["job-01"])
            cat = subprocess.run([sys.executable, "-m", "daodan.core.composition", "catalog", "--out", str(root / "catalog.json")],
                                 cwd=SCRIPTS.parents[1], capture_output=True, text=True)
            self.assertEqual(cat.returncode, 0, cat.stderr)
            self.assertEqual(json.loads(cat.stdout)["entries"], 85)


CODE = "senior-review:code-auditor"
TYPESCRIPT = "senior-review:typescript-auditor"
TAURI = "senior-review:tauri-auditor"
TESTING = "senior-review:testing-auditor"
FIXTURE = [("app/a.py", "python", 50000), ("app/b.py", "python", 50000),
           ("docs/d.md", None, 1000), ("web/c.ts", "typescript", 30000)]


class CoverageCase(unittest.TestCase):
    """A temporary root holding the inventoried files at their sizes, and their FILES.json."""

    bound_map = None  # the map withheld, as under --no-context

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="review-coverage-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.files = self.root / "FILES.json"
        self.inventory(FIXTURE)

    def inventory(self, specs, contents=None, imports=None):
        rows = []
        for path, language, size in specs:
            data = (contents or {}).get(path, b"x" * size)
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            rows.append({"path": path, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data),
                         "lines": 1, "language": language, "imports": (imports or {}).get(path, [])})
        self.paths = [row["path"] for row in rows]
        self.files.write_text(json.dumps({"schema": "codebase-map/files/v1", "manifest": "manifest.sqlite",
                                          "files": rows}), encoding="utf-8")

    def review(self, roles, paths=None, required=(), shape="branch", basis="content"):
        review = roster(roles, shape=shape, required=required)
        review["review_basis"] = basis
        review["grounding"]["conclusion_paths"] = self.paths if paths is None else paths
        return review

    def bind(self, roles, paths=None, required=(), shape="branch", basis="content", extra=None, **coverage):
        coverage = {"files": str(self.files), "root": str(self.root), **coverage}
        return composition.bind(self.review(roles, paths, required, shape, basis),
                                {**BINDINGS, "coverage": coverage, "map": self.bound_map, **(extra or {})}, PLUGIN_ROOT)

    @staticmethod
    def cells(prepared, reviewer):
        return {cell["path"]: cell for cell in prepared["coverage"]["cells"] if cell["reviewer"] == reviewer}

    @staticmethod
    def groups(prepared, role):
        return [job["paths"] for job in prepared["jobs"] if job["role"] == role]


class CoverageBindTest(CoverageCase):
    def test_every_file_has_one_cell_per_reviewer(self):
        prepared = self.bind([CODE, TYPESCRIPT])
        pairs = [(cell["path"], cell["reviewer"]) for cell in prepared["coverage"]["cells"]]
        self.assertEqual(len(pairs), 8)
        self.assertEqual(len(set(pairs)), 8)
        self.assertEqual(set(prepared["coverage"]["reviewers"]), {CODE, TYPESCRIPT})
        for job in prepared["jobs"]:
            self.assertEqual(prepared["coverage"]["reviewers"][job["role"]], job["body_sha256"])

    def test_open_cells_belong_to_exactly_one_job(self):
        required = [{"specialist_id": TESTING, "scope_id": "candidate",
                     "evidence": [{"source": "requirements", "path": "app/a.py", "reason": "tests are in scope"}]}]
        prepared = self.bind([CODE], paths=[*self.paths, "app/missing.py"], required=required, budget=60000)
        self.assertEqual(prepared["required_specialists"], required)
        jobs = {job["job_id"]: job for job in prepared["jobs"]}
        self.assertEqual({job["scope_id"] for job in jobs.values()}, {"candidate"})
        self.assertEqual({cell["reviewer"] for cell in prepared["coverage"]["cells"]}, {CODE, TESTING})
        for cell in prepared["coverage"]["cells"]:
            if cell["sha256"] is None:
                self.assertEqual((cell["path"], cell["status"], cell["job_id"], cell["note"]),
                                 ("app/missing.py", "open", None, "missing from map inventory"))
                continue
            holders = [job_id for job_id, job in jobs.items()
                       if job["role"] == cell["reviewer"] and cell["path"] in job["paths"]]
            self.assertEqual(holders, [cell["job_id"]], cell)

    def test_groups_respect_budget(self):
        prepared = self.bind([CODE], budget=60000)
        self.assertEqual(self.groups(prepared, CODE), [["app/a.py"], ["app/b.py", "docs/d.md"], ["web/c.ts"]])
        self.assertEqual([job["bytes"] for job in prepared["jobs"]], [50000, 51000, 30000])
        prepared = self.bind([CODE], budget=40000)
        self.assertEqual((prepared["jobs"][0]["paths"], prepared["jobs"][0]["bytes"]), (["app/a.py"], 50000))
        self.assertEqual(prepared["jobs"][0]["over_budget_bytes"], 10000)
        for job in prepared["jobs"]:
            self.assertTrue(job["bytes"] <= 40000 or len(job["paths"]) == 1, job)

    def test_given_units_replace_the_groups_by_path(self):
        prepared = self.bind([CODE], budget=60000, units=[["web/c.ts", "app/a.py"], ["app/a.py", "docs/d.md"]])
        self.assertEqual(self.groups(prepared, CODE), [["web/c.ts"], ["app/a.py"], ["docs/d.md"], ["app/b.py"]])
        self.assertTrue(all(job["bytes"] <= 60000 for job in prepared["jobs"]))
        self.assertEqual([job.get("context_paths", []) for job in prepared["jobs"]],
                         [["app/a.py"], [], ["app/a.py"], []])
        with self.assertRaisesRegex(ValueError, "coverage.units"):
            self.bind([CODE], units=["app/a.py"])

    def test_flow_units_file_gives_each_cut_link_to_the_jobs_holding_an_end(self):
        edge = {"edge": ["web/c.ts::start", "app/a.py::handle"], "type": "chiama"}
        store = {"type": "store", "store": "orders", "writer_file": "app/a.py", "reader_files": ["app/b.py"]}
        outside = {"entry": "web/c.ts::start", "edge": ["app/a.py::handle", "outside.py::send"], "type": "chiama"}
        printed = self.root / "UNITS.json"
        printed.write_text(json.dumps({
            "units": [{"files": ["web/c.ts"], "entries": ["web/c.ts::start"]}, {"files": ["app/a.py"]},
                      {"files": ["app/b.py", "docs/d.md"]}],
            "cuts": [{"entry": "web/c.ts::start", **edge}, {"entry": "web/c.ts::other", **edge}, store, outside,
                     {"entry": "app/b.py::job", "edge": ["app/b.py::job", "docs/d.md::text"], "type": "chiama"}],
        }), encoding="utf-8")
        prepared = self.bind([CODE], budget=60000, units=str(printed))
        self.assertEqual(self.groups(prepared, CODE), [["web/c.ts"], ["app/a.py"], ["app/b.py", "docs/d.md"]])
        first = {"entry": "web/c.ts::start", **edge}
        self.assertEqual([job.get("cut_links") for job in prepared["jobs"]],
                         [[first], [first, store, outside], [store]])
        self.assertEqual([job["context_paths"] for job in prepared["jobs"]],
                         [["app/a.py"], ["app/b.py", "web/c.ts"], ["app/a.py"]])
        self.assertEqual(prepared["coverage"]["flow_units"], printed.as_posix())
        self.assertNotIn("flow_units", self.bind([CODE], units=[["web/c.ts"]])["coverage"])
        with self.assertRaisesRegex(ValueError, "output of flows units"):
            self.bind([CODE], units=str(self.root / "absent.json"))
        printed.write_text(json.dumps({"units": [], "cuts": [{"edge": ["web/c.ts::start"]}]}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "cuts need"):
            self.bind([CODE], units=str(printed))

    def test_map_context_stays_a_reference_and_only_inside_the_perimeter(self):
        units = [{"files": ["web/c.ts", "web/c.ts"], "context": ["app/a.py", "outside.py", "app/b.py"],
                  "entries": ["web/c.ts::start"]}, {"files": ["app/a.py"]}]
        prepared = self.bind([CODE], paths=["web/c.ts", "app/a.py"], budget=60000, units=units)
        self.assertEqual(self.groups(prepared, CODE), [["web/c.ts"], ["app/a.py"]])
        self.assertEqual(prepared["jobs"][0]["context_paths"], ["app/a.py"])
        self.assertEqual(prepared["jobs"][0]["bytes"], 30000)
        first, second = prepared["jobs"]
        read_first = {first["job_id"]: result(first, read=first["paths"] + first["context_paths"])}
        accounted = composition.account(prepared, read_first, self.root)
        self.assertEqual({c["path"]: c["status"] for c in accounted["cells"]},
                         {first["paths"][0]: "covered", second["paths"][0]: "open"})

    def test_typescript_reviewer_skips_known_other_languages(self):
        cells = self.cells(self.bind([TYPESCRIPT]), TYPESCRIPT)
        self.assertEqual({path: cell["status"] for path, cell in cells.items()},
                         {"app/a.py": "not-applicable", "app/b.py": "not-applicable",
                          "docs/d.md": "not-applicable", "web/c.ts": "open"})
        self.assertIsNone(cells["app/a.py"]["job_id"])
        self.assertIn("typescript", cells["app/a.py"]["note"])

    def test_ui_coherence_reviewer_keeps_full_scope_across_languages(self):
        role = "senior-review:ui-coherence-auditor"
        cells = self.cells(self.bind([role]), role)
        self.assertEqual({path: cell["status"] for path, cell in cells.items()},
                         {path: "open" for path in self.paths})

    def test_configuration_and_explicit_obligations_stay_open(self):
        self.inventory([("app/a.py", "python", 10), ("package.json", "json", 10), ("scripts/settings.py", "python", 10),
                        ("tools/gen.py", "python", 10), ("tsconfig.json", "json", 10)])
        required = [
            {"specialist_id": "senior-review:input-validation-auditor", "scope_id": "candidate",
             "evidence": [{"source": "configurations", "path": "scripts/settings.py"}]},
            {"specialist_id": TYPESCRIPT, "scope_id": "candidate",
             "evidence": [{"source": "caller", "path": "tools/gen.py", "reason": "generates the typed client"}]},
        ]
        cells = self.cells(self.bind([CODE, TYPESCRIPT], required=required), TYPESCRIPT)
        self.assertEqual({path for path, cell in cells.items() if cell["status"] == "open"},
                         {"package.json", "scripts/settings.py", "tools/gen.py", "tsconfig.json"})
        self.assertEqual(cells["app/a.py"]["status"], "not-applicable")

    def test_directory_scope_and_missing_map_paths(self):
        prepared = self.bind([CODE], paths=["app/", "web/c.ts", "lib/gone.py"])
        cells = self.cells(prepared, CODE)
        self.assertEqual(sorted(cells), ["app/a.py", "app/b.py", "lib/gone.py", "web/c.ts"])
        self.assertEqual((cells["lib/gone.py"]["status"], cells["lib/gone.py"]["job_id"], cells["lib/gone.py"]["note"]),
                         ("open", None, "missing from map inventory"))
        self.assertEqual(sorted(path for job in prepared["jobs"] for path in job["paths"]),
                         ["app/a.py", "app/b.py", "web/c.ts"])
        empty = self.bind([CODE], paths=[])
        self.assertEqual((empty["coverage"]["cells"], empty["jobs"]), ([], []))
        review = roster([CODE])
        review["review_basis"] = "content"
        with self.assertRaises(ValueError):
            composition.bind(review, {**BINDINGS, "coverage": {"files": str(self.files), "root": str(self.root)}},
                             PLUGIN_ROOT)

    def test_tauri_needs_path_or_api(self):
        self.inventory([("src-tauri/src/main.rs", "rust", 0), ("web/api.ts", "typescript", 0),
                        ("web/view.ts", "typescript", 0)],
                       contents={"src-tauri/src/main.rs": b"fn main() {}\n",
                                 "web/api.ts": b'import { invoke } from "@tauri-apps/api/core";\n',
                                 "web/view.ts": b"export const view = 1;\n"})
        cells = self.cells(self.bind([TAURI]), TAURI)
        self.assertEqual({path: cell["status"] for path, cell in cells.items()},
                         {"src-tauri/src/main.rs": "open", "web/api.ts": "open", "web/view.ts": "not-applicable"})

    def test_python_keeps_its_language_and_stripe_its_api(self):
        self.inventory([("api/hooks.py", "python", 0), ("web/view.ts", "typescript", 0)],
                       contents={"api/hooks.py": b"event = stripe.Webhook.construct_event(body, sig, key)\n",
                                 "web/view.ts": b"export const view = 1;\n"})
        for role in ("senior-review:python-auditor", "senior-review:stripe-auditor"):
            cells = self.cells(self.bind([role]), role)
            self.assertEqual({path: cell["status"] for path, cell in cells.items()},
                             {"api/hooks.py": "open", "web/view.ts": "not-applicable"})

    def test_rust_keeps_its_sources_and_cargo_files(self):
        self.inventory([("core/src/lib.rs", "rust", 0), ("core/Cargo.toml", None, 0), ("core/build.py", "python", 0)],
                       contents={"core/src/lib.rs": b"pub fn f() {}\n", "core/Cargo.toml": b"[package]\nname = \"core\"\n",
                                 "core/build.py": b"print(1)\n"})
        cells = self.cells(self.bind(["senior-review:rust-auditor"]), "senior-review:rust-auditor")
        self.assertEqual({path: cell["status"] for path, cell in cells.items()},
                         {"core/src/lib.rs": "open", "core/Cargo.toml": "open", "core/build.py": "not-applicable"})

    def test_reviewer_with_no_open_cell_has_no_job(self):
        self.inventory([("app/a.py", "python", 100), ("app/b.py", "python", 100)])
        prepared = self.bind([CODE, TYPESCRIPT])
        self.assertEqual({job["role"] for job in prepared["jobs"]}, {CODE})
        self.assertEqual({cell["status"] for cell in self.cells(prepared, TYPESCRIPT).values()}, {"not-applicable"})
        self.assertIn(TYPESCRIPT, prepared["coverage"]["reviewers"])

    def test_absent_stack_reviewers_skip_yaml_markdown_and_non_matching_files(self):
        self.inventory(
            [
                ("k8s/deploy.yaml", None, 200),
                ("README.md", None, 200),
                ("infra/main.tf", None, 200),
                ("pom.xml", None, 200),
                ("static/index.js", "javascript", 200),
                ("api/app.py", "python", 200),
                ("api/pyproject.toml", None, 100),
            ],
            contents={
                "k8s/deploy.yaml": b"apiVersion: apps/v1\nkind: Deployment\n",
                "README.md": b"# Demo service\n",
                "infra/main.tf": b'resource "null_resource" "x" {}\n',
                "pom.xml": b"<project></project>\n",
                "static/index.js": b'document.getElementById("pay").addEventListener("click", () => {});\n',
                "api/app.py": b"def main():\n    return 1\n",
                "api/pyproject.toml": b'[project]\nname = "api"\n',
            },
        )
        absent = [TYPESCRIPT, "senior-review:react-auditor", TAURI, "senior-review:stripe-auditor",
                  "senior-review:rust-auditor"]
        prepared = self.bind([*absent, "senior-review:python-auditor"])
        self.assertEqual({job["role"] for job in prepared["jobs"]}, {"senior-review:python-auditor"})
        for role in absent:
            with self.subTest(role=role):
                self.assertEqual({c["status"] for c in self.cells(prepared, role).values()}, {"not-applicable"})
        py_open = {p for p, c in self.cells(prepared, "senior-review:python-auditor").items() if c["status"] == "open"}
        self.assertEqual(py_open, {"api/app.py", "api/pyproject.toml"})

    def test_react_and_typescript_keep_real_stack_files(self):
        self.inventory(
            [
                ("src/App.tsx", "typescript", 50),
                ("src/hooks.ts", "typescript", 50),
                ("src/legacy.js", "javascript", 50),
                ("package.json", "json", 50),
                ("docs/guide.md", None, 50),
            ],
            contents={
                "src/App.tsx": b"export function App() { return <div />; }\n",
                "src/hooks.ts": b"import { useState } from 'react';\nexport const useX = () => useState(0);\n",
                "src/legacy.js": b"export function helper() { return 1; }\n",
                "package.json": b'{"dependencies": {"react": "^18.0.0"}}\n',
                "docs/guide.md": b"# Guide\n",
            },
            imports={"src/hooks.ts": ["react"]},
        )
        prepared = self.bind([TYPESCRIPT, "senior-review:react-auditor"])
        react_open = {p for p, c in self.cells(prepared, "senior-review:react-auditor").items() if c["status"] == "open"}
        ts_open = {p for p, c in self.cells(prepared, TYPESCRIPT).items() if c["status"] == "open"}
        self.assertEqual(react_open, {"src/App.tsx", "src/hooks.ts", "package.json"})
        self.assertEqual(ts_open, {"src/App.tsx", "src/hooks.ts", "src/legacy.js", "package.json"})

    def test_missing_inventory_file_fails(self):
        (self.root / "app/b.py").unlink()
        with self.assertRaisesRegex(ValueError, "refresh the map"):
            self.bind([CODE])

    def test_invalid_basis_or_shape_rejects_coverage(self):
        for shape, basis in (("light", "content"), ("branch", "changeset"), ("branch", "claims")):
            with self.assertRaises(ValueError, msg=(shape, basis)):
                self.bind([CODE], shape=shape, basis=basis)

    def test_group_output_is_single_json_result(self):
        prepared = self.bind([CODE, TYPESCRIPT], budget=60000)
        outputs = [job["output_path"] for job in prepared["jobs"]]
        self.assertTrue(outputs and all(path.endswith(".json") for path in outputs))
        self.assertEqual(len(set(outputs)), len(outputs))
        plain = composition.bind(roster([CODE, TYPESCRIPT]), BINDINGS, PLUGIN_ROOT)
        self.assertNotIn("coverage", plain)
        self.assertEqual([job["output_path"] for job in plain["jobs"]],
                         [".team-review/jobs/job-01.md", ".team-review/jobs/job-02.md"])
        self.assertTrue(all("paths" not in job for job in plain["jobs"]))
        for budget in (0, -1, True, "60000"):
            with self.assertRaises(ValueError, msg=repr(budget)):
                self.bind([CODE], budget=budget)


def result(job, read=(), partial=None, status="delivered", member_status="delivered", member_coverage="complete"):
    """A group job's single reviewer-result, bound to its job."""
    return {"dimension": "correctness", "reviewer": job["role"], "status": status, "findings": [], "gaps": [],
            "output_path": job["output_path"], "knowledge_usage": [], "job_id": job["job_id"],
            "specialist_ids": job["specialist_ids"], "scope_id": job["scope_id"], "candidate": job["candidate"],
            "body_sha256": job["body_sha256"], "read": list(read), "partial": {} if partial is None else partial,
            "member_results": [{"specialist_id": member, "status": member_status, "coverage": member_coverage,
                                "findings": [], "gaps": []} for member in job["specialist_ids"]]}


class CoverageAccountTest(CoverageCase):
    def account(self, prepared, deliveries):
        report = composition.account(prepared, deliveries, self.root)
        return {(cell["path"], cell["reviewer"]): cell for cell in report["cells"]}, report

    def test_same_size_edit_invalidates_binding_and_reopens_previously_skipped_cells(self):
        prepared = self.bind([CODE, TYPESCRIPT])
        deliveries = {job["job_id"]: result(job, read=job["paths"]) for job in prepared["jobs"]}
        (self.root / "app/a.py").write_bytes(b"y" * 50000)
        with self.assertRaisesRegex(ValueError, "refresh"):
            self.bind([CODE, TYPESCRIPT])
        cells, _ = self.account(prepared, deliveries)
        for role in (CODE, TYPESCRIPT):
            self.assertEqual(cells["app/a.py", role]["status"], "open")
            self.assertIn("refresh", cells["app/a.py", role]["note"])
        self.assertEqual(cells["app/b.py", CODE]["status"], "covered")
        (self.root / "app/b.py").unlink()
        cells, _ = self.account(prepared, deliveries)
        self.assertEqual(cells["app/b.py", CODE]["status"], "open")

    def test_read_files_with_completed_checks_are_covered(self):
        prepared = self.bind([CODE], budget=60000)
        first, second, _ = prepared["jobs"]
        cells, _ = self.account(prepared, {first["job_id"]: result(first, read=["app/a.py"]),
                                           second["job_id"]: result(second, read=["app/b.py", "docs/d.md"])})
        self.assertEqual({path: cell["status"] for (path, _), cell in cells.items()},
                         {"app/a.py": "covered", "app/b.py": "covered", "docs/d.md": "covered", "web/c.ts": "open"})

    def test_read_but_failed_or_incomplete_result_stays_open(self):
        prepared = self.bind([CODE], budget=60000)
        job = prepared["jobs"][1]
        read = ["app/b.py", "docs/d.md"]
        missing_member = result(job, read=read)
        missing_member["member_results"] = missing_member["member_results"][1:]
        for delivery in (result(job, read=read, status="failed"), missing_member,
                         result(job, read=read, member_status="failed"),
                         result(job, read=read, member_coverage="incomplete")):
            cells, _ = self.account(prepared, {job["job_id"]: delivery})
            for path in read:
                self.assertEqual(cells[(path, CODE)]["status"], "open")
                self.assertTrue(cells[(path, CODE)]["note"])

    def test_foreign_or_malformed_result_stays_open(self):
        prepared = self.bind([CODE], budget=60000)
        job = prepared["jobs"][0]
        variants = [{"job_id": "job-99"}, {"candidate": {"ref": "other"}}, {"reviewer": TYPESCRIPT},
                    {"specialist_ids": job["specialist_ids"][:1]}, {"scope_id": "elsewhere"}, {"body_sha256": "0" * 64},
                    {"read": "app/a.py"}, {"read": [1]}, {"partial": ["app/a.py"]}, {"partial": {"app/a.py": 3}}]
        for change in variants:
            cells, _ = self.account(prepared, {job["job_id"]: {**result(job, read=["app/a.py"]), **change}})
            self.assertEqual(cells[("app/a.py", CODE)]["status"], "open", change)
            self.assertIn("invalid result", cells[("app/a.py", CODE)]["note"], change)
        cells, _ = self.account(prepared, {job["job_id"]: ["not", "an", "object"]})
        self.assertEqual(cells[("app/a.py", CODE)]["note"], "invalid result: not a JSON object")

    def test_partial_stays_open_with_reason(self):
        prepared = self.bind([CODE], budget=60000)
        job = prepared["jobs"][1]
        cells, _ = self.account(prepared, {job["job_id"]: result(
            job, read=["app/b.py", "docs/d.md"], partial={"docs/d.md": "checks after line 40 not done"})})
        self.assertEqual(cells[("app/b.py", CODE)]["status"], "covered")
        self.assertEqual(cells[("docs/d.md", CODE)]["status"], "open")
        self.assertIn("checks after line 40 not done", cells[("docs/d.md", CODE)]["note"])

    def test_a_dependency_across_groups_needs_a_current_read_at_the_other_end(self):
        units = [{"files": ["web/c.ts"], "context": ["app/a.py"]}, {"files": ["app/a.py"]}]
        prepared = self.bind([CODE], budget=60000, units=units)
        first = prepared["jobs"][0]
        self.assertEqual(first["context_paths"], ["app/a.py"])

        def check(**kwargs):
            cells, _ = self.account(prepared, {first["job_id"]: result(first, **kwargs)})
            return cells["web/c.ts", CODE]

        read = ["web/c.ts", "app/a.py"]
        self.assertIn("context not read", check(read=read[:1])["note"])
        self.assertIn("partial context", check(read=read, partial={"app/a.py": "missing declaration"})["note"])
        self.assertEqual(check(read=read)["status"], "covered")
        (self.root / "app/a.py").write_bytes(b"y" * 50000)
        self.assertIn("context changed", check(read=read)["note"])

    def test_only_the_files_depending_on_a_required_gap_stay_open(self):
        prepared = self.bind([CODE], budget=60000)
        job = prepared["jobs"][1]
        one, two = job["paths"]
        delivery = result(job, read=job["paths"])
        delivery["gaps"] = [{"impact": "advisory", "reason": "optional browser check unavailable"}]
        gap = {"path": one, "impact": "required", "reason": "unknown fallback", "remedy": "read the provider"}
        delivery["member_results"][0]["gaps"] = [gap]
        cells, report = self.account(prepared, {job["job_id"]: delivery})
        self.assertEqual(cells[one, CODE]["status"], "open")
        self.assertIn("read the provider", cells[one, CODE]["note"])
        self.assertEqual(cells[two, CODE]["status"], "covered")
        self.assertEqual(report["summary"][CODE]["covered"], 1)
        del gap["path"]
        cells, _ = self.account(prepared, {job["job_id"]: delivery})
        self.assertIn("required check open", cells[two, CODE]["note"])
        gap["impact"] = "typo"
        cells, _ = self.account(prepared, {job["job_id"]: delivery})
        self.assertIn("invalid result", cells[one, CODE]["note"])

    def test_missing_delivery_leaves_cells_open(self):
        prepared = self.bind([CODE], budget=60000)
        for deliveries in ({}, {job["job_id"]: None for job in prepared["jobs"]}):
            cells, _ = self.account(prepared, deliveries)
            self.assertEqual({(cell["status"], cell["note"]) for cell in cells.values()}, {("open", "no result file")})

    def test_unassigned_and_directory_paths_do_not_count(self):
        prepared = self.bind([CODE], budget=60000)
        job = prepared["jobs"][0]
        cells, _ = self.account(prepared, {job["job_id"]: result(job, read=["web/", "web/c.ts", "app/"])})
        self.assertEqual((cells[("app/a.py", CODE)]["status"], cells[("app/a.py", CODE)]["note"]), ("open", "not read"))
        self.assertEqual((cells[("web/c.ts", CODE)]["status"], cells[("web/c.ts", CODE)]["note"]),
                         ("open", "no result file"))

    def test_windows_and_absolute_paths_normalize(self):
        prepared = self.bind([CODE])
        job = prepared["jobs"][0]
        self.assertEqual(job["paths"], ["app/a.py", "app/b.py", "docs/d.md"])
        cells, _ = self.account(prepared, {job["job_id"]: result(
            job, read=["app\\a.py", str(self.root / "app/b.py"), "./docs/d.md"])})
        for path in job["paths"]:
            self.assertEqual(cells[(path, CODE)]["status"], "covered", path)

    def test_summary_counts(self):
        prepared = self.bind([CODE, TYPESCRIPT], paths=[*self.paths, "lib/gone.py"], budget=60000)
        deliveries = {job["job_id"]: result(job, read=job["paths"]) for job in prepared["jobs"] if job["role"] == CODE}
        _, report = self.account(prepared, deliveries)
        self.assertEqual(report["schema"], "daodan/review-coverage/v1")
        self.assertEqual(report["summary"], {CODE: {"covered": 4, "open": 1, "not-applicable": 0},
                                             TYPESCRIPT: {"covered": 0, "open": 2, "not-applicable": 3}})

    def test_account_cli_uses_prepared_root(self):
        prepared = self.bind([CODE], budget=60000)
        first, second, _ = prepared["jobs"]
        target = self.root / first["output_path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result(first, read=["app/a.py"])), encoding="utf-8")
        (self.root / second["output_path"]).write_text("{not json", encoding="utf-8")
        prepared_path = self.root / "PREPARED-REVIEW.json"
        prepared_path.write_text(json.dumps(prepared), encoding="utf-8")
        outputs = []
        import os
        env = {**os.environ, "PYTHONPATH": str(SCRIPTS.parents[1])}
        with tempfile.TemporaryDirectory() as elsewhere:
            for cwd in (self.root, Path(elsewhere)):
                out = Path(elsewhere) / f"coverage-{len(outputs)}.json"
                run = subprocess.run([sys.executable, "-m", "daodan.core.composition", "account",
                                      "--prepared", str(prepared_path), "--out", str(out)],
                                     capture_output=True, text=True, cwd=cwd, env=env)
                self.assertEqual(run.returncode, 0, run.stderr)
                outputs.append(json.loads(run.stdout))
                self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["schema"], "daodan/review-coverage/v1")
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[0]["summary"], {CODE: {"covered": 1, "open": 3, "not-applicable": 0}})
        self.assertEqual(outputs[0]["open_total"], 3)
        notes = {cell["path"]: cell["note"] for cell in outputs[0]["open"]}
        self.assertEqual(notes["web/c.ts"], "no result file")
        self.assertIn("invalid result", notes["app/b.py"])

    def test_token_estimate_reports_cache_aware_token_buckets_without_currency(self):
        prepared = self.bind([CODE], budget=60000)
        est = prepared["token_estimate"]
        self.assertEqual(est["schema"], composition.TOKEN_ESTIMATE_SCHEMA)
        self.assertEqual(est["unit"], "tokens")
        self.assertEqual(est["jobs"], len(prepared["jobs"]))
        self.assertTrue(est["source_bytes_known"])
        self.assertGreater(est["source_bytes"], 0)
        serialized = json.dumps(est).lower()
        for currency in ("usd", "dollar", "$"):
            self.assertNotIn(currency, serialized)

        keys = {"input", "cache_creation", "cache_read", "output", "total"}
        for phase in ("discovery", "verification_cap", "coordinator", "total"):
            low, high = est[phase]["low"], est[phase]["high"]
            self.assertEqual(set(low), keys)
            self.assertEqual(set(high), keys)
            for bound in (low, high):
                self.assertEqual(bound["total"],
                                 bound["input"] + bound["cache_creation"] + bound["cache_read"] + bound["output"])
            for k in keys:
                self.assertLessEqual(low[k], high[k], (phase, k))

        # Multi-turn cache re-reads dominate cache creation on worker jobs.
        self.assertGreater(est["discovery"]["low"]["cache_read"], est["discovery"]["low"]["cache_creation"])
        # Verification cap tracks 25% of discovery.
        self.assertAlmostEqual(
            est["verification_cap"]["high"]["cache_read"] / est["discovery"]["high"]["cache_read"],
            composition.VERIFICATION_CAP_RATIO,
            places=2,
        )

        # Empty plan yields all-zero buckets.
        empty = composition.estimate_tokens({"jobs": []}, PLUGIN_ROOT)
        self.assertEqual(empty["total"]["high"]["total"], 0)
        self.assertFalse(empty["source_bytes_known"])

        # CLI `estimate` reproduces the same report.
        import os
        prepared_path = self.root / "PREPARED-EST.json"
        prepared_path.write_text(json.dumps(prepared), encoding="utf-8")
        env = {**os.environ, "PYTHONPATH": str(SCRIPTS.parents[1])}
        run = subprocess.run([sys.executable, "-m", "daodan.core.composition", "estimate",
                              "--prepared", str(prepared_path)],
                             capture_output=True, text=True, env=env)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout), est)


class MapCase(CoverageCase):
    """CoverageCase whose FILES.json was listed from a published map run, and the change set of its freshness gate."""

    def setUp(self):
        super().setUp()
        self.run = self.root / ".daodan/map/runs/r1"
        (self.run / "snapshot").mkdir(parents=True)
        (self.run / "snapshot/manifest.sqlite").write_bytes(b"")
        self.state("complete")
        for name in composition.REVIEW_DOCUMENTS:  # 64 bytes each: the estimate divides them evenly
            (self.run / name).write_text(f"# {name}\nclaim one\nclaim two\n".ljust(63) + "\n", encoding="utf-8")
        payload = json.loads(self.files.read_text(encoding="utf-8"))
        self.files.write_text(json.dumps({**payload, "manifest": (self.run / "snapshot/manifest.sqlite").as_posix()}),
                              encoding="utf-8")
        self.changes = self.root / "diff/changes.json"
        self.change_set("none")
        self.bound_map = str(self.changes)
        self.documents = [f".daodan/map/runs/r1/{name}" for name in composition.REVIEW_DOCUMENTS]

    def state(self, status):
        (self.run / "state.json").write_text(json.dumps(
            {"run_id": "r1", "mode": "classic", "flags": {}, "target": ".", "status": status}), encoding="utf-8")

    def change_set(self, recommendation, parent="r1", claims=(), reasons=(), files=None):
        self.changes.parent.mkdir(exist_ok=True)
        self.changes.write_text(json.dumps({"parent_run": parent, "recommendation": recommendation,
                                            "reasons": list(reasons), "claims": list(claims),
                                            **({"files": files} if files else {})}), encoding="utf-8")


class MapBindTest(MapCase):
    def test_coverage_states_its_map_and_only_coverage_binds_one(self):
        coverage = {"files": str(self.files), "root": str(self.root)}
        with self.assertRaisesRegex(ValueError, "bindings.map is required with coverage"):
            composition.bind(self.review([CODE]), {**BINDINGS, "coverage": coverage}, PLUGIN_ROOT)
        with self.assertRaisesRegex(ValueError, "bindings.map needs coverage.*without coverage bind map null"):
            composition.bind(roster([CODE]), {**BINDINGS, "map": self.bound_map}, PLUGIN_ROOT)

    def test_every_discovery_group_job_lists_the_documents_and_none_of_their_text(self):
        prepared = self.bind([CODE, TYPESCRIPT], budget=60000)
        documents = prepared["map"]["documents"]
        self.assertEqual([document["path"] for document in documents], self.documents)
        for document in documents:
            data = (self.root / document["path"]).read_bytes()
            self.assertEqual((document["sha256"], document["bytes"]), (hashlib.sha256(data).hexdigest(), len(data)))
            self.assertNotIn("stale", document)
        self.assertGreater(len(prepared["jobs"]), 1)
        self.assertTrue(all(job["map"] == documents for job in prepared["jobs"]))
        self.assertEqual((prepared["map"]["run_id"], prepared["map"]["recommendation"]), ("r1", "none"))
        self.assertNotIn("map withheld: no job carries the Codebase Map", prepared["gaps"])
        self.assertNotIn("claim one", json.dumps(prepared))

    def test_only_discovery_jobs_carry_the_map(self):
        for mode in ("full-context", "verification"):
            with self.subTest(input_mode=mode):
                prepared = self.bind([CODE], extra={"input_mode": mode})
                self.assertTrue(prepared["jobs"])
                self.assertEqual([job["job_id"] for job in prepared["jobs"] if "map" in job], [])
        required = [{"specialist_id": TESTING, "scope_id": "elsewhere",
                     "evidence": [{"source": "requirements", "path": "app/a.py", "reason": "tests are in scope"}]}]
        prepared = self.bind([CODE], required=required)
        other = [job for job in prepared["jobs"] if job["scope_id"] == "elsewhere"]
        self.assertEqual([("paths" in job, "map" in job) for job in other], [(False, False)])
        self.assertTrue(all("map" in job for job in prepared["jobs"] if job["scope_id"] != "elsewhere"))

    def test_a_bound_map_writes_its_run_on_the_jobs_that_carry_it_unless_map_tools_is_false(self):
        required = [{"specialist_id": TESTING, "scope_id": "elsewhere",
                     "evidence": [{"source": "requirements", "path": "app/a.py", "reason": "tests are in scope"}]}]
        for extra in ({}, {"map_tools": True}):
            prepared = self.bind([CODE], required=required, extra=extra)
            self.assertTrue(any("map" in job for job in prepared["jobs"]))
            self.assertEqual([job.get("map_run") for job in prepared["jobs"]],
                             ["r1" if "map" in job else None for job in prepared["jobs"]])
        withheld = self.bind([CODE], extra={"map_tools": False})["jobs"]
        self.assertTrue(any("map" in job for job in withheld))
        self.assertFalse(any("map_run" in job for job in withheld))
        self.assertFalse(any("map_run" in job for job in self.bind(
            [CODE], extra={"input_mode": "verification", "map_tools": True})["jobs"]))
        with self.assertRaisesRegex(ValueError, "map_tools is true or false"):
            self.bind([CODE], extra={"map_tools": "yes"})
        self.bound_map = None
        with self.assertRaisesRegex(ValueError, "true needs a bound map"):
            self.bind([CODE], extra={"map_tools": True})
        for extra in ({}, {"map_tools": False}):  # no map, no run to query
            self.assertFalse(any("map_run" in job for job in self.bind([CODE], extra=extra)["jobs"]))

    def test_a_bound_map_groups_by_its_flows_without_a_step_of_the_coordinator_unless_flow_units_is_false(self):
        edge = {"entry": "web/c.ts::start", "edge": ["web/c.ts::start", "app/a.py::handle"], "type": "chiama"}
        printed = {"units": [{"files": ["web/c.ts"], "entries": ["web/c.ts::start"]}, {"files": ["app/a.py"]},
                             {"files": ["app/b.py", "docs/d.md"]}], "cuts": [edge]}
        manifest = self.run / "snapshot/manifest.sqlite"
        by_path = [["app/a.py"], ["app/b.py", "docs/d.md"], ["web/c.ts"]]
        with mock.patch.object(composition, "flow_units", return_value=printed) as asked:
            prepared = self.bind([CODE], budget=60000)
            asked.assert_called_once_with(manifest, self.paths, 60000)
            self.assertEqual(self.groups(prepared, CODE), [["web/c.ts"], ["app/a.py"], ["app/b.py", "docs/d.md"]])
            self.assertEqual([job.get("cut_links") for job in prepared["jobs"]], [[edge], [edge], None])
            self.assertEqual(prepared["coverage"]["flow_units"], manifest.as_posix())
            self.assertFalse([gap for gap in prepared["gaps"] if gap.startswith("flow units")])
            asked.reset_mock()
            withheld = self.bind([CODE], budget=60000, extra={"flow_units": False})
            bound = self.bind([CODE], units=[["app/b.py", "web/c.ts"]])  # the units the caller bound stay
            asked.assert_not_called()
        self.assertEqual(self.groups(withheld, CODE), by_path)
        self.assertNotIn("flow_units", withheld["coverage"])
        self.assertFalse([gap for gap in withheld["gaps"] if gap.startswith("flow units")])
        self.assertEqual(self.groups(bound, CODE)[0], ["app/b.py", "web/c.ts"])
        # A run whose links cannot be read is a gap, and the files are grouped by path.
        with mock.patch.object(composition, "flow_units", side_effect=ValueError("run r1 cannot be queried: stale")):
            failed = self.bind([CODE], budget=60000)
        self.assertEqual(self.groups(failed, CODE), by_path)
        self.assertIn("flow units withheld: run r1 cannot be queried: stale", failed["gaps"])
        with self.assertRaisesRegex(ValueError, "flow_units is true or false"):
            self.bind([CODE], extra={"flow_units": "yes"})
        self.bound_map = None
        with self.assertRaisesRegex(ValueError, "flow_units is true or false, and true needs a bound map"):
            self.bind([CODE], extra={"flow_units": True})
        with mock.patch.object(composition, "flow_units") as asked:  # no map, no flows to follow
            self.assertEqual(self.groups(self.bind([CODE], budget=60000), CODE), by_path)
            asked.assert_not_called()

    def test_the_units_are_the_ones_flows_units_prints_for_the_run_and_a_run_not_to_query_is_refused(self):
        from daodan.core import flows, snapshot

        links = {"edges": [{"from": "web/c.ts::start", "to": "app/a.py::handle", "type": "chiama", "origin": "dedotto"}],
                 "entries": [{"symbol": "web/c.ts::start"}], "stores": {}, "gaps": []}
        sizes = {path: size for path, _language, size in FIXTURE}
        manifest = self.run / "snapshot/manifest.sqlite"
        with mock.patch.object(snapshot, "query_gate", return_value=None), \
                mock.patch.object(flows, "cached_links", return_value=links) as read, \
                mock.patch.object(flows, "file_sizes", return_value=sizes):
            printed = composition.flow_units(manifest, ["app", "web"], 60000)
            read.assert_called_once_with(manifest, [])
            # The review's perimeter names files: a file or its folder selects the same.
            self.assertEqual(composition.flow_units(manifest, ["app/a.py", "app/b.py", "web/"], 60000), printed)
        self.assertEqual(printed, flows.units(links, sizes, ["app", "web"], 60000))
        self.assertEqual([unit["files"] for unit in printed["units"]], [["app/a.py"], ["web/c.ts"], ["app/b.py"]])
        self.assertEqual([cut["edge"] for cut in printed["cuts"]], [["web/c.ts::start", "app/a.py::handle"]])
        gate = {"state": "needs_refresh", "run_id": "r1", "reason": "source changed"}
        with mock.patch.object(snapshot, "query_gate", return_value=gate):
            with self.assertRaisesRegex(ValueError, "run r1 cannot be queried: source changed"):
                composition.flow_units(manifest, ["."], 60000)

    def test_a_withheld_map_is_a_gap_and_changes_no_body(self):
        bound = self.bind([CODE])
        self.bound_map = None
        withheld = self.bind([CODE])
        self.assertIsNone(withheld["map"])
        self.assertIn("map withheld: no job carries the Codebase Map", withheld["gaps"])
        self.assertEqual([job["job_id"] for job in withheld["jobs"] if "map" in job], [])
        self.assertEqual([job["body_sha256"] for job in withheld["jobs"]], [job["body_sha256"] for job in bound["jobs"]])
        self.assertEqual(withheld["coverage"]["reviewers"], bound["coverage"]["reviewers"])

    def test_a_map_that_cannot_stand_for_the_reviewed_tree_refuses_to_bind_and_names_the_remedy(self):
        remedy = "bind map null and state why"
        self.change_set("full", reasons=["parser identity changed or is missing"])
        with self.assertRaisesRegex(ValueError, rf"not fresh \(full: parser identity changed.*refresh the map.*{remedy}"):
            self.bind([CODE])
        self.change_set("none", parent="r0")
        with self.assertRaisesRegex(ValueError, rf"not the change set of map run r1.*\.daodan/map/runs/r1.*{remedy}"):
            self.bind([CODE])
        self.change_set("none")
        self.state("running")
        with self.assertRaisesRegex(ValueError, f"map run r1 is not complete.*{remedy}"):
            self.bind([CODE])
        self.state("complete")
        for name in composition.REVIEW_DOCUMENTS:
            (self.run / name).unlink()
        with self.assertRaisesRegex(ValueError, f"has none of 02-interfaces.md, 05-risks.md.*{remedy}"):
            self.bind([CODE])
        self.inventory(FIXTURE)  # listed from a manifest outside any run, as the mirror's
        with self.assertRaisesRegex(ValueError, f"listed from a map run's snapshot.*{remedy}"):
            self.bind([CODE])

    def test_an_incremental_map_marks_the_lines_that_cite_changed_code(self):
        claims = [{"phase_file": "05-risks.md", "line": line, "section": "", "cites": ["app/a.py"], "reason": "modified"}
                  for line in (3, 2)] + [{"phase_file": "03-flows.md", "line": 9, "cites": [], "reason": "removed"}]
        self.change_set("incremental", claims=claims)
        documents = self.bind([CODE])["map"]["documents"]
        self.assertEqual([document.get("stale") for document in documents], [None, [2, 3]])

    def test_the_estimate_counts_the_documents_once_per_job(self):
        bound = self.bind([CODE], budget=60000)
        self.bound_map = None
        withheld = self.bind([CODE], budget=60000)
        per_job = sum(document["bytes"] for document in bound["map"]["documents"]) // composition.BYTES_PER_TOKEN
        grown = (bound["token_estimate"]["discovery"]["low"]["cache_creation"]
                 - withheld["token_estimate"]["discovery"]["low"]["cache_creation"])
        self.assertEqual(grown, per_job * len(bound["jobs"]))
        prepared_path = self.root / "PREPARED-EST.json"
        prepared_path.write_text(json.dumps(bound), encoding="utf-8")
        run = subprocess.run([sys.executable, "-m", "daodan.core.composition", "estimate", "--prepared",
                              str(prepared_path)], cwd=SCRIPTS.parents[1], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout), bound["token_estimate"])

    def test_passive_coverage_without_a_report_reaches_review_without_inventing_alerts(self):
        from unittest import mock
        from daodan.core import flows, observed_entries

        links = {"entries": [], "gaps": [{"site": "app", "reason": "passive_scan_not_started"}],
                 "source_gaps": [{"source": observed_entries.FILE, "kind": "observations_stale",
                                  "detail": "Old snapshot.", "remedy": "Repeat exploration."}]}
        with mock.patch.object(flows, "read_cached_links", return_value=("key", links)):
            prepared = self.bind([CODE], budget=60000)
        self.assertIn("Old snapshot. Repeat exploration.", prepared["gaps"])
        self.assertTrue(any("passive_scan_not_started" in gap for gap in prepared["gaps"]))
        self.assertFalse(any("passive" in job for job in prepared["jobs"]))

    def test_only_the_job_that_reads_the_handler_carries_its_alerts(self):
        from unittest import mock
        from daodan.core import flows, observed_entries
        item = {"kind": "artifact", "record_key": "zap:app", "locator": "/alerts/0", "origin": "tool-reported",
                "alert": {"rule": "10020", "name": "Header", "risk": "Medium", "confidence": "High", "method": "GET",
                          "url": "/", "cwe": 1021, "exact": True}}
        links = {"entries": [{"symbol": "app/a.py::home", "schema": "/", "passive": [item]}, {"symbol": "web/c.ts::x"}],
                 "passive": [{"root": "app", "coverage": "complete", "alert_without_entry": 1}]}
        with mock.patch.object(flows, "read_cached_links", return_value=("key", links)):
            prepared = self.bind([CODE, TYPESCRIPT], budget=60000)
            carried = [job["passive"] for job in prepared["jobs"] if "passive" in job]
            self.assertEqual(carried, [[{"handler": "app/a.py::home", **item}]])
            self.assertTrue(all("app/a.py" in job["paths"] for job in prepared["jobs"] if "passive" in job))
            self.assertIn("passive scan of app: 1 alerts without a single handler", prepared["gaps"])
            self.assertNotIn("passive", json.dumps(prepared["map"]))
            for mode in ("full-context", "verification"):
                self.assertFalse(any("passive" in job for job in self.bind([CODE], extra={"input_mode": mode})["jobs"]))
            self.change_set("incremental", files={"modified": ["app/a.py"], "added": [], "removed": []})
            changed = self.bind([CODE], budget=60000)
            self.assertFalse(any("passive" in job for job in changed["jobs"]))
            self.assertIn("passive alerts withheld for app/a.py: changed since the map run", changed["gaps"])
        with mock.patch.object(flows, "read_cached_links", return_value=None), \
                mock.patch.object(observed_entries, "stored", return_value=[{"root": "app", "passive": {"coverage": "complete"}}]):
            stale = self.bind([CODE], budget=60000)
        self.assertFalse(any("passive" in job for job in stale["jobs"]))
        self.assertIn("passive alerts withheld: the map run's links are not current", stale["gaps"])

    def test_bind_prints_the_jobs_that_carry_the_map(self):
        (self.root / "roster.json").write_text(json.dumps(self.review([CODE])), encoding="utf-8")
        coverage = {"files": str(self.files), "root": str(self.root), "budget": 60000}
        (self.root / "bindings.json").write_text(json.dumps({**BINDINGS, "coverage": coverage, "map": self.bound_map}),
                                                 encoding="utf-8")
        run = subprocess.run([sys.executable, "-m", "daodan.core.composition", "bind", "--roster",
                              str(self.root / "roster.json"), "--bindings", str(self.root / "bindings.json"),
                              "--out", str(self.root / "prepared.json")],
                             cwd=SCRIPTS.parents[1], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        jobs = len(json.loads((self.root / "prepared.json").read_text(encoding="utf-8"))["jobs"])
        self.assertEqual(json.loads(run.stdout)["map"],
                         {"jobs": jobs, "documents": self.documents, "recommendation": "none"})


class MapAccountTest(MapCase):
    def test_a_job_that_did_not_read_the_map_closes_none_of_its_files(self):
        prepared = self.bind([CODE], budget=10**6)
        job = prepared["jobs"][0]
        first, second = self.documents
        cases = [(self.paths, {}, f"map not read: {first}, {second}"),
                 ([*self.paths, first], {}, f"map not read: {second}"),
                 ([*self.paths, *(str(self.root / path) for path in self.documents)], {}, None),
                 ([*self.paths, first], {second: "blocked by Secretlint"},
                  f"partial context: {second}: blocked by Secretlint")]
        for read, partial, note in cases:
            with self.subTest(read=read, partial=partial):
                report = composition.account(prepared, {job["job_id"]: result(job, read=read, partial=partial)},
                                             self.root)
                states = {(cell["status"], cell["note"]) for cell in report["cells"] if cell["job_id"] == job["job_id"]}
                self.assertEqual(states, {("open", note)} if note else {("covered", "")})

    def test_a_document_changed_or_removed_since_the_bind_closes_none_of_the_files(self):
        prepared = self.bind([CODE], budget=10**6)
        job = prepared["jobs"][0]
        first, second = self.documents
        delivered = {job["job_id"]: result(job, read=[*self.paths, *self.documents])}
        (self.root / first).write_text("# rewritten after the bind\n", encoding="utf-8")
        (self.root / second).unlink()
        report = composition.account(prepared, delivered, self.root)
        states = {(cell["status"], cell["note"]) for cell in report["cells"] if cell["job_id"] == job["job_id"]}
        self.assertEqual(states, {("open", f"map changed: {first}, {second}")})


if __name__ == "__main__":
    unittest.main()
