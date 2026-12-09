"""Measure the route sources Daodan has and does not run against Noir, in the condition of the step and in that of the dynamic step.

    modal run tests/modal_engine_pytest.py --command "python benchmarks/route-sources/measure.py /tmp/routes ctfd redash --out report.json" --fetch report.json
    python benchmarks/route-sources/measure.py <work> --sample report.json          (on the same machine as the run: the lines read for a person)

Run in the Modal VM with Daodan's engine (`tests/modal_engine_pytest.py`): every run of the project's code goes through
`container.find_engine()`. Each application (`apps.APPS`) is fetched at its commit into `<work>/<name>/project` and read by Daodan up to
`find_entry_points` (`pipeline.run`, the container commands on: Noir runs as the step runs it), then:

- a Python framework's source (`flask_app`, `fastapi_app`, `django_app`) runs three times with Daodan's own container runner, wired only in
  this process as its tests wire it (`wire`): `static`, as `find_entry_points` would run it (the `.env` files' values replaced, no service,
  no value of the person); `resolved`, with the variables of the `starts` slot alone (`dynamic.runner.beside`: the CI's and the example
  files' values, the values of the tracked `.env` files, the values a person wrote, `apps.APPS`' `values` kept with
  `commands.set_env_values` as the App keeps them), which the resolver gives without running anything; `dynamic`, those with the services
  of Compose and of the CI and the CI's steps, as the dynamic step gives its start commands (`container.beside`);
- Express's and Hono's reader (`entry_points/express.py`) reads the snapshot's trees on the host, as its section says: one condition.

Each source's rows and Noir's `http` rows are bound with Daodan's binder (`binder.bind`) on their own `flows.Facts`, as the step binds,
and compared by `counts.compare`. The report has, per application, the counts, the gaps of the source by cause, and how long each run took.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import posixpath
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE)]

import apps  # noqa: E402
import counts  # noqa: E402


def fetched(name: str, work: Path) -> Path:
    """The project of `name`: a real application at its commit (one shallow fetch, no LFS object), a fixture copied; fetched once."""
    framework, repository, commit, _, folder, _ = apps.APPS[name]
    checkout = (work / name / "checkout").resolve()
    if repository is None:
        if not checkout.is_dir():
            shutil.copytree(ROOT / folder, checkout, ignore=shutil.ignore_patterns("__pycache__", ".venv", "node_modules"))
        return checkout
    if not ((checkout / ".git").is_dir() and _git(checkout, "rev-parse", "HEAD").stdout.strip() == commit):
        checkout.mkdir(parents=True, exist_ok=True)
        for words in (("init", "-q"), ("remote", "add", "origin", f"https://github.com/{repository}.git"),
                      ("fetch", "-q", "--depth", "1", "origin", commit), ("checkout", "-q", "FETCH_HEAD")):
            done = _git(checkout, *words)
            if done.returncode and words[0] != "remote":
                raise RuntimeError(f"{name}: git {words[0]} failed: {done.stderr.strip()[:300]}")
    return checkout if folder == "." else checkout / folder


def _git(folder: Path, *words: str):
    return subprocess.run(["git", "-C", str(folder), *words], capture_output=True, text=True, timeout=1200,
                          env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})


def analysed(name: str, work: Path) -> tuple[Path, Path]:
    """The project and the manifest of `name`, read up to `find_entry_points` with the container commands on: read once, then reused."""
    from daodan.core import pipeline, snapshot
    project = fetched(name, work)
    manifest = (work / name / "out" / "manifest.sqlite").resolve()
    if not manifest.is_file():
        manifest.parent.mkdir(parents=True, exist_ok=True)
        snapshot.read_project(project, manifest)
    pipeline.run(manifest, stop="find_entry_points", fast_scan=False)
    return project, manifest


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def wire(framework: str):
    """The source of a Python framework with what its tests give it and the product does not (`container_runner.TOOLS`, the table of
    `entry-queries.json`), in this process only; the entries are the tests' own (`tests/test_codebase_map_premap_<framework>.py`)."""
    from daodan.core import container_runner, entries
    from daodan.core.entry_points import django_app, fastapi_app, flask_app
    fixtures = ROOT / apps.FIXTURES
    if framework == apps.FASTAPI:
        container_runner.TOOLS.setdefault("fastapi", _module(fixtures / "fastapi-routes/plan.py", "fastapi_plan").TOOL)
        entries.QUERIES.setdefault("fastapi", {"route": {"kind": "rotta"}, "websocket": {"kind": "rotta"}})
        return fastapi_app
    if framework == apps.DJANGO:
        container_runner.TOOLS.setdefault("django", _module(fixtures / "django-routes/plan.py", "django_plan").TOOL)
        entries.QUERIES.setdefault("django", {"route": {"kind": "rotta"}})
        return django_app
    entries.QUERIES.setdefault("flask", {"route": {"kind": "rotta"}})  # `container_runner.TOOLS["flask"]` is the runner's own
    return flask_app


