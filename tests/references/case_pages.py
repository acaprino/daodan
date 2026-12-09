#!/usr/bin/env python3
"""Write the corpus index, or on-demand Markdown pages for every real case, one template for all.

    python tests/references/case_pages.py              # update docs/real-cases/README.md (index only)
    python tests/references/case_pages.py --out DIR    # write <case>.md pages and README.md into DIR

A page is the whole of `source.json`, `system.json`, `graph.json` and `commands.json` of
`examples/<case>/`, nothing added and nothing left out: the same
sections in the same order for every case, an empty one saying «None.», and every table with the reference's own
field names as its columns, so that a row reads back as the record it came from. The JSON files and `<case>.daodan`
stay the tracked files; full per-case pages are rendered on demand outside tracked `docs/real-cases/`.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import real_references  # noqa: E402

INDEX = HERE.parents[1] / "docs/real-cases/README.md"
# The columns that come first in a table, in this order, where a record has them; the others follow as they appear.
FIRST = ("#", "name", "store", "category", "kind", "surfaces", "runnable", "unit", "interface", "module", "method", "path", "from", "to", "node", "type", "position",
         "inside", "on", "root", "tool", "manifest", "argv", "source", "grade", "declared_in", "has", "what", "why")


def _cell(value) -> str:
    """A value as the text of a cell: a word as it is, a list of words joined, anything nested as its JSON."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (str, int, float)):
        return str(value)
    if isinstance(value, list) and all(isinstance(item, (str, int, float)) for item in value):
        return ", ".join(map(str, value))
    return f"`{json.dumps(value, ensure_ascii=False)}`"


STEP = ("#", "from", "to", "data", "kind", "cite", "has")  # a step of a flow reads in the order it is walked


def _records(rows: list, first: tuple = FIRST) -> list[str]:
    """The table of a list of records, one column per field any of them has; with `STEP`, numbered."""
    rows = [row if isinstance(row, dict) else {"what": row} for row in rows]
    if first is STEP:
        rows = [{"#": index, **row} for index, row in enumerate(rows, 1)]
    seen = list(dict.fromkeys(key for row in rows for key in row))
    head = [key for key in first if key in seen] + [key for key in seen if key not in first]
    return real_references._table(head, [[_cell(row.get(key)) for key in head] for row in rows])


def _flow(flow: dict) -> list[str]:
    lines = [f"### {flow['name']}", ""]
    lines += real_references._table(["field", "value"], [[key, _cell(flow[key])] for key in flow
                                                           if key not in ("name", "arrows", "entries", "effects")])
    for title, key in (("Entries", "entries"), ("Effects", "effects")):
        lines += [f"**{title}**", "", *_records(flow.get(key, []))]
    return lines + ["**Steps**", "", *_records(flow.get("arrows", []), STEP)]


