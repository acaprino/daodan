"""Reproduce an explicit test or start selection in a pinned checkout, inside the Modal engine VM."""
import argparse
from contextlib import contextmanager
from functools import partial
import json
from pathlib import Path
import secrets
import sys
import tempfile
import time
from unittest.mock import patch

from daodan.core import commands, container, container_runner, dynamic, egress, vault
from daodan.core import node_preparation, pipeline, preparation, snapshot, stack_recognition
from daodan.core.analysis_services import checked_plan
from daodan.core.dynamic import python as python_observer, rust
import pilot_targets
from observer_suites import flag_choice, source_reader, suite_limit

ROOT = Path(__file__).resolve().parents[2]


def environment(record, item, choice, control, mode):
    """Compare the public literals of one pinned CI job with the choices for this suite."""
    root, runner = dynamic.slot(item)
    expected = control["values"]
    bundle = dynamic.variables_of(record, None, "tests", root, runner, declared_in=item["declared_in"])
    offered = {row["name"]: option["id"] for row in bundle["items"] for option in row["options"]
               if row["name"] in expected and option["kind"] in ("ci", "ci-job") and option["source"] == control["job"]
               and (option["hidden"] or option.get("value") == expected[row["name"]])}
    selected = sum(row["name"] in offered and row["chosen"] == offered[row["name"]] for row in bundle["items"])
    proof = {"expected": len(expected), "offered": len(offered), "default": selected, "mode": mode}
    if mode == "inspect":
        return proof, {}
    if mode == "ci" and offered.keys() != expected.keys():
        raise ValueError("the exact CI environment is unavailable")
    choice["env"] = offered if mode == "ci" else dict.fromkeys(expected, dynamic.USER_ENV)
    values = {} if mode == "ci" else {commands.env_slot_key("tests", root, runner): expected}
    return proof, values


def measure(project, folder, record, observer, reference, execute, control=None, mode=None, *, trace=None):
    """Offer one proposal and select its exact command. Never run the other defaults or a fallback."""
    item = commands.entry(str(project), reference, "assistant")
    item.update(grade=commands.GRADES["assistant"], declared_in=reference["declared_in"])
    given = {**record, "tests": [item, *record.get("tests", [])]}
    files = preparation.perimeter_files(project)
    read = source_reader(project)
    options = dynamic.offered(observer, given, files, read)
    choice = flag_choice(given, "tests", item)
    # The observer offers a Python interpreter invocation. Keep the original declaration in the record.
    if observer is python_observer and item["runner"] in ("pytest", "unittest"):
        choice["argv"] = python_observer.invocation(item)["argv"]
    selected = dynamic.picked(options, [choice])
    defaults = dynamic.preselected(options)
    result = {"selected": len(selected), "preselected": any(one in defaults for one in selected),
              "workspace": [w["root"] for w in record.get("workspace", []) if item["root"] in w.get("members", [])],
              "default": [one["root"] for one in defaults]}
    if len(selected) != 1 or result["preselected"]:
        return result
    planned = checked_plan(observer.plan(dynamic._planned(given, options, selected), files, read))
    runs = [r for r in planned["runs"] if dynamic._run_key(r) == dynamic._run_key(selected[0])]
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
        values = {**context["env"], **context["secret_env"]} if mode == "ci" else context["secret_env"]
        if not control["values"].items() <= values.items():
            raise ValueError("the selected values did not reach this suite")
    services = dynamic.service_plans(given, [item["root"]])[item["root"]]
    observed, said = dynamic._observe_tests(observer, project, str(project), {**planned, "runs": runs},
                                            services["services"], context, folder, None)
    if "cause" in observed:
        result["cause"] = observed["cause"]
    result["state"] = observed["state"]
    result["runs"] = observed.get("runs", [])
    if trace is not None:
        result.update(trace(runs[0], observed))
    elif observer is rust:
        result["locations"] = [[site["file"], site["line"], site["column"]] for site in observed.get("sites", [])]
    result["gaps"] = [*gaps, *services["gaps"], *observed.get("gaps", []), *dynamic._step_gaps(said.ci_steps)]
    return result


@contextmanager
def temporary_inputs(project, root, names):
    """Use only the disposable checkout's local store, including during planning."""
    if not names:
        yield
        return
    slot = {"kind": "starts", "root": root}
    values = {name: secrets.token_urlsafe(36) for name in names}
    commands.set_env_values(str(project), [{**slot, "values": values}])
    try:
        yield
    finally:
        commands.set_env_values(str(project), [{**slot, "values": dict.fromkeys(names)}])