def identify(rows: list[dict], facts) -> None:
    """Each bound row's `function`: the declaration whose own node is the row's symbol (one function, whatever name a route gave it),
    else the symbol (a node several functions share)."""
    own: dict = {}
    for declared in facts.functions.values():
        for function in declared:
            node = facts.own_node(function["id"])
            if node is not None:
                own.setdefault(node, []).append(function["id"])
    for row in rows:
        if not row.get("gap") and row.get("symbol"):
            found = own.get(row["symbol"], ())
            row["function"] = found[0] if len(found) == 1 else row["symbol"]


def bound(manifest: Path, rows: list[dict]) -> list[dict]:
    """`rows` bound by Daodan's binder on new `flows.Facts` of the snapshot, each with its `function`."""
    from daodan.core import binder, flows, semantic_store
    from daodan.core.snapshot_store import open_snapshot
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        facts = flows.Facts(store, db)
        found = binder.bind(rows, facts, facts.resolver)
        identify(found, facts)
    return found


def noir_rows(manifest: Path, framework: str) -> list[dict]:
    """Noir's `http` rows of the step's record, bound; for Hono only those of the files that import one of its packages (a monorepo's
    routes of other libraries are not Hono's), as the earlier measure did."""
    from daodan.core import entries, entry_points, semantic_store
    from daodan.core.entry_points import noir
    from daodan.core.snapshot_store import open_snapshot
    rows = [row for row in noir.from_record(entry_points.read_record(manifest))[0] if row.get("shape") == "http"]
    if framework == apps.HONO:
        packages = set(entries.QUERIES["hono"]["packages"])
        with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
            files = {file for file, payload in db.execute("SELECT file, payload FROM sem_bindings WHERE kind='import'")
                     if (semantic_store._unpack(payload) or {}).get("module") in packages}
        rows = [row for row in rows if row["site"].rpartition(":")[0] in files]
    return bound(manifest, rows)


def _secret_env(project: Path, user_vars) -> dict[str, str]:
    """The person's values the dynamic step gives a start command (`dynamic.runner.run_processes`)."""
    from daodan.core import commands
    held = commands.env_values(str(project))
    return {name: value for root, name in user_vars or ()
            if (value := (held.get(commands.env_slot_key("starts", root)) or {}).get(name)) is not None}


CONDITIONS = ("static", "resolved", "dynamic")


def chosen(stated: dict, project: Path, roots: list[str]) -> list[dict]:
    """The choices a person makes in the App for the `starts` slot of each folder (`commands.chosen`'s entries), as this measure assumes
    them: the value the person wrote for each variable she wrote one for (`dynamic.USER_ENV`), else the tracked `.env` file of that folder
    where the pre-map has one for the variable. Without a choice the resolver gives neither (`dynamic.variables_of`): only the CI's and the
    example files' values, which `resolved` and `dynamic` have anyway."""
    from daodan.core import commands, container, dynamic
    try:
        tracked = container.tracked(project)
    except (container.Gap, OSError):
        tracked = {}
    held = commands.env_values(str(project))
    out = []
    for root in roots:
        values = held.get(commands.env_slot_key("starts", root)) or {}
        bundle = dynamic.variables_of(stated, project, "starts", root, user_values=values, tracked=tracked)
        env = {}
        for item in bundle.get("items") or ():
            if item["name"] in values:
                env[item["name"]] = dynamic.USER_ENV
            elif own := [o["id"] for o in item.get("options") or () if o["kind"] == "dotenv" and not o.get("other_folder")]:
                env[item["name"]] = own[-1]
        if env:
            out.append({"kind": "starts", "root": root, "env": env})
    return out


