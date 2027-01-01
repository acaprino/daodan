"""What steps 1 to 4 find with no model set, for every case of `examples/`, and how far it is from the reference.

    python benchmarks/step4-baseline/baseline.py capture --mode fast [--cases a,b | --shard 1/4] [--force] [--work DIR]
    python benchmarks/step4-baseline/baseline.py capture --from DIR      # records a run on GitHub Actions left as logs
    python benchmarks/step4-baseline/baseline.py compare [--cases a,b]   # offline: writes summary.json
    python benchmarks/step4-baseline/baseline.py export-daodan CASE OUT [--mode fast | --run DIR]
    python benchmarks/step4-baseline/baseline.py verify

`fast` runs the readers and the pinned Stack Analyzer; `container` also runs the build tools, in Daodan's Kiri and nowhere
else: without Kiri the case is `blocked`. A record holds identities, places and counts, never a line of a project, a value
or an argument (`schema`, `problems`). The README defines every count.
"""
from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
import functools
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from unittest import mock
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(REPO / "tests" / "references")]

import real_references  # noqa: E402

SCHEMA, SUMMARY_SCHEMA = "daodan/step4-baseline/v1", "daodan/step4-baseline-summary/v1"
CASES, SUMMARY = HERE / "cases", HERE / "summary.json"
MODES = ("container", "fast")
AI_RECORDS = ("ui.json", "runnable-box.json", "compose-services-box.json", "stack-review-box.json", "hosts-box.json")
RECORDS = {"stack": "stack.json", "premap": "premap.json", "modules": "modules.json", "technologies": "technologies.json"}
ISSUES = ("conflict", "omission", "scope")
UI_NODES = ("applicazione", "dispositivo")
# The settings of a model, by the names `engines`, `delegated_tasks` and `daodan.ui` read, and every key a process could hold.
ENGINE_ENV = ("DAODAN_ENGINE", "DAODAN_API_", "DAODAN_PROFILE", "DAODAN_TASK", "DAODAN_UI_", "DAODAN_MUKADE")
KEY_ENV = ("_KEY", "_TOKEN", "_SECRET", "_KEY_ID")
PLAIN = re.compile(r"[A-Za-z0-9._/-]+")  # the name or path of a program, which has no grammar

# One word, and after it only a range of versions (`shop@>=2.0.0 <3.0.0`, an override of npm): each ecosystem has its own
# grammar for a name and none is shared by all, so this one only tells a name from a command line.
LIBRARY_NAME = r"^[^\s\x00-\x1f\x7f]+( +(-(?= )|\|\||[<>=~^]*v?[0-9*][0-9A-Za-z.*+-]*))*$"

class Blocked(RuntimeError):
    """A prerequisite is missing: nothing was measured."""


class ModelAnswered(RuntimeError):
    """An AI task of step 4 did more than leave its stub: the capture is no zero line."""


def _load(folder: str, name: str):
    """A sibling benchmark's module: two folders hold a `compare.py`, so it is loaded by its path."""
    key = f"step4_baseline_{folder}_{name}".replace("-", "_")
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, HERE.parent / folder / f"{name}.py")
        sys.modules[key] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[key])
    return sys.modules[key]


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def dumps(value: dict) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n"


def outside(path: Path) -> Path:
    """`path`, refused inside the repository: a snapshot, a prompt or a `.daodan` quotes the project."""
    path = Path(path).resolve()
    if path.is_relative_to(REPO):
        raise SystemExit(f"{path} is inside the repository: choose a folder outside it")
    return path


# Capture ----------------------------------------------------------------------------------------------------------------

@contextmanager
def no_model() -> Iterator[None]:
    """The process without the settings of a model and without keys, its work folder a new empty one, so that no
    `settings.sqlite` of this computer turns a profile on."""
    kept = {name: value for name, value in os.environ.items()
            if not name.upper().startswith(ENGINE_ENV) and not name.upper().endswith(KEY_ENV)}
    with tempfile.TemporaryDirectory(prefix="daodan-step4-work-") as empty, \
            mock.patch.dict(os.environ, {**kept, "DAODAN_WORK_DIR": empty}, clear=True):
        yield


def verify_stubs(snapshot: Path) -> None:
    """Each AI record of step 4 is absent or a stub, else `ModelAnswered`."""
    for name in AI_RECORDS:
        path = snapshot / name
        if path.is_file() and (state := read(path).get("state")) != "stub":
            raise ModelAnswered(f"{name} is {state!r}, not a stub")


def require_kiri() -> None:
    """`Blocked` where Daodan's container cannot start; nothing is downloaded or started to know it."""
    from daodan.core import container
    try:
        if gap := container.unavailable():
            raise gap
        if os.name == "nt":
            container.wsl_program()
        else:
            from daodan.core import kiri_linux
            kiri_linux.check_kernel()
    except container.Gap as gap:
        raise Blocked(f"{gap.cause}: {gap.remedy}") from gap


def daodan_commit() -> str:
    """The last commit that changed `daodan/`: a commit of the measures alone does not make a record old. In a shallow
    clone, as on GitHub Actions, it is the commit checked out, which `collect` replaces."""
    changes = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", "daodan"],
                             capture_output=True, text=True, check=True).stdout
    if changes.strip():
        raise SystemExit("daodan/ has changes that are in no commit: commit them, then capture")
    return last_daodan_change("HEAD") or sys.exit("Git finds no commit that changed daodan/")


