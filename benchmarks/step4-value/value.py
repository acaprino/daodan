"""What is lost when the four model calls of step 4 are switched off (README, «Method» and «Decision rule»).

    python benchmarks/step4-value/value.py sample
    python benchmarks/step4-value/value.py capture <folder outside the repository> [--jobs N] [case ...]
    python benchmarks/step4-value/value.py ask <that folder> benchmarks/step4-value/results/<date>.jsonl
    python benchmarks/step4-value/value.py score benchmarks/step4-value/results/<date>.jsonl
    python benchmarks/step4-value/value.py ceiling
    python benchmarks/step4-value/value.py scopes
    python benchmarks/step4-value/value.py crossing [folder of a record with an index]
    python benchmarks/step4-value/value.py collect <folder of the downloaded logs> <folder outside the repository>
    pytest --noconftest benchmarks/step4-value/value.py

`capture` fetches a project at its pin and runs steps 1 to 4 on it with no model and no container, so nothing of the project
runs. It writes `cases/<case>.json` (ids, folders and counts, no text of the project) and keeps the inputs of the two asked
tasks in the folder. `test_container_capture` does the same in Daodan's container, on GitHub Actions, and `collect` reads
its logs; `--container` scores them. `ask` sends those inputs with the code of step 4, one call at a time. `score` and `ceiling` read files.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
from unittest import mock

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
EXAMPLES, CASES = REPO / "examples", HERE / "cases"
sys.path[:0] = [str(REPO), str(REPO / "tests"), str(REPO / "tests" / "references"), str(REPO / "benchmarks" / "run-review")]

PROFILE, REPEATS, SIZE = "janura-bench", 3, 40
SMOKE, SHARDS = "DAODAN_STEP4_VALUE_SMOKE", 10
# The instruction of `runnable` was tuned on these (`benchmarks/box-context`), the rest were read in `run-review`.
SEEN = frozenset("""actual biff czkawka fiber-go-template healthchecks javapoet linkding mealie otel-demo python-semver
    simplenote-electron tududi zls alacritty robot-shop convertx paperless-ngx normcap""".split())


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def corpus() -> list[str]:
    return sorted(one.parent.name for one in EXAMPLES.glob("*/graph.json"))


def sample() -> list[str]:
    order = lambda case: hashlib.sha256(f"step4-value:{case}".encode()).hexdigest()  # noqa: E731
    return sorted((case for case in corpus() if case not in SEEN), key=order)[:SIZE]


# --- capture ---------------------------------------------------------------------------------------------------------

def _questions(record: dict, facts: dict, graph: dict, names: dict) -> dict:
    """The candidates of the stack review by module: what the calls carry, and what they would carry with no budget."""
    from daodan.core.delegated_tasks import stack_review

    def asked(built: dict) -> dict:
        return {names.get(call["module"], call["module"]): sorted([q["candidate"], q["issue"]] for q in call["questions"])
                for call in built["calls"]}
    sent = asked(stack_review.build(record, facts, graph, stack_review.ON))
    with mock.patch.object(stack_review, "CALLS", 10**9), mock.patch.object(stack_review, "CHARS", 10**9):
        return {"sent": sent, "open": asked(stack_review.build(record, facts, graph, stack_review.ON))}


def facts_of(manifest: Path, commit: str) -> dict:
    """The record of a case: ids, folders and counts of steps 1 to 4, no text of the project."""
    from daodan.core import modules, technologies
    from daodan.core.delegated_tasks import commands, hosts, runnable
    from daodan.core.dynamic import app
    facts, record = commands._premap(manifest), technologies.recorded(manifest)
    graph = modules.load_graph(modules.graph_name(manifest))
    units, given = commands._units(graph), runnable.given(manifest)
    stack = {one["id"]: one for one in record["units"]}
    shown = app.surfaces(record["units"], shown=True)
    for start in facts.get("starts") or ():
        if start.get("surface"):
            root = app.posixpath.normpath(str(start.get("root") or "."))
            shown[root] = sorted({*shown.get(root, ()), start["surface"]})
    rows = [{"unit": row["unit"], "root": app.posixpath.normpath(row["root"]),
             "tool": commands._tool(next(m for m in graph["modules"] if m["id"] == row["id"])),
             "technologies": sorted(stack.get(row["id"], {}).get("technologies") or ()),
             "libraries": len(stack.get(row["id"], {}).get("libraries") or ()),
             "described": bool(row["says"]), "signal": bool(row["starts"] or row["entries"])}
            for row in given["modules"]]
    sites = hosts.given(manifest, record=record)["sites"]
    return {
        "commit": commit, "modules": rows, "surfaces": {k: v for k, v in sorted(shown.items()) if v},
        "stack": _questions(record, facts, graph, units),
        "technologies": sorted(one["id"] for one in record["technologies"]),
        "mentioned": sorted(one["id"] for one in record["mentioned"]),
        "sites": {basis: dict(sorted(Counter(s["tech"] for s in sites if s["basis"] == basis).items()))
                  for basis in ("literal", "domain", "variable")}}


def inputs_of(manifest: Path) -> dict:
    """What the two asked tasks send for this snapshot. It quotes the project: it stays out of the repository."""
    from daodan.core import llm_orchestrator, ui_context
    from daodan.core.delegated_tasks import runnable
    from daodan.ui import packet as ui_packet
    prompt = ui_packet.masked_prompt(ui_context.build_packet(manifest), llm_orchestrator.mask_prompt)
    return {"prompt": prompt, "given": runnable.given(manifest)}


def capture_one(case: str, work: Path) -> str:
    from daodan.core import pipeline, snapshot
    from daodan.core.delegated_tasks import hosts, runnable
    from real_build_tools import checkout_source

    for name in list(os.environ):  # no step may ask a model, and no tool of a step has a key to read
        if name.startswith("DAODAN_") or name.endswith(("_KEY", "_TOKEN", "_SECRET", "_KEY_ID")):
            del os.environ[name]
    source, started = read(EXAMPLES / case / "source.json"), time.perf_counter()
    folder = Path(tempfile.mkdtemp(prefix=f"{case}-", dir=work))
    os.environ["DAODAN_WORK_DIR"] = str(folder / "settings")  # no saved profile of this machine
    try:
        project, manifest = folder / case, folder / "snapshot" / "manifest.sqlite"
        checkout_source(project, source)
        snapshot.read_project(project, manifest)
        pipeline.run(manifest, stop="find_modules", fast_scan=True)
        for name in ("ui.json", runnable.FILE, "stack-review-box.json", hosts.FILE):
            if (path := manifest.with_name(name)).is_file() and read(path).get("state") != "stub":
                raise RuntimeError(f"{name} is not a stub: a model may have answered")
        record = facts_of(manifest, source["commit"])
        write(CASES / f"{case}.json", record)
        if case in sample():
            write(work / "inputs" / f"{case}.json", inputs_of(manifest))
        return f"{case} {round(time.perf_counter() - started)}s {len(record['modules'])} modules"
    except Exception as error:  # noqa: BLE001 - a case that fails is told and left out, the others go on
        return f"{case} FAILED {type(error).__name__}: {str(error)[:200]}"
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def capture(work: Path, cases: list[str], jobs: int) -> None:
    if work.is_relative_to(REPO):
        raise SystemExit("the inputs quote the projects: write them outside the repository")
    work.mkdir(parents=True, exist_ok=True)
    first = sample()
    wanted = cases or [*first, *(one for one in corpus() if one not in first)]
    with ProcessPoolExecutor(jobs, max_tasks_per_child=1) as pool:
        for line in pool.map(capture_one, [c for c in wanted if cases or not (CASES / f"{c}.json").is_file()],
                             [work] * len(wanted)):
            print(line, flush=True)


def masked(value):
    """`value` with the secrets Daodan's rules find masked in each text: the artifacts of a run are public."""
    from daodan.core import secret_mask
    if isinstance(value, str):
        return secret_mask.mask_prompt(value)
    if isinstance(value, dict):
        return {key: masked(one) for key, one in value.items()}
    return [masked(one) for one in value] if isinstance(value, list) else value


