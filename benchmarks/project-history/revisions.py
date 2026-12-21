"""Which nodes, flows and calls keep their identity between two real revisions of one project.

`record` maps both commits without a container and keeps the rows of the flows in `results/`; `measure` writes them in a
project file as two analyses and compares the ids with the lines Git maps. In the VM of `modal_revisions.py` the same
script maps one commit with the container's analyzers. No code of the project runs on the host."""
from __future__ import annotations

from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from daodan.core import project_file, project_rows

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
ENTITY = ("type", "name", "species")
FLOW = ("entry_kind", "site", "column", "event", "shape", "label", "complete")
STEP = ("type", "site", "origin")
# What a container adds to a step and its identity reads. The profile variants of a flow are joined in its one variant.
MORE = ("route", "condition", "profile", "profile_site", "conflict", "confidence", "grades")
LINE = re.compile(r"@(\d+):")  # the line in the name of a function with none of its own (an identifier, no grammar)


def cases() -> dict:
    return json.loads((HERE / "cases.json").read_text(encoding="utf-8"))


def ends(flow: dict) -> list[str]:
    return [flow["entry"], *(step[end] for step in flow["steps"] for end in ("source", "target"))]


def mapped(project: Path, entries: dict, native: bool = False) -> dict:
    """The entities and the flows of one checkout, as the App records them. The shapes that start a flow are classified
    in `cases.json`, as a model or a person answers them in the App. `native` adds the container's analyzers."""
    from daodan.core import mcp_service, pipeline, visual
    service = mcp_service.MapService(project)
    service.create_run(".", "map", engine=False)
    run = project / ".daodan/map/runs/map"
    failed = []
    if native:
        steps = pipeline.run(run / "snapshot/manifest.sqlite", stop="find_entry_points", allow_all_hosts=True)
        failed = [name for name, result in steps.items() if isinstance(result, dict) and "failed" in result]
    service.flows("map", rules=[{"link": "ingresso", "reader": reader, "shape": shape, "entry": kind, "source": "modello"}
                                for reader, shapes in entries.items() for shape, kind in shapes.items()])
    envelope = visual.build_envelope(run, symbols=False)
    used = {ref for flow in envelope["flows"] for ref in ends(flow)}
    return {"entities": [{key: item[key] for key in ("ref", *ENTITY)} for item in envelope["entities"] if item["ref"] in used],
            "flows": [{key: flow[key] for key in ("ref", "entry", *FLOW) if key in flow}
                      | {"steps": [{key: step[key] for key in ("source", "target", *STEP, *MORE) if key in step}
                                   for step in flow["steps"]]} for flow in envelope["flows"]],
            **({"failed_steps": failed} if failed else {})}


def packed(revisions: list[dict], **header) -> dict:
    """Both revisions with each entity and each call written once."""
    entities, out = {}, []
    for revision in revisions:
        reached = {ref for flow in revision["flows"] for ref in ends(flow)}
        for item in revision["entities"]:
            if item["ref"] in reached:
                entities.setdefault(item["ref"], [item[key] for key in ENTITY])
    index = {ref: number for number, ref in enumerate(entities)}
    for revision in revisions:
        calls, flows = {}, []
        for flow in revision["flows"]:
            steps = []
            for step in flow["steps"]:
                call = [index[step["source"]], index[step["target"]], *(step[key] for key in STEP)]
                if more := {key: step[key] for key in MORE if key in step}:
                    call.append(more)
                steps.append(calls.setdefault(json.dumps(call, ensure_ascii=False), len(calls)))
            flows.append([flow["ref"], index[flow["entry"]], *(flow.get(key) for key in FLOW), steps])
        out.append({"calls": [json.loads(call) for call in calls], "flows": flows})
    return {**header, "entities": [[ref, *values] for ref, values in entities.items()], "revisions": out}


def envelopes(record: dict) -> list[dict]:
    """The recorded revisions as the envelopes the project file's writer takes."""
    refs = [ref for ref, *_ in record["entities"]]
    out = []
    for revision in record["revisions"]:
        steps = [{"source": refs[call[0]], "target": refs[call[1]], **dict(zip(STEP, call[2:])), **(call[5] if len(call) > 5 else {})}
                 for call in revision["calls"]]
        flows = [{"ref": ref, "entry": refs[entry], **{key: value for key, value in zip(FLOW, rest) if value is not None},
                  "steps": [steps[number] for number in rest[-1]]} for ref, entry, *rest in revision["flows"]]
        used = {ref for flow in flows for ref in ends(flow)}
        out.append({"entities": [{"ref": ref, **dict(zip(ENTITY, values))} for ref, *values in record["entities"] if ref in used],
                    "flows": flows, "relations": [], "memberships": [], "gaps": []})
    return out