def derived(manifest: Path, project: Path, source, condition: str, values: dict) -> tuple[dict, dict]:
    """The record of `source` alone in `condition` (`CONDITIONS`), and what the container was given beyond the static condition:
    `resolved`, the variables of the `starts` slot alone (the resolver reads the pre-map, the tracked files and the person's kept values, and
    runs nothing: `find_entry_points` could give them); `dynamic`, those with the services and the CI's steps, as the dynamic step gives them."""
    from daodan.core import commands, container, container_runner, entry_points, premap
    from daodan.core.dynamic import runner as dynamic_runner
    from daodan.core.snapshot_store import open_snapshot
    stated = premap.load_record(manifest)
    run = container_runner.runner(manifest, toolchains=stated.get("toolchains") or ())
    with open_snapshot(manifest) as store:
        if condition == "static":
            return entry_points.derive(manifest, store, stated, sources=(source,), runner=run), {}
        if values:
            commands.set_env_values(str(project), [{"kind": "starts", "root": ".", "values": values}])
        roots = sorted({posixpath.normpath(start.get("root") or ".") for start in stated.get("starts") or ()}) or ["."]
        choices = chosen(stated, project, roots)
        given = dynamic_runner.beside(stated, [{"root": root} for root in roots], project, choices)
        secret_env = _secret_env(project, given.get("user_vars"))
        services, steps = (given["services"], given["steps"]) if condition == "dynamic" else ([], [])
        said = {"roots": roots, "choices": choices, "services": [one.get("name") for one in services], "env": sorted(given["env"]),
                "dotenv_env": [list(pair) for pair in given.get("dotenv_env") or ()], "secret_env": sorted(secret_env),
                "steps": len(steps), "gaps": given["gaps"]}
        with container.beside(services, given["env"], steps, given.get("dotenv_env") or (), secret_env):
            return entry_points.derive(manifest, store, stated, sources=(source,), runner=run), said


def python_source(manifest: Path, project: Path, framework: str, values: dict, noir: list[dict]) -> dict:
    from daodan.core import flows
    source = wire(framework)
    out = {}
    for condition in CONDITIONS:
        began = time.monotonic()
        try:
            record, said = derived(manifest, project, source, condition, values)
        except Exception as error:  # noqa: BLE001 - one condition that fails stops no other, and is said
            out[condition] = {"failed": f"{type(error).__name__}: {str(error)[:600]}", "seconds": round(time.monotonic() - began, 1)}
            continue
        routes, gaps = source.from_record(record)
        rows = bound(manifest, routes)
        out[condition] = {"loaded": bool(routes), "seconds": round(time.monotonic() - began, 1), "given": said,
                          "statuses": record.get("sources"), "gaps": gaps, "compare": counts.compare(rows, noir, flows.path_schema),
                          "rows": brief(rows)}
    return out


def brief(rows: list[dict]) -> list[dict]:
    """What a person reading a sample needs of a bound row."""
    return [{k: row[k] for k in ("method", "path", "site", "registered", "function", "gap") if row.get(k) is not None} for row in rows]


def tree_source(manifest: Path, framework: str, noir: list[dict]) -> dict:
    from daodan.core import binder, flows, semantic_store
    from daodan.core.entry_points import express
    from daodan.core.snapshot_store import open_snapshot
    began = time.monotonic()
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        facts = flows.Facts(store, db)
        rows = binder.bind(express.rows(facts, (framework,)), facts, facts.resolver)
        identify(rows, facts)
    return {"loaded": True, "seconds": round(time.monotonic() - began, 1), "compare": counts.compare(rows, noir, flows.path_schema),
            "rows": brief(rows)}