def last_daodan_change(commit: str) -> str:
    """The last commit up to `commit` that changed `daodan/`, or nothing when this clone does not have `commit`."""
    return subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%H", commit, "--", "daodan"],
                          capture_output=True, text=True).stdout.strip()


def run_steps(case: str, mode: str, work: Path) -> tuple[Path, dict]:
    """Steps 1 to 4 on the case at its commit, in `work`: the run's folder and what `discovery.measure` returned."""
    if mode == "container":
        require_kiri()
    discovery = _load("module-discovery", "discovery")
    run = work / "run"
    snapshot = run / "snapshot"
    snapshot.mkdir(parents=True)
    (run / "state.json").write_text(json.dumps({"run_id": "no-ai", "snapshot": {
        "format": "sqlite", "path": "snapshot/manifest.sqlite", "storage_version": 1}}), encoding="utf-8")
    discovery.checkout(work / "project", read(REPO / "examples" / case / "source.json"))
    result = discovery.measure(work / "project", snapshot, fast_scan=mode == "fast")
    if result["state"] != "ran":
        raise RuntimeError(f"step 4 did not finish: {json.dumps(result.get('failed'), default=str)[:1500]}")
    verify_stubs(snapshot)
    if mode == "container":
        report_lost(read(snapshot / "premap.json"))
    return run, result


def report_lost(premap: dict) -> None:
    """Print why a tool gave nothing in the container; `Blocked` when no engine answers any more. The record is kept
    otherwise: the cause can be the project's own (an install that fails), which is what an analysis of it finds, and
    nothing in the pre-map tells it from a registry that refused. `compare` lists the case in `incomplete`."""
    from daodan.core import container
    lost = [gap for gap in premap.get("gaps") or () if gap.get("kind") in ("model_not_run", "source_failed")]
    for gap in lost:
        print(json.dumps({key: gap.get(key) for key in ("source", "kind", "detail")}, ensure_ascii=False), flush=True)
    if any(gap["kind"] == "model_not_run" for gap in lost):
        try:
            container.find_engine()
        except container.Gap as gap:
            raise Blocked(f"{gap.cause}: {gap.remedy}") from gap


def _seconds(snapshot: Path, result: dict) -> dict:
    """The time of the snapshot (steps 1 and 2) and of `find_modules` alone, from the journal of the run."""
    from datetime import datetime
    at = {}
    for line in (snapshot / "pipeline-events.jsonl").read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event.get("step") == "find_modules" and event.get("kind") in ("step.started", "step.finished"):
            at[event["kind"]] = datetime.fromisoformat(event["at"])
    return {"snapshot": result["seconds"]["snapshot"],
            "find_modules": round((at["step.finished"] - at["step.started"]).total_seconds(), 1)}


def _program(argv) -> str | None:
    """The program alone: a password or an address can be any later word, and no list of runners tells it apart."""
    word = str(argv[0]) if argv else ""
    return word if PLAIN.fullmatch(word) else None


def _argv_digest(argv) -> str | None:
    """The whole command as a digest, so that `compare` can say it is the same without a record holding its arguments."""
    return hashlib.sha256(json.dumps(list(map(str, argv))).encode("utf-8")).hexdigest() if argv else None


def _start(fact: dict, project: Path) -> dict:
    image = fact.get("image") if isinstance(fact.get("image"), dict) else {}
    declared = str(fact.get("declared_in") or "")
    return {"root": fact.get("root") or ".", "mode": fact.get("mode"), "surface": fact.get("surface"),
            "declared_in": declared, "line": fact.get("line") or _load("box-context", "score").place(declared, project)[1],
            "program": _program(fact.get("argv")), "argv_sha256": _argv_digest(fact.get("argv")),
            "image": fact.get("mode") == "image", "service": image.get("compose_service")}


def _library(library: dict) -> dict | None:
    """The library without its versions, or nothing when what Daodan calls its name is no name: until `deno-tasks-v1`
    (`premap/renovate.py`) a task of a `deno.json` was a library named by its whole command, where any word can be a
    password."""
    name = library.get("package_name") or library["name"]
    if "://" in name:  # a library imported by its address, at times inside a `jsr:`: its host and path, no user, no query
        try:
            address = urlsplit("//" + re.split("[?#]", name, maxsplit=1)[0].rpartition("://")[2])
        except ValueError:
            return None
        name = f"{address.hostname or ''}{address.path}"
    if not re.search(LIBRARY_NAME, name):
        return None
    return {"ecosystem": library["ecosystem"], "name": name,
            **{key: library[key] for key in ("id", "group", "role", "optional") if library.get(key)}}


def _unique(rows: list[dict]) -> list[dict]:
    keyed = {json.dumps(row, sort_keys=True): row for row in rows}
    return [keyed[key] for key in sorted(keyed)]


