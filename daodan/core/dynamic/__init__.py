"""The dynamic step: the project's tests run in a container under a recorder, and what they call enters the graph.

An observer is one module of this package per technology. It declares `NAME`, `VERSION` (its recorder's: the
observed rows' resolver is `NAME@VERSION`) and `LANGUAGES`, and gives:

    plan(record, files, read) -> {"runs": [...], "gaps": [...]}   what to run, from the pre-map alone
    observe(project, planned, out_dir, engine) -> {"state", "sites", "runs", "gaps"}   in the container
    external(callee) -> {"manager", "package", "version"}          the package of a callee outside the project

`plan` takes the command that runs the tests from what the project declares (the pre-map's `tests`); for a folder and
a runner, an entry with an `argv` (`declared`: the user's and the assistant's from `commands.merged`, the CI's, in
`PRECEDENCE`) comes before
the tool's convention (`go test ./...`); with nothing to run it says why, and no container starts. A command whose
runner no observer declares (`arbitrary`) goes to the observers of the units of its folder (`scripted`), where the
recorder enters it from its environment and gives the same rows (`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/any-command`); one none of them takes is
a `runner_not_observed` gap. `offered` lists
every run `plan` could make per slot (`slot`: folder and runner) and source (`SOURCES`), `preselected` the one each
slot arrives with, never the assistant's proposal. `observe` runs
project code, so only through `container.run_in_container`: the dependencies restored the project's own way in the preparation, with the
registries, the tests in the execution, behind the run's proxy. `state` is `ran`, `gap` with `cause` and `remedy`
when no container could run, or `failed` with `cause` and `remedy` when the preparation or the engine failed.
`runs` has one entry per planned run, `{root, runner, state, ...}`: the folder from the project's root, what
ran (`pytest`, `npm test`, `go test`, `gradle`), and how its tests ended, one of `TESTS` (`ran` to their end,
some failed or not; `timeout` and `killed`, stopped after some ran; `not_started`; `no_tests`); any other key
is the observer's own (`exit_code`, `seconds`). `gaps` are `{kind, detail, ...}`. A site is `{file, line,
column, name, role, callees}`: the file from the project's root, the line from 0 and the byte column of the
callee's name; a callee is `{kind: "project", file, line, column, name, type}` (the declaration's line from 0
and byte column, as the snapshot has it; with no column, the one function of that name on that line) or one
outside the project, and may carry `wraps` (the callee it stands for) or `mock`.

`sites` are an exact recorder's: every call, with its caller and callee, at its site. No observer has a second
source: a sampling profiler's stacks name no call site (each observer says why it is not one).

`run` is the step (`pipeline.RunAndObserve`); `join` places the sites on the snapshot's references, by position,
and `code_graph.write_observed` saves the rows. An observed end holds for the run that produced it: it proves that
a call can arrive there, not that it arrives only there, and a call no test executed stays as the static steps
left it. A language with no observer, a project with no declared test command, a run
with no container engine are gaps, never silence; so are an observer that raised (`observer-failed`,
`failed`: the other observers run all the same), a result that breaks this contract (`observer-malformed`, `failed`),
a run where no test ran (`not-run`) and one that placed no row of a language (`not-observed`).
Completed test commands can be reused even when they placed no row. Interrupted commands are retried on the next
analysis, together with the evidence they already produced, and so are those whose run failed for the environment, as
the app's run is (`execution_cache.RETRIED`: a service that did not start, a step of the CI, a host nobody answered).
The step always plans, which runs nothing, and writes every observer's alternatives (`OFFERED`, `offered_of`) and
the base plan, what the project's declarations preselect (`BASE`, `base`, `base_of`); then it always runs
(`RUN_COMMANDS`, `picked`): what the person chose (`commands.chosen`, the `DEFAULT`), a choice the project no longer
offers being a `chosen_command_gone` gap, and each slot's preselection where they chose nothing yet. Only `none`,
which the person says before the analysis starts, turns it off: it runs nothing and says why (`skipped`).

Every plan also gets `declared` (`preparation.declared`): the hosts the project declares for its dependencies,
which the observer's preparation reaches beside the registries, as a CI does; a failed restore whose words name one
it could not reach is a `host_unreachable` gap naming the host and the files that declare it (`preparation.unreached`).
A declared host nobody decided (`egress`) stops the run before it starts, as an `approval_required` gap naming the files
(`egress.preflight`, `egress.declare`).

The services the project's CI starts beside its tests (the pre-map's `services`) start beside every container run
of an observer, with the variables its jobs give the tests (`services()`, `container.beside`), so no observer has
code of its own for them; a service that did not start, or a run that started none of them, is a gap naming the
service and its image (`service_unavailable`). The steps a CI job runs before the tests an observer runs (the
pre-map's `ci_steps`, `ci_steps()`) run at the end of each of its preparations, the services beside them; one that
fails is a `ci_step_failed` gap, one that cannot run a `ci_step_not_run` one. The exploration's run gets the same for
the tests of its apps' folders (`app.plan`'s `beside`).

After the observers the step starts the app the pre-map declares (`starts`) in the container and explores it in a headless
browser (`app.explore`, plan task 11): the controls it pressed are kept in `observed-controls.json` beside the manifest, for
the entry candidates (`observed_entries`) and the links (`flows._observed_entries`). Its starts are alternatives too
(`OFFERED` under `APP`), and only the folders picked start: with starts and none picked nothing starts and no gap says
so. It has its own record in `RUNS/app` and
is reused on the same snapshot; the step's result says it as `app`: `{state, apps, kept}`. A Python app on the desktop
surface starts under the call recorder (`app._window_recorded`): the calls it made until its window showed are joined
as the tests' are and saved as a run of their own (`code_graph.write_observed`, `run` `APP`), so neither erases the
other; each start's calls replace only those the same start gave, those of a start not run or whose recorder did not
answer stay (`app.startup`). Its run asks for hosts under
the name `APP` (`egress.asking`), as an observer's under its own. A project that declares no app,
no container engine, an app that did not start and an exploration that failed are gaps (`no_start_command`,
`explore_failed`, `build_failed`, `app_not_started`, ...), never silence.

Non-HTTP runtime frontiers (database queries, caches, queues, server-side HTTP clients) are not instrumented via
OpenTelemetry auto-instrumentation (`benchmarks/frontiers/README.md`, «Result»): measured on
Docker in Modal (`ap-urBkoEXkE43SBNwNqOYPqN`) on `js-vue-pnpm`, `py-fastapi-compose`, `node-pg-pnpm` and
`py-fastapi-active`, official OTel auto-instrumentation produced 0 new frontiers on the primary pair, 0/50 spans with
snapshot code locations (`code.filepath`/`code.lineno`) even on active DB/Redis/HTTP apps, omitted `db.sql.table` and
redacted Redis keys, shadowed `python_record.py` via its `sitecustomize.py`, polluted `javascript_record.js` callees
via monkey-patching, and weighed 70.9 MiB on Node. When an explored app runs beside configured or declared non-HTTP
services, `app.observe` emits the explicit gap `frontiers_not_observed` instead of staying silent.

See docs/architecture/steps/07-run-and-observe.md, sections "Mechanics" and "Explicit gaps and edge cases".
"""
from __future__ import annotations

import collections
import hashlib
import json
import posixpath
import re
import shlex
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import cache, wraps
from itertools import groupby
from pathlib import Path

from daodan.core import confinement, script_discovery, test_runners
from daodan.core.analysis_services import ControlObserver, Observer, check_apps, check_stages, checked_plan, observer_registry
from daodan.core.paths import is_dev_container_config

STEP = "run_and_observe"
APP = "app"  # the exploration of the started app, apart from the observers: its record is `RUNS/APP`
STAGES = "stages"  # the stages the CI builds by name (`runner.stage_tests`): its record is `RUNS/STAGES/STAGES.json`
RUNS = "dynamic-runs"  # beside the manifest: each observer's container record, logs and observation files
OFFERED = "offered.json"  # in RUNS: every observer's alternatives and the app's (`offered`), at every run of the step
BASE = "base.json"  # in RUNS: the base plan, what the project's declarations preselect (`base`), beside OFFERED
OBSERVED_STORES = "observed-stores.json"  # beside the manifest: runtime SQL and file events from test observers
EXAMPLES = 20
TESTS = ("ran", "timeout", "killed", "not_started", "no_tests")  # how a run's tests ended; the first three ran
RUN_COMMANDS = ("none", "preselected", "chosen")  # what `run` runs: nothing, each slot's preselection, the person's
DEFAULT = "chosen"  # what it runs when nobody says: the person's choice, each slot's preselection where there is none


def stopped(exit_code: int | None, seconds: int | None, limit: int) -> str | None:
    """How a run that was stopped ended, from its tests' exit code and the seconds they took: `timeout` at the
    limit (`timeout`'s own 124, or a KILL after it), `killed` before it (a KILL's 137: the container's memory
    limit, most often); None where nothing stopped it. An observer with no seconds cannot say a KILL came at the
    limit: its 137 is `killed`."""
    if exit_code == 124 or (exit_code == 137 and (seconds or 0) >= limit):
        return "timeout"
    return "killed" if exit_code == 137 else None


CODE_MARK = "DAODAN-CODE "


def capture_codes(codes: dict[str, str], log_text: str) -> None:
    """Record pre-masked `DAODAN-CODE <file> <value>` markers emitted by execute scripts."""
    for line in log_text.splitlines():
        if line.startswith(CODE_MARK):
            name, _, value = line[len(CODE_MARK):].partition(" ")
            if name:
                codes[name] = value


def read_code(path: Path, codes: dict[str, str] | None = None) -> str:
    """Return unmasked code value captured before private-value masking when present, else the on-disk file."""
    if codes and path.name in codes:
        return codes[path.name]
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
HEALTH = ("--health-cmd", "--health-interval", "--health-timeout", "--health-retries", "--health-start-period",
          "--health-start-interval")  # the options of a service passed to the engine: its health check
EXPRESSION = re.compile(r"\$\{\{.*?\}\}", re.S)  # GitHub's expressions, which Daodan does not evaluate
LOCAL = {"localhost", "127.0.0.1", "::1", "[::1]", "0.0.0.0"}  # the tests' own host, the pod's shared one
PORT = re.compile(r"\$\{\{\s*job\.services\.[\w-]+\.ports\[\s*['\"]?(\d+)['\"]?\s*\]\s*\}\}")  # but this one
KEYS = {"runs": {"root", "runner", "state"}, "sites": {"file", "line", "column", "name", "role", "callees"},
        "gaps": {"kind", "detail"}}  # what each item of a result holds


def malformed(result) -> str | None:
    """What an observer's result breaks of the contract (the module's docstring), None when it keeps it."""
    if not isinstance(result, dict) or result.get("state") not in ("ran", "gap", "failed"):
        return "its state is none of ran, gap, failed"
    if result["state"] != "ran":
        return None if result.get("cause") and result.get("remedy") else f"a {result['state']} without cause and remedy"
    for key, need in KEYS.items():
        items = result.get(key)
        if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
            return f"its {key} is not a list of entries"
        short = sorted({name for item in items for name in need - item.keys()})
        if short:
            return f"an entry of its {key} has no {', '.join(short)}"
    states = sorted({str(test["state"]) for test in result["runs"]} - set(TESTS))
    return f"a run's state is {', '.join(states)}, none of {', '.join(TESTS)}" if states else None


RECORD_BYTES = 256 * 2**20  # the most a recorder's file is read at: the project's processes write there too


def recorded(path: Path, errors: str = "strict") -> str:
    """The text of a file a recorder left in a run's output folder. The analysed project's own processes write
    in that folder, so the file is untrusted: one above `RECORD_BYTES` is a ValueError, as one that does not
    decode is, and a reader refuses both the same way."""
    with open(path, "rb") as file:
        data = file.read(RECORD_BYTES + 1)
    if len(data) > RECORD_BYTES:
        raise ValueError(f"{path} is larger than {RECORD_BYTES} bytes")
    return data.decode("utf-8", errors)


def decoded(text: str):
    """The JSON value of a recorder's text, a ValueError where it is none: one nested past what the parser
    descends is no recorder's either."""
    try:
        return json.loads(text)
    except RecursionError as error:
        raise ValueError("JSON nested too deep") from error


def _callee_formed(callee) -> bool:
    while True:
        if not (isinstance(callee, dict) and isinstance(callee.get("kind"), str) and isinstance(callee.get("name"), str)
                and all(isinstance(callee.get(key), (str, type(None))) for key in ("module", "package", "version"))):
            return False
        if callee["kind"] == "project" and not (
                isinstance(callee.get("file"), str) and type(callee.get("line")) is int
                and isinstance(callee.get("type"), str) and type(callee.get("column")) in (int, type(None))):
            return False
        if not callee.get("wraps"):
            return True
        callee = callee["wraps"]


def well_formed(site) -> bool:
    """Whether a site read from a recorder's file has the contract's shape (the module's docstring), with the
    types `join` relies on: one that has not is no observation, whoever wrote it."""
    return (isinstance(site, dict) and all(isinstance(site.get(key), str) for key in ("file", "name", "role"))
            and all(type(site.get(key)) is int for key in ("line", "column"))
            and isinstance(site.get("callees"), list) and all(_callee_formed(callee) for callee in site["callees"]))


def _safe_rel_path(value) -> bool:
    if not isinstance(value, str) or not value or value.startswith(("/", "\\")) or "\x00" in value:
        return False
    norm = posixpath.normpath(value.replace("\\", "/"))
    return norm not in (".", "..") and not norm.startswith("../")


def well_formed_protocol_event(item) -> bool:
    """Whether an untrusted recorder's runtime protocol event (`sql` or `file`) meets the schema."""
    if not isinstance(item, dict) or not _safe_rel_path(item.get("file")):
        return False
    line = item.get("line")
    if type(line) is not int or line < 1:
        return False
    kind = item.get("kind")
    if kind == "sql":
        sql_text = item.get("sql")
        return isinstance(sql_text, str) and 1 <= len(sql_text) <= 4096
    if kind == "file":
        return item.get("link") in ("scrive", "legge") and _safe_rel_path(item.get("target"))
    return False


def record_protocol_stores(
    manifest: Path, digest: str, analyzer: str, resolver_name: str, at: str, events: list[dict],
) -> None:
    """Persist one observer's runtime protocol events beside `manifest` bound to snapshot `digest`."""
    from daodan.core.run_store import _write_json_atomic

    dest = Path(manifest).with_name(OBSERVED_STORES)
    clean = []
    seen: set[str] = set()
    for item in events or ():
        if well_formed_protocol_event(item):
            key = json.dumps(item, sort_keys=True)
            if key not in seen:
                seen.add(key)
                clean.append(item)
    try:
        raw = json.loads(dest.read_text(encoding="utf-8"))
        observers = dict(raw["observers"]) if (
            isinstance(raw, dict) and raw.get("digest") == digest and isinstance(raw.get("observers"), dict)
        ) else {}
    except (OSError, ValueError, TypeError):
        observers = {}
    if clean:
        observers[analyzer] = {"resolver": resolver_name, "at": at, "events": clean}
    else:
        observers.pop(analyzer, None)
    if observers:
        from daodan.core import observed_entries, premap
        premap_record = premap.load_record(manifest)
        payload = {"digest": digest, "observers": observers}
        if premap_record is not None:
            payload["exploration_digest"] = observed_entries.exploration_digest(digest, premap_record)
        _write_json_atomic(dest, payload)
    else:
        dest.unlink(missing_ok=True)


PRECEDENCE = ("user", "assistant", "ci")  # who states a command (its `by`, else its `source`), the first wins
SOURCES = (*PRECEDENCE, "project", "convention")  # where a command comes from (`source`)


