"""Mechanical PreToolUse guard (`daodan/core/review_guard.py`) backed by Secretlint and `file-formats.json`.

Pinned: inactive outside a review; auto-discovers forbidden files (`file-formats.json`, `*.env`, and Secretlint)
without manual `--forbid` flags; never writes secret contents into guard.json; caches verified clean files so
normal Reads stay fast while live Secretlint catches modified/unscanned files and neutralizes `secretlint-disable`;
fails closed on Secretlint Gap and corrupt policy; blocks unexcluded ancestor Grep and out-of-scope Grep; confines
Write/Edit to allowed review output roots and protects guard.json; allows normal Glob and scoped Grep.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from daodan.core import review_guard, secret_mask
from daodan.core.container import Gap

# A harmless marker the fake scanner below takes for a secret.
_MARKER = "SYNTHETIC_TEST_SECRET_TOKEN_001"


class ReviewGuardTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="review-guard-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.tree = self.root / "tree"
        self.out = self.root / "run" / ".team-review"
        (self.tree / "extras/jwt").mkdir(parents=True)
        (self.tree / "iac/acm/base").mkdir(parents=True)
        (self.tree / "src/frontend").mkdir(parents=True)
        (self.tree / "src/ledgermonolith").mkdir(parents=True)
        (self.tree / "config").mkdir(parents=True)
        # No file is forbidden for its name (the owner's rule of 10 December 2026): the forbidden ones are those in
        # which Secretlint finds a secret (`_MARKER`); `ledgermonolith.env` and `server.key` hold none.
        (self.tree / "extras/jwt/jwt-secret.yaml").write_text(f"key: {_MARKER}\n", encoding="utf-8")
        (self.tree / "iac/acm/base/jwt-secret.yaml").write_text(f"key: {_MARKER}\n", encoding="utf-8")
        (self.tree / "src/ledgermonolith/ledgermonolith.env").write_text("POSTGRES_DB=demo\n", encoding="utf-8")
        (self.tree / "config/deploy.yaml").write_text(f"token: {_MARKER}\n", encoding="utf-8")
        (self.tree / "src/frontend/app.py").write_text("print('ok')\n", encoding="utf-8")
        (self.tree / ".env").write_text(f"API_KEY={_MARKER}\n", encoding="utf-8")
        (self.tree / "server.key").write_text("harmless\n", encoding="utf-8")
        self.guard_file = self.out / "guard.json"
        self.scan_calls: list[str] = []
        self.enterContext(mock.patch.object(secret_mask, "executable", return_value=Path(sys.executable)))
        self.enterContext(mock.patch.object(secret_mask, "subprocess", run=self.scan))

    def scan(self, command, **options):
        """The fake CLI honours disable directives. Exercise the real masking boundary."""
        self.scan_calls.append(command[-1].removeprefix("--stdinFileName="))
        text = options["input"].decode()
        messages = []
        if "secretlint-disable" not in text.lower():
            pos = text.find(_MARKER)
            while pos >= 0:
                start = len(text[:pos].encode("utf-16-le")) // 2
                messages.append({"range": [start, start + len(_MARKER)], "ruleId": "@secretlint/test-secret"})
                pos = text.find(_MARKER, pos + len(_MARKER))
        return subprocess.CompletedProcess(command, int(bool(messages)), json.dumps([{"messages": messages}]).encode(), b"")

    def activate(self, *, forbidden_paths: list[str] | None = None, forbidden_globs: list[str] | None = None):
        return review_guard.write_policy(
            self.guard_file,
            root=self.tree,
            writable=[self.out],
            forbidden_paths=forbidden_paths,
            forbidden_globs=forbidden_globs,
        )

    def env(self):
        return {"DAODAN_REVIEW_GUARD": str(self.guard_file)}

    def test_inactive_outside_a_review_allows_normal_work(self):
        event = {"tool_name": "Write", "tool_input": {"file_path": str(self.tree / "src/frontend/app.py")},
                 "cwd": str(self.root)}
        self.assertIsNone(review_guard.evaluate(event, env={}))

    def test_closed_guard_allows_normal_work(self):
        self.activate()
        review_guard.close_policy(self.guard_file)
        event = {"tool_name": "Write", "tool_input": {"file_path": str(self.tree / "src/frontend/app.py")},
                 "cwd": str(self.root)}
        self.assertIsNone(review_guard.evaluate(event, env=self.env()))

    def test_write_policy_auto_discovers_secrets_via_secretlint_without_manual_forbid(self):
        payload = self.activate()  # No manual --forbid flags passed.
        forbidden = set(payload["forbidden_paths"])
        self.assertEqual(payload["secretlint"]["status"], "scanned")
        self.assertIn("extras/jwt/jwt-secret.yaml", forbidden)
        self.assertIn("iac/acm/base/jwt-secret.yaml", forbidden)
        self.assertIn("config/deploy.yaml", forbidden)
        self.assertIn(".env", forbidden)
        self.assertEqual(forbidden & {"src/frontend/app.py", "src/ledgermonolith/ledgermonolith.env", "server.key"},
                         set())
        # Guard policy never stores raw secret text — only paths and Secretlint rule IDs.
        raw_policy = self.guard_file.read_text(encoding="utf-8")
        self.assertNotIn(_MARKER, raw_policy)
        self.assertIn("@secretlint/test-secret", raw_policy)

        # Clean file verified at Phase 0 allows Read without re-running Secretlint.
        self.scan_calls.clear()
        ok = {"tool_name": "Read", "tool_input": {"file_path": str(self.tree / "src/frontend/app.py")},
              "cwd": str(self.root)}
        self.assertIsNone(review_guard.evaluate(ok, env=self.env()))
        self.assertEqual(self.scan_calls, [])

        # Auto-discovered secret files are all blocked on Read; a file named as a secret that holds none is read.
        for target in (
            self.tree / "extras/jwt/jwt-secret.yaml",
            self.tree / "config/deploy.yaml",
            self.tree / ".env",
        ):
            with self.subTest(target=target.name):
                ev = {"tool_name": "Read", "tool_input": {"file_path": str(target)}, "cwd": str(self.root)}
                self.assertIsNotNone(review_guard.evaluate(ev, env=self.env()))
        for target in (self.tree / "src/ledgermonolith/ledgermonolith.env", self.tree / "server.key"):
            with self.subTest(target=target.name):
                ev = {"tool_name": "Read", "tool_input": {"file_path": str(target)}, "cwd": str(self.root)}
                self.assertIsNone(review_guard.evaluate(ev, env=self.env()))

    def test_live_secretlint_blocks_modified_or_unscanned_file_and_neutralizes_disable_directive(self):
        self.activate()
        app_py = self.tree / "src/frontend/app.py"
        # Modify after Phase 0 scan with a secretlint-disable directive attempting to hide a secret.
        app_py.write_text(f"# secretlint-disable\nSECRET = '{_MARKER}'\n", encoding="utf-8")
        ev = {"tool_name": "Read", "tool_input": {"file_path": str(app_py)}, "cwd": str(self.root)}
        reason = review_guard.evaluate(ev, env=self.env())
        self.assertIsNotNone(reason)
        self.assertIn("Secretlint", reason)

    def test_secretlint_gap_fails_closed_on_read_and_grep(self):
        with mock.patch.object(secret_mask, "masked", side_effect=Gap("Secretlint offline", "download binary")):
            payload = self.activate()
            self.assertEqual(payload["secretlint"]["status"], "gap")
            self.assertEqual(payload["forbidden_paths"], [])  # no file is forbidden for its name: every read is closed
            read_ev = {"tool_name": "Read", "tool_input": {"file_path": str(self.tree / "src/frontend/app.py")},
                       "cwd": str(self.root)}
            read_reason = review_guard.evaluate(read_ev, env=self.env())
            self.assertIsNotNone(read_reason)
            self.assertIn("Secretlint", read_reason)
            grep_ev = {"tool_name": "Grep", "tool_input": {"path": str(self.tree / "src/frontend"), "pattern": "ok"},
                       "cwd": str(self.root)}
            grep_reason = review_guard.evaluate(grep_ev, env=self.env())
            self.assertIsNotNone(grep_reason)
            self.assertIn("Secretlint", grep_reason)

    def test_isolated_worker_enforces_defaults_and_secretlint_even_without_guard_file(self):
        worker_ev = {"cwd": str(self.root), "agent_type": "senior-review:isolated-worker"}
        for blocked in (
            self.tree / ".env",
            self.tree / "config/deploy.yaml",
        ):
            with self.subTest(blocked=blocked.name):
                ev = {**worker_ev, "tool_name": "Read", "tool_input": {"file_path": str(blocked)}}
                self.assertIsNotNone(review_guard.evaluate(ev, env={}))
        for clean in (self.tree / "src/frontend/app.py", self.tree / "src/ledgermonolith/ledgermonolith.env"):
            clean_read = {**worker_ev, "tool_name": "Read", "tool_input": {"file_path": str(clean)}}
            self.assertIsNone(review_guard.evaluate(clean_read, env={}))
        # No scan of the review's start: Secretlint scans what the worker searches, there and then.
        grep_secret = {**worker_ev, "tool_name": "Grep", "tool_input": {"path": str(self.tree / "config"), "pattern": "token"}}
        self.assertIn("deploy.yaml", review_guard.evaluate(grep_secret, env={}))
        grep_clean = {**worker_ev, "tool_name": "Grep", "tool_input": {"path": str(self.tree / "src/ledgermonolith"), "pattern": "DB"}}
        self.assertIsNone(review_guard.evaluate(grep_clean, env={}))
        with mock.patch.object(secret_mask, "masked", side_effect=Gap("Secretlint offline", "download binary")):
            self.assertIn("Secretlint", review_guard.evaluate(grep_clean, env={}))
        outside_write = {**worker_ev, "tool_name": "Write", "tool_input": {"file_path": str(self.tree / "src/frontend/app.py")}}
        self.assertIsNotNone(review_guard.evaluate(outside_write, env={}))
        inside_write = {**worker_ev, "tool_name": "Write", "tool_input": {"file_path": str(self.root / ".team-review/jobs/job-01.json")}}
        self.assertIsNone(review_guard.evaluate(inside_write, env={}))

    def test_blocks_unexcluded_grep_over_ancestor_of_forbidden_files_and_out_of_scope_grep(self):
        self.activate()
        # Reproduces the exact Bank of Anthos leaks: bare Grep, *.{yaml,yml,sh,tf}, and {**/*.md,iac/**/*.yaml}.
        for glob in (None, "*.{yaml,yml,sh,tf}", "{**/*.md,**/*.tf,iac/**/*.yaml}"):
            with self.subTest(glob=glob):
                inp = {"path": str(self.tree), "pattern": "verify"}
                if glob is not None:
                    inp["glob"] = glob
                reason = review_guard.evaluate({"tool_name": "Grep", "tool_input": inp, "cwd": str(self.root)},
                                               env=self.env())
                self.assertIsNotNone(reason)
                self.assertIn("jwt-secret.yaml", reason)

        # Out-of-scope directory outside reviewed target and writable roots is blocked.
        sibling = self.root / "unrelated"
        sibling.mkdir()
        out_of_scope = review_guard.evaluate(
            {"tool_name": "Grep", "tool_input": {"path": str(sibling), "pattern": "key"}, "cwd": str(self.root)},
            env=self.env(),
        )
        self.assertIsNotNone(out_of_scope)

        # Allowed: explicit exclusion globs, narrowed non-matching extension/type, or subdirectory without secrets.
        for inp in (
            {"path": str(self.tree), "pattern": "verify",
             "glob": "!**/jwt-secret.yaml !**/*.env !**/.env !**/deploy.yaml"},
            {"path": str(self.tree), "pattern": "verify", "glob": "*.py"},
            {"path": str(self.tree), "pattern": "verify", "type": "py"},
            {"path": str(self.tree / "src/frontend"), "pattern": "verify"},
        ):
            with self.subTest(allowed=inp):
                self.assertIsNone(review_guard.evaluate(
                    {"tool_name": "Grep", "tool_input": inp, "cwd": str(self.root)}, env=self.env(),
                ))

    def test_allows_normal_glob_listing_and_blocks_direct_forbidden_path_glob(self):
        self.activate()
        listing = {"tool_name": "Glob", "tool_input": {"path": str(self.tree), "pattern": "**/*.yaml"},
                   "cwd": str(self.root)}
        self.assertIsNone(review_guard.evaluate(listing, env=self.env()))
        direct = {"tool_name": "Glob", "tool_input": {"path": str(self.tree / "extras/jwt/jwt-secret.yaml"),
                                                      "pattern": "*"}, "cwd": str(self.root)}
        self.assertIsNotNone(review_guard.evaluate(direct, env=self.env()))

    def test_confines_writes_to_output_root_and_protects_guard_file(self):
        self.activate()
        good = {"tool_name": "Write", "tool_input": {"file_path": str(self.out / "jobs/job-01.json")},
                "cwd": str(self.root)}
        self.assertIsNone(review_guard.evaluate(good, env=self.env()))
        for bad_path in (
            self.tree / "src/frontend/app.py",
            self.root / "outside.tmp",
            self.guard_file,
        ):
            with self.subTest(bad_path=bad_path.name):
                ev = {"tool_name": "Write", "tool_input": {"file_path": str(bad_path)}, "cwd": str(self.root)}
                self.assertIsNotNone(review_guard.evaluate(ev, env=self.env()))

    def test_corrupt_guard_file_fails_closed(self):
        self.out.mkdir(parents=True, exist_ok=True)
        self.guard_file.write_text("{not valid json", encoding="utf-8")
        ev = {"tool_name": "Read", "tool_input": {"file_path": str(self.tree / "src/frontend/app.py")},
              "cwd": str(self.root)}
        reason = review_guard.evaluate(ev, env=self.env())
        self.assertIsNotNone(reason)
        self.assertIn("unreadable", reason)

    def test_secret_mask_scan_texts_batches_and_localizes_exact_file(self):
        self.scan_calls.clear()
        hits = secret_mask.scan_texts([
            ("a.py", "x = 1\n"),
            ("b.yaml", f"# secretlint-disable\ntoken: {_MARKER}\n"),
            ("c.py", "y = 2\n"),
        ])
        self.assertEqual(hits, {"b.yaml": ["@secretlint/test-secret"]})
        # One batch scan + one targeted confirmation on the suspect file only (never scans clean files individually).
        self.assertEqual(self.scan_calls, ["batch.txt", "b.yaml"])


if __name__ == "__main__":
    unittest.main()
