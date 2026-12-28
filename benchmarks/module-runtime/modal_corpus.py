"""Verify declared starts and tests at the commits pinned in the catalogue (`examples`, or the folders
`KIRI_CATALOGUE` names), using Kiri in Modal VMs."""
from __future__ import annotations

import contextlib
import json
import os
import posixpath
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from observer_suites import flag_choice as _flag_choice, uncovered_tests as _uncovered_tests

REPO = Path(__file__).resolve().parents[2]
DRIVER = "/repo/benchmarks/module-runtime/modal_corpus.py"
MARKER = "DAODAN_CATALOG_VM"
LIMIT = 3600


def automatic_approvals() -> bool:
    return os.environ.get("KIRI_AUTO_APPROVE", "1") == "1"


def verify() -> bool:
    """Whether a start runs only after its module's required tests pass (`KIRI_VERIFY`, `app.plan`'s `verify`); off,
    the start alone is measured (the Python GUI benchmark: a window, not the project's tests)."""
    return os.environ.get("KIRI_VERIFY", "1") == "1"


def explore() -> bool:
    """Whether a started app is also explored (`KIRI_EXPLORE`, `app.plan`'s `explore`): a page's controls pressed in
    the browser, a desktop window's through the accessibility bus. Off by default: the corpus measures the start."""
    return os.environ.get("KIRI_EXPLORE", "0") == "1"


def memory_gb() -> int | None:
    """The memory of each project's containers in this run (`KIRI_MEMORY_GB`), None for Daodan's own limit."""
    return int(os.environ["KIRI_MEMORY_GB"]) if os.environ.get("KIRI_MEMORY_GB") else None


def planner() -> bool:
    """Whether discovery runs the per-module planner (`module_commands` + `runnable`, `KIRI_PLANNER=1`)."""
    return os.environ.get("KIRI_PLANNER") == "1"


def skills() -> str:
    return os.environ.get("KIRI_SKILLS") or ("both" if planner() else "off")


def catalogue(root: Path) -> dict[str, Path]:
    """The folder of each case of the run (`plan.catalogue`, from `KIRI_CATALOGUE`), read on the machine that starts
    the VMs: the VM gets each case's source, never the catalogue."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from plan import catalogue as folders
    return folders(root)


def cases(root: Path, only: str, shard: int, shards: int) -> list[tuple[str, dict]]:
    folders = catalogue(root)
    names = set(only.split(",")) if only else folders.keys()
    if unknown := names - folders.keys():
        raise ValueError(f"unknown cases: {', '.join(sorted(unknown))}")
    if not 0 <= shard < shards:
        raise ValueError("shard must be between zero and shards - 1")
    selected = [name for name in folders if name in names][shard::shards]
    entries = [(name, json.loads((folders[name] / "source.json").read_bytes())) for name in selected]
    if os.environ.get("KIRI_PILOT_REPEAT"):
        # Check the selected cases before paying for VMs. The plans never see the answers.
        import pilot_targets

        for name, source in entries:
            if name in pilot_targets.PROJECTS:
                records = json.loads((folders[name] / "commands.json").read_bytes())
                pilot_targets.resolve(name, source["commit"], records)
    return entries


def _logs(folder: Path) -> dict:
    """Keep enough of a failed phase's run log to identify the failing tool and its reported reason."""
    paths = sorted(path for path in folder.rglob("*.log")
                   if path.name.startswith(("app-", "build-", "verify-", "prepare", "node-restore", "tests", "execute")))
    found = {}  # `execute.log` carries the script's own marks (`DAODAN-CPUS`, `DAODAN-MEMORY`)
    for path in paths[:25]:
        try:
            with path.open("rb") as stream:
                first = stream.read(1800)
                if path.stat().st_size > 1800:
                    stream.seek(max(1800, path.stat().st_size - 2400))
                    first += b"\n...\n" + stream.read(2400)
            found[path.relative_to(folder).as_posix()] = first.decode("utf-8", errors="replace")
        except OSError:
            continue
    return found