def rank(entry: dict) -> int:
    """Where a command stands in `PRECEDENCE`: one that names no one in it (a file of the project) comes after."""
    who = entry.get("by") or entry.get("source")
    return PRECEDENCE.index(who) if who in PRECEDENCE else len(PRECEDENCE)


def source(entry: dict) -> str:
    """Where a `tests` or `starts` entry, or a planned run, comes from, one of `SOURCES`: who stated it (`by`, from
    `commands.merged`), the CI (`source`), a file of the project (`declared_in`), else the tool's convention."""
    who = entry.get("by") or entry.get("source")
    return who if who in PRECEDENCE else "project" if entry.get("declared_in") else "convention"


def slot(entry: dict) -> tuple[str, str | None]:
    """The place a run or a `tests` entry fills: its folder, `.` the project's root (the pre-map names it `.` or the
    empty path), and its runner, or the build tool that runs the tests. A suite of cargo-nextest fills `cargo test`'s,
    which runs it (`dynamic.rust`). A build's wrapper fills its program's: `./mvnw test` and `mvn verify` are one build's."""
    runner = entry.get("runner") or entry.get("tool")
    if runner == test_runners.NEXTEST_RUNNER or test_runners.starts_nextest(entry.get("argv") or ()):
        runner = test_runners.RUST_RUNNER
    return posixpath.normpath(entry.get("root") or "."), test_runners.JVM_WRAPPERS.get(runner, runner)


def declared(record: dict, runner: str, root: str) -> dict | None:
    """The pre-map's `tests` entry that runs `runner` in `root` with its own words (`argv`), the first by
    `PRECEDENCE`; None where there is none, and the observer's convention runs."""
    found = [test for test in record.get("tests") or () if isinstance(test.get("argv"), list)
             and slot(test) == (posixpath.normpath(root or "."), runner)]
    return min(found, key=rank, default=None)


def arbitrary(record: dict) -> list[dict]:
    """The `tests` entries whose command (`argv`) starts no runner an observer declares (`RUNNERS`, `RUNNER`,
    `NOT_OBSERVED`): `./scripts/check.sh`. Daodan does not read such a command: it runs as written, under the recorder
    that enters it from its environment (`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/any-command`)."""
    # A restricted selection of observers must not turn a known runner into an arbitrary script.
    known = {name for module in _modules()
             for name in (*getattr(module, "RUNNERS", ()), *getattr(module, "NOT_OBSERVED", ()),
                          getattr(module, "RUNNER", None))}
    return [test for test in record.get("tests") or () if isinstance(test.get("argv"), list)
            and test.get("runner") and slot(test)[1] not in known]


def scripted(record: dict, roots) -> list[dict]:
    """The runs of an observer that records an arbitrary command, for the `arbitrary` entries of `roots`, the folders of
    its units, by exact folder as a start belongs to its module (`app.unit_root`): `{root, runner, argv, declared_in,
    script}`, the root as the observer names it. The runner is the entry's, so the run fills the entry's own slot: the
    tool's convention stays beside a command Daodan does not read."""
    from daodan.core import test_runners
    held = {posixpath.normpath(root or "."): root for root in roots}
    return [{"root": held[slot(test)[0]], "runner": test["runner"], "argv": list(test["argv"]),
             "declared_in": test.get("declared_in"), "script": True}
            for test in arbitrary(record)
            if slot(test)[0] in held and test["runner"] not in test_runners.UNOBSERVED_RUNNERS]


def offered(module, record: dict, files: list[str] = (), read=None, *, planner=None) -> list[dict]:
    """Every run the observer `module` could make, per slot and source: one `plan` per source of the record's `tests`,
    on that source's entries alone, and one on none for the tool's convention. An alternative is `{kind: "tests",
    root, runner, source, declared_in, argv}` (`argv` None where the run has none), with the `by`, `grade`,
    `proposed_by` and `author` of the entry it runs (`commands.merged`); the same run planned twice is one. With
    `module` None, the app's (`APP`): each of the record's `starts`, `{kind: "starts", root, source, declared_in, argv,
    mode, surface, port}` with the same four where stated, and the `reaches` of a surface `script_discovery.launchers`
    found (`app.stated`), its slot its folder. `deployed` is the port its Kubernetes manifests give one that declares
    none (`deployment.port`), `files` the paths of the files they mount and a person can supply."""
    from daodan.core.dynamic import deployment
    if module is None:  # a start is its own alternative: nothing to plan
        starts = {}
        for entry in record.get("starts") or ():
            one = {"kind": "starts", "root": slot(entry)[0], "source": source(entry),
                   "declared_in": entry.get("declared_in"),
                   "argv": list(entry["argv"]) if entry.get("argv") is not None else None, "mode": entry.get("mode"),
                   "surface": entry.get("surface"), "port": entry.get("port"),  # None: its module's (`app.surface`)
                   **{key: entry[key] for key in ("by", "grade", "proposed_by", "author", "written_by", "reaches")
                      if key in entry}}
            if deployed := deployment.port(record, entry):  # apart from `port`, which orders the starts of a folder
                one["deployed"] = dict(zip(("port", "declared_in"), deployed, strict=True))
            if files := [path for path in deployment.manual(record, entry)["files"] if not path.endswith("/")]:
                one["files"] = files
            starts.setdefault((one["root"], one["source"], one["declared_in"]), one)
        return list(starts.values())
    groups = collections.defaultdict(list)
    for test in record.get("tests") or ():
        groups[source(test)].append(test)
    found = {}
    for name in SOURCES:
        tests = [] if name == "convention" else groups.get(name)
        if tests is None:
            continue
        given = {**record, "tests": tests}
        planned = planner(given, files, read) if planner else checked_plan(module.plan(given, files, read))
        for run in planned["runs"]:
            entry = next((test for test in tests if test.get("declared_in")
                          and test["declared_in"] == run.get("declared_in") and slot(test) == slot(run)), {})
            root, runner = slot(run)
            argv = list(run["argv"]) if run.get("argv") is not None else None
            one = {"kind": "tests", "root": root, "runner": runner, "source": source({**run, **entry}),
                   "declared_in": run.get("declared_in"), "argv": argv,
                   **{key: entry[key] for key in ("by", "grade", "proposed_by", "author") if key in entry}}
            key = (root, runner, one["source"], one["declared_in"], None if argv is None else tuple(argv))
            found.setdefault(key, one)
    return list(found.values())


def _start_priority(entry: dict) -> tuple:
    """Ordering among `starts` of the same source: `start` before `dev`/`run`, native starts before container `image`
    starts, and among `image` starts those with a declared port and Compose service first. A Dev Container's command
    comes after: it is written for the environment that file builds, which Daodan does not bring up. A start its source
    states on a surface the step does not run (`app.ACTIVE`: a program for Windows) comes last; one Daodan infers
    (`reaches`) keeps its place, because `ui.json` can say otherwise (`app.stated`)."""
    from .app import ACTIVE
    mode = entry.get("mode")
    if entry.get("surface") not in (None, *ACTIVE) and not entry.get("reaches"):
        return (4, False, False)
    if is_dev_container_config(str(entry.get("declared_in") or "").rpartition(":")[0]):
        return (3, False, False)
    tier = 0 if mode in (None, "start") else 2 if mode == "image" else 1
    if tier != 2:
        return (tier, False, False)
    return (tier, entry.get("port") is None, "#services." not in str(entry.get("declared_in") or ""))


def command_slots(alternatives: list[dict]):
    """Keep simultaneous runs from one observer plan separate. Only the first in each source
    competes with the other sources' defaults. Starts are alternatives, CI stages independent."""
    from .runner import STAGE_RUNNER
    first = {}
    for one in alternatives:
        root, runner = slot(one)
        path, suite = one.get("declared_in"), None
        if one["kind"] == "starts":
            runner = None
        elif runner == STAGE_RUNNER:
            suite = json.dumps([path, one.get("argv")])
        elif path and first.setdefault((root, runner, one["source"]), path) != path:
            suite = path
        yield (one["kind"], root, runner, suite), one


def _defaults(slots) -> dict:
    """The first eligible alternative (or `starts` entry) per slot, by source and then start priority."""
    from daodan.core.commands import GRADES
    first = {}
    for key, one in sorted(slots, key=lambda pair: (SOURCES.index(source(pair[1])), _start_priority(pair[1]))):
        if one.get("grade") != GRADES["assistant"]:
            first.setdefault(key, one)
    return first


def preselected(alternatives: list[dict]) -> list[dict]:
    """One eligible alternative per slot. Proposals always require explicit selection."""
    return list(_defaults(command_slots(alternatives)).values())


def private_choice(choice: dict) -> bool:
    """Does the command request private file assignments or private process variables?"""
    return bool(choice.get("file_env")) or any(
        src == USER_ENV or (src or "").startswith(("dotenv:", JOB_ENV)) for src in (choice.get("env") or {}).values())


def _same(choice: dict, alternative: dict) -> bool:
    """Whether a choice (`commands.chosen`) names the alternative: its kind, slot, source and file; a start's slot
    is its folder, with no runner. A replacement at the same location cannot inherit private inputs."""
    from daodan.core.commands import GRADES
    from .runner import STAGE_RUNNER

    confirmed_proposal = (choice.get("source") == "assistant" and alternative.get("source") == "user"
                          and alternative.get("grade") == GRADES["user"]
                          and alternative.get("proposed_by") == "assistant"
                          and choice.get("argv") is not None)
    # A CI suite is named by its place in the file, which another suite can take when the file changes (C06.1).
    fixed_command = (confirmed_proposal or alternative.get("grade") == GRADES["assistant"]
                     or alternative.get("runner") == STAGE_RUNNER or alternative.get("source") == "ci"
                     or (private_choice(choice) and (choice.get("argv") is not None
                         or alternative.get("kind") == "tests" or alternative.get("source") == "user")))
    keys = ("kind", "root", *(("source",) if not confirmed_proposal else ()), "declared_in",
            *(("runner",) if alternative.get("kind") == "tests" else ()),
            *(("argv",) if fixed_command else ()))
    return all(choice.get(key) == alternative.get(key) for key in keys)


def passive_requested(entry: dict, choices: list[dict] | None) -> bool:
    """Only the locally approved choice for these precise words can request passive analysis: a process start's
    `argv`, an image start's declaration (`mode` "image", no `argv`: its Dockerfile or Compose service).
    Never read this permission from a start, a default, a proposal or a pilot's output."""
    from daodan.core.commands import GRADES
    image = entry.get("argv") is None and entry.get("mode") == "image" and bool(entry.get("image"))
    if not (entry.get("argv") or image) or entry.get("grade") == GRADES["assistant"] or source(entry) == "assistant":
        return False
    named = {**entry, "kind": "starts", "root": slot(entry)[0], "source": source(entry)}
    starts = [c for c in choices or () if c.get("kind") == "starts" and c.get("root") == named["root"]]
    return (len(starts) == 1 and starts[0].get("passive_scan") is True
            and starts[0].get("argv") == entry["argv"] and (not image or starts[0].get("mode") == "image")
            and _same(starts[0], named))


def picked(alternatives: list[dict], choices: list[dict] | None) -> list[dict]:
    """The alternatives that run, one per slot at most: each slot's preselection where `choices` is None, else the
    ones the person chose; a slot they left out, or chose none for (`source` None), runs nothing."""
    if choices is None:
        return preselected(alternatives)
    found = {}
    for key, one in command_slots(alternatives):
        if any(_same(choice, one) for choice in choices):
            found.setdefault(key, one)
    return list(found.values())


def _run_key(run: dict) -> tuple:
    """A CI matrix can give distinct arguments to the same runner at the same declaration."""
    argv = run.get("argv")
    return slot(run), run.get("declared_in"), tuple(argv) if argv is not None else None


def unplanned(picks: list[dict], planned: dict) -> list[dict]:
    """A `not_planned` gap for each pick the observer's combined plan holds no run of and says nothing about: it does
    not run (two suites planned together, one absorbed by the other)."""
    held = {_run_key(run) for run in planned["runs"]}
    said = {gap.get("path") for gap in planned["gaps"]} - {None}
    return [{"kind": "not_planned", "path": one.get("declared_in"), "root": slot(one)[0], "runner": slot(one)[1],
             "detail": f"{slot(one)[0]} ({slot(one)[1]}, {one.get('declared_in') or 'the convention'}): chosen to run, "
                       "and the observer's plan of the chosen commands together holds no run of it: it does not run"}
            for one in picks if _run_key(one) not in held and one.get("declared_in") not in said]


def all_commands(offered: dict, overrides: list[dict]) -> list[dict]:
    """Complete an explicit Yes with every eligible slot. Never extend a saved approval on replay. The port a start
    declares is not one the person gave: only an override has it."""
    alternatives = [one for group in offered.values() for one in group]
    slots = list(command_slots(alternatives))
    chosen = {key: {name: value for name, value in one.items() if name != "port"} for key, one in _defaults(slots).items()}
    for choice in overrides:
        key = next((key for key, one in slots if _same(choice, one)), None)
        if key is None:
            raise ValueError("the command is no longer offered, refresh the list")
        chosen[key] = choice
    return list(chosen.values())


def _planned(record: dict, alternatives: list[dict], picks: list[dict]) -> dict:
    """`record` with, in each slot, the `tests` entry of one alternative alone: the one picked, else the preselected
    one, so the plan, and the key of its cache (`execution_cache.key`), stays the same when a slot is picked or left.
    An entry that is no alternative's stays, with the gaps it gives, except an unchosen `proposto` proposal."""
    from daodan.core.commands import GRADES
    slots = list(command_slots(alternatives))
    kept = _defaults(slots)
    selected = {id(one) for one in picks}
    kept.update((key, one) for key, one in slots if id(one) in selected)

    def identity(test):
        return slot(test), source(test), test.get("declared_in")

    kept_ids = {identity(one) for one in kept.values()}
    omitted = {identity(one) for one in alternatives} - kept_ids
    return {**record, "tests": [test for test in record.get("tests") or ()
                                if identity(test) not in omitted
                                and (test.get("grade") != GRADES["assistant"] or identity(test) in kept_ids)]}