def _runnable(rows: list[dict], graph: dict, images: dict) -> list[dict]:
    modules = {one["id"]: one for one in graph["modules"]}
    return [{"id": row["id"], "unit": row["unit"], "root": row["root"], "manifest": row["manifest"],
             "provenance": modules[row["id"]]["provenance"], "kind": row["kind"],
             "ecosystems": sorted(modules[row["id"]].get("ecosystems") or ()),
             "languages": sorted(modules[row["id"]].get("languages") or ()), "source_files": row["files"],
             "frameworks": row["frameworks"], "surfaces": row["surfaces"],
             "declared_starts_count": len(row["starts"]), "entries_or_images_count": len(row["entries"]),
             "command_nodes_count": len(row["commands"]), "uses": row["uses"], "used_by": row["used_by"],
             "has_tool_start": bool(row["starts"] or images.get(row["unit"]))} for row in rows]


def _stack(record: dict, facts: dict, graph: dict) -> dict:
    from daodan.core import modules, technologies
    from daodan.core.delegated_tasks import stack_review
    issues, questions = Counter(), stack_review._questions

    def counted(*args, **kwargs) -> list[dict]:  # before the budget of calls and characters cuts them
        found = questions(*args, **kwargs)
        issues.update(one["issue"] for one in found)
        return found

    with mock.patch.object(stack_review, "_questions", counted):
        stack_review.build(record, facts, graph)
    physical = [one for one in graph["modules"] if one.get("provenance") in modules.PHYSICAL]
    requirements = technologies.requirements_of(facts)
    owned = {one["id"]: technologies.owned_files(one, physical, requirements) for one in physical}

    def signs(entry: dict, unit: dict) -> Counter:
        return Counter(f"{one['sign']}/{one['strength']}" for one in entry["signs"] if one.get("path") in owned[unit["id"]])

    known = {entry["id"]: entry for entry in record["technologies"]}
    units = [{"id": unit["id"],
              "technologies": {ident: dict(signs(known[ident], unit)) for ident in unit["technologies"]},
              "mentioned": sorted(entry["id"] for entry in record["mentioned"] if signs(entry, unit)),
              "libraries": _unique([one for one in map(_library, unit["libraries"]) if one]),
              "resolved_libraries": len(unit.get("resolved_libraries") or ())} for unit in record["units"]]
    return {"modules": sorted(units, key=lambda one: one["id"]), "technologies": sorted(known),
            "mentioned": sorted(entry["id"] for entry in record["mentioned"]),
            "open_questions_by_issue": {issue: issues[issue] for issue in ISSUES}}


def _hosts(manifest: Path, record: dict) -> dict:
    from daodan.core.delegated_tasks import hosts
    sites = hosts.given(manifest, record=record)["sites"]
    return {"sites": _unique([{key: one[key] for key in ("tech", "host", "path", "line")}
                              for one in sites if one["basis"] == "literal"]),
            "hints": dict(Counter(one["basis"] for one in sites if one["basis"] != "literal")),
            "hinted": sorted({one["tech"] for one in sites if one["basis"] != "literal"})}


def normalized(case: str, mode: str, run: Path, result: dict, daodan: str) -> dict:
    """The record of a run: what the tools say, read through the functions that prepare each task's input."""
    from daodan.core import container, visual
    from daodan.core.delegated_tasks import commands, runnable, stack_review
    from daodan.core.dynamic import app
    snapshot = run / "snapshot"
    manifest, source = snapshot / "manifest.sqlite", read(REPO / "examples" / case / "source.json")
    record, facts, graph = stack_review._verified(manifest)
    nodes = runnable._nodes(manifest, graph, facts)[0]
    # The caps of a prompt are not a measure of what the tools found.
    with mock.patch.multiple(commands, ENTRY_ITEMS=sys.maxsize, LIST_ITEMS=sys.maxsize, FACT_ITEMS=sys.maxsize):
        rows = runnable.given(manifest, graph=graph, premap_record=facts, nodes=nodes)["modules"]
    held = app.surfaces(record["units"], shown=True)
    envelope = visual.build_envelope(run, symbols=False)
    verify_stubs(snapshot)
    raw = {name: (snapshot / file).read_bytes() for name, file in RECORDS.items()}
    gaps = {name: Counter(gap["kind"] for gap in json.loads(data).get("gaps") or ()) for name, data in raw.items()}
    if shared := len(commands._physical(graph)) - len(rows):  # modules of one name, folder and tool are one row of `given`
        gaps["modules"]["modules_sharing_a_unit"] = shared
    return {
        "meta": {
            "schema": SCHEMA, "case": case, "repo": source["repo"], "commit": source["commit"], "daodan_commit": daodan,
            "scan_mode": mode, "container": container.KIRI_VERSION if mode == "container" else None,
            "seconds": _seconds(snapshot, result),
            "digests": {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()},
            "premap_sources": {row["source"]: {"state": row["state"], "seconds": row.get("seconds")} for row in facts["sources"]},
            "network_answers": _unique([{key: one[key] for key in ("host", "port", "tool", "answer")}
                                        for one in result["network"]]),
            "ai_records_verified_stub": True,
            "gaps": {name: dict(kinds) for name, kinds in gaps.items()}},
        "runnable_baseline": _runnable(rows, graph, runnable._images(facts, nodes, graph)),
        "ui_baseline": {
            "surfaces_by_root": {root: found for root, found in held.items() if found},
            "starts": _unique([_start(one, Path(record["root"])) for one in facts.get("starts") or ()]),
            "nodes": _unique([{"type": one["type"], "root": one.get("root"), "surface": one.get("surface")}
                              for one in envelope["entities"] if one["type"] in UI_NODES])},
        "stack_baseline": _stack(record, facts, graph),
        "hosts_baseline": _hosts(manifest, record)}