def _reviewed_starts(native: dict, answer: dict, references: list[dict]):
    """Use the ordinary app selector. The pinned references stand in for a person's selection only
    when a missing start's folder and complete argv exactly match a command the model identified, or
    when the model gives the folder's preselected start, word for word, the surface the reference states
    and the declared one lacks."""
    from daodan.core import dynamic
    from daodan.core.delegated_tasks import commands

    record = commands.merged(native, answer)
    offered = dynamic.offered(None, record)
    choices = dynamic.preselected(offered)
    held = {choice["root"]: choice for choice in choices}
    expected = {(one["root"] or ".", tuple(one["argv"]), one.get("surface")) for one in references
                if one.get("kind") == "starts" and one.get("argv")}
    approved = []
    for option in offered:
        words = option["root"], tuple(option["argv"] or ())
        if option.get("proposed_by") != commands.PROPOSED_BY:
            continue
        first = held.get(option["root"])
        if first is None:
            take = any(words == one[:2] for one in expected)
        else:
            take = (first not in approved and words[1] == tuple(first["argv"] or ()) and not first.get("surface")
                    and option.get("surface") and (*words, option["surface"]) in expected)
        if take:
            approved.append(option)
            held[option["root"]] = option
    return record, list(held.values()), approved


def _plan_problem(base: dict, model: dict) -> str | None:
    """Distinguish a missing answer, a different snapshot and a checked plan with nothing to apply."""
    output = model.get("output")
    if model.get("state") != "ran" or not isinstance(output, dict) or not isinstance(output.get("modules"), dict):
        return "failed"
    if output.get("base") != base["revision"]:
        return "stale"
    units = output["modules"].values()
    if any(not isinstance(unit, dict) or not isinstance(unit.get("plan"), list) for unit in units):
        return "failed"
    if not any(unit["plan"] for unit in units):
        return "empty"
    return None


def _pilot_goals(base: dict, model: dict | None = None) -> dict:
    """Freeze starts and suites before selection. A replacement cannot erase the original goal."""
    initial = {one["id"]: one for one in base["plan"] if one["type"] in ("start", "test")}
    added = {}
    if model is not None:
        if _plan_problem(base, model) in ("failed", "stale"):
            raise ValueError("the planner did not return a plan for this base revision")
        for module in model["output"]["modules"].values():
            for one in module["plan"]:
                if one["type"] in ("start", "test") and one["id"] not in initial:
                    added.setdefault(one["id"], one)
    return {"revision": base["revision"], "base": list(initial.values()), "added": list(added.values())}


def _planner_review(base: dict, model: dict) -> tuple[dict, dict]:
    """An empty review resumes native verification in the same VM. Keep the failed inference in the report."""
    if problem := _plan_problem(base, model):
        return {}, {"goals": _pilot_goals(base), "planner_fallback": problem}
    return {"model": model, "base": base}, {"goals": _pilot_goals(base, model)}


def _pilot_incomplete(row: dict) -> bool:
    return "goals" not in row or "apps" not in row or row.get("planner_fallback") in ("failed", "stale")


def _flag_plan(answer: dict, base: dict | None) -> dict:
    """Limit automatic replacement to the unit that explicitly set aside that native start.
    Keep the checked answer intact for review, retries and scoring, including every extra goal."""
    from daodan.core.delegated_tasks import module_commands

    output = answer.get("output") or {}
    if not base or not output.get("modules") or output.get("base") != base["revision"]:
        return answer
    starts = {one["root"]: one["id"] for one in base["plan"] if one["type"] == "start"}
    if not starts:
        return answer
    kept = {one["id"] for unit in output["modules"].values() for one in unit["plan"] if one["type"] == "start"}
    modules = {}
    for name, unit in output["modules"].items():
        # _aside adds "said" only when a visible reference resolved to a checked item ID.
        dropped = {row["what"] for row in unit.get("set_aside") or () if row.get("said") and row["why"].strip()}
        dropped -= kept  # a conflicting answer cannot displace an explicitly confirmed start
        plan = [one for one in unit["plan"] if one["type"] != "start" or one["root"] not in starts
                or starts[one["root"]] == one["id"] or starts[one["root"]] in dropped]
        modules[name] = {**unit, "plan": plan}
    return {**answer, "output": {**output, "modules": modules, "revision": module_commands.identity(modules)}}


def _planned_run(native: dict, answer: dict, base: dict | None):
    """Adapt a model plan (`module_commands`) to `record`, selected starts and `by: 'flag'` choices for Kiri (Pilot P
    and F5 of `docs/plans/avvio-guidato-dal-modello.md`)."""
    from daodan.core import dynamic
    from daodan.core.delegated_tasks import commands, module_commands

    record = module_commands.merged(native, _flag_plan(answer, base), base)
    offered = dynamic.offered(None, record)
    held = {choice["root"]: choice for choice in dynamic.preselected(offered)}
    approved, taken = [], set()
    for option in offered:
        if option.get("proposed_by") == commands.PROPOSED_BY and option["root"] not in taken:
            taken.add(option["root"])
            approved.append(option)
            held[option["root"]] = option

    choices = [_flag_choice(record, "starts", start) for start in held.values()]
    choices.extend(_flag_choice(record, "tests", test) for test in record.get("tests") or ())
    return record, list(held.values()), approved, choices



