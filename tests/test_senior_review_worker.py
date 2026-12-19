"""senior-review ships its own isolated worker for jobs, verifier and the critic.

Pinned: the worker is a registered agent with four tools (Read, Write, Glob, Grep — no Bash),
so reads stay verifiable and no shell/temp escape is available; it is support, never a reviewer
the catalog offers; the roster lets the coordinator dispatch it; only a verification check it
delivers counts, never one from the host's generic worker; and the plugin wires PreToolUse guard.
The worker of a job with `map_run` is the same one plus map tools the server annotates read-only.
"""

import ast
import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PLUGIN = REPO_ROOT / "plugins/senior-review"

from daodan.core import composition  # noqa: E402
from daodan.core import review_experience  # noqa: E402
from daodan.core import review_roster  # noqa: E402

WORKER = "senior-review:isolated-worker"
MAP_WORKER = "senior-review:isolated-worker-map"


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    head = text.split("---", 2)[1]
    fields = {}
    for line in head.splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def section(skill: str, start: str, end: str) -> str:
    """The text of a skill from the line opening with `start` to the next `end`."""
    text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    return " ".join((start + text.split("\n" + start, 1)[1].split(end, 1)[0]).split())


class HostExecutionTest(unittest.TestCase):
    """AGENTS.md: the reviewed project's code runs only in Daodan's container. Where a review or an
    investigation may run it, the text asks for the container and makes its absence a gap with the cause."""

    def test_no_review_or_investigation_step_runs_project_code_on_the_host(self):
        for skill, start, end in (("review-quality-gates", "4. The reviewed project's code", "\n## "),
                                  ("investigation-method", "## 4. Reproduction", "\n## "),
                                  ("investigation-method", "## 5. Bisection", "\n## ")):
            with self.subTest(skill=skill, start=start):
                text = section(skill, start, end)
                self.assertIn("Daodan's container", text)
                self.assertIn("never on the host", text)
                self.assertIn("gap with its cause", text)


class AdversarialVerificationAndCostGuardTest(unittest.TestCase):
    """Verification uses one isolated adversarial verifier per finding under a dynamic 25%-of-discovery budget."""

    def test_single_verifier_and_dynamic_cost_guard_contracts(self):
        panel = (PLUGIN / "skills/review-quality-gates/references/verification-panel.md").read_text(encoding="utf-8")
        prompts = (PLUGIN / "skills/review-quality-gates/references/panel-and-critic-prompts.md").read_text(encoding="utf-8")
        team = (PLUGIN / "skills/review-consolidation/references/team-review.md").read_text(encoding="utf-8")
        code = (PLUGIN / "skills/review-consolidation/references/code-review.md").read_text(encoding="utf-8")
        light = (PLUGIN / "skills/review-method/references/light.md").read_text(encoding="utf-8")
        output = (PLUGIN / "skills/review-quality-gates/references/code-review-output.md").read_text(encoding="utf-8")
        readme = (PLUGIN / "README.md").read_text(encoding="utf-8")

        for name, text in (("verification-panel", panel), ("team-review", team), ("code-review", code)):
            with self.subTest(doc=name):
                self.assertIn("25%", text)
                self.assertIn("`Low`", text)
                self.assertIn("file:line", text)
                self.assertIn("pause", text.lower())
                for retired in ("50-75%", "stakes+band", "uncertainty band", "capped at 25",
                                "Lens 0", "Lens 2", "Lens 3", "4-lens"):
                    self.assertNotIn(retired, text)

        for name, text in (("prompts", prompts), ("light", light)):
            with self.subTest(doc=name):
                self.assertIn("file:line", text)
                self.assertIn("PREMISE_REFUTED", text)
                for retired in ("Lens 0", "Lens 2", "Lens 3", "LENS 1 of 4", "LENS 2 of 4", "LENS 3 of 4"):
                    self.assertNotIn(retired, text)

        for name, text in (("team-review", team), ("code-review", code)):
            with self.subTest(dedup=name):
                self.assertIn("cross-file", text.lower())

        for name, text in (("team-review", team), ("code-review-output", output)):
            with self.subTest(note=name):
                self.assertIn("dynamic budget 25% of discovery", text)
                self.assertNotIn("stakes+band", text)
                self.assertNotIn("4-lens", text)

        self.assertIn("25%", readme)
        self.assertIn("file:line", readme)
        self.assertNotIn("lenti 0-3", readme)


