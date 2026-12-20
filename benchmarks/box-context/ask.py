"""The box `commands` asked of a real model, its answer scored against the corpus' labels.

    python benchmarks/box-context/ask.py <work> [--endpoint janura-bench] [--model <id>] [--variant toolchains]
                                         [--engine remote|claude_code] [--jobs N] [--out results/x.json]
                                         [--rescore] [case ...]

The box is the pipeline's (`delegated_tasks.commands`, its calls and its sizes), on the static records of `cases.analysed`. By
default the engine targets the repo's portable Mukade endpoint (`janura-bench` in `.mukade/endpoints.json`, key in
`JANURA_LLM_API_KEY`); `--engine claude_code --model sonnet` switches to a local harness. Every call runs in an empty
folder, masked by Secretlint first (`delegated_tasks.run`). What is counted is engine-neutral: the calls, the characters sent
(the instruction with its schema, and the text) and received.

A label command the project writes is `placed` when a command of the answer cites its file within `NEAR` lines of its
line (a label gives a script's body where an answer may give the words that call it, and both are the same line),
`found` when the answer holds its words (`argv`, runs of white space as one), `strict` when in the same folder too.
Of the proposals the box kept, `proposed_tool` are those whose first word is a tool the unit's module declares
(its `toolchains` in the graph).

`--read N` asks with another count of characters a unit. `--variant toolchains` gives each module of the input its `toolchains` (the tool and its version, as the graph has
them) and where a command runs (`runs_in`: Daodan's Linux container, the tools on its PATH), which the header of a
unit then shows: a variant of the input tried here before it enters the box. `--rescore` scores the answers kept in
`<work>` again, asking nothing.

`results/ask-single-*.json` and `results/ask-index-*.json` are the measures at commit 3ea7b4f that chose this way: the
single prompt of then against the calls by index at three sizes, on the snapshot's evidence alone and no proposal.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402
import llm_gateway  # noqa: E402
from measure_context import place, squeezed  # noqa: E402

NEAR = 3  # the lines around a cited line that count as it, as the box's check has it (`delegated_tasks.commands.NEAR`)
RUNS_IN = "a Linux container of Daodan, the toolchains on PATH"

class Counted:
    """An engine with what it was sent and what it answered counted."""

    def __init__(self, engine):
        self.engine, self.NAME, self.lock = engine, engine.NAME, threading.Lock()
        self.DECODES = bool(getattr(engine, "DECODES", False))
        self.calls = self.instruction = self.context = self.received = 0
        self.resent = 0  # of `context`, a unit's text sent again by its second call (v6: what stands before `READ:`)
        self.kept: list[dict] = []  # each call's unit, the files it was shown and its answer, to tell why a need is missed


    def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
        outcome = self.engine.run(task, say, cancelled)
        with self.lock:
            self.calls += 1
            self.instruction += len(task.get("system") or "")  # with the schema: an engine that decodes reads less
            self.context += len(task["prompt"])
            self.received += len(outcome.get("text") or "")
            prompt = task["prompt"]
            again, mark, _ = prompt.partition("\nREAD:\n")
            self.resent += len(again) if mark else 0
            self.kept.append({"unit": prompt.partition("\n")[0], "pick": "FILES:" in prompt,
                              "read": [line[4:-4] for line in prompt.splitlines() if line.startswith("=== ")
                                       and line.endswith(" ===")],
                              "last": prompt.endswith("\nLAST"), "answer": outcome.get("text")})
        return outcome


def engine_of(model: str, *, engine: str = "remote", endpoint: str = llm_gateway.BENCH_PROFILE) -> Counted:
    from daodan.core import delegated_tasks
    if engine == "remote" and endpoint:
        env = llm_gateway.mukade_env()
        return Counted(delegated_tasks.engine_of(llm_gateway.box_setting(endpoint, model=model), env))
    setting = {"engine": engine, **({"model": model} if model else {})}
    return Counted(delegated_tasks.engine_of(setting, os.environ))


def model_label(model: str, *, engine: str = "remote", endpoint: str = llm_gateway.BENCH_PROFILE) -> str:
    if model:
        return model
    if engine == "remote" and endpoint:
        return str(llm_gateway.profile_config(endpoint)["model"])
    return engine


def toolchains(graph: dict) -> dict:
    """The tools each unit of the graph declares (`commands.unit`): `tool` or `tool@version`."""
    from daodan.core.delegated_tasks import commands as box
    units, found = box._units(graph), {}
    for module in graph.get("modules") or ():
        found.setdefault(units.get(module["id"], module["name"]), set()).update(
            one["tool"] + (f"@{one['version']}" if one.get("version") else "") for one in module.get("toolchains") or ())
    return {unit: sorted(tools) for unit, tools in found.items()}


def line_of(declared_in: str) -> int | None:
    line = declared_in.rpartition(":")[2]  # `path:line` or `path`: a text with no grammar
    return int(line) if line.isdecimal() and ":" in declared_in else None


def scored(case: str, output: dict | None, tools: dict) -> dict:
    labels = [one for one in json.loads((cases.EXAMPLES / case / "commands.json").read_text(encoding="utf-8"))["commands"]
              if one.get("declared_in")]
    answered = [one for one in (output or {}).get("commands", ()) if one["source"] != "proposal"]
    proposed = [one for one in (output or {}).get("commands", ()) if one["source"] == "proposal"]
    said = {squeezed(" ".join(one["argv"])) for one in answered}
    strict = {(one["root"].strip("./") or ".", squeezed(" ".join(one["argv"]))) for one in answered}
    wanted = {squeezed(" ".join(one["argv"])) for one in labels}
    cited = {(place(one["declared_in"]), line_of(one["declared_in"]) or 0) for one in answered if one["declared_in"]}
    known = lambda one: {tool.partition("@")[0] for tool in tools.get(one["unit"], ())}  # noqa: E731
    return {"labels": len(labels), "found": sum(squeezed(" ".join(one["argv"])) in said for one in labels),
            "strict": sum(((one.get("root") or ".").strip("./") or ".", squeezed(" ".join(one["argv"]))) in strict
                          for one in labels),
            "placed": sum(any(file == place(one["declared_in"]) and abs(line - (line_of(one["declared_in"]) or line)) <= NEAR
                              for file, line in cited) for one in labels),
            "answered": len(answered), "right": sum(words in wanted for words in said), "proposed": len(proposed),
            "proposed_tool": sum(bool(one["argv"]) and one["argv"][0] in known(one) for one in proposed)}


def kept_at(case: str, work: Path, model: str, variant: str) -> Path:
    safe = model.replace("/", "--")
    return work / case / f"answer-box-{variant}-{safe}.json"


def run(case: str, work: Path, model: str, variant: str, *, engine_name: str = "remote",
        endpoint: str = llm_gateway.BENCH_PROFILE) -> dict:
    from daodan.core import delegated_tasks
    from daodan.core.delegated_tasks import commands as box
    manifest = cases.analysed(case, work)
    label = model_label(model, engine=engine_name, endpoint=endpoint)
    graph, engine, began = box._graph(manifest), engine_of(model, engine=engine_name, endpoint=endpoint), time.time()
    tools = toolchains(graph)
    with box._read(manifest, graph) as (project, found, _marks, why):
        given = box.given(manifest, graph=graph, evidence=(found, why))
        if "toolchains" in variant:
            given["modules"] = [{**module, "toolchains": tools.get(box.unit(module, given["modules"]), []), "runs_in": RUNS_IN}
                                for module in given["modules"]]
        record = delegated_tasks.run(box.TASK, given, engine, project)
    kinds: dict = {}
    for gap in record["gaps"]:
        kinds[gap["kind"]] = kinds.get(gap["kind"], 0) + 1
    row = {"case": case, "variant": variant, "model": label, "state": record["state"], "calls": engine.calls,
           "instruction": engine.instruction, "context": engine.context, "received": engine.received,
           "seconds": round(time.time() - began), "gaps": kinds}
    kept_at(case, work, label, variant).write_text(json.dumps({"row": row, "tools": tools, "output": record["output"],
                                                               "gaps": record["gaps"]}, indent=1), encoding="utf-8")
    return {**row, **scored(case, record["output"], tools)}


def rescored(case: str, work: Path, model: str, variant: str, *, engine_name: str = "remote",
             endpoint: str = llm_gateway.BENCH_PROFILE) -> dict:
    label = model_label(model, engine=engine_name, endpoint=endpoint)
    kept = json.loads(kept_at(case, work, label, variant).read_text(encoding="utf-8"))
    return {**kept["row"], **scored(case, kept["output"], kept["tools"])}


def needed_run(case: str, work: Path, model: str, mode: str, *, engine_name: str = "remote",
               endpoint: str = llm_gateway.BENCH_PROFILE) -> dict:
    """Keep the original box baseline, or ask the module box on all (B, and G: the box at v6) or the selected units
    (C)."""
    from daodan.core import delegated_tasks
    from daodan.core.delegated_tasks import commands, module_commands, runnable

    manifest = cases.manifest(case, work)
    if not manifest.is_file():
        raise ValueError(f"{case}: prepare the static snapshot before running the boxes")
    graph, premap = commands._graph(manifest), commands._premap(manifest)
    if not graph or not premap:
        raise ValueError(f"{case}: missing module graph or pre-map")
    label = model_label(model, engine=engine_name, endpoint=endpoint)
    engine, selection_record = engine_of(model, engine=engine_name, endpoint=endpoint), None
    modules = runnable.given(manifest, graph=graph, premap_record=premap)
    if mode == "C":
        selection_record = delegated_tasks.run(runnable.TASK, modules, engine)
    selection_calls = engine.calls
    selection_sent = engine.instruction + engine.context
    selection_received = engine.received
    passed = runnable.units(modules, selection_record)
    # of the characters sent, the root's README files and the CI sent again with each unit after the first, and a
    # unit's text sent again by its second call
    repeated = 0
    if mode == "base":
        with commands._read(manifest, graph) as (project, found, _marks, why):
            given = commands.given(manifest, graph=graph, premap_record=premap, evidence=(found, why))
            record = delegated_tasks.run(commands.TASK, given, engine, project)
    else:
        with module_commands.prepared(manifest, graph=graph, premap_record=premap, units=passed) as (given, project):
            record = delegated_tasks.run(module_commands.TASK, given, engine, project)
            repeated = module_commands.repeated(given) + engine.resent
    cost = {"calls": engine.calls, "sent": engine.instruction + engine.context, "repeated": repeated,
            "received": engine.received,
            "selection_calls": selection_calls, "selection_sent": selection_sent, "selection_received": selection_received}
    kept = {"mode": mode, "model": label, "commands": record, "runnable": selection_record, "units": passed, "cost": cost,
            "calls": engine.kept}
    target = work / f"needed-{mode}-{label.replace('/', '--')}"
    target.mkdir(parents=True, exist_ok=True)
    (target / f"{case}.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"case": case, "mode": mode, "model": label, "state": record["state"], **cost}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--engine", default="remote", help="Mukade engine: remote (default) or a local harness (e.g. claude_code)")
    parser.add_argument("--endpoint", default=llm_gateway.BENCH_PROFILE,
                        help="Portable Mukade endpoint profile from .mukade/endpoints.json (used with --engine remote)")
    parser.add_argument("--model", default="", help="Optional model id override (defaults to the endpoint profile's model)")
    parser.add_argument("--variant", choices=("base", "toolchains"), default="base")
    parser.add_argument("--needed-run", choices=("base", "B", "C", "G"),
                        help="write the records for the section 5 benchmark into the work directory")
    parser.add_argument("--read", type=int, help="the characters of a unit's files the model may read, in place of the box's")
    parser.add_argument("--jobs", type=int, default=3, help="the cases asked side by side")
    parser.add_argument("--rescore", action="store_true", help="score the kept answers again, asking nothing")
    parser.add_argument("--out", type=Path)
    said = parser.parse_args()
    if said.needed_run and (said.rescore or said.variant != "base" or said.read):
        parser.error("--needed-run uses the fixed box configuration; read saved answers with score.py")
    work = said.work.resolve()
    if said.needed_run:
        scratch = work / ".box-engine"
        scratch.mkdir(exist_ok=True)
        tempfile.tempdir = str(scratch)
    from daodan.core.delegated_tasks import commands as box
    if said.read:
        box.READ, said.variant = said.read, f"{said.variant}-{said.read}"  # kept apart from the box's own
    chosen_model = said.model or ("" if said.engine == "remote" else "sonnet")
    chosen_label = model_label(chosen_model, engine=said.engine, endpoint=said.endpoint)

    def one(name: str) -> dict:
        try:
            row = (needed_run(name, work, chosen_model, said.needed_run, engine_name=said.engine, endpoint=said.endpoint)
                   if said.needed_run else
                   (rescored if said.rescore else run)(name, work, chosen_model, said.variant,
                                                       engine_name=said.engine, endpoint=said.endpoint))
        except Exception as error:  # noqa: BLE001 - one case that fails stops no other, and is said
            row = {"case": name, "variant": said.variant, "model": chosen_label, "failed": f"{type(error).__name__}: {error}"}
        print(json.dumps(row), flush=True)
        return row
    with concurrent.futures.ThreadPoolExecutor(1 if said.rescore else said.jobs) as pool:
        rows = list(pool.map(one, said.names or cases.CASES))
    if said.out:
        said.out.parent.mkdir(parents=True, exist_ok=True)
        said.out.write_text(json.dumps({"piece": box.PIECE, "read": box.READ, "box": box.VERSION, "rows": rows}, indent=1) + "\n",
                            encoding="utf-8")