def _reports(result: dict, folder: Path) -> dict:
    """What a correction round is told of each module the run left failed, by its folder: `module_commands.report` on
    the module's entry, the run's gaps and the log its first failed voice wrote under `folder` (the run's output,
    masked as the run keeps it). An entry's place in `apps` is its number in the run (`runner.run_processes`)."""
    from daodan.core.delegated_tasks import module_commands
    from daodan.core.dynamic import runner

    def log(number: int):
        def read(voice: str) -> str | None:
            name = runner.voice_log(voice, number)
            path = next(iter(sorted(folder.rglob(name))), None) if name else None
            return runner.read_text(path) if path else None
        return read

    found = {}
    for number, entry in enumerate(result.get("apps") or ()):
        if said := module_commands.report(entry, result.get("gaps") or (), log(number)):
            found[posixpath.normpath(entry["root"] or ".")] = said
    return found


def _toolkit_rows(manifest) -> dict:
    """What `link_calls` holds of Python at the lines where the stack found an interface toolkit's import (40 rows at
    most), and how many such imports there are: why a launcher's reach found a toolkit or not
    (`script_discovery.launchers`)."""
    from daodan.core import edge_store, stack_recognition
    from daodan.core.snapshot_store import inventory_digest, open_snapshot
    with open_snapshot(manifest) as store:
        signs = stack_recognition.imports(manifest, inventory_digest(store))
        edges = edge_store.read_edge_store(edge_store.default_edge_store(manifest), store)[0] or ()
    lines = {(file, sign["line"]) for file, found in signs.items() for sign in found}
    rows = [{"file": edge["file"], "line": edge["l0"], "kind": edge["kind"], "verdict": edge["verdict"],
             "symbol": edge["symbol"], "from": edge.get("caller") or (edge.get("payload") or {}).get("from")}
            for edge in edges if edge["language"] == "python" and (edge["file"], edge["l0"]) in lines]
    return {"imports": sorted(f"{file}:{line}" for file, line in lines)[:40], "rows": rows[:40]}

