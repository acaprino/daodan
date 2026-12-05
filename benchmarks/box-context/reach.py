"""Whether a command node holds each need the pre-map alone leaves uncovered, with no model asked.

    python benchmarks/box-context/reach.py <work> [--out results/reach-nodes.json] [case ...]

For every group of needs of `needed/<case>.json` that run A (the pre-map's starts and tests, `score.py`) does not
cover, and for every unit the group names, it reads the project's command nodes (`premap/command_nodes.py`, each file
`READERS` knows among those the box reads) and the facts `module_commands.prepared` gives that unit, and says per way:

- `found`: a FOUND fact of the unit (a pre-map command in its folder or above) is the need's command (`score.same`);
- `in_node`: a node of the project is the need: its folder with its `call` or its line, or the line of one of its
  `runs` (`score.same`); `node` is its id;
- `build_in_node`: the same for the build the need asks for, where it asks for one;
- `root`: the need's folder against the unit's (`same`, `above`, `below`, `apart`).

A group no node holds is printed with the file its need cites and that file's gaps, or that no reader knows the file.
Nothing of a project runs.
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


def nodes(manifest: Path, project) -> tuple[list[dict], dict[str, list[str]]]:
    """The command nodes of the files the box reads (`commands.Project`: the snapshot's, and the evidence its
    inventory leaves out, as czkawka's `justfile`), and each file's gaps."""
    from daodan.core import premap
    from daodan.core.premap import command_nodes, npm_start
    from daodan.core.snapshot_store import open_snapshot

    found, gaps = [], {}
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        managers = npm_start.named(npm_start._manifests(context))
        for rel in sorted(project.files):
            if command_nodes.reader(rel) is None:
                continue
            text = project.text(rel)
            if text is None:
                gaps[rel] = ["not readable"]
                continue
            runner = npm_start.runner(posixpath.dirname(rel) or ".", context.inventory, managers)
            read, _variables, gaps[rel] = command_nodes.read(rel, text, npm=runner)
            found += read
    return found, gaps


def holder(found: list[dict], wanted: dict, plain: bool = False) -> str | None:
    """The id of the node that is the command `wanted`."""
    for node in found:
        places = [(node["file"], line, False) for line in (node["line"], *(line for line, _ in node["runs"]))]
        if score.same({"root": node["root"], "argv": node["call"], "place": places[0], "confirmed_places": places[1:]},
                      wanted, plain=plain):
            return node["id"]
    return None


def reached(case: str, work: Path) -> dict:
    from daodan.core.boxes import commands, module_commands
    from daodan.core.premap import command_nodes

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
        held = [one for one in premap if score.covers(one, need)]
        if need.get("build"):
            held = [one for one in held if score.brings_part(one, need, "build")]
        return bool(held)

    def why(need: dict) -> str:
        file = score.place(need["declared_in"])[0]
        if command_nodes.reader(file) is None:
            return f"no reader for {file}"
        return f"no node of {file} at {need['declared_in']}" + "".join(f"; {gap}" for gap in gaps.get(file, ()))

    rows = []
    with module_commands.prepared(manifest, graph=graph, premap_record=record) as (given, box):
        found, gaps = nodes(manifest, box) if box else ([], {})
        for (unit, kind, surface), indexes in sorted(groups.items(), key=lambda item: [str(part) for part in item[0]]):
            if any(covered(index) for index in indexes):
                continue
            unit_input, plain, ways = given["modules"].get(unit), kind == "starts" and surface is None, []
            for index in indexes:
                need = truth["needs"][index]
                if unit_input is None:
                    ways.append({"need": index, "unit_missing": True})
                    continue
                facts = [{**fact, "place": score.place(fact.get("declared_in"), project)}
                         for fact in unit_input["found"].values() if fact["kind"] == kind]
                node = holder(found, need, plain)
                way = {"need": index, "argv": " ".join(need["argv"]), "declared_in": need["declared_in"],
                       "root": relation(need["root"], unit_input["module"]["root"]),
                       "found": any(score.same(fact, need, plain=plain) for fact in facts),
                       "in_node": node is not None, "node": node, **({} if node else {"why": why(need)})}
                if need.get("build"):
                    built = holder(found, need["build"])
                    way["build"] = {"argv": " ".join(need["build"]["argv"]), "build_in_node": built is not None,
                                    "node": built}
                ways.append(way)
            rows.append({"unit": unit, "kind": kind, "surface": surface,
                         "unit_root": unit_input["module"]["root"] if unit_input else None, "ways": ways,
                         "in_node": any(way.get("in_node") for way in ways)})
    return {"case": case, "nodes": len(found), "uncovered_by_premap": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    result = [reached(case, asked.work.resolve()) for case in asked.names or cases.CASES]
    groups = [(row["case"], group) for row in result for group in row["uncovered_by_premap"]]
    for case, group in groups:
        if not group["in_node"]:
            print(f"{case} {group['unit']} {group['kind']} {group['surface'] or ''}: "
                  + " | ".join(way.get("why", "the unit is not in the graph") for way in group["ways"]))
    # a group's build: of its first way a node holds, as the group's command is that way's
    builds = [way["build"]["build_in_node"] for _, group in groups
              for way in [next((way for way in group["ways"] if way.get("in_node")), {})] if way.get("build")]
    print(f"{sum(group['in_node'] for _, group in groups)} of {len(groups)} groups in a node; "
          f"{sum(builds)} of {len(builds)} of their builds in a node; {sum(row['nodes'] for row in result)} nodes")
    if asked.out:
        asked.out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