def collect(downloaded: Path, work: Path) -> None:
    """The cases of the runs in the container: their records in `container/`, their inputs in the folder `ask` reads."""
    for path in sorted(downloaded.rglob("*.log")):
        if path.stem not in sample():
            continue
        held = read(path)
        write(CASES / path.name.replace(".log", ".json"), held["record"])
        write(work / "inputs" / f"{path.stem}.json", held["inputs"])
        print(path.stem, len(held["record"]["modules"]), "modules", flush=True)


# --- ask -------------------------------------------------------------------------------------------------------------

def ask(work: Path, out: Path, repeats: list[int]) -> None:
    """The answers not in `out` yet. A failed one is written and asked once more by a new run; when a minimal request
    fails too the model is down, and the run stops with nothing written."""
    from daodan.core import delegated_tasks
    from daodan.core.delegated_tasks import runnable
    import llm_gateway
    import ui_type

    out.parent.mkdir(parents=True, exist_ok=True)
    before = defaultdict(list)
    for one in ui_type.rows(out):
        before[one["case"], one["task"], one["repeat"]].append(one["readable"])
    with tempfile.TemporaryDirectory() as folder:
        engine = llm_gateway.remote_engine(PROFILE, seconds=300, data_dir=Path(folder))
        ui_type.up(engine)
        for repeat in repeats:
            for case in sample():
                if not (work / "inputs" / f"{case}.json").is_file():
                    continue
                held = read(work / "inputs" / f"{case}.json")
                for task in ("ui", "runnable"):
                    seen = before[case, task, repeat]
                    if any(seen) or len(seen) > 1:
                        continue
                    started = time.perf_counter()
                    if task == "ui":
                        said = ui_type.answer(held["prompt"], engine)
                        good, cause = ui_type.readable(said), said["cause"]
                        answer = [{key: one.get(key) for key in ("root", "surface", "kind")} | {
                            "command": bool(one.get("command"))} for one in said["targets"]]
                    else:
                        record = delegated_tasks.run(runnable.TASK, held["given"], engine)
                        good = record["state"] == "ran" and not any(
                            gap["kind"] == "box_engine_failed" for gap in record["gaps"])
                        cause = None if good else "; ".join(gap["detail"] for gap in record["gaps"])[:300]
                        answer = [{key: one.get(key) for key in ("unit", "category", "kind", "surfaces", "runnable")} | {
                            "description": bool(one.get("description"))}
                            for one in (record["output"] or {}).get("modules") or ()]
                    if not good:
                        ui_type.up(engine)
                    row = {"case": case, "task": task, "repeat": repeat, "readable": good, "cause": cause,
                           "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                           "seconds": round(time.perf_counter() - started, 1), "answer": answer}
                    with out.open("a", encoding="utf-8") as stream:
                        stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
                    print(case, task, repeat, good, row["seconds"], len(answer), flush=True)


# --- the references --------------------------------------------------------------------------------------------------

def paired(case: str, rows: list[dict]) -> list[tuple[dict, dict]]:
    """Each reference module with Daodan's: the same unit, else the only one of its folder and ecosystem, else the only one
    of its folder on both sides. A module with no pair is no fact here: step 4's readers own it, not a model."""
    from daodan.core.module_taxonomy import norm_root, same_ecosystem, unit_key
    truth = read(EXAMPLES / case / "graph.json")["modules"]
    unit = {row["unit"].replace(" @", "@"): row for row in rows}
    found = []
    for one in truth:
        root = norm_root(one.get("root"))
        there = [row for row in rows if row["root"] == root]
        same = [row for row in there if same_ecosystem(row["tool"], one.get("tool"))]
        match = unit.get(unit_key(one["name"], one.get("root"), one.get("tool"), all_units=truth).replace(" @", "@"))
        if match is None and len(same) == 1:
            match = same[0]
        if match is None and len(there) == 1 and sum(norm_root(o.get("root")) == root for o in truth) == 1:
            match = there[0]
        if match is not None:
            found.append((one, match))
    used = Counter(row["unit"] for _, row in found)
    return [(one, row) for one, row in found if used[row["unit"]] == 1]


def merged(case: str, rows: list[dict]) -> set[str]:
    """The units that hold the folder of another reference module with no row of its own: Daodan did not split them, so
    their row describes more than the module it is paired with."""
    from daodan.core.module_taxonomy import norm_root
    roots = {row["root"] for row in rows}
    missing = [root for one in read(EXAMPLES / case / "graph.json")["modules"]
               if (root := norm_root(one.get("root"))) not in roots]
    return {row["unit"] for row in rows for root in missing
            if row["root"] == "." or root.startswith(row["root"] + "/")}


def interfaces(case: str) -> tuple[set, set]:
    """The folder and surface of each interface of the reference, and the folders where it has modules and no interface."""
    from daodan.core.module_taxonomy import norm_root
    truth, faces, plain = read(EXAMPLES / case / "graph.json")["modules"], set(), set()
    for one in truth:
        root = norm_root(one.get("root"))
        faces |= {(root, surface) for surface in one.get("surfaces") or ()}
        plain.add(root)
    return faces, plain - {root for root, _ in faces}


def compared(right_off: set, right_on: set) -> dict:
    return {"off": len(right_off), "on": len(right_on), "recovered": len(right_on - right_off),
            "lost": len(right_off - right_on)}


def score_ui(case: str, held: dict, targets: list[dict], classified: list[dict] | None) -> dict:
    from daodan.core.module_taxonomy import norm_root
    truth, plain = interfaces(case)
    off = {(root, s) for root, found in held["surfaces"].items() for s in found}
    named = defaultdict(set)
    for one in targets:
        named[norm_root(one["root"])].add((one["surface"], one["kind"]))
    # As `app.surfaces`: a folder the model names has the model's surfaces, any other keeps the tools'.
    on = {pair for pair in off if pair[0] not in named} | {(root, s) for root, found in named.items() for s, _ in found}
    apps = {(root, s) for root, found in named.items() for s, kind in found if kind == "app"}
    roots = {row["unit"]: row["root"] for row in held["modules"]}
    other = {(roots[one["unit"]], s) for one in classified or () if one["unit"] in roots for s in one["surfaces"] or ()}
    return {**compared(truth & off, truth & on), "truth": len(truth), "false_off": len({p for p in off if p[0] in plain}),
            "false_on": len({p for p in apps if p[0] in plain}), "said": len(apps),
            "judged": sum(p[0] in plain | {r for r, _ in truth} for p in apps), "judged_right": len(apps & truth),
            "also_runnable": len(((truth & on) - off) & other), "runnable_right": len(truth & other),
            "project_truth": len({s for _, s in truth}), "project_off": len({s for _, s in truth} & {s for _, s in off}),
            "project_on": len({s for _, s in truth} & {s for _, s in on}), "commands": sum(t["command"] for t in targets)}


def score_runnable(case: str, held: dict, answer: list[dict]) -> dict:
    """The selection is `runnable.units`: a «does not run» its own classification contradicts leaves the module in."""
    from daodan.core.module_taxonomy import validate_module_classification
    said, many = {one["unit"]: one for one in answer}, merged(case, held["modules"])
    out = Counter()
    for truth, row in paired(case, held["modules"]):
        one = said.get(row["unit"])
        out["modules"] += 1
        out["answered"] += one is not None
        out["kind"] += one is not None and one["kind"] == truth["kind"]
        out["whole"] += row["unit"] not in many
        out["kind_whole"] += row["unit"] not in many and one is not None and one["kind"] == truth["kind"]
        out["described_by_tools"] += row["described"]
        which = "starts" if truth["runnable"] else "still"
        out[which] += 1
        out[f"{which}_kept"] += (one is None or one["runnable"] is not False
                                 or bool(validate_module_classification(one)))
        out[f"{which}_signal"] += row["signal"]
    return dict(out)


def score(found: list[dict]) -> dict:
    last = {(one["case"], one["task"], one["repeat"]): one for one in found}
    out = {"readable": {}, "ui": {}, "runnable": {}, "seconds": {}}
    for task in ("ui", "runnable"):
        mine = [one for one in last.values() if one["task"] == task]
        out["readable"][task] = [sum(one["readable"] for one in mine), len(mine)]
        out["seconds"][task] = round(sum(one["seconds"] for one in mine))
        for repeat in range(1, REPEATS + 1):
            total, projects = Counter(), Counter()
            for case in sample():
                one, path = last.get((case, task, repeat)), CASES / f"{case}.json"
                if not one or not one["readable"] or not path.is_file():
                    continue
                held = read(path)
                if task == "ui":
                    other = last.get((case, "runnable", repeat))
                    row = score_ui(case, held, one["answer"], other["answer"] if other and other["readable"] else None)
                    projects["with_interface"] += bool(row["truth"])
                    projects["recovers"] += bool(row["recovered"])
                    projects["loses"] += bool(row["lost"])
                else:
                    row = score_runnable(case, held, one["answer"])
                    projects["paired"] += bool(row)
                    projects["loses_a_start"] += row.get("starts", 0) > row.get("starts_kept", 0)
                    projects["removes"] += row.get("still", 0) > row.get("still_kept", 0)
                total.update(row)
                projects["scored"] += 1
            out[task][repeat] = {**dict(sorted(total.items())), "projects": dict(sorted(projects.items()))}
    return out


# --- the ceiling of the two tasks a perfect model could not help ------------------------------------------------------

def ceiling() -> dict:
    """What a perfect answer to the questions sent could add: the reference technologies the tools leave out of a module, and
    the external services of a project they do not record."""
    from daodan.core import service_registry
    from real_references import TECH_ALIASES
    known = {entry["id"] for entry in service_registry.load()["entries"]}
    ident = lambda name: TECH_ALIASES.get(name, name)  # noqa: E731
    stack, hosts, cases = Counter(), Counter(), 0
    projects = defaultdict(set)
    for path in sorted(CASES.glob("*.json")):
        case, held, cases = path.stem, read(path), cases + 1
        for truth, row in paired(case, held["modules"]):
            wanted = {ident(one) for one in truth["technologies"]} & known
            left = wanted - set(row["technologies"])
            sent = {c for c, issue in held["stack"]["sent"].get(row["unit"], ()) if issue == "omission"}
            unbounded = {c for c, issue in held["stack"]["open"].get(row["unit"], ()) if issue == "omission"}
            stack.update(facts=len(wanted), missing=len(left), sent=len(left & sent), open=len(left & unbounded),
                         elsewhere=len(left & set(held["technologies"])),
                         mentioned=len(left & set(held["mentioned"])),
                         asked=len(held["stack"]["sent"].get(row["unit"], ())))
            for name, some in (("missing", left), ("sent", left & sent)):
                if some:
                    projects[f"stack_{name}"].add(case)
        outside = {ident(one["registry"]) for one in read(EXAMPLES / case / "graph.json")["externals"]
                   if one.get("registry")} & known
        left = outside - set(held["technologies"]) - set(held["mentioned"])
        hints = set(held["sites"]["domain"]) | set(held["sites"]["variable"])
        hosts.update(externals=len(outside), missing=len(left), hinted=len(left & hints),
                     **{f"sites_{basis}": sum(found.values()) for basis, found in held["sites"].items()})
        for name, some in (("missing", left), ("hinted", left & hints), ("site", hints | set(held["sites"]["literal"]))):
            if some:
                projects[f"hosts_{name}"].add(case)
    return {"cases": cases, "stack": dict(stack), "hosts": dict(hosts),
            "projects": {name: len(found) for name, found in sorted(projects.items())},
            "projects_sent": sorted(projects["stack_sent"]), "projects_hinted": sorted(projects["hosts_hinted"])}


def _review():
    """The scorer, the frozen inputs and the labels of `stack-review`."""
    import importlib.util
    folder = REPO / "benchmarks" / "stack-review"
    sys.path.insert(0, str(folder))
    spec = importlib.util.spec_from_file_location("stack_review_score", folder / "score.py")
    review = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(review)
    from corpus import frozen
    return review, frozen, {one["case"]: one for one in read(folder / "cases.json")["cases"]}, folder


def crossing(record: Path | None = None) -> dict:
    """Base A of `stack-review` plus the declared packages the index sees used in the module, with no model. A record
    folder writes what the index says of NormCap in `crossing.json` first (packages and files, no text)."""
    from daodan.core import ecosystems
    if record:
        engine = read(record / "engine-report.json")["assembly"]
        used = defaultdict(set)
        for one in read(record / "security.json")["components"]:
            if one["category"] == "package":
                key = f"{ecosystems.canonical(one['ecosystem'])}:{ecosystems.key(one['ecosystem'], one['name'])}"
                used[key] |= {e["path"] for e in one["evidence"] if e["kind"] == "referenced"}
        write(HERE / "crossing.json", {"normcap": {"index": engine["state"], "gaps": [g["kind"] for g in engine["gaps"]],
                                                   "packages": {k: sorted(v) for k, v in used.items() if v}}})
    review, frozen, labels, _ = _review()
    seen, out = read(HERE / "crossing.json"), {}
    for name in labels:
        case, wanted = frozen(name), labels[name]["labels"]
        base = review.baseline(case, wanted)
        errors = [row for row in base["rows"] if row["error"]]
        own = [row for row in errors if review._component(wanted[row["label"]], review._aliases(case))]
        out[name] = {"errors": len(errors), "with_no_registry_id": len(own), "index": "missing"}
        if name not in seen:
            continue
        said = []
        for module, one in case["modules"].items():
            for ident, ecosystem, package in one["libraries"]:
                key = f"{ecosystems.canonical(ecosystem)}:{ecosystems.key(ecosystem, package)}"
                if any(root == "." or path.startswith(f"{root}/") for path in seen[name]["packages"].get(key, ())
                       for root in one["paths"]):
                    said.append({"module": module, "candidate": ident or f"{ecosystem}:{package}",
                                 "decision": "suggest", "scope": "unknown"})
        got = review.run_score(case, wanted, base, {"output": {"proposals": said}})
        out[name] |= {"index": seen[name]["index"], "used_packages": len(said), "corrected": got["corrected"],
                      "corrected_no_registry_id": got["components_corrected"], "false_on_controls": got["false_addition"]}
    return out


def scopes() -> dict:
    """The scope `stack_review` gave in its 18 runs against the labels, beside always giving the commonest one."""
    review, corpus_frozen, labels, folder = _review()
    held = {name: corpus_frozen(name) for name in labels}
    out = {}
    for arm in ("B", "C"):
        expected, right = Counter(), 0
        for run in review.read_runs(sorted((folder / "results").glob("*.log"))):
            if run["arm"] != arm:
                continue
            case, wanted = held[run["case"]], labels[run["case"]]["labels"]
            rows, names = defaultdict(list), review._aliases(case)
            for row in review.baseline(case, wanted)["rows"]:
                rows[row["module"]].append(row)
            for one in (run.get("output") or {}).get("proposals") or ():
                row = review._row(rows[one["module"]], wanted, case["modules"][one["module"]], one["candidate"], names)
                scope = wanted[row["label"]].get("scope") if row else None
                if scope and one["scope"] != "unknown":
                    expected[scope] += 1
                    right += one["scope"] == scope
        out[arm] = {"scoped": sum(expected.values()), "right": right, "expected": dict(expected)}
    return out


def main(argv: list[str]) -> int:
    global CASES
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("sample", "capture", "ask", "score", "ceiling", "scopes", "crossing",
                                            "collect"))
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--repeat", type=int, action="append", help="ask only this repetition, in a file of its own")
    parser.add_argument("--container", action="store_true", help="the records of the runs in the container")
    args = parser.parse_args(argv)
    if args.container or args.command == "collect":
        CASES = HERE / "container"
    if args.command == "sample":
        print("\n".join(sample()))
    elif args.command == "capture":
        capture(Path(args.paths[0]).resolve(), args.paths[1:], args.jobs)
    elif args.command == "collect":
        collect(Path(args.paths[0]), Path(args.paths[1]))
    elif args.command == "ask":
        ask(Path(args.paths[0]), Path(args.paths[1]), args.repeat or list(range(1, REPEATS + 1)))
    elif args.command == "score":
        import ui_type
        print(json.dumps(score(ui_type.rows(Path(args.paths[0]))), indent=1))
    elif args.command == "crossing":
        print(json.dumps(crossing(Path(args.paths[0]) if args.paths else None), indent=1))
    else:
        print(json.dumps(ceiling() if args.command == "ceiling" else scopes(), indent=1))
    return 0