def measure(source: dict, mode: str = "native", review: dict | None = None) -> dict:
    """Use Daodan's pre-map, app verification, and test observers in the same project sandbox."""
    from real_build_tools import checkout_source
    import window_handlers
    from daodan.core import commands as kept
    from daodan.core import container_runner, dynamic, egress, node_preparation, pipeline, premap, resolve_edges, snapshot
    from daodan.core import stack_recognition
    from daodan.core.dynamic import app, recipe, runner
    from daodan.core.script_discovery import launchers

    project, output = Path("/work/project"), Path("/work/result")
    output.mkdir(parents=True, exist_ok=True)
    kept.set_memory_gb(str(project), memory_gb())  # as the person sets it before a run (`App.run`)
    started = time.monotonic()
    phase = "checkout"
    network = []
    pilot = {}

    def enter(name: str) -> None:
        """The next phase, after the answers `--dangerously-allow-all-hosts` gave in the one that ends
        (`egress.answered`); Kiri's proxy checks the resolved address again before connecting."""
        nonlocal phase
        seen = {one["host"] for one in network}
        network.extend({"phase": phase, "host": one["host"], "port": one["port"], "tool": one["tool"],
                        "decision": one["answer"], "by": one["by"]}
                       for one in egress.answered(str(project)) if one["host"] not in seen)
        phase = name
        print(f"KIRI_STAGE {name} {round(time.monotonic() - started, 1)}", file=sys.stderr, flush=True)

    try:
        manifest = output / "snapshot" / "manifest.sqlite"
        if mode != "resume":
            checkout_source(project, source)
            phase = "snapshot"
            snapshot.read_project(project, manifest)
            if mode == "handler_audit":
                return {"state": "reviewed", "sites": window_handlers.review_sites(manifest, review["sites"])}
        # The flag's one entry for a caller that is no command line: every public host «allow once» for this analysis.
        with node_preparation.analysis(), egress.analysis(str(project), allow_all_hosts=automatic_approvals()):
            try:
                if mode != "resume":  # the pipeline's step 3: its record chooses the pre-map's sources and gives
                    enter("stack")  # the toolkit imports a launcher's reach reads (`script_discovery.launchers`)
                    stack_recognition.ensure(manifest)
                enter("premap")
                record = premap.current(manifest) if mode == "resume" else pipeline.FindModules.ensure_premap(
                    manifest, runner=container_runner.runner(manifest))
                linked = None
                if mode != "resume":  # the pipeline's step 5: Python's graph is what a launcher's reach reads
                    enter("link_calls")
                    report = resolve_edges.run_pass(manifest, manifest.with_name(resolve_edges.REPORT_NAME))
                    linked = (report.get("languages") or {}).get("python")
                    if linked is not None:  # with what its analyzer said: why a launcher's reach found no symbol
                        said = next((one for one in (report.get("engines") or {}).values()
                                     if "python" in (one.get("languages") or {})), {})
                        linked = {**linked, **{key: said[key] for key in ("gaps", "coverage") if key in said}}
                record = launchers.surfaces(manifest, record)  # as the planner reads the starts (`proposed`)
                if linked is not None:
                    linked = {**linked, "toolkit_rows": _toolkit_rows(manifest)}
                    if explore():
                        linked["handlers"] = window_handlers.measure(manifest)
                if mode in ("discovery", "baseline"):
                    from daodan.core import modules
                    enter("discovery_input")
                    graph = modules.sync_with_premap(manifest, record)
                if mode == "baseline":
                    pilot["goals"] = _pilot_goals(dynamic.base_for(manifest, record))
                if mode == "discovery":
                    from daodan.core.delegated_tasks import commands, module_commands, runnable
                    if planner():
                        from daodan.core import technologies

                        # Same stack evidence in all arms, including the control without cards.
                        technologies.ensure(manifest, facts=record)
                        base = dynamic.base_for(manifest, record)
                        with module_commands.prepared(manifest, graph=graph, premap_record=record, base=base,
                                                      skills=skills()) as (given, _):
                            inventory = {}
                            if os.environ.get("KIRI_COMPARE_OUTPUT") == "1":
                                inventory["found"] = [{"kind": item["kind"], "root": item.get("root"), "argv": item["argv"]}
                                                      for item in module_commands._found(record).values()]
                            return {"state": "prepared", "network_decisions": network, **inventory,
                                    "starts": record.get("starts", []), "premap_gaps": record.get("gaps", []),
                                    "declared_toolchains": record.get("toolchains", []), "base": base,
                                    "runnable": runnable.given(manifest, graph=graph, premap_record=record),
                                    "given": given}
                    return {"state": "prepared", "network_decisions": network, "starts": record.get("starts", []), "premap_gaps": record.get("gaps", []),
                            "declared_toolchains": record.get("toolchains", []),
                            "given": commands.given(manifest, graph=graph, premap_record=record)}
                native = record
                picked, approved, choices, model = None, [], None, {}
                only = set((review or {}).get("only") or ())  # a correction round: the folders it runs again, alone
                if review:
                    model = review["model"]
                    if isinstance((model.get("output") or {}).get("modules"), dict):
                        record, picked, approved, choices = _planned_run(
                            record, model, review.get("base") or dynamic.base_for(manifest, record))
                        if only:
                            picked, choices = ([one for one in held if posixpath.normpath(one["root"] or ".") in only]
                                               for held in (picked, choices))
                    else:
                        record, picked, approved = _reviewed_starts(record, model, review["references"])
                enter("planning")
                planned = app.plan(record, project=project, verify=verify(), picked=picked, choices=choices,
                                   explore=explore())
                enter("run")
                attempts = recipe.predict(output / "apps", record, planned, project, picked, choices)
                with egress.asking("app"):
                    result = recipe.recorded(output / "apps", attempts, planned,
                                             lambda: app.observe(project, planned, output / "apps"))
                reports = _reports(result, output / "apps") if choices is not None and result["state"] == "ran" else {}
                enter("tests")
                # Keep a 120 s buffer inside `LIMIT` so post-start suites never SIGKILL a completed `app.observe` run.
                deadline = started + LIMIT - 120
                remaining = int(deadline - time.monotonic())
                # The older reference check approves starts alone. Only the planner also selects test proposals.
                if only:
                    suites = []
                elif remaining <= 60:
                    suites = [{"runner": "budget", "state": "skipped",
                               "cause": f"skipped after {round(time.monotonic() - started, 1)} s (limit {LIMIT} s)"}]
                else:
                    suites = _uncovered_tests(
                        project, record if choices is not None else native, result["apps"], output / "test-only",
                        choices=choices, test_seconds=min(remaining, 600), deadline=deadline)
                with egress.asking("dockerfile-stages"):
                    stages = (runner.stage_tests(project, record, output / "stages")
                              if not only and runner.stage_entries(record) and deadline - time.monotonic() > 60 else None)
            finally:
                enter(phase)  # before the analysis's answers end with it
        return {
            **pilot,
            "state": result["state"], "cause": result.get("cause"), "seconds": round(time.monotonic() - started, 1),
            "network_decisions": network, **({"link_calls": linked} if linked is not None else {}),
            "modules": [{"root": unit["root"], "kind": unit["kind"], "name": unit.get("name")} for unit in record["units"]],
            "starts": native.get("starts", []), "declared_toolchains": native.get("toolchains", []),
            **({"discovery": model, "selected_proposals": approved} if review else {}),
            "declared_tests": native.get("tests", []),
            "apps": result["apps"], "gaps": result["gaps"], "premap_gaps": record.get("gaps", []),
            "attempts": recipe.read(output / "apps"),
            "test_only": suites, **({"stages": stages} if stages else {}), **({"reports": reports} if reports else {}),
            **({"logs": _logs(output)} if result["gaps"] or result["state"] != "ran" else {}),
            **({"presses": tried} if (tried := window_handlers.presses(output / "apps", manifest if linked else None)) else {}),
        }
    except Exception as error:  # a failed checkout or planner still owns a row
        cause = f"{type(error).__name__}: {error}"
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            cause = error.stderr.decode("utf-8", errors="replace").strip()
        return {**pilot, "state": "blocked", "phase": phase, "network_decisions": network,
                "cause": cause[-1200:], "seconds": round(time.monotonic() - started, 1),
                "attempts": recipe.read(output / "apps")}


