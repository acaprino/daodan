"""The derived pass: its analyzers, built from the adapters' declarations (`ENGINES`), its plan, one
stage after another in its own process (`run_pass`), an indexer's stage (`index_stage`), and the pass's state and
lifecycle beside the snapshot (`edge_state`, `ensure_edges`, `reset_pass`, `stop_pass`).

`ENGINES` is built last: an adapter imports `resolve_edges` back, which takes this module's other names."""
from __future__ import annotations

import contextlib
import glob
import hashlib
import importlib.util
import json
import os
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import replace
from datetime import datetime, timezone
from functools import cache
from pathlib import Path
from types import ModuleType
from typing import NamedTuple

from daodan.core import analyzer_strategy, engine_tools
from daodan.core.snapshot_store import logical_digest, open_snapshot
from daodan.core.engine_tools import free_memory, node_environment
from daodan.core.edge_store import default_edge_store, read_edge_store
from daodan.core.parser_identity import BACKENDS
from daodan.core.tree_scope import program
from daodan.formats import register

SCRIPT_DIR = Path(__file__).resolve().parent
PACKAGE_ROOT = SCRIPT_DIR.parents[1]
PROJECT_FILES = {None: register.BUILD_FILES}  # what a run's cache key names (`_inputs`)


# What a stage's diagnostics say when it ran out of memory, in lower case.
MEMORY_EXHAUSTED = ("memoryerror", "out of memory", "outofmemoryerror", "bad_alloc", "cannot allocate memory")

INCOMPLETE_GAP_KINDS = analyzer_strategy.INCOMPLETE_GAP_KINDS

# What to do for a stage that did not start, or ended, for want of memory.
MEMORY_REMEDY = "close programs, then start the analysis again: the analyzers that are done are not run again"

# Seconds one analyzer may work in its containers, over all its units, folders and repeated runs
# (`container.StageTime`). It is what the longest single run may take by its own limits (`indexers.typescript`: an hour
# to prepare, three to index): a project of one unit keeps the limits of its phases, one of twenty has a bound.
TIME_LIMIT = 4 * 3600

STEP = "link_calls"  # the pipeline step whose events the pass emits (`pipeline.LinkCalls`)
# Files the derived pass leaves beside the edge store.
REPORT_NAME = "engine-report.json"
_EDGE_STATUS = {}
_EDGE_STATUS_LOCK = threading.Lock()


def running_record(manifest: Path) -> Path:
    """Where the pass over `manifest` records its process, by the manifest's path: in Daodan's shared directory,
    never beside the manifest. The store lies in the analyzed project's folder, where any file may have come with
    the project, and the process this record names is the one a new snapshot ends."""
    key = os.path.normcase(str(Path(manifest).resolve())).encode("utf-8")
    return engine_tools.shared_cache_dir() / "passes" / f"{hashlib.sha256(key).hexdigest()[:32]}.json"


LOG_NAME = "engine-pass.log"


# What to do for a language the snapshot holds and did not parse (`unparsed`).
PARSER_INSTALL = ("install the snapshot's parser packages (requirements.txt beside snapshot.py) and write the "
                  "snapshot again")


def _statuses(connection) -> dict[str, dict[str, int]]:
    """The snapshot's files per language and parse status."""
    held: dict[str, dict[str, int]] = {}
    for language, status, files in connection.execute(
            "SELECT language, status, COUNT(*) FROM sem_coverage WHERE language IS NOT NULL GROUP BY language, status"):
        held.setdefault(language, {})[status] = files
    return held


def snapshot_plan(connection) -> dict:
    """The plan (`pipeline.plan`) of the snapshot's files, per language and parse status."""
    from daodan.core.pipeline import plan as planning
    return planning.plan(planning.coverage(connection))


def pass_languages(connection) -> list[str]:
    """The languages the pass serves: every one the snapshot holds a file of, parsed or not (`unparsed`), and those
    of an analyzer whose graph is built from files of other languages (`SNAPSHOT_LANGUAGES`, the stylesheet graph)
    when the snapshot holds one: the languages of the plan's `read_code` and `link_calls` nodes."""
    from daodan.core.pipeline import plan as planning
    return sorted({language for node in snapshot_plan(connection)["nodes"] if node["step"] in (planning.READ_CODE, STEP)
                   for language in node["on"]["languages"]})


def unparsed(connection) -> dict[str, str]:
    """The snapshot's languages without one parsed file, each with why: a stage places an index on the snapshot's
    references, which only a parsed file has, so no stage starts for them. A stylesheet's reader gives no syntax tree
    (`parser_identity.BACKENDS`): `lexical` is how its files are read, and the analyzer that serves them needs no more."""
    out = {}
    for language, files in _statuses(connection).items():
        rest = {status: count for status, count in sorted(files.items()) if status != "excluded"}
        read = {"ast", "partial"}  # a partial file is read around its syntax error
        if BACKENDS.get(language) == "stylesheet":
            read.add("lexical")
        if rest and not read & set(rest):
            out[language] = (f"none of the {sum(rest.values())} {language} files was parsed by the snapshot ("
                             + ", ".join(f"{status}: {count}" for status, count in rest.items()) + ")")
    return out


def no_analyzer(connection) -> dict[str, int]:
    """The snapshot's languages no analyzer lists, each with its files: in the snapshot, in no graph (the plan's
    `no-analyzer` gaps). A graph built from files of other languages (`SNAPSHOT_LANGUAGES`, the stylesheet graph's)
    serves a language whose files the snapshot reads no code of; the code of one it does read (an Astro file's
    script) needs an analyzer of its own."""
    return {gap["language"]: gap["files"] for gap in snapshot_plan(connection)["gaps"] if gap["kind"] == "no-analyzer"}


def _process_alive(pid: int) -> bool:
    if type(pid) is not int or pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return False
            return code.value == 259  # STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _process_started(pid: int) -> str | None:
    """When the system says the process `pid` started, in the system's own words, which tell it from a later process
    given the same number: on Linux the boot and the start in its clock ticks (`/proc/<pid>/stat`, field 22), on
    Windows the creation time. None for no process, and where the system gives it through no file or call of its own
    (macOS): `psutil.Process.create_time` reads it everywhere, and is no dependency of Daodan's."""
    if type(pid) is not int or pid <= 0:
        return None
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return None
        try:
            created, *others = (wintypes.FILETIME() for _ in range(4))
            if not kernel32.GetProcessTimes(handle, ctypes.byref(created), *map(ctypes.byref, others)):
                return None
            return str(created.dwHighDateTime << 32 | created.dwLowDateTime)
        finally:
            kernel32.CloseHandle(handle)
    try:
        # After the name, which may hold spaces and parentheses, every field is a number: the start is the 20th.
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace")
        boot = Path("/proc/sys/kernel/random/boot_id").read_text(encoding="ascii").strip()
        return f"{boot}:{stat.rpartition(')')[2].split()[19]}"
    except (OSError, IndexError):
        return None


def _pass_alive(marker: dict) -> bool:
    """Whether the process a running record names is the pass it recorded: it lives, and it started when the record
    says (`process_started`), where the record and the system both say when. A record with an exit code is of a pass
    that ended, whatever process has its number now: after a restart, or once the number is given again."""
    pid = marker.get("pid")
    if type(marker.get("exit_code")) is int or not _process_alive(pid):
        return False
    recorded = marker.get("process_started")
    return recorded is None or _process_started(pid) in (None, recorded)