def captured(case: str, mode: str, work: Path, daodan: str) -> str:
    """The text of the case's record, checked before anyone writes it."""
    with no_model():
        run, result = run_steps(case, mode, work)
        text = dumps(normalized(case, mode, run, result, daodan))
    if found := problems(text, f"{case}.json"):
        raise RuntimeError("; ".join(found[:5]))
    return text


def kept(case: str, record: dict, force: bool = False) -> str | None:
    """Why the record already in `cases/` stays: it is the same measure, or a container's that a fast one never replaces."""
    path = CASES / f"{case}.json"
    if not path.is_file():
        return None
    before = read(path)["meta"]
    if before["scan_mode"] == "container" and record["scan_mode"] == "fast":
        return "a container record is there"
    same = all(before[key] == record[key] for key in ("commit", "daodan_commit", "scan_mode"))
    return "already captured" if same and not force else None


def _said(case: str, state: str, cause: str | None = None) -> str:
    print(json.dumps({"case": case, "state": state, **({"cause": cause[:1500]} if cause else {})}, ensure_ascii=False), flush=True)
    return state


def capture(cases: list[str], mode: str, *, force: bool = False, work: Path | None = None) -> int:
    """One record per case; 1 if a case failed, 2 if the container is missing."""
    daodan, states = daodan_commit(), []
    CASES.mkdir(exist_ok=True)
    for case in cases:
        asked = {"commit": read(REPO / "examples" / case / "source.json")["commit"], "daodan_commit": daodan, "scan_mode": mode}
        if why := kept(case, asked, force):
            states.append(_said(case, "kept", why))
            continue
        folder = work / case if work else Path(tempfile.mkdtemp(prefix="daodan-step4-"))
        for made in ("run", "project") if work else ():  # what an earlier capture of the case left there
            shutil.rmtree(folder / made, ignore_errors=True)
        try:
            text = captured(case, mode, folder, daodan)
            (CASES / f"{case}.json").write_text(text, encoding="utf-8", newline="\n")
            states.append(_said(case, "captured"))
        except Blocked as error:
            states.append(_said(case, "blocked", str(error)))
            break  # the container is missing for every case
        except Exception as error:  # said with its cause, and the other cases go on
            states.append(_said(case, "failed", f"{type(error).__name__}: {error}"))
        finally:
            if not work:
                shutil.rmtree(folder, ignore_errors=True)
    return 2 if "blocked" in states else int("failed" in states)


def collect(folder: Path, *, force: bool = False) -> int:
    """The records the container test left as `<case>.log` in the artifact of its run, each checked again."""
    states = []
    CASES.mkdir(exist_ok=True)
    for path in sorted(folder.rglob("*.log")):
        if path.stem not in real_references.cases():
            continue
        text = path.read_text(encoding="utf-8")
        if found := problems(text, f"{path.stem}.json"):
            states.append(_said(path.stem, "failed", "; ".join(found[:5])))
            continue
        record = json.loads(text)
        meta = record["meta"]
        meta["daodan_commit"] = last_daodan_change(meta["daodan_commit"]) or meta["daodan_commit"]
        if why := kept(path.stem, meta, force):
            states.append(_said(path.stem, "kept", why))
        else:
            (CASES / f"{path.stem}.json").write_text(dumps(record), encoding="utf-8", newline="\n")
            states.append(_said(path.stem, "captured"))
    return int("failed" in states or not states)


# What a record may hold ---------------------------------------------------------------------------------------------------