def offered_of(manifest: Path) -> dict[str, list[dict]]:
    """The alternatives of each observer the last step offered, and the app's starts under `APP` (`OFFERED`,
    `{observer: [alternative]}`); empty where
    it wrote none or the file cannot be read."""
    try:
        held = json.loads((Path(manifest).parent / RUNS / OFFERED).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return held if isinstance(held, dict) else {}


def base_of(manifest: Path) -> dict | None:
    """The base plan the last step wrote (`BASE`, `base`): None where it wrote none or the file cannot be read."""
    try:
        held = json.loads((Path(manifest).parent / RUNS / BASE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return held if isinstance(held, dict) else None


def base_for(manifest: Path, record: dict | None = None) -> dict:
    """The base plan of `manifest` (`base`), computed from the snapshot's static graphs and declarations without
    running any command: the `{revision, plan}` that `run` writes to `BASE`."""
    from daodan.core import engine_pass, premap
    from daodan.core import resolve_edges as rx
    from daodan.core.pipeline import plan as planning
    from daodan.core.script_discovery import launchers
    from daodan.core.snapshot_store import open_snapshot

    manifest = Path(manifest).resolve()
    record = launchers.surfaces(manifest, premap.current(manifest) if record is None else record)
    found: dict[str, list[dict]] = {}
    with open_snapshot(manifest) as store:
        raw = Path(store["root"]).resolve()
        root = raw.parent if raw.is_file() else raw
        _, paths, _ = rx.verify_sources(store)
        files = sorted(
            path.resolve().relative_to(root).as_posix()
            for path in paths.values()
            if path.resolve().is_relative_to(root)
        )
        _, _, _, binding, stale, _ = engine_pass._status_inventory(manifest, rx.default_edge_store(manifest))
        entries = (binding or {}).get("languages") or {} if stale is None else {}
        obsolete = engine_pass.superseded_languages(entries, manifest=manifest)
        graphs = {language for language, entry in entries.items()
                  if language not in obsolete and (entry.get("state") == "fresh"
                      or (entry.get("state") == "partial" and entry.get("reason")))}
        layout = planning.plan(planning.stored(store))

        def read(rel: str) -> str:
            try:
                return (root / rel).read_text(encoding="utf-8", errors="replace")
            except OSError:
                return ""

        by_entry = observer_registry(observers())
        for node in layout["nodes"]:
            if node["step"] == STEP and any(language in graphs for language in node["on"]["languages"]):
                module = by_entry[node["adapter"]]
                try:
                    found[module.NAME] = offered(module, record, files, read)
                except Exception:  # noqa: BLE001 - as `run` treats an observer that fails to plan
                    found[module.NAME] = []
    found[APP] = offered(None, record)
    found[STAGES] = stage_alternatives(record)
    return base(record, found)


def stage_alternatives(record: dict) -> list[dict]:
    """The Dockerfile test stages that can be chosen even without a language observer."""
    from .runner import stage_entries

    alternatives = []
    for test in stage_entries(record):
        image = test["image"]
        argv = ["docker", "build", "--file", image["dockerfile"]]
        if target := image.get("target"):
            argv.extend(("--target", target))
        argv.append(image.get("context") or ".")
        alternatives.append({"kind": "tests", "root": slot(test)[0], "runner": test["runner"], "source": source(test),
                             "declared_in": test.get("declared_in"), "argv": argv})
    return alternatives


def base(record: dict, found: dict[str, list[dict]]) -> dict:
    """The base plan, `{revision, plan}`: what each slot of `found` (`OFFERED`) preselects (`preselected`) from the
    project's declarations alone, as the items of a plan of the model (`module_commands.item`), which is compared with
    it. The person's commands (`commands.merged`: `declared_in` the project file) are left out, so that stating one,
    choosing or a model's answer never moves it: `merged` puts them before the project's entries and removes none, and
    `offered` plans each source apart, so the other alternatives stay as they are, if not always in the same order:
    the tests are taken by their content. A test the project declares has the words of its FOUND fact
    (`module_commands._found`), as a model's item that names the fact has, never the observer's; a tool's convention
    has the observer's, and says so in `why`. A test comes after the CI steps its job runs before it (`ci_steps`), in
    its folder: a step with APT packages is a packages item, and a ci_step too where its text runs more than the `:`
    that stands for the installation (`system_packages.extract`), as Kiri runs it; any other step a ci_step. A start
    that needs a build comes after the build `app.plan` runs first (`app.build_of`). By folder, then in
    `module_commands.TYPES`' order; the same item once. `revision` is the identity of the whole plan
    (`module_commands.identity`, as `check`'s): a place that moves moves it."""
    from daodan.core import commands
    from daodan.core.delegated_tasks import module_commands
    from daodan.core.premap import shell
    from . import app
    item = module_commands.item

    def declared(entries) -> list[dict]:
        return [one for one in entries or () if one.get("declared_in") != commands.FILE]

    facts = [fact for fact in module_commands._found(record).values() if fact["kind"] == "tests"]
    plan = []
    tests = [one for name, alternatives in found.items() if name != APP for one in preselected(declared(alternatives))]
    for one in sorted(tests, key=lambda one: json.dumps([one["root"], one["runner"], one["declared_in"], one["argv"]])):
        for step in ci_steps(record, [one])["steps"]:
            if step.get("packages"):
                plan.append(item("packages", one["root"], names=step["packages"], declared_in=step["declared_in"]))
            said = shell.commands(step.get("run") or "")
            if not step.get("packages") or said is None or any(words != [":"] for _, words in said):
                plan.append(item("ci_step", one["root"], declared_in=step["declared_in"], has=step.get("run")))
        fact = next((fact for fact in facts if one["declared_in"] and fact.get("declared_in") == one["declared_in"]
                     and slot(fact) == slot(one)), None)
        plan.append(item("test", one["root"], argv=one["argv"] if fact is None else fact["argv"],
                         runner=(fact or one).get("runner") or one["runner"],
                         declared_in=one["declared_in"],
                         why=None if one["declared_in"] else f"the {one['runner']} convention"))
    own = {**record, "starts": declared(record.get("starts")), "builds": declared(record.get("builds"))}
    for root, entry in app._picked(own, preselected(declared(found.get(APP)))).items():
        folder = slot(entry)[0]
        if entry.get("needs_build") and (build := app.build_of(own, entry, root)):
            plan.append(item("command", folder, argv=build.get("argv"), declared_in=build.get("declared_in"),
                             mode=build.get("mode")))
        plan.append(item("start", folder, argv=entry.get("argv"), surface=entry.get("surface"), port=entry.get("port"),
                         declared_in=entry.get("declared_in"), mode=entry.get("mode"),
                         needs_build=entry.get("needs_build") or None))
    once, order = {}, list(module_commands.TYPES)
    for one in plan:
        once.setdefault(one["id"], one)
    plan = sorted(once.values(), key=lambda one: (one["root"], order.index(one["type"])))
    return {"revision": module_commands.identity(plan), "plan": plan}


def arguments(argv: list[str], runner: str) -> list[str]:
    """The words of a command after the runner it starts (`pytest -m integration`: `-m integration`)."""
    return list(argv[len(runner.split()):])


def observers() -> list[Observer]:
    """Every module of this package that declares itself an observer, by its entry's name."""
    return list(_modules())


@cache
def _modules() -> tuple[Observer, ...]:
    import importlib
    import pkgutil
    found = []
    for item in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f"{__name__}.{item.name}")
        if hasattr(module, "NAME"):
            found.append(module)
    return tuple(sorted(observer_registry(found).values(), key=lambda module: module.NAME))


def resolver(observer: Observer) -> str:
    """The resolver of an observer's rows, named as an analyzer's: the recorder and its version."""
    return f"{observer.NAME}@{observer.VERSION}"


def _declared(snapshot, rel: str, line: int, column: int | None, name: str) -> str | None:
    """The snapshot's declaration at a function's line from 1 and byte column; with no column (a callee a
    recorder gives without one), the only one of that name on that line."""
    if column is not None:
        return snapshot.function_at(rel, line, column)
    found = snapshot.connection.execute(
        "SELECT id FROM sem_declarations WHERE file = ? AND l0 = ? AND name = ? AND kind IN ('function','method',"
        "'class')", (rel, line, name)).fetchall()
    return found[0][0] if len(found) == 1 else None


def _end(snapshot, callee: dict, external) -> dict:
    """The end a callee is: the project function it wraps when it is a wrapper, a declaration of the snapshot
    (`project-callable`), a project callable the snapshot does not declare (`project-value`), or an external."""
    inner, depth = callee, 0
    while inner.get("wraps"):
        inner, depth = inner["wraps"], depth + 1
    chain, detail = [], ""
    if depth and inner["kind"] == "project":
        chain, detail = ["wraps"] * depth, f"through {callee.get('file') or callee.get('module')}::{callee['name']}"
        callee = inner
    if callee["kind"] != "project":
        package = external(callee)
        return {"verdict": "external", "target_id": None, "external": package, "chain": chain, "detail": detail,
                "symbol": f"{package['manager']} {package['package']} {package['version']} "
                          f"{callee.get('module')}.{callee['name']}"}
    rel = snapshot.rel.get(callee["file"], callee["file"])
    target = _declared(snapshot, rel, callee["line"] + 1, callee.get("column"), callee["name"])
    target = snapshot.constructs.get(target, target)
    return {"verdict": "project-callable" if target else "project-value", "target_id": target, "external": None,
            "symbol": f"{callee['file']}::{callee['name']}", "chain": chain,
            "detail": detail or ("" if target else f"{callee['type']} without a declaration in the snapshot")}


def _index_sites(snapshot, recordings, languages):
    """Group each owner's sites by language, file and byte position before scanning references."""
    positions = {}
    for owner, sites in recordings:
        for site in sites:
            rel = snapshot.rel.get(site["file"])
            language = snapshot.languages.get(rel)
            if language in languages:
                key = (site["line"] + 1, site["column"])
                by_file = positions.setdefault(language, {}).setdefault(rel, {})
                by_file.setdefault(key, {}).setdefault(owner, []).append(site)
    return positions


def _references_at(snapshot, language, at, called=None):
    """Hash join by call position. Keep the snapshot's reference order and each recording's own callees."""
    for identity, rel, kind, _, _, span, parts, _ in snapshot.references(language):
        if called is not None and kind == "call":
            called.add(rel)
        if rel not in at:
            continue
        position = snapshot.callee(rel, span, parts)
        if position is None and parts:
            continue
        name = parts[-1] if parts else ""
        for owner, sites in at[rel].get(position or span[:2], {}).items():
            found = [site for site in sites if site["name"] == name and
                     ((position is not None and kind == "read") or site["role"] == "call")]
            if found:
                yield owner, identity, rel, kind, span, name, found


def _destinations(snapshot, observer, found):
    callees = {json.dumps(callee, sort_keys=True): callee
               for site in found for callee in site["callees"] if not callee.get("mock")}
    return list({(end["verdict"], end["target_id"], end["symbol"], tuple(end["chain"])): end
                 for end in (_end(snapshot, callee, observer.external) for callee in callees.values())}.values())


def control_calls(snapshot, observer: ControlObserver, controls: list[dict]) -> dict[int, list[dict]]:
    """One lookup per language with server evidence. Only the pressed control owns its interval."""
    recordings = enumerate(observer.control_sites(control) for control in controls)
    positions = _index_sites(snapshot, recordings, observer.LANGUAGES)
    if not positions:
        return {}
    callers = dict(snapshot.connection.execute("SELECT id, caller FROM sem_references"))
    rows = collections.defaultdict(list)
    for language, at in positions.items():
        for number, identity, rel, _, span, _, found in _references_at(snapshot, language, at):
            for end in _destinations(snapshot, observer, found):
                rows[number].append({"reference_id": identity, "file": rel, "l0": span[0], "caller": callers[identity],
                                     "resolver": resolver(observer), "verdict": end["verdict"],
                                     "target_id": end["target_id"], "symbol": end["symbol"]})
    return rows


def join(snapshot, language: str, sites: list[dict], edges: list[dict], observer) -> tuple[list[dict], dict]:
    """The observed rows of `language` and what the join says of itself.

    A site answers the reference whose callee name is at the same place (file, line, byte column) with the same
    name: a call reference takes the sites reached as calls, a read any (a property runs on a read); a reference
    with a computed callee takes the call site that starts where it does. Each callee is an end (`_end`), one row
    per end; a mock is no destination. Against the proven rows of the same reference in `edges` (the static
    ones, `confirmed`): an observed end among the proven targets agrees (`wider` when the run saw others too); a
    proven target with no observed end among them, or a proven external where the run reached the project, is a
    conflict, counted with examples and marked on the rows, which are saved all the same: neither side is chosen.

    The facts: `recorded` sites of the language's files, `placed` on a reference and `unjoined` by role (implicit
    calls the snapshot lists no reference for), `joined` references, `agree`, `wider`, `mocked`, `conflicts`
    and `files`, the ones a run executed against the ones with calls that none did.
    """
    from daodan.core import semantic_store
    from daodan.core.edge_store import OBSERVED
    name = resolver(observer)
    at = _index_sites(snapshot, [(None, sites)], (language,)).get(language, {})
    proven = collections.defaultdict(list)
    for edge in edges:
        if edge.get("reference_id") is not None and edge["confidence"] == "confirmed":
            proven[edge["reference_id"]].append(edge)
    callers = dict(snapshot.connection.execute("SELECT id, caller FROM sem_references"))
    rows, placed, called = [], set(), set()
    counts, conflicts = collections.Counter(), []
    for _, identity, rel, kind, span, callee_name, found in _references_at(snapshot, language, at, called):
        placed.update(id(site) for site in found)
        ends = _destinations(snapshot, observer, found)
        if not ends:
            counts["mocked"] += 1
            continue
        counts["joined"] += 1
        targets = {row["target_id"] for row in proven[identity] if row["verdict"] == "project-callable"}
        packages = {(row.get("external") or {}).get("package") or "external"
                    for row in proven[identity] if row["verdict"] == "external"}
        reached = {end["target_id"] for end in ends if end["verdict"] == "project-callable"}
        checkout_rel = snapshot.checkout.get(rel, rel)
        # A test double defined inside a test file and monkeypatched into non-test product code during a test run
        # does not refute the static analyzer's proven product destination.
        test_double = (not semantic_store._is_test_path(checkout_rel)
                       and all(end["verdict"] != "external"
                               and semantic_store._is_test_path((end["target_id"] or end["symbol"]).split("::", 1)[0])
                               for end in ends))
        conflict = not test_double and (
            bool(targets and not targets & reached)
            or bool(not targets and packages and any(end["verdict"] != "external" for end in ends))
        )
        if conflict:
            site = f"{snapshot.checkout.get(rel, rel)}:{span[0]} {callee_name}".rstrip()
            conflicts.append({"site": site, "proven": sorted(targets) or sorted(packages),
                              "observed": sorted(end["target_id"] or end["symbol"] for end in ends)})
        elif targets:
            counts["wider" if reached - targets else "agree"] += 1
        elif packages:
            counts["agree"] += 1
        place = {"reference_id": identity, "file": rel, "language": language, "kind": kind,
                 "caller": callers[identity], "l0": span[0], "c0": span[1], "resolver": name, "confidence": OBSERVED}
        rows += [{**place, "verdict": end["verdict"], "target_id": end["target_id"], "symbol": end["symbol"],
                  "external": end["external"], "payload": {"chain": end["chain"], "detail": end["detail"],
                                                           **({"conflict": True} if conflict else {})}}
                 for end in ends]
    recorded = [site for positions in at.values() for group in positions.values() for site in group[None]]
    executed = at.keys()
    facts = {"recorded": len(recorded), "placed": len(placed), "joined": counts["joined"],
             "unjoined": dict(sorted(collections.Counter(site["role"] for site in recorded
                                                         if id(site) not in placed).items())),
             "agree": counts["agree"], "wider": counts["wider"], "mocked": counts["mocked"],
             "conflicts": {"count": len(conflicts), "examples": conflicts[:EXAMPLES]},
             "files": {"executed": len(executed),
                       "not_executed": sorted(snapshot.checkout.get(rel, rel) for rel in called - executed)}}
    return rows, facts


def _given(value) -> str | None:
    """A value as GitHub gives it to a process (`true`, `5432`); a service's port where an expression names one,
    since beside the tests a service answers on its own ports; None where the CI computes the value otherwise."""
    text = "" if value is None else json.dumps(value) if isinstance(value, bool) else str(value)
    text = PORT.sub(lambda match: match.group(1), text)
    return None if EXPRESSION.search(text) else text


def _health(options) -> tuple[list[str], str]:
    """The health check among a service's options, as `create` takes it, and the other options, as written."""
    try:
        words = iter(shlex.split(str(options or "")))
    except ValueError:
        return [], str(options)
    kept, other = [], []
    for word in words:
        flag, equal, value = word.partition("=")
        if flag in HEALTH:
            kept += [flag, value if equal else next(words, "")]
        elif word == "--no-healthcheck":
            kept.append(word)
        else:
            other.append(word)
    return kept, shlex.join(other)


def _healthcheck(check) -> list[str]:
    """A Compose service's `healthcheck` as `create` takes it: `CMD-SHELL`'s line, or `CMD`'s words as one line
    (the engine runs `--health-cmd` with the image's shell), its times and retries; off where Compose disables it."""
    if not isinstance(check, dict) or not check:
        return []
    test = check.get("test") or []
    if check.get("disable") or test[:1] == ["NONE"]:
        return ["--no-healthcheck"]
    line = test[1] if test[:1] == ["CMD-SHELL"] and len(test) > 1 else shlex.join(test[1:]) if test[:1] == ["CMD"] \
        else ""
    return [*(("--health-cmd", line) if line else ()),
            *(item for key, flag in (("interval", "--health-interval"), ("timeout", "--health-timeout"),
                                     ("retries", "--health-retries"), ("start_period", "--health-start-period"),
                                     ("start_interval", "--health-start-interval"))
              if check.get(key) is not None for item in (flag, str(check[key])))]


def compose_build(image: dict, record: dict) -> dict:
    """A Compose service's image with BuildKit's reading of its build (`docker_builds`, `declared_in`
    `<file>#services.<name>.build`), which resolves a Dockerfile or context a tracked .env file names: Compose's model
    gives how it runs, BuildKit's how it builds."""
    if not (image.get("compose_service") and image.get("compose_file")):
        return image
    declared = f"{image['compose_file']}#services.{image['compose_service']}.build"
    built = next((b for b in record.get("docker_builds") or () if b.get("declared_in") == declared), None)
    if built is None:
        return image
    dotenv = {**(image.get("dotenv") or {}), **(built.get("dotenv") or {})}
    # A CI invocation may override paths, build args or targets. Keep its explicit choices.
    paths = {key: built[key] for key in ("dockerfile", "context") if built.get(key) and
             (not image.get(key) or "${" in image[key])}
    return {**image, **paths, **({"dotenv": dotenv} if dotenv else {})}


def services(record: dict) -> dict:
    """What the project's CI starts beside its tests, from the pre-map's `services` (GitHub Actions' service
    containers, GitLab's services, those Compose starts for a step), as `container.beside` takes it: `services`,
    each `{name, image, host, env, args, command}`, with `aliases`, `wait`, `after` (Compose's `depends_on`) and
    `dotenv` (the tracked .env file of each `${NAME}` it holds, whose value the run puts in place: `container.filled`)
    where the fact has them and `files`, `[source in the project, target]` of its bind mounts inside it; `env`, the
    variables the jobs that declare them give their steps, for the tests, without those the fact says the CI
    computes (`computed`); `gaps`, what cannot run as declared, each naming the service, its image and its
    declaration (`path`): `service_unavailable` for one that does not start (an image the CI computes,
    an unresolved build, a second definition of a name), `service_incomplete` for one that
    starts without part of what its job declares (a port mapped to another, volumes, bind mounts outside the
    project, options other than its health check, Compose keys no option applies, variables the CI computes or two
    jobs set apart)."""
    from daodan.core import container

    planned, env, gaps, jobs, first, apart = [], {}, [], set(), {}, set()
    facts = record.get("services") or []
    dependencies = {name for fact in facts for name in fact.get("after") or ()}
    for entry in sorted(facts, key=lambda item: item["declared_in"]):
        name, image, path = entry["name"], entry["image"], entry["declared_in"]
        notes, job, computed = [], path.split(".services.", 1)[0], set(entry.get("computed") or ())
        for key, value in (entry.get("job_env") or {}).items() if job not in jobs else ():
            text = None if key in computed else _given(value)
            if text is None:
                notes.append(f"the tests do not get {key}, which the CI computes ({value})")
            elif key in env and env[key] != text:
                notes.append(f"the tests get no {key}: its job gives them {text}, another job {env.pop(key)}")
                apart.add(key)
            elif key not in apart:
                env[key] = text
        jobs.add(job)

        def gap(kind: str, said: list[str]) -> None:
            gaps.append({"kind": kind, "name": name, "image": image, "path": path,
                         "detail": f"{name} ({image}), {path}: {'; '.join(said)}"})

        build = entry.get("build")
        if build and not isinstance(build, dict):
            gap("service_unavailable", [f"Compose builds its image from {build} but the build model is missing", *notes])
            continue
        if build:
            image = image or f"build:{build['context']}"
        # an expression, or a GitLab variable the CI defines; a tracked .env file's `${NAME}` the run fills (`filled`)
        held = container.MARKER.sub(lambda found: "" if found.group(1) in (entry.get("dotenv") or {}) else
                                    found.group(), image)
        if not build and (EXPRESSION.search(image) or "$" in held):
            gap("service_unavailable", ["the CI computes its image, which Daodan does not evaluate: it does not "
                                        "start", *notes])
            continue
        given = {key: None if key in computed else _given(value) for key, value in (entry.get("env") or {}).items()}
        notes[:0] = [f"it does not get {key}, which the CI computes ({entry['env'][key]})"
                     for key, value in given.items() if value is None]
        for port in entry.get("ports") or ():
            mapped = str(port).split("/")[0].split(":")
            if len(mapped) > 1 and mapped[-2] != mapped[-1]:
                notes.append(f"its job maps port {mapped[-2]} to its port {mapped[-1]}: beside the tests it answers "
                             f"on {mapped[-1]}")
        if entry.get("volumes"):
            notes.append("its volumes are not mounted: " + ", ".join(map(str, entry["volumes"])))
        binds = [(str(bind), *str(bind).split(":")[:2]) for bind in entry.get("binds") or ()]
        outside = [bind for bind, source, _ in binds if posixpath.isabs(source) or source.split("/")[0] == ".."]
        if outside:
            notes.append("its bind mounts outside the project are not mounted: " + ", ".join(outside))
        files = [[posixpath.normpath(source), target] for bind, source, target in binds if bind not in outside]
        args, other = _health(entry.get("options"))
        args += _healthcheck(entry.get("healthcheck"))
        if other:
            notes.append(f"options passed to no engine (only the health check is): {other}")
        if entry.get("ignored"):
            notes.append(f"its Compose keys apply to no engine here: {', '.join(entry['ignored'])}")
        # GitHub writes a command and an entrypoint as one string each, GitLab as lists: the engine takes one
        # program as the entrypoint, the rest of the list before the command
        entry_point = entry.get("entrypoint")
        entry_point = [str(word) for word in entry_point] if isinstance(entry_point, list) else \
            [str(entry_point)] if entry_point else []
        command = entry.get("command")
        command = [str(word) for word in command] if isinstance(command, list) else \
            shlex.split(str(command)) if command else []
        # A local build changes the image source. All siblings get only their declared environment.
        spec = {"name": name, "image": image, "host": entry.get("host") or "localhost",
                **({"build": compose_build(build, record)} if build else {}),
                **({"aliases": list(entry.get("aliases") or [name])}
                   if entry.get("aliases") or build or name in dependencies else {}),
                "env": {key: value for key, value in given.items() if value is not None},
                "args": [*args, *(("--entrypoint", entry_point[0]) if entry_point else ())],
                "command": [*entry_point[1:], *command], **({"wait": entry["wait"]} if entry.get("wait") else {}),
                **({"after": dict(entry["after"])} if entry.get("after") else {}), **({"files": files} if files else {}),
                **({"optional_after": entry["optional_after"]} if entry.get("optional_after") else {}),
                **({"dotenv": dict(entry["dotenv"])} if entry.get("dotenv") else {})}
        if name in first and first[name][0] != spec:
            gap("service_unavailable", [f"the service of {first[name][1]} has its name and starts: this one does "
                                        "not"])
            if notes:
                gap("service_incomplete", notes)
            continue
        if name not in first:
            first[name] = (spec, path)
            planned.append(spec)
        if notes:
            gap("service_incomplete", notes)
    return {"services": planned, "env": env, "gaps": gaps}


def _unanswered(gap: dict, facts: list[dict]) -> dict:
    """An observer's `services_unreachable` `gap` with the local addresses of its `addresses` (the tests' localhost,
    a service's name or alias) no service the CI declares answers at: beside the tests each answers on its
    container's ports (`facts`, the pre-map's `services`); nothing is said when one declares none of its ports."""
    ports = {item["name"]: [str(port).split("/")[0].split(":")[-1] for port in item.get("ports") or ()]
             for item in facts}
    if not all(ports.values()):
        return gap
    hosts = LOCAL | {name for item in facts for name in (item.get("host"), item["name"], *(item.get("aliases") or ()))}
    answered = {port for each in ports.values() for port in each}
    unanswered = [address for address in gap.get("addresses") or () for host, _, port in [address.rpartition(":")]
                  if host.lower() in hosts and port and port not in answered]
    if not unanswered:
        return gap
    said = ", ".join(f"{name} on {', '.join(each)}" for name, each in ports.items()) or "it declares none"
    return {**gap, "detail": f"{gap['detail']}; no service the project's CI declares answers at "
                             f"{', '.join(unanswered)} ({said})"}


def _service_paths(record: dict) -> dict[str, str]:
    """Where the project's CI declares each service of the pre-map's `services` first, by its name."""
    paths: dict[str, str] = {}
    for item in sorted(record.get("services") or [], key=lambda item: item["declared_in"]):
        paths.setdefault(item["name"], item["declared_in"])
    return paths


def _service_gaps(started: list[dict], planned: list[dict], paths: dict, entry: str, ran: str = "the tests") \
        -> list[dict]:
    """The gaps of the services of an observer that ran (or of the exploration, `ran` the app): one that did not start
    in one of its container runs (`started`, `container.Said.services`), once per cause; every one when its runs
    started none."""
    def gap(name: str, image: str, said: str) -> dict:
        return {"kind": "service_unavailable", "name": name, "image": image, "path": paths.get(name),
                "detail": f"{name} ({image}), {paths.get(name)}: {said}; {ran} ran without it"}

    if not started:
        return [gap(service["name"], service["image"], f"{entry} starts no service") for service in planned]
    failed = dict.fromkeys((row["name"], row["image"], row.get("cause")) for row in started
                           if row.get("outcome") != "ready")
    return [gap(name, image, f"it did not start: {cause}") for name, image, cause in failed]


def _runnable_step(item: dict) -> dict:
    """No proposal metadata or CI expressions are part of the command sent to Kiri. The packages a configure lacked are
    one installation for every folder of its build, so its starts share a run."""
    step = {key: item[key] for key in ("declared_in", "name", "cwd", "run", "env", "shell", "packages")
            if item.get(key)}
    return {**step, "declared_in": item["site"], "cwd": "."} if item.get("needed") else step


def needed_steps(record: dict) -> list[dict]:
    """The installations of the packages a configure lacked (`system_packages.lacked`), as Kiri runs them."""
    return [_runnable_step(item) for item in record.get("ci_steps") or () if item.get("needed")]


def ci_steps(record: dict, runs: list[dict]) -> dict:
    """The steps the project's CI jobs run before the tests of `runs` (the pre-map's `ci_steps` whose `tests` is a
    run's `declared_in`), as `container.beside` takes them, once each and in each job's order: `steps`, each
    `{declared_in, cwd, run}` with `name`, `env` and `shell` where the fact has them; `env`, the variables their
    test steps (`test`) give the tests, as the CI gives its runner, for every run of the observer; `gaps`, a
    `ci_step_not_run` for one the fact gives a `cause`, a `ci_step_incomplete` for a test step whose variables
    the tests do not all get (one the CI or the shell computes, one two test steps give apart), a `tests_not_in_ci`
    for a run no fact names where the CI's jobs run other tests of the project."""
    wanted = {run.get("declared_in") for run in runs} - {None}
    ran = sorted({item["tests"] for item in record.get("ci_steps") or () if item.get("tests")})
    gaps = [{"kind": "tests_not_in_ci", "path": tests,
             "detail": f"{tests}: no workflow Daodan reads runs these tests (its CI runs {', '.join(ran)}): a failure "
                       "of theirs is one the project's CI never sees"} for tests in sorted(wanted) if ran
            and tests not in ran]

    steps, seen, env, apart = [], set(), {}, set()
    linked = (item for item in record.get("ci_steps") or () if item.get("tests") in wanted and not item.get("optional"))
    for item in sorted(linked, key=_step_order):
        # One line of the CI may install before its tests, lose an install and run them: a step, a gap and the tests.
        identity = item["declared_in"], bool(item.get("test")), bool(item.get("cause"))
        if identity in seen:
            continue
        seen.add(identity)
        if item.get("test"):
            notes, computed = [], set(item.get("computed") or ())
            for key, value in (item.get("env") or {}).items():
                text = None if key in computed else _given(value)
                if text is None:
                    notes.append(f"the tests do not get {key}, which the CI or the shell computes ({value})")
                elif key in env and env[key] != text:
                    notes.append(f"the tests get no {key}: this step gives them {text}, another {env.pop(key)}")
                    apart.add(key)
                elif key not in apart:
                    env[key] = text
            if notes:
                gaps.append({"kind": "ci_step_incomplete", "path": item["declared_in"],
                             "detail": f"{item['declared_in']}: {'; '.join(notes)}"})
        elif item.get("cause"):
            name = f" ({item['name']})" if item.get("name") else ""
            gaps.append({"kind": "ci_step_not_run", "path": item["declared_in"],
                         "detail": f"{item['declared_in']}{name}: {item['cause']}: it does not run before the tests"})
        else:
            steps.append(_runnable_step(item))
    return {"steps": steps, "gaps": gaps, "env": env}


USER_ENV = "user"  # source id for a user-written variable value (stored only in local user cache, never in `.daodan`)
JOB_ENV = "ci-job:"  # unbound CI settings are private, per-variable selections for tests only


def _step_order(item: dict) -> tuple:
    from daodan.core.preparation import system_packages
    from daodan.core.premap.mercury_readers import GITLAB

    # An offer has a content digest for selection. Its place in the workflow is the cited step.
    site = system_packages.citation(item)
    if site.startswith(GITLAB + "#"):
        # The reader emits each job's joined shell lines in order. Preserve that order across jobs.
        return GITLAB, 0, 0
    where, sep, rest = site.rpartition(".steps.")
    if not sep:
        where, sep, rest = site.rpartition("#tasks.")
    if not sep:
        if site.endswith("#packages"):
            return site.removesuffix("#packages"), -1, 0
        return site, 0, 0
    first, _, second = rest.partition(".")
    return where, (int(first) if first.isdigit() else 0), (int(second) if second.isdigit() else 0)


def test_jobs(record: dict, fact: dict) -> set[str]:
    """The CI jobs that run the tests of `fact`: the jobs of the steps run before them (`ci_steps`) and of their own
    test steps. A service belongs to one of these jobs where its `_job_prefix` is one."""
    from daodan.core.preparation import system_packages
    site = fact.get("declared_in")
    if not site:
        return set()
    jobs = {system_packages.job_of(step["declared_in"]) for step in ci_steps(record, [fact])["steps"]}
    jobs.update(system_packages.job_of(step["declared_in"]) for step in record.get("ci_steps") or ()
                if step.get("tests") == site and step.get("test") and not step.get("optional"))
    return jobs


def _job_prefix(declared_in: str) -> str:
    from daodan.core.preparation import system_packages
    # A Compose service can be declared by a step of the job.
    return system_packages.job_of(declared_in.split(".services.", 1)[0])


def example_store(project: Path | str) -> str:
    from daodan.core.premap import compose
    key = hashlib.sha256(str(Path(project).resolve()).encode("utf-8", "surrogatepass")).hexdigest()
    return f"command-examples-{compose.VERSION}-{key}.json"


def tracked_environment(project: Path) -> dict:
    """The environment files among those Git tracks (`container.tracked`), to read them for many slots at one cost."""
    from daodan import secrets
    from daodan.core import container
    modes = container.tracked(project)
    return {path: modes[path] for path, _ in secrets.filter_env_paths(modes)}


def _resolved_example(values) -> bool:
    return isinstance(values, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in values.items())


def prepare_examples(project: str) -> None:
    """Scan all tracked environment files. Only checked examples can enter the display cache."""
    from daodan import secrets
    from daodan.core import commands, compose_env, container, secret_mask
    store = example_store(project)
    previous, current = commands._read_store(store), {}
    base = Path(project)
    for rel, example in secrets.filter_env_paths(container.tracked(base)):
        try:
            data, _ = secret_mask.read_env(base, rel)
        except (container.Gap, OSError, ValueError):
            continue  # the plan reports the unreadable example, the run checks its own copy
        if not example:
            continue
        digest = hashlib.sha256(data).hexdigest()
        if digest not in current:
            cached = previous.get(digest)
            try:
                current[digest] = cached if _resolved_example(cached) else container.parse_dotenv(data.decode("utf-8-sig"))
            except compose_env.Rejected:
                current[digest] = None  # syntax failure, no diagnostics
            except TimeoutError:
                continue  # keep successful siblings and retry this example on the next analysis
    if current != previous:
        commands._write_store(store, current)


def _example_files(project: Path | str | None, root: str, tracked: dict | None, gaps: list,
                   cached: dict | None = None) -> list[tuple[str, dict[str, str]]]:
    """Git-tracked example environment files (`secrets.is_env_example`) in exact folder `root`, parsed into `{name: value}`."""
    if project is None:
        return []
    from daodan import secrets
    from daodan.core import container, secret_mask
    base = Path(project)
    if tracked is None:
        try:
            tracked = container.tracked(base)
        except (container.Gap, OSError):
            return []
    folder = "" if root == "." else root
    out = []
    for rel, example in secrets.filter_env_paths(tracked):
        if example and posixpath.dirname(rel) == folder:
            try:
                data, _ = secret_mask.read_env(base, rel)
                digest = hashlib.sha256(data).hexdigest()
                if cached is not None and digest not in cached:
                    raise container.Gap("no current Compose result for this example",
                                        "run a full analysis to refresh the environment choices; if it logs "
                                        "«environment examples unavailable», follow that remedy first")
                values = cached[digest] if cached is not None else container.parse_dotenv(data.decode("utf-8-sig"))
                if not _resolved_example(values):
                    raise ValueError
                out.append((rel, values))
                continue
            except container.Gap as gap:
                cause, remedy = gap.cause, gap.remedy
            except (OSError, ValueError, RuntimeError):
                cause = "the example could not be read as a Compose environment file"
                remedy = "check its size, UTF-8 encoding, syntax and required variables"
            gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": cause, "remedy": remedy,
                         "detail": f"{rel}: {cause}. {remedy}."})
    return out