def _step_key(step, path="declared_in"):
    if step is not None:
        return step["root"], step[path], step["argv"]


def uv_installation(project, root, name):
    """Offer just the named extra in the selected start's locked environment."""
    from packaging.utils import canonicalize_name

    from daodan.core import python_manifests
    from daodan.core.preparation import python, system_packages

    canonicalize_name(name, validate=True)
    files = preparation.perimeter_files(project)
    owners = python.python_environments(files)
    env = python.python_environment(owners, root)
    if env is None or owners[env] != "uv" or str(Path(env) / "uv.lock") not in files:
        raise ValueError("the selected start needs a uv lock")
    manifest = str(Path(env) / "pyproject.toml")
    data = python_manifests.document(None, manifest, source_reader(project)(manifest) or "")
    extra = f"project.optional-dependencies.{name}"
    if not any(field == extra and isinstance(values, list) for field, values in python_manifests.lists(data)):
        raise ValueError("the selected environment does not declare that extra")
    source = f"{manifest}#{extra}"
    argv = ["uv", "sync", "--frozen", "--inexact", "--no-install-project", "--extra", name]
    step = system_packages.option(root, argv, source, assistant=True)
    if not step:
        raise ValueError("the installer cannot offer this uv operation")
    return {**step, "by": "assistant"}


def launch(project, folder, record, reference, execute, explore=False, fresh=(), check=None, build=None, uv_extra=None):
    """Select one start and only the explicitly numbered prerequisites of that visit."""
    from daodan.core.dynamic import app

    item = commands.entry(str(project), reference, "assistant")
    item.update(grade=commands.GRADES["assistant"], declared_in=reference["declared_in"],
                runner=item["argv"][0], mode="start", needs_build=False)
    given = {**record, "starts": [item, *record.get("starts", [])]}
    install = uv_installation(project, item["root"], uv_extra) if uv_extra is not None else None
    if install:
        given["ci_steps"] = [*record.get("ci_steps", []), install]
    checks = []
    for kind, selected in (("builds", build), ("tests", check)):
        if selected is None:
            continue
        step = commands.entry(str(project), selected, "assistant")
        if fresh or step["kind"] != kind or step["root"] != item["root"]:
            raise ValueError("a paired command needs the same folder and no temporary inputs")
        step.update(grade=commands.GRADES["assistant"], declared_in=selected["declared_in"])
        given[kind] = [step, *record.get(kind, [])]
        if kind == "builds":
            step.update(mode="build", runner=step["argv"][0], needs_build=False)
            item.update(needs_build=True, built_by=step["declared_in"])
        else:
            checks.append(flag_choice(given, kind, step))
    offered = dynamic.offered(None, given)
    choice = flag_choice(given, "starts", item)
    if fresh:
        choice["env"] = dict.fromkeys(fresh, dynamic.USER_ENV)
    picked = dynamic.picked(offered, [choice])
    defaults = dynamic.preselected(offered)
    result = {"selected": len(picked), "preselected": any(one in defaults for one in picked)}
    if len(picked) != 1 or result["preselected"]:
        return result
    with temporary_inputs(project, item["root"], fresh):
        plan = app.plan(given, picked=picked, project=project, choices=[choice, *checks], checks=checks,
                        verify=True, explore=explore)
        result["gaps"] = [{"kind": g["kind"]} for g in plan["gaps"]] if fresh else plan["gaps"]
        # No UI record or stack units in this visit. Keep the runner's documented fallback explicit.
        expected_start = {**item, "surface": app.surface(item, {})}
        keys = ("root", "declared_in", "argv", "surface", "port")
        result["matched"] = sum(all(one.get(k) == expected_start.get(k) for k in keys) for one in plan["apps"])
        if len(plan["apps"]) != 1 or result["matched"] != 1:
            return result
        if not item.get("surface"):
            result["fallback_surface"] = expected_start["surface"]
        [target] = plan["apps"]
        actual = [_step_key(test, "path") for test in target.get("verify", [])]
        expected = [_step_key(check)] if check is not None else []
        if actual != expected:
            raise ValueError("the start must keep exactly the selected checks")
        if _step_key(build) != _step_key(target.get("build")):
            raise ValueError("the start must keep exactly the selected build")
        if install:
            steps = [s for s in plan["beside"]["steps"] if s["declared_in"] == install["declared_in"]]
            if len(steps) != 1 or any(steps[0].get(k) != install[k] for k in ("cwd", "run")):
                raise ValueError("the start did not retain the selected installation")
            result["uv_extra"] = uv_extra
        if not execute:
            return result
        if fresh and not set(fresh) <= {key for root, key in plan["beside"].get("user_vars", ()) if root == item["root"]}:
            raise ValueError("the temporary inputs did not reach the selected start")
        with egress.asking("app"):
            observed = app.observe(project, plan, folder)
    result["state"] = observed["state"]
    apps = observed.get("apps", [])
    gaps = observed.get("gaps", [])
    if fresh:
        result["apps"] = [{k: row[k] for k in ("state", "port", "seconds") if k in row} for row in apps]
        result["status"] = [(row.get("probe") or {}).get("status") for row in apps]
        result["gaps"].extend({"kind": gap["kind"]} for gap in gaps)
    else:
        result.update(apps=apps, gaps=[*plan["gaps"], *gaps])
        if observed.get("cause"):
            result["cause"] = observed["cause"]
    return result