@functools.cache
def schema() -> dict:
    """Every field of a record, and no other: a field that could hold a line of the project has no place here."""
    count, flag = {"type": "integer", "minimum": 0}, {"type": "boolean"}
    text = {"type": "string", "maxLength": 512, "pattern": r"^[^\x00-\x1f\x7f]*$", "not": {"pattern": "://"}}
    maybe = {"anyOf": [text, {"type": "null"}]}
    seconds, sha = {"type": "number", "minimum": 0}, {"type": "string", "pattern": "^[0-9a-f]{64}$"}
    commit = {"type": "string", "pattern": "^[0-9a-f]{40}$"}

    def fields(optional: dict | None = None, **required) -> dict:
        return {"type": "object", "additionalProperties": False, "required": sorted(required),
                "properties": {**required, **(optional or {})}}

    def table(value: dict) -> dict:
        return {"type": "object", "propertyNames": text, "additionalProperties": value}

    def rows(value: dict) -> dict:
        return {"type": "array", "items": value}

    library = fields({"id": text, "group": text, "role": text, "optional": flag}, ecosystem=text,
                     name={**text, "pattern": LIBRARY_NAME})
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", **fields(
        meta=fields(
            schema={"const": SCHEMA}, case=text, repo={"type": "string", "pattern": r"^https://github\.com/[\w.-]+/[\w.-]+$"},
            commit=commit, daodan_commit=commit, scan_mode={"enum": list(MODES)}, container=maybe,
            seconds=fields(snapshot=seconds, find_modules=seconds), digests=fields(**dict.fromkeys(RECORDS, sha)),
            premap_sources=table(fields(state=text, seconds={"anyOf": [seconds, {"type": "null"}]})),
            network_answers=rows(fields(host=maybe, port=maybe, tool=maybe, answer=maybe)),
            ai_records_verified_stub={"const": True}, gaps=fields(**dict.fromkeys(RECORDS, table(count)))),
        runnable_baseline=rows(fields(
            id=text, unit=text, root=text, manifest=maybe, provenance=text, kind=maybe, ecosystems=rows(text),
            languages=rows(text), source_files=count, frameworks=rows(text), surfaces=rows(text),
            declared_starts_count=count, entries_or_images_count=count, command_nodes_count=count, uses=rows(text),
            used_by=rows(text), has_tool_start=flag)),
        ui_baseline=fields(
            surfaces_by_root=table(rows(text)), nodes=rows(fields(type={"enum": list(UI_NODES)}, root=maybe, surface=maybe)),
            starts=rows(fields(root=text, mode=maybe, surface=maybe, declared_in=text, program=maybe,
                               line={"anyOf": [count, {"type": "null"}]}, argv_sha256={"anyOf": [sha, {"type": "null"}]},
                               image=flag, service=maybe))),
        stack_baseline=fields(
            technologies=rows(text), mentioned=rows(text), open_questions_by_issue=fields(**dict.fromkeys(ISSUES, count)),
            modules=rows(fields(id=text, technologies=table(table(count)), mentioned=rows(text), libraries=rows(library),
                                resolved_libraries=count))),
        hosts_baseline=fields(sites=rows(fields(tech=text, host=text, path=text, line=count)), hints=table(count),
                              hinted=rows(text)))}


def problems(text: str, name: str) -> list[str]:
    """Why `text` is no record that can be committed: its form, its schema, a secret Daodan's rules find in it."""
    from jsonschema import Draft202012Validator
    from daodan.core import secret_mask
    try:
        record = json.loads(text)
    except ValueError as error:
        return [f"{name}: not JSON ({error})"]
    found = [f"{name}: {'/'.join(map(str, error.absolute_path))}: not allowed by {error.validator}"
             for error in Draft202012Validator(schema()).iter_errors(record)]
    if text != dumps(record):
        found.append(f"{name}: not written by `dumps`")
    if not found and record["meta"]["case"] != Path(name).stem:
        found.append(f"{name}: holds the case {record['meta']['case']}")
    return found + [f"{label}: secret rules {', '.join(kinds)}" for label, kinds in secret_mask.scan_texts([(name, text)]).items()]


# Compare ----------------------------------------------------------------------------------------------------------------

def _tech_ids(raws, languages=()) -> tuple[set[str], list[str]]:
    """The registry ids of the reference's names, as the corpus's own project files resolve them, and the names with none."""
    import project_files
    found = {raw: project_files._resolve_tech(raw, tuple(languages)) for raw in raws if isinstance(raw, str)}
    return {entry["id"] for entry in found.values() if entry}, [raw for raw, entry in found.items() if not entry]


def _place(start: dict) -> tuple:
    return _load("box-context", "score").place(start["declared_in"])[0], start["line"], True  # a reader's line is exact


def _covers(start: dict, wanted: dict) -> bool:
    """The rule of `box-context/score.py`: the same folder, and the same words (their digest) or the same line."""
    return _load("box-context", "score").same(
        {"root": start["root"], "argv": [start["argv_sha256"]], "place": _place(start)},
        {"root": wanted.get("root"), "argv": [_argv_digest(wanted.get("argv"))], "declared_in": wanted.get("declared_in")})


def _units(record: dict, graph: dict) -> tuple[list, dict[str, dict], list[str], list[str]]:
    """The reference's units, the detected row of each found one, the duplicates and the extras (`module-discovery`)."""
    matcher = _load("module-discovery", "compare")
    rows = {row["id"]: row for row in record["runnable_baseline"]}
    found, _ = matcher.detected({"modules": [
        {**row, "name": row["unit"], "manifests": [row["manifest"]] if row["manifest"] else []} for row in rows.values()]})
    units = matcher.reference(graph)[0]
    matched, duplicates, extras = matcher.match(units, found)
    return units, {key: rows[ident] for key, ident in matched.items()}, duplicates, extras


def _score_runnable(record: dict, truth: dict, found: dict, duplicates: list, extras: list) -> dict:
    runs = {key for key, one in truth.items() if one["runnable"]}
    starts = {key for key, row in found.items() if row["has_tool_start"]}
    silent = [row for row in record["runnable_baseline"] if not row["has_tool_start"]]
    return {"units_expected": len(truth), "units_found": len(found), "units_missing": len(truth) - len(found),
            "units_extra": len(extras), "units_duplicate": len(duplicates),
            "programs_expected": len(runs), "programs_with_start": len(runs & starts),
            "programs_without_start": len((runs & found.keys()) - starts), "programs_not_found": len(runs - found.keys()),
            "false_start_support": sum(truth[key]["category"] == "support" for key in starts - runs),
            "false_start_module": sum(truth[key]["category"] != "support" for key in starts - runs),
            "ambiguous": len(silent),
            "ambiguous_with_names": sum(bool(row["entries_or_images_count"] or row["command_nodes_count"]) for row in silent)}