def _slot_choice(choices: list[dict] | None, kind: str, root: str, runner: str | None = None,
                 declared_in: str | None = None) -> dict | None:
    """Match the saved choice to a start or to the exact test in the observer plan."""
    for one in choices or ():
        if one.get("kind") == kind and slot(one)[0] == root and (
                kind != "tests" or (one.get("runner"), one.get("declared_in")) == (runner, declared_in)):
            return one
    return None


def given_port(entry: dict, choices: list[dict] | None) -> int | None:
    """The port the person gave this start. It is of the words they approved: a command written in its place, or
    another start of the folder, does not take it."""
    named = {**entry, "kind": "starts", "root": slot(entry)[0], "source": source(entry)}
    choice = _slot_choice(choices, "starts", named["root"]) or {}
    # a choice kept without its words names the start by its place alone (`_same`)
    return choice.get("port") if choice.get("argv") in (None, entry.get("argv")) and _same(choice, named) else None


def _test_roots(record):
    return {t["declared_in"]: posixpath.normpath(t.get("root") or ".")
            for t in record.get("tests") or () if t.get("declared_in")}


def _job_roots(record, test_roots):
    """Resolve jobs against the suites they run. A job without a bound suite belongs to the project root."""
    roots = collections.defaultdict(set)
    for item in record.get("ci_steps") or ():
        if item.get("declared_in") and not item.get("optional") and item.get("tests") in test_roots:
            roots[_job_prefix(item["declared_in"])].add(test_roots[item["tests"]])
    return roots


