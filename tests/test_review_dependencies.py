"""Changeset selection and handoff from two maps, without executing the files they describe."""
import json
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from daodan.core import composition, review_dependencies, review_roster, snapshot

REACT = "senior-review:react-auditor"
UI = "senior-review:ui-coherence-auditor"
TAURI = "senior-review:tauri-auditor"
DEPENDENCY = "senior-review:dependency-auditor"
CODE = "senior-review:code-auditor"
MANIFEST = "lib/package.json"
CANDIDATE = {"root": "/project", "target": "."}
UNITS = [{"paths": ["."], "technologies": ["tauri"]}, {"paths": ["lib"], "technologies": ["react"]}]
STACK = {**CANDIDATE, "units": UNITS}


def change(path=MANIFEST):
    return f"--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n-old\n+new\n"


def compute(diff, context, *, shape="branch", **options):
    return review_roster.compute(shape, diff, None, None, False, context=context, **options)


def jobs(result, selection="automatic"):
    bindings = {"candidate": result["grounding"]["candidate"], "knowledge_selection": "",
                "selection": selection}
    return composition.bind(result, bindings, composition.DEFAULT_ROOT)["jobs"]


class ManifestTests(unittest.TestCase):
    def test_automatic_routes_reach_all_atomic_catalog_roles(self):
        entries = {item["id"]: item for item in composition.load_catalog(composition.DEFAULT_ROOT)["entries"]}
        roles = set(review_roster.DEEP_ROSTER)
        for group in review_roster.KIND_ROSTER.values():
            roles.update(group)
        for table in (review_roster.LANGUAGE_ROLE, review_roster.TECHNOLOGY_ROLE, review_roster.SIGNAL_ROLE):
            roles.update(table.values())
        reached = {leaf for role in roles for leaf in composition.leaf_roles(role, entries)}
        self.assertEqual(reached, {key for key, entry in entries.items() if entry["kind"] == "role"})

    def test_owner_only_with_an_explicit_gap_and_no_invented_reads(self):
        for path in (MANIFEST, "lib/package-lock.json"):
            result = compute(change(path), {"candidate": CANDIDATE}, technologies=STACK)
            self.assertEqual(result["signals"]["technologies"], ["react"])
            self.assertEqual(result["signals"]["production_files"], 0)
            self.assertEqual(result["grounding"]["read_scope"], [path])
            self.assertIn(REACT, result["roster"])
            self.assertIn(UI, result["roster"])
            self.assertNotIn(TAURI, result["roster"])
            self.assertTrue(any("consumers unknown" in gap for gap in result["gaps"]))

    def test_unbound_unit_and_content_basis_do_not_gain_the_manifest_owner(self):
        for context in ({"candidate": {**CANDIDATE, "target": "other"}},
                        {"candidate": CANDIDATE, "review_basis": "content", "conclusion_paths": [MANIFEST]}):
            result = compute(change(), context, technologies=STACK)
            self.assertNotIn(REACT, result["roster"])
            self.assertNotIn("dependency_impact", result["grounding"]["graph"])

    def test_renamed_manifest_keeps_the_old_name(self):
        diff = "diff --git a/lib/package.json b/archive.txt\nrename from lib/package.json\nrename to archive.txt\n"
        result = compute(diff, {"candidate": CANDIDATE}, technologies=STACK)
        self.assertIn(DEPENDENCY, result["roster"])
        self.assertIn(REACT, result["roster"])
        self.assertEqual(result["rigor"], "deep")

    def test_changed_request_and_pin_scoped_to_the_review(self):
        def stack(version):
            return {"units": [{"paths": ["lib"], "resolved_libraries": [
                {"ecosystem": "npm", "alias": "short", "name": "@lib/icons", "version": version,
                 "path": "lib/package-lock.json"}]}]}
        lock = "lib/package-lock.json"
        changes = review_dependencies._changes(stack("1"), stack("2"), {lock}, change(lock), [])
        self.assertEqual(changes, [(lock, ("lib",), "npm", "@lib/icons", "short")])
        self.assertFalse(review_dependencies._changes(stack("1"), stack("2"), {MANIFEST}, change(), []))

    def test_a_version_that_another_file_gives_changes_the_requests_that_take_it(self):
        """The catalog of a workspace, and a file of constraints, ask for nothing. What changes with one of their lines
        is the request of each unit that takes its version there."""
        for site in ("pnpm-workspace.yaml", "lib/requirements/constraints.txt"):
            def stack(version):
                return {"units": [{"paths": ["lib"], "libraries": [
                    {"ecosystem": "npm", "name": "icons", "version": version, "path": MANIFEST, "line": 1,
                     "version_from": f"{site}#L3"},
                    {"ecosystem": "npm", "name": "unrelated", "version": "1", "path": MANIFEST, "line": 2}]}]}
            gaps = []
            changes = review_dependencies._changes(stack("1"), stack("2"), {site}, change(site), gaps)
            self.assertEqual((changes, gaps), ([(site, ("lib",), "npm", "icons", "icons")], []))

    def test_versionless_request_uses_only_changed_declaration_lines(self):
        data = {"units": [{"paths": ["lib"], "libraries": [
            {"ecosystem": "npm", "name": name, "path": MANIFEST, "line": line}
            for line, name in enumerate(("icons", "unrelated"), 1)]}]}
        changes = review_dependencies._changes(data, data, {MANIFEST}, change(), [])
        self.assertEqual([row[3] for row in changes], ["icons"])

    def test_the_line_of_a_versionless_request_is_read_in_its_own_file(self):
        """An archive that a catalog names has no version. Line 1 of the catalog is not line 1 of the manifest."""
        site = "pnpm-workspace.yaml"
        for given, expected in ((site, []), (f"{site}#L2", []), (f"{site}#L1", ["icons"])):
            data = {"units": [{"paths": ["lib"], "libraries": [
                {"ecosystem": "npm", "name": "icons", "path": MANIFEST, "line": 1, "version_from": given}]}]}
            with self.subTest(given=given):
                changes = review_dependencies._changes(data, data, {site}, change(site), [])
                self.assertEqual([row[3] for row in changes], expected)

    def test_bad_units_disclose_a_gap_without_disabling_manifest_review(self):
        for broken in (None, {"paths": None}, {"paths": ["lib"], "technologies": None}):
            r = compute(change(), {"candidate": CANDIDATE}, technologies={**STACK, "units": [broken]})
            self.assertIn(DEPENDENCY, r["roster"])
            self.assertTrue(any("invalid build unit" in gap for gap in r["gaps"]))

    def test_foreign_technology_locator_cannot_nominate_a_unit(self):
        for key in ("manifest", "repo_revision", "created_at", "parser_fingerprint"):
            result = compute(change(), {"candidate": {**CANDIDATE, key: "new"}}, technologies={**STACK, key: "old"})
            self.assertNotIn(REACT, result["roster"])
            self.assertIn(DEPENDENCY, result["roster"])

    def test_light_retains_signal_roles_even_without_context(self):
        r = compute(change("Page.tsx"), {}, shape="light")
        prepared = composition.bind(r, {"candidate": CANDIDATE, "knowledge_selection": ""}, composition.DEFAULT_ROOT)
        only, = prepared["jobs"]
        self.assertIn(REACT, only["specialist_ids"])

    def test_exclusion_is_consistent_but_cannot_erase_a_source_obligation(self):
        decision = {"specialist_id": REACT, "scope_id": "candidate", "candidate": CANDIDATE,
                    "status": "not-applicable", "evidence": [{"path": MANIFEST, "reason": "test runner only"}]}
        ctx = {"candidate": CANDIDATE, "catalog": composition.load_catalog(composition.DEFAULT_ROOT),
               "applicability": [decision]}
        for selection in ("automatic", [CODE]):
            r = compute(change(), ctx, technologies=STACK)
            self.assertNotIn(REACT, r["roster"])
            self.assertFalse(any(REACT in j["specialist_ids"] for j in jobs(r, selection)))
            required = {"sources": [{"path": "lib/view.tsx", "specialist_ids": [REACT]}]}
            r = compute(change(), {**ctx, **required}, technologies=STACK)
            self.assertTrue(any(REACT in j["specialist_ids"] for j in jobs(r, selection)))

    def test_dispatch_requires_exact_jobs_once_and_critic(self):
        ctx = {"candidate": CANDIDATE, "catalog": composition.load_catalog(composition.DEFAULT_ROOT)}
        r = compute(change(), ctx, technologies=STACK)
        plan = composition.bind(r, {"selection": [CODE], "candidate": CANDIDATE, "knowledge_selection": ""},
                                composition.DEFAULT_ROOT)
        wave = {"jobs": plan["jobs"][::-1], "critic": True}
        self.assertEqual(review_roster.check(plan, wave), [])
        self.assertTrue(review_roster.check(plan, {**wave, "roles": []}))
        self.assertTrue(review_roster.check(plan, {**wave, "critic": 1}))
        for bad in ([], wave["jobs"][1:], wave["jobs"] * 2):
            self.assertTrue(review_roster.check(plan, {**wave, "jobs": bad}))
        for key in ("role", "job_id", "candidate", "specialist_ids", "scope_id", "context_paths", "body_sha256"):
            broken = deepcopy(wave)
            broken["jobs"][0][key] = "changed"
            self.assertTrue(review_roster.check(plan, broken), key)
        self.assertTrue(review_roster.check(plan, {**wave, "critic": False}))

    def test_cli_distinguishes_preflight_from_an_exact_queued_wave(self):
        from contextlib import redirect_stdout
        from io import StringIO

        roster = compute(change(), {"candidate": CANDIDATE}, technologies=STACK)
        plan = composition.bind(roster, {"candidate": CANDIDATE, "selection": "automatic", "knowledge_selection": ""},
                                composition.DEFAULT_ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            req, queue = Path(tmp) / "request.json", Path(tmp) / "queue.json"
            for request, wave, expected, checked in (
                (roster, {"roles": [CODE]}, 0, False),
                (plan, {"roles": [CODE]}, 1, True),
                (plan, {"jobs": plan["jobs"], "critic": True}, 0, True),
            ):
                req.write_text(json.dumps(request), encoding="utf-8")
                queue.write_text(json.dumps(wave), encoding="utf-8")
                with redirect_stdout(StringIO()) as output:
                    rc = review_roster.main(["check", "--roster", str(req), "--dispatch", str(queue)])
                self.assertEqual(rc, expected)
                report = json.loads(output.getvalue())
                self.assertEqual(report["conforms"], rc == 0)
                self.assertEqual(report["dispatch_checked"], checked)

    def test_context_is_batched_and_estimated_without_dropping_paths(self):
        def prepared(n):
            rows = [{"file": str(i) + ".tsx", "seed": str(i) + ".tsx", "depth": 0} for i in range(n)]
            with patch.object(review_dependencies, "impact", return_value=(STACK, rows, [], set())):
                r = compute(change(), {"candidate": CANDIDATE}, dependency_maps=("base", "candidate"))
            return composition.bind(r, {"candidate": CANDIDATE, "knowledge_selection": "", "selection": [CODE]},
                                    composition.DEFAULT_ROOT)
        few, many = prepared(1), prepared(1000)
        self.assertEqual(len(few["jobs"]), len(many["jobs"]))
        self.assertGreater(many["token_estimate"]["total"]["high"]["total"],
                           few["token_estimate"]["total"]["high"]["total"])
        react, = [j for j in many["jobs"] if REACT in j["specialist_ids"]]
        self.assertEqual(react["context_unknown"], 1000)
        self.assertGreater(len(react["context_batches"]), 1)
        self.assertEqual(sum(react["context_batches"]), len(react["context_paths"]))


class MappedTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve()
        tree = self.folder / "src"
        for name, body in {
            "lib/colors.ts": 'import { color } from "@lib/theme/dark"; export const blue = color();',
            "lib/index.ts": 'import { blue } from "./colors"; export const ink = blue;',
            "web/Screen.tsx": 'import { ink } from "../lib/index"; export const Screen = () => <b>{ink}</b>;',
            "web/Other.tsx": 'import "@lib/theme";',
            "lib/spec/tool.tsx": 'import "tool";',
            "lib/other.tsx": 'import "@lib/theme-extra";',
            "lib/nested/Shell.tsx": 'import "@lib/theme";',
            "lib/native.py": 'print("not run")',
        }.items():
            (tree / name).parent.mkdir(parents=True, exist_ok=True)
            (tree / name).write_text(body, encoding="utf-8")
        self.maps = (self.folder / "before.sqlite", self.folder / "after.sqlite")
        self.context = {"catalog": composition.load_catalog(composition.DEFAULT_ROOT)}
        self.stacks = {}
        for n, (side, path) in enumerate(zip(("base", "candidate"), self.maps), 1):
            (tree / MANIFEST).write_text(json.dumps({"dependencies": {"@lib/theme": str(n)}}), encoding="utf-8")
            snapshot.read_project(tree, path)
            with snapshot.open_snapshot(path) as store:
                self.context[side] = snapshot._snapshot_info(store)
            self.stacks[path] = {"units": [
                {"paths": ["lib"], "technologies": [], "libraries": [
                    {"path": MANIFEST, "ecosystem": "npm", "name": "@lib/theme", "version": str(n)}]},
                {"paths": ["web"], "technologies": ["stripe"]},
                {"paths": ["lib/nested"], "technologies": ["tauri"]}]}
        # Only preparation and external index outputs are supplied. SQLite import edges are real.
        self.enterContext(patch("daodan.core.premap.current", return_value={}))
        self.enterContext(patch("daodan.core.technologies.fresh", side_effect=lambda path, **kw: self.stacks[path]))
        self.index = self.enterContext(patch("daodan.core.engine_pass.indexed_dependencies",
                                             return_value=(None, [], False)))

    def roster(self, shape="branch"):
        return compute(change(), self.context, shape=shape, dependency_maps=self.maps)

    def test_two_hops_survive_explicit_selection_without_widening_conclusions(self):
        result = self.roster()
        self.assertEqual(result["grounding"]["conclusion_paths"], [MANIFEST])
        affected = ["lib/colors.ts", "lib/index.ts", "web/Screen.tsx"]
        self.assertEqual(result["grounding"]["read_scope"], sorted([MANIFEST, *affected]))
        rows = result["grounding"]["graph"]["dependency_impact"]
        self.assertEqual(rows[-1], {"file": affected[2], "via": affected[1], "seed": affected[0], "depth": 2})
        self.assertIn(REACT, result["roster"])
        self.assertIn(UI, result["roster"])
        self.assertNotIn(TAURI, result["roster"])
        self.assertNotIn("senior-review:stripe-auditor", result["roster"])
        bound = jobs(result, [CODE])
        react = [job for job in bound if REACT in job["specialist_ids"]]
        self.assertEqual(len(react), 1)
        self.assertEqual(react[0]["context_paths"], affected)
        self.assertTrue(any(UI in job["specialist_ids"] for job in bound))

    def test_light_folds_all_members_into_one_job(self):
        result = self.roster("light")
        self.assertEqual(result["roster"], [CODE])
        self.assertEqual(result["rigor"], "standard")
        only, = jobs(result)
        self.assertEqual(only["specialist_ids"].count(REACT), 1)
        self.assertIn("web/Screen.tsx", only["context_paths"])

    def test_test_only_and_local_imports_do_not_activate_production_roles(self):
        for name in ("tool", "./colors", "@lib/unused"):
            for data in self.stacks.values():
                data["units"][0]["libraries"][0]["name"] = name
            result = self.roster()
            self.assertNotIn(REACT, result["roster"])
            self.assertEqual(result["grounding"]["read_scope"], [MANIFEST])
            self.assertTrue(any("no mapped production import" in gap for gap in result["gaps"]))

    def test_native_reference_uses_the_package_identity(self):
        for data in self.stacks.values():
            data["units"][0]["libraries"][0].update(ecosystem="pypi", name="pillow")
        self.index.return_value = (None, [{"manager": "pip", "package": "Pillow", "path": "lib/native.py"}], True)
        result = self.roster()
        self.assertIn("senior-review:python-auditor", result["roster"])
        self.assertTrue(any("partial external" in gap for gap in result["gaps"]))

    def test_foreign_candidate_and_stale_query_supply_no_paths(self):
        with patch("daodan.core.snapshot.query_gate", return_value={"reason": "source changed"}):
            result = self.roster()
            self.assertNotIn(REACT, result["roster"])
            self.assertIn("source changed", " ".join(result["gaps"]))
        self.context["candidate"]["created_at"] = "not that snapshot"
        result = self.roster()
        self.assertNotIn(REACT, result["roster"])
        self.assertEqual(result["grounding"]["read_scope"], [MANIFEST])
        self.assertIn("binding mismatched", " ".join(result["gaps"]))
        self.index.assert_not_called()

    def test_missing_alias_of_the_same_target_keeps_its_own_gap(self):
        for data in self.stacks.values():
            libs = data["units"][0]["libraries"]
            libs[0]["package_name"] = "theme"
            libs.append({**libs[0], "name": "missing-alias"})
        r = self.roster()
        self.assertTrue(any("as missing-alias" in g for g in r["gaps"]))
        self.assertEqual(r["grounding"]["graph"]["dependency_impact"][0]["packages"][0]["alias"], "@lib/theme")

    def test_partial_stack_keeps_a_unit_lead_separate_from_consumers(self):
        for stack in self.stacks.values():
            stack["units"][0]["technologies"] = ["stripe"]
        self.stacks[self.maps[1]]["gaps"] = ["one unit incomplete"]
        r = self.roster()
        self.assertIn("senior-review:stripe-auditor", r["roster"])
        self.assertIn(MANIFEST, r["grounding"]["graph"]["dependency_uncertain"])
        self.assertNotIn(MANIFEST, [item["file"] for item in r["grounding"]["graph"]["dependency_impact"]])

    def test_standalone_candidate_requires_live_source_freshness(self):
        (self.folder / "src/new.tsx").write_text('import "@lib/theme";')
        r = self.roster()
        self.assertNotIn("dependency_impact", r["grounding"]["graph"])
        self.assertTrue(any("files changed" in g for g in r["gaps"]))

    def test_unknown_use_keeps_the_owner_but_proved_test_use_does_not(self):
        for data in self.stacks.values():
            data["units"][0]["technologies"] = ["react"]
            data["units"][0]["libraries"][0]["name"] = "tool"
        self.assertNotIn(REACT, self.roster()["roster"])
        for data in self.stacks.values():
            data["units"][0]["libraries"][0]["name"] = "no-index"
        self.assertIn(REACT, self.roster()["roster"])

    def test_passive_evidence_only_for_exact_scoped_handlers_of_the_candidate(self):
        alert = {"handler": "lib/colors.ts::render", "alert": {"exact": True}, "origin": "tool-reported"}
        other = {**alert, "handler": "web/Other.tsx::other"}
        with patch("daodan.core.passive.held", return_value=([alert, other, {**alert, "alert": {"exact": False}}], [])):
            r = compute(change("lib/colors.ts"), self.context, passive_map=self.maps[1])
            security = "senior-review:security-auditor"
            self.assertIn(security, r["roster"])
            assigned = jobs(r, ["senior-review:local-correctness-auditor"])
            carrying = [j for j in assigned if "passive" in j]
            self.assertTrue(carrying)
            self.assertTrue(all(j["passive"] == [alert] for j in carrying))
            self.context["candidate"]["created_at"] = "foreign"
            stale = compute(change("lib/colors.ts"), self.context, passive_map=self.maps[1])
            self.assertNotIn("passive", stale["grounding"])
            self.assertNotIn(security, stale["roster"])


class DependencyCliTests(unittest.TestCase):
    def test_roster_reads_fresh_package_records_and_delivers_each_reached_view(self):
        self.check_cli("1.0.0", "2.0.0")

    def test_archive_update_can_use_the_declaration_site(self):
        self.check_cli("https://example.invalid/a.tgz", "https://example.invalid/b.tgz")

    def test_lazy_literal_and_unresolved_loader_beside_static_import(self):
        self.check_cli("1.0.0", "2.0.0", extra={
            "Lazy.tsx": 'const load = () => import("theme");',
            "Maybe.tsx": 'const load = name => import(name);',
        })

    def test_dependency_only_used_by_dynamic_loaders(self):
        self.check_cli("1.0.0", "2.0.0", sources={"Lazy.tsx": 'const load = () => import("theme");'})
        self.check_cli("1.0.0", "2.0.0", sources={"Maybe.tsx": 'const load = name => import(name);'})

    def test_three_hops_include_the_intermediate_module(self):
        self.check_cli("1.0.0", "2.0.0", extra={
            "first.ts": 'import "./index";',
            "second.ts": 'import "./first";',
            "Third.tsx": 'import "./second";',
        })

    def check_cli(self, old, new, extra=None, sources=None):
        from daodan.core import pipeline

        # No external program. Use Daodan's npm reader, module graph and store receipts.
        npm = {"id": "npm", "category": "tool", "name": "npm", "kind": "project",
               "signs": [{"source": "stack-analyser", "strength": "declared", "path": "package.json",
                          "sign": "file", "value": "package.json", "line": None}]}
        scanner = {"ran": ["stack-analyser"], "found": [npm], "gaps": [],
                   "checkers": [{"checker": "stack-analyser", "state": "ran"}]}
        with tempfile.TemporaryDirectory() as tmp, patch("daodan.core.stack_recognition.run", return_value=scanner):
            folder = Path(tmp).resolve()
            project = folder / "project"
            project.mkdir()
            sources = sources or {"index.ts": 'import "theme";\n', "Loading.tsx": 'import "./index";\n',
                                  "Recovery.tsx": 'import "./index";\n', **(extra or {})}
            for name, content in sources.items():
                (project / name).write_text(content, encoding="utf-8")
            context = {"catalog": composition.load_catalog(composition.DEFAULT_ROOT)}
            paths, contents = [], []
            for side, version in (("base", old), ("candidate", new)):
                data = {"name": "example", "dependencies": {"theme": version}}
                contents.append(json.dumps(data))
                (project / "package.json").write_text(contents[-1], encoding="utf-8")
                manifest = folder / side / "manifest.sqlite"
                manifest.parent.mkdir()
                snapshot.read_project(project, manifest)
                pipeline.run(manifest, stop="find_modules", fast_scan=True)
                paths.append(str(manifest))
                with snapshot.open_snapshot(manifest) as store:
                    context[side] = snapshot._snapshot_info(store)
            (folder / "context.json").write_text(json.dumps(context), encoding="utf-8")
            diff = change("package.json").replace("-old", "-" + contents[0]).replace("+new", "+" + contents[1])
            (folder / "diff").write_text(diff, encoding="utf-8")
            dest = folder / "result.json"
            code = review_roster.main(["compute", "--shape", "branch", "--dependency-maps", *paths,
                                       "--context", str(folder / "context.json"), "--diff", str(folder / "diff"),
                                       "--out", str(dest)])
            self.assertEqual(code, 0)
            result = json.loads(dest.read_text(encoding="utf-8"))
            self.assertIn(REACT, result["roster"], result["gaps"])
            job, = [job for job in jobs(result) if REACT in job["specialist_ids"]]
            expected = sorted(sources)
            self.assertEqual(job["context_paths"], expected)
            self.assertEqual(job["context_bytes"], sum((project / p).stat().st_size for p in expected))
            self.assertEqual(job["context_unknown"], 0)
            graph = result["grounding"]["graph"]
            proven = {row["file"] for row in graph["dependency_impact"]}
            if "Lazy.tsx" in sources:
                self.assertIn("Lazy.tsx", proven)
            if "Maybe.tsx" in sources:
                self.assertNotIn("Maybe.tsx", proven)
                self.assertIn("Maybe.tsx", graph["dependency_uncertain"])
