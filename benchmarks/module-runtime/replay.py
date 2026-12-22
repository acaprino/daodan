"""Replay planner answers on the five pilot projects through the product's own check: no container, no model, no run.

    uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/replay.py <work> --out <file> \\
        [--pilot <folder>]

`<work>` holds the checkouts and Daodan's records. Each project is fetched once at its pinned commit and only read
(`benchmarks/box-context/cases.py`), with the container engine off. A scripted engine gives each answer to the
`commands` task (`delegated_tasks.run`), so the schema, the check and the gaps are the product's. What would then start
is the pilot's own choice (`modal_corpus._planned_run`): importing it needs the `modal` package and launches nothing.

The answers (README, «Offline replay, planner v16») cite every id the text lets an item cite, the launch files by the
id listed where they have no room, and by their path, as an answer of the pilot did; four more have nothing to use.
`--pilot` names the folder of a pilot's extracted artifacts (`kiri-pilot-*`): the plans it saved go through the same
choice of start. Exits 1 if a citation is lost without a cause, a project offers none, a launch file's id does not
resolve or a native command moves."""
from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import sys
from collections import Counter
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "benchmarks/box-context"), str(Path(__file__).resolve().parent)]
os.environ["DAODAN_CONTAINER"] = "off"

import cases  # noqa: E402
import modal_corpus  # noqa: E402
import pilot  # noqa: E402
from daodan.core import delegated_tasks, dynamic  # noqa: E402
from daodan.core.delegated_tasks import commands, module_commands  # noqa: E402
from daodan.core.script_discovery import launchers  # noqa: E402

LISTED = "\n== launch files\n also: "  # `module_graph.text`: the launch files with no room, by the id an item cites


class Answers:
    """An engine that gives each unit its text, or fails as the provider did."""
    NAME = "replay"

    def __init__(self, texts: dict[str, str] | str, cause: str | None = None):
        self.texts, self.cause = texts, cause

    def run(self, task, say=None, cancelled=None) -> dict:
        text = self.texts if isinstance(self.texts, str) else next(
            said for name, said in self.texts.items() if f"\nUNIT: {name or commands.WHOLE}\n" in f"\n{task['prompt']}")
        return {"state": "failed" if self.cause else "done", "text": text, "cause": self.cause}


def plan(*items: tuple[str, str]) -> str:
    """The answer whose items cite, each as (type, node), and leave every other field null."""
    return json.dumps({"plan": [{"root": ".", "source": {"node": node, "args": None}, "action": {
        "type": kind, **dict.fromkeys(field for field in module_commands.TYPES[kind][0] if field != "has")}}
        for kind, node in items], "set_aside": [], "read": []})


def launch_files(unit: dict) -> dict[str, str]:
    """The path of each launch file by its id: a node that is the file itself (`premap.command_nodes`)."""
    paths = {ident: ident.rpartition(":")[0] for ident in unit["nodes"]}
    return {ident: path for ident, path in paths.items() if path and ident == f"{path}:{posixpath.basename(path)}"}


def cited(unit: dict) -> list[tuple[str, str]]:
    """Every id of the unit's text with the type of its base line or its FOUND fact, and a start for any other node: the
    proposal that could take a native start's place."""
    of_fact = {kind: name for name, (_fields, kind, _rule) in module_commands.TYPES.items() if kind}
    return [*((one["type"], ident) for ident, one in unit["base"].items()),
            *((of_fact[unit["found"][node["premap"]]["kind"]] if node.get("premap") else "start", ident)
              for ident, node in unit["nodes"].items())]


def counted(units: dict, record: dict, items: dict[str, list]) -> dict:
    """What the check kept and dropped of `items`: a citation is in the plan or in a gap that says why."""
    dropped = [gap["detail"].partition(": ")[2] for gap in record["gaps"] if gap["kind"] == "box_commands_dropped"]
    plans = {name: module["plan"] for name, module in record["output"]["modules"].items()}
    total, kept = sum(map(len, items.values())), sum(map(len, plans.values()))
    launch = [(name, unit["nodes"][ident]["declared_in"]) for name, unit in units.items()
              for ident in launch_files(unit)]
    return {"cited": total, "kept": kept, "dropped": len(dropped), "causes": dict(Counter(dropped)),
            "launch_files": len(launch),
            "launch_files_kept": sum(place in {one["declared_in"] for one in plans[name]} for name, place in launch),
            "each_kept_or_with_cause": total == kept + len(dropped) and all(dropped)}