def service_plans(record: dict, roots) -> dict[str, dict]:
    """Resolve conflicts and provenance within one module before combining runs."""
    owners = _job_roots(record, _test_roots(record))
    by_root = {root: [] for root in roots}
    for item in record.get("services") or ():
        for root in owners.get(_job_prefix(item["declared_in"]), (".",)):
            if root in by_root:
                by_root[root].append(item)
    result = {}
    for root, items in by_root.items():
        local = {"services": items}
        result[root] = {**services(local), "paths": _service_paths(local), "facts": items}
    return result


def offer_root(item: dict, roots: dict) -> str:
    """The folder of an optional CI offer: its suite's, where the offer names one (`tests`), else where it runs."""
    return roots.get(item.get("tests"), item.get("cwd") or ".")


def offers_step(item: dict, root: str, roots: dict) -> bool:
    """Only unbound system packages at the project root can be offered across folders."""
    owner = offer_root(item, roots)
    return owner == root or (owner == "." and bool(item.get("packages"))
                             and not any(item.get(key) for key in ("tests", "project", "needed", "unresolved", "proposed_by")))


def _slot_steps(record, root, declared_in, roots):
    """Choose the binding for this suite (then folder) before collapsing a shared CI site."""
    def priority(item):
        suite = item.get("tests")
        return _step_order(item), bool(declared_in and suite != declared_in), roots.get(suite) != root

    seen = set()
    for item in sorted(record.get("ci_steps") or (), key=priority):
        if item.get("optional") and not offers_step(item, root, roots):
            continue
        key = item.get("declared_in"), bool(item.get("test"))
        if key[0] and key not in seen:
            seen.add(key)
            yield item


def _unbound_settings(record, root):
    """The job can offer a value to this folder. No step has linked the job to this suite."""
    return {JOB_ENV + job["declared_in"]: job["job_env"] for job in record.get("ci_jobs") or ()
            if job.get("tests") is False and job.get("ubuntu") is True and job.get("job_env")
            and root in (job.get("env_roots") or ())}


@dataclass(frozen=True)
class CommandSlot:
    """What a source of variables reads about the command it looks for (`VARIABLE_SOURCES`)."""
    record: dict
    project: Path | str | None
    kind: str
    root: str
    declared_in: str | None
    choice: dict
    user_values: dict[str, str]
    tracked: dict | None
    cached_examples: dict | None
    test_roots: dict[str, str]
    steps: list[dict]
    gaps: list[dict]  # what a source could not read


def _folder_of(at: CommandSlot, item: dict) -> str:
    """The folder a CI step belongs to: the slot's own for its suite, an offer's, else its suite's."""
    if item.get("optional"):
        return offer_root(item, at.test_roots)
    if at.declared_in and item.get("tests") == at.declared_in:
        return at.root
    return at.test_roots.get(item.get("tests"), ".")


def _elsewhere(at: CommandSlot, folder: str) -> dict:
    return {"other_folder": folder != at.root, **({"folder": folder} if folder != at.root else {})}


def _ci_job_variables(at: CommandSlot):
    """The settings of the CI's jobs with services, then, for a test, those of the jobs no step links to a suite. A
    suite's own test step already has its job's, as the job's commands leave them."""
    record = at.record
    job_roots = _job_roots(record, at.test_roots)
    seen_jobs = {_job_prefix(item["declared_in"]) for item in record.get("ci_steps") or ()
                 if at.kind == "tests" and item.get("test") and (
                     item.get("tests") == at.declared_in if at.declared_in
                     else at.test_roots.get(item.get("tests")) == at.root)}
    for entry in sorted(record.get("services") or (), key=lambda item: item.get("declared_in") or ""):
        job = _job_prefix(entry.get("declared_in") or "")
        if not job or job in seen_jobs:
            continue
        seen_jobs.add(job)
        roots = job_roots.get(job, {"."})
        where = _elsewhere(at, at.root if at.root in roots else min(roots))
        computed = set(entry.get("computed") or ())
        for name, raw in (entry.get("job_env") or {}).items():
            if (text := None if name in computed else _given(raw)) is not None:
                yield name, {"id": f"ci:{job}", "kind": "ci", "source": job, "value": text, "hidden": False, **where}
    if at.kind != "tests":
        return
    for source_id, settings in _unbound_settings(record, at.root).items():
        job = source_id.removeprefix(JOB_ENV)
        if job not in seen_jobs:
            for name in settings:
                yield name, {"id": source_id, "kind": "ci-job", "source": job, "value": None, "hidden": True,
                             "other_folder": False}


def _ci_step_variables(at: CommandSlot):
    """What the CI's test steps give their suite. Those of another folder are shown and never preselected."""
    for item in at.steps:
        if not item.get("test"):
            continue
        path, computed = item["declared_in"], set(item.get("computed") or ())
        for name, raw in (item.get("env") or {}).items():
            if (text := None if name in computed else _given(raw)) is not None:
                yield name, {"id": f"ci:{path}", "kind": "ci", "source": path, "value": text, "hidden": False,
                             **_elsewhere(at, _folder_of(at, item)),
                             **({"step_name": item["name"]} if item.get("name") else {}),
                             **({"_own": True} if at.declared_in and item.get("tests") == at.declared_in else {})}


def _example_variables(at: CommandSlot):
    """The tracked example files of the exact folder."""
    for path, values in _example_files(at.project, at.root, at.tracked, at.gaps, at.cached_examples):
        for name, value in values.items():
            yield name, {"id": f"example:{path}", "kind": "example", "source": path, "value": value, "hidden": False,
                         "other_folder": False}


def _dotenv_variables(at: CommandSlot):
    """The names Compose and the Dockerfiles take from an environment file, never read on the host, then those the
    person assigned to one: that file can be absent from Compose, and only the isolated reader can confirm its key."""
    from daodan import secrets
    for facet in ("services", "docker_builds"):
        for item in at.record.get(facet) or ():
            for name, path in sorted((item.get("dotenv") or {}).items()):
                if isinstance(path, str) and path and not secrets.is_env_example(posixpath.basename(path)):
                    yield name, {"id": f"dotenv:{path}", "kind": "dotenv", "source": path, "value": None,
                                 "hidden": True, **_elsewhere(at, posixpath.normpath(posixpath.dirname(path) or "."))}
    for name, source_id in (at.choice.get("env") or {}).items():
        if source_id and source_id.startswith("dotenv:"):
            path = source_id.removeprefix("dotenv:")
            yield name, {"id": source_id, "kind": "dotenv", "source": path, "value": None, "hidden": True,
                         "other_folder": (posixpath.dirname(path) or ".") != at.root}


def _deployed_start(at: CommandSlot) -> dict | None:
    """The start whose variables are asked, where the project has manifests: the person's, else the preselected one."""
    from daodan.core.dynamic import app
    if at.kind != "starts" or not at.record.get("workload_containers"):
        return None
    found = app._picked(at.record, [at.choice]) if at.choice else app.chosen(at.record)
    return next((entry for entry in found.values() if slot(entry)[0] == at.root), None)


def _manifest_variables(at: CommandSlot):
    """What the project's Kubernetes manifests give the container that runs this start."""
    from daodan.core.dynamic import deployment
    if start := _deployed_start(at):
        yield from deployment.options(at.record, start)


def _user_variables(at: CommandSlot):
    """The names the person writes. Their values never enter the plan."""
    asked = {name for name, source_id in (at.choice.get("env") or {}).items() if source_id == USER_ENV}
    for name in sorted({*at.user_values, *asked}):
        yield name, {"id": USER_ENV, "kind": USER_ENV, "source": "persona", "value": None, "hidden": True,
                     "has_value": name in at.user_values, "other_folder": False}


# Where a command's variables come from: each takes the slot and gives `(name, option)`, an option `{id, kind, source,
# value, hidden, other_folder}`, `value` None where it is hidden. A new source is one more function here. The order
# counts: of two options of a name with one `id` the first stays, and the last of the equally good is the default.
VARIABLE_SOURCES = (_ci_job_variables, _ci_step_variables, _example_variables, _dotenv_variables, _manifest_variables,
                    _user_variables)


def _pre_steps(at: CommandSlot) -> list[dict]:
    """The CI's steps that can run before the command, and a gap for each saved one the analysis no longer offers."""
    kind, declared_in, asked = at.kind, at.declared_in, at.choice.get("ci_steps")
    found = []
    for item in at.steps:
        if item.get("test") or item.get("cause"):
            continue
        path, where = item["declared_in"], _folder_of(at, item)
        # an offer of a job that installs the project of this folder is a start's (`mercury_ci._installs_project`); the
        # packages the folder's configure lacked are of every command of it (`system_packages.lacked`)
        needed = bool(item.get("needed"))
        ours = where == at.root and (not item.get("optional") or needed or kind == "starts" and bool(item.get("project")))
        if kind == "tests" and not needed and (not declared_in or item.get("tests") != declared_in):
            ours = False
        found.append({
            "declared_in": path,
            **({"name": item["name"]} if item.get("name") else {}),
            **{key: item[key] for key in ("packages", "by", "grade", "proposed_by") if item.get(key)},
            **({"cited": item["cited"]} if "cited" in item else {}),
            "cwd": item.get("cwd") or ".",
            "folder": where,
            "other_folder": where != at.root,
            "preselected": ours,
            "chosen": ours if asked is None else path in asked,
        })
    # A saved step the analysis no longer offers runs nothing: said, not dropped (C06.1).
    offered_paths = {step["declared_in"] for step in found}
    at.gaps.extend({"kind": "chosen_step_gone", "path": path, "root": at.root,
                    "detail": f"{path}: the CI step chosen for {at.root} is no longer offered (the workflow, or how "
                              "Daodan names its steps, changed): it does not run; choose the steps again in the App"}
                   for path in asked or () if path not in offered_paths)
    return found


