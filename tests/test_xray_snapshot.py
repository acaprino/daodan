"""Snapshot, diff, carry and check for incremental Codebase Map runs.

An incremental run is only as trustworthy as the mechanical layer under it:
if the diff misses a changed symbol, a stale claim ships. Every case here
pins one property that mechanical layer must have.
"""

import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "daodan/core"

from daodan.core.ast_parser import parse_file  # noqa: E402
from read_manifest import read_manifest  # noqa: E402

PY_SOURCE = textwrap.dedent(
    '''
    """Module docstring."""
    import os
    from orders.models import Order


    CONSTANT = 3


    class OrderService:
        """Places orders."""

        def __init__(self, repo):
            self.repo = repo

        def place(self, order):
            """Place one order."""
            self.repo.save(order)
            return order.id

        def cancel(self, order_id):
            self.repo.delete(order_id)


    def retry_policy(attempts=3):
        return attempts * 2
    '''
).lstrip()


def write(tmp: Path, rel: str, content: str) -> Path:
    path = tmp / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


class EndLineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-endline-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_python_class_and_method_carry_an_end_line(self):
        path = write(self.tmp, "service.py", PY_SOURCE)
        result = parse_file(path)
        klass = next(c for c in result.classes if c.name == "OrderService")
        place = next(m for m in klass.methods if m.name == "place")
        func = next(f for f in result.functions if f.name == "retry_policy")

        self.assertIsNotNone(klass.end_line)
        self.assertIsNotNone(place.end_line)
        self.assertIsNotNone(func.end_line)
        # The class span encloses every one of its methods.
        self.assertGreaterEqual(klass.end_line, max(m.end_line for m in klass.methods))
        # place() ends before cancel() begins.
        cancel = next(m for m in klass.methods if m.name == "cancel")
        self.assertLess(place.end_line, cancel.line_number)


JS_SOURCE = textwrap.dedent(
    """
    import { Order } from './models';

    export class Cart {
      add(item) { return item; }
      total() { return 0; }
    }

    export function checkout(cart) {
      return cart.total();
    }
    """
).lstrip()


def run_script(*args, cwd=None, env=None):
    """Invoke snapshot.py as the workflows do, and return (code, stdout, stderr)."""
    base_env = dict(os.environ if env is None else env)
    py_path = base_env.get("PYTHONPATH", "")
    repo = str(SCRIPTS.parents[1])
    base_env["PYTHONPATH"] = f"{repo}{os.pathsep}{py_path}" if py_path else repo
    proc = subprocess.run(
        [sys.executable, "-m", "daodan.core.snapshot", *[str(a) for a in args]],
        capture_output=True,
        text=True,
        cwd=str(cwd) if cwd else None,
        env=base_env,
    )
    return proc.returncode, proc.stdout, proc.stderr


HAVE_GIT = shutil.which("git") is not None


def git(repo: Path, *args: str) -> None:
    """Run one git command in a fixture repository, failing the case if git does."""
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-manifest-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = self.tmp / "src"
        write(self.src, "orders/service.py", PY_SOURCE)
        write(self.src, "web/cart.js", JS_SOURCE)
        write(self.src, "README.md", "# Orders\n\nSee `orders/service.py`.\n")
        write(self.src, ".env", "SECRET_TOKEN=abc123\n")
        write(self.src, "node_modules/pkg/index.js", "module.exports = 1;\n")

    def manifest(self):
        out = self.tmp / "manifest.json"
        code, _, err = run_script("write", self.src, "--format", "json", "--out", out)
        self.assertEqual(code, 0, err)
        return json.loads(out.read_text(encoding="utf-8"))

    def test_source_doc_and_symbols_are_recorded(self):
        files = self.manifest()["files"]
        service = next(v for k, v in files.items() if k.endswith("orders/service.py"))
        self.assertEqual(service["language"], "python")
        self.assertIn("OrderService", service["symbols"])
        self.assertIn("OrderService.place", service["symbols"])
        self.assertIn("retry_policy", service["symbols"])
        self.assertEqual(service["symbols"]["OrderService.place"]["kind"], "method")

        readme = next(v for k, v in files.items() if k.endswith("README.md"))
        self.assertIsNone(readme["language"])
        self.assertEqual(readme["symbols"], {})
        for entry in files.values():
            for field in ("size", "mtime", "hash", "lines"):
                self.assertIn(field, entry)

    def test_a_class_span_encloses_its_methods(self):
        files = self.manifest()["files"]
        service = next(v for k, v in files.items() if k.endswith("orders/service.py"))
        klass = service["symbols"]["OrderService"]
        place = service["symbols"]["OrderService.place"]
        self.assertLessEqual(klass["start"], place["start"])
        self.assertGreaterEqual(klass["end"], place["end"])

    def test_a_span_is_inferred_when_the_parser_gives_no_end(self):
        files = self.manifest()["files"]
        cart = next(v for k, v in files.items() if k.endswith("web/cart.js"))
        self.assertIn("Cart", cart["symbols"])
        for symbol in cart["symbols"].values():
            self.assertGreaterEqual(symbol["end"], symbol["start"])

    def test_dependency_paths_never_enter_the_manifest(self):
        paths = list(self.manifest()["files"])
        self.assertFalse([p for p in paths if "node_modules" in p])

    def test_the_manifest_is_deterministic(self):
        first = self.tmp / "a.json"
        second = self.tmp / "b.json"
        run_script("write", self.src, "--format", "json", "--out", first)
        run_script("write", self.src, "--format", "json", "--out", second)
        a = json.loads(first.read_text(encoding="utf-8"))
        b = json.loads(second.read_text(encoding="utf-8"))
        a.pop("created_at")
        b.pop("created_at")
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))

    def test_editing_one_method_leaves_the_others_alone(self):
        before = self.manifest()["files"]
        path = self.src / "orders/service.py"
        path.write_text(
            PY_SOURCE.replace("self.repo.delete(order_id)", "self.repo.delete(order_id)\n        return True"),
            encoding="utf-8",
        )
        after = self.manifest()["files"]
        key = next(k for k in before if k.endswith("orders/service.py"))
        old, new = before[key]["symbols"], after[key]["symbols"]
        self.assertEqual(old["OrderService.place"]["hash"], new["OrderService.place"]["hash"])
        self.assertNotEqual(old["OrderService.cancel"]["hash"], new["OrderService.cancel"]["hash"])
        # A method is part of its class, so the class hash moves with it.
        self.assertNotEqual(old["OrderService"]["hash"], new["OrderService"]["hash"])

    def test_internal_imports_are_recorded(self):
        files = self.manifest()["files"]
        service = next(v for k, v in files.items() if k.endswith("orders/service.py"))
        self.assertIn("orders.models", service["imports"])

    def test_a_bare_import_resolves_to_a_sibling_before_the_root(self):
        # A flat directory of scripts imports its neighbours by bare name, as
        # Python does when the importer runs as a script (sys.path[0]).
        write(self.src, "tools/store.py", "def open_store():\n    return 1\n")
        write(self.src, "tools/cli.py", "from store import open_store\nimport orders.service\n")
        from daodan.core import snapshot
        resolved = snapshot.resolved_imports(read_manifest(self.src))
        self.assertEqual(resolved["tools/cli.py"]["store"], ["tools/store.py"])
        self.assertEqual(resolved["tools/cli.py"]["orders.service"], ["orders/service.py"])

    def test_overloaded_methods_share_a_widened_span(self):
        source = textwrap.dedent(
            """
            export class Cart {
              place(item) { return item; }
              place(item, qty) { return item * qty; }
            }
            """
        ).lstrip()
        files = self.manifest_of("cart.ts", source)
        span = files["symbols"]["Cart.place"]
        # A single recorded span covers both overloads, from the first
        # method's start to the second method's end.
        self.assertLessEqual(span["start"], 2)
        self.assertGreaterEqual(span["end"], 3)

        edited = source.replace(
            "place(item, qty) { return item * qty; }",
            "place(item, qty) { return item * qty * 2; }",
        )
        edited_files = self.manifest_of("cart.ts", edited)
        self.assertNotEqual(span["hash"], edited_files["symbols"]["Cart.place"]["hash"])

        # Editing the FIRST overload must also move the widened span's hash.
        # Before the widening fix, a second `record()` call overwrote the
        # first overload's span entirely, so an edit confined to it changed
        # no hash and the loss went unnoticed.
        edited_first = source.replace(
            "place(item) { return item; }",
            "place(item) { return item * 1; }",
        )
        edited_first_files = self.manifest_of("cart.ts", edited_first)
        self.assertNotEqual(span["hash"], edited_first_files["symbols"]["Cart.place"]["hash"])

    def manifest_of(self, rel: str, content: str) -> dict:
        write(self.src, rel, content)
        files = self.manifest()["files"]
        return next(v for k, v in files.items() if k.endswith(rel))

    def test_symbols_carry_their_signature_records(self):
        files = self.manifest()["files"]
        service = next(v for k, v in files.items() if k.endswith("orders/service.py"))
        retry = service["symbols"]["retry_policy"]["signatures"]
        place = service["symbols"]["OrderService.place"]["signatures"]

        self.assertEqual(len(retry), 1)
        self.assertEqual(retry[0]["params"], [{"name": "attempts", "default": "3"}])
        self.assertEqual(place[0]["params"], [{"name": "self"}, {"name": "order"}])
        # Declared exhaustive and absent: the source has no return annotation.
        self.assertIn("returns", retry[0]["fields"])
        self.assertNotIn("returns", retry[0])

    def test_a_name_declared_twice_keeps_one_signature_per_declaration(self):
        files = self.manifest_of("box.py", textwrap.dedent(
            """
            class Box:
                @property
                def size(self):
                    return 1

                @size.setter
                def size(self, value):
                    pass
            """
        ).lstrip())
        size = files["symbols"]["Box.size"]

        self.assertEqual(size["span_precision"], "merged")
        self.assertEqual([s["decorators"] for s in size["signatures"]], [["property"], ["size.setter"]])
        self.assertEqual([len(s["params"]) for s in size["signatures"]], [1, 2])

    def test_a_long_signature_value_keeps_its_head_and_a_digest_of_the_whole(self):
        from daodan.core import snapshot

        literal = "[" + ", ".join(str(n) for n in range(200)) + "]"
        before = self.manifest_of("long.py", f"def f(x={literal}):\n    return x\n")
        after = self.manifest_of("long.py", f"def f(x={literal.replace('199', '1999')}):\n    return x\n")
        default = before["symbols"]["f"]["signatures"][0]["params"][0]["default"]

        self.assertLessEqual(len(default), snapshot.MAX_SIGNATURE_TEXT)
        self.assertTrue(default.startswith("[0, 1, 2, 3"))
        self.assertNotEqual(default, after["symbols"]["f"]["signatures"][0]["params"][0]["default"])


