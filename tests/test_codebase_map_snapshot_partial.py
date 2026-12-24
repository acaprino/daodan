"""A file with a syntax error is read around it: its facts outside the parser's ERROR nodes are kept, and the
lines of each are a declared gap. tinyxml2's xmltest.cpp lost 3,498 references to one `#if` inside a call's
arguments, which tree-sitter cannot read.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_snapshot_partial.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import code_graph  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from partial_fixtures import BROKEN, XMLTEST  # noqa: E402


def _called(payload: dict, line: int) -> bool:
    return any(ref["kind"] == "call" and ref["span"][0] == line and ref["parts"][-1:] in (["ok"], ["Ok"], ["helper"])
               for ref in payload["references"])


@pytest.mark.parametrize("language", sorted(BROKEN))
def test_a_file_with_a_syntax_error_keeps_its_facts_around_the_error(tmp_path, language):
    """The reader keeps the facts outside each ERROR node (the walkers skip them, a reference one overlaps is
    dropped) and names the lines of each in `unread`; the file is still a parse error."""
    name, source, before, error, after = BROKEN[language]
    path = tmp_path / name
    path.write_text(source, encoding="utf-8")
    entry = snapshot.file_entry(path)
    assert entry["status"] == "parse-error" and any(note.startswith("syntax error:") for note in entry["parser_notes"])
    payload = entry.get("semantic")
    assert payload is not None, entry["parser_notes"]
    assert any(l0 <= error <= l1 for l0, l1 in payload["unread"]), payload["unread"]
    assert _called(payload, before), payload["references"]
    if not any(l0 <= after <= l1 for l0, l1 in payload["unread"]):
        assert _called(payload, after), (payload["unread"], payload["references"])


def test_the_snapshot_and_the_graph_read_the_file_around_its_error_and_declare_the_rest(tmp_path):
    """The store keeps a partial file's facts (`partial`, with the lines it could not read); the graph measures
    the sites outside them and lists the file among those it could not read whole, with those lines and the
    references the index holds in them."""
    project = tmp_path / "proj"
    project.mkdir()
    (project / "main.cpp").write_text(XMLTEST, encoding="utf-8")
    manifest = tmp_path / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with code_graph.Snapshot(manifest) as snap:
        status, = snap.connection.execute("SELECT status FROM sem_coverage WHERE file = 'main.cpp'").fetchone()
        assert status == "partial"
        calls = {(rel, span[0], ".".join(parts)) for _id, rel, kind, _r, _t, span, parts, _x in snap.references("cpp")
                 if kind == "call"}
        assert {("main.cpp", 4, "helper"), ("main.cpp", 11, "helper")} <= calls
        index = code_graph.Index(snap.root)
        index.documents = {"main.cpp": [code_graph.Occurrence(4, 12, 4, 18, "helper", False, None),
                                        code_graph.Occurrence(5, 4, 5, 10, "printf", False, None)]}
        [unread] = code_graph.unread(index, snap, "cpp")
    assert unread["path"] == "main.cpp" and unread["references"] == 1 and unread["reason"].startswith("syntax error")
    assert any(l0 <= 5 <= l1 for l0, l1 in unread["lines"]) and not any(l0 <= 4 <= l1 for l0, l1 in unread["lines"])
