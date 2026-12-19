"""Changeset selection and handoff from two maps, without executing the files they describe."""
import json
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

    def test_versionless_request_uses_only_changed_declaration_lines(self):
        data = {"units": [{"paths": ["lib"], "libraries": [
            {"ecosystem": "npm", "name": name, "path": MANIFEST, "line": line}
            for line, name in enumerate(("icons", "unrelated"), 1)]}]}
        changes = review_dependencies._changes(data, data, {MANIFEST}, change(), [])
        self.assertEqual([row[3] for row in changes], ["icons"])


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
        self.enterContext(patch("daodan.core.premap.state", return_value={"state": "fresh"}))
        self.enterContext(patch("daodan.core.premap.load_record", return_value={}))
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


class DependencyCliTests(unittest.TestCase):
    def test_roster_reads_fresh_package_records_and_delivers_each_reached_view(self):
        self.check_cli("1.0.0", "2.0.0")

    def test_archive_update_can_use_the_declaration_site(self):
        self.check_cli("https://example.invalid/a.tgz", "https://example.invalid/b.tgz")

    def check_cli(self, old, new):
        from daodan.core import technologies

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
            (project / "index.ts").write_text('import "theme";\n', encoding="utf-8")
            for name in ("Loading", "Recovery"):
                (project / f"{name}.tsx").write_text('import "./index";\n', encoding="utf-8")
            context = {"catalog": composition.load_catalog(composition.DEFAULT_ROOT)}
            paths, contents = [], []
            for side, version in (("base", old), ("candidate", new)):
                data = {"name": "example", "dependencies": {"theme": version}}
                contents.append(json.dumps(data))
                (project / "package.json").write_text(contents[-1], encoding="utf-8")
                manifest = folder / side / "manifest.sqlite"
                manifest.parent.mkdir()
                snapshot.read_project(project, manifest)
                technologies.ensure(manifest)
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
            self.assertEqual(job["context_paths"], ["Loading.tsx", "Recovery.tsx", "index.ts"])