class ParseReuseTests(unittest.TestCase):
    """Content-checked parse reuse at the public language-adapter boundary.

    Parser counts protect the purpose of reuse; file hashes and real symbol
    output protect correctness. Neither assertion depends on elapsed time.
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-reuse-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = self.tmp / "src"
        self.first = write(self.src, "first.py", "def first():\n    return 7\n")
        self.second = write(self.src, "second.py", "def second():\n    return 9\n")
        self.first.write_bytes(b"def first():\n    return 7\n")
        self.second.write_bytes(b"def second():\n    return 9\n")
        from daodan.core import snapshot
        from daodan.core.languages import get_adapter
        self.snapshot = snapshot
        self.adapter = get_adapter("python")
        self.previous = read_manifest(self.src)
        self.first_key = next(key for key in self.previous["files"] if key.endswith("first.py"))
        self.second_key = next(key for key in self.previous["files"] if key.endswith("second.py"))

    def test_unchanged_sources_reuse_real_structure_without_calling_the_parser(self):
        before = copy.deepcopy(self.previous)

        with mock.patch.object(self.adapter, "parse", wraps=self.adapter.parse) as parser:
            reused = read_manifest(self.src, previous=self.previous)

        self.assertEqual(parser.call_count, 0)
        self.assertEqual(reused["files"], before["files"])
        self.assertEqual(reused["metrics"]["parsed_files"], 0)
        self.assertEqual(reused["metrics"]["cache_hits"], 2)
        self.assertEqual(reused["metrics"]["files_read"], 2)
        self.assertEqual(reused["metrics"]["source_bytes_read"], 53)

    def test_touch_changes_metadata_without_reparsing_unchanged_content(self):
        initial = self.first.stat()
        os.utime(self.first, ns=(initial.st_atime_ns, initial.st_mtime_ns + 2_000_000_000))

        with mock.patch.object(self.adapter, "parse", wraps=self.adapter.parse) as parser:
            reused = read_manifest(self.src, previous=self.previous)

        self.assertEqual(parser.call_count, 0)
        self.assertNotEqual(reused["files"][self.first_key]["mtime"], self.previous["files"][self.first_key]["mtime"])
        self.assertEqual(reused["files"][self.first_key]["symbols"], self.previous["files"][self.first_key]["symbols"])

    def test_same_size_and_timestamp_edit_reparses_only_the_changed_file(self):
        initial = self.first.stat()
        self.first.write_text("def first():\n    return 8\n", encoding="utf-8", newline="")
        os.utime(self.first, ns=(initial.st_atime_ns, initial.st_mtime_ns))
        self.assertEqual(self.first.stat().st_size, initial.st_size)
        self.assertEqual(self.first.stat().st_mtime_ns, initial.st_mtime_ns)

        with mock.patch.object(self.adapter, "parse", wraps=self.adapter.parse) as parser:
            updated = read_manifest(self.src, previous=self.previous)
        rebuilt = read_manifest(self.src)

        self.assertEqual(parser.call_count, 1)
        self.assertEqual(updated["files"], rebuilt["files"])
        self.assertNotEqual(updated["files"][self.first_key]["symbols"]["first"]["hash"], self.previous["files"][self.first_key]["symbols"]["first"]["hash"])
        self.assertEqual(updated["files"][self.second_key], self.previous["files"][self.second_key])

    def test_deleted_file_is_removed_while_the_remaining_structure_is_reused(self):
        self.first.unlink()

        with mock.patch.object(self.adapter, "parse", wraps=self.adapter.parse) as parser:
            updated = read_manifest(self.src, previous=self.previous)

        self.assertEqual(parser.call_count, 0)
        self.assertNotIn(self.first_key, updated["files"])
        self.assertEqual(updated["files"][self.second_key], self.previous["files"][self.second_key])

    def test_different_parser_fingerprint_reparses_all_sources(self):
        self.previous["parser_fingerprint"] = "sha256:different-parser-code"

        with mock.patch.object(self.adapter, "parse", wraps=self.adapter.parse) as parser:
            updated = read_manifest(self.src, previous=self.previous)

        self.assertEqual(parser.call_count, 2)
        self.assertEqual(updated["files"][self.first_key]["symbols"]["first"]["start"], 1)
        self.assertEqual(updated["metrics"]["cache_hits"], 0)

    def test_changed_backend_profile_reparses_the_affected_source(self):
        entry = self.previous["files"][self.first_key]
        entry["parser_profile"] = {**entry["parser_profile"], "backend": "different-backend"}

        with mock.patch.object(self.adapter, "parse", wraps=self.adapter.parse) as parser:
            updated = read_manifest(self.src, previous=self.previous)

        self.assertEqual(parser.call_count, 1)
        self.assertEqual(updated["files"][self.second_key], self.previous["files"][self.second_key])
        self.assertNotEqual(updated["files"][self.first_key]["parser_profile"], entry["parser_profile"])

    def test_legacy_manifest_is_reparsed_instead_of_trusted_for_reuse(self):
        self.previous.pop("parser_fingerprint")
        for entry in self.previous["files"].values():
            entry.pop("raw_hash")
            entry.pop("parser_profile")

        with mock.patch.object(self.adapter, "parse", wraps=self.adapter.parse) as parser:
            updated = read_manifest(self.src, previous=self.previous)

        self.assertEqual(parser.call_count, 2)
        self.assertEqual(updated["metrics"]["cache_hits"], 0)

    def test_invalid_reuse_json_does_not_replace_a_valid_output(self):
        previous = self.tmp / "previous.json"
        output = self.tmp / "manifest.json"
        for content in ("{not-json", "null", "[]", "true", "42"):
            with self.subTest(content=content):
                previous.write_text(content, encoding="utf-8")
                output.write_bytes(b"existing snapshot bytes\n")

                code, out, err = run_script("write", self.src, "--out", output, "--reuse", previous,
                                            "--no-engine")

                self.assertEqual(code, 2, err + out)
                self.assertEqual(output.read_bytes(), b"existing snapshot bytes\n")

    def test_invalid_reuse_row_does_not_replace_a_valid_output(self):
        malformed = copy.deepcopy(self.previous)
        malformed["files"][self.first_key]["symbols"] = []
        previous = self.tmp / "previous.json"
        previous.write_text(json.dumps(malformed), encoding="utf-8")
        output = self.tmp / "manifest.json"
        output.write_bytes(b"existing snapshot bytes\n")

        code, out, err = run_script("write", self.src, "--out", output, "--reuse", previous, "--no-engine")

        self.assertEqual(code, 2, err + out)
        self.assertEqual(output.read_bytes(), b"existing snapshot bytes\n")

    def test_normalized_diff_none_requires_fresh_raw_identity_before_reading(self):
        from daodan.core.source_reader import read_packet
        before = copy.deepcopy(self.previous)
        parent = self.tmp / "parent"
        manifest_path = parent / "snapshot/manifest.json"
        manifest_path.parent.mkdir(parents=True)
        manifest_path.write_text(json.dumps(before), encoding="utf-8")
        parent_bytes = manifest_path.read_bytes()
        self.first.write_bytes(b"def first():\r\n    return 7\r\n")
        child_run = self.tmp / "child"

        code, out, err = run_script("diff", parent, self.src, "--out", child_run, "--verify")
        self.assertEqual(code, 0, err + out)
        changes = json.loads((child_run / "changes.json").read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError, "source changed"):
            read_packet(before, [{"path": self.first_key, "symbols": ["first"]}])
        refreshed = read_manifest(self.src, previous=before)
        packet = read_packet(refreshed, [{"path": self.first_key, "symbols": ["first"]}])

        self.assertEqual(changes["recommendation"], "none")
        self.assertEqual(changes["files"]["modified"], [])
        self.assertNotEqual(refreshed["files"][self.first_key]["raw_hash"], before["files"][self.first_key]["raw_hash"])
        self.assertEqual(refreshed["files"][self.first_key]["symbols"], before["files"][self.first_key]["symbols"])
        self.assertIn("2:     return 7\n", packet["files"][0]["blocks"][0]["source"])
        self.assertEqual(manifest_path.read_bytes(), parent_bytes)

    def test_loaded_grammar_source_failure_stays_readable_and_is_reparsed(self):
        from daodan.core.languages import get_adapter
        from daodan.core.languages.reading import unread
        from daodan.core.source_reader import read_packet
        target = self.tmp / "native"
        write(target, "app.js", 'function selected() { return 7; }\nfunction sibling() { return "SIBLING"; }\n')
        adapter = get_adapter("javascript")
        available = {"language": "javascript", "backend": "tree-sitter", "grammar": "javascript"}
        failed_native_parse = unread("javascript", "javascript", "RuntimeError: fixture source failure")

        # Availability and parser failure are controlled at their public adapter
        # boundary; source bytes, manifest construction and reading remain real.
        with mock.patch.object(self.snapshot, "parser_profile", return_value=available), \
                mock.patch.object(adapter, "parse", return_value=failed_native_parse) as parser:
            manifest = read_manifest(target)
            refreshed = read_manifest(target, previous=manifest)
            key = next(iter(manifest["files"]))
            packet = read_packet(manifest, [{"path": key, "full_file": True}])

        self.assertEqual(parser.call_count, 2)
        self.assertEqual(manifest["files"][key]["parser_profile"], available)
        self.assertEqual(manifest["files"][key]["status"], "parse-error")
        self.assertEqual(refreshed["metrics"]["cache_hits"], 0)
        self.assertIn("SIBLING", json.dumps(packet))
        self.assertIn("tree-sitter raised: RuntimeError: fixture source failure", packet["files"][0]["parser_notes"])


class PresentationInventoryTests(unittest.TestCase):
    """
    A presentation file decides whether a screen renders and scrolls, so it
    must be in the inventory and in the diff. The motivating case: a global
    dark-theme rule overrode a consent modal's positioning and locked users
    out, and the manifest of the run that missed it held not one `.css` path,
    by construction. Stylesheets have their own adapter since 4.2.0 (see
    test_xray_stylesheet.py); markup is read for the rules of its `<style>`
    blocks, and without any it has no symbols.
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-presentation-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = self.tmp / "src"
        write(self.src, "web/cart.js", JS_SOURCE)
        write(self.src, "styles/theme.css", ".dark #root > div:first-child { position: relative; }\n")
        write(self.src, "index.html", "<div id=\"root\"></div>\n")
        from daodan.core import snapshot
        self.snapshot = snapshot
        self.manifest = read_manifest(self.src)

    def key(self, suffix):
        return next(k for k in self.manifest["files"] if k.endswith(suffix))

    def test_markup_without_style_blocks_is_recorded_without_symbols(self):
        for suffix in ("index.html",):
            entry = self.manifest["files"][self.key(suffix)]
            self.assertEqual(entry["language"], "markup")
            self.assertEqual(entry["symbols"], {})
            for field in ("size", "mtime", "hash", "lines"):
                self.assertIn(field, entry)

    def test_an_edited_stylesheet_is_modified_in_the_diff(self):
        path = self.src / "styles/theme.css"
        path.write_text(".dark-ambient-glow { position: relative; }\n", encoding="utf-8")
        result = self.snapshot.compare_files(self.manifest, self.src)
        self.assertEqual(result["modified"], [self.key("styles/theme.css")])

    def test_contracts_build_files_infrastructure_and_pug_are_file_level_entries(self):
        files = {
            "api/service.proto": 'syntax = "proto3";\nmessage Ping {}\n',
            "api/schema.graphql": "type Query { ping: String }\n",
            "db/schema.prisma": "model User { id Int @id }\n",
            "infra/main.tf": 'resource "null_resource" "x" {}\n',
            "service/build.gradle": "plugins { id 'java' }\n",
            "app/App.csproj": "<Project />\n",
            "web/page.pug": "p hello\n",
        }
        for relative, content in files.items():
            write(self.src, relative, content)
        manifest = read_manifest(self.src)

        for relative in files:
            with self.subTest(relative=relative):
                entry = manifest["files"][next(k for k in manifest["files"] if k.endswith(relative))]
                self.assertIsNone(entry["language"])
                self.assertEqual(entry["symbols"], {})
                self.assertEqual(entry["status"], "file-level")

    def test_config_files_enter_inventory_whatever_their_name(self):
        for relative in ("application.properties", "web.config", "prod.tfvars", "secrets.tf", ".env"):
            write(self.src, relative, "server.port=8080\n")
        manifest = read_manifest(self.src)

        names = {Path(key).name for key in manifest["files"]}
        # no file is left out for its name (the owner's rule of 10 December 2026)
        for included in ("application.properties", "web.config", "prod.tfvars", "secrets.tf", ".env"):
            with self.subTest(included=included):
                self.assertIn(included, names)
                entry = manifest["files"][next(k for k in manifest["files"] if k.endswith(included))]
                self.assertIsNone(entry["language"])
                self.assertEqual(entry["status"], "file-level")


