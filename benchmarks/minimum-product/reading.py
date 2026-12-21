"""D02.1. Compare source expectations with one isolated Step 2 snapshot per case."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from daodan.core import snapshot  # noqa: E402
from daodan.core.snapshot_store import _unpack, open_snapshot  # noqa: E402
from test_codebase_map_snapshot_partial import BROKEN  # noqa: E402

PYTHON = """def ok():
    return 1
answer = ok()
"""
MEMBER = """struct Reader {
    int helper(int v) { return v; }
    int read() {
        int a = helper(1);
        int b = (1 + 2);
        return helper(a + b);
    }
};
"""
SQL = """-- CREATE TABLE phantom (id INT);
CREATE TABLE actual (id INT);
SELECT 'CREATE TABLE ghost (id INT)';
"""


def fixtures():
    # Keep one shared set of input literals with the partial-reading regression tests.
    # No test function is called. Line numbers refer to the fixtures, starting at one.
    for language, (path, broken, before, error, after) in sorted(BROKEN.items()):
        if language in {"c", "cpp"}:
            name = "helper"
            # Drop the entire preprocessor-dependent call and preserve the helper calls.
            lines = broken.splitlines(keepends=True)
            full = "".join(lines[:4] + ["\n"] * 6 + lines[10:])
        else:
            name = "Ok" if language == "csharp" else "ok"
            full = broken.replace("(1 + )", "(1 + 2)")
        # Free C++ functions have no lexical binding. A translation unit can add overloads
        # (languages.semantic._CFamilyEvidence). Keep the call sites with their reason.
        reason = "included-name-undeclared" if language == "cpp" else None
        yield language, path, full, name, [before, after], None, reason
        yield language, path, broken, name, [before, after], error, reason
    yield "cpp", "member.cpp", MEMBER, "helper", [4, 6], None
    yield "cpp", "member.cpp", MEMBER.replace("(1 + 2)", "(1 + )"), "helper", [4, 6], 5
    yield "python", "main.py", PYTHON, "ok", [3], None
    yield "python", "main.py", PYTHON + "def unfinished(\n", "ok", [], 4
    yield "sql", "schema.sql", SQL, "actual", [], None


def observe(manifest, path, name):
    with open_snapshot(manifest) as store:
        entry = store.get_file(path)
        if entry is None:
            return {"status": "missing"}
        sql = store.connection
        coverage = sql.execute("SELECT status FROM sem_coverage WHERE file=?", (path,)).fetchone()
        calls = sql.execute("""
            SELECT r.l0, d.name, d.file, r.resolution, r.payload
            FROM sem_references r LEFT JOIN sem_declarations d ON d.id=r.target_id
            WHERE r.file=? AND r.kind='call' AND r.last_name=? ORDER BY r.l0
        """, (path, name))
        return {"language": entry["language"], "status": entry["status"],
                "coverage": coverage[0] if coverage else None, "symbols": sorted(entry["symbols"]),
                "declarations": [r[0] for r in sql.execute(
                    "SELECT name FROM sem_declarations WHERE file=? ORDER BY l0,c0", (path,))],
                "calls": [[*r[:4], _unpack(r[4]).get("reason")] for r in calls],
                "unread": (entry.get("semantic") or {}).get("unread", []),
                "notes": entry.get("parser_notes", [])}


def compare(language, path, source, name, sites, error, unresolved=None):
    with tempfile.TemporaryDirectory() as work:
        root = Path(work) / "project"
        root.mkdir()
        (root / path).write_text(source, encoding="utf-8")
        manifest = root.parent / "manifest.sqlite"
        snapshot.read_project(root, manifest)
        observed = observe(manifest, path, name)
    status = "parsed" if error is None else "parse-error"
    coverage = "ast" if error is None else "lexical" if language == "python" else "partial"
    expected = {"language": language, "status": status, "symbol": name, "calls": sites, "error_line": error}
    failures = []
    if observed.get("status") != status or observed.get("language") != language:
        failures.append("reading")
    if name not in observed.get("symbols", []) + observed.get("declarations", []):
        failures.append("declaration")
    if language == "sql":
        if {"phantom", "ghost"}.intersection(observed.get("symbols", [])):
            failures.append("non-code")
    else:
        expected["coverage"] = coverage
        if observed.get("coverage") != coverage:
            failures.append("coverage")
        if error is not None and not observed.get("notes"):
            failures.append("missing cause")
        if coverage == "partial" and not any(lo <= error <= hi for lo, hi in observed.get("unread", [])):
            failures.append("unread range")
        if coverage == "lexical" and (observed.get("calls") or observed.get("declarations")):
            failures.append("semantic facts after Python syntax error")
        if unresolved:
            expected["unresolved_reason"] = unresolved
        for line in sites:
            matches = [call for call in observed.get("calls", []) if call[0] == line]
            if unresolved:
                if matches != [[line, None, None, "unresolved", unresolved]]:
                    failures.append(f"unresolved call at line {line}")
            elif [call[:4] for call in matches] != [[line, name, path, "resolved"]]:
                failures.append(f"binding at line {line}")
    return {"file": path, "source": source, "expected": expected, "observed": observed, "failures": failures}


if __name__ == "__main__":
    for fixture in fixtures():
        print(json.dumps(compare(*fixture)))