def pass_state(manifest: Path) -> dict | None:
    """The pass in flight or the last one finished beside the manifest, without opening it.

    `running` while the recorded process lives (`_pass_alive`); `finished` after a pass that
    reported, with its per-language outcomes; `stopped` after `stop_pass`;
    `failed` when it ended without a report. None when no pass ever started.
    """
    manifest = Path(manifest)
    running = running_record(manifest)
    report = manifest.with_name(REPORT_NAME)
    marker = {}
    if running.is_file():
        try:
            marker = json.loads(running.read_text(encoding="utf-8"))
            if not isinstance(marker, dict):
                marker = {}
        except (OSError, ValueError):
            marker = {}
        if _pass_alive(marker):
            return {"state": "running", "pid": marker.get("pid"), "started_at": marker.get("started_at")}
    if report.is_file():
        try:
            last = json.loads(report.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            last = None
        if not isinstance(last, dict) or last.get("pass") is not True or not isinstance(last.get("languages", {}), dict):
            return {"state": "failed", "reason": "the engine pass report is unreadable; retry the analysis"}
        if last.get("stopped"):
            return {"state": "stopped", "reason": last.get("reason")}
        outcomes = last.get("languages", {})
        if not all(isinstance(outcome, dict) and isinstance(outcome.get("state"), str)
                   for outcome in outcomes.values()):
            return {"state": "failed", "reason": "the engine pass report has invalid language outcomes; retry the analysis"}
        assembly = last.get("assembly", {})
        if not isinstance(assembly, dict) or ("assembly" in last and assembly.get("state") not in
                                              ("ready", "partial", "failed")):
            return {"state": "failed", "reason": "the engine pass report has an invalid assembly verdict; retry the analysis"}
        complete = last.get("pipeline_complete")
        code = marker.get("exit_code")
        # Older detached reports end at Analyze. Replay once to establish completion through Union.
        legacy_partial = complete is None and (running.is_file() or ("started_at" in last and "finished_at" not in last))
        settled_exit = code == 1 and complete is True and (not last.get("available") or assembly.get("state") == "failed")
        if complete is False or legacy_partial or (type(code) is int and code != 0 and not settled_exit):
            return {"state": "failed", "languages": outcomes, "reason": "the engine pass did not finish the pipeline"
                    + (f" (exit code {code})" if type(code) is int else "") + "; see " + LOG_NAME}
        return {"state": "finished", "languages": last.get("languages") or {},
                **{key: last[key] for key in ("complete", "failed_steps", "module_graph", "assembly") if key in last}}
    if running.is_file():
        code = marker.get("exit_code")
        return {"state": "failed", "reason": "the engine pass ended without a report"
                + (f" (exit code {code})" if type(code) is int else "") + "; see " + LOG_NAME}
    return None


STATE_ORDER = ("missing", "failed", "partial", "fresh", "unavailable")


def _status_inventory(manifest: Path, store_path: Path) -> tuple:
    """Reuse fully validated edge metadata only while both databases have the same trusted identity."""
    from daodan.core.store_graph import database_stamp

    def stamps():
        try:
            return database_stamp(manifest), database_stamp(store_path)
        except OSError:
            return None, None

    before = stamps()
    key = (manifest, *before) if all(before) else None
    with _EDGE_STATUS_LOCK:
        saved = _EDGE_STATUS.get(key)
    if saved is not None and stamps() == before:
        return saved
    with open_snapshot(manifest) as store:
        if store.format != "sqlite" or store.connection is None:
            return store.format, (), {}, None, None, ()
        binding, stale, external = None, None, {}
        if store_path.is_file():
            _edges, loaded, reason = read_edge_store(store_path, store)
            binding, stale = (loaded, None) if reason is None else (None, reason)
            # Keep one site per package and source file, never cache the whole edge population.
            for edge in _edges or ():
                package = edge.get("external")
                if not package or edge.get("confidence") == "uncertain" or not edge.get("reference_id"):
                    continue
                identity = (edge["language"], edge["file"], package["manager"], package["package"], package["version"])
                external.setdefault(identity, {**package, "language": edge["language"], "path": edge["file"]})
        value = (store.format, pass_languages(store.connection), no_analyzer(store.connection), binding,
                 stale, tuple(external.values()))
    if key is not None and stale is None and stamps() == before:
        with _EDGE_STATUS_LOCK:
            if len(_EDGE_STATUS) >= 8:
                _EDGE_STATUS.pop(next(iter(_EDGE_STATUS)))
            _EDGE_STATUS[key] = value
    return value


def indexed_dependencies(manifest: Path) -> tuple[dict | None, list[dict], bool]:
    """Return installed Python distributions, external references and incomplete index coverage.

    Read the same bound revision for all languages. A stale producer invalidates only its own evidence.
    """
    from daodan.core import confinement
    path = default_edge_store(manifest)
    if not path.is_file():
        return None, [], False
    try:
        confinement.reject_link_chain(path)
        _, served, _, binding, stale, external = _status_inventory(manifest, path)
        if stale or not binding:
            return None, [], True
        entries = binding.get("languages") or {}
        needed = {row["language"] for row in external}
        if "python" in entries or "python" in served:
            needed.add("python")
        usable = configured_languages(manifest, {
            lang: entries[lang] for lang in needed if lang in entries
            and entries[lang].get("state") in ("fresh", "partial") and from_source(lang, entries[lang])
        })
        missing = any(usable.get(lang, {}).get("state") != "fresh" for lang in needed)
        references = [{**row, "source": usable[row["language"]]["engine"]}
                      for row in external if row["language"] in usable]
        entry = usable.get("python", {})
        indexer = entry.get("indexer", {})
        packages, targets = indexer.get("installed_packages"), indexer.get("uv_targets")
        environment = ({"source": entry["engine"], "packages": packages or {},
                        **({"uv_targets": targets} if targets else {})} if packages or targets else None)
        return environment, references, missing
    except (OSError, ValueError, KeyError, TypeError):
        return None, [], True


def edge_state(manifest: Path) -> dict:
    """Report the derived edge store and its pass without touching either.

    `languages` holds one state per snapshot language an engine covers: `fresh`
    or `partial` after an incomplete restore, with its `coverage`; `unavailable` or `failed` from the last
    pass; `running` while a pass may still reach it; `missing` otherwise, also when
    the store's entry came from a former source. The overall state is `running`,
    `stopped` or `stale` (store bound to another revision) when one applies, else
    the first state in `STATE_ORDER` that a language holds.
    Every state carries `coverage`, each store entry's by language, and `no_analyzer`
    when the snapshot holds languages no engine covers, each with its files.
    """
    manifest = Path(manifest)
    store_path = default_edge_store(manifest)
    base = {"edges_store": store_path.as_posix()}
    storage_format, served, unserved, binding, stale, _ = _status_inventory(manifest, store_path)
    if storage_format != "sqlite":
        return {**base, "state": "unavailable", "format": storage_format,
                "reason": "a JSON manifest holds no reference table"}
    last = pass_state(manifest) or {}
    running = last.get("state") == "running"
    entries = configured_languages(manifest, (binding or {}).get("languages") or {})
    outcomes = last.get("languages") or {}
    languages = {}
    for language in served:
        if language not in ENGINE_LANGUAGES:
            continue
        if language in entries and from_source(language, entries[language]):
            entry = entries[language]
            state, outcome = entry["state"], outcomes.get(language) or {}
            if state == "partial" and not entry.get("reason"):
                # A pass publishes as it goes: running, then what its stage ended as.
                state = "running" if running else \
                    outcome["state"] if outcome.get("state") in ("failed", "unavailable") else "failed"
            languages[language] = {"state": state, "engine": entry["engine"], "coverage": entry.get("coverage")}
            if state == "partial":
                languages[language]["reason"] = entry["reason"]
            if state in ("failed", "unavailable"):
                languages[language]["reason"] = outcome.get("reason") or (
                    "the pass ended before this language's stage finished; the next pass resumes from what it "
                    "proved")
        elif language in outcomes and not running and outcomes[language]["state"] not in ("fresh", "partial"):
            # Only the store proves edges; a report can only say why there are none.
            languages[language] = dict(outcomes[language])
        elif last.get("state") == "failed":
            languages[language] = {"state": "failed", "reason": last.get("reason")}
        else:
            languages[language] = {"state": "running" if running else "missing"}
    if running:
        result = {**base, "state": "running", "pid": last.get("pid"), "started_at": last.get("started_at")}
    elif last.get("state") == "stopped":
        result = {**base, "state": "stopped", "reason": last.get("reason")}
    elif last.get("state") == "failed":
        result = {**base, "state": "failed", "reason": last["reason"]}
    elif stale is not None:
        result = {**base, "state": "stale", "reason": stale}
    else:
        states = {value["state"] for value in languages.values()}
        state = next((name for name in STATE_ORDER if name in states), "fresh" if last else "missing")
        result = {**base, "state": state}
        first = next((value for value in languages.values() if value["state"] == state), {})
        for key in ("reason", "install", "memory"):
            if first.get(key):
                result[key] = first[key]
        if state == "missing" and "reason" not in result:
            result["reason"] = "no engine pass has run for this snapshot"
    if binding is not None:
        result.update(engine=binding.get("engine"), created_at=binding.get("created_at"))
    result["languages"] = languages
    obsolete = superseded_languages(entries)
    result["coverage"] = {language: entry["coverage"] for language, entry in entries.items()
                          if entry.get("coverage") and language not in obsolete}
    if unserved:
        result["no_analyzer"] = unserved
    outdated = any(item["state"] in ("fresh", "partial") and languages.get(language, {}).get("state") != item["state"]
                   for language, item in outcomes.items())
    if "assembly" in last and not running and stale is None and not outdated:
        result["assembly"] = last["assembly"]
    return result


INDEXER_INSTALL = "install Daodan's packages (requirements.txt beside snapshot.py) in the Python that runs it"


def superseded_languages(entries: dict, *, manifest: Path | None = None) -> set[str]:
    """Languages produced by a different adapter or model, when the current manifest is supplied."""
    obsolete = {language for language, entry in entries.items() if "indexer" in entry and not from_source(language, entry)}
    if manifest is not None:
        obsolete.update(entries.keys() - configured_languages(manifest, entries).keys())
    return obsolete


class EngineSpec(NamedTuple):
    """One analyzer of the derived pass: its languages and what its stage needs.

    The entry names its adapter module under `indexers/` (`indexer`): its stage runs that indexer and builds
    the graph of its languages (`index_stage`). One that `needs_container` builds the project, which happens
    only in a container: the stage finds the container engine before the indexer starts. A stage needs the
    snapshot's parser (`IMPORT` is the module that shows it is there, `INSTALL` what to do without it).
    """

    name: str
    languages: tuple[str, ...]
    module: str
    install: str
    indexer: str = ""
    needs_container: bool = False

    @property
    def min_free(self) -> int:
        """The free memory the stage starts with: its adapter's `MIN_FREE`."""
        return self.strategy.descriptor.min_free

    @property
    def strategy(self) -> analyzer_strategy.CodeGraphStrategy:
        return analyzer_strategy.adapter_for(self.indexer)

    @property
    def descriptor(self) -> analyzer_strategy.AnalyzerDescriptor:
        d = self.strategy.descriptor
        if (d.name, d.emits_languages, d.needs_container) == (self.name, self.languages, self.needs_container):
            return d
        reads = tuple(dict.fromkeys((*self.languages, *d.snapshot_languages)))
        return replace(d, name=self.name, emits_languages=self.languages, reads_languages=reads,
                       needs_container=self.needs_container)

    @classmethod
    def of(cls, strategy: analyzer_strategy.CodeGraphStrategy) -> EngineSpec:
        d = strategy.descriptor
        return cls(d.name, d.emits_languages, d.parser, d.install or INDEXER_INSTALL, d.indexer, d.needs_container)


@cache
def adapter_fingerprint(indexer: str) -> str:
    """Identify the installed code and pins that produce this adapter's rows. Project files never enter this hash."""
    adapters = SCRIPT_DIR / "indexers"
    files = {SCRIPT_DIR / "code_graph.py", *(SCRIPT_DIR / "preparation").glob("*.py"), SCRIPT_DIR / "engine_tools.py",
             adapters / "runtime.py", adapters / f"{indexer}.py", *adapters.glob(f"{indexer}_*.*")}
    files.add(SCRIPT_DIR / "analyzer_strategy.py")
    for pattern in analyzer_strategy.adapter_for(indexer).descriptor.helpers:
        files.update(SCRIPT_DIR.glob(pattern))
    digest = hashlib.sha256()
    for path in sorted(files):
        digest.update(path.relative_to(SCRIPT_DIR).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).digest())
    return digest.hexdigest()