class PerimeterTests(unittest.TestCase):
    """
    What the Codebase Map never analyzes: what Git ignores, and every directory whose
    name starts with a dot, below the target, but the ones whose files the stack tool
    reads (`.github`, `.maestro`). The motivating case: a lifecycle
    campaign wrote its run records under `.daodan/` and its review under
    `.team-review/`, the next snapshot counted them as project files, and an
    incremental update of an untouched project asked for a full analysis.

    The rule is about directories and about what lies below the target. A dot
    file beside analyzed source stays, and a target the user names is analyzed
    even when it sits inside a dot directory.
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-perimeter-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.project = self.tmp / "project"
        write(self.project, "src/app.py", "def run():\n    return 1\n")
        # A temp directory can sit inside somebody's work tree. The ceiling
        # stops git looking above the fixture, so a case has a repository only
        # when it creates one.
        self.env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(self.tmp)}

    def manifest(self, target=None):
        out = self.tmp / "manifest.json"
        code, _, err = run_script("write", target or self.project, "--format", "json", "--out", out, env=self.env)
        self.assertEqual(code, 0, err)
        return json.loads(out.read_text(encoding="utf-8"))

    def test_a_dot_directory_below_the_target_never_enters_the_manifest(self):
        write(self.project, ".daodan/runs/r1/work.json", "{}\n")
        write(self.project, ".team-review/00-scope.md", "# Scope\n")
        write(self.project, ".idea/workspace.xml", "<project/>\n")
        write(self.project, "src/.cache/stale.py", "def stale():\n    return 0\n")
        self.assertEqual(sorted(self.manifest()["files"]), ["src/app.py"])

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_the_dot_directories_the_stack_tool_reads_enter_the_manifest_and_git_s_store_does_not(self):
        git(self.project, "init", "-q")
        write(self.project, ".github/workflows/ci.yml", "on: push\n")
        write(self.project, ".maestro/smoke.yaml", "appId: app\n")
        manifest = self.manifest()
        self.assertEqual(sorted(manifest["files"]), [".github/workflows/ci.yml", ".maestro/smoke.yaml", "src/app.py"])
        self.assertEqual(manifest["scope"]["skipped"]["dot_directories"], [])  # `.git` is not named back

    def test_a_dot_file_beside_analyzed_source_is_still_recorded(self):
        write(self.project, ".eslintrc.json", "{}\n")
        self.assertIn(".eslintrc.json", self.manifest()["files"])

    def test_a_named_target_inside_a_dot_directory_is_analyzed(self):
        write(self.project, ".claude/skills/tool.py", "def tool():\n    return 1\n")
        files = self.manifest(self.project / ".claude/skills")["files"]
        self.assertEqual(sorted(files), ["tool.py"])

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_what_git_ignores_never_enters_the_manifest(self):
        git(self.project, "init", "-q")
        write(self.project, ".gitignore", "generated/\n*.gen.py\n")
        write(self.project, "generated/client.py", "def call():\n    return 1\n")
        write(self.project, "src/model.gen.py", "X = 1\n")
        self.assertEqual(sorted(self.manifest()["files"]), ["src/app.py"])

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_a_tracked_file_is_never_ignored(self):
        git(self.project, "init", "-q")
        write(self.project, ".gitignore", "*.gen.py\n")
        write(self.project, "src/schema.gen.py", "X = 1\n")
        git(self.project, "add", "-f", "src/schema.gen.py")
        self.assertIn("src/schema.gen.py", self.manifest()["files"])

    def commit(self):
        """A first commit, so that a repository has an identity to misreport."""
        git(self.project, "add", "-A")
        git(self.project, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-q", "-m", "fixture")

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_a_named_target_git_ignores_is_analyzed_as_its_own_root(self):
        git(self.project, "init", "-q")
        write(self.project, ".gitignore", "generated/\n")
        self.commit()
        write(self.project, "generated/client.py", "def call():\n    return 1\n")
        write(self.project, "generated/models/order.py", "class Order:\n    pass\n")
        manifest = self.manifest(self.project / "generated")
        self.assertEqual(sorted(manifest["files"]), ["client.py", "models/order.py"])
        self.assertEqual(manifest["root"], (self.project / "generated").as_posix())
        self.assertIsNone(manifest["git"])

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_a_project_under_a_directory_its_enclosing_repository_ignores_is_whole_and_its_own(self):
        """
        A tool repository that keeps its runs under an ignored directory
        neither tracks a project placed there nor describes it. Its paths,
        commit, branch and dirty flag are not the project's.
        """
        git(self.project, "init", "-q")
        write(self.project, ".gitignore", "sidecar/\n")
        self.commit()
        inner = self.project / "sidecar/runs/r1/app"
        write(inner, "main.py", "from lib import run\nrun()\n")
        write(inner, "lib.py", "def run():\n    return 1\n")
        write(inner, "web/app.css", ".modal {\n  position: fixed;\n}\n")
        manifest = self.manifest(inner)
        self.assertEqual(sorted(manifest["files"]), ["lib.py", "main.py", "web/app.css"])
        self.assertEqual(manifest["root"], inner.as_posix())
        self.assertEqual(manifest["target"], ".")
        self.assertIsNone(manifest["git"])
        self.assertEqual(manifest["scope"]["git_ignore"], "unavailable")

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_git_on_the_host_runs_no_program_the_work_tree_s_own_configuration_names(self):
        """AGENTS.md: the analyzed project's code never runs on the host. Git runs the program a work tree's
        configuration names as core.fsmonitor wherever it reads the index (check-ignore, ls-files, status): here a
        script of the project that leaves a mark. The snapshot asks Git for the ignored files, the commit, the
        branch and whether the tree is dirty, and the mark stays absent."""
        marks = self.marks()
        hook = write(self.project, "tools/fsmonitor.sh", f"#!/bin/sh\ntouch {marks.as_posix()}/fsmonitor\n")
        hook.chmod(0o755)
        git(self.project, "init", "-q")
        self.commit()
        git(self.project, "config", "core.fsmonitor", hook.as_posix())
        write(self.project, "src/app.py", "def run():\n    return 2\n")  # dirty: `status` reads the work tree
        manifest = self.manifest()
        self.assertEqual(sorted(manifest["files"]), ["src/app.py", "tools/fsmonitor.sh"])
        self.assertTrue(manifest["git"]["dirty"])
        self.assertEqual(manifest["scope"]["git_ignore"], "applied")
        self.assertEqual(sorted(path.name for path in marks.iterdir()), [])
        self.control(["fsmonitor"], "status")

    def marks(self) -> Path:
        """Where a program of the project leaves its mark when it runs."""
        folder = self.tmp / "marks"
        folder.mkdir(exist_ok=True)
        return folder

    def control(self, marks: list[str], *args: str) -> None:
        """Git as a person runs it does leave these marks: without them, their absence before would prove nothing."""
        git(self.project, *args)
        left = sorted(path.name for path in self.marks().iterdir())
        if not left:
            self.skipTest("this machine's Git runs no program of the repository even when asked plainly")
        self.assertEqual(left, marks)

    def touched(self, rel: str) -> None:
        """The same content, a later time: Git hashes the file again and writes its index (a refresh)."""
        path = self.project / rel
        later = path.stat().st_mtime + 10
        os.utime(path, (later, later))

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_with_a_git_filter_declared_dirty_is_unknown_and_no_filter_runs(self):
        """A filter the checkout declares (.gitattributes names it, the configuration its program) runs where Git
        reads a file's content: `git status` passes a changed file through its clean command. With one declared the
        snapshot does not ask whether the tree is dirty: `dirty` is unknown, with the reason, never a guess."""
        marks = self.marks()
        write(self.project, ".gitattributes", "*.py filter=mark\n")
        git(self.project, "init", "-q")
        git(self.project, "config", "filter.mark.clean", "cat")
        self.commit()
        git(self.project, "config", "filter.mark.clean", f"touch {marks.as_posix()}/clean-filter && cat")
        write(self.project, "src/app.py", "def run():\n    return 2\n")
        manifest = self.manifest()
        self.assertIsNone(manifest["git"]["dirty"])
        self.assertEqual(manifest["git"]["dirty_unknown"],
                         "the checkout declares a Git filter, which Daodan does not run on the host")
        self.assertEqual(sorted(path.name for path in marks.iterdir()), [])
        self.control(["clean-filter"], "status")
        # What carries it says unknown, never clean.
        from daodan.core import change_set
        changes = {"files": {"modified": [], "added": [], "removed": []}, "totals": {"files_in_snapshot": 1},
                   "symbols": {}, "importers": [], "transitive_importers": [], "claims": [], "git": manifest["git"]}
        self.assertIn("(dirty unknown: the checkout declares a Git filter, which Daodan does not run on the host).",
                      change_set._changes_markdown(changes))

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_git_on_the_host_runs_no_hook_and_nothing_an_included_configuration_names(self):
        """A configuration file the work tree's includes (include.path, as includeIf does) names a hooks folder of
        the project and an fsmonitor; a refresh of the index would run its post-index-change hook."""
        marks = self.marks()
        hook = write(self.project, "tools/hooks/post-index-change", f"#!/bin/sh\ntouch {marks.as_posix()}/post-index-change\n")
        monitor = write(self.project, "tools/fsmonitor.sh", f"#!/bin/sh\ntouch {marks.as_posix()}/fsmonitor\n")
        for program in (hook, monitor):
            program.chmod(0o755)
        included = write(self.project, "tools/extra.gitconfig",
                         f"[core]\n\thooksPath = {hook.parent.as_posix()}\n\tfsmonitor = {monitor.as_posix()}\n")
        git(self.project, "init", "-q")
        self.commit()
        git(self.project, "config", "include.path", str(included))
        self.touched("src/app.py")
        manifest = self.manifest()
        self.assertFalse(manifest["git"]["dirty"])
        self.assertEqual(sorted(path.name for path in marks.iterdir()), [])
        self.control(["fsmonitor", "post-index-change"], "status")

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_git_on_the_host_runs_nothing_a_submodule_s_own_configuration_names(self):
        """`git status` asks each submodule its own status, which runs the submodule's filters: here an embedded
        repository the work tree tracks as a submodule, with a filter of its own over a changed file."""
        marks = self.marks()
        sub = self.project / "vendor/lib"
        write(sub, "lib.py", "X = 1\n")
        write(sub, ".gitattributes", "*.py filter=mark\n")
        git(sub, "init", "-q")
        git(sub, "config", "filter.mark.clean", "cat")
        git(sub, "add", "-A")
        git(sub, "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
            "commit", "-q", "-m", "fixture")
        git(sub, "config", "filter.mark.clean", f"touch {marks.as_posix()}/submodule-filter && cat")
        git(self.project, "init", "-q")
        self.commit()
        write(sub, "lib.py", "X = 2\n")
        self.manifest()
        self.assertEqual(sorted(path.name for path in marks.iterdir()), [])
        self.control(["submodule-filter"], "status")

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_git_status_runs_no_diff_driver_or_textconv_the_checkout_names(self):
        """A diff driver and a textconv the checkout declares run where Git shows a diff, never in `status`."""
        marks = self.marks()
        write(self.project, ".gitattributes", "*.py diff=mark\n")
        git(self.project, "init", "-q")
        self.commit()
        git(self.project, "config", "diff.mark.textconv", f"touch {marks.as_posix()}/textconv && cat")
        git(self.project, "config", "diff.mark.command", f"touch {marks.as_posix()}/diff-command")
        write(self.project, "src/app.py", "def run():\n    return 2\n")
        manifest = self.manifest()
        self.assertTrue(manifest["git"]["dirty"])
        self.assertEqual(sorted(path.name for path in marks.iterdir()), [])
        self.control(["diff-command"], "diff")
        self.control(["diff-command", "textconv"], "diff", "--no-ext-diff")

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_the_repository_has_its_name_at_the_origin_and_asking_it_runs_nothing(self):
        """Git reads the project's configuration and calls nobody: the program of the project that the configuration
        names for ssh leaves no mark. The host and the user of the address are not kept, and an old file of remotes,
        which can link to any file of this machine, is not read."""
        marks = self.marks()
        ssh = write(self.project, "tools/ssh.sh", f"#!/bin/sh\ntouch {marks.as_posix()}/ssh\nexit 1\n")
        ssh.chmod(0o755)
        git(self.project, "init", "-q")
        self.commit()
        old = self.project / ".git/branches/origin"
        old.parent.mkdir(exist_ok=True)
        old.symlink_to(write(self.tmp, "home/.pgpass", "db.invalid:5432:shop:jane:a-word-of-hers\n"))
        self.assertNotIn("repository", self.manifest()["git"])  # no origin in the configuration: no name
        old.unlink()
        git(self.project, "config", "core.sshCommand", ssh.as_posix())
        git(self.project, "remote", "add", "origin", "jane@host.invalid:example/shop.git")
        manifest = self.manifest()
        self.assertEqual(manifest["git"]["repository"], "example/shop")
        self.assertNotIn("host.invalid", json.dumps(manifest))
        self.assertEqual(sorted(path.name for path in marks.iterdir()), [])
        with self.assertRaises(subprocess.CalledProcessError):  # a command that calls the host does run it
            git(self.project, "ls-remote", "origin")
        self.assertEqual(sorted(path.name for path in marks.iterdir()), ["ssh"])

    def test_an_address_gives_the_name_of_the_repository_and_a_folder_of_this_machine_none(self):
        from daodan.core.source_files import repository_name
        for address, name in {
            "https://host.example/example/shop.git": "example/shop",
            "https://jane:word@host.example/group/team/shop.git/": "group/team/shop",
            "ssh://git@host.example:7999/example/shop": "example/shop",
            "git@host.example:example/shop.git": "example/shop",
            "[git@host.example:2222]:example/shop.git": None, "git@[2001:db8::1]:example/shop.git": None,
            "https://mirror.example/https://jane:word@host.example/example/shop.git": None,
            "/srv/git/shop.git": None, "../shop": None, "file:///home/jane/shop": None, "C:/Users/jane/shop": None,
            "C:\\Users\\jane\\shop": None, "ext::sh -c jane": None, "https://[::1/shop": None, "": None,
        }.items():
            with self.subTest(address=address):
                self.assertEqual(repository_name(address), name)

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_a_subdirectory_the_repository_does_not_ignore_keeps_the_repository_root(self):
        git(self.project, "init", "-q")
        self.commit()
        manifest = self.manifest(self.project / "src")
        self.assertEqual(sorted(manifest["files"]), ["src/app.py"])
        self.assertEqual(manifest["root"], self.project.as_posix())
        self.assertIsNotNone(manifest["git"])
        self.assertEqual(manifest["scope"]["git_ignore"], "applied")

    def test_the_manifest_names_the_dot_directories_it_skipped(self):
        write(self.project, ".idea/workspace.xml", "<project/>\n")
        write(self.project, "src/.cache/stale.py", "def stale():\n    return 0\n")
        skipped = self.manifest()["scope"]["skipped"]
        self.assertEqual(skipped["dot_directories"], [".idea", "src/.cache"])

    def link(self, rel: str, to, directory: bool = False) -> None:
        path = self.project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(to, path, target_is_directory=directory)
        except OSError as error:
            self.skipTest(f"filesystem/account cannot create a symlink: {error}")

    def linked_project(self) -> list[str]:
        """One link of each kind: to a file, to a folder, out of the project, to nothing."""
        outside = write(self.tmp, "outside/secret.py", "TOKEN = 'outside'\n")
        self.link("src/alias.py", "app.py")
        self.link("shared", "src", directory=True)
        self.link("src/leak.py", outside)
        self.link("src/broken.py", "missing.py")
        return ["shared", "src/alias.py", "src/broken.py", "src/leak.py"]

    def test_a_link_is_named_as_left_out_and_never_read(self):
        """
        Git records a link as a link, not as what it points to. Read through,
        a link to a file of the project gave one path twice, and a link out of
        the project put a file from outside in the snapshot.
        """
        links = self.linked_project()
        manifest = self.manifest()
        self.assertEqual(sorted(manifest["files"]), ["src/app.py"])
        self.assertEqual(manifest["metrics"]["files_read"], 1)
        self.assertEqual(manifest["scope"]["skipped"]["links"], links)
        code, out, err = run_script("scope", self.project, env=self.env)
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["scope"], manifest["scope"])

    def test_a_project_with_links_writes_its_store(self):
        from daodan.core import snapshot
        from daodan.core.snapshot_store import open_snapshot
        self.linked_project()
        out = self.tmp / "snapshot.sqlite"
        with mock.patch.dict(os.environ, self.env):
            snapshot.read_project(self.project, out)
        with open_snapshot(out) as store:
            self.assertEqual(list(store.iter_paths()), ["src/app.py"])

    @unittest.skipUnless(os.name == "nt", "a junction is a Windows link")
    def test_a_junction_is_a_link(self):
        import _winapi
        _winapi.CreateJunction(str(self.project / "src"), str(self.project / "shared"))
        manifest = self.manifest()
        self.assertEqual(sorted(manifest["files"]), ["src/app.py"])
        self.assertEqual(manifest["scope"]["skipped"]["links"], ["shared"])

    def test_a_path_found_another_way_is_outside_the_perimeter_when_it_crosses_a_link(self):
        from daodan.core.tree_scope import Perimeter
        self.linked_project()
        with mock.patch.dict(os.environ, self.env):
            perimeter = Perimeter(self.project)
        self.assertTrue(perimeter.covers(self.project / "src/app.py"))
        for rel in ("src/alias.py", "src/leak.py", "src/broken.py", "shared/app.py"):
            self.assertFalse(perimeter.covers(self.project / rel), rel)

    def test_outside_a_repository_the_manifest_says_no_ignore_rule_applied(self):
        self.assertEqual(self.manifest()["scope"]["git_ignore"], "unavailable")

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_inside_a_repository_the_manifest_counts_what_git_ignored(self):
        git(self.project, "init", "-q")
        write(self.project, ".gitignore", "generated/\n*.log\n")
        write(self.project, "generated/client.py", "def call():\n    return 1\n")
        write(self.project, "src/debug.log", "boom\n")
        scope = self.manifest()["scope"]
        self.assertEqual(scope["git_ignore"], "applied")
        self.assertEqual(scope["skipped"]["git_ignored"], 2)

    def test_the_scope_command_counts_the_perimeter_without_writing_a_manifest(self):
        write(self.project, "README.md", "# Project\n")
        write(self.project, "web/index.html", "<div></div>\n")
        write(self.project, ".idea/workspace.xml", "<project/>\n")
        code, out, err = run_script("scope", self.project, env=self.env)
        self.assertEqual(code, 0, err)
        report = json.loads(out)
        self.assertEqual(report["files"], 3)
        self.assertEqual(
            report["sets"],
            {"parsed_source": 1, "configuration_and_documentation": 1, "presentation": 1},
        )
        self.assertEqual(report["languages"], {"python": 1})
        self.assertEqual(report["scope"]["skipped"]["dot_directories"], [".idea"])
        self.assertEqual(report["scope"], self.manifest()["scope"])


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-compare-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = self.tmp / "src"
        write(self.src, "orders/service.py", PY_SOURCE)
        write(self.src, "web/cart.js", JS_SOURCE)
        from daodan.core import snapshot
        self.snapshot = snapshot
        self.manifest = read_manifest(self.src)

    def key(self, suffix):
        return next(k for k in self.manifest["files"] if k.endswith(suffix))

    def test_an_untouched_tree_has_nothing_modified(self):
        result = self.snapshot.compare_files(self.manifest, self.src)
        self.assertEqual(result["modified"], [])
        self.assertEqual(result["added"], [])
        self.assertEqual(result["removed"], [])

    def test_added_and_removed_files_are_seen(self):
        write(self.src, "orders/repo.py", "class Repo:\n    pass\n")
        (self.src / "web/cart.js").unlink()
        result = self.snapshot.compare_files(self.manifest, self.src)
        self.assertTrue(any(p.endswith("orders/repo.py") for p in result["added"]))
        self.assertTrue(any(p.endswith("web/cart.js") for p in result["removed"]))

    def test_a_touched_but_identical_file_is_unchanged(self):
        path = self.src / "orders/service.py"
        os.utime(path, (path.stat().st_atime + 120, path.stat().st_mtime + 120))
        result = self.snapshot.compare_files(self.manifest, self.src)
        self.assertEqual(result["modified"], [])
        self.assertIn(self.key("orders/service.py"), result["unchanged"])

    def test_verify_hashes_everything_and_still_finds_no_change(self):
        result = self.snapshot.compare_files(self.manifest, self.src, verify=True)
        self.assertEqual(result["modified"], [])

    def test_a_real_edit_is_modified(self):
        path = self.src / "orders/service.py"
        path.write_text(PY_SOURCE.replace("return attempts * 2", "return attempts * 3"), encoding="utf-8")
        result = self.snapshot.compare_files(self.manifest, self.src)
        self.assertEqual(result["modified"], [self.key("orders/service.py")])

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_git_metadata_failure_preserves_changed_file_and_symbol_identity(self):
        git(self.tmp, "init", "-q")
        path = write(
            self.src,
            "styles/dup.css",
            ".dup {\n  color: red;\n}\n.middle {\n  color: green;\n}\n.dup {\n  margin: 0;\n}\n",
        )
        manifest = read_manifest(self.src)
        path.write_text(path.read_text(encoding="utf-8").replace("green", "lime"), encoding="utf-8")
        root_query = ["git", "-C", str(self.src.resolve()), "rev-parse", "--show-toplevel"]
        real_run = subprocess.run

        def unavailable_git_metadata(command, *args, **kwargs):
            if command == root_query:
                raise subprocess.TimeoutExpired(command, kwargs["timeout"])
            return real_run(command, *args, **kwargs)

        with mock.patch.object(subprocess, "run", side_effect=unavailable_git_metadata):
            files = self.snapshot.compare_files(manifest, self.src)
            symbols = self.snapshot.compare_symbols(manifest, files)

        self.assertEqual(
            {
                "modified_files": files["modified"],
                "added_files": files["added"],
                "removed_files": files["removed"],
                "changed_symbols": symbols["changed"],
                "added_symbols": symbols["added"],
                "removed_symbols": symbols["removed"],
            },
            {
                "modified_files": ["src/styles/dup.css"],
                "added_files": [],
                "removed_files": [],
                "changed_symbols": [{"file": "src/styles/dup.css", "symbol": ".middle", "kind": "rule"}],
                "added_symbols": [],
                "removed_symbols": [],
            },
        )

    def test_symbol_level_classification(self):
        path = self.src / "orders/service.py"
        edited = PY_SOURCE.replace(
            "    def cancel(self, order_id):\n        self.repo.delete(order_id)\n",
            "    def refund(self, order_id):\n        self.repo.refund(order_id)\n",
        ).replace("return attempts * 2", "return attempts * 3")
        path.write_text(edited, encoding="utf-8")
        files = self.snapshot.compare_files(self.manifest, self.src)
        symbols = self.snapshot.compare_symbols(self.manifest, files)
        added = {s["symbol"] for s in symbols["added"]}
        removed = {s["symbol"] for s in symbols["removed"]}
        changed = {s["symbol"] for s in symbols["changed"]}
        self.assertIn("OrderService.refund", added)
        self.assertIn("OrderService.cancel", removed)
        self.assertIn("retry_policy", changed)
        self.assertIn("OrderService", changed)
        self.assertNotIn("OrderService.place", changed)

    def test_a_decorator_edit_above_the_span_changes_the_symbol(self):
        path = self.src / "orders/service.py"
        path.write_text(PY_SOURCE.replace("def retry_policy", "@cache\ndef retry_policy"), encoding="utf-8")
        files = self.snapshot.compare_files(self.manifest, self.src)
        symbols = self.snapshot.compare_symbols(self.manifest, files)
        self.assertEqual([s["symbol"] for s in symbols["changed"]], ["retry_policy"])

    def test_renumber_records_the_old_span_and_the_new_start(self):
        path = self.src / "orders/service.py"
        # Two extra lines above the class push everything below it down.
        path.write_text(PY_SOURCE.replace("CONSTANT = 3", "CONSTANT = 3\nEXTRA = 1\nMORE = 2"), encoding="utf-8")
        files = self.snapshot.compare_files(self.manifest, self.src)
        symbols = self.snapshot.compare_symbols(self.manifest, files)
        entries = symbols["renumber"][self.key("orders/service.py")]
        place = next(e for e in entries if e["symbol"] == "OrderService.place")
        self.assertEqual(place["start_new"], place["start_old"] + 2)
        self.assertGreaterEqual(place["end_old"], place["start_old"])


class BlastRadiusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-radius-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = self.tmp / "src"
        write(self.src, "orders/service.py", PY_SOURCE)
        write(self.src, "orders/models.py", "class Order:\n    pass\n")
        write(
            self.src,
            "api/routes.py",
            "from orders.service import OrderService\n\n\ndef handler():\n    return OrderService(None)\n",
        )
        write(self.src, "reports/monthly.py", "import csv\n\n\ndef build():\n    return csv\n")
        from daodan.core import snapshot
        self.snapshot = snapshot
        self.manifest = read_manifest(self.src)

    def radius(self):
        files = self.snapshot.compare_files(self.manifest, self.src)
        symbols = self.snapshot.compare_symbols(self.manifest, files)
        index = self.snapshot.build_import_index(self.manifest, files, symbols)
        return files, self.snapshot.blast_radius(index, files, symbols)

    def test_a_pure_line_shift_puts_nobody_in_the_radius(self):
        path = self.src / "orders/service.py"
        path.write_text(PY_SOURCE.replace("CONSTANT = 3", "CONSTANT = 3\nEXTRA = 1"), encoding="utf-8")
        files, importers = self.radius()
        self.assertTrue(any(p.endswith("orders/service.py") for p in files["modified"]))
        self.assertEqual(importers, [])

    def test_a_direct_importer_is_in_the_radius(self):
        path = self.src / "orders/service.py"
        path.write_text(PY_SOURCE.replace("return attempts * 2", "return attempts * 4"), encoding="utf-8")
        _, importers = self.radius()
        self.assertTrue(any(entry["file"].endswith("api/routes.py") for entry in importers))

    def test_an_unrelated_file_is_not(self):
        path = self.src / "orders/service.py"
        path.write_text(PY_SOURCE.replace("return attempts * 2", "return attempts * 4"), encoding="utf-8")
        _, importers = self.radius()
        self.assertFalse(any(entry["file"].endswith("reports/monthly.py") for entry in importers))

    def test_the_radius_is_one_hop_only(self):
        # models.py changes. service.py imports it, routes.py imports service.py.
        # Only service.py is in the radius: routes.py is two hops away.
        (self.src / "orders/models.py").write_text("class Order:\n    id = 0\n", encoding="utf-8")
        _, importers = self.radius()
        names = {entry["file"] for entry in importers}
        self.assertTrue(any(n.endswith("orders/service.py") for n in names))
        self.assertFalse(any(n.endswith("api/routes.py") for n in names))

    def test_a_relative_javascript_import_resolves(self):
        write(self.src, "web/models.js", "export class Order {}\n")
        write(self.src, "web/cart.js", JS_SOURCE)
        self.manifest = read_manifest(self.src)
        (self.src / "web/models.js").write_text("export class Order { id = 0; }\n", encoding="utf-8")
        _, importers = self.radius()
        self.assertTrue(any(entry["file"].endswith("web/cart.js") for entry in importers))

    def test_a_removed_files_surviving_importer_is_in_the_radius(self):
        # models.py is removed outright. service.py, itself unchanged, still
        # names "orders.models" in its own recorded imports, so the removed
        # file must still resolve as a target for that edge to surface.
        (self.src / "orders/models.py").unlink()
        _, importers = self.radius()
        self.assertTrue(any(entry["file"].endswith("orders/service.py") for entry in importers))


PARENT_STATE = {
    "run_id": "src-20260901-101200",
    "target": "src",
    "mode": "classic",
    "status": "complete",
    "flags": {"critical": False, "comments": False, "docs_only": False, "phase": None, "depth": "full"},
}


class _DiffFixture(unittest.TestCase):
    """Shared fixture for diff, carry and check. Holds no test of its own, so
    the loader collects it and finds nothing to run; the three suites below
    inherit the setup without inheriting each other's cases."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-diff-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = self.tmp / "src"
        write(self.src, "orders/service.py", PY_SOURCE)
        write(
            self.src,
            "api/routes.py",
            "from orders.service import OrderService\n\n\ndef handler():\n    return OrderService(None)\n",
        )
        # Four more recorded files that nothing imports and that import nothing,
        # so the manifest holds six files. A two-file tree makes any single edit
        # with a one-hop importer 100% of the tree by construction, which would
        # trip the ratio threshold on every case regardless of what changed;
        # these give the threshold something real to measure against.
        write(self.src, "reports/monthly.py", "def summarize():\n    return 1\n")
        write(self.src, "reports/weekly.py", "def summarize():\n    return 2\n")
        write(self.src, "util/text.py", "def normalize(s):\n    return s.strip()\n")
        write(self.src, "util/dates.py", "def today():\n    return None\n")
        self.parent = self.tmp / ".daodan/map/runs/src-20260901-101200"
        self.parent.mkdir(parents=True)
        (self.parent / "state.json").write_text(json.dumps(PARENT_STATE), encoding="utf-8")
        from daodan.core import snapshot
        self.snapshot = snapshot
        manifest = read_manifest(self.src)
        (self.parent / "snapshot").mkdir()
        (self.parent / "snapshot/manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
        )
        write(
            self.parent,
            "03-flows.md",
            "# Phase 3: Flow Tracing\n"
            "\n"
            "## Critical Paths\n"
            "\n"
            "- Placing an order calls `src/orders/service.py::OrderService.place` at src/orders/service.py:17.\n"
            "- Cancelling calls `src/orders/service.py::OrderService.cancel`.\n"
            "- The retry budget is set in `src/orders/service.py::retry_policy`.\n"
            "- The HTTP entry point is `src/api/routes.py::handler`.\n",
        )
        self.run_dir = self.tmp / ".daodan/map/runs/src-20260903-101500"

    def diff(self, *extra):
        code, out, err = run_script(
            "diff", self.parent, self.src, "--out", self.run_dir, *extra, cwd=self.tmp
        )
        self.assertEqual(code, 0, err + out)
        return json.loads((self.run_dir / "changes.json").read_text(encoding="utf-8"))