def references(case, numbers, kind="tests", *, pilot=False):
    base = ROOT / "examples" / case
    source = json.loads((base / "source.json").read_bytes())
    labels = json.loads((base / "commands.json").read_bytes())
    if source["commit"] != labels["commit"] or labels["case"] != case:
        raise ValueError("the commands must identify this exact checkout")
    positions = pilot_targets.resolve(case, source["commit"], labels) if pilot else {}
    entries = {}
    for number in numbers:
        if pilot and number not in positions:
            raise ValueError(f"{case}: unknown pilot label {number}")
        position = positions[number] if pilot else number
        if not 1 <= position <= len(labels["commands"]):
            raise ValueError("one-based command number required")
        entry = labels["commands"][position - 1]
        if entry["kind"] != kind or entry["grade"] != "dichiarato" or not entry.get("declared_in"):
            raise ValueError("select a declared command of the requested kind")
        entries[number] = entry
    return source, entries


def cargo_control(project, target, record, entry, mode):
    """Keep the image, recorder self-test and build environment identical. Change one recording setting."""
    from daodan.core.dynamic import callgrind

    if mode == "plain":
        change = patch.object(rust, "RUNNER_VARIABLE", "DAODAN_UNUSED_CARGO_RUNNER")
    elif mode == "parent":
        options = callgrind.OPTIONS.copy()
        options[options.index("--trace-children=yes")] = "--trace-children=no"
        change = patch.object(callgrind, "OPTIONS", options)
    else:
        raise ValueError("unknown Cargo control")
    with change:
        return measure(project, target, record, rust, entry, True)


def call_reader(manifest, record, case, observer, number):
    """Use only the pinned direct and dispatch labels for this observer."""
    sys.path.insert(0, str(ROOT / "benchmarks" / "minimum-product"))
    import native
    import observed_calls
    from daodan.core import modules

    item, = native.plan(case)
    labels = [row for row in item["calls"] if row["language"] in observer.LANGUAGES]
    if not labels:
        raise ValueError("no call labels for this project and observer")
    modules.sync_with_premap(manifest, record)
    batch = f"{observer.NAME}/choice-{number}"
    return partial(observed_calls.selected, manifest, labels, observer, batch)