def from_source(language: str, entry: dict) -> bool:
    """An older index stays readable, but is reused only with the exact engine pin and the adapter that wrote it."""
    spec = ENGINE_LANGUAGES.get(language)
    if spec is None or entry.get("adapter_digest") != adapter_fingerprint(spec.indexer):
        return False
    indexer = entry.get("indexer")
    if not isinstance(indexer, dict):
        return False
    version = spec.strategy.expected_version(indexer)
    return version is not None and indexer.get("version") == version and entry.get("engine") == f"{spec.name}@{version}"


def configured_languages(manifest: Path, entries: dict) -> dict:
    """Keep stored edges whose adapter still receives the same model facts."""
    bound = {language: entry for language, entry in entries.items() if entry.get("options_digest")}
    if not bound:
        return entries
    from daodan.core import premap
    kept = {language: entry for language, entry in entries.items() if language not in bound}
    try:
        record = premap.load_record(manifest)
    except (OSError, ValueError):
        return kept
    expected = {}
    for language, entry in bound.items():
        spec = ENGINE_LANGUAGES.get(language)
        if spec is not None and spec not in expected:
            try:
                options, _, resolutions = _model_options(spec, spec.strategy, record)
                expected[spec] = _key(options | resolutions)
            except (ImportError, ValueError, TypeError, KeyError):
                expected[spec] = None
        if entry.get("options_digest") == expected.get(spec):
            kept[language] = entry
    return kept


ALLOW_ALL_HOSTS = "--dangerously-allow-all-hosts"  # the command line's flag, handed to the processes of its analysis


def stage_command(spec: EngineSpec, manifest: Path, report_path: Path) -> list[str] | None:
    """The command that runs one engine's stage with this interpreter, as the pass itself runs (`engine_command`): it
    holds the packages Daodan declares and the parser that wrote the snapshot. None when it cannot import the engine."""
    if importlib.util.find_spec(spec.module) is None:
        return None
    # faulthandler puts a hard crash's traceback in the pass log.
    return [sys.executable, "-B", "-X", "faulthandler", "-m", "daodan.core.resolve_edges", str(manifest),
            "--engine", spec.name, "--compact", "--report-out", str(report_path)]


def engine_command(manifest: Path, report_path: Path, run_commands: str | None = None,
                   allow_all_hosts: bool = False) -> list[str]:
    """The detached pass: this interpreter runs one stage per engine, one after another, and the dynamic step runs
    `run_commands` (`dynamic.RUN_COMMANDS`), omitted to use `dynamic.DEFAULT`. `allow_all_hosts`
    hands the pass the command line's flag (`ALLOW_ALL_HOSTS`), said only when it is set."""
    return [sys.executable, "-B", "-X", "faulthandler", "-m", "daodan.core.resolve_edges", str(manifest),
            "--pass", "--report-out", str(report_path),
            *(["--run-commands", run_commands] if run_commands is not None else []),
            *([ALLOW_ALL_HOSTS] if allow_all_hosts else [])]


def _unparsed_needs(connection) -> dict[str, str]:
    """`unparsed` as the plan's `failed`: the reading's node of each language the snapshot did not parse, with why."""
    from daodan.core.pipeline import plan as planning
    return {planning.node_of({"language": language}): reason for language, reason in unparsed(connection).items()}


def pass_plan(manifest: Path) -> tuple[list[tuple[EngineSpec, list[str]]], dict, str]:
    """The engines that serve the languages of the plan's resolve nodes whose parser did run, each with them, and
    the entries already fresh."""
    from daodan.core.pipeline import plan as planning
    manifest = Path(manifest)
    with open_snapshot(manifest) as store:
        nodes = [node for node in snapshot_plan(store.connection)["nodes"] if node["step"] == STEP]
        failed = _unparsed_needs(store.connection)
        digest = logical_digest(store)
        fresh = {}
        if default_edge_store(manifest).is_file():
            _edges, binding, reason = read_edge_store(default_edge_store(manifest), store)
            if reason is None:
                fresh = {language: entry for language, entry in configured_languages(manifest, binding.get("languages") or {}).items()
                         if entry.get("state") == "fresh" and from_source(language, entry)}
    specs = {spec.name: spec for spec in ENGINES}
    plan = [(specs[node["adapter"]], [language for language in node["on"]["languages"]
                                      if language not in planning.blocked(node, failed)]) for node in nodes]
    return [(spec, wanted) for spec, wanted in plan if wanted], fresh, digest


