#!/usr/bin/env python3
"""Write the page of every real case that has its references, one template for all.

    python case_pages.py        # docs/real-cases/<case>.md for every case, and the index README.md

A page is the whole of `source.json`, `system.json`, `graph.json` and `commands.json` of
`benchmarks/project-model/fixtures/real-<case>/` (`case-brief.md`), nothing added and nothing left out: the same
sections in the same order for every case, an empty one saying «None.», and every table with the reference's own
field names as its columns, so that a row reads back as the record it came from. It is what a person reads and what
a training set is generated from; the JSON files stay the source, and a page is never edited by hand.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import real_references  # noqa: E402

PAGES = HERE.parents[1] / "docs/real-cases"
# The columns that come first in a table, in this order, where a record has them; the others follow as they appear.
FIRST = ("#", "name", "store", "kind", "unit", "interface", "module", "method", "path", "from", "to", "node", "type", "position",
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
    folder = real_references.FIXTURES / f"real-{case}"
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
             f"Written by `python benchmarks/system-map/case_pages.py` from the references in "
             f"`benchmarks/project-model/fixtures/real-{case}/`: never edited by hand. It is what Daodan should give for "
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


def index(pages: dict[str, str]) -> str:
    """The index of the pages: one row per case."""
    rows = []
    for case in pages:
        folder = real_references.FIXTURES / f"real-{case}"
        source = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        rows.append([f"[`{case}`]({case}.md)", source["repo"], source["commit"][:8],
                     "yes" if (folder / "commands.json").is_file() else "no", source["why"]])
    return "\n".join(["# Real cases of the corpus", "",
                      "Written by `python benchmarks/system-map/case_pages.py`: never edited by hand. One page per case, all "
                      "with the same 18 sections, from the references in `benchmarks/project-model/fixtures/real-<case>/` "
                      "([`case-brief.md`](../../benchmarks/system-map/case-brief.md)). The register of the commands of every "
                      "case is [`COMMANDS.md`](../../benchmarks/project-model/COMMANDS.md).", "",
                      *real_references._table(["Case", "Repository", "Commit", "Commands", "What it proves"], rows)])


def main() -> int:
    pages = {case: page(case) for case in real_references.cases()}
    PAGES.mkdir(parents=True, exist_ok=True)
    for case, text in pages.items():
        (PAGES / f"{case}.md").write_bytes(text.encode("utf-8"))
    (PAGES / "README.md").write_bytes(index(pages).encode("utf-8"))
    print(f"{len(pages)} pages in {PAGES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