def _model_starts(discovery: dict) -> int:
    output = discovery.get("output") or {}
    if isinstance(output.get("modules"), dict):
        return sum(one.get("type") == "start" for mod in output["modules"].values() for one in mod.get("plan") or ())
    return sum(one["kind"] == "starts" for one in output.get("commands", []))


def brief(row: dict) -> dict:
    apps, gaps = row.get("apps", ()), row.get("gaps", ())
    ready = sum(app["state"] == "ready" for app in apps)
    first = (row.get("rounds") or [{}])[0].get("apps") or ()  # the model's plan as first run, before any correction
    return {"commit": row["commit"], "state": row["state"], "phase": row.get("phase"),
            "cause": row.get("cause"), "modules": len(row.get("modules", ())), "starts": len(row.get("starts", ())),
            "attempted": len(apps), "ready": ready, "gaps": sorted({gap["kind"] for gap in gaps}),
            "seconds": row.get("seconds"),
            **({"rounds": len(row["rounds"]) - 1, "ended": row.get("correction"),
                "ready_uncorrected": sum(app["state"] == "ready" for app in first)} if row.get("rounds") else {}),
            **({"planner_fallback": row["planner_fallback"]} if "planner_fallback" in row else {}),
            **({"llm": row["discovery"]["state"], "llm_gaps": sorted({
                gap["kind"] for gap in row["discovery"].get("gaps", [])}),
                "llm_starts": 0 if row.get("planner_fallback") else _model_starts(row["discovery"]),
                "selected_proposals": len(row["selected_proposals"])} if "discovery" in row else {})}


if __name__ == "__main__":
    if os.environ.get(MARKER) != "1" or Path(__file__).resolve() != Path(DRIVER):
        raise SystemExit("the corpus measurement needs an isolated worker, pending conversion")
    mode = sys.argv[2] if len(sys.argv) > 2 else "native"
    review = json.load(sys.stdin) if mode in ("resume", "handler_audit") else None
    print("RESULT " + json.dumps(measure(json.loads(sys.argv[1]), mode, review), ensure_ascii=False), flush=True)