def run_pass(manifest: Path, report_path: Path, bus=None) -> dict:
    """Run each engine's stage in turn and record per language what came of it.

    A language already fresh in the store is not asked again; one the snapshot did
    not parse is `unavailable`, with no stage. Before a stage the free memory is
    checked; after a stage that ran out of memory no other starts.
    The report is rewritten after every stage, so the state shows progress, and
    each analyzer says on `bus` (`pipeline.events`) when it starts and how it ends.
    """
    from daodan.core.pipeline import events
    manifest = Path(manifest).resolve()
    from daodan.core import premap
    premap.check_output(manifest, report_path)
    premap.current(manifest)
    pipeline_run = bus is not None
    bus = bus or events.Bus(manifest.with_name(events.JOURNAL))
    plan, fresh, digest = pass_plan(manifest)
    report = {"pass": True, "manifest_digest": digest, "languages": {}, "engines": {},
              "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    if pipeline_run:
        report["pipeline_complete"] = False
    outcomes = report["languages"]
    from daodan.core.pipeline import plan as planning
    with open_snapshot(manifest) as store:
        nodes = [node for node in snapshot_plan(store.connection)["nodes"] if node["step"] == STEP]
        failed = _unparsed_needs(store.connection)
    specs = {spec.name: spec for spec in ENGINES}
    stopped = {language: (specs[node["adapter"]], *why) for node in nodes
               for language, why in planning.blocked(node, failed).items()}
    for language, (spec, needed, reason) in sorted(stopped.items()):  # a resolver does not start without its parser
        _not_fresh(bus, spec, [language], outcomes, "unavailable", reason, PARSER_INSTALL, needed)
    exhausted = None
    for number, (spec, wanted) in enumerate(plan, 1):
        bus.progress(STEP, number - 1, len(plan), analyzer=spec.name, message=f"{spec.name}: {', '.join(wanted)}")
        if all(language in fresh for language in wanted):
            outcomes.update({language: {"state": "fresh", "engine": fresh[language]["engine"]} for language in wanted})
            bus.emit("analyzer.finished", f"{spec.name}: already fresh", step=STEP, analyzer=spec.name,
                     languages=wanted, fresh=True)
            continue
        bus.emit("analyzer.started", f"{spec.name} for {', '.join(wanted)}", step=STEP, analyzer=spec.name,
                 languages=wanted)
        free, remedy, memory = free_memory(), None, None
        if exhausted:
            reason, state, install, remedy = f"not started: {exhausted}", "failed", None, MEMORY_REMEDY
        elif free is not None and free < spec.min_free:
            reason, state, install = (f"not enough memory: {free / 2**30:.1f} GB of memory free; {spec.name} starts with "
                                      f"at least {spec.min_free / 2**30:.1f} GB"), "failed", None
            remedy, memory = MEMORY_REMEDY, {"free": free, "needed": spec.min_free}
        else:
            started = time.monotonic()
            state, reason, install, stage = _launch(spec, wanted, manifest)
            if stage is not None:
                # How long the stage took, its process included: the measure a time limit per analyzer needs.
                report["engines"][spec.name] = {**compact_report(stage),
                                                "seconds": round(time.monotonic() - started, 1)}
                for gap in stage.get("gaps") or ():
                    bus.emit("gap", gap.get("detail") or gap["kind"], step=STEP, analyzer=spec.name, gap=gap)
                if stage.get("memory_exhausted"):
                    exhausted, remedy = f"the {spec.name} engine ran out of memory", MEMORY_REMEDY
            if state is None:
                for language in wanted:
                    # Only what the stage reports is fresh: a language it does not list has no outcome.
                    entry = (stage.get("languages") or {}).get(language) or {
                        "state": "missing", "reason": f"the {spec.name} stage reported no outcome for {language}"}
                    outcomes[language] = {"state": entry["state"], "engine": stage.get("engine"),
                                          **({"reason": entry["reason"]} if entry.get("reason") else {})}
                _write_report(report_path, report)
                success = {"fresh": "total", "partial": "partial"}
                result = planning.outcome([{"outcome": success.get(outcomes[language]["state"], "none")}
                                           for language in wanted])
                bus.emit("analyzer.finished", f"{stage.get('engine')}: {', '.join(wanted)}", step=STEP,
                         analyzer=spec.name, languages=wanted, engine=stage.get("engine"), outcome=result)
                continue
        _not_fresh(bus, spec, wanted, outcomes, state, reason, install, remedy=remedy, memory=memory)
        _write_report(report_path, report)
    report["available"] = any(outcome["state"] in ("fresh", "partial") for outcome in outcomes.values())
    report["finished_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    bus.progress(STEP, len(plan), len(plan))
    _write_report(report_path, report)
    return report


def _launch(spec: EngineSpec, wanted: list[str], manifest: Path) -> tuple[str | None, str | None, str | None,
                                                                       dict | None]:
    """One stage in its own process: its state (None once it succeeded), reason, install and report."""
    stage_report = manifest.with_name(f".engine-stage-{spec.name}.json")
    stage_report.unlink(missing_ok=True)
    command = stage_command(spec, manifest, stage_report)
    if command is None:
        return "unavailable", f"{spec.module} is not available to {sys.executable}", spec.install, None
    from daodan.core import egress
    project = egress.PROJECT.get()
    if identity := egress.analysis_id(project):
        command = [*command, "--egress-analysis", identity]
    if egress.flagged(project):  # a stage of an analysis started with the flag answers as it does
        command = [*command, ALLOW_ALL_HOSTS]
    print(f"engine pass: {spec.name} for {', '.join(wanted)}", flush=True)
    from daodan.core import node_preparation
    if spec.needs_container and node_preparation.child_environment():
        from daodan.core import container
        try:
            container.find_engine()  # acquire the run's Kiri daemon before the indexer enters its own process
        except (container.Gap, OSError, RuntimeError, subprocess.TimeoutExpired):
            pass  # the index stage asks again and reports its normal unavailability and remedy, or the failure
    # The detached pass appends every stage to the same log, even across analyses.
    log = manifest.with_name(LOG_NAME)
    try:
        start = log.stat().st_size
    except FileNotFoundError:
        start = 0
    except OSError:
        start = None  # without a reliable boundary only the report belongs to this stage
    try:
        completed = subprocess.run(command, stdin=subprocess.DEVNULL, cwd=str(PACKAGE_ROOT),
                                   env={**os.environ, **node_environment(), **node_preparation.child_environment()})
    except OSError as error:  # the stage's program did not start: this stage failed, the others still run
        return "failed", f"the {spec.name} stage could not start: {type(error).__name__}: {error}", None, None
    try:
        stage = json.loads(stage_report.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stage = None
    stage_report.unlink(missing_ok=True)
    exhausted = _memory_exhausted(stage, log, start)
    if not isinstance(stage, dict):  # no report, or one that is not a report
        return "failed", (f"the {spec.name} stage exited with code {completed.returncode} without a report; "
                          f"see {LOG_NAME}"), None, {"memory_exhausted": exhausted}
    if exhausted:
        stage["memory_exhausted"] = True
    if stage.get("available"):
        return None, None, None, stage
    install = stage.get("install")
    return ("unavailable" if install else "failed"), stage.get("reason"), install, stage


def _not_fresh(bus, spec: EngineSpec, wanted: list[str], outcomes: dict, state: str, reason, install,
               need: str | None = None, remedy: str | None = None, memory: dict | None = None) -> None:
    """A stage that is unavailable here or failed: its event and its languages' outcomes. `need` is the plan's node
    whose failure stopped it, when one did; `remedy` what to do for one that failed, when its log does not say it, and `memory`
    the bytes free and needed of one that did not start for want of it."""
    if state == "unavailable":
        bus.emit("analyzer.unavailable", f"{spec.name} cannot run here", step=STEP, analyzer=spec.name,
                 level="warning", cause=reason, remedy=install, languages=wanted, **({"need": need} if need else {}))
    else:
        bus.emit("analyzer.finished", f"{spec.name} failed", step=STEP, analyzer=spec.name, level="error",
                 cause=reason, remedy=remedy or f"see {LOG_NAME} beside the snapshot", languages=wanted,
                 **({"memory": memory} if memory else {}))
    for language in wanted:
        outcomes[language] = {key: value for key, value in (("state", state), ("engine", spec.name), ("need", need),
                                                            ("reason", reason), ("install", install), ("memory", memory))
                              if value is not None}


def index_stage(spec: EngineSpec, manifest: Path, project_root: Path, out: Path | None = None) -> dict:
    """An indexer's stage: its index of the project, the graph of each of its languages the snapshot holds,
    saved in the store beside the other languages' entries (`code_graph.write_store`).

    The indexer works in a directory removed after the stage; what it gave is kept in `index-cache/` beside the
    manifest, and a stage whose inputs did not change (`_inputs`) reads it there and runs no indexer. The cache is
    of the whole language, not of a unit: every adapter runs all its units in one container and does not split its
    contract per unit (`_keep`). One that `needs_container` gets its engine here: without one its languages are `unavailable` and the indexer never starts. The report holds `available`,
    `engine` (the resolver: the entry's name, `@`, the indexer's version), `indexer` and `languages`; without
    an index, the indexer's `reason` and, when it is `unavailable`, its `install`; `gaps`, what the indexer's
    preparation could not do (a restore, a toolchain) and each build, unit or run that gave no index
    (`_not_indexed`), which the pass says on the bus. A language none of whose files is in the index is `failed`
    with the commonest cause, and the store gets no entry for it: a gap too, beside a language that is fresh.

    An analyzer that `READS` files by suffix is handed the snapshot's (`files`); one whose outcome is a `graph` of
    its own, no index (`indexers/css.py`), gives the store's rows itself (`rows`). The hosts its runs ask for are
    the indexer's (`egress.asking`), asked under the project's name, its store's root, whatever folder the snapshot
    targets (`egress.within`).

    Before an indexer that builds in a container starts, every host the project declares (`preparation.declared`)
    passes `egress.preflight`, whichever of them the indexer would reach: one nobody decided stops the stage with
    `approval_required`, so a declared host blocks every container indexer until the user answers. Wanted (plan
    `T0.C.6`): which hosts a build reaches is known only once it runs.
    """
    from daodan.core import container, egress
    clock = container.StageTime(TIME_LIMIT)
    token = container.STAGE_TIME.set(clock)
    try:
        with egress.asking(spec.name), egress.within(egress.project_of(manifest)):
            stage = _index_stage(spec, manifest, project_root, out)
        return {**stage, **({"phases": clock.phases} if clock.phases else {})}
    finally:
        container.STAGE_TIME.reset(token)


@contextlib.contextmanager
def _measured(phase: str):
    """A part of the stage's own work, outside its containers, among the phases its report gives the time of. The log
    names it as it starts too: no container shows it, and a pass ended meanwhile has to say what it was at."""
    from daodan.core import container
    print(f"engine stage: {phase} started", file=sys.stderr, flush=True)
    started, outcome = time.monotonic(), "failed"
    try:
        yield
        outcome = "done"
    finally:
        if clock := container.STAGE_TIME.get():
            clock.add(phase, time.monotonic() - started, outcome)


def _phases_said(spec: EngineSpec, manifest: Path):
    """While an analyzer works in its container, each phase it opens is a `progress` event of the step (`Bus.within`),
    and so is how far its tool is, where the tool says it. How much it downloads and works is the container's own
    figures, the same for every tool (`machine.Machine.read`). The stage is a process of its own, so it writes
    the run's journal itself. Only Daodan's own markers are read (`module_runtime.Progress`), never the output."""
    from daodan.core import container
    from daodan.core.dynamic import module_runtime
    from daodan.core.pipeline import events
    bus = events.Bus(Path(manifest).with_name(events.JOURNAL))
    return container.phase_reporting(module_runtime.Progress([], bus.within(STEP, spec.name)))


def _index_stage(spec: EngineSpec, manifest: Path, project_root: Path, out: Path | None) -> dict:
    from daodan.core import code_graph
    from daodan.core import premap
    strategy = spec.strategy
    # The pre-map first: an indexer takes the project's structure from it and looks for no manifest itself.
    from daodan.core import preparation
    premap.check_output(manifest, out)
    record = premap.current(manifest)
    options, declared, resolutions = _model_options(spec, strategy, record)
    options_digest = _key(options | resolutions)
    # The hosts the project declares for its dependencies, which the preparation of an indexer that builds in a
    # container reaches, as a CI does.
    from daodan.core import container, egress
    egress.declare(egress.name(project_root), declared["where"])  # the requests of its runs name the files
    cache = Path(manifest).parent / INDEX_CACHE / spec.name
    with contextlib.ExitStack() as stack:
        snap = stack.enter_context(code_graph.Snapshot(manifest))
        digest = logical_digest(snap.store)
        options.update(strategy.snapshot_options(snap))
        inputs = _inputs(spec, record, snap, options | resolutions)
        result = _cached(cache, _key(inputs))
        cached = result is not None
        if not cached:
            # Release the reader during the build. Verify the sources again afterwards.
            stack.close()
            snap = None
        if result is None and spec.needs_container:
            if options.get("roots") or options.get("units") or options.get("docker") or options.get("files"):  # preflight BEFORE acquiring engine
                asked, said = egress.preflight(egress.name(project_root), declared["hosts"])
                if asked:  # a host the project declares that nobody decided: the stage does not start
                    return {"available": False, "engine": spec.name, "reason": said[0]["detail"], "gaps": said}
            try:
                options["engine"] = stack.enter_context(container.lease())
            except container.Gap as gap:
                if options.get("roots") or options.get("units") or options.get("files"):  # with nothing to build, the indexer says that
                    return {"available": False, "engine": spec.name,
                            "reason": f"the build runs only in a container: {gap.cause}", "install": gap.remedy}
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
                return {"available": False, "engine": spec.name,
                        "reason": f"the container engine did not answer: {type(error).__name__}"}
        work = None
        if result is None:
            directory = tempfile.TemporaryDirectory(prefix=f"daodan-{spec.name}-", ignore_cleanup_errors=True)
            work = Path(stack.enter_context(directory))
            try:
                with _phases_said(spec, manifest), container.beside([], {}) as said:
                    result = strategy.index(Path(project_root), work, **options)
            except (ValueError, OSError) as error:  # an adapter may decode its index before the graph reads it
                return {"available": False, "engine": spec.name, "reason": str(error)}
            if isinstance(result, dict) and (waiting := said.unapproved(result.get("gaps") or ())):
                result = {**result, "gaps": [*(result.get("gaps") or ()), *waiting]}
        if not isinstance(result, dict) or not isinstance(result.get("indexer", {}), dict):
            return {"available": False, "engine": spec.name, "reason": "invalid index result"}
        indexer = result.get("indexer") or {}
        # The entry names the source: rust-analyzer is also an engine, and scip-java indexes Kotlin too.
        resolver = f"{spec.name}@{indexer.get('version')}"
        gap_list = [*(result.get("gaps") or ()), *_not_indexed(result, options.get("roots"))]
        gap_list += preparation.unreached(gap_list, declared)
        gaps = {"gaps": gap_list} if gap_list else {}
        if result.get("state"):
            # an indexer with no unit of the pre-map (`no_unit`) has the cause of the build model that gave none
            cause = _model_cause(strategy, record) if result.get("no_unit") else None
            reason, install = (cause["detail"], cause.get("remedy") or result.get("install")) if cause else (
                result.get("reason"), result.get("install"))
            return {"available": False, "engine": resolver, "indexer": indexer, "reason": reason,
                    **({"install": install} if result["state"] == "unavailable" and install else {}), **gaps}
        try:
            with (contextlib.nullcontext(snap) if cached else code_graph.Snapshot(manifest)) as snap:
                if logical_digest(snap.store) != digest:
                    raise ValueError("a new snapshot replaced the one the index was made from")
                with _measured("graph"):
                    batch = strategy.build(result, snap, resolver, languages=spec.languages)
                batch.check_languages(spec.languages)
                built, rows, quiet = batch.built, batch.rows, batch.quiet
                if batch.unread:
                    gap_list += batch.unread
                    gaps = {"gaps": gap_list}
                incomplete = _incomplete_reason(gaps)
                # An index that holds none of a language's files proves nothing of it; when the adapter says
                # nothing failed for any of them (`nothing_failed`: no build compiles one), it is `unavailable`.
                failed = {language: _none_indexed(language, graph["files"])
                          for language, (graph, _references) in built.items() if not graph["files"]["indexed"]}
                built = {language: made for language, made in built.items() if language not in failed}
                if built or rows or not failed:
                    try:
                        with _measured("store"):
                            code_graph.write_store(snap, out or default_edge_store(manifest), built, resolver, rows,
                                                   options_digest=options_digest, incomplete=incomplete)
                    except (OSError, sqlite3.Error) as error:  # a full disk: the index was read and holds
                        if work and not failed and not incomplete:
                            _keep(cache, inputs, result, work)
                        return {"available": False, "engine": resolver, "indexer": indexer,
                                "reason": f"the edge store could not be written: {error}", **gaps}
        except (ValueError, OSError) as error:  # a changed source, or a store that would break sites = answered + holes
            return {"available": False, "engine": resolver, "indexer": indexer, "reason": str(error), **gaps}
        if failed and not (built or rows):
            return {"available": False, "engine": resolver, "indexer": indexer, "reason": "; ".join(failed.values()),
                    **({"install": "none: no build compiles these files"} if set(failed) <= quiet else {}), **gaps}
        # A failed decode, a stale snapshot or a rejected store must never publish an index.
        if work and not failed and not incomplete:
            _keep(cache, inputs, result, work)
        status = {"state": "partial", "reason": incomplete} if incomplete else {"state": "fresh"}
        states = {**{language: status for language in {**built, **rows}},
                  **{language: {"state": "unavailable" if language in quiet else "failed", "reason": reason}
                     for language, reason in failed.items()}}
        noted = [*gaps.get("gaps", ()), *({"kind": "language_not_indexed", "language": language, "detail": reason}
                                          for language, reason in failed.items())]
        return {"available": True, "engine": resolver, "indexer": indexer, "languages": states,
                **({"gaps": noted} if noted else {})}


INDEX_CACHE = "index-cache"


MODEL_GAPS = ("model_not_run", "model_failed", "source_failed", "source_unavailable", "model_unit_missing")


def _strategy(value) -> analyzer_strategy.CodeGraphStrategy:
    """Compatibility for callers supplying an installed module to the model helpers."""
    if isinstance(value, ModuleType):
        return analyzer_strategy.adapter_for(value.__name__.rsplit(".", 1)[-1])
    return value


def _model_cause(module, record: dict) -> dict | None:
    """The pre-map's gap for a build model the indexer takes its folders from (`MODELS`): where the model did not
    run or failed, an indexer with no unit to build has that cause, not a project that declares no build."""
    models = set(_strategy(module).descriptor.models)
    return next((gap for gap in record.get("gaps", ()) if gap.get("kind") in MODEL_GAPS
                 and str(gap.get("source", "")).partition("@")[0] in models), None)


def _model_options(spec: EngineSpec, module, record: dict) -> tuple[dict, dict, dict]:
    """Adapter arguments, declared hosts and the native resolutions that bind both the edges and cached index.

    An unchanged manifest can resolve differently. The build tool still selects its own inputs in the container.
    """
    from daodan.core import preparation
    strategy = _strategy(module)
    options = strategy.structure(record)
    declared = preparation.declared(record)
    if spec.needs_container:
        options["declared"] = declared
    models = strategy.descriptor.models
    graphs = [graph for graph in record.get("package_graphs") or ()
              if isinstance(graph, dict) and isinstance(graph.get("sources"), (list, tuple))
              and any(isinstance(source, str) and source.partition("@")[0] in models for source in graph["sources"])]
    return options, declared, {"package_graphs": _key(graphs)} if graphs else {}


def _inputs(spec: EngineSpec, record: dict, snap, options: dict) -> dict:
    """What an indexer's contract depends on: the adapter's code and pins (its indexer's version among them), the
    manifests and lockfiles the pre-map read for the project's units, packages and toolchains, and each file of its
    languages, checkout-relative, with a digest over it and every file it imports (`code_graph.dependency_digests`):
    a file's digest moves when the file or one it reaches through imports changed."""
    from daodan.core import code_graph
    hashes = {rel: header.get("raw_hash") for rel, header in snap.store.iter_file_headers_only()}
    digests = code_graph.dependency_digests(hashes, code_graph.file_dependencies(snap.connection))
    from daodan.core.source_files import is_build_file
    declared = {unit["manifest"] for unit in record.get("units", ()) if unit.get("manifest")}
    declared.update(item["declared_in"] for name in ("packages", "toolchains") for item in record.get(name, ())
                    if item.get("declared_in"))
    declared.update(item["path"] for item in record.get("command_files", ()) if item.get("path"))
    declared.update(rel for rel in hashes if is_build_file(Path(rel).name))
    descriptor = spec.descriptor
    if descriptor.configs:
        declared.update(rel for rel in hashes if any(Path(rel).match(pattern) for pattern in descriptor.configs))
    for unit in record.get("units", ()):
        config = unit.get("config") or {}
        declared.update(config.get("tsconfig") or ())
        declared.update(config.get("references") or ())
    build_files = sorted({rel if rel in hashes else rel.partition("#")[0] for rel in declared})
    reads = set(descriptor.reads_languages)
    # Adapter options contain sets of roots. Normalize those before storing or comparing a cache key.
    normalized = json.loads(json.dumps(options, default=sorted))
    # A pass may read files of languages which never trigger that pass (TSX class names for CSS).
    supplied = {snap.rel[name] for name in normalized.get("files") or () if name in snap.rel}
    return {"adapter": adapter_fingerprint(spec.indexer), "declared": [[rel, hashes.get(rel)] for rel in build_files],
            "options": normalized,
            "files": {name: digests.get(rel) for rel, name in snap.checkout.items()
                      if snap.languages.get(rel) in reads or rel in supplied}}


def _key(inputs: dict | list) -> str:
    return hashlib.sha256(json.dumps(inputs, sort_keys=True, default=sorted).encode()).hexdigest()


def _moved(value, old: str, new: str, found: set | None = None):
    """`value` with every path under `old` named under `new` (`found` gets the paths), its tuples and sets as lists,
    its paths as text."""
    if isinstance(value, os.PathLike):
        value = os.fspath(value)
    if isinstance(value, str):
        if value.startswith((old + os.sep, old + "/")):
            if found is not None:
                found.add(value)
            return new + value[len(old):]
        return value
    if isinstance(value, dict):
        return {key: _moved(item, old, new, found) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_moved(item, old, new, found) for item in value]
    return value


def _incomplete_reason(result: dict) -> str | None:
    """Keep usable evidence but let the next pass retry an incomplete index, restore or checker."""
    return next((gap.get("detail") or gap["kind"] for gap in result.get("gaps") or ()
                 if gap.get("kind") in INCOMPLETE_GAP_KINDS), None)


def _cached(cache: Path, key: str) -> dict | None:
    """The kept contract when its inputs are these (`key`), its files in the cache, else None."""
    try:
        inputs = json.loads((cache / "inputs.json").read_text(encoding="utf-8"))
        if _key(inputs) != key:
            return None
        files = cache / "files"
        checksums = json.loads((cache / "checksums.json").read_text(encoding="utf-8"))
        result = (cache / "result.json").read_bytes()
        if not isinstance(checksums, dict) or hashlib.sha256(result).hexdigest() != checksums.get("result"):
            return None
        kept = _moved(json.loads(result), "{cache}", str(files))
        if not isinstance(kept, dict) or not (kept.get("indexes") or kept.get("graph")) or _incomplete_reason(kept):
            return None
        artifacts = checksums.get("files")
        if not isinstance(artifacts, dict):
            return None
        root = files.resolve()
        for rel, expected in artifacts.items():
            path = files / rel
            if not path.resolve().is_relative_to(root) or engine_tools._sha256(path) != expected:
                return None
        if any(not Path(path).is_file() for path, _ in kept.get("indexes", ())):
            return None
        return kept
    except (OSError, ValueError, TypeError):
        return None


def _keep(cache: Path, inputs: dict, result: dict, work: Path | None) -> None:
    """A contract that gave an index (or a graph), kept for the next stage: its inputs, and the files it names in the
    work directory (indexes, the compile tasks Kotlin's `refine` reads) or in the cache copied beside it. One entry
    per analyzer, of the whole language: every adapter runs all its units in one container and gives one contract,
    which it does not split per unit, so a changed unit runs the language again. A contract that waited on the user's
    answer about a host (`approval_required`, `host_denied`) is not kept: the next analysis runs again with the answer
    (`egress`). Keeping is best effort: the stage goes on without."""
    if result.get("state") or not (result.get("indexes") or result.get("graph")) or _incomplete_reason(result):
        return
    files, generation = cache / "files", _key(inputs)[:12]
    held, made, temp = set(), set(), None
    try:
        value = _moved(result, str(files), "{cache}", held)
        text = json.dumps(_moved(value, str(work), f"{{cache}}/{generation}", made) if work else value)
        cache.parent.mkdir(parents=True, exist_ok=True)
        temp = Path(tempfile.mkdtemp(prefix=f"{cache.name}-", dir=cache.parent))
        # A file goes with the files beside it named after it (`unanswered` reads TypeScript's `.unbound.jsonl`).
        sources = [(base, prefix, item) for base, prefix, found in ((files, "", held), (work, generation, made))
                   for path in found for item in (Path(path), *(Path(path).parent.glob(
                       f"{glob.escape(Path(path).stem)}.*") if Path(path).is_file() else ()))]
        for base, prefix, source in dict.fromkeys(sources):
            target = temp / "files" / prefix / source.relative_to(base)
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(source, target, dirs_exist_ok=True)
            elif source.is_file():
                shutil.copy2(source, target)
        artifacts = {path.relative_to(temp / "files").as_posix(): engine_tools._sha256(path)
                     for path in (temp / "files").rglob("*") if path.is_file()}
        encoded = text.encode("utf-8")
        checksums = {"result": hashlib.sha256(encoded).hexdigest(), "files": artifacts}
        (temp / "checksums.json").write_text(json.dumps(checksums, sort_keys=True), encoding="utf-8")
        (temp / "result.json").write_bytes(encoded)
        (temp / "inputs.json").write_text(json.dumps(inputs, sort_keys=True), encoding="utf-8")
        shutil.rmtree(cache, ignore_errors=True)
        temp.rename(cache)
    except (OSError, TypeError, ValueError):
        if temp is not None:
            shutil.rmtree(temp, ignore_errors=True)


def _none_indexed(language: str, files: dict) -> str:
    """Why a language is not fresh when the index holds none of its files: their count and the commonest causes."""
    import collections
    causes = collections.Counter(item["reason"] for item in files["missing"]).most_common(3)
    return (f"none of the {files['snapshot']} {language} files is in the index: "
            + ", ".join(f"{reason} ({count})" for reason, count in causes))


def _not_indexed(result: dict, roots) -> list[dict]:
    """The builds, units and runs of an indexer's contract that gave no index, each as a gap: another one's index
    keeps the language fresh, and this one's cause would be gone. A contract that names its `builds` or `units`
    gives their state; one with `runs` only, the runs without an index. A cause the contract's `reason` already
    says is not said twice. `code_graph.module_runs` runs first at the checkout's root whatever it holds: where no
    manifest is there (`roots`), that run's failure is no loss."""
    said, gaps = result.get("reason") or "", []
    withheld = [gap["detail"] for gap in result.get("gaps") or ()
                if gap.get("kind") == "output_withheld" and gap.get("detail")
                and (not gap.get("path") or gap["path"].endswith(".scip"))]
    named = [*(result.get("builds") or ()), *(result.get("units") or ())]
    for item in named:
        cause = item.get("reason") or item.get("cause") or "no index"
        if item["state"] not in ("done", "indexed") and cause not in said:
            gaps.append({"kind": "build_not_indexed", "path": item["root"], "state": item["state"],
                         "detail": f"{item['root'] or '.'}: {item['state']}: {cause}"})
    for run in () if named else result.get("runs") or ():
        if "index" not in run or run["index"] or (not run.get("prefix") and roots and "" not in roots):
            continue
        if run.get("returncode") == 0 and withheld:
            if any(detail in said for detail in withheld):
                continue
            gaps.append({"kind": "build_not_indexed", "path": run.get("prefix") or "", "state": "failed",
                         "detail": f"{run.get('prefix') or '.'}: output withheld: {withheld[0][:300]}"})
            continue
        if run.get("cause"):  # the run was cut, or did not start: the end of its log is not why
            if run["cause"] not in said:
                gaps.append({"kind": "build_not_indexed", "path": run.get("prefix") or "", "state": "failed",
                             "detail": f"{run.get('prefix') or '.'}: no index: {run['cause'][:300]}"})
            continue
        tail = (run.get("stderr_tail") or run.get("stdout_tail") or "").strip().splitlines()
        if tail and tail[-1] in said:
            continue
        gaps.append({"kind": "build_not_indexed", "path": run.get("prefix") or "", "state": "failed",
                     "detail": f"{run.get('prefix') or '.'}: no index (exit code {run.get('returncode')})"
                               + (f": {tail[-1][:300]}" if tail else "")})
    return gaps


def _memory_exhausted(stage, log: Path, start: int | None) -> bool:
    """A partial index can have a failed build or language alongside fresh results."""
    def reported(message, *, structured: bool = False):
        text = (message or "").lower()
        return any(word in text for word in MEMORY_EXHAUSTED) or (structured and "memory limit" in text)

    if isinstance(stage, dict) and (
        stage.get("memory_exhausted") or reported(stage.get("reason"), structured=True)
        or any(reported(item.get("reason"), structured=True) for item in (stage.get("languages") or {}).values())
        or any(gap.get("kind") == "memory_limit_reached" or reported(gap.get("detail"), structured=True)
               for gap in stage.get("gaps") or ())
    ):
        return True
    if start is None:
        return False
    try:
        with log.open(encoding="utf-8", errors="replace") as stream:
            stream.seek(start)
            return any(reported(line) for line in stream)
    except OSError:
        return False


def _spawn_detached(command: list[str], log, env: dict[str, str] | None = None) -> subprocess.Popen:
    options: dict = {"stdin": subprocess.DEVNULL, "stdout": log, "stderr": log, "cwd": str(PACKAGE_ROOT),
                     "close_fds": True}
    if env:
        options["env"] = {**os.environ, **env}
    if os.name != "nt":
        return subprocess.Popen(command, start_new_session=True, **options)
    # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP: a console of its own, with no window. Under DETACHED_PROCESS the
    # interpreter a venv's launcher starts opens a console window, and closing it ends the pass with 0xC000013A.
    detached = 0x08000000 | 0x00000200
    try:
        # Outlive a host that closes its job object when the calling command ends.
        return subprocess.Popen(command, creationflags=detached | 0x01000000, **options)
    except OSError:
        # The job forbids breaking away: the pass lives as long as the host.
        return subprocess.Popen(command, creationflags=detached, **options)


def _terminate_tree(pid: int) -> None:
    """End the pass and the interpreter it started, which a plain kill would orphan."""
    if os.name == "nt":
        taskkill = program("taskkill")  # never the name alone: Windows looks for it in the working directory first
        if taskkill is None:
            raise OSError("taskkill is in no folder of the PATH")
        result = subprocess.run([taskkill, "/PID", str(pid), "/T", "/F"], capture_output=True, text=True)
        if result.returncode and _process_alive(pid):
            raise OSError(result.stderr.strip() or result.stdout.strip())
        return
    os.killpg(pid, signal.SIGTERM)


def _write_report(path: Path, report: dict) -> None:
    from daodan.core.run_store import _write_json_atomic
    _write_json_atomic(path, report)


def checked_run_commands(value: str | None) -> str | None:
    """`value`, one of `dynamic.RUN_COMMANDS` or None (nothing said: the pass's own, `dynamic.DEFAULT`), refused here:
    the detached pass would refuse it where nobody reads it."""
    from daodan.core import dynamic
    if value is not None and value not in dynamic.RUN_COMMANDS:
        raise ValueError(f"run_commands must be one of {', '.join(dynamic.RUN_COMMANDS)}: {value!r}")
    return value


def ensure_edges(manifest: Path, *, check: bool = False, run_commands: str | None = None, again: bool = False,
                 allow_all_hosts: bool = False, env: dict[str, str] | None = None) -> dict:
    """Start the pass unless `check`, when some engine language is neither fresh nor settled.

    The pass is a detached child (`engine_command`) that runs one stage per engine
    and leaves the store, its report and a log beside the manifest, so a run is
    usable at once and its graph gains each language's edges as its stage lands.
    `fresh`, `running`, `stopped` and `unavailable` start nothing: only a new
    snapshot reopens them. A pass that starts always runs its dynamic step
    (`dynamic.DEFAULT` with `run_commands` None), unless `run_commands` is `none`,
    the person's word before it starts. Asked by name to run commands (`preselected`
    or `chosen`, `dynamic.RUN_COMMANDS`), a `fresh` store starts the pass too: its static steps
    answer fresh and its dynamic step runs what is picked. Asked `again`, as the
    person does, every pass that is over starts another, which reuses what is fresh;
    one `running` is never started twice. When no stage could start, the report says so and no
    process is spawned. Returns the state plus `action`: `none`, `reported` or `started`.
    `allow_all_hosts` is the command line's flag, handed to the pass it starts (`engine_command`); no other
    caller sets it.
    """
    checked_run_commands(run_commands)
    manifest = Path(manifest).resolve()
    before = edge_state(manifest)
    if before["state"] == "fresh" and not before["languages"]:
        # A configuration-only workspace can have model commands remaining after the fast scan.
        from daodan.core import entry_points
        from daodan.core import premap
        if premap.state(manifest, runner=True)["state"] == "stale" or entry_points.state(manifest, runner=True)["state"] == "stale":
            before = {**before, "state": "stale", "reason": "the pre-map or the entry points have model commands to retry"}
    settled = ("running",) if again else \
        ("running", "stopped", "unavailable") + (("fresh",) if run_commands in (None, "none") else ())
    if before["state"] in settled or before.get("format") == "json":
        return {**before, "action": "none"}
    if check:
        return {**before, "action": "reported"}
    report_path = manifest.with_name(REPORT_NAME)
    running_path = running_record(manifest)
    for leftover in (report_path, running_path):
        leftover.unlink(missing_ok=True)
    # No pass runs here (`running` returned above): a step the last one left open ended with its process.
    _close_steps(manifest, "the analysis that started it ended without finishing it",
                 f"a new analysis starts now; see {LOG_NAME} beside the snapshot for the one that ended")
    plan, fresh, digest = pass_plan(manifest)
    pending = [(spec, wanted) for spec, wanted in plan if not all(language in fresh for language in wanted)]
    if pending and not fresh and all(stage_command(spec, manifest, report_path) is None for spec, _ in pending):
        outcomes = {}
        for spec, wanted in pending:
            outcomes.update({language: {"state": "unavailable", "engine": spec.name, "install": spec.install,
                                        "reason": f"{spec.module} is not available to {sys.executable}"}
                             for language in wanted})
        _write_report(report_path, {"pass": True, "manifest_digest": digest, "available": False,
                                    "languages": outcomes, "engines": {}})
        return {**edge_state(manifest), "action": "none"}
    with manifest.with_name(LOG_NAME).open("ab") as log:
        try:
            running_path.parent.mkdir(parents=True, exist_ok=True)  # before the pass: one started is one recorded
            child = _spawn_detached(engine_command(manifest, report_path, run_commands, allow_all_hosts), log, env=env)
        except OSError as error:
            _write_report(report_path, {"pass": True, "manifest_digest": digest, "available": False,
                                        "languages": {language: {"state": "failed", "reason":
                                                                 f"could not start the engine pass: {error}"}
                                                      for _spec, wanted in pending for language in wanted},
                                        "engines": {}})
            return {**edge_state(manifest), "action": "none"}
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    identity = _process_started(child.pid)  # what tells the pass from a later process with its number
    running_path.write_text(json.dumps({"pid": child.pid, "started_at": started,
                                        **({"process_started": identity} if identity else {})}) + "\n",
                            encoding="utf-8")
    threading.Thread(target=_note_exit, args=(child, running_path), daemon=True).start()
    return {**edge_state(manifest), "action": "started"}


def _note_exit(child, record: Path) -> None:
    """While the process that started the pass lives, it waits for it and keeps its exit code in the record: a
    pass ended from outside writes nothing, and on POSIX one nobody waits for stays a process that answers."""
    code = child.wait()
    try:
        marker = json.loads(record.read_text(encoding="utf-8"))
        if type(code) is int and marker.get("pid") == child.pid:
            record.write_text(json.dumps({**marker, "exit_code": code}) + "\n", encoding="utf-8")
    except (OSError, ValueError):
        pass  # the record is another pass's by now, or gone with its snapshot


def reset_pass(manifest: Path) -> dict | None:
    """Clear the previous revision's pass before a snapshot replaces its manifest.

    A running pass holds the manifest open, which on Windows refuses the
    replacement, and its result would describe the old revision anyway. Ends it,
    removes its marker, report, stage reports and partial store, and returns what it found.
    """
    manifest = Path(manifest)
    last = pass_state(manifest)
    if last is not None and last["state"] == "running":
        _terminate_tree(last["pid"])
        _close_steps(manifest, "a new snapshot replaced the one being analyzed",
                     "wait for the analysis of the new snapshot")
    for record in (running_record(manifest), manifest.with_name(REPORT_NAME)):
        record.unlink(missing_ok=True)
    for pattern in (f".{default_edge_store(manifest).name}.*.partial", ".engine-stage-*.json"):
        for leftover in manifest.parent.glob(pattern):
            leftover.unlink(missing_ok=True)
    return last


def stop_pass(manifest: Path, reason: str) -> dict:
    """End a running pass with its stages and servers, and record it as stopped, so no repair restarts it."""
    manifest = Path(manifest).resolve()
    last = pass_state(manifest)
    if last is None or last["state"] != "running":
        return {"stopped": False, "state": (last or {}).get("state", "missing")}
    try:
        _terminate_tree(last["pid"])
    except OSError as error:
        return {"stopped": False, "state": "running", "reason": f"could not stop pid {last['pid']}: {error}"}
    _write_report(manifest.with_name(REPORT_NAME),
                  {"pass": True, "available": False, "stopped": True, "reason": f"stopped: {reason}"})
    # The report is the record now; a dying process must not read as running.
    running_record(manifest).unlink(missing_ok=True)
    _close_steps(manifest, f"the analysis was stopped: {reason}", "write the snapshot again to analyze again")
    return {"stopped": True, "state": "stopped", "pid": last["pid"]}


def _close_steps(manifest: Path, cause: str, remedy: str) -> None:
    """Say the end of the steps and analyzers a pass that is over left open in the journal
    (`pipeline.events.close_open`). A journal that cannot be read changes nothing of the caller's work."""
    from daodan.core.pipeline import events
    try:
        events.close_open(Path(manifest).with_name(events.JOURNAL), cause, remedy)
    except OSError:
        pass


def compact_report(report: dict, *, report_out: Path | None = None) -> dict:
    """Bounded summary for CLI/coordinator callers when the full report is on disk."""
    summary = {
        key: report[key]
        for key in (
            "engine", "available", "reason", "stage", "install", "project_root", "languages",
            "coverage", "memory_exhausted", "edges_store", "indexer", "gaps", "phases",
        )
        if key in report
    }
    if report_out is not None:
        summary["report_out"] = report_out.as_posix()
    return summary


# The analyzers (docs/architecture/steps/05-link-calls.md, «Analyzers»), each from its adapter's own declaration.
ENGINES = tuple(EngineSpec.of(strategy) for strategy in analyzer_strategy.strategies())
# Each language's engine: the first entry that lists it.
ENGINE_LANGUAGES = {language: spec for spec in reversed(ENGINES) for language in spec.languages}