class DiffCommandTests(_DiffFixture):
    def test_an_unchanged_tree_recommends_nothing(self):
        changes = self.diff()
        self.assertEqual(changes["recommendation"], "none")
        self.assertEqual(changes["claims"], [])

    def test_run_records_written_after_the_parent_are_not_a_change(self):
        write(self.src, ".daodan/runs/r1/work.json", "{}\n")
        write(self.src, ".team-review/04-report.md", "# Report\n")
        changes = self.diff()
        self.assertEqual(changes["files"]["added"], [])
        self.assertEqual(changes["recommendation"], "none")

    def test_a_changed_symbol_marks_only_the_claims_that_cite_it(self):
        path = self.src / "orders/service.py"
        path.write_text(
            PY_SOURCE.replace("self.repo.save(order)", "self.repo.save(order)\n        self.audit(order)"),
            encoding="utf-8",
        )
        changes = self.diff()
        self.assertEqual(changes["recommendation"], "incremental")
        reasons = {(c["phase_file"], c["reason"]) for c in changes["claims"]}
        cited = " ".join(" ".join(c["cites"]) for c in changes["claims"])
        self.assertIn("OrderService.place", cited)
        self.assertNotIn("OrderService.cancel", cited)
        self.assertIn(("03-flows.md", "symbol-changed"), reasons)
        # routes.py imports service.py, so its claim is affected as an importer.
        self.assertIn("importer", {c["reason"] for c in changes["claims"]})

    def test_a_removed_symbol_is_reported_as_removed(self):
        path = self.src / "orders/service.py"
        path.write_text(
            PY_SOURCE.replace("    def cancel(self, order_id):\n        self.repo.delete(order_id)\n", ""),
            encoding="utf-8",
        )
        changes = self.diff()
        reasons = {c["reason"] for c in changes["claims"]}
        self.assertIn("symbol-removed", reasons)

    def test_every_claim_records_its_section(self):
        path = self.src / "orders/service.py"
        path.write_text(PY_SOURCE.replace("return attempts * 2", "return attempts * 5"), encoding="utf-8")
        changes = self.diff()
        self.assertTrue(changes["claims"])
        for claim in changes["claims"]:
            self.assertEqual(claim["section"], "## Critical Paths")

    def test_the_threshold_flips_the_recommendation(self):
        # orders/service.py plus its importer api/routes.py is 2 of 6 files,
        # ratio 0.33: under the 0.4 default that is "incremental" (see the
        # case above). An explicit threshold below 0.33 flips the verdict.
        (self.src / "orders/service.py").write_text("X = 1\n", encoding="utf-8")
        changes = self.diff("--threshold", "0.1")
        self.assertEqual(changes["recommendation"], "full")
        self.assertTrue(any("ratio" in reason for reason in changes["reasons"]))

    def test_the_default_threshold_forces_a_full_run(self):
        # orders/service.py plus its importer api/routes.py, plus two filler
        # files edited directly: 4 of 6, ratio 0.67, above the TRUE default
        # of 0.4, with no --threshold passed at all. Every other case here
        # either passes an explicit threshold or only requires the default to
        # be at least 0.33 (the changed-symbol case), so none of them would
        # catch a future change that silently raised the default: this one
        # pins the actual value.
        (self.src / "orders/service.py").write_text("X = 1\n", encoding="utf-8")
        (self.src / "reports/monthly.py").write_text("def summarize():\n    return 99\n", encoding="utf-8")
        (self.src / "util/text.py").write_text("def normalize(s):\n    return s.upper()\n", encoding="utf-8")
        changes = self.diff()
        self.assertEqual(changes["recommendation"], "full")
        self.assertTrue(any("ratio" in reason for reason in changes["reasons"]))

    def test_different_flags_force_a_full_run(self):
        changes = self.diff("--flags", json.dumps({"depth": "lite"}))
        self.assertEqual(changes["recommendation"], "full")
        self.assertTrue(any("flags" in reason for reason in changes["reasons"]))

    def test_without_a_target_the_runs_own_tree_is_compared(self):
        named = self.diff()
        code, out, err = run_script("diff", self.parent, "--out", self.run_dir, "--verify", cwd=self.tmp)
        self.assertEqual(code, 0, err + out)
        own = json.loads((self.run_dir / "changes.json").read_text(encoding="utf-8"))
        self.assertEqual((own["recommendation"], own["reasons"]), (named["recommendation"], named["reasons"]))
        self.assertEqual(own["recommendation"], "none")
        write(self.src, "util/text.py", "def normalize(s):\n    return s.strip().lower()\n")
        code, out, err = run_script("diff", self.parent, "--out", self.run_dir, "--verify", cwd=self.tmp)
        self.assertEqual(code, 0, err + out)
        changed = json.loads((self.run_dir / "changes.json").read_text(encoding="utf-8"))
        self.assertNotEqual(changed["recommendation"], "none")
        self.assertFalse(any("root or target" in reason for reason in changed["reasons"]))
        # A parent with no snapshot has no tree of its own to name.
        (self.parent / "snapshot/manifest.json").unlink()
        code, out, err = run_script("diff", self.parent, "--out", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 2, err + out)
        self.assertIn("give the target", err)

    def test_a_parent_run_that_does_not_exist_is_refused(self):
        # The run's id in place of its folder: read as a parent without a manifest, it said every file changed.
        code, out, err = run_script("diff", self.parent.name, self.src, "--out", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 2, err + out)
        self.assertIn(".daodan/map/runs/<run-id>", err)
        self.assertFalse((self.run_dir / "changes.json").exists())

    def test_a_parent_without_a_manifest_forces_a_full_run(self):
        (self.parent / "snapshot/manifest.json").unlink()
        code, out, _ = run_script("diff", self.parent, self.src, "--out", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 0, out)
        changes = json.loads((self.run_dir / "changes.json").read_text(encoding="utf-8"))
        self.assertEqual(changes["recommendation"], "full")
        self.assertTrue(any("manifest" in reason for reason in changes["reasons"]))
        # With no parent manifest, the raw manifest file count is 0. The
        # reported files_in_snapshot must be the denominator the ratio was
        # actually computed against (the current worktree's file count), not
        # that 0, or a consumer recomputing the ratio divides by zero.
        totals = changes["totals"]
        self.assertGreater(totals["files_in_snapshot"], 0)
        self.assertAlmostEqual(
            totals["ratio"], totals["affected_files"] / totals["files_in_snapshot"], places=4
        )

    def test_changes_md_carries_the_three_mechanical_sections(self):
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace("return attempts * 2", "return attempts * 6"), encoding="utf-8"
        )
        self.diff()
        text = (self.run_dir / "changes.md").read_text(encoding="utf-8")
        self.assertIn("## Code changes", text)
        self.assertIn("## Blast radius", text)
        self.assertIn("## Affected claims", text)

    def test_a_claim_living_only_in_the_final_report_is_not_counted(self):
        # 07-final-report.md is regenerated on every run, never carried, so a
        # citation living only there is not a work item: scan_claims must
        # exclude it even though PHASE_FILES lists it for cmd_carry and
        # cmd_check, which have their own reasons to include it.
        write(
            self.parent,
            "07-final-report.md",
            "# Codebase Map Analysis Report\n"
            "\n"
            "## Top Priority Actions\n"
            "\n"
            "1. Review `src/orders/service.py::OrderService.place` before the next release.\n",
        )
        path = self.src / "orders/service.py"
        path.write_text(
            PY_SOURCE.replace("self.repo.save(order)", "self.repo.save(order)\n        self.audit(order)"),
            encoding="utf-8",
        )
        changes = self.diff()
        phase_files = {c["phase_file"] for c in changes["claims"]}
        self.assertNotIn("07-final-report.md", phase_files)
        # The same symbol is legitimately cited in 03-flows.md too (from
        # setUp), so the fix must not have simply stopped detecting the edit.
        self.assertIn("03-flows.md", phase_files)