# --- offline checks ---------------------------------------------------------------------------------------------------

def _held(**more) -> dict:
    return {"modules": [{"unit": "shop", "root": "shop", "tool": "npm", "technologies": [], "described": False,
                         "signal": True}], "surfaces": {}, **more}


def test_an_interface_is_recovered_lost_or_invented():
    with mock.patch(f"{__name__}.interfaces", return_value=({("shop", "web")}, {"api"})):
        web = {"root": "shop", "surface": "web", "kind": "app", "command": False}
        got = score_ui("x", _held(), [web], None)
        assert (got["recovered"], got["lost"], got["false_on"]) == (1, 0, 0)
        got = score_ui("x", _held(surfaces={"shop": ["web"]}), [{**web, "surface": "desktop"}], None)
        assert (got["recovered"], got["lost"]) == (0, 1)
        got = score_ui("x", _held(surfaces={"shop": ["web"]}), [{**web, "root": "api"}], None)
        assert (got["recovered"], got["lost"], got["false_on"]) == (0, 0, 1)  # a folder it does not name keeps the tools'
        classified = [{"unit": "shop", "surfaces": ["web"]}]
        assert score_ui("x", _held(), [web], classified)["also_runnable"] == 1


def test_a_module_without_an_answer_stays_in_the_plan():
    pair = [({"kind": "service", "runnable": True}, _held()["modules"][0])]
    with mock.patch(f"{__name__}.paired", return_value=pair), mock.patch(f"{__name__}.merged", return_value=set()):
        out = {"unit": "shop", "category": "module", "kind": "library", "surfaces": [], "runnable": False}
        assert score_runnable("x", _held(), [])["starts_kept"] == 1
        assert score_runnable("x", _held(), [out])["starts_kept"] == 0
        assert score_runnable("x", _held(), [{**out, "kind": "service"}])["starts_kept"] == 1  # it contradicts itself