def page(case: str) -> str:
    """The page of a case, from its reference files."""
    folder = real_references.FIXTURES / case
    read = lambda name: json.loads((folder / name).read_text(encoding="utf-8")) if (folder / name).is_file() else {}
    source, system, graph, commands = read("source.json"), read("system.json"), read("graph.json"), read("commands.json")
    nodes, flows, each = system.get("nodes", []), system.get("flows", []), commands.get("commands", [])
    title = next((node["name"] for node in nodes if not node.get("inside") and node.get("position", "internal") == "internal"), case)
    declared = [one for one in each if one["source"] != "proposal"]
    proposed = [one for one in each if one["source"] == "proposal"]
    entries = graph.get("entry_points", {})
    counts = {"nodes": len(nodes), "flows": len(flows), "flow steps": sum(len(flow["arrows"]) for flow in flows),
              "modules": len(graph.get("modules", [])), "entry points": sum(map(len, entries.values())),
              "routes joined to callers": len(graph.get("routes", [])), "external calls": len(graph.get("external_calls", [])),
              "stores": len(graph.get("stores", {})), "declared commands": len(declared), "proposed commands": len(proposed),
              "environment variables": len(commands.get("environment", [])),
              "of which secret": sum(one["secret"] for one in commands.get("environment", [])),
              "logins": len(commands.get("logins", []))}
    lines = [f"# {title} (`{case}`)", "",
             f"Written by `python tests/references/case_pages.py` from the references in "
             f"`examples/{case}/`: never edited by hand. It is what Daodan should give for "
             f"this project, written by reading the source at the commit below, without running it and without Daodan.", "",
             "## 1. Source", "",
             *real_references._table(["field", "value"], [[key, _cell(value)] for key, value in source.items()]
                     + [["made", system.get("made", "")]]),
             "## 2. At a glance", "", *real_references._table(["what", "count"], [[key, value] for key, value in counts.items()]),
             "## 3. System nodes", "", *_records(nodes),
             "## 4. Flows", ""]
    for flow in flows:
        lines += _flow(flow)
    if not flows:
        lines += ["None.", ""]
    lines += ["## 5. Areas and packages", "", *_records(system.get("areas", [])), *_records(system.get("packages", [])),
              "## 6. Modules", "", *_records(graph.get("modules", [])),
              "## 7. Edges between modules", "", *_records(graph.get("module_edges", [])),
              "## 8. External services and projects", "", *_records(graph.get("externals", [])),
              "## 9. Entry points", ""]
    for kind, found in entries.items():
        lines += [f"### {kind}", "", *_records(found)]
    if not entries:
        lines += ["None.", ""]
    lines += ["## 10. Routes and their callers", "", *_records(graph.get("routes", [])),
              "## 11. Calls to external services", "", *_records(graph.get("external_calls", [])),
              "## 12. Stores", "", *_records([{"store": name, **(store if isinstance(store, dict) else {"what": store})}
                                             for name, store in graph.get("stores", {}).items()]),
              "## 13. Configuration", "", *_records(graph.get("config", [])),
              "## 14. Commands the project declares", "", *_records(declared),
              "## 15. Commands proposed where the project declares none", "", *_records(proposed),
              "## 16. Environment variables and credentials", "", *_records(commands.get("environment", [])),
              "## 17. Logins", "", *_records(commands.get("logins", [])),
              "## 18. Gaps", "",
              "### Of the system map", "", *_records(system.get("gaps", [])),
              "### Of the graph", "", *_records(graph.get("gaps", [])),
              "### Of the commands", "", *_records(commands.get("gaps", []))]
    return "\n".join(lines)


def index(cases: Iterable[str], *, link_pages: bool = False) -> str:
    """The index of the corpus: one row per case."""
    rows = []
    for case in cases:
        folder = real_references.FIXTURES / case
        source = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        target = f"{case}.md" if link_pages else f"../../examples/{case}/"
        rows.append([f"[`{case}`]({target})", source["repo"], source["commit"][:8],
                     "yes" if (folder / "commands.json").is_file() else "no", source["why"]])
    subtitle = (
        "Written by `python tests/references/case_pages.py --out <dir>`: never edited by hand. "
        "One page per case, all with the same 18 sections, from the references in `examples/<case>/`."
        if link_pages else
        "Written by `python tests/references/case_pages.py`: never edited by hand. "
        "Each case lives in `examples/<case>/` (`<case>.daodan` and reference JSON files)."
    )
    return "\n".join(["# Real cases of the corpus", "", subtitle, "",
                      *real_references._table(["Case", "Repository", "Commit", "Commands", "What it proves"], rows)])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the corpus index or on-demand real-case Markdown pages.")
    parser.add_argument("--out", type=Path, help="Write per-case <case>.md pages and a local README.md into this directory.")
    args = parser.parse_args(argv)
    cases = real_references.cases()
    if args.out is None:
        INDEX.parent.mkdir(parents=True, exist_ok=True)
        INDEX.write_bytes(index(cases).encode("utf-8"))
        print(f"{len(cases)} cases indexed in {INDEX}")
        return 0
    args.out.mkdir(parents=True, exist_ok=True)
    pages = {case: page(case) for case in cases}
    for case, text in pages.items():
        (args.out / f"{case}.md").write_bytes(text.encode("utf-8"))
    (args.out / "README.md").write_bytes(index(pages, link_pages=True).encode("utf-8"))
    print(f"{len(pages)} pages in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