class CarryTests(_DiffFixture):
    def carry(self):
        code, out, err = run_script("carry", self.parent, self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 0, err + out)
        return (self.run_dir / "03-flows.md").read_text(encoding="utf-8")

    def test_unaffected_claims_are_carried_verbatim(self):
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace("self.repo.save(order)", "self.repo.save(order)\n        self.audit(order)"),
            encoding="utf-8",
        )
        self.diff()
        carried = self.carry()
        self.assertIn("- Cancelling calls `src/orders/service.py::OrderService.cancel`.", carried)

    def test_affected_claims_get_a_marker(self):
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace("self.repo.save(order)", "self.repo.save(order)\n        self.audit(order)"),
            encoding="utf-8",
        )
        self.diff()
        carried = self.carry()
        lines = carried.split("\n")
        marked = [i for i, line in enumerate(lines) if line.startswith("<!-- xray:stale")]
        # This edit affects exactly two claims: the line citing OrderService.place
        # itself (symbol-changed), and the routes.py handler line (importer,
        # since routes.py imports the file whose place method just changed). A
        # marker must sit immediately above the claim it belongs to, carrying
        # that claim's own reason and citation, so pin the correspondence by
        # reason rather than merely asserting some marker exists somewhere.
        self.assertEqual(len(marked), 2)

        changed = next(i for i in marked if "reason=symbol-changed" in lines[i])
        self.assertIn("OrderService.place", lines[changed])
        self.assertIn("OrderService.place", lines[changed + 1])

        importer = next(i for i in marked if "reason=importer" in lines[i])
        self.assertIn("api/routes.py::handler", lines[importer])
        self.assertIn("api/routes.py::handler", lines[importer + 1])

    def test_a_removed_symbol_marker_says_so(self):
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace("    def cancel(self, order_id):\n        self.repo.delete(order_id)\n", ""),
            encoding="utf-8",
        )
        self.diff()
        carried = self.carry()
        self.assertIn("reason=symbol-removed", carried)

    def test_a_carried_line_citation_is_renumbered(self):
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace("CONSTANT = 3", "CONSTANT = 3\nEXTRA = 1\nMORE = 2"), encoding="utf-8"
        )
        self.diff()
        carried = self.carry()
        self.assertIn("src/orders/service.py:19", carried)
        self.assertNotIn("src/orders/service.py:17", carried)

    def test_added_symbols_are_listed_in_changes_md(self):
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace(
                "def retry_policy(attempts=3):",
                "def audit_log(entry):\n    return entry\n\n\ndef retry_policy(attempts=3):",
            ),
            encoding="utf-8",
        )
        self.diff()
        self.carry()
        text = (self.run_dir / "changes.md").read_text(encoding="utf-8")
        self.assertIn("## Added symbols", text)
        self.assertIn("audit_log", text)

    def test_knowledge_and_phase_files_are_copied(self):
        write(self.parent, "knowledge/navigation.md", "# Project Knowledge Navigation\n")
        self.diff()
        self.carry()
        self.assertTrue((self.run_dir / "knowledge/navigation.md").exists())
        self.assertTrue((self.run_dir / "03-flows.md").exists())

    def test_a_crlf_parent_phase_file_survives_byte_for_byte(self):
        # Mixed endings on purpose: mostly CRLF, one bare-LF line in the
        # middle, and no trailing newline on the last line at all. A test
        # using only CRLF would not discriminate a normalize-then-translate
        # bug on a host whose own default text-write happens to reintroduce
        # CRLF for every "\n" (this repo's own Windows dev machine does
        # exactly that), so the bare-LF line is what actually catches it
        # here: normalizing collapses it into the surrounding CRLF style,
        # and re-translating on write cannot tell it apart from its
        # neighbours afterward. Nothing in orders/service.py changes, so
        # every line here is unmarked and passes straight through: the
        # carried bytes must equal the source bytes exactly, not merely
        # match once both are decoded through a newline-translating read.
        content = (
            "# Phase 3: Flow Tracing\r\n"
            "\r\n"
            "## Critical Paths\n"
            "\r\n"
            "- Cancelling calls `src/orders/service.py::OrderService.cancel`."
        ).encode("utf-8")
        (self.parent / "03-flows.md").write_bytes(content)
        self.diff()
        self.carry()
        carried = (self.run_dir / "03-flows.md").read_bytes()
        self.assertEqual(carried, content)