def test_a_unit_that_holds_a_module_daodan_did_not_split_is_merged():
    truth = {"modules": [{"root": "."}, {"root": "web"}, {"root": "api"}, {"root": "api/worker"}]}
    with mock.patch(f"{__name__}.read", return_value=truth):
        rows = [{"unit": name, "root": name} for name in (".", "web", "api")]
        assert merged("x", rows) == {".", "api"}
        assert merged("x", [*rows, {"unit": "worker", "root": "api/worker"}]) == set()


def test_the_sample_is_fixed_and_unseen():
    assert len(sample()) == len(set(sample())) == SIZE and not SEEN & set(sample())


# The capture in Daodan's container (`windows-containers.yml` sets the variable): `-k "container and v1"` is one shard.

@pytest.mark.skipif(not os.environ.get(SMOKE), reason=f"set {SMOKE}=1: it runs the build tools of each case in Kiri")
@pytest.mark.timeout(8400)  # the workflow's own ends pytest on Windows, and the later cases of the shard with it
@pytest.mark.parametrize("case", [pytest.param(case, id=f"v{index % SHARDS + 1:02d}-{case}") for index, case in enumerate(sample())])  # `v01` to `v10`
def test_container_capture(tmp_path, monkeypatch, case):
    sys.path.insert(0, str(REPO / "benchmarks" / "step4-baseline"))
    import baseline
    for name, value in (("COUNT", "1"), ("KEY_0", "core.longpaths"), ("VALUE_0", "true")):
        monkeypatch.setenv(f"GIT_CONFIG_{name}", value)  # some of these projects have paths longer than Windows takes
    work = tmp_path / "work"
    try:
        with baseline.no_model():
            run, _ = baseline.run_steps(case, "container", work)
            manifest = run / "snapshot" / "manifest.sqlite"
            held = {"record": facts_of(manifest, read(EXAMPLES / case / "source.json")["commit"]),
                    "inputs": inputs_of(manifest)}
            text = json.dumps(masked(held), sort_keys=True, ensure_ascii=False)
        (tmp_path / f"{case}.log").write_text(text, encoding="utf-8", newline="\n")  # the workflow keeps every `.log`
    finally:
        shutil.rmtree(work, ignore_errors=True)


def test_a_secret_leaves_masked():
    token = "ghp_" + hashlib.sha256(b"synthetic map fixture").hexdigest()[:36]
    held = masked({"given": {"modules": [{"says": f"key {token}", "files": 3}]}})
    assert token not in json.dumps(held) and held["given"]["modules"][0]["files"] == 3


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
