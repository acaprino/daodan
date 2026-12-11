"""What the box's evidence lets a model find, with no model asked.

    python benchmarks/box-context/measure_context.py <work> [--out results/evidence.json] [case ...]

A label command of `examples/<case>/commands.json` that the project writes cites its line (`declared_in`) and the text
of that line (`has`). The box `commands` covers it when the index of its evidence (`delegated_tasks.commands._evidence`: the
snapshot's files no code analyzer reads and the text files Git tracks outside the snapshot) holds its file and the
file holds that text (runs of white space as one): the ceiling of what any model can find by choosing in the index.
A label outside it is in a file a code analyzer reads (`code`) or in no file the box lists (`absent`).

`results/context-*.json` are the same measure at commit 3ea7b4f, before the box asked by index: the single prompt of
then against the snapshot's evidence alone, in pieces.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402


def squeezed(text: str) -> str:
    return " ".join(text.split())


def place(declared_in: str) -> str:
    file, _, line = declared_in.rpartition(":")  # `path:line` or `path`: a text with no grammar
    return file if line.isdecimal() else declared_in


def measured(case: str, work: Path) -> dict:
    from daodan.core.delegated_tasks import commands as box
    from daodan.core.snapshot_store import open_snapshot
    manifest = cases.analysed(case, work)
    labels = [command for command in json.loads((cases.EXAMPLES / case / "commands.json").read_text(encoding="utf-8"))
              ["commands"] if command.get("declared_in") and command.get("has")]
    where, missing = {"evidence": 0, "covered": 0, "outside": 0, "code": 0, "absent": 0}, []
    with box._read(manifest, box._graph(manifest)) as (project, found, _marks, why):
        listed = {rel for files in found.values() for rel in files}
        with open_snapshot(manifest) as store:
            outside = listed - {rel for rel, _header in store.iter_listed()}
        for command in labels:
            rel = place(command["declared_in"])
            if rel in listed:
                where["evidence"] += 1
                where["outside"] += rel in outside
                where["covered"] += squeezed(command["has"]) in squeezed(project.text(rel) or "")
            else:
                where["code" if rel in project.files else "absent"] += 1
                missing.append(rel)
        return {"case": case, "labels": len(labels), **where, "units": len(found), "files": len(listed),
                "files_outside": len(outside), "index": sum(len(rel) + len(str(size)) + 2 for files in found.values()
                                                            for rel, size in files.items()),
                "partial": why, "missing": sorted(set(missing))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    rows = []
    for name in asked.names or cases.CASES:
        try:
            rows.append(measured(name, asked.work.resolve()))
        except Exception as error:  # noqa: BLE001 - one case that fails stops no other, and is said
            rows.append({"case": name, "failed": f"{type(error).__name__}: {error}"})
        print(json.dumps(rows[-1]), flush=True)
    if asked.out:
        asked.out.write_text(json.dumps({"cases": rows}, indent=1) + "\n", encoding="utf-8")