def changed_lines(repo: Path, commits: list[str], files: set[str]) -> dict[str, list]:
    """File -> the hunks `git diff -U0` gives, `[old line, old count, new line, new count]`."""
    said = subprocess.check_output(["git", "-C", str(repo), "diff", "-U0", "--no-renames", "--no-ext-diff", "--no-textconv",
                                    "--no-color", *commits, "--", *sorted(files)], text=True)
    found, path = {}, None
    for line in said.splitlines():
        if line.startswith("--- "):
            path = line.removeprefix("--- a/")
        elif hunk := re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line):
            start, count, new, added = hunk.groups()
            found.setdefault(path, []).append([int(start), int(count or 1), int(new), int(added or 1)])
    return {path: hunks for path, hunks in found.items() if path in files}


def record(case: str, repo: Path) -> dict:
    """Map the two commits of a case in throwaway folders, from a clone that holds both."""
    chosen = cases()[case]
    revisions = []
    for commit in chosen["commits"]:
        with TemporaryDirectory() as work:
            project = Path(work) / case
            project.mkdir()
            with subprocess.Popen(["git", "-C", str(repo), "archive", commit, *chosen.get("folder", ())], stdout=subprocess.PIPE) as archive:
                with tarfile.open(fileobj=archive.stdout, mode="r|") as tar:
                    tar.extractall(project, filter="data")
            if archive.returncode:
                raise ValueError(f"{case}: git archive failed on {commit}")
            subprocess.run(["git", "init", "-q", str(project)], check=True)
            revisions.append(mapped(project, chosen["entries"]))
    return finished(case, repo, revisions)


def finished(case: str, repo: Path, revisions: list[dict]) -> dict:
    """The record of a case. A flow whose files are the same in both commits has the same rows: only its count is kept."""
    commits = cases()[case]["commits"]

    def files(flow):
        return {project_rows._site(item["site"])["locator"] for item in (flow, *flow["steps"])}

    lines = changed_lines(repo, commits, {file for revision in revisions for flow in revision["flows"] for file in files(flow)})
    touched = {flow["ref"] for revision in revisions for flow in revision["flows"] if files(flow) & lines.keys()}
    whole = {"flows": [len(revision["flows"]) for revision in revisions],
             "steps": [sum(len(flow["steps"]) for flow in revision["flows"]) for revision in revisions]}
    kept = [{**revision, "flows": [flow for flow in revision["flows"] if flow["ref"] in touched]} for revision in revisions]
    failed = [revision.get("failed_steps") for revision in revisions]
    return packed(kept, case=case, commits=commits, whole=whole, lines=lines, **({"failed_steps": failed} if any(failed) else {}))


def moved(lines: dict, path: str, line: int) -> int | None:
    """Where Git says a line of the old revision is in the new one; None when the line was rewritten or removed."""
    shift = 0
    for start, count, _, added in lines.get(path, ()):
        if start <= line < start + count:
            return None
        if line >= start + (count or 1):
            shift += added - count
    return line + shift


def objects(state: dict) -> dict[str, dict[tuple, str]]:
    """Kind -> what identifies each object, its line included -> its id. A place is `(path, line)`."""
    names = {row["id"]: project_rows._key(row) for row in state.values() if row["kind"] == "node"}
    entered = {row["fields"]["flow_id"]: names[row["endpoints"][0]["node_id"]] for row in state.values() if row["kind"] == "variant"}
    found = {"node": {(name,): object_id for object_id, name in names.items()}, "flow": {}, "call": {}}
    for row in state.values():
        fields = row["fields"]
        if row["kind"] == "flow":
            key = (entered[row["id"]], *(fields["attributes"].get(key) for key in ("event", "shape", "column", "site")))
            found["flow"][key] = row["id"]
        elif row["kind"] == "edge":
            more = json.dumps([fields["profile"], *(fields["attributes"].get(key) for key in ("route", "condition"))])
            found["call"][names[fields["source_id"]], names[fields["target_id"]], fields["kind"], more,
                          fields["attributes"]["site"]] = row["id"]
    return found


