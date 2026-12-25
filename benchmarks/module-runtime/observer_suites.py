"""Run the suites of a pinned checkout with Daodan's recorders inside a benchmark VM."""
from __future__ import annotations

from contextlib import nullcontext
from itertools import groupby
from pathlib import Path
import time
from unittest.mock import patch


def suite_limit(adapter, seconds):
    """A separate control in a single-project VM. Shorten only the observer's own suite timer."""
    if not seconds:
        return nullcontext()
    if not 0 < seconds < adapter.LIMIT:
        raise ValueError("a control can only shorten a suite's time limit")
    return patch.object(adapter, "LIMIT", seconds)


def flag_choice(record: dict, kind: str, entry: dict) -> dict:
    """Keep the defaults and assistant installations offered for this exact start or suite."""
    from daodan.core import dynamic

    root, runner = dynamic.slot(entry)
    path = entry.get("declared_in")
    # An explicit list replaces every default. Use the same slot as recipe.Needs or dynamic._test_context.
    bundle = dynamic.variables_of(record, None, kind, root, runner, declared_in=path if kind == "tests" else None)
    steps = [step["declared_in"] for step in bundle["ci_steps"]
             if step["preselected"] or (step.get("by") == "assistant" and not step["other_folder"])]
    return {"kind": kind, "root": root, "runner": runner, "source": dynamic.source(entry),
            "declared_in": path, "argv": entry.get("argv"), "by": "flag", **({"ci_steps": steps} if steps else {})}


LOCK_READ_BYTES = 32 * 2**20


def source_reader(project: Path):
    """Keep observer reads inside the pinned checkout, including lookups of optional lockfiles."""
    from daodan.core import confinement

    def read(rel: str) -> str | None:
        try:
            found = confinement.read_source(project, project / rel, LOCK_READ_BYTES)
            return found[1].decode("utf-8", errors="replace") if found else None
        except (OSError, ValueError):
            return None

    return read


def uncovered_tests(project: Path, record: dict, apps: list[dict], folder: Path,
                    choices: list[dict] | None = None, *, languages=None, collect=None, test_seconds=0,
                    deadline: float | None = None) -> list[dict]:
    """Run the same declared/conventional suites as the observers for modules without an app verification."""
    from daodan.core import container, dynamic, preparation
    from daodan.core.analysis_services import checked_plan

    covered = {row["path"] for app in apps for row in app.get("tests") or () if row["state"] != "not_run"}
    tested_roots = {app["root"] or "." for app in apps if app.get("tests")
                    and all(row["state"] != "not_run" for row in app["tests"])}
    files = preparation.perimeter_files(project)
    tracked = container.tracked(project)
    read = source_reader(project)
    results = []
    for adapter in dynamic.observers():
        if languages is not None and languages.isdisjoint(adapter.LANGUAGES):
            continue
        try:
            planned = checked_plan(adapter.plan(record, files, read))
            runs = [run for run in planned["runs"] if run.get("declared_in") not in covered
                    and dynamic.slot(run)[0] not in tested_roots]
            # A conventional run can first appear in the observer plan, with no entry in record["tests"].
            selected = None if choices is None else [
                *choices, *(flag_choice(record, "tests", run) for run in runs if not run.get("declared_in"))]
            # As in dynamic.run, only suites with the same environment and CI steps can share a container.
            contexts = [dynamic._test_context(record, project, run, selected, {}, tracked) for run in runs]
            roots = [dynamic.slot(run)[0] for run in runs]
            by_root = dynamic.service_plans(record, roots)

            def scope(index):
                folder = roots[index]
                return contexts[index][0], folder if by_root[folder]["services"] else None

            for (context, _), grouped in groupby(range(len(runs)), key=scope):
                if deadline is not None:
                    left = int(deadline - time.monotonic())
                    if left <= 60:
                        results.append({"runner": adapter.NAME, "state": "skipped",
                                        "cause": "skipped: corpus VM time budget exhausted before uncovered tests"})
                        break
                    batch_limit = min(test_seconds, left) if test_seconds else left
                else:
                    batch_limit = test_seconds
                indices = list(grouped)
                services = by_root[roots[indices[0]]]
                batch = {**planned, "runs": [runs[i] for i in indices]}
                output = folder / adapter.NAME / f"batch-{indices[0]}"
                with suite_limit(adapter, min(batch_limit, adapter.LIMIT - 1) if batch_limit and batch_limit >= adapter.LIMIT else batch_limit):
                    result, said = dynamic._observe_tests(adapter, project, str(project), batch, services["services"],
                                                           context, output, None)
                gaps = [*services["gaps"], *(gap for i in indices for gap in contexts[i][1]),
                        *result.get("gaps", ()), *dynamic._step_gaps(said.ci_steps)]
                receipt = {key: value for key, value in result.items() if key in ("state", "cause", "runs")}
                if collect is not None:
                    receipt["batch"] = output.relative_to(folder).as_posix()
                    collect(adapter, receipt["batch"], result)
                results.append({**receipt, "runner": adapter.NAME, "gaps": gaps})
        except Exception as error:  # each adapter has its own outcome
            results.append({"runner": adapter.NAME, "state": "blocked", "cause": f"{type(error).__name__}: {error}"})
    return results