def variables_of(record: dict, project: Path | str | None, kind: str, root: str, runner: str | None = None,
                 choice: dict | None = None, user_values: dict[str, str] | None = None,
                 tracked: dict | None = None, declared_in: str | None = None, cached_examples: dict | None = None) -> dict:
    """Every environment variable and CI pre-step found for a command slot `(kind, root, runner)` with all candidate
    values, sources, profiles (`ci`, `example`, `kubernetes`), preselection and active choice (`T3.B.35`).

    - `VARIABLE_SOURCES` lists the sources. Tracked non-example `.env` files, the literal settings of a job with no
      linked suite (`ci-job`, chosen one by one) and what the person writes carry `value: None` and `hidden: True`:
      no secret enters the plan.
    - CI variables and pre-steps belonging to tests of another folder appear with `other_folder: True` and `folder`,
      and are NEVER preselected.
    - Default profile is `"ci"` where exact-folder CI gives values, else `"example"` where exact-folder example `.env`
      files give values, else `"kubernetes"` where the manifests that run the start do, else None.
    - `manual` marks a name the manifests give and Daodan leaves to the person, with the reason (`deployment.manual`)."""
    from daodan.core.dynamic import deployment
    norm = posixpath.normpath(root or ".")
    test_roots = _test_roots(record)
    here = CommandSlot(record, project, kind, norm, declared_in, choice or {}, user_values or {}, tracked,
                       cached_examples, test_roots, list(_slot_steps(record, norm, declared_in, test_roots)), [])
    pre_steps = _pre_steps(here)
    by_var: dict[str, list[dict]] = {}
    for read_source in VARIABLE_SOURCES:
        for name, option in read_source(here):
            options = by_var.setdefault(name, [])
            if all(one["id"] != option["id"] for one in options):
                options.append(option)
    chosen_map = here.choice.get("env") or {}
    for name in (name for name, source_id in chosen_map.items() if source_id is None):
        by_var.setdefault(name, [])  # a name no source gives, as one the CI computes, that the person left out
    deployed = _deployed_start(here)
    manual = deployment.manual(record, deployed)["variables"] if deployed else {}
    for name in manual:
        by_var.setdefault(name, [])
    file_keys = {name for names in (here.choice.get("file_env") or {}).values() for name in names}
    test_variables = {f"ci:{item['declared_in']}" for item in here.steps if item.get("test")}

    # A test step can be selected explicitly for a start, but is never its implicit runtime environment.
    def eligible_for_default(option):
        return kind == "tests" or option["id"] not in test_variables

    local_ci = [opt for opts in by_var.values() for opt in opts if opt["kind"] == "ci" and not opt["other_folder"]]
    has_example = any(opt["kind"] == "example" and not opt["other_folder"] for opts in by_var.values() for opt in opts)
    has_manifest = any(opt["kind"] == deployment.KIND for opts in by_var.values() for opt in opts)
    profiles = [p for p, ok in (("ci", local_ci), ("example", has_example), (deployment.KIND, has_manifest)) if ok]
    default_profile = ("ci" if any(map(eligible_for_default, local_ci)) else "example" if has_example
                       else deployment.KIND if has_manifest else None)
    active_profile = choice["env_profile"] if choice and "env_profile" in choice else default_profile

    def _ci_default(opts: list[dict], *, explicit=False) -> str | None:
        exact = [o for o in opts if o["kind"] == "ci" and not o["other_folder"]
                 and (explicit or eligible_for_default(o))]
        if not exact:
            return None
        own_steps = [o for o in exact if o.get("_own")]
        steps_only = own_steps or [o for o in exact if any(m in o["source"] for m in (".steps.", ".script.", ".before_script."))]
        pool = steps_only or exact
        vals = {o["value"] for o in pool}
        return pool[-1]["id"] if len(vals) == 1 else None

    def _example_default(opts: list[dict]) -> str | None:
        exact = [o for o in opts if o["kind"] == "example" and not o["other_folder"]]
        return exact[-1]["id"] if exact else None

    def _manifest_default(opts: list[dict]) -> str | None:
        return next((o["id"] for o in opts if o["kind"] == deployment.KIND and not o.get("partial")), None)

    items = []
    for name in sorted(by_var):
        opts = by_var[name]
        defaults = {"ci": _ci_default(opts), "example": _example_default(opts), deployment.KIND: _manifest_default(opts)}
        pre_id = defaults.get(default_profile)
        if choice and choice.get("env_profile") == "ci":
            defaults["ci"] = _ci_default(opts, explicit=True)
        prof_id = defaults.get(active_profile)
        if name in file_keys:
            prof_id = None  # Only an explicit process selection may shadow a file assignment.
        if name in chosen_map:
            want = chosen_map[name]
            valid = want is None or want == USER_ENV or any(o["id"] == want for o in opts)
            picked_id = want if valid else prof_id
            if not valid and want.startswith(JOB_ENV):
                picked_id = None  # a missing job never authorizes another source
        else:
            picked_id = prof_id
        clean_opts = [{k: v for k, v in o.items() if k != "_own"} for o in opts]
        left_out = name in chosen_map and chosen_map[name] is None  # said by the person, not only without a choice
        items.append({"name": name, "preselected": pre_id, "chosen": picked_id, "options": clean_opts,
                      **({"left_out": True} if left_out else {}),
                      **({"manual": manual[name]} if name in manual else {})})

    return {"kind": kind, "root": norm, "runner": runner if kind == "tests" else None, "profiles": profiles,
            **({"file_env": choice["file_env"]} if choice and choice.get("file_env") else {}),
            **({"declared_in": declared_in} if declared_in else {}),
            "default_profile": default_profile, "profile": active_profile,
            **({"profile_asked": True} if "env_profile" in here.choice else {}),  # CI said by the person reads more of its steps
            "items": items, "ci_steps": pre_steps, **({"gaps": here.gaps} if here.gaps else {})}


def resolve_env(bundle: dict, record: dict, user_values: dict[str, str] | None = None) -> dict:
    """Resolve a `variables_of` bundle into `{env, dotenv_env, secret_env, steps}` for container execution, and
    `deployed_env` where a start has values chosen from the Kubernetes manifests: they belong to its own container."""
    from daodan.core.dynamic import deployment
    env: dict[str, str] = {}
    deployed_env: dict[str, str] = {}
    dotenv_env: list[tuple[str, str]] = []
    secret_env: dict[str, str | None] = {}
    settings = _unbound_settings(record, bundle.get("root")) if bundle.get("kind") == "tests" else {}
    selected_example: dict[str, set[str]] = collections.defaultdict(set)
    example_map: dict[str, set[str]] = collections.defaultdict(set)
    for item in bundle.get("items") or ():
        for option in item["options"]:
            if option["kind"] == "example":
                example_map[option["source"]].add(item["name"])
        sel = item.get("chosen")
        if not sel:
            continue
        name = item["name"]
        opt = next((o for o in item.get("options") or () if o["id"] == sel), None)
        if opt is None:
            if sel == USER_ENV and user_values and name in user_values:
                secret_env[name] = user_values[name]
            continue
        if opt["kind"] == "ci-job" and sel in settings and name in settings[sel]:
            secret_env[name] = _given(settings[sel][name])
        elif opt["kind"] in ("ci", deployment.KIND) and opt.get("value") is not None:
            (env if opt["kind"] == "ci" else deployed_env)[name] = opt["value"]
        elif opt["kind"] == "example":
            selected_example[opt["source"]].add(name)
        elif opt["kind"] == "dotenv":
            dotenv_env.append((name, opt["source"]))
        elif opt["kind"] == USER_ENV:
            secret_env[name] = (user_values or {}).get(name)

    # Collapse a whole example file to `("*", rel)` when every variable in it is selected from it;
    # otherwise pass only the explicitly selected `(name, rel)` pairs so unselected placeholders never leak in.
    for rel in sorted(selected_example):
        chosen_names = selected_example[rel]
        file_names = example_map.get(rel)
        if file_names and chosen_names == file_names:
            dotenv_env.append(("*", rel))
        else:
            for name in sorted(chosen_names):
                dotenv_env.append((name, rel))

    wanted_steps = {s["declared_in"] for s in bundle.get("ci_steps") or () if s.get("chosen")}
    candidates = _slot_steps(record, bundle.get("root", "."), bundle.get("declared_in"), _test_roots(record))
    steps = [_runnable_step(item) for item in candidates
             if item["declared_in"] in wanted_steps and not item.get("test") and not item.get("cause")]
    return {"env": env, "dotenv_env": dotenv_env, "secret_env": secret_env, "steps": steps,
            **({"deployed_env": deployed_env} if deployed_env else {}),
            **({"file_env": bundle["file_env"]} if bundle.get("file_env") else {})}


def _env_cache_token(env: dict[str, str], dotenv_env: list[tuple[str, str]],
                     secret_env: dict[str, str | None], steps: list[dict], file_env: dict | None = None) -> str:
    """Hash-only cache discriminator for chosen environment variables and steps (never holds plaintext secrets)."""
    secret_hashes = {k: hashlib.sha256(v.encode("utf-8")).hexdigest() if v is not None else None
                     for k, v in sorted(secret_env.items())}
    payload = ["compose-dotenv-v4", env, dotenv_env, file_env, secret_hashes, steps]
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def _test_context(record, project, run, choices, all_user_values, tracked, suite=None):
    """Resolve one suite's variables and pre-steps before grouping interchangeable container runs."""
    from daodan.core import commands

    root, runner = slot(run)
    choice = _slot_choice(choices, "tests", root, runner, run.get("declared_in"))
    if choice and private_choice(choice) and choice.get("argv") != run.get("argv"):
        choice = None
    user_values = all_user_values.get(commands.env_slot_key("tests", root, runner, suite)) or {}
    bundle = variables_of(record, project, "tests", root, runner, choice=choice,
                          user_values=user_values, tracked=tracked, declared_in=run.get("declared_in"))
    resolved = resolve_env(bundle, record, user_values)
    ci = ci_steps(record, [run])
    if choice is None or "ci_steps" not in choice:
        needed = needed_steps(record)
        resolved["steps"] = [*(step for step in resolved["steps"] if step in needed), *ci["steps"]]
    return resolved, [*ci["gaps"], *bundle.get("gaps", ())]


def _step_gaps(stepped: list[dict], ran: str = "the tests") -> list[dict]:
    """The gaps of the CI's steps an observer's container runs ran (`container.Said.ci_steps`; or the exploration's,
    `ran` the app), once per cause: `ci_step_failed` for one that did not end with code 0, `ci_step_not_run` for one
    that started in none of them, `ci_step_incomplete` for one that wrote a GitHub command file, whose effect Daodan
    does not carry (`container.steps_script`)."""
    found: dict = {}
    started = {row["declared_in"] for row in stepped if row.get("outcome") != "not_run"}
    for row in stepped:
        if row.get("wrote"):
            name = f" ({row['name']})" if row.get("name") else ""
            found.setdefault(("ci_step_incomplete", row["declared_in"], None), {
                "kind": "ci_step_incomplete", "path": row["declared_in"],
                "detail": f"{row['declared_in']}{name}: it writes {', '.join(row['wrote'])}, which only the CI's "
                          f"own runner reads: what it sets reaches no later step; {ran} ran without it"})
        if row.get("outcome") == "exited" and row.get("exit_code") == 0 or (
                row.get("outcome") == "not_run" and row["declared_in"] in started):
            continue
        kind = "ci_step_not_run" if row.get("outcome") == "not_run" else "ci_step_failed"
        name = f" ({row['name']})" if row.get("name") else ""
        found.setdefault((kind, row["declared_in"], row.get("cause")), {
            "kind": kind, "path": row["declared_in"],
            **({"exit_code": row["exit_code"]} if row.get("exit_code") is not None else {}),
            "detail": f"{row['declared_in']}{name}: {row.get('cause')}; {ran} ran "
                      + ("without it" if kind == "ci_step_not_run" else "after it")})
    return list(found.values())


def _unapproved(said, gaps: list[dict]) -> list[dict]:
    """The `approval_required` gap of the hosts an observer's container runs asked and the user has yet to answer
    (`container.Said.asked`), where its gaps hold none: `container.run_in_container` gives it to a run that failed,
    and a run that went on past a refusal is one too, so it is not reused (`execution_cache.RETRIED`)."""
    if not said.asked or any(gap.get("kind") == "approval_required" for gap in gaps):
        return []
    from daodan.core import egress
    return egress.approval_gap(list({(row["host"], row["port"]): row for row in said.asked}.values()), "ran")


def _control_counts(tests: list[dict]) -> list[dict]:
    return [{**{key: test[key] for key in ("root", "declared_in") if key in test}, **test["controls"]}
            for test in tests if test.get("runner") == "playwright" and "controls" in test]


def _observe_tests(module: Observer, root, project, planned, services, context, output, engine, report=None):
    from daodan.core import container, egress
    from . import module_runtime

    said = container.Said([], [], [])
    try:
        with container.beside(services, **context) as said, egress.asking(module.NAME), egress.within(project), \
                container.phase_reporting(module_runtime.Progress(planned["runs"], report) if report else None):
            result = module.observe(root, planned, output, engine)
    except Exception as error:  # noqa: BLE001 - a broken batch leaves its peers' observations intact
        cause = f"{type(error).__name__}: {error}"
        result = {"state": "failed", "cause": cause, "remedy": "analyze again",
                  "gaps": [{"kind": "observer-failed", "detail": f"{module.NAME} could not observe: {cause}"}]}
    finally:
        if engine is not None:
            engine.stop()
    return result, said


def _batch_result(results: list) -> dict:
    if len(results) == 1:
        return results[0]
    valid, ran, gaps = [], [], []
    for result in results:
        if broken := malformed(result):
            gaps.append({"kind": "observer-malformed", "detail": f"test batch returned an invalid result: {broken}"})
            continue
        valid.append(result)
        gaps.extend(result.get("gaps") or ())
        if result["state"] == "ran":
            ran.append(result)
        else:
            gaps.append({"kind": "tests_not_started", "detail": result["cause"]})
    if ran:
        events = [ev for result in ran for ev in (result.get("protocol_events") or ())]
        return {"state": "ran", "runs": [run for result in ran for run in result["runs"]],
                "sites": [site for result in ran for site in result["sites"]], "gaps": gaps,
                **({"protocol_events": events} if events else {})}
    return {**valid[0], "gaps": gaps} if valid else results[0]


def with_contacts(run):
    """The outer run owns fresh proxy evidence, including failed attempts and separate private copies."""
    @wraps(run)
    def observed(*args, **kwargs):
        from daodan.core import container

        if container.CONTACTS.get() is not None:
            return run(*args, **kwargs)
        report = {}
        token = container.CONTACTS.set(report)
        try:
            result = run(*args, **kwargs)
        finally:
            container.CONTACTS.reset(token)
        if report.get("contacts"):
            report.setdefault("contact_gaps", []).append({
                "kind": "contact_origin_unknown",
                "detail": "The proxy observed connections without a verified project call site.",
            })
        return {**result, **report}
    return observed