def replay(case: str, work: Path) -> dict:
    manifest = cases.analysed(case, work)
    graph, native = commands._graph(manifest), launchers.surfaces(manifest, commands._premap(manifest))
    base = dynamic.base_for(manifest, native)

    def prepared():
        return module_commands.prepared(manifest, graph=graph, premap_record=native, base=base)

    folders = {one["root"] for one in native.get("starts") or ()}

    def starts(record: dict) -> list:
        """The start the pilot runs in each folder where the project declares one."""
        return [[one["root"], one["declared_in"], one["argv"]] for one in modal_corpus._planned_run(
            native, record, base)[1] if one["root"] in folders]

    def kept(record: dict) -> bool:
        """The native entries are all in the record the answer is laid over, and the same ones start."""
        merged = module_commands.merged(native, record, base)
        return starts(record) == starts({}) and all(
            one in (merged.get(kind) or ()) for kind in ("starts", "tests", "builds") for one in native.get(kind) or ())

    with prepared() as (given, project):
        units = given["modules"]

        def ask(texts, cause=None) -> dict:
            return delegated_tasks.run(module_commands.TASK, given, Answers(texts, cause), project)

        everything = {name: cited(unit) for name, unit in units.items()}
        paths = {name: [("command", path) for path in launch_files(unit).values()] for name, unit in units.items()}
        ids = ask({name: plan(*items) for name, items in everything.items()})
        by_path = ask({name: plan(*items) for name, items in paths.items()})
        unusable = {"empty plan": ask(plan()), "no text": ask(""), "wrong JSON root": ask("[]"),
                    "output limit": ask("", "the model reached its output limit"), "launch files by path": by_path}
        row = {"project": case, "commit": json.loads((cases.EXAMPLES / case / "source.json").read_bytes())["commit"],
               "units": len(units), "native_starts": starts({}),
               "native": {kind: len(native.get(kind) or ()) for kind in ("starts", "tests", "builds")},
               "ids": {**counted(units, ids, everything), "native_kept": kept(ids), "starts_against_native": len(
                   {one["id"] for module in ids["output"]["modules"].values() for one in module["plan"]
                    if one["type"] == "start" and one["root"] in folders} - {one["id"] for one in base["plan"]})},
               "by_path": counted(units, by_path, paths),
               "unusable": {label: {"state": record["state"], "fallback": modal_corpus._plan_problem(base, record),
                                    "gaps": sorted({gap["kind"] for gap in record["gaps"]}),
                                    "native_kept": kept(record)
                                    and module_commands.merged(native, record, base) == native}
                            for label, record in unusable.items()}}
    with mock.patch.object(module_commands, "CALL_CHARS", 1), prepared() as (given, project):
        units = given["modules"]
        listed = {name: [("start", ident) for ident in unit["text"].partition(LISTED)[2].partition("\n")[0].split()
                         if not ident.startswith("+")]  # the count of those past `LAUNCH_ITEMS`
                  for name, unit in units.items()}
        row["no_room"] = counted(units, ask({name: plan(*items) for name, items in listed.items()}), listed)
    row["holds"] = all([row["ids"]["cited"], row["ids"]["launch_files"], row["ids"]["native_kept"],
                        *(one["native_kept"] for one in row["unusable"].values()),
                        *(row[key]["each_kept_or_with_cause"] for key in ("ids", "by_path", "no_room")),
                        *(row[key]["launch_files_kept"] == row[key]["launch_files"] for key in ("ids", "no_room")),
                        not row["by_path"]["kept"]])
    return row


def saved(folder: Path) -> dict:
    """The plans a pilot kept, laid over today's base plan. A shard has what the check left of an answer and the cause
    of each drop, never the answer: the check itself is not run again."""
    rows, causes = [], Counter()
    for shard in sorted(folder.glob("kiri-pilot-*/kiri-corpus-0.json")):
        for case, row in json.loads(shard.read_bytes())["projects"].items():
            record, base = row["discovery"], {"revision": row["goals"]["revision"], "plan": row["goals"]["base"]}
            native = {kind: row.get(kind) or [] for kind in ("starts", "tests", "builds")}
            problem = modal_corpus._plan_problem(base, record)
            starts = [{one["root"]: one["declared_in"] for one in modal_corpus._planned_run(native, given, base)[1]}
                      for given in ({}, record)]
            dropped = [gap["detail"].partition(": ")[2] for gap in record["gaps"]
                       if gap["kind"] == "box_commands_dropped"]
            causes.update(re.sub(r"'[^']*'", "'...'", cause) for cause in dropped)  # what was quoted, out of a log line
            modules = ((record.get("output") or {}).get("modules") or {}).values()
            rows.append({"run": shard.parent.name.removeprefix("kiri-pilot-"), "project": case,
                         "planner": record["version"], "unusable": problem,
                         "kept": sum(len(module["plan"]) for module in modules), "dropped": len(dropped),
                         "native_starts": len(starts[0]),
                         "holds": all(dropped) and all(starts[1].get(root) == at for root, at in starts[0].items())})
    return {"cases": len(rows), "kept": sum(row["kept"] for row in rows),
            "dropped": sum(row["dropped"] for row in rows), "causes": dict(causes.most_common()),
            "unusable": sum(bool(row["unusable"]) for row in rows), "rows": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("work", type=Path, help="the folder of the checkouts and of Daodan's records")
    parser.add_argument("--only", default=pilot.PROJECTS, help="comma-separated projects; default: the pilot's five")
    parser.add_argument("--out", type=Path, help="the results, as JSON")
    parser.add_argument("--pilot", type=Path, help="the folder of a pilot's extracted artifacts")
    args = parser.parse_args()
    rows = [replay(case, args.work.resolve()) for case in args.only.split(",")]
    held = [row["holds"] for row in rows]
    result = {"planner": module_commands.VERSION, "projects": rows}
    if args.pilot:
        result["saved"] = saved(args.pilot)
        held += [bool(result["saved"]["rows"]), *(row["holds"] for row in result["saved"]["rows"])]
    report = json.dumps(result, ensure_ascii=False, indent=1) + "\n"
    print(report)
    if args.out:
        args.out.write_text(report, encoding="utf-8")
    return 0 if all(held) else 1


if __name__ == "__main__":
    raise SystemExit(main())
