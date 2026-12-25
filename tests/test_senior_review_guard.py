"""Mechanical PreToolUse guard (`daodan/core/review_guard.py`) backed by the secret check (`secret_mask`) and `file-formats.json`.

Pinned: inactive outside a review; auto-discovers forbidden files (`file-formats.json`, `*.env`, and the secret check)
without manual `--forbid` flags; never writes secret contents into guard.json; caches verified clean files so
normal Reads stay fast while the live check catches modified/unscanned files and reads no `secretlint-disable`;
fails closed on a secret check Gap and corrupt policy; blocks unexcluded ancestor Grep and out-of-scope Grep; confines
Write/Edit to allowed review output roots and protects guard.json; allows normal Glob and scoped Grep; checks UTF-16 and
binary files like any other and forbids those too large to check; checks a link under the name it is read by and the
name of the file it leads to.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from daodan.core import review_guard, secret_mask
from daodan.core.container import Gap
from daodan.secrets import engine

# One synthetic rule exercises the real masking boundary.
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
        # which the secret check finds a secret (`_MARKER`); `ledgermonolith.env` and `server.key` hold none.
        (self.tree / "extras/jwt/jwt-secret.yaml").write_text(f"key: {_MARKER}\n", encoding="utf-8")
        (self.tree / "iac/acm/base/jwt-secret.yaml").write_text(f"key: {_MARKER}\n", encoding="utf-8")
        (self.tree / "src/ledgermonolith/ledgermonolith.env").write_text("POSTGRES_DB=demo\n", encoding="utf-8")
        (self.tree / "config/deploy.yaml").write_text(f"token: {_MARKER}\n", encoding="utf-8")
        (self.tree / "src/frontend/app.py").write_text("print('ok')\n", encoding="utf-8")
        (self.tree / ".env").write_text(f"API_KEY={_MARKER}\n", encoding="utf-8")
        (self.tree / "server.key").write_text("harmless\n", encoding="utf-8")
        self.guard_file = self.out / "guard.json"
        scanner = engine.Engine([engine.Rule("daodan:test-secret", _MARKER)])
        self.enterContext(mock.patch.object(secret_mask, "_engine", return_value=scanner))
        self.scan = self.enterContext(mock.patch.object(scanner, "findings", wraps=scanner.findings))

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
        # Guard policy never stores raw secret text — only paths and rule IDs.
        raw_policy = self.guard_file.read_text(encoding="utf-8")
        self.assertNotIn(_MARKER, raw_policy)
        self.assertIn("daodan:test-secret", raw_policy)

        # Clean file verified at Phase 0 allows Read without checking it again.
        self.scan.reset_mock()
        ok = {"tool_name": "Read", "tool_input": {"file_path": str(self.tree / "src/frontend/app.py")},
              "cwd": str(self.root)}
        self.assertIsNone(review_guard.evaluate(ok, env=self.env()))
        self.scan.assert_not_called()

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

    def test_the_live_check_blocks_a_modified_file_and_reads_no_disable_directive(self):
        self.activate()
        app_py = self.tree / "src/frontend/app.py"
        # Modify after Phase 0 scan with a secretlint-disable directive attempting to hide a secret.
        app_py.write_text(f"# secretlint-disable\nSECRET = '{_MARKER}'\n", encoding="utf-8")
        ev = {"tool_name": "Read", "tool_input": {"file_path": str(app_py)}, "cwd": str(self.root)}
        reason = review_guard.evaluate(ev, env=self.env())
        self.assertIsNotNone(reason)
        self.assertIn("secret check", reason)

    def test_a_link_is_checked_under_the_name_it_is_read_by_and_the_name_of_the_file_it_is(self):
        """A rule can read a file for its name (an environment file's named settings): a `.env` that is a link to
        `settings.conf`, or the reverse, is checked live under both names, since no link is verified by its path."""
        value = "".join(["chosen", "Passw0rd", "ForTheTestDb"])  # 26 characters, built at run time
        named = engine.Engine([engine.Rule("daodan:test-env-setting", r"PASSWORD=(\w{20,})", take=1,
                                           path=r"(^|/)\.env$")])
        folder = self.tree / "links"
        folder.mkdir()
        with mock.patch.object(secret_mask, "_engine", return_value=named):
            for real, link in (("settings.conf", ".env"), (".env", "settings.conf")):
                with self.subTest(link=f"{link} -> {real}"):
                    for path in folder.iterdir():
                        path.unlink()
                    (folder / real).write_text(f"DB_PASSWORD={value}\n", encoding="utf-8")
                    (folder / link).symlink_to(real)
                    self.activate()
                    read = {"tool_name": "Read", "tool_input": {"file_path": str(folder / link)},
                            "cwd": str(self.root)}
                    self.assertIsNotNone(review_guard.evaluate(read, env=self.env()))
            (folder / ".env").unlink()
            self.activate()
            plain = {"tool_name": "Read", "tool_input": {"file_path": str(folder / "settings.conf")},
                     "cwd": str(self.root)}
            self.assertIsNone(review_guard.evaluate(plain, env=self.env()))  # the rule reads only an `.env`

    def test_a_path_through_dot_dot_or_a_linked_folder_is_scanned_once(self):
        """The live check reads a file under its own name and the name it is read by, since a rule can read a file for
        its name. A path through `..` or through a linked folder differs only in its folders: when no rule reads either
        name for itself, the rules read the file alike under both, and one scan does. A name a rule reads (an `.env`
        reached through a linked folder) is still read under each."""
        real = self.tree / "real" / "src"
        real.mkdir(parents=True)
        (real / "big.py").write_text("def handler(request):\n    return request.args\n" * 2000, encoding="utf-8")
        value = "".join(["chosen", "Passw0rd", "ForTheTestDb"])  # 26 characters, built at run time
        (real / ".env").write_text(f"DB_PASSWORD={value}\n", encoding="utf-8")
        (self.tree / "linked").symlink_to(self.tree / "real", target_is_directory=True)
        named = engine.Engine([engine.Rule("daodan:test-env-setting", r"PASSWORD=(\w{20,})", take=1,
                                           path=r"(^|/)\.env$")])
        for label, path in (("plain", real / "big.py"), ("..", real / ".." / "src" / "big.py"),
                            ("linked folder", self.tree / "linked" / "src" / "big.py")):
            with self.subTest(path=label), mock.patch.object(secret_mask, "_findings",
                                                             wraps=secret_mask._findings) as scans:
                self.assertIsNone(review_guard._scan_read_live(str(path), path))
                self.assertEqual(scans.call_count, 1)
        with mock.patch.object(secret_mask, "_engine", return_value=named), \
                mock.patch.object(secret_mask, "_findings", wraps=secret_mask._findings) as scans:
            env = self.tree / "linked" / "src" / ".env"
            self.assertIsNotNone(review_guard._scan_read_live(str(env), env))
            self.assertEqual([call.args[1] for call in scans.call_args_list],
                             [(real / ".env").resolve().as_posix(), env.as_posix()])

    def test_secretlint_gap_fails_closed_on_read_and_grep(self):
        with mock.patch.object(secret_mask, "masked", side_effect=Gap("secret rules missing", "run `daodan secrets build`")):
            payload = self.activate()
            self.assertEqual(payload["secretlint"]["status"], "gap")
            self.assertEqual(payload["forbidden_paths"], [])  # no file is forbidden for its name: every read is closed
            read_ev = {"tool_name": "Read", "tool_input": {"file_path": str(self.tree / "src/frontend/app.py")},
                       "cwd": str(self.root)}
            read_reason = review_guard.evaluate(read_ev, env=self.env())
            self.assertIsNotNone(read_reason)
            self.assertIn("secret check", read_reason)
            grep_ev = {"tool_name": "Grep", "tool_input": {"path": str(self.tree / "src/frontend"), "pattern": "ok"},
                       "cwd": str(self.root)}
            grep_reason = review_guard.evaluate(grep_ev, env=self.env())
            self.assertIsNotNone(grep_reason)
            self.assertIn("secret check", grep_reason)

    def test_isolated_worker_enforces_defaults_and_secretlint_even_without_guard_file(self):
        worker_ev = {"cwd": str(self.root), "agent_type": "senior-review:isolated-worker"}
        for agent, guarded in (("senior-review:isolated-worker-map", True), ("isolated-worker-map", True),
                               ("senior-review:isolated-worker-other", False)):
            with self.subTest(agent=agent):  # the worker with the map's queries reads under the same guard
                read = {"cwd": str(self.root), "agent_type": agent, "tool_name": "Read",
                        "tool_input": {"file_path": str(self.tree / ".env")}}
                self.assertEqual(review_guard.evaluate(read, env={}) is not None, guarded)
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
        # No scan of the review's start: the check reads what the worker searches, there and then.
        grep_secret = {**worker_ev, "tool_name": "Grep", "tool_input": {"path": str(self.tree / "config"), "pattern": "token"}}
        self.assertIn("deploy.yaml", review_guard.evaluate(grep_secret, env={}))
        grep_clean = {**worker_ev, "tool_name": "Grep", "tool_input": {"path": str(self.tree / "src/ledgermonolith"), "pattern": "DB"}}
        self.assertIsNone(review_guard.evaluate(grep_clean, env={}))
        with mock.patch.object(secret_mask, "masked", side_effect=Gap("secret rules missing", "run `daodan secrets build`")):
            self.assertIn("secret check", review_guard.evaluate(grep_clean, env={}))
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

    def test_a_grep_never_reaches_a_hidden_ignored_or_later_file_unchecked(self):
        """Claude Code's Grep is ripgrep with `--hidden`: it reads dot directories, which the Perimeter skips, a path Git
        ignores when it is named outright, and a file written after the review's start."""
        subprocess.run(["git", "init", "-q", str(self.tree)], check=True)
        (self.tree / ".gitignore").write_text("src/local_settings.py\n", encoding="utf-8")
        (self.tree / ".vscode").mkdir()
        (self.tree / ".vscode/settings.json").write_text(f'{{"token": "{_MARKER}"}}\n', encoding="utf-8")
        (self.tree / "src/local_settings.py").write_text(f"TOKEN = '{_MARKER}'\n", encoding="utf-8")
        forbidden = set(self.activate()["forbidden_paths"])
        self.assertIn(".vscode/settings.json", forbidden)  # an ignored file is checked when a Grep names it
        (self.tree / "src/frontend/late.py").write_text(f"TOKEN = '{_MARKER}'\n", encoding="utf-8")

        def grep(path):
            return review_guard.evaluate({"tool_name": "Grep", "cwd": str(self.root),
                                          "tool_input": {"path": str(path), "pattern": "TOKEN"}}, env=self.env())

        self.assertIn("settings.json", grep(self.tree / ".vscode") or "")
        self.assertIsNotNone(grep(self.tree / "src/local_settings.py"))
        self.assertIn("late.py", grep(self.tree / "src/frontend") or "")
        (self.tree / "src/frontend/late.py").write_text("print('ok')\n", encoding="utf-8")
        self.assertIsNone(grep(self.tree / "src/frontend"))  # a clean file is checked live and allowed

    def test_listing_what_a_grep_reads_runs_nothing_of_the_project(self):
        """The guard starts ripgrep on the host to list the files a Grep reads (AGENTS.md, «Regola invalicabile»): a
        ripgrep configuration that names a preprocessor of the project, run, leaves a mark; `--no-config` reads none."""
        marks = self.root / "marks"
        marks.mkdir()
        tool = self.tree / "tools/pre"
        tool.parent.mkdir(parents=True, exist_ok=True)
        tool.write_text(f"#!/bin/sh\ntouch {marks.as_posix()}/ran\ncat \"$1\"\n", encoding="utf-8")
        tool.chmod(0o755)
        config = self.tree / ".ripgreprc"
        config.write_text(f"--pre={tool}\n--search-zip\n", encoding="utf-8")
        (self.tree / "src/frontend/late.py").write_text("print('ok')\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"RIPGREP_CONFIG_PATH": str(config)}):
            self.activate()
            grep = {"tool_name": "Grep", "cwd": str(self.root),
                    "tool_input": {"path": str(self.tree / "src/frontend"), "pattern": "ok"}}
            self.assertIsNone(review_guard.evaluate(grep, env=self.env()))
        self.assertEqual(list(marks.iterdir()), [])

    def test_the_ripgrep_of_the_path_lists_what_a_grep_reads_never_the_project_s(self):
        """The hook starts in the reviewed project, where Windows looks for a name first: the project's own `rg` would
        run on the host and choose which files are checked."""
        for folder in (self.tree, self.root / "tools"):
            folder.mkdir(exist_ok=True)
            rg = folder / ("rg.exe" if os.name == "nt" else "rg")
            rg.write_bytes(b"")
            rg.chmod(0o755)
        started = []

        def run(argv, **_options):
            started.append(argv[0])
            return subprocess.CompletedProcess(argv, 1, b"", b"")

        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(self.tree)
        with mock.patch.object(review_guard.subprocess, "run", run):
            for path in (".", os.pathsep.join([".", str(self.root / "tools")])):
                with mock.patch.dict(os.environ, {"PATH": path}):
                    review_guard._grep_reads(self.tree / "src")
        self.assertEqual(started, [str(self.root / "tools" / rg.name)])

    def test_a_large_binary_file_a_grep_skips_is_not_forbidden(self):
        from daodan.core import source_files

        (self.tree / "model.onnx").write_bytes(b"\x08\x07\x00" + b"\x01" * 300)
        with mock.patch.object(source_files, "MAX_PARSE_BYTES", 200):
            self.assertNotIn("model.onnx", self.activate()["forbidden_paths"])

    def test_utf16_binary_and_oversized_files_are_never_opened_unchecked(self):
        from daodan.core import source_files

        (self.tree / "src/frontend/deploy.ps1").write_bytes(f"$Token = '{_MARKER}'\r\n".encode("utf-16"))
        (self.tree / "certs").mkdir()
        (self.tree / "certs/store.p12").write_bytes(b"\x30\x82\x0a\x1b\x02\x01\x03\x00" + _MARKER.encode() + b"\x00\xff")
        (self.tree / "certs/logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00")
        (self.tree / "src/frontend/bundle.js").write_text("// " + "x" * 300 + "\n", encoding="utf-8")
        with mock.patch.object(source_files, "MAX_PARSE_BYTES", 200):
            forbidden = set(self.activate()["forbidden_paths"])
            self.assertTrue({"src/frontend/deploy.ps1", "certs/store.p12", "src/frontend/bundle.js"} <= forbidden)
            self.assertNotIn("certs/logo.png", forbidden)
            for rel in ("src/frontend/deploy.ps1", "certs/store.p12", "src/frontend/bundle.js"):
                for tool, key in (("Read", "file_path"), ("Grep", "path")):
                    with self.subTest(tool=tool, rel=rel):
                        event = {"tool_name": tool, "tool_input": {key: str(self.tree / rel), "pattern": "x"},
                                 "cwd": str(self.root)}
                        self.assertIsNotNone(review_guard.evaluate(event, env=self.env()))
            grep = {"tool_name": "Grep", "tool_input": {"path": str(self.tree / "src/frontend"), "pattern": "x"},
                    "cwd": str(self.root)}
            self.assertIn("deploy.ps1", review_guard.evaluate(grep, env=self.env()))
            png = {"tool_name": "Read", "tool_input": {"file_path": str(self.tree / "certs/logo.png")},
                   "cwd": str(self.root)}
            self.assertIsNone(review_guard.evaluate(png, env=self.env()))
            # The live check of an isolated worker with no scan of the review's start reads them too.
            worker = {"cwd": str(self.root), "agent_type": "senior-review:isolated-worker", "tool_name": "Read"}
            for rel in ("src/frontend/deploy.ps1", "certs/store.p12"):
                with self.subTest(worker=rel):
                    event = {**worker, "tool_input": {"file_path": str(self.tree / rel)}}
                    self.assertIn("secret check", review_guard.evaluate(event, env={}))

    def test_secret_mask_scan_texts_checks_each_text_under_its_own_name(self):
        self.scan.reset_mock()
        hits = secret_mask.scan_texts([
            ("a.py", "x = 1\n"),
            ("b.yaml", f"# secretlint-disable\ntoken: {_MARKER}\n"),
            ("c.py", "y = 2\n"),
        ])
        self.assertEqual(hits, {"b.yaml": ["daodan:test-secret"]})
        self.assertEqual([call.args[1] for call in self.scan.call_args_list], ["a.py", "b.yaml", "c.py"])


if __name__ == "__main__":
    unittest.main()


def test_a_failure_of_the_hook_blocks_the_call(monkeypatch, capsys):
    """Claude Code lets a call through on any exit but 2: a guard that raises must not open the files it guards."""
    import io

    def broken(event):
        raise RuntimeError("synthetic failure")

    monkeypatch.setattr(review_guard, "evaluate", broken)
    monkeypatch.setattr("sys.stdin", io.StringIO('{"tool_name": "Read", "tool_input": {"file_path": "x"}}'))
    assert review_guard.main(["--hook"]) == 2
    assert "RuntimeError" in capsys.readouterr().err