def compared(record: dict, before: dict, after: dict) -> dict[str, dict]:
    """Kind -> how the ids of the first state went on in the second, against the lines Git maps. `kept` and `ambiguous`
    are in the new revision at the mapped line, with their id or with a new one because a second candidate shares all but
    the line; `lost` has one candidate and a new id; `swapped` has the id of another object. `rewritten` kept its id
    although its line was edited, `ended` did not. `moved` counts the kept ones whose line changed."""
    lines = record["lines"]

    def symbol(name):
        path, _, inner = name.removeprefix("symbol:").partition("::")
        return name if not inner else f"symbol:{path}::" + LINE.sub(lambda at: f"@{moved(lines, path, int(at[1]))}:", inner)

    def site(text):
        place = project_rows._site(text)
        return f"{place['locator']}:{moved(lines, place['locator'], place['start_line'])}" if "start_line" in place else text

    def expected(kind, key):
        if kind == "node":
            return (symbol(key[0]),)
        ends = 1 if kind == "flow" else 2
        return (*map(symbol, key[:ends]), *key[ends:-1], site(key[-1]))

    def place(kind, key):
        """The key with no line."""
        names = [LINE.sub("@:", part) if isinstance(part, str) else part for part in key]
        return tuple(names) if kind == "node" else (*names[:-1], project_rows._site(key[-1])["locator"])

    out = {}
    for kind, olds in before.items():
        news = after[kind]
        held = {object_id: key for key, object_id in news.items()}
        shared = {key for side in (olds, news) for key, count in Counter(place(kind, key) for key in side).items() if count > 1}
        found = {name: [] for name in ("kept", "moved", "ambiguous", "lost", "swapped", "rewritten", "ended")}
        for key, object_id in olds.items():
            there = expected(kind, key)
            if there not in news:
                found["rewritten" if object_id in held else "ended"].append(key)
            elif news[there] == object_id:
                found["kept"].append(key)
                if there != key:
                    found["moved"].append(key)
            elif object_id in held:
                found["swapped"].append(key)
            else:
                found["ambiguous" if place(kind, key) in shared else "lost"].append(key)
        out[kind] = found
    return out


def replayed(record: dict, path: Path) -> None:
    """The two revisions as two analyses of one project file."""
    first, second = (project_rows.from_envelope(envelope) for envelope in envelopes(record))
    source = [{"git_commit": commit} for commit in record["commits"]]
    analysis = {"daodan_version": "benchmark", "config": {}}
    project_file.create(path, name=record["case"], source=source[0], analysis=analysis, rows=project_rows.assign(first, {}))
    with closing(project_file.open_project(path, write=True)) as db:
        project_file.analyse(db, rows=second, hashes={}, source=source[1], analysis=analysis, author="daodan")


def measure(record: dict) -> dict:
    with TemporaryDirectory() as work:
        path = Path(work) / "history.daodan"
        replayed(record, path)
        with closing(project_file.open_project(path)) as db:
            before, after = project_file.state(db, 1), project_file.state(db, 2)
    steps = [{object_id for object_id, row in state.items() if row["kind"] == "step"} for state in (before, after)]
    return {"case": record["case"],
            **{kind: {"old": sum(len(found[name]) for name in found if name != "moved"), **{name: len(keys) for name, keys in found.items()}}
               for kind, found in compared(record, objects(before), objects(after)).items()},
            "step": {"old": len(steps[0]), "new": len(steps[1]), "same id": len(steps[0] & steps[1])}}


def in_vm(source: dict) -> dict:
    """One commit with the container's analyzers, in the VM `modal_revisions.py` starts."""
    sys.path.insert(0, str(HERE.parent / "module-discovery"))
    import discovery
    entries, = (chosen["entries"] for chosen in cases().values() if source["commit"] in chosen["commits"])
    project = Path("/work/project")
    project.parent.mkdir(parents=True, exist_ok=True)
    discovery.checkout(project, source)
    return {"state": "ran", "revision": mapped(project, entries, native=True)}


def main(argv: list[str]) -> None:
    if argv[1:] == ["full"] and HERE == Path("/repo/benchmarks/project-history"):
        try:
            result = in_vm(json.loads(argv[0]))
        except Exception as error:
            result = {"state": "blocked", "cause": f"{type(error).__name__}: {error}"[:1500]}
        print("RESULT " + json.dumps(result), flush=True)
    elif len(argv) == 3 and argv[0] == "record":
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / f"{argv[1]}.json").write_text(
            json.dumps(record(argv[1], Path(argv[2])), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    elif argv[:1] == ["measure"]:
        for file in map(Path, argv[1:] or [RESULTS / f"{case}.json" for case in cases()]):
            print("PROJECT_REVISIONS", json.dumps(measure(json.loads(file.read_text(encoding="utf-8")))))
    else:
        raise SystemExit("revisions.py record <case> <clone with both commits> | measure [record.json ...]")


if __name__ == "__main__":
    main(sys.argv[1:])