class IsolatedWorkerTest(unittest.TestCase):
    def test_registered_agents_exist(self):
        manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        # the reviewers are the application's
        self.assertEqual(manifest["agents"], ["./roles/isolated-worker.md", "./roles/isolated-worker-map.md"])
        for agent in manifest["agents"]:
            self.assertTrue((PLUGIN / agent).is_file())

    def test_worker_has_four_read_only_tools_without_bash(self):
        fields = frontmatter(PLUGIN / "roles/isolated-worker.md")
        self.assertEqual(fields["name"], "isolated-worker")
        self.assertEqual(fields["model"], "inherit")
        self.assertEqual(fields["tools"], "Read, Write, Glob, Grep")
        self.assertNotIn("Bash", fields["tools"])

    def test_map_worker_is_the_worker_plus_map_tools_the_server_annotates_read_only(self):
        fields = frontmatter(PLUGIN / "roles/isolated-worker-map.md")
        self.assertEqual((fields["name"], fields["model"]), ("isolated-worker-map", "inherit"))
        own, *queries = fields["tools"].split(", mcp__")
        self.assertEqual(own, frontmatter(PLUGIN / "roles/isolated-worker.md")["tools"])
        map_plugin = REPO_ROOT / "plugins/codebase-map"
        name = json.loads((map_plugin / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["name"]
        [server] = json.loads((map_plugin / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
        asked = {tool.removeprefix(f"plugin_{name}_{server}__") for tool in queries}
        self.assertEqual(asked, {"codebase_map_graph", "codebase_map_trace"})
        # No guard sees an MCP call: what keeps this worker from recording is the annotation of each tool it has.
        module = ast.parse((REPO_ROOT / "daodan/core/mcp_server.py").read_text(encoding="utf-8"))
        read_only = {node.name for node in ast.walk(module) if isinstance(node, ast.AsyncFunctionDef)
                     and any(ast.unparse(mark) == "expose(annotations=read_only)" for mark in node.decorator_list)}
        self.assertLessEqual(asked, read_only)
        self.assertNotIn("codebase_map_flows", read_only)
        body = (PLUGIN / "roles/isolated-worker-map.md").read_text(encoding="utf-8").split("---", 2)[2]
        shared = (PLUGIN / "roles/isolated-worker.md").read_text(encoding="utf-8").split("---", 2)[2].split("\n\n", 2)[2]
        self.assertIn(shared.strip(), body)
        self.assertIn("map_run", (REPO_ROOT / "daodan/review/reviewer-common.md").read_text(encoding="utf-8"))

    def test_plugin_registers_pretooluse_review_guard_hook(self):
        hooks_path = PLUGIN / "hooks/hooks.json"
        self.assertTrue(hooks_path.is_file())
        data = json.loads(hooks_path.read_text(encoding="utf-8"))
        pre = data["hooks"]["PreToolUse"]
        self.assertEqual(len(pre), 1)
        self.assertIn("Read", pre[0]["matcher"])
        self.assertIn("Grep", pre[0]["matcher"])
        self.assertIn("Write", pre[0]["matcher"])
        self.assertEqual(pre[0]["hooks"][0]["command"], "daodan review_guard --hook")
        self.assertNotIn("async", pre[0]["hooks"][0])
        for rel, needle in (
            ("skills/review-preparation/references/team-review.md", "daodan review_guard write"),
            ("skills/review-consolidation/references/team-review.md", "daodan review_guard close"),
            ("skills/review-preparation/references/code-review.md", "daodan review_guard write"),
            ("skills/review-method/references/code-review-delivery.md", "daodan review_guard close"),
        ):
            with self.subTest(doc=rel):
                self.assertIn(needle, (PLUGIN / rel).read_text(encoding="utf-8"))

    def test_worker_is_not_a_reviewer(self):
        ids = {entry["id"] for entry in composition.load_catalog(composition.DEFAULT_ROOT)["entries"]}
        self.assertNotIn(WORKER, ids)

    def test_roster_allows_dispatch(self):
        self.assertIn(WORKER, review_roster.SUPPORT)
        self.assertIn(MAP_WORKER, review_roster.SUPPORT)
        roster = {"schema": review_roster.SCHEMA, "roster": [], "support": list(review_roster.SUPPORT), "jobs": []}
        self.assertEqual(review_roster.check(roster, {"roles": [WORKER, MAP_WORKER]}), [])

    def test_only_the_plugin_worker_counts_for_a_lens(self):
        review = {"id": "r1", "support": list(review_roster.SUPPORT), "grounding": {"candidate": "c1"}}
        for role, counted in ((WORKER, True), (MAP_WORKER, False), ("general-purpose", False)):  # a verifier asks no map
            delivery = {"review": "r1", "role": role, "status": "delivered", "coverage": "complete",
                        "gaps": [], "candidate": "c1",
                        "check": {"kind": "verification", "lens": 1, "targets": ["F1"],
                                  "input_mode": "verification", "independent": True,
                                  "evidence": ["a.py:3"], "verdict": "REAL"}}
            check = review_experience.lens_check(review, {"d1": delivery}, "F1", 1)
            self.assertEqual(check is not None, counted, role)


if __name__ == "__main__":
    unittest.main()