@with_contacts
def run(manifest: Path, bus, run_commands: str = DEFAULT) -> dict:
    """The step on the snapshot `manifest`, said on `bus` (`pipeline.events`): `{"languages": {language: outcome}}`.
    The default uses the saved choices, falling back to the preselection only when no choice exists.
    With `none` it only plans alternatives, no engine is asked and no container starts, and the result is
    `{"languages": {}, "requested": False, "skipped": cause}`.

    Each observer whose languages have a static graph in the store plans its runs from the pre-map, each slot with
    the alternative picked there, else its preselection (`_planned`), runs the picked ones in the container (the
    engine is asked once, when the first observer has something to run) and saves what the join places; one with
    nothing picked starts nothing. An outcome's `state` is `observed` (with the `sites`, `edges` and `closed` holes of
    the store's coverage), or why nothing was: `no-observer`, `no-static-graph`, `not-run` (nothing to run, the plan's
    gaps, nothing picked, or no test ran, the run's), `unavailable` (no container), `failed` (the run, or a result
    that breaks the contract), `not-observed` (the tests ran and placed no row of the language); those carry the
    `reason`. Completed commands are reused on the same snapshot, static analyzers, recorder and plan, but not those
    of a run that said a gap of the environment (`execution_cache.reusable`).
    """
    from daodan.core import code_graph
    from daodan.core import commands
    from daodan.core import container
    from daodan.core import premap
    from daodan.core import egress
    from daodan.core import preparation
    from daodan.core import resolve_edges as rx
    from . import execution_cache
    manifest = Path(manifest).resolve()
    outcomes: dict = {}
    ui_controls, ui_gaps = [], []
    # Count the observer's receipts once per run, even when it reports several languages.
    # A test assertion can fail in a completed run (execution_cache.finished).
    work = []

    def say(detail: str, gap: dict, analyzer: str | None = None, language: str | None = None) -> None:
        bus.emit("gap", detail, step=STEP, analyzer=analyzer, gap=gap, **({"language": language} if language else {}))

    def left(languages, state: str, reason: str, remedy: str | None = None) -> None:
        outcomes.update({language: {"state": state, "reason": reason, **({"remedy": remedy} if remedy else {})}
                         for language in languages})

    if run_commands not in RUN_COMMANDS:
        raise ValueError(f"run_commands must be one of {', '.join(RUN_COMMANDS)}: {run_commands!r}")
    record = premap.current(manifest)
    from daodan.core import observed_entries
    observed_entries.expire_passive(manifest)
    from daodan.core.pipeline import events
    from daodan.core.pipeline import plan as planning
    from daodan.core.run_store import _write_json_atomic
    asked: dict = {}
    reported_services = []
    found: dict = {}  # each observer's alternatives (`offered`), written for the plan and the App (`OFFERED`)
    with code_graph.Snapshot(manifest) as snapshot:
        project = str(Path(snapshot.store["root"]).resolve())  # the name `egress` asks under (`egress.project_of`)
        record = script_discovery.proposed(manifest, commands.merged(record, project))
        choices = commands.chosen(project) if run_commands == "chosen" else None
        all_user_values = commands.env_values(project)
        try:
            tracked_files = container.tracked(snapshot.root)
        except (container.Gap, OSError):
            tracked_files = {}
        skipped = None
        if run_commands == "none":
            skipped = "the dynamic step was turned off for this analysis (run_commands=none)"
            bus = events.Bus()  # the alternatives are planned, which runs nothing, and nothing is said
        files = sorted(snapshot.checkout.values())
        store = rx.default_edge_store(manifest)
        edges, binding, reason = rx.read_edge_store(store, snapshot.store)
        from daodan.core import engine_pass
        entries = (binding or {}).get("languages") or {}
        obsolete = engine_pass.superseded_languages(entries, manifest=manifest)
        if obsolete and edges is not None:
            edges = [edge for edge in edges if edge["language"] not in obsolete]
        # A completed index with an incomplete restore still has sites the observer can answer.
        graphs = {language: entry for language, entry in entries.items()
                  if reason is None and language not in obsolete and (entry.get("state") == "fresh"
                      or (entry.get("state") == "partial" and entry.get("reason")))}
        layout = planning.plan(planning.stored(snapshot.store))
        for gap in layout["gaps"]:  # the observers the plan holds are the ones that start
            if gap["kind"] == "no-observer" and gap["language"] in graphs:
                say(gap["detail"], {key: gap[key] for key in ("kind", "language", "detail")}, language=gap["language"])
                left([gap["language"]], "no-observer", "no observer runs this language's tests")
        by_entry = observer_registry(observers())
        waiting = [node for node in layout["nodes"] if node["step"] == STEP]
        for number, node in enumerate(waiting):
            module = by_entry[node["adapter"]]
            name, entry = resolver(module), module.NAME
            failed: dict = {}  # the resolver node of each language whose graph the store does not hold
            for language in node["on"]["languages"]:
                if language not in graphs:
                    why = "its native index or model options changed" if language in obsolete else (reason or "its analyzer left none")
                    detail = (f"{language}: the store holds no static graph of it "
                               f"({why}): an observed edge answers a reference of a "
                              "graph that is there")
                    failed.setdefault(planning.need(node, language), {})[language] = detail
            for language, (needed, detail) in sorted(planning.blocked(node, failed).items()):
                say(detail, {"kind": "no-static-graph", "language": language, "need": needed, "detail": detail},
                    entry, language)
                outcomes[language] = {"state": "no-static-graph", "need": needed, "reason": detail}
            wanted = [language for language in node["on"]["languages"] if language in graphs]
            if not wanted:
                continue
            bus.progress(STEP, number, len(waiting), analyzer=entry, phase="plan", message=f"{entry}: the plan")
            seen = {language: graphs[language].get("coverage") or {} for language in wanted}

            def read(rel: str) -> str:
                try:
                    found = confinement.read_source(snapshot.root, snapshot.root / rel, 32 * 2**20)
                    return found[1].decode("utf-8", errors="replace") if found else ""
                except (OSError, ValueError):
                    return ""

            plans: dict = {}  # one plan per `tests` list: the alternatives' and the run's share it

            def plan(given: dict, files: list[str], read) -> dict:
                key = json.dumps(given.get("tests") or [], sort_keys=True, default=str)
                if key not in plans:
                    plans[key] = checked_plan(module.plan(given, files, read))
                return plans[key]

            try:
                alternatives = found[entry] = offered(module, record, files, read, planner=plan)
                if skipped:
                    continue
                picks = picked(alternatives, choices)
                planned = dict(plan(_planned(record, alternatives, picks), files, read))
            except Exception as error:  # a broken recorder must not cancel the other languages
                found[entry] = []
                detail = f"{entry} could not plan observation: {type(error).__name__}: {error}"
                say(detail, {"kind": "observer-failed", "detail": detail}, entry)
                work.append({"analyzer": entry, "root": ".", "state": "not_planned", "outcome": "none"})
                bus.emit("analyzer.finished", detail, step=STEP, analyzer=entry, level="error",
                         languages=wanted, cause=detail, remedy="check the observer's plan and retry")
                left(wanted, "failed", detail)
                continue
            absorbed = unplanned(picks, planned)
            for gap in absorbed:  # a receipt and a gap: a choice never vanishes
                work.append({"analyzer": entry, "root": gap["root"], "runner": gap["runner"],
                             "declared_in": gap["path"], "state": "not_planned", "outcome": "none"})
                say(gap["detail"], gap, entry)
            planned["declared"] = preparation.declared(record)  # the hosts its preparation reaches, as a CI does
            egress.declare(project, planned["declared"]["where"])  # the requests name the files
            suites = {_run_key(one): key[-1] for key, one in command_slots(alternatives)}
            contexts = [_test_context(record, snapshot.root, run, choices, all_user_values, tracked_files,
                                      suites.get(_run_key(run)))
                        for run in planned["runs"]]
            roots = [slot(run)[0] for run in planned["runs"]]
            by_root = service_plans(record, roots)
            context_keys = [(_env_cache_token(**context), root if by_root[root]["services"] else None)
                            for root, (context, _) in zip(roots, contexts, strict=True)]
            cache_plan = {**planned, "_env": context_keys, "_memory_gb": commands.memory_gb(str(project)),
                          "_services": {root: plan["services"] for root, plan in by_root.items()}}
            folder = manifest.parent / RUNS / entry
            cache_file = folder / "execution.json"
            # the key covers the whole plan, the slots not picked too: picking or leaving one keeps the runs done
            expected = execution_cache.key(binding, graphs, wanted, module, cache_plan)
            cached = execution_cache.read(cache_file, expected, seen, len(planned["runs"]))
            tests = cached.get("tests", [None] * len(planned["runs"]))
            chosen = {_run_key(one) for one in picks}
            selected = [i for i, run in enumerate(planned["runs"]) if _run_key(run) in chosen]
            retry = [i for i in selected if not execution_cache.finished(tests[i])]
            receipts = {}
            for i in selected:
                root, runner = slot(planned["runs"][i])
                reused = execution_cache.finished(tests[i])
                receipts[i] = {"analyzer": entry, "root": root, "runner": runner, "reused": reused,
                               "declared_in": planned["runs"][i].get("declared_in"),
                               "state": "ran" if reused else "not_started", "outcome": "total" if reused else "none"}
            work.extend(receipts.values())
            if cached and not retry:
                outcomes.update(cached["outcomes"])
                ui_controls.extend(_control_counts([test for test in tests if test]))  # None: a run never picked
                ui_gaps.extend(cached.get("ui_gaps", []))
                bus.emit("analyzer.finished", f"{entry}: test execution reused", step=STEP, analyzer=entry,
                         languages=wanted, fresh=True)
                continue
            if planned["runs"] and not retry:  # nothing of it was asked, or what was is absorbed: nothing starts
                why = "; ".join(gap["detail"] for gap in absorbed) or "none of its commands was chosen to run"
                left(wanted, "not-run", why)
                bus.emit("log", f"{entry}: {why}", step=STEP, analyzer=entry, level="debug", languages=wanted)
                continue
            bus.emit("analyzer.started", f"{entry} for {', '.join(wanted)}", step=STEP, analyzer=entry,
                     languages=wanted)
            for gap in planned["gaps"]:
                say(gap["detail"], gap, entry)
            if not planned["runs"]:
                left(wanted, "not-run", "; ".join(gap["detail"] for gap in planned["gaps"]))
                bus.emit("analyzer.finished", f"{entry}: nothing to run", step=STEP, analyzer=entry, languages=wanted)
                continue
            for index in retry:
                for gap in by_root[roots[index]]["gaps"]:
                    if gap not in reported_services:
                        say(gap["detail"], gap)
                        reported_services.append(gap)
            result = None
            with egress.asking(entry):  # preflight BEFORE acquiring container engine so Kiri/engine.lock never leak
                pending, said_hosts = egress.preflight(project, planned["declared"]["hosts"])
            if pending:
                result = {"state": "failed", "cause": said_hosts[0]["detail"],
                          "remedy": "answer in the app, then analyze again", "gaps": said_hosts}
            if result is None:
                if not asked:  # the engine found goes to the first run, which ends it; the next ones find their own
                    asked["once"] = True
                    try:
                        asked["engine"] = container.find_engine()
                    except container.Gap as gap:
                        asked["gap"] = gap
                if "gap" in asked:
                    result = {"state": "gap", "cause": asked["gap"].cause, "remedy": asked["gap"].remedy}
            if result is None:
                # Preserve raw outputs from each batch and attempt.
                output = folder / f"retry-{cached['attempt'] + 1}" if cached else folder
                # One container for the runs of one environment that ask the same toolchains, whichever file says it.
                # shortcut: two ranges one release satisfies are apart, join them when the containers cost too much
                batches = [list(indices) for _, indices in groupby(retry, key=lambda index: (context_keys[index], {
                    (item["tool"], str(item["version"])) for item in planned["runs"][index].get("toolchains", ())}))]
                attempt_results, batch_gaps = [], []
                for indices in batches:
                    bus.progress(STEP, number, len(waiting), analyzer=entry, phase="tests",  # ends what the last one said
                                 message=f"{entry}: {len(retry)} runs of the tests in the container")
                    batch = {**planned, "runs": [planned["runs"][i] for i in indices]}
                    context, _ = contexts[indices[0]]
                    declared = by_root[roots[indices[0]]]
                    for index in indices:
                        for gap in contexts[index][1]:
                            say(gap["detail"], gap, entry)
                    current, said = _observe_tests(module, snapshot.root, project, batch, declared["services"], context,
                                                   output / f"batch-{indices[0]}" if len(batches) > 1 else output,
                                                   asked.pop("engine", None), bus.within(STEP, entry))
                    attempt_results.append(current)
                    if malformed(current):
                        continue
                    current["gaps"] = [_unanswered(gap, declared["facts"])
                                       if gap.get("kind") == "services_unreachable" else gap
                                       for gap in current.get("gaps") or ()]
                    current["gaps"].extend(_unapproved(said, current["gaps"]))
                    if current["state"] == "ran":
                        unreached = preparation.unreached(current["gaps"], planned["declared"])
                        current["gaps"] = [*current["gaps"], *unreached]
                        gaps = [*_service_gaps(said.services, declared["services"], declared["paths"], entry),
                                *_step_gaps(said.ci_steps)]
                        execution_cache.update_tests(tests, indices, batch["runs"], current)
                        execution_cache.retried(tests, indices, [*gaps, *current["gaps"]])
                        for i in indices:
                            receipt = tests[i] or {}
                            receipts[i].update(state=receipt.get("state", "equivalent" if receipt else "not_started"),
                                               outcome="total" if execution_cache.finished(receipt) else "none")
                        batch_gaps.extend(gaps)
                result = _batch_result(attempt_results)
            else:
                batch_gaps = []
            broken = malformed(result)
            if broken:
                detail = f"{entry} returned a result that breaks the observer contract: {broken}; nothing is kept"
                say(detail, {"kind": "observer-malformed", "detail": detail}, entry)
                bus.emit("analyzer.finished", f"{entry} failed", step=STEP, analyzer=entry, level="error",
                         cause=detail, remedy="fix the observer's result (the contract is dynamic/__init__.py's)",
                         languages=wanted)
                left(wanted, "failed", detail)
                if cached:
                    ui_controls.extend(_control_counts([test for test in tests if test]))
                    ui_gaps.extend(cached.get("ui_gaps", []))
                    outcomes.update({language: outcome for language, outcome in cached["outcomes"].items()
                                     if outcome["state"] == "observed"})
                continue
            # a declared host a failed restore of the run could not reach: one gap naming it, whichever observer ran
            existing_gaps = list(result.get("gaps") or ())
            result["gaps"] = [*existing_gaps, *(gap for gap in preparation.unreached(existing_gaps, planned["declared"])
                                                if gap not in existing_gaps)]
            if result["state"] != "ran":
                cause = result["cause"] if result["state"] == "failed" else \
                    f"the tests run only in a container: {result['cause']}"
                for gap in result.get("gaps") or ():
                    say(gap["detail"], gap, entry)
                bus.emit(*(("analyzer.finished", f"{entry} failed") if result["state"] == "failed" else
                           ("analyzer.unavailable", f"{entry} cannot run here")), step=STEP, analyzer=entry,
                         level="error" if result["state"] == "failed" else "warning", cause=cause,
                         remedy=result["remedy"], languages=wanted)
                left(wanted, "failed" if result["state"] == "failed" else "unavailable", cause, result["remedy"])
                if cached:
                    ui_controls.extend(_control_counts([test for test in tests if test]))
                    ui_gaps.extend(cached.get("ui_gaps", []))
                    # An unavailable retry cannot invalidate calls already observed on this snapshot.
                    outcomes.update({language: outcome for language, outcome in cached["outcomes"].items()
                                     if outcome["state"] == "observed"})
                continue
            attempt_tests = result["runs"]
            combined_tests = [test for test in tests if test and "state" in test]
            ui_controls.extend(_control_counts(combined_tests or attempt_tests))
            refreshed = {test.get("declared_in") or test["root"] for test in combined_tests
                         if (test.get("controls") or {}).get("status") == "observed"}
            control_gaps = [gap for gap in cached.get("ui_gaps", []) if gap.get("path") not in refreshed]
            control_gaps.extend(gap for gap in result["gaps"] if gap["kind"].startswith("ui_controls_")
                                or gap["kind"] == "browser_unavailable")
            control_gaps = list({(gap["kind"], gap.get("path"), gap["detail"]): gap for gap in control_gaps}.values())
            ui_gaps.extend(control_gaps)
            ran_gaps = [*batch_gaps, *result["gaps"]]
            for gap in ran_gaps:
                say(gap["detail"], gap, entry)
            why = "; ".join(gap["detail"] for gap in result["gaps"])
            if not any(test["state"] in TESTS[:3] for test in result["runs"]):
                left(wanted, "not-run", f"no test ran: {why or 'the observer ran none'}")
                if cached:
                    outcomes.update({language: outcome for language, outcome in cached["outcomes"].items()
                                     if outcome["state"] == "observed"})
                bus.emit("analyzer.finished", f"{entry}: no test ran", step=STEP, analyzer=entry, level="warning",
                         cause=f"no test ran: {why or 'the observer ran none'}",
                         remedy="see the gaps of the run", languages=wanted)
                continue
            sites = execution_cache.merge_sites(cached.get("sites", []), result.get("sites") or [])
            protocol_events = execution_cache.merge_protocol_events(
                cached.get("protocol_events", []), result.get("protocol_events") or [],
            )
            bus.progress(STEP, number, len(waiting), analyzer=entry, phase="join",
                         message=f"{entry}: {len(sites)} observed sites to place")
            at = datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
            from daodan.core.snapshot_store import logical_digest
            record_protocol_stores(manifest, logical_digest(snapshot.store), entry, name, at, protocol_events)
            for language in wanted:
                rows, facts = join(snapshot, language, sites, edges, module)
                facts = {"resolver": name, "at": at, "tests": combined_tests or attempt_tests, **facts}
                if not rows:
                    if seen[language].get("observed"):
                        code_graph.write_observed(snapshot, store, language, [], facts)
                    placed = _unplaced(snapshot, language, sites, facts)
                    outcomes[language] = {"state": "not-observed", "reason": placed + (f"; {why}" if why else "")}
                    continue
                outcomes[language] = _outcome(code_graph.write_observed(snapshot, store, language, rows, facts))
            execution_cache.save(cache_file, expected, tests, {language: outcomes[language] for language in wanted},
                                 at, sites, cached.get("attempt", 0) + 1, control_gaps, protocol_events)
            told = ", ".join(f"{language}: {_told(outcomes[language])}" for language in wanted)
            bus.emit("analyzer.finished", f"{entry}: {told}", step=STEP, analyzer=entry, languages=wanted)
        found[APP] = offered(None, record)
        found[STAGES] = stage_alternatives(record)
        (manifest.parent / RUNS).mkdir(parents=True, exist_ok=True)
        _write_json_atomic(manifest.parent / RUNS / OFFERED, found)
        _write_json_atomic(manifest.parent / RUNS / BASE, base(record, found))
        if skipped:
            return {"languages": {}, "requested": False, "skipped": skipped}
        every = [one for alternatives in found.values() for one in alternatives]
        for choice in choices or ():  # one the person chose that this analysis no longer offers runs nothing
            if choice["kind"] in ("tests", "starts") and choice["source"] is not None and not any(
                    _same(choice, one) for one in every):
                work.append({"analyzer": APP if choice["kind"] == "starts" else "commands",
                             "root": choice["root"], "runner": choice.get("runner"),
                             "declared_in": choice.get("declared_in"), "state": "no_longer_offered", "outcome": "none"})
                detail = (f"{choice['root']} ({choice['runner'] or 'its start'}): the command chosen to run "
                          f"({choice['source']}, {choice['declared_in'] or 'the convention'}) is no longer offered: the "
                          "project changed, or its observer did not plan here; it does not run, choose again in the App")
                if choice["kind"] == "starts":
                    from . import recipe
                    recipe.gone(manifest.parent / RUNS / APP, choice)
                say(detail, {"kind": "chosen_command_gone", "path": choice["root"], "runner": choice["runner"],
                             "source": choice["source"], "declared_in": choice["declared_in"], "detail": detail})
        for test in arbitrary(record):  # a command no observer took is said, not dropped; a proposal runs nowhere yet
            if test.get("grade") != commands.GRADES["assistant"] and not any(
                    slot(one) == slot(test) and one["declared_in"] == test.get("declared_in") for one in every):
                detail = (f"{slot(test)[0]}: `{shlex.join(test['argv'])}` ({test.get('declared_in')}) does not run: no "
                          "observer took it. One does where the folder is exactly a unit of the project, in a language "
                          "that has its static graph and whose recorder follows the processes a command starts (not "
                          ".NET's: a `dotnet test` that builds undoes the recorder's rewrite)")
                say(detail, {"kind": "runner_not_observed", "path": slot(test)[0], "runner": test["runner"],
                             "detail": detail})
        bus.progress(STEP, len(waiting), len(waiting))
        staged = _stage_tests(manifest, snapshot, bus, say, record, choices, found[STAGES], work)
        starts = picked(found[APP], choices)
        # Keep the declarations for preparation. Only selected observer alternatives may authorize a check.
        suites = [one for name, group in found.items() if name not in (APP, STAGES) for one in group]
        explored = _app(manifest, snapshot, bus, say, record, starts, reported_services,
                        choices=choices, checks=picked(suites, choices), work=work, graphs=graphs)
        if explored.pop("revised", False):
            updated_record = script_discovery.proposed(manifest, commands.merged(premap.current(manifest), project))
            def read_file(rel: str) -> str:
                try:
                    found = confinement.read_source(snapshot.root, snapshot.root / rel, 32 * 2**20)
                    return found[1].decode("utf-8", errors="replace") if found else ""
                except (OSError, ValueError):
                    return ""
            refreshed = {name: (offered(by_entry[node["adapter"]], updated_record, files, read_file)
                                if (node := next((n for n in waiting if by_entry[n["adapter"]].NAME == name), None))
                                else group)
                         for name, group in found.items() if name not in (APP, STAGES)}
            refreshed[APP] = offered(None, updated_record)
            refreshed[STAGES] = stage_alternatives(updated_record)
            _write_json_atomic(manifest.parent / RUNS / OFFERED, refreshed)
        startup = explored.pop("sites", None)
        if startup is not None:  # the app reader owns the recorder that produced these calls
            from .app import STARTUP_OBSERVER as module
            at = datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
            for language in (language for language in module.LANGUAGES if language in graphs):
                rows, facts = join(snapshot, language, startup, edges, module)
                held = ((graphs[language].get("coverage") or {}).get("observed") or {}).get(APP)
                if not rows and not held:  # nothing to keep, nothing of an earlier start to replace
                    continue
                coverage = code_graph.write_observed(snapshot, store, language, rows,
                                                     {"resolver": resolver(module), "at": at, **facts}, run=APP)
                if rows or language in outcomes:
                    outcomes[language] = _with_app(outcomes.get(language), coverage, bool(rows))
                bus.emit("log", f"{APP}: {facts['joined']} calls of the windows' starts joined in {language}",
                         step=STEP, analyzer=APP, language=language)
    outcome = planning.outcome(work)
    return {"requested": True, "outcome": outcome, "work": work,
            "languages": outcomes, "app": explored, **({"stages": staged} if staged else {}),
            **({"ui_controls": ui_controls} if ui_controls else {}),
            **({"ui_gaps": ui_gaps} if ui_gaps else {})}