def _score_ui(record: dict, truth: dict, commands: dict, system: dict) -> dict:
    norm = real_references.norm_root
    base = record["ui_baseline"]
    expected = {(norm(one["root"]), surface) for one in truth.values() for surface in one["surfaces"]}
    given = {(norm(root), surface) for root, found in base["surfaces_by_root"].items() for surface in found}
    given |= {(norm(one["root"]), one["surface"]) for one in base["starts"] if one["surface"]}
    apps = [one for one in truth.values() if one["kind"] == "app"]
    wanted = [one for one in commands["commands"] if one["kind"] == "starts"]
    ours = [one for one in base["starts"] if one["argv_sha256"]]
    covered = [any(_covers(start, one) for start in ours) for one in wanted]
    shown = [hit for hit, one in zip(covered, wanted) if one.get("surface")]
    units = {one["unit"] for one in wanted if one.get("unit")}
    bare = not expected and not shown
    false = Counter(surface for _, surface in given) if bare else Counter()
    nodes = Counter(one["type"] for one in system["nodes"])
    emitted = Counter(one["type"] for one in base["nodes"])
    return {"interfaces_expected": len(expected), "interfaces_covered": len(expected & given),
            "interfaces_missing": len(expected - given), "interfaces_extra": len(given - expected),
            "apps_expected": len(apps),
            "apps_covered": sum(any((norm(one["root"]), surface) in given for surface in one["surfaces"]) for one in apps),
            "starts_expected": len(wanted), "starts_covered": sum(covered), "starts_missing": len(wanted) - sum(covered),
            "starts_with_surface_expected": len(shown), "starts_with_surface_covered": sum(shown),
            "start_units_expected": len(units),
            "start_units_covered": len({one["unit"] for hit, one in zip(covered, wanted) if hit and one.get("unit")}),
            "starts_given": len(ours), "starts_given_unmatched": sum(not any(_covers(one, need) for need in wanted) for one in ours),
            "image_plans": sum(one["image"] for one in base["starts"]),
            "projects_without_interface": int(bare),
            "projects_without_interface_given_one": int(bare and any(false[one] for one in ("web", "webview", "desktop"))),
            **{f"false_{surface}": false[surface] for surface in ("web", "webview", "desktop")},
            "applications_expected": nodes["applicazione"], "applications_emitted": emitted["applicazione"],
            "devices_expected": nodes["dispositivo"], "devices_emitted": emitted["dispositivo"]}


def _built_with(one: dict) -> set[str]:
    """The languages, the build tool and the toolchains the reference gives a unit outside its `technologies`."""
    return _tech_ids([*one["languages"], one.get("tool"), *(row.get("tool") for row in one.get("toolchains") or ())])[0]


def _score_stack(record: dict, truth: dict, found: dict, graph: dict, expected: dict) -> dict:
    base = record["stack_baseline"]
    counts = Counter(dict.fromkeys(("module_expected", "module_unresolved_name", "module_missing_unit_not_found", "module_found",
                                    "module_missing_unit_found", "module_extra", "omissions", "omissions_in_libraries"), 0))
    modules = {one["id"]: one for one in base["modules"]}
    everywhere: set[str] = set()
    for key, one in truth.items():
        ids, unknown = _tech_ids(one["technologies"], one["languages"])
        everywhere |= ids
        counts.update(module_expected=len(ids), module_unresolved_name=len(unknown))
        if key not in found:
            counts["module_missing_unit_not_found"] += len(ids)
            continue
        ours = modules[found[key]["id"]]
        have = set(ours["technologies"])
        counts.update(module_found=len(ids & have), module_missing_unit_found=len(ids - have),
                      module_extra=len(have - ids - _built_with(one)))
        # An omission: a name of the reference the found module does not have, with a registry id or without one.
        omitted = [raw for raw in one["technologies"] if isinstance(raw, str) and not _tech_ids([raw], one["languages"])[0] & have]
        held = {library["name"].casefold() for library in ours["libraries"] if library.get("id") in have}
        omitted = [raw for raw in omitted if raw.casefold() not in held]  # the same library under its registry id
        plain = {library["name"].casefold() for library in ours["libraries"] if "id" not in library}
        counts.update(omissions=len(omitted), omissions_in_libraries=sum(raw.casefold() in plain for raw in omitted))
    declared, mentioned = set(base["technologies"]), set(base["mentioned"])
    services = {one["registry"] for one in graph["externals"] if one.get("registry")}
    counts.update(project_expected=len(everywhere), project_found=len(everywhere & declared),
                  externals_expected=len(services), externals_declared=len(services & declared),
                  externals_mentioned_only=len(services & mentioned - declared))
    named = everywhere | services
    for field in ("frameworks", "services"):
        ids, unknown = _tech_ids([one["name"] for one in expected.get(field) or ()])
        named |= ids
        counts.update({f"{field}_expected": len(ids), f"{field}_found": len(ids & declared), f"{field}_unresolved_name": len(unknown)})
    named = named.union(*map(_built_with, truth.values()))
    counts.update(declared_named=len(declared & named), declared_extra=len(declared - named))
    return {**counts, **{f"questions_{issue}": base["open_questions_by_issue"][issue] for issue in ISSUES}}


