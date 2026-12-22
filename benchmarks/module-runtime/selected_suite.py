"""Reproduce the selection of a declared test in a pinned checkout, inside the Modal engine VM."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import time

from daodan.core import commands, container, container_runner, dynamic, egress
from daodan.core import node_preparation, pipeline, preparation, snapshot, stack_recognition
from daodan.core.analysis_services import checked_plan
from observer_suites import flag_choice, source_reader

ROOT = Path(__file__).resolve().parents[2]


def environment(record, item, choice, control, mode):
    """Compare the public literals of one pinned CI job with the choices for this suite."""
    root, runner = dynamic.slot(item)
    expected = control["values"]
    job = "ci:" + control["job"]
    bundle = dynamic.variables_of(record, None, "tests", root, runner, declared_in=item["declared_in"])
    offered = {row["name"] for row in bundle["items"] for option in row["options"]
               if row["name"] in expected and option["id"] == job and option.get("value") == expected[row["name"]]}
    selected = {row["name"] for row in bundle["items"] if row["chosen"] == job}
    proof = {"expected": len(expected), "offered": len(offered), "default": len(selected & offered), "mode": mode}
    if mode == "inspect":
        return proof, {}
    if mode == "ci" and offered != set(expected):
        raise ValueError("the exact CI environment is unavailable")
    choice["env"] = dict.fromkeys(expected, job if mode == "ci" else dynamic.USER_ENV)
    values = {} if mode == "ci" else {commands.env_slot_key("tests", root, runner): expected}
    return proof, values


def measure(project, folder, record, observer, reference, execute, control=None, mode=None):
    """Offer one proposal and select its exact command. Never run the other defaults or a fallback."""
    item = commands.entry(str(project), reference, "assistant")
    item.update(grade=commands.GRADES["assistant"], declared_in=reference["declared_in"])
    given = {**record, "tests": [item, *record.get("tests", [])]}
    files = preparation.perimeter_files(project)
    read = source_reader(project)
    options = dynamic.offered(observer, given, files, read)
    choice = flag_choice(given, "tests", item)
    selected = dynamic.picked(options, [choice])
    defaults = dynamic.preselected(options)
    result = {"selected": len(selected), "preselected": any(one in defaults for one in selected),
              "workspace": [w["root"] for w in record.get("workspace", []) if item["root"] in w.get("members", [])],
              "default": [one["root"] for one in defaults]}
    if len(selected) != 1 or result["preselected"]:
        return result
    planned = checked_plan(observer.plan(dynamic._planned(given, options, selected), files, read))
    runs = [r for r in planned["runs"] if dynamic._run_key(r) == dynamic._run_key(item)]
    result["matched"] = len(runs)
    if len(runs) != 1:
        return result
    slots = {}
    if control:
        result["environment"], slots = environment(given, item, choice, control, mode)
    if not execute:
        return result
    context, gaps = dynamic._test_context(given, project, runs[0], [choice], slots, container.tracked(project))
    if control and mode != "inspect":
        values = context["env" if mode == "ci" else "secret_env"]
        if not control["values"].items() <= values.items():
            raise ValueError("the selected values did not reach this suite")
    services = dynamic.service_plans(given, [item["root"]])[item["root"]]
    observed, said = dynamic._observe_tests(observer, project, str(project), {**planned, "runs": runs},
                                            services["services"], context, folder, None)
    if "cause" in observed:
        result["cause"] = observed["cause"]
    result["state"] = observed["state"]
    result["runs"] = observed.get("runs", [])
    result["gaps"] = [*gaps, *services["gaps"], *observed.get("gaps", []), *dynamic._step_gaps(said.ci_steps)]
    return result


def references(case, numbers):
    base = ROOT / "examples" / case
    source = json.loads((base / "source.json").read_bytes())
    labels = json.loads((base / "commands.json").read_bytes())
    if source["commit"] != labels["commit"] or labels["case"] != case:
        raise ValueError("the commands must identify this exact checkout")
    suites = {}
    for number in numbers:
        if not 1 <= number <= len(labels["commands"]):
            raise ValueError("one-based command number required")
        suite = labels["commands"][number - 1]
        if suite["kind"] != "tests" or suite["grade"] != "dichiarato" or not suite.get("declared_in"):
            raise ValueError("select a declared suite")
        suites[number] = suite
    return source, suites


def main():
    sys.path.insert(0, str(ROOT / "tests"))
    from real_build_tools import checkout_source

    observers = {observer.NAME: observer for observer in dynamic.observers()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=sorted(f.parent.name for f in (ROOT / "examples").glob("*/commands.json")))
    parser.add_argument("observer", choices=observers)
    parser.add_argument("numbers", nargs="+", type=int)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--environment", choices=("inspect", "user", "ci"))
    args = parser.parse_args()
    source, suites = references(args.case, args.numbers)
    control = None
    if args.environment:
        control = json.loads(Path(__file__).with_name("suite_environments.json").read_bytes())[args.case]
        if control["commit"] != source["commit"] or list(suites) != [control["suite"]]:
            parser.error("this environment is for another suite or checkout")
    report = {"case": args.case, "commit": source["commit"], "observer": args.observer, "suites": {}}
    started = time.monotonic()
    with tempfile.TemporaryDirectory() as work:
        project, manifest = Path(work) / "project", Path(work) / "map" / "manifest.sqlite"
        checkout_source(project, source)
        snapshot.read_project(project, manifest)
        with node_preparation.analysis(), egress.analysis(str(project), allow_all_hosts=True):
            stack_recognition.ensure(manifest)
            record = pipeline.FindModules.ensure_premap(manifest, runner=container_runner.runner(manifest))
            for number, suite in suites.items():
                target = Path(work) / str(number)
                measured = measure(project, target, record, observers[args.observer], suite, args.execute,
                                   control, args.environment)
                report["suites"][number] = measured
                measured["logs"] = {p.relative_to(target).as_posix(): tail(p)
                                    for p in sorted(target.rglob("*.log"))[:12] if not p.is_symlink() and p.is_file()}
            report["network"] = egress.answered(str(project))
    report["seconds"] = round(time.monotonic() - started, 1)
    Path("receipt.json").write_text(json.dumps(report, default=str))


def tail(path):
    """Only for the private receipt, including test totals from wrappers."""
    with path.open("rb") as stream:
        stream.seek(max(0, path.stat().st_size - 3200))
        return stream.read(3200).decode(errors="replace")


if __name__ == "__main__":
    main()