def main():
    vault.only_here()  # what the benchmark gives needs no password
    sys.path.insert(0, str(ROOT / "tests"))
    from real_build_tools import checkout_source

    observers = {observer.NAME: observer for observer in dynamic.observers()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=sorted(f.parent.name for f in (ROOT / "examples").glob("*/commands.json")))
    parser.add_argument("observer", choices=[*observers, dynamic.APP])
    parser.add_argument("numbers", nargs="+", type=int)
    parser.add_argument("--pilot", action="store_true",
                        help="use frozen labels for every number, including --check and --build")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--explore", action="store_true")
    parser.add_argument("--check", type=int, metavar="NUMBER", help="test reference to verify during one selected start")
    parser.add_argument("--build", type=int, metavar="NUMBER", help="build reference for one selected start")
    parser.add_argument("--fresh", action="append", default=[], metavar="VARIABLE")
    parser.add_argument("--uv-extra", help="select a locked optional dependency group for a single start")
    parser.add_argument("--cargo-control", choices=("plain", "parent"))
    parser.add_argument("--test-seconds", type=int, default=0, help="shorter timeout for one recorded suite")
    parser.add_argument("--calls", choices=["benchmarks/minimum-product"], help="join one recording to W1 labels")
    parser.add_argument("--environment", choices=("inspect", "user", "ci"))
    args = parser.parse_args()
    starts = args.observer == dynamic.APP
    if (args.calls or args.test_seconds) and (starts or args.cargo_control or not args.execute or len(args.numbers) != 1):
        parser.error("--calls and --test-seconds require one recorded test with --execute")
    if args.test_seconds and not 0 < args.test_seconds < observers[args.observer].LIMIT:
        parser.error("--test-seconds requires a shorter limit")
    if (args.explore or args.fresh) and not starts or args.environment and starts:
        parser.error("--explore and --fresh require app, --environment requires a test observer")
    if args.fresh and (not args.execute or len(args.numbers) != 1):
        parser.error("--fresh requires one explicit start with --execute")
    if args.uv_extra is not None and (not starts or len(args.numbers) != 1):
        parser.error("--uv-extra requires one start")
    if args.check is not None or args.build is not None:
        if not starts or len(args.numbers) != 1 or args.fresh:
            parser.error("--check and --build require one start without --fresh")
    if args.cargo_control:
        if not args.execute or args.observer != rust.NAME or args.environment:
            parser.error("--cargo-control requires an isolated Rust execution")
    source, entries = references(args.case, args.numbers, "starts" if starts else "tests", pilot=args.pilot)
    control = None
    if args.environment:
        control = json.loads(Path(__file__).with_name("suite_environments.json").read_bytes())[args.case]
        if control["commit"] != source["commit"] or list(entries) != [control["suite"]]:
            parser.error("this environment is for another suite or checkout")
    section = "starts" if starts else "suites"
    report = {"case": args.case, "commit": source["commit"], "observer": args.observer, section: {}}
    if args.pilot:
        report["pilot"] = True
    if args.test_seconds:
        report["test_seconds"] = args.test_seconds
    selected = {}
    for option, kind in (("check", "tests"), ("build", "builds")):
        number = getattr(args, option)
        if number is not None:
            _, commands_at = references(args.case, [number], kind, pilot=args.pilot)
            selected[option] = commands_at[number]
            report[option] = number
    started = time.monotonic()
    with tempfile.TemporaryDirectory() as work:
        project, manifest = Path(work) / "project", Path(work) / "map" / "manifest.sqlite"
        checkout_source(project, source)
        snapshot.read_project(project, manifest)
        with node_preparation.analysis(), egress.analysis(str(project), allow_all_hosts=True):
            stack_recognition.ensure(manifest)
            record = pipeline.FindModules.ensure_premap(manifest, runner=container_runner.runner(manifest))
            for number, entry in entries.items():
                target = Path(work) / str(number)
                if starts:
                    measured = launch(project, target, record, entry, args.execute, args.explore, args.fresh,
                                      uv_extra=args.uv_extra, **selected)
                elif args.cargo_control:
                    measured = cargo_control(project, target, record, entry, args.cargo_control)
                    report["control"] = args.cargo_control
                else:
                    observer = observers[args.observer]
                    trace = call_reader(manifest, record, args.case, observer, number) if args.calls else None
                    with suite_limit(observer, args.test_seconds):
                        measured = measure(project, target, record, observer, entry, args.execute,
                                           control, args.environment, trace=trace)
                report[section][number] = measured
                if not args.fresh:
                    measured["logs"] = {p.relative_to(target).as_posix(): tail(p)
                                        for p in sorted(target.rglob("*.log"))[:12] if not p.is_symlink() and p.is_file()}
            if not args.fresh:
                report["network"] = egress.answered(str(project))
    report["seconds"] = round(time.monotonic() - started, 1)
    Path("receipt.json").write_text(json.dumps(report, default=str))


def tail(path):
    """Only for the private receipt, including test totals from wrappers."""
    with path.open("rb") as stream:
        size = 65536 if path.parent.name == "dynamic-rust" and path.name.startswith("tests-") else 3200
        stream.seek(max(0, path.stat().st_size - size))
        return stream.read(size).decode(errors="replace")


if __name__ == "__main__":
    main()