def run(name: str, work: Path) -> dict:
    framework, repository, commit, licence, _, values = apps.APPS[name]
    began = time.monotonic()
    project, manifest = analysed(name, work)
    answer = {"framework": framework, "repository": repository, "commit": commit, "licence": licence,
              "analysis_seconds": round(time.monotonic() - began, 1)}
    noir = noir_rows(manifest, framework)
    if framework in apps.PYTHON:
        answer.update(python_source(manifest, project, framework, values, noir))
    else:
        answer["tree"] = tree_source(manifest, framework, noir)
    return answer


def lines(project: Path, site: str, around: int = 2) -> list[str]:
    file, _, line = site.rpartition(":")
    text = (project / file).read_text(encoding="utf-8", errors="replace").split("\n")
    first = int(line)
    return [f"{n}: {text[n - 1].rstrip()[:160]}" for n in range(max(1, first - 1), min(first + around, len(text)) + 1)]


def show(report: dict, work: Path, condition: str) -> None:
    """The two samples of the README in `condition` (`tree` for Express and Hono), with the source's lines at the registration and at the
    handler: for a person, never written."""
    measured = {name: answer.get(condition) or answer.get("tree") or {} for name, answer in report.items()}
    compared = {name: found["compare"] for name, found in measured.items() if found.get("compare")}
    for field in ("only_source", "other_path"):
        print(f"\n## {field}")
        for item in counts.sample(compared, field):
            print(f"\n{item['application']} {item['method'] or 'ANY'} {item['path']} -> {item['function']}")
            rows = measured[item["application"]].get("rows") or ()
            for row in rows:
                if row.get("function") == item["function"] and (row.get("method") or None) == item["method"]:
                    for site in dict.fromkeys(s for s in (row.get("registered"), row.get("site")) if s):
                        print(f"  {site}")
                        print("\n".join(f"     {said}" for said in lines(fetched(item["application"], work), site)))
                    break


def summary(answer: dict) -> dict:
    """One line per application while the run goes: per condition whether the source gave rows, and the routes each side binds."""
    if "failed" in answer:
        return {"failed": answer["failed"][:300]}
    said = {}
    for condition in (*CONDITIONS, "tree"):
        found = answer.get(condition)
        if found is None:
            continue
        if "failed" in found:
            said[condition] = {"failed": found["failed"][:300]}
            continue
        compared = found["compare"]
        said[condition] = {"loaded": found["loaded"], "source": compared["source_bound"], "noir": compared["noir_bound"],
                           "only_source": len(compared["only_source"]), "other_path": compared["same_function_other_path"],
                           "gaps": dict(list(compared["source_gaps"].items())[:3]),
                           "statuses": [{k: v for k, v in status.items() if k in ("source", "state", "detail", "cause")}
                                        for status in found.get("statuses") or ()][:3],
                           "record_gaps": [str(gap.get("detail") or gap)[:300] for gap in found.get("gaps") or ()][:3]}
    return said


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("work")
    parser.add_argument("names", nargs="*")
    parser.add_argument("--out", default="report.json")
    parser.add_argument("--sample")
    parser.add_argument("--condition", default="dynamic", choices=CONDITIONS)
    options = parser.parse_args()
    work = Path(options.work).resolve()
    if options.sample:
        show(json.loads(Path(options.sample).read_text(encoding="utf-8")), work, options.condition)
        return 0
    out = Path(options.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    report =json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {}
    for name in options.names or list(apps.APPS):
        began = time.time()
        try:
            report[name] = run(name, work)
        except Exception as error:  # noqa: BLE001 - one application that fails stops no other, and is said
            report[name] = {"framework": apps.APPS[name][0], "failed": f"{type(error).__name__}: {error}",
                            "trace": traceback.format_exc()[-2000:]}
        print(f"{name}: {time.time() - began:.0f} s {json.dumps(summary(report[name]))}", flush=True)
        out.write_text(json.dumps(report, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    for framework in apps.PYTHON:
        for condition in CONDITIONS:
            print(json.dumps(counts.verdict(report, framework, apps.REAL, condition)))
    for framework in (apps.EXPRESS, apps.HONO):
        print(json.dumps(counts.verdict(report, framework, apps.REAL, "tree")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