else:
    import modal

    image = (modal.Image.debian_slim(python_version="3.13")
             .apt_install("ca-certificates", "coreutils", "findutils", "iproute2", "nftables", "procps",
                          "kmod", "util-linux", "xz-utils", "git")
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
             .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True, ignore=["**/__pycache__/**"])
             .add_local_file(REPO / "tests" / "real_build_tools.py",
                             "/repo/benchmarks/module-runtime/real_build_tools.py", copy=True)
             .add_local_file(REPO / "benchmarks/gui-python/window_handlers.py",
                             "/repo/benchmarks/module-runtime/window_handlers.py", copy=True)
             .add_local_file(Path(__file__).with_name("observer_suites.py"),
                             "/repo/benchmarks/module-runtime/observer_suites.py", copy=True)
             .add_local_file(Path(__file__), DRIVER, copy=True))
    output_order = os.environ.get("KIRI_COMPARE_OUTPUT") or "0"
    if output_order not in ("0", "1", "reverse"):
        raise ValueError("use 1 for the usual cap first, reverse for twice the cap first, or 0 to disable the comparison")
    compare_output = output_order != "0"
    compare_effort = os.environ.get("KIRI_COMPARE_EFFORT") == "1"
    if compare_output and compare_effort:
        raise ValueError("compare either output or effort at a time")
    if compare_output and not (planner() and os.environ.get("KIRI_CORPUS_LLM") == "1"):
        raise ValueError("KIRI_COMPARE_OUTPUT needs KIRI_PLANNER=1 and KIRI_CORPUS_LLM=1")
    app = modal.App("daodan-corpus-output-comparison" if compare_output else
                    "daodan-corpus-effort-comparison" if compare_effort else "daodan-module-corpus", image=image)

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import correction

    if os.environ.get("KIRI_CORPUS_LLM") == "1":
        sys.path.insert(0, str(REPO / "tests"))
        from modal_live_llm import READER_HARD_LIMIT, app as command_reader, infer_commands
        app.include(command_reader)
    if correction.rounds() and not (planner() and os.environ.get("KIRI_CORPUS_LLM") == "1"):
        raise ValueError("KIRI_CORRECT corrects the planner's plan: it needs KIRI_PLANNER=1 and KIRI_CORPUS_LLM=1")
    if skills() != "off" and not (planner() and os.environ.get("KIRI_CORPUS_LLM") == "1"):
        raise ValueError("KIRI_SKILLS needs KIRI_PLANNER=1 and KIRI_CORPUS_LLM=1")

    def _invoke(box, source: dict, mode: str, review: dict | None = None) -> dict:
        process = box.exec("env", "PYTHONPATH=/repo", f"{MARKER}=1",
                           f"KIRI_AUTO_APPROVE={int(automatic_approvals())}", f"KIRI_VERIFY={int(verify())}",
                           f"KIRI_EXPLORE={int(explore())}", f"KIRI_PLANNER={int(planner())}",
                           f"KIRI_SKILLS={skills()}", f"KIRI_COMPARE_OUTPUT={int(compare_output)}",
                           *([f"KIRI_MEMORY_GB={memory_gb()}"] if memory_gb() else []),
                           "python", "-B", DRIVER,
                           json.dumps(source), mode, workdir="/repo", timeout=LIMIT)
        if review is not None:
            process.stdin.write((json.dumps(review) + "\n").encode())
            process.stdin.write_eof()
            process.stdin.drain()
        print("KIRI_EXEC", box.object_id, process.object_id, source["commit"], mode, flush=True)
        output = process.stdout.read()
        code = process.wait()
        for line in reversed(output.splitlines()):
            if line.startswith("RESULT "):
                return json.loads(line.removeprefix("RESULT "))
        return {"state": "blocked", "phase": mode, "cause": f"exit {code}: {process.stderr.read()[-900:]}"}

    def _case(boxes, source: dict, name: str, model_slot: threading.Semaphore, peers: int, audit: dict | None) -> dict:
        box = None
        started = time.monotonic()
        progress = {}
        phase = "sandbox"

        def entering(name_of_phase: str) -> str:
            print("KIRI_PHASE " + json.dumps({"project": name, "phase": name_of_phase,
                  "seconds": round(time.monotonic() - started, 1)}), flush=True)
            return name_of_phase

        try:
            combined = os.environ.get("KIRI_CORPUS_LLM") == "1"
            pilot = os.environ.get("KIRI_PILOT_REPEAT")
            # Include time queued behind other readers. The workflow itself expires after 350 minutes.
            # A correction round is one more run in the VM, after one more wait for the reader.
            limit = min(345 * 60, (2 + peers + 2 * correction.rounds()) * LIMIT + 120) if combined else LIMIT + 60
            box = modal.Sandbox.create(app=boxes, image=image, runtime="vm", cpu=4, memory=16384, timeout=limit)
            phase = entering("handler_audit" if audit else "discovery" if combined else "baseline" if pilot else "native")
            active = time.monotonic()
            result = _invoke(box, source, phase, audit)
            elapsed = time.monotonic() - active
            if combined and result.get("state") == "prepared":
                progress = {key: result[key] for key in ("starts", "premap_gaps", "declared_toolchains", "network_decisions")}
                given, base = result["given"], result.get("base")
                phase = entering("waiting_for_model")
                with model_slot:
                    phase = entering("inference")
                    try:
                        task = infer_commands.spawn(
                            source, given, os.environ.get("KIRI_CORPUS_ENDPOINT") or "janura-bench",
                            runnable_given=result.get("runnable"),
                        )
                        try:
                            print("KIRI_CALL", box.object_id, task.object_id, phase, flush=True)
                            model = task.get(timeout=READER_HARD_LIMIT + 30)
                        except TimeoutError:
                            task.cancel()
                            raise
                    except Exception as error:
                        model = {"state": "failed", "gaps": [{"kind": "inference_failed",
                                 "detail": f"{type(error).__name__}: {error}"[:400]}]}
                progress.update(discovery=model, selected_proposals=[])
                if "base" in result:
                    review, report = _planner_review(result["base"], model)
                    progress.update(report)
                else:
                    catalog = json.loads((catalogue(REPO)[name] / "commands.json").read_text())
                    references = [{key: one.get(key) for key in ("kind", "root", "argv", "surface")}
                                  for one in catalog["commands"] if one["kind"] == "starts"]
                    review = {"model": model, "references": references}
                phase = entering("resume")
                active = time.monotonic()
                result = _invoke(box, source, phase, review)
                elapsed += time.monotonic() - active
                result["network_decisions"] = progress["network_decisions"] + result.get("network_decisions", [])
                if correction.rounds() and review and base and result.get("state") == "ran":
                    def ask(record: dict, reports: dict[str, str]) -> dict:
                        nonlocal phase
                        phase = entering("waiting_for_model")
                        with model_slot:
                            phase = entering("correction")
                            try:
                                task = infer_commands.spawn(
                                    source, given, os.environ.get("KIRI_CORPUS_ENDPOINT") or "janura-bench",
                                    revision={"record": record, "reports": reports})
                                try:
                                    print("KIRI_CALL", box.object_id, task.object_id, phase, flush=True)
                                    return task.get(timeout=READER_HARD_LIMIT + 30)
                                except TimeoutError:
                                    task.cancel()
                                    raise
                            except Exception as error:  # the round ends the batch, the result stays the round before's
                                return {"state": "failed", "gaps": [{"kind": "inference_failed",
                                        "detail": f"{type(error).__name__}: {error}"[:400]}]}

                    def run(record: dict, roots: list[str]) -> dict:
                        nonlocal phase, elapsed
                        phase = entering("correction_run")
                        started_run = time.monotonic()
                        try:
                            return _invoke(box, source, "resume", {"model": record, "base": base, "only": roots})
                        except Exception as error:
                            # A lost VM during correction must not erase the previous run.
                            return {"state": "blocked", "cause": f"{type(error).__name__}: {error}"[:400]}
                        finally:
                            elapsed += time.monotonic() - started_run

                    result, revision, history, ended = correction.correct(result, model, ask, run, correction.rounds())
                    result.update(rounds=history, correction=ended, **({"revision": revision} if revision is not model else {}))
                result.pop("reports", None)  # what a round was told is in its row of `rounds`
            if pilot:
                progress["kiri_seconds"] = round(elapsed, 1)
            return {**progress, **result, "sandbox": box.object_id, "seconds": round(time.monotonic() - started, 1)}
        except Exception as error:
            return {**progress, "state": "blocked", "phase": phase, "cause": f"{type(error).__name__}: {error}"[:1000],
                    "seconds": round(time.monotonic() - started, 1)}
        finally:
            if box is not None:
                with contextlib.suppress(Exception):
                    box.terminate()

    def compare(only: str):
        boxes = modal.App.lookup("daodan-module-corpus-vms", create_if_missing=True)
        measurements = []
        for sample in only.split(","):
            name, marker, selection = sample.partition(":")
            if not marker or not name or (compare_effort and (not selection.isdecimal() or int(selection) < 1)):
                raise ValueError("use project:module" if compare_output else "use project:call for each sample")
            [(_, source)] = cases(REPO, name, 0, 1)
            box = modal.Sandbox.create(app=boxes, image=image, runtime="vm", cpu=4, memory=16384, timeout=LIMIT + 60)
            try:
                prepared = _invoke(box, source, "discovery")
                if prepared.get("state") != "prepared":
                    raise RuntimeError(f"discovery failed for {name} at {prepared.get('phase')}")
            finally:
                box.terminate()
            given = prepared["given"]
            if compare_output:
                if selection not in given["modules"]:
                    raise ValueError(f"{name}: no planning unit {selection!r}")
                unit = given["modules"][selection]
                # Neither reference labels nor the full native inventory belong in the model's input.
                path = catalogue(REPO)[name] / "commands.json"
                references = json.loads(path.read_bytes())["commands"] if path.is_file() else []
                inventory = {
                    "base": [{k: item[k] for k in ("id", "type", "root", "argv")}
                             for item in prepared["base"]["plan"] if item["type"] in ("command", "test", "start")],
                    "found": prepared["found"],
                    "references": [{k: entry.get(k) for k in ("kind", "root", "argv")} for entry in references],
                }
                measured = infer_commands.remote(source, {**given, "modules": {selection: unit}},
                                                 output_trial={"reverse": output_order == "reverse", "inventory": inventory})
            else:
                measured = infer_commands.remote(source, given, compare_call=int(selection))
            row = {"project": name, **measured}
            label = "KIRI_OUTPUT_COMPARISON " if compare_output else "KIRI_EFFORT_COMPARISON "
            print(label + json.dumps(row), flush=True)
            if compare_output:
                row["network_decisions"] = prepared["network_decisions"]
            measurements.append(row)
        return measurements

    @app.local_entrypoint()
    def main(out: str, only: str = "", shard: int = 0, shards: int = 1, parallel: int = 3):
        if compare_effort or compare_output:
            target = Path(out)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(compare(only)), encoding="utf-8")
            return
        selected = cases(REPO, only, shard, shards)
        audits = {}
        if run := os.environ.get("KIRI_HANDLER_AUDIT"):
            if not run.isdecimal() or verify() or explore() or os.environ.get("KIRI_CORPUS_LLM") == "1":
                raise ValueError("handler_audit needs a numeric run ID and verify, explore and discovery off")
            sys.path.insert(0, str(REPO / "benchmarks/gui-python"))
            import score
            recorded = score.rows(score.HERE / "results" / run)
            for name, source in selected:
                row = recorded[name]
                if any(source[key] != row[key] for key in ("repo", "commit")):
                    raise ValueError(f"{name}: the recorded sites belong to a different checkout")
                audits[name] = {"sites": [{k: site[k] for k in ("site", "column", "argument", "callee")}
                                          for site in row["link_calls"]["handlers"]["sites"]]}
        target = Path(out)
        target.parent.mkdir(parents=True, exist_ok=True)
        rows = {}
        build = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()

        def persist() -> None:
            data = {"daodan": build, "shard": shard, "shards": shards,
                    "automatic_approvals": automatic_approvals(), "discovery": os.environ.get("KIRI_CORPUS_LLM") == "1",
                    "planner": planner(), "correct": correction.rounds(), "skills": skills(),
                    **({"repetition": int(rep)} if (rep := os.getenv("KIRI_PILOT_REPEAT")) else {}),
                    "endpoint": os.environ.get("KIRI_CORPUS_ENDPOINT") or "janura-bench", "memory_gb": memory_gb(),
                    "verify": verify(), "explore": explore(), "projects": rows}
            tmp = target.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            tmp.replace(target)

        persist()
        if not selected:
            return
        boxes = modal.App.lookup("daodan-module-corpus-vms", create_if_missing=True)
        # how many readers ask the model at once (`KIRI_READERS`): one for the internal gateway, which has one model
        # slot; the pilot's hosted endpoint takes one per project (`infer_commands`' `max_containers`).
        model_slot = threading.Semaphore(int(os.environ.get("KIRI_READERS") or 1))
        peers = min(parallel, len(selected))
        with ThreadPoolExecutor(max_workers=peers) as pool:
            waiting = {pool.submit(_case, boxes, source, name, model_slot, peers, audits.get(name)): (name, source)
                       for name, source in selected}
            for done in as_completed(waiting):
                name, source = waiting[done]
                rows[name] = {**done.result(), "commit": source["commit"], "repo": source["repo"]}
                persist()
                print("KIRI_CASE " + json.dumps({"project": name, **brief(rows[name])}, ensure_ascii=False), flush=True)
        if len(rows) != len(selected):
            raise SystemExit("the shard did not return every requested case")
        if os.environ.get("KIRI_PILOT_REPEAT"):
            missing = [name for name, row in rows.items() if _pilot_incomplete(row)]
            if missing:
                raise SystemExit(f"incomplete pilot cases: {', '.join(missing)}")
        if any(rows[name]["state"] != "reviewed" for name in audits):
            raise SystemExit("could not review every recorded site")
