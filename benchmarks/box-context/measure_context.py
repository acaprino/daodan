"""What each way of building the context lets a model find, with no model asked.

    python benchmarks/box-context/measure_context.py <work> [--piece N] [--out results/context.json] [case ...]

A label command of `examples/<case>/commands.json` that the project writes cites its line (`declared_in`) and the text
of that line (`has`). A context covers it when it holds that text (runs of white space as one): the ceiling of what
any model can find in it. Two ways are measured on the same static records (`cases.analysed`):

- `single`: today's prompt of the box `commands` (`boxes.commands.prompt`), one call;
- `pieces`: every file of the snapshot no code analyzer reads (its `language` is None: manifests, CI, docs,
  configuration), whole, in pieces of at most `--piece` characters cut at line ends, each piece a call of its unit (the
  module that holds the file, `modules.owners_of`) under the unit's header (`HEADER`, its line of the graph). `needed`
  are the pieces that hold a label command: what a model that chose from an index with no error would read.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402

PIECE = 6_000  # the characters of a call where `--piece` gives none: the decision rule's ceiling
HEADER = 400  # of them, the unit's line of the graph (module, tool, technologies, edges, entries)
INDEX_LINE = 60  # the characters of a file's line in an index: its path and its size


def squeezed(text: str) -> str:
    return " ".join(text.split())


def pieces(text: str, size: int) -> list[str]:
    """`text` in pieces of at most `size` characters, cut at line ends (a longer line is cut where it must be)."""
    out, piece = [], ""
    for line in text.splitlines(keepends=True):
        while len(line) > size:
            out, piece, line = [*out, *([piece] if piece else []), line[:size]], "", line[size:]
        if len(piece) + len(line) > size:
            out, piece = [*out, piece], ""
        piece += line
    return [*out, *([piece] if piece else [])]


def place(declared_in: str) -> str:
    file, _, line = declared_in.rpartition(":")  # `path:line` or `path`: a text with no grammar
    return file if line.isdecimal() else declared_in


def measured(case: str, work: Path, piece: int = PIECE) -> dict:
    from daodan.core import modules
    from daodan.core.boxes import commands as box
    from daodan.core.module_inventory import _Inventory
    from daodan.core.snapshot_store import open_snapshot
    manifest = cases.analysed(case, work)
    labels = [command for command in json.loads((cases.EXAMPLES / case / "commands.json").read_text(encoding="utf-8"))
              ["commands"] if command.get("declared_in") and command.get("has")]
    given = box.given(manifest)
    single = box.prompt(given)
    graph = box._graph(manifest)
    names = {module["id"]: module["name"] for module in graph.get("modules") or ()}
    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)
        language = {rel: (store.get_file(rel) or {}).get("language") for rel in inventory.files}
        texts = {}
        for rel, spoken in language.items():
            if spoken is None:
                try:
                    texts[rel] = inventory.text(rel) or ""
                except Exception:  # noqa: BLE001 - a file that is not text is no evidence
                    continue
    calls = []  # (unit, file, piece)
    for rel, text in sorted(texts.items()):
        owners = modules.owners_of(graph, rel)
        unit = names.get(owners[0], "") if owners else ""
        calls += [(unit, rel, squeezed(part)) for part in pieces(text, piece - HEADER)]
    by_file: dict = {}
    for index, (_unit, rel, _piece) in enumerate(calls):
        by_file.setdefault(rel, []).append(index)
    one, where, covered, needed = squeezed(single), {"absent": 0, "code": 0, "evidence": 0}, {"single": 0, "pieces": 0}, set()
    for command in labels:
        rel, has = place(command["declared_in"]), squeezed(command["has"])
        where["absent" if rel not in language else "code" if language[rel] is not None else "evidence"] += 1
        covered["single"] += has in one
        held = [index for index in by_file.get(rel, ()) if has in calls[index][2]]
        covered["pieces"] += bool(held)
        needed.update(held[:1])
    sizes = [len(piece) + HEADER for _unit, _rel, piece in calls]
    return {"case": case, "labels": len(labels), "where": where, "modules": len(names),
            "single": {"calls": 1, "chars": len(single), "covered": covered["single"],
                       "declared": sum(map(len, given["declared"].values())), "entries": sum(map(len, given["entries"].values()))},
            "pieces": {"files": len(texts), "calls": len(calls), "chars": sum(sizes), "largest": max(sizes, default=0),
                       "covered": covered["pieces"], "units": len({unit for unit, _rel, _piece in calls})},
            "needed": {"calls": len(needed), "chars": sum(sizes[index] for index in needed),
                       "index": INDEX_LINE * len(texts)}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--piece", type=int, default=PIECE)
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    rows = []
    for name in asked.names or cases.CASES:
        try:
            rows.append(measured(name, asked.work.resolve(), asked.piece))
        except Exception as error:  # noqa: BLE001 - one case that fails stops no other, and is said
            rows.append({"case": name, "failed": f"{type(error).__name__}: {error}"})
        print(json.dumps(rows[-1]), flush=True)
    if asked.out:
        asked.out.write_text(json.dumps({"piece": asked.piece, "header": HEADER, "cases": rows}, indent=1) + "\n", encoding="utf-8")
