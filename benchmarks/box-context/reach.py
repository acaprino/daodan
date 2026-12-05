"""What the v5 box can show the model of each need the pre-map alone leaves uncovered, with no model asked.

    python benchmarks/box-context/reach.py <work> [--out results/reach.json] [case ...]

For every group of needs of `needed/<case>.json` that run A (the pre-map's starts and tests, `score.py`) does not
cover, and for every unit the group names, it reads the input `module_commands.prepared` gives that unit and says:

- `found`: a FOUND fact of the unit (a pre-map command in its folder or above) is the need's command (`score.same`);
- `offered`: the file the need cites is among the unit's files, the ones the model may choose from;
- `readable`: that file fits the box's read budget (`commands.READ`), so the model can read it whole if it chooses it;
- `all_read`: the unit's files all fit the budget, so they are all read with no choice;
- `root`: the need's folder against the unit's (`same`, `above`, `below`, `apart`): an answer for the unit in its own
  folder covers a need of another folder only by the line it cites;
- and the same `offered` and `readable` for the file of the build the need asks for, where it asks for one.

A need the box cannot reach (its file not offered, or too long to read, or none of its build) is lost before any model
reads it: the reason is the box's input, not the model's answer. Nothing of a project runs.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402
import score  # noqa: E402


def relation(need_root: str, unit_root: str) -> str:
    need, unit = score.folder(need_root), score.folder(unit_root)
    if need == unit:
        return "same"
    if need == "." or unit.startswith(need + "/"):
        return "above"
    if unit == "." or need.startswith(unit + "/"):
        return "below"
    return "apart"


def file_reach(cited: str | None, files: dict, size_of) -> dict:
    file, line, _ = score.place(cited)
    size = files.get(file) if file in files else size_of(file)
    from daodan.core.boxes import commands
    return {"file": file, "line": line, "offered": file in files, "size": size,
            "readable": size is not None and size <= commands.READ}


def reached(case: str, work: Path) -> dict:
    from daodan.core.boxes import commands, module_commands

    manifest = cases.manifest(case, work)
    graph, record = commands._graph(manifest), commands._premap(manifest)
    project = manifest.parents[1] / "project"
    truth = json.loads((score.NEEDED / f"{case}.json").read_text(encoding="utf-8"))
    premap = score.premap_commands(record, project)
    groups: dict[tuple, list[int]] = {}
    for index, need in enumerate(truth["needs"]):
        for unit in need["units"]:
            groups.setdefault((unit, need["kind"], need["surface"]), []).append(index)

    def covered(index: int) -> bool:
        need = truth["needs"][index]
        found = [one for one in premap if score.covers(one, need)]
        if need.get("build"):
            found = [one for one in found if score.brings_part(one, need, "build")]
        return bool(found)

    def size_of(rel: str) -> int | None:
        path = project / rel
        return path.stat().st_size if rel and path.is_file() else None

    rows = []
    with module_commands.prepared(manifest, graph=graph, premap_record=record) as (given, _project):
        for (unit, kind, surface), indexes in sorted(groups.items(), key=lambda item: [str(part) for part in item[0]]):
            if any(covered(index) for index in indexes):
                continue
            unit_input = given["modules"].get(unit)
            ways = []
            for index in indexes:
                need = truth["needs"][index]
                if unit_input is None:
                    ways.append({"need": index, "unit_missing": True})
                    continue
                files = unit_input["files"]
                facts = [{**fact, "place": score.place(fact.get("declared_in"), project)}
                         for fact in unit_input["found"].values() if fact["kind"] == kind]
                way = {"need": index, "argv": " ".join(need["argv"]), "root": relation(need["root"], unit_input["module"]["root"]),
                       "found": any(score.same(fact, need, plain=kind == "starts" and surface is None) for fact in facts),
                       **file_reach(need["declared_in"], files, size_of),
                       "files": len(files), "files_chars": sum(files.values()),
                       "all_read": sum(files.values()) <= commands.READ}
                if need.get("build"):
                    built = file_reach(need["build"]["declared_in"], files, size_of)
                    way["build"] = {"argv": " ".join(need["build"]["argv"]), "offered": built["offered"],
                                    "readable": built["readable"], "file": built["file"]}
                ways.append(way)
            rows.append({"unit": unit, "kind": kind, "surface": surface,
                         "unit_root": unit_input["module"]["root"] if unit_input else None, "ways": ways})
    states = {one.get("source") or one.get("name"): one.get("state") for one in record.get("sources") or ()
              if isinstance(one, dict)}
    return {"case": case, "uncovered_by_premap": rows,
            "premap_not_run": sorted(name for name, state in states.items() if state == "not_run")}


def lost_before_model(row: dict) -> bool:
    """No way of the group reaches the model: its file is not offered or not readable, or its build is not."""
    return not any(way.get("found") or (way.get("offered") and way.get("readable")
                                        and (not way.get("build") or (way["build"]["offered"] and way["build"]["readable"])))
                   for way in row["ways"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    result = []
    for case in asked.names or cases.CASES:
        row = reached(case, asked.work.resolve())
        for group in row["uncovered_by_premap"]:
            group["lost_before_model"] = lost_before_model(group)
        result.append(row)
        lost = sum(group["lost_before_model"] for group in row["uncovered_by_premap"])
        print(f"{case}: {len(row['uncovered_by_premap'])} groups the pre-map leaves, {lost} lost before the model",
              flush=True)
    if asked.out:
        asked.out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