@functools.cache
def _with_host() -> frozenset[str]:
    from daodan.core import service_registry
    return frozenset(entry["id"] for entry in service_registry.load()["entries"] if entry.get("hosts"))


def _score_hosts(record: dict, graph: dict) -> dict:
    base = record["hosts_baseline"]
    services = {one["registry"] for one in graph["externals"] if one.get("registry")}
    literal, hinted = {one["tech"] for one in base["sites"]}, set(base["hinted"])
    return {"externals_expected": len(services), "externals_with_catalogue_host": len(services & _with_host()),
            "externals_literal": len(services & literal), "externals_hinted_only": len(services & hinted - literal),
            "externals_outside_registry": sum(not one.get("registry") for one in graph["externals"]),
            "technologies_not_external": len(literal - services), "sites": len(base["sites"]), "hints": sum(base["hints"].values())}


def scored(record: dict, graph: dict, commands: dict, system: dict, expected: dict) -> dict:
    """The counts of one case against its reference, one block per task of step 4."""
    truth = real_references._unit_lookup(graph["modules"])[0]
    _, found, duplicates, extras = _units(record, graph)
    return {"runnable": _score_runnable(record, truth, found, duplicates, extras),
            "ui": _score_ui(record, truth, commands, system),
            "stack": _score_stack(record, truth, found, graph, expected),
            "hosts": _score_hosts(record, graph)}


# A ratio: its name, the count above and the counts whose sum is below.
RATIOS = {
    "runnable": (("units_recall", "units_found", ("units_expected",)),
                 ("units_precision", "units_found", ("units_found", "units_extra", "units_duplicate")),
                 ("start_recall", "programs_with_start", ("programs_expected",)),
                 ("start_recall_on_found_units", "programs_with_start", ("programs_with_start", "programs_without_start")),
                 ("start_precision", "programs_with_start", ("programs_with_start", "false_start_support", "false_start_module"))),
    "ui": (("interface_recall", "interfaces_covered", ("interfaces_expected",)),
           ("interface_precision", "interfaces_covered", ("interfaces_covered", "interfaces_extra")),
           ("start_command_recall", "starts_covered", ("starts_expected",)),
           ("start_unit_recall", "start_units_covered", ("start_units_expected",))),
    "stack": (("module_recall", "module_found", ("module_expected",)),
              ("module_recall_on_found_units", "module_found", ("module_found", "module_missing_unit_found")),
              ("module_precision", "module_found", ("module_found", "module_extra")),
              ("project_recall", "project_found", ("project_expected",)),
              ("declared_precision", "declared_named", ("declared_named", "declared_extra")),
              ("omissions_in_libraries_share", "omissions_in_libraries", ("omissions",)),
              ("externals_recall", "externals_declared", ("externals_expected",)),
              ("frameworks_recall", "frameworks_found", ("frameworks_expected",)),
              ("services_recall", "services_found", ("services_expected",))),
    "hosts": (("literal_recall", "externals_literal", ("externals_expected",)),
              ("literal_recall_with_catalogue_host", "externals_literal", ("externals_with_catalogue_host",)))}


def pooled(by_case: dict[str, dict]) -> dict:
    """The sums of the cases, block by block, with the ratios of the sums; a ratio of nothing is null."""
    out = {}
    for block, ratios in RATIOS.items():
        total = Counter()
        for scores in by_case.values():
            total.update(scores[block])
        out[block] = {"counts": dict(total), "ratios": {
            name: round(total[above] / under, 4) if (under := sum(total[one] for one in below)) else None
            for name, above, below in ratios}}
    return out


def compared(cases: list[str]) -> dict:
    """`summary.json`: the two scan modes apart, each with its cases, its sums and every case's own counts."""
    modes: dict[str, dict] = {mode: {} for mode in MODES}
    commits: dict[str, set] = {mode: set() for mode in MODES}
    missing, incomplete = [], {}
    for case in cases:
        path = CASES / f"{case}.json"
        if not path.is_file():
            missing.append(case)
            continue
        record = read(path)
        truth = (read(REPO / "examples" / case / f"{name}.json") for name in ("graph", "commands", "system", "expected"))
        mode = record["meta"]["scan_mode"]
        modes[mode][case] = scored(record, *truth)
        commits[mode].add(record["meta"]["daodan_commit"])
        lost = {source: row["state"] for source, row in record["meta"]["premap_sources"].items() if row["state"] in ("not_run", "failed")}
        if mode == "container" and lost:
            incomplete[case] = lost
    return {"schema": SUMMARY_SCHEMA, "not_captured": missing, "incomplete": incomplete,
            **{mode: {"cases": len(found), "daodan_commits": sorted(commits[mode]), "pooled": pooled(found), "by_case": found}
               for mode, found in modes.items()}}


# Export and verify --------------------------------------------------------------------------------------------------------