def _stage_tests(manifest: Path, snapshot, bus, say, record: dict, choices: list[dict] | None,
                 alternatives: list[dict], work: list[dict]) -> dict | None:
    """The stages the CI builds by name (`runner.stage_tests`), built in the container, their hosts asked about as an
    observer's: `{state, passed, failed, not_started}` and the runs in `RUNS/STAGES/STAGES.json`, each failure or stage
    that did not start a gap said; None where the pre-map states none."""
    from daodan.core import container, egress
    from daodan.core.run_store import _write_json_atomic
    from . import runner
    selected = {id(one) for one in (alternatives if choices is None else picked(alternatives, choices))}
    if not selected:
        return None
    stages = [test for test, one in zip(runner.stage_entries(record), alternatives, strict=True) if id(one) in selected]
    receipts = [{"analyzer": STAGES, "root": test["root"], "target": test["image"].get("target"),
                 "state": "not_started", "outcome": "none"} for test in stages]
    work.extend(receipts)
    out = manifest.parent / RUNS / STAGES
    bus.emit("analyzer.started", f"{STAGES}: the stages the CI builds by name", step=STEP, analyzer=STAGES)
    try:
        with egress.asking(STAGES), egress.within(str(Path(snapshot.store["root"]).resolve())):
            seen = runner.stage_tests(Path(snapshot.root), {**record, "tests": stages}, out)
            check_stages(seen, len(stages))
    except (TypeError, ValueError) as error:
        detail = f"{STAGES}: {error}"
        say(detail, {"kind": "tests_failed", "detail": detail}, STAGES)
        bus.emit("analyzer.finished", detail, step=STEP, analyzer=STAGES, level="error",
                 cause=str(error), remedy="check the stage results and run the observation again")
        return {"state": "failed", "cause": detail}
    except container.Gap as gap:
        say(f"{STAGES}: {gap.cause}", {"kind": "tests_not_started", "detail": f"{STAGES}: {gap.cause}"}, STAGES)
        bus.emit("analyzer.unavailable", f"{STAGES} cannot run here", step=STEP, analyzer=STAGES, level="warning",
                 cause=gap.cause, remedy=gap.remedy)
        return {"state": "unavailable", "cause": gap.cause}
    out.mkdir(parents=True, exist_ok=True)
    _write_json_atomic(out / f"{STAGES}.json", seen)
    for gap in seen["gaps"]:
        say(gap["detail"], gap, STAGES)
    counts = {state: sum(run["state"] == state for run in seen["runs"]) for state in ("passed", "failed", "not_started")}
    bus.emit("analyzer.finished", f"{STAGES}: " + ", ".join(f"{n} {state}" for state, n in counts.items() if n),
             step=STEP, analyzer=STAGES)
    for receipt, run in zip(receipts, seen["runs"], strict=False):
        receipt.update(state=run["state"], outcome="total" if run["state"] == "passed" else "none")
    return {"state": "ran", **counts}


def _app(manifest: Path, snapshot, bus, say, record: dict, picks: list[dict], told=(),
         choices: list[dict] | None = None, *, work: list[dict], graphs: dict | None = None,
         checks: list[dict] | None = None) -> dict:
    """The app the project declares in `record` (the pre-map with the project's commands), in the folders of `picks`
    (the starts picked, `picked`), started and explored in the container (`app.explore`), with what the CI gives the
    tests of its folder (`app.plan`'s `beside`): the controls it showed are kept beside the manifest for the entries.
    What did not run is a gap with its cause, never silence, but the gaps of the CI's services the observers' runs
    already said (`told`) are not said again; a failure of the exploration stops no other part of the step. Starts
    with none picked explore nothing and say no gap; what an earlier run of the snapshot saw stays (`app.record`).
    `{state, apps, kept}`, with `cause` and `remedy` where it did not run, and `reused` where the run of the same
    snapshot was kept."""
    from daodan.core import egress
    from daodan.core import entry_points
    from daodan.core.snapshot_store import logical_digest
    from . import app, module_runtime, start_dialogue
    project = str(Path(snapshot.store["root"]).resolve())  # the name `egress` asks under (`egress.project_of`)
    digest = logical_digest(snapshot.store)
    if record.get("starts") and not picks:  # nothing of it was asked: nothing starts, no gap
        from daodan.core import observed_entries
        app.record(manifest, {"apps": []}, manifest.parent / RUNS / APP, observed_entries.exploration_digest(digest, record))
        bus.emit("log", f"{APP}: none of its starts was chosen to run", step=STEP, analyzer=APP, level="debug")
        return {"state": "ran", "apps": 0, "kept": 0}
    try:  # the pages the frameworks declare, which the exploration opens too: none without the record of the entry points
        pages = entry_points.read_record(manifest).get("framework_entries", [])
    except (OSError, KeyError, TypeError, ValueError):
        pages = []
    if record.get("starts"):
        bus.emit("analyzer.started", f"{APP}: the plan of the starts in Kiri", step=STEP, analyzer=APP, phase="planning")

    def report(phase, **data):
        """A phase of the modules' run with its data (`module_runtime.Progress`, `runner.run_and_observe`): the
        interface writes the words. How far a tool is belongs beside the step's count, not in the chronicle."""
        if "unit" in data:
            return bus.within(STEP, APP)(phase, **data)
        bus.emit("log", " ".join((phase, *([data["root"]] if data.get("root") else ()))), step=STEP, analyzer=APP,
                 phase=phase, **data)

    try:
        with egress.asking(APP), egress.within(project):  # its hosts are asked about together, as an observer's
            def run(picks, choices, again=False):
                return app.explore(manifest, snapshot.root, record, digest, manifest.parent / RUNS / APP, pages=pages,
                                   picked=picks, choices=choices, checks=checks, report=report, graphs=graphs, again=again)

            # what the person alone has is asked in the chat, between two runs
            seen, last = start_dialogue.explore(run, record, picks, choices, project, lambda: (
                path.read_text(encoding="utf-8", errors="replace") for path in snapshot.paths.values()))
            check_apps(seen)
    except Exception as error:  # noqa: BLE001 - the exploration is one part of the step: the others stay
        cause = f"{type(error).__name__}: {error}"
        seen = {"state": "failed", "cause": cause, "remedy": "explore again", "apps": [], "kept": 0,
                "gaps": [{"kind": "explore_failed", "detail": f"the app could not be explored: {cause}"}]}
    revised = False
    if seen.get("state") == "ran" and not seen.get("reused"):
        from daodan.core.delegated_tasks import module_commands
        try:
            revised = module_commands.revise(manifest, last, manifest.parent / RUNS / APP) is not None
        except Exception as error:  # noqa: BLE001 - a revision proposal is optional and never fails observation
            bus.emit("log", "command revision unavailable", step=STEP, analyzer=APP, level="warning",
                     cause=type(error).__name__, remedy="check the configured profile and retry command revision")
    for gap in seen["gaps"]:
        if gap not in told:
            say(gap["detail"], gap, APP)
    if seen["state"] != "ran":
        bus.emit(*(("analyzer.finished", f"{APP} failed") if seen["state"] == "failed" else
                   ("analyzer.unavailable", f"{APP} cannot run here")), step=STEP, analyzer=APP,
                 level="error" if seen["state"] == "failed" else "warning", cause=seen["cause"], remedy=seen["remedy"])
    elif seen["apps"]:
        started = sum(one.get("state") in module_runtime.STARTED for one in seen["apps"])
        bus.emit("analyzer.finished", f"{APP}: {started} apps started, {seen['kept']} explored", step=STEP,
                 analyzer=APP, fresh=bool(seen.get("reused")))
    roots = {slot(one)[0] for one in picks}
    unexplored = {gap["path"] for gap in seen["gaps"] if gap.get("path")
                  and gap["kind"] in ("explore_failed", "output_withheld", app.WINDOW_GAP)}
    for one in seen["apps"]:
        root = slot(one)[0]
        roots.discard(root)
        probe = one.get("probe")
        window = one.get("window")
        partial = (one["state"] != "ready" or one.get("declared_in") in unexplored or one.get("exploration_incomplete")
                   or (window and (window.get("dialog") or not one.get("explored")))
                   or (probe and probe["status"] >= 400))
        outcome = "none" if one["state"] not in module_runtime.STARTED else "partial" if partial else "total"
        tests = [{key: check[key] for key in ("path", "state", "exit") if key in check}
                 for check in one.get("tests", ())]
        if outcome == "none" and any(check["state"] == "passed" for check in tests):
            outcome = "partial"
        work.append({"analyzer": APP, "root": root, "state": one["state"], "reused": bool(seen.get("reused")),
                     "outcome": outcome, **({"probe": probe} if probe else {}), **({"tests": tests} if tests else {})})
    work.extend({"analyzer": APP, "root": root, "state": "not_started", "outcome": "none"} for root in sorted(roots))
    return {key: seen[key] for key in ("state", "cause", "remedy", "reused") if seen.get(key)} | (
        {"sites": seen["sites"]} if isinstance(seen.get("sites"), list) else {}) | (
        {"revised": True} if revised else {}) | {  # even empty: it replaces
        "state": seen["state"], "apps": len(seen["apps"]), "kept": seen["kept"]}


def _unplaced(snapshot, language: str, sites: list[dict], facts: dict) -> str:
    """Why tests that ran gave no row of `language`, from what the recorder saw: sites in its files at no
    reference, sites only in files the snapshot does not hold, or no call from its files at all."""
    if facts.get("recorded"):
        roles = ", ".join(f"{role} {count}" for role, count in facts["unjoined"].items())
        return (f"the tests ran and the recorder saw {facts['recorded']} call sites in {language} files, none at a "
                f"reference of the static graph ({roles})")
    said = f"the tests ran and made no call from a {language} file of the project"
    outside = sorted({site["file"] for site in sites if site["file"] not in snapshot.rel})
    if outside:
        listed = ", ".join(outside[:3])
        said += f" (the recorder saw calls in {len(outside)} files the snapshot does not hold: {listed})"
    missed = (facts.get("files") or {}).get("not_executed")
    return said + (f"; the files with calls, which no test executed: {', '.join(missed[:5])}" if missed else "")


def _outcome(coverage: dict) -> dict:
    """A language's outcome from its coverage: the sites with an exact observed end, the rows, the holes they
    close."""
    seen = coverage.get("observed") or {}
    return {"state": "observed", "sites": seen.get("sites", 0), "edges": seen.get("edges", 0),
            "closed": sum((seen.get("closed") or {}).values())}


def _with_app(outcome: dict | None, coverage: dict, rows: bool) -> dict:
    """A language's outcome once the start of its windows wrote its calls (`coverage`, `write_observed`'s; `rows`,
    whether there were any): observed where they placed a call, with `fresh` naming the runs of this analysis, so
    that the rows of the others are said to be earlier (`AssembleGraph`); a tests' outcome that did not observe keeps
    its reason."""
    if outcome is None or outcome["state"] == "observed":
        tests = (outcome or {}).get("fresh", ["tests"]) if outcome else []
        return {**(outcome or {}), **_outcome(coverage), "fresh": [*tests, APP]}
    return {**outcome, **(_outcome(coverage) if rows else {}), "fresh": [APP]}


def _told(outcome: dict) -> str:
    if outcome["state"] != "observed":
        return outcome["reason"]
    return f"{outcome['sites']} sites observed, {outcome['closed']} holes closed"