class CheckTests(_DiffFixture):
    def prepare(self):
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace("self.repo.save(order)", "self.repo.save(order)\n        self.audit(order)"),
            encoding="utf-8",
        )
        self.diff()
        run_script("carry", self.parent, self.run_dir, cwd=self.tmp)

    def test_a_surviving_marker_fails_the_check(self):
        self.prepare()
        code, out, _ = run_script("check", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("03-flows.md", out)

    def test_the_check_passes_once_every_marker_is_resolved(self):
        self.prepare()
        path = self.run_dir / "03-flows.md"
        cleaned = "\n".join(
            line for line in path.read_text(encoding="utf-8").split("\n")
            if not line.startswith("<!-- xray:stale")
        )
        path.write_text(cleaned, encoding="utf-8")
        code, out, _ = run_script("check", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 0, out)

    def test_an_added_symbol_with_no_claim_fails_the_check(self):
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace(
                "def retry_policy(attempts=3):",
                "def audit_log(entry):\n    return entry\n\n\ndef retry_policy(attempts=3):",
            ),
            encoding="utf-8",
        )
        self.diff()
        run_script("carry", self.parent, self.run_dir, cwd=self.tmp)
        code, out, _ = run_script("check", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("audit_log", out)

    def test_a_substring_of_an_unrelated_citation_does_not_count_as_documented(self):
        # "cancel" is a new top-level function, distinct from the existing
        # `OrderService.cancel` method that 03-flows.md already cites. Under a
        # bare substring match, "cancel" is found "inside" that unrelated
        # citation's text and wrongly counted as documented. The fix requires
        # the cited symbol itself to equal the added symbol, so this must
        # still fail.
        (self.src / "orders/service.py").write_text(
            PY_SOURCE + "\n\ndef cancel():\n    return None\n", encoding="utf-8",
        )
        changes = self.diff()
        run_script("carry", self.parent, self.run_dir, cwd=self.tmp)
        item = next(i for i in changes["symbols"]["added"] if i["symbol"] == "cancel")
        code, out, _ = run_script("check", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 1)
        self.assertIn(f"added symbol never documented: {item['file']}::cancel", out)

    def test_a_symbol_named_only_inside_a_stale_marker_is_not_documented(self):
        # A marker's own `cites=` field is written in the same `path::symbol`
        # shape as a real citation. Craft a run directory where the only
        # mention of the added symbol is inside that field, on a line that
        # itself starts with MARKER_PREFIX: that is the tool's own unresolved
        # bookkeeping, not documentation, and must not count as either.
        (self.src / "orders/service.py").write_text(
            PY_SOURCE.replace(
                "def retry_policy(attempts=3):",
                "def audit_log(entry):\n    return entry\n\n\ndef retry_policy(attempts=3):",
            ),
            encoding="utf-8",
        )
        changes = self.diff()
        item = next(i for i in changes["symbols"]["added"] if i["symbol"] == "audit_log")
        write(
            self.run_dir,
            "03-flows.md",
            "# Phase 3: Flow Tracing\n\n"
            "## Critical Paths\n\n"
            f"<!-- xray:stale reason=symbol-added cites={item['file']}::audit_log -->\n"
            "- An unrelated, already-resolved claim.\n",
        )
        code, out, _ = run_script("check", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 1)
        self.assertIn(f"added symbol never documented: {item['file']}::audit_log", out)

    def test_a_same_named_symbol_in_an_unrelated_file_does_not_document_the_addition(self):
        # web/views.py's new `handler` shares its bare name with the existing,
        # unrelated `api/routes.py::handler` that 03-flows.md already cites.
        # Matching by name alone would count the new symbol as documented; a
        # citation must resolve to the SAME file the symbol was actually
        # added in. Nothing else in the tree changes, so no marker is
        # generated at all: this isolates the added-symbol check completely.
        write(self.src, "web/views.py", "def handler():\n    return None\n")
        changes = self.diff()
        run_script("carry", self.parent, self.run_dir, cwd=self.tmp)
        item = next(i for i in changes["symbols"]["added"] if i["symbol"] == "handler")
        code, out, _ = run_script("check", self.run_dir, cwd=self.tmp)
        self.assertEqual(code, 1)
        self.assertIn(f"added symbol never documented: {item['file']}::handler", out)


class TsconfigAliasSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="xray-alias-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_tsconfig_paths_alias_resolves_in_import_index(self):
        from daodan.core import snapshot

        write(
            self.tmp,
            "tsconfig.json",
            '{\n'
            '  // JSONC comment\n'
            '  "compilerOptions": {\n'
            '    "baseUrl": ".",\n'
            '    "paths": {\n'
            '      "@core/*": ["src/core/*"],\n'
            '    }\n'
            '  }\n'
            '}\n',
        )
        write(self.tmp, "src/core/engine.ts", "export class Engine { run(): number { return 1; } }\n")
        write(self.tmp, "src/app/main.ts", "import { Engine } from '@core/engine';\nexport function start() { return new Engine().run(); }\n")
        manifest = read_manifest(self.tmp)
        (self.tmp / "src/core/engine.ts").write_text(
            "export class Engine { run(): number { return 2; } }\n", encoding="utf-8"
        )
        comparison = snapshot.compare_files(manifest, self.tmp)
        symbols = snapshot.compare_symbols(manifest, comparison)
        index = snapshot.build_import_index(manifest, comparison, symbols)
        radius = snapshot.blast_radius(index, comparison, symbols)
        self.assertTrue(any(r["file"].endswith("src/app/main.ts") for r in radius), radius)


if __name__ == "__main__":
    unittest.main()