def export(case: str, target: Path, *, mode: str = "fast", run: Path | None = None) -> None:
    """The project file of the case as the tools alone make it, outside the repository, for the App to open beside
    `examples/<case>/<case>.daodan`. `run` is a run folder `capture --work` kept."""
    from daodan.core import project_recording, snapshot_store, visual
    target, commit = outside(target), read(REPO / "examples" / case / "source.json")["commit"]
    if target.exists():
        raise SystemExit(f"{target} exists already")
    with tempfile.TemporaryDirectory(prefix="daodan-step4-", ignore_cleanup_errors=True) as work, no_model():
        if run is None:
            run, _ = run_steps(case, mode, Path(work))
        else:
            run = outside(run)
            verify_stubs(run / "snapshot")
            with snapshot_store.open_snapshot(run / "snapshot" / "manifest.sqlite") as store:
                analysed = (store.get("git") or {}).get("commit")
            if not analysed or not commit.startswith(analysed):  # the snapshot holds a short commit
                raise SystemExit(f"{run} holds commit {analysed}, not {commit} of {case}")
        project_recording.record(run, visual.build_envelope(run, symbols=False), path=target, name=case, via="step4-baseline",
                                 initiated_by=None, commit=commit)


def verified() -> tuple[list[str], dict]:
    """What is wrong in the committed files, and how many of the corpus's cases each mode covers."""
    from daodan.core import secret_mask
    corpus, found, held = real_references.cases(), [], Counter()
    for path in sorted(CASES.glob("*")):
        case, text = path.stem, path.read_text(encoding="utf-8")
        if case not in corpus or path.suffix != ".json":
            found.append(f"{path.name}: no case of the corpus")
            continue
        wrong = problems(text, path.name)
        found += wrong
        if not wrong:
            meta, source = json.loads(text)["meta"], read(REPO / "examples" / case / "source.json")
            held[meta["scan_mode"]] += 1
            if (meta["repo"], meta["commit"]) != (source["repo"], source["commit"]):
                found.append(f"{path.name}: not the repository and commit of source.json")
    if not found and (not SUMMARY.is_file() or SUMMARY.read_text(encoding="utf-8") != dumps(compared(corpus))):
        found.append("summary.json is not what `compare` writes: run it")
    texts = [(path.name, path.read_text(encoding="utf-8")) for path in sorted(HERE.glob("*")) if path.is_file()]
    found += [f"{name}: secret rules {', '.join(kinds)}" for name, kinds in secret_mask.scan_texts(texts).items()]
    changed = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", "examples"], capture_output=True, text=True,
                             check=True).stdout.splitlines()
    found += [f"examples/ is not as committed: {line}" for line in changed]
    return found, {"cases": len(corpus), **{mode: held[mode] for mode in MODES}, "not_captured": len(corpus) - sum(held.values())}


def selected(names: str | None, shard: str | None = None) -> list[str]:
    corpus = real_references.cases()
    if names:
        chosen = names.split(",")
        if unknown := sorted(set(chosen) - set(corpus)):
            raise SystemExit(f"unknown cases: {', '.join(unknown)}")
        return chosen
    if shard:
        part, _, parts = shard.partition("/")
        if not (part.isdecimal() and parts.isdecimal() and 1 <= int(part) <= int(parts)):
            raise SystemExit("--shard is k/N, with k from 1 to N")
        return corpus[int(part) - 1::int(parts)]
    return corpus


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("capture", help="write cases/<case>.json")
    how = one.add_mutually_exclusive_group(required=True)
    how.add_argument("--mode", choices=MODES)
    how.add_argument("--from", dest="logs", type=Path, metavar="DIR", help="the unpacked artifact of a container run")
    which = one.add_mutually_exclusive_group()
    which.add_argument("--cases", help="comma-separated")
    which.add_argument("--shard", metavar="k/N")
    one.add_argument("--force", action="store_true", help="measure again a case already captured in this mode")
    one.add_argument("--work", type=Path, help="keep every checkout and snapshot in this folder outside the repository")
    one = commands.add_parser("compare", help="write summary.json, offline")
    one.add_argument("--cases", help="comma-separated: print these cases and write nothing")
    one = commands.add_parser("export-daodan", help="write the project file of a case without a model")
    one.add_argument("case")
    one.add_argument("out", type=Path)
    one.add_argument("--mode", choices=MODES, default="fast")
    one.add_argument("--run", type=Path, help="a run folder kept by capture --work")
    commands.add_parser("verify", help="check the committed files")
    args = parser.parse_args(argv)
    if args.command == "capture":
        if args.logs:
            return collect(args.logs, force=args.force)
        return capture(selected(args.cases, args.shard), args.mode, force=args.force, work=outside(args.work) if args.work else None)
    if args.command == "compare":
        summary = compared(selected(args.cases))
        if args.cases:
            print(dumps(summary), end="")
        else:
            SUMMARY.write_text(dumps(summary), encoding="utf-8", newline="\n")
        return 0
    if args.command == "export-daodan":
        try:
            export(*selected(args.case), args.out, mode=args.mode, run=args.run)
        except Blocked as error:
            _said(args.case, "blocked", str(error))
            return 2
        return 0
    found, counts = verified()
    print(json.dumps({**counts, "problems": found}, ensure_ascii=False, indent=1))
    return int(bool(found))


if __name__ == "__main__":
    raise SystemExit(main())
