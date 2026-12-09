"""Every case has the same page: the sections in one order, an empty one said, a row with the record's own fields."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import case_pages  # noqa: E402
import real_references  # noqa: E402


def _sections(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith("## ")]


def test_a_page_has_the_eighteen_sections_even_for_a_case_with_nothing_and_a_row_keeps_its_fields(tmp_path, monkeypatch):
    monkeypatch.setattr(real_references, "FIXTURES", tmp_path)
    for case, files in {
        "empty": {"source.json": {"repo": "r", "commit": "c" * 40, "licence": "MIT", "why": "w"}},
        "full": {"source.json": {"repo": "r", "commit": "c" * 40, "licence": "MIT", "why": "w"},
                 "system.json": {"made": "d", "nodes": [{"name": "Negozio", "type": "altro", "what": "Un | negozio."}],
                                 "flows": [{"name": "Acquisto", "area": "ordini", "types": ["funzionale"], "nodes": ["Negozio"],
                                            "entries": [{"node": "Negozio", "kind": "rotta", "what": "POST /buy"}], "effects": [],
                                            "arrows": [{"from": "Negozio", "to": "Negozio", "data": "ordine", "kind": "chiamata",
                                                        "cite": "app.py:3", "has": "buy("}]}]},
                 "graph.json": {"modules": [{"name": None, "root": "."}], "entry_points": {"route": [{"path": "/buy"}]},
                                "stores": {"db/orders": {"writes": ["app.py::buy"]}}},
                 "commands.json": {"commands": [{"kind": "starts", "unit": ".", "argv": ["flask", "run"], "source": "proposal"}],
                                   "environment": [{"name": "KEY", "secret": True}]}},
    }.items():
        (tmp_path / case).mkdir()
        for name, value in files.items():
            (tmp_path / case / name).write_text(json.dumps(value), encoding="utf-8")
    empty, full = case_pages.page("empty"), case_pages.page("full")
    assert _sections(empty) == _sections(full) and len(_sections(full)) == 18
    assert empty.count("None.") > full.count("None.") > 0
    assert full.startswith("# Negozio (`full`)") and "### Acquisto" in full
    assert "| 1 | Negozio | Negozio | ordine | chiamata | app.py:3 | buy( |" in full  # a step, numbered, with its fields
    assert "Un \\| negozio." in full and "| db/orders | `{\"writes\": [\"app.py::buy\"]}` |" not in full
    assert "| db/orders | app.py::buy |" in full and "| KEY | yes |" in full
    assert "## 15. Commands proposed where the project declares none\n\n| kind | unit | argv | source |" in full


def test_main_writes_index_only_by_default_and_pages_only_with_out(tmp_path, monkeypatch):
    fixtures = tmp_path / "examples"
    case_dir = fixtures / "alpha"
    case_dir.mkdir(parents=True)
    (case_dir / "source.json").write_text(
        json.dumps({"repo": "https://example.invalid/a", "commit": "a" * 40, "licence": "MIT", "why": "Proves index."}),
        encoding="utf-8",
    )
    (case_dir / "graph.json").write_text("{}", encoding="utf-8")
    index_path = tmp_path / "docs/real-cases/README.md"
    monkeypatch.setattr(real_references, "FIXTURES", fixtures)
    monkeypatch.setattr(case_pages, "INDEX", index_path)

    assert case_pages.main([]) == 0
    assert sorted(p.name for p in index_path.parent.iterdir()) == ["README.md"]
    assert "| [`alpha`](../../examples/alpha/) |" in index_path.read_text(encoding="utf-8")

    out_dir = tmp_path / "rendered"
    assert case_pages.main(["--out", str(out_dir)]) == 0
    assert sorted(p.name for p in out_dir.iterdir()) == ["README.md", "alpha.md"]
    assert "| [`alpha`](alpha.md) |" in (out_dir / "README.md").read_text(encoding="utf-8")
