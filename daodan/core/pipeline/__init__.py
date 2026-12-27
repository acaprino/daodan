"""The analysis pipeline: its steps in one place, in order, through dependency security.

Each step has the same contract: `NAME`, `INPUTS` (what it reads, written by the steps before it), `OUTPUTS`
(what it writes), `WITHOUT` (what the pipeline does when the step fails: None where the steps after it need it and
stop, else the words that say how it goes on), `EXECUTES` (where what it runs runs: "no" where it runs nothing,
"container" in Daodan's container) and `run(context)`; it says what it does on the context's event bus
(`pipeline.events`). The snapshot is the pipeline's input; the flows read the complete graph after it.

The nine ids of the design (`IDS`, docs/specs/pipeline-contract.md, «The nine steps»): `list_files`
(`file_inventory.write`) and `read_code` (`snapshot.read_project`) run before the pipeline, the snapshot they write is
its input; the seven others are its steps (`STEPS`):

3. `recognize_stack`: the frameworks, libraries, tools and services the project's files show, recognized by the pinned
   stack-analyser release on the files `list_files` keeps, executing nothing of the project
   (`stack_recognition.ensure`). It reads only the inventory (`file_inventory.write`): it does not need the files
   read (today `snapshot.read_project` reads them before the pipeline starts), and takes no fact of the pre-map.
4. `find_modules`: the module graph and the pre-map, the project's modules; a source of the pre-map that
   `build-tools.json` names runs only for a build tool the stack found (`premap.BUILD_TOOLS`), and the model commands
   run in Daodan's container (`container_runner`). Then each module gets the technologies its files declare
   (`technologies.ensure`), and the interfaces `daodan.ui` sees in those records are cached (`ui_context.ensure`,
   `ui.json`: a stub with the gap `ui_model_unavailable` until a model is configured). It too reads only the inventory
   and the stack's record.
5. `link_calls`: one analyzer per technology of the pre-map, each with its adapter's tool (`resolve_edges.run_pass`).
   It is the first step that needs the files read: a store that holds only its inventory stops it, and when it
   fails `find_entry_points` still runs. The plan
   (`pipeline.plan`, `docs/architecture/services/pipeline-orchestration.md`, «The adapter graph of steps 2, 5 and 7 (`plan.plan`)») is no step: it says which adapter runs on which files, executed by
   `snapshot.write_reading`, `engine_pass.pass_plan` and `dynamic.run`.
6. `find_entry_points`: where the project's flows start (`entry_points.ensure`): Noir and the frameworks' own tools, in
   the container, on the pre-map; once the snapshot is read, the routes bound to its functions (`entry_points.bound`).
   With a Python desktop graph, the tree readers also bind direct callback arguments. Routes need no graph.
7. `run_and_observe`: first the delegated task `commands` reads the static graph (its modules, edges and entry points) and
   checks or proposes start and test commands (`delegated_tasks.commands`, a stub with no engine set); then one
   observer per technology with a static graph (`dynamic.run`): the project's tests run in
   Daodan's container under a recorder, and the calls they execute enter the store as observed edges. With no
   container engine, no observer for a language or no test command the project declares, it says the gap and
   the pipeline goes on. The same step starts the app the project declares and explores it in a browser: the controls
   it pressed are entries of the links (`dynamic/app.py`). It always runs what the context says (`run_commands`,
   `dynamic.RUN_COMMANDS`; nothing said is `dynamic.DEFAULT`, the person's choice or each slot's preselection): only
   with `none`, which the person says before the analysis starts, it is `step.skipped` with its cause and the graph
   stays static.
8. `assemble_graph`: the graphs of the technologies as the complete graph. Until the connection points exist, it is
   the store of each technology's graph: it says what a run observed (the sites, the holes closed) and what stayed
   unobserved (a language with no observed edge, the tests that did not run, the files no test executed, an
   observed edge against a proven one), and what the graph does not hold: the files an index left out,
   the languages no analyzer lists, the calls between two analyzers' languages. It counts the routes the static
   links join, with no rule of the model (`flows.cached_links`), and says the HTTP calls no route answers.

9. `check_dependencies`: compare recorded module and index evidence against the local catalog. No graph,
   HTTP links, project execution or dynamic observation required. Discovery-only runs end here too.

Steps 3, 4 and 6 have `fresh(context)`: their `run`'s result read from their records when the records' owners say they are
fresh (one `summary` per step, for both). `_run` asks it before `run` and, when it answers, says `step.skipped` and does
not run the step. Steps 5 and 7 skip per analyzer. Steps 8 and 9 run whenever selected. A step whose result
says `skipped` ends with `step.skipped` too. A deliberate skip carries its cause and needs no remedy.

A journal written with the old names (`stack`, `scan`, `parse`, `analyze`, `dynamic`, `union`) reads with the ids
(`events.LEGACY`).

See docs/specs/pipeline-contract.md, «The nine steps».
"""
from __future__ import annotations

import contextlib
from dataclasses import dataclass, field
from pathlib import Path

from daodan.core import edge_store  # noqa: E402
from daodan.core.pipeline import events  # noqa: E402
from daodan.core.analysis_services import CommandResult, CommandRunner, NativeCommand, describe_sources
from daodan.core.pipeline.contracts import COUNT, FLAG, Product, Registry, SnapshotContext, Step


@dataclass
class Context:
    manifest: Path
    bus: events.Bus
    report_path: Path | None = None  # the analysis's report, beside the snapshot by default
    fast_scan: bool = False  # reader-only scan without container commands, for interactive/hook callers
    runner: CommandRunner | None = None  # the container runner of `find_modules` and `find_entry_points` (`_runner`), None with `fast_scan`
    run_commands: str | None = None  # what `run_and_observe` runs (`dynamic.RUN_COMMANDS`): None, `dynamic.DEFAULT`
    results: dict = field(default_factory=dict)  # each step's result by its name, for the steps after it
    stopped: bool = False  # StepFailed blocks consumers even when the owner can recover from ordinary errors
    views: dict[str, tuple[str, dict]] = field(default_factory=dict)


def _inventory_only(manifest: Path) -> bool:
    """Whether the store holds only its inventory, its files not read (`reading: "not-started"` in its header); a missing,
    unreadable or refused store stops the run."""
    from daodan.core import run_store
    from daodan.core.snapshot_store import open_snapshot
    try:
        with open_snapshot(manifest) as store:
            return store.metadata.get("reading") == "not-started"
    except run_store.RunControlError:  # a store that comes with the project: the caller is told as it is
        raise
    except (OSError, ValueError) as error:  # a missing, unreadable or refused store
        raise StepFailed(f"the snapshot cannot be read: {error}", "write the snapshot again") from error


class ListFiles(Step[SnapshotContext]):
    DISCOVERY = True
    NAME, INPUTS = "list_files", ("target",)
    PRODUCTS = {"inventory": Product({"files": COUNT}, lambda r: {"files": r["metrics"]["files_read"]})}

    @staticmethod
    def run(context: SnapshotContext) -> dict:
        from daodan.core import snapshot
        return snapshot.write_inventory(context.target, context.inventory, parse_results=context.parse_results,
                                        progress=context.progress, capture=context.capture)


class ReadCode(Step[SnapshotContext]):
    DISCOVERY = True
    NAME, INPUTS = "read_code", ("inventory",)
    PRODUCTS = {"snapshot": Product({"files": COUNT}, lambda r: {"files": r["file_count"]})}

    @staticmethod
    def components() -> list[dict]:
        from daodan.core.languages import READERS
        return [{"kind": "reader", "name": language, "implementation": f"{module}.{attr}"}
                for language, (module, attr) in READERS.items()]

    @staticmethod
    def run(context: SnapshotContext) -> dict:
        from daodan.core import snapshot
        return snapshot.read_staged(context)


class FindModules(Step[Context]):
    TASKS = ("hosts", "stack_review", "runnable")
    NAME, INPUTS, OPTIONAL = "find_modules", ("inventory", "stack"), ("stack",)
    PRODUCTS = {
        "modules": Product({"count": COUNT}, lambda r: {"count": r["modules"]}),
        "premap": Product({"units": COUNT, "gaps": COUNT}, lambda r: {"units": r["units"], "gaps": r["gaps"]}),
        "technologies": Product({"count": COUNT}, lambda r: {"count": r["technologies"]} if "technologies" in r else None),
        "hosts": Product({}, lambda r: {} if r.get("hosts_ready") else None),
        "ui": Product({}, lambda r: {} if r.get("ui_ready") else None),
    }
    DISCOVERY = True
    EXECUTES = "container"
    _SHARED_TASK_ENV = ("DAODAN_TASK", "DAODAN_PROFILE", "DAODAN_ENGINE")

    @staticmethod
    def _fast_env() -> dict[str, str]:
        import os
        return {k: v for k, v in os.environ.items() if k not in FindModules._SHARED_TASK_ENV}

    @staticmethod
    def components() -> list[dict]:
        from daodan.core import premap
        return describe_sources(premap.SOURCES)

    @staticmethod
    def ensure_premap(manifest: Path, sources=None, runner=None, report=None, *, inventory=None) -> dict:
        """Only step 4 retries deferred models and replaces an unusable record."""
        from daodan.core import premap
        try:
            record = premap.current(manifest, sources, runner)
        except premap.Unavailable:
            return premap.write(manifest, sources, runner, report, inventory=inventory)
        if runner is not None:
            premap.ask_again(record)
        return record

    @staticmethod
    def prepare(context: Context) -> None:
        if not context.fast_scan:
            from daodan.core import container, dynamic, egress
            try:
                dynamic.prepare_examples(egress.project_of(context.manifest))
            except (container.Gap, OSError, RuntimeError, ValueError, KeyError) as error:
                # an unavailable display cache cannot block module discovery; a programming error still surfaces
                context.bus.emit("log", "environment examples unavailable", step=FindModules.NAME, level="warning",
                                 cause=str(error), remedy="check Git and Docker Compose availability and analyze again")

    @staticmethod
    def run(context: Context) -> dict:
        from daodan.core import modules
        from daodan.core import stack_recognition
        from daodan.core import technologies
        from daodan.core import ui_context
        from daodan.core.delegated_tasks import hosts, stack_review
        _inventory_only(context.manifest)  # a store that cannot be read stops the run here
        bus, manifest = context.bus, context.manifest
        from daodan.core.snapshot_store import open_snapshot

        def source(status: dict, done: int, total: int) -> None:
            bus.progress(FindModules.NAME, done, total, phase=status["source"],
                         message=f"{status['source']}: {status['state']}")

        # A partial run can lack the stack. Resolve the optional input before it selects the model sources.
        stack = None
        stack_error = context.results.get(RecognizeStack.NAME, {}).get("failed")
        if not stack_error:
            try:
                stack = stack_recognition.ensure(manifest)
            except Exception as error:  # As in RecognizeStack, continue with all sources.
                stack_error = f"{type(error).__name__}: {error}"
        with open_snapshot(manifest) as store:
            inventory = modules._Inventory(store)
            record = FindModules.ensure_premap(manifest, report=source, runner=context.runner, inventory=inventory)
            graph = modules.ensure_structure(manifest, record=record, inventory=inventory)
        if graph["state"] != "fresh":
            raise StepFailed(f"the module graph is {graph['state']}: {graph.get('reason', '')}",
                             "write the snapshot again")
        synced = modules.load_graph(Path(graph["graph"]))
        bus.emit("log", f"module graph: {len(synced['modules'])} modules", step=FindModules.NAME, level="debug")
        for gap in record.get("gaps", []):
            bus.emit("gap", gap.get("detail") or gap["kind"], step=FindModules.NAME, gap=gap)
        try:
            found = stack_error or technologies.ensure(manifest, facts=record, recognized=stack)
        except Exception as error:  # noqa: BLE001 - said, as a failed stack step is, and the run goes on
            found = f"{type(error).__name__}: {error}"
        if isinstance(found, str):
            bus.emit("log", f"the technologies of the modules: {found}", step=FindModules.NAME, level="error", cause=found,
                     remedy=RecognizeStack.WITHOUT)
        import os
        from daodan.core import delegated_tasks
        fast_env = FindModules._fast_env() if context.fast_scan else None
        hosts_ready = ui_ready = False
        if isinstance(found, dict):
            try:
                if fast_env is not None and not os.environ.get(f"{delegated_tasks.ENV}{hosts.NAME.upper()}"):
                    existing = hosts.recorded(manifest, found)
                    if existing and existing["state"] == "ran" and not any(
                            g.get("kind") == "box_engine_failed" for g in existing.get("gaps") or ()):
                        review = existing
                    else:
                        review = hosts.ensure(manifest, record=found, environment=fast_env)
                else:
                    review = hosts.ensure(manifest, record=found)
                hosts_ready = review["state"] != "failed"
                if review["state"] != "stub":
                    for gap in review["gaps"]:
                        bus.emit("gap", gap["detail"], step=FindModules.NAME, gap=gap)
            except Exception as error:  # A provider exception can include its entire input.
                gap = {"kind": "box_hosts_failed", "detail": f"host review unavailable ({type(error).__name__})"}
                bus.emit("gap", gap["detail"], step=FindModules.NAME, gap=gap)
            try:  # proposals beside the records, never a change to them; a stub with no engine set
                if fast_env is not None and not os.environ.get(f"{delegated_tasks.ENV}{stack_review.NAME.upper()}"):
                    if stack_review.state(manifest, records=(found, record, synced)) == "fresh":
                        review = stack_review.recorded(manifest, records=(found, record, synced)) or {
                            "state": "stub", "gaps": []}
                    else:
                        review = stack_review.ensure(manifest, records=(found, record, synced), environment=fast_env)
                else:
                    review = stack_review.ensure(manifest, records=(found, record, synced))
                if review["state"] != "stub":
                    for gap in review["gaps"]:
                        bus.emit("gap", gap["detail"], step=FindModules.NAME, gap=gap)
            except Exception as error:  # noqa: BLE001 - the same: only the exception's type is said
                gap = {"kind": "box_stack_review_failed", "detail": f"stack review unavailable ({type(error).__name__})"}
                bus.emit("gap", gap["detail"], step=FindModules.NAME, gap=gap)
        runnable_ready = False
        try:  # Step 4 module role/category/surface/runnable classification, reused by Step 7 and visual envelope
            from daodan.core.delegated_tasks import runnable
            if fast_env is not None and not os.environ.get(f"{delegated_tasks.ENV}{runnable.NAME.upper()}"):
                if runnable.state(manifest, graph=synced, premap_record=record) == "fresh":
                    run_rec = runnable.recorded(manifest)
                else:
                    run_rec = runnable.ensure(manifest, graph=synced, premap_record=record, environment=fast_env)
            else:
                run_rec = runnable.ensure(manifest, graph=synced, premap_record=record)
            runnable_ready = run_rec["state"] != "failed"
            if run_rec["state"] != "stub":
                for gap in run_rec["gaps"]:
                    bus.emit("gap", gap["detail"], step=FindModules.NAME, gap=gap)
        except Exception as error:  # noqa: BLE001 - classification failure never blocks module discovery
            gap = {"kind": "box_runnable_failed", "detail": f"module classification unavailable ({type(error).__name__})"}
            bus.emit("gap", gap["detail"], step=FindModules.NAME, gap=gap)
        try:  # cached pre-Step-7 UI classification (`ui.json`): read in < 5 ms by plan/visual/dynamic
            ui_kw = {"graph": synced, "tech_record": found if isinstance(found, dict) else None}
            if fast_env is None:
                ui_context.ensure(manifest, **ui_kw)
            elif ui_context.state(manifest, **ui_kw) != "fresh":  # a full pass's answer stays, as for the other tasks
                ui_context.ensure(manifest, environment=fast_env, **ui_kw)
            ui_ready = True
        except Exception as error:  # noqa: BLE001 - UI cache failure never blocks module discovery
            bus.emit("log", f"ui detection cache: {error}", step=FindModules.NAME, level="warning",
                     cause=f"{type(error).__name__}: {error}",
                     remedy="the analysis goes on without the detected interfaces; analyze again")
        return {**FindModules.summary(manifest, graph, synced, record, found),
                "hosts_ready": hosts_ready, "runnable_ready": runnable_ready, "ui_ready": ui_ready}

    @staticmethod
    def fresh(context: Context) -> dict | None:
        """The summary of the records when the module graph, the pre-map (with `run`'s runner), the technologies,
        `runnable` and `ui.json` are fresh and the graph holds this pre-map; else None."""
        from daodan.core import delegated_tasks
        from daodan.core import modules
        from daodan.core import premap
        from daodan.core import technologies
        from daodan.core import ui_context
        from daodan.core.delegated_tasks import hosts, runnable, stack_review
        manifest = context.manifest
        try:
            record = premap.current(manifest, runner=context.runner)
        except premap.Unavailable:
            return None
        graph = modules.graph_state(manifest, record=record)
        if graph["state"] != "fresh":
            return None
        synced = modules.load_graph(Path(graph["graph"]))
        if not record.get("inputs_digest") or synced.get("premap_digest") != modules.premap_digest(record):
            return None
        import os
        fast_env = FindModules._fast_env() if getattr(context, "fast_scan", False) else None
        tech = technologies.fresh(manifest, facts=record)
        if not tech:
            return None
        if stack_review.state(manifest, records=(tech, record, synced)) != "fresh" and not (
                fast_env is not None
                and not os.environ.get(f"{delegated_tasks.ENV}{stack_review.NAME.upper()}")
                and stack_review.state(manifest, records=(tech, record, synced), environment=fast_env) == "fresh"):
            return None
        hosts_env = (fast_env if fast_env is not None
                     and not os.environ.get(f"{delegated_tasks.ENV}{hosts.NAME.upper()}") else os.environ)
        review = hosts.recorded(manifest, tech) or (hosts.recorded(manifest, tech, hosts_env)
                                                    if hosts_env is not os.environ else None)
        if delegated_tasks.raw_setting(hosts.NAME, hosts_env) is not None and (
                not review or review["state"] != "ran"
                or any(g.get("kind") == "box_engine_failed" for g in review.get("gaps") or ())):
            return None
        if runnable.state(manifest, graph=synced, premap_record=record) != "fresh" and not (
                fast_env is not None
                and not os.environ.get(f"{delegated_tasks.ENV}{runnable.NAME.upper()}")
                and runnable.state(manifest, graph=synced, premap_record=record, environment=fast_env) == "fresh"):
            return None
        if ui_context.state(manifest, graph=synced, tech_record=tech) != "fresh" and not (
                fast_env is not None
                and ui_context.state(manifest, graph=synced, tech_record=tech, environment=fast_env) == "fresh"):
            return None
        if context.runner is not None:
            premap.ask_again(record)
        # In offline/stub mode hosts stays optional; a partial review reuses the build model unless its engine failed.
        run_rec = runnable.recorded(manifest)
        return {**FindModules.summary(manifest, {**graph, "action": "none"}, synced, record, tech),
                "hosts_ready": bool(review and review["state"] != "failed"),
                "runnable_ready": bool(run_rec and run_rec["state"] != "failed"),
                "ui_ready": True}

    @staticmethod
    def summary(manifest: Path, graph: dict, synced: dict, record: dict, found: dict | str) -> dict:
        """What `run` gives, from its records: `found` is the technologies' record, or the cause they failed with."""
        from daodan.core import premap
        return {"modules": len(synced["modules"]), "graph": graph["graph"], "action": graph.get("action"),
                "units": len(record["units"]), "gaps": len(record["gaps"]), "premap": str(premap.path(manifest)),
                **({"technologies": len(found["technologies"])} if isinstance(found, dict) else
                   {"technologies_failed": found})}


class FindEntryPoints(Step[Context]):
    AFTER_FAILURE = ("check_dependencies",)
    NAME, INPUTS = "find_entry_points", ("inventory", "stack", "premap", "snapshot", "edges")
    OPTIONAL = ("stack", "snapshot", "edges")
    PRODUCTS = {"entry_points": Product({"gaps": COUNT}, lambda r: {"gaps": r["gaps"]})}
    DISCOVERY = True
    EXECUTES = "container"
    _SHARED_TASK_ENV = ("DAODAN_TASK", "DAODAN_PROFILE", "DAODAN_ENGINE")

    @staticmethod
    def _fast_env() -> dict[str, str]:
        import os
        return {k: v for k, v in os.environ.items() if k not in FindModules._SHARED_TASK_ENV}  # Noir and the frameworks' own tools
    WITHOUT = "the analysis goes on without routes; analyze again"  # the steps after it go on without them

    @staticmethod
    def components() -> list[dict]:
        from daodan.core import entry_points
        return describe_sources(entry_points.SOURCES)

    @staticmethod
    def run(context: Context) -> dict:
        from daodan.core import entry_points
        _inventory_only(context.manifest)  # a store that cannot be read stops the run here
        _require_premap(context.manifest)
        bus, manifest = context.bus, context.manifest

        def source(status: dict, done: int, total: int) -> None:
            bus.progress(FindEntryPoints.NAME, done, total, phase=status["source"],
                         message=f"{status['source']}: {status['state']}")

        # on the pre-map, with `find_modules`'s runner; `write` binds the routes (`entry_points.bound`) once the snapshot is read
        found = entry_points.ensure(manifest, runner=context.runner, report=source)
        for gap in (*found.get("gaps", ()), *found.get("declaration_gaps", ())):
            bus.emit("gap", gap.get("detail") or gap["kind"], step=FindEntryPoints.NAME, gap=gap)
        if not context.fast_scan:
            from daodan.core import graph_consolidation
            try:
                for gap in graph_consolidation.classify_entry_shapes(manifest).get("gaps") or ():
                    bus.emit("gap", gap["detail"], step=FindEntryPoints.NAME, gap=gap)
            except Exception as error:  # noqa: BLE001 - model shape classification never blocks entry discovery
                bus.emit("log", "entry classification unavailable", step=FindEntryPoints.NAME, level="warning",
                         cause=type(error).__name__, remedy="check the configured profile and retry entry discovery")
        return FindEntryPoints.summary(manifest, found)

    @staticmethod
    def fresh(context: Context) -> dict | None:
        """The summary of the record when it is fresh, with `run`'s runner (`entry_points.state`); else None."""
        from daodan.core import entry_points, premap
        if entry_points.state(context.manifest, runner=context.runner)["state"] != "fresh":
            return None
        record = entry_points.read_record(context.manifest)
        summary = FindEntryPoints.summary(context.manifest, record, cached_only=True)
        if summary is not None and context.runner is not None:
            premap.ask_again(record)
        return summary

    @staticmethod
    def summary(manifest: Path, found: dict, *, cached_only: bool = False) -> dict | None:
        """Only desktop projects with edges need the syntax cache before observation. Routes need neither."""
        from daodan.core import edge_store, entries, entry_points, flows
        from daodan.core.entry_points import desktop
        if (edge_store.default_edge_store(manifest).is_file()
                and desktop.signs(manifest, found["binding"]["inventory_digest"])
                and "python" in flows._links_languages(manifest)):
            if entries._stored_rows(manifest, cached_only=cached_only) is None:
                return None
        return {"entry_points": str(entry_points.path(manifest)),
                "gaps": len(found["gaps"]) + len(found.get("declaration_gaps", ()))}


def _runner(manifest: Path) -> CommandRunner:
    """`container_runner.runner` with the engine asked once per analysis, as an analyzer asks it once per stage
    (`container.find_engine`): the engine found goes to the first run, which ends it, and the next runs find their
    own; without one, every model source gets the same `container.Gap` at once, with no second wait."""
    from daodan.core import container
    from daodan.core import container_runner
    asked: dict = {}

    def run(commands: list[NativeCommand], toolchains=(), refused=()) -> list[CommandResult]:
        if not asked:
            asked["once"] = True
            try:
                asked["engine"] = container.find_engine()
            except container.Gap as gap:
                asked["gap"] = gap
        if "gap" in asked:
            raise asked["gap"]
        runner = container_runner.runner(manifest, engine=asked.pop("engine", None))
        return runner(commands, toolchains, refused) if refused else runner(commands, toolchains)

    run.uses_default_container = True
    return run


class RecognizeStack(Step[Context]):
    NAME, INPUTS = "recognize_stack", ("inventory",)
    PRODUCTS = {"stack": Product({"technologies": COUNT}, lambda r: {"technologies": r["technologies"]})}
    DISCOVERY = True
    EXECUTES = "no"  # the pinned stack-analyser reads the files, and runs nothing of the project
    WITHOUT = "the analysis goes on; scan again to recognize the technologies"  # the analysis needs no technology

    @staticmethod
    def run(context: Context) -> dict:
        from daodan.core import stack_recognition
        _inventory_only(context.manifest)  # the first step: a store that cannot be read stops the run here
        record = stack_recognition.ensure(context.manifest, retry_failed=True)
        for gap in record.get("gaps", []):  # a tool that failed (`checker_failed`) is in the record, and said here
            context.bus.emit("gap", gap.get("detail") or gap["kind"], step=RecognizeStack.NAME, gap=gap)
        return RecognizeStack.summary(context.manifest, record)

    @staticmethod
    def fresh(context: Context) -> dict | None:
        """The summary of the record when it is fresh (`stack_recognition.state`); else None."""
        from daodan.core import stack_recognition
        record = stack_recognition.fresh(context.manifest, retry_failed=True)
        return RecognizeStack.summary(context.manifest, record) if record is not None else None

    @staticmethod
    def summary(manifest: Path, record: dict) -> dict:
        from daodan.core import stack_recognition
        return {"technologies": len(stack_recognition.ids(record) or ()), "tools": record["tools"],
                "gaps": len(record.get("gaps", ())), "path": str(stack_recognition.path(manifest))}


class LinkCalls(Step[Context]):
    NAME, INPUTS = "link_calls", ("snapshot", "premap")
    PRODUCTS = {"edges": Product({"languages": COUNT, "available": FLAG},
                                 lambda r: {"languages": len(r["languages"]), "available": r["available"]})}
    AFTER_FAILURE = ("find_entry_points", "check_dependencies")
    EXECUTES = "container"
    _SHARED_TASK_ENV = ("DAODAN_TASK", "DAODAN_PROFILE", "DAODAN_ENGINE")

    @staticmethod
    def _fast_env() -> dict[str, str]:
        import os
        return {k: v for k, v in os.environ.items() if k not in FindModules._SHARED_TASK_ENV}  # an analyzer that builds the project builds it there (`EngineSpec.needs_container`)

    @staticmethod
    def components() -> list[dict]:
        from daodan.core import engine_pass
        return [{"kind": "analyzer", "name": spec.name, "version": spec.strategy.version(),
                 "reads": list(spec.descriptor.reads_languages), "emits": list(spec.languages),
                 "container": spec.needs_container, "parsers": list(spec.descriptor.parsers)}
                for spec in engine_pass.ENGINES]

    @staticmethod
    def run(context: Context) -> dict:
        from daodan.core import resolve_edges
        # The reading is `read_project`'s alone (the owner's decision of 24 November 2026), and this is the first step that
        # needs it: a store with only the inventory is a caller that skipped it, and the run stops here, read by no one.
        if _inventory_only(context.manifest):
            raise StepFailed("the snapshot holds only its inventory: its files are not read", "write the snapshot again")
        _require_premap(context.manifest)
        report = resolve_edges.run_pass(context.manifest,
                                        context.report_path or context.manifest.with_name(resolve_edges.REPORT_NAME),
                                        bus=context.bus)
        return report

    @staticmethod
    def state(report: dict) -> str:
        if not report["available"] or any(item["state"] != "fresh" for item in report["languages"].values()):
            return "partial"
        return Step.state(report)


class RunAndObserve(Step[Context]):
    AFTER_FAILURE = ("check_dependencies",)
    TASKS = ("commands",)
    NAME, EXECUTES = "run_and_observe", "container"  # the project's tests and its app
    INPUTS = ("snapshot", "premap", "technologies", "modules", "entry_points", "edges")
    OPTIONAL = ("technologies", "entry_points")
    PRODUCTS = {
        "commands_box": Product({}, lambda r: {} if r.get("commands_ready") else None),
        "observed": Product({"languages": COUNT}, lambda r: {
            "languages": sum(item["state"] == "observed" for item in r["languages"].values())}
                            if r.get("requested") else None),
    }
    WITHOUT = "the graph is the static one; run the analysis again"  # what a run observes is added to that graph

    @staticmethod
    def components() -> list[dict]:
        from daodan.core import dynamic
        observers = [{"kind": "observer", "name": obs.NAME, "version": obs.VERSION, "languages": list(obs.LANGUAGES),
                      **({"control_family": obs.CONTROL_FAMILY} if hasattr(obs, "CONTROL_FAMILY") else {})}
                     for obs in dynamic.observers()]
        return observers + [{"kind": "runner", "name": name} for name in (dynamic.STAGES, dynamic.APP)]

    @staticmethod
    def run(context: Context) -> dict:
        from daodan.core import dynamic
        _require_premap(context.manifest)
        commands_ready = RunAndObserve.discover_commands(context)
        mode = dynamic.DEFAULT if context.run_commands is None else context.run_commands
        result = dynamic.run(context.manifest, context.bus, mode)
        return {**result, "commands_ready": commands_ready}

    @staticmethod
    def state(report: dict) -> str:
        return "partial" if report.get("outcome") in ("partial", "none") else Step.state(report)

    @staticmethod
    def discover_commands(context: Context) -> bool:
        """Ask the configured tool for additional commands before dynamic observation."""
        from daodan.core import script_discovery
        try:
            result = script_discovery.assist(context.manifest)
            for gap in result["gaps"] if result["state"] != "stub" else ():
                context.bus.emit("gap", gap["detail"], step=RunAndObserve.NAME, gap=gap)
            return result["state"] != "failed"
        except Exception as error:  # noqa: BLE001 - its proposals are offered, never needed
            context.bus.emit("log", f"command discovery failed: {error}", step=RunAndObserve.NAME, level="warning",
                             cause=f"{type(error).__name__}: {error}",
                             remedy="the commands the project declares stay offered; analyze again to ask the tool")
            return False


class AssembleGraph(Step[Context]):
    # `modules.ensure_graph` derives the module edges from the snapshot's symbols and the graph `find_modules` wrote; the
    # static links (`flows.cached_links`) join the HTTP calls to the routes of `entry_points`
    NAME, INPUTS = "assemble_graph", ("snapshot", "modules", "entry_points", "edges", "observed")
    OPTIONAL = ("entry_points", "edges", "observed")
    PRODUCTS = {"graph": Product({"verdict": {"enum": ["ready", "partial", "failed"]}, "gaps": COUNT},
                                 lambda r: {"verdict": r["assembly"]["state"], "gaps": len(r["assembly"]["gaps"])})}
    AFTER_FAILURE = ("check_dependencies",)
    WITHOUT, EXECUTES = None, "no"

    @staticmethod
    def state(report: dict) -> str:
        verdict = report["assembly"]["state"]
        return "done" if verdict == "ready" else verdict

    # Languages two analyzers index apart that call each other (Java and Kotlin in one build, cgo, a Python C
    # extension, JNI): each stage loads only its own index, so no edge joins them.
    APART = (("java", "kotlin"), ("go", "c"), ("python", "c"), ("python", "cpp"), ("java", "c"), ("java", "cpp"))

    @staticmethod
    def run(context: Context) -> dict:
        import collections
        from daodan.core import modules, premap, resolve_edges
        # Both the edge store and the route cache consult the model behind the module graph.
        try:
            graph = modules.ensure_graph(context.manifest, require_premap=True)
        except premap.Unavailable as error:
            graph = {"state": "failed", "reason": str(error), "remedy": error.remedy}
            state = None
        else:
            state = resolve_edges.edge_state(context.manifest)
        languages = (state or {}).get("languages") or {}
        gaps = []

        def say(message: str, gap: dict, language: str | None = None) -> None:
            gaps.append({**gap, **({"language": language} if language else {})})
            context.bus.emit("gap", message, step=AssembleGraph.NAME, gap=gap, **({"language": language} if language else {}))

        if graph["state"] != "fresh":
            detail = f"the module graph is {graph['state']}: {graph.get('reason', '')}"
            say(detail, {"kind": "module-graph-unavailable", "detail": detail,
                         "remedy": graph.get("remedy", "scan again to build the module graph")})
        linked = (context.results.get(LinkCalls.NAME) or {}).get("languages") or {}
        dynamic = context.results.get(RunAndObserve.NAME)
        outcomes = (dynamic or {}).get("languages") or {}
        for step, result in context.results.items():
            if isinstance(result, dict) and result.get("failed"):
                detail = f"{step} failed: {result['failed']}"
                say(detail, {"kind": "stage-failed", "step": step, "detail": detail,
                             **({"remedy": result["remedy"]} if result.get("remedy") else {})})
        # Why no language has a reason of its own: the step that gives it did not run here, failed, or ran nothing.
        absent = ("the dynamic step did not run in this analysis" if dynamic is None else
                  f"the dynamic step failed: {dynamic['failed']}" if dynamic.get("failed") else
                  dynamic.get("skipped"))
        for language, entry in sorted(languages.items()):
            if entry.get("state") == "partial":
                detail = f"{language}: partial graph: {entry['reason']}"
                say(detail, {"kind": "partial-graph", "detail": detail}, language)
            elif entry.get("state") != "fresh":  # an analyzer lists the language and its graph is not in the store
                # how this run's `link_calls` left it: inside the pass the store's state only says `running`
                left = linked.get(language) if (linked.get(language) or {}).get("state") not in (None, "fresh") else entry
                why = left.get("reason") or "no analyzer's stage wrote it"
                detail = f"{language}: no graph, its analysis is {left.get('state')}: {why}"
                say(detail, {"kind": "no-graph", "language": language, "state": left.get("state"), "detail": detail,
                             **({"install": left["install"], "remedy": left["install"]} if left.get("install") else {})}, language)
                continue
            try:
                earlier = (entry.get("coverage") or {}).get("observed") or {}
                outcome = outcomes.get(language) or {}
                # the rows of a run before this one, whose dynamic step did not observe the language: the tests' and
                # the start of an app's (`edge_store.RUNS`) are each this analysis's only where `fresh` names them
                fresh = outcome.get("fresh") or (["tests"] if outcome.get("state") == "observed" else [])
                counts = earlier.get("by_run") or {"tests": earlier.get("edges", 0)}
                stale = [run for run, count in counts.items() if count and run not in fresh]
                old = min(sum(counts[run] for run in stale), earlier.get("edges", 0))  # an end both saw is one
                if dynamic is not None and old:
                    why = outcome.get("reason") or absent or "the dynamic step did not observe this language"
                    # A shared end counts once, even if the tests and the app last saw it at different times.
                    times = {run: (earlier if run == "tests" else earlier.get(run) or {}).get("at") for run in stale}
                    at = times[stale[0]] if len(stale) == 1 else None
                    when = ", ".join(f"{run} {time or 'time unknown'}" for run, time in times.items())
                    detail = f"{language}: calls observed earlier ({when}): {old}. {why}"
                    say(detail, {"kind": "observed-earlier", "at": at, "at_by_run": times, "detail": detail}, language)
                if not (dynamic or {}).get("skipped"):
                    AssembleGraph.observed(language, entry.get("coverage") or {}, outcome.get("reason") or absent,
                                           context.bus, say, outcome.get("remedy") or (dynamic or {}).get("remedy"))
                files = (entry.get("coverage") or {}).get("files") or {}
                if files.get("unread"):
                    unread = files["unread"]
                    examples = ", ".join(item["path"] for item in unread[:3])
                    detail = f"{len(unread)} {language} files could not be read completely: {examples}"
                    say(f"{language}: {detail}", {"kind": "files-unread", "files": len(unread), "detail": detail}, language)
                if files.get("missing"):
                    reasons = dict(collections.Counter(item["reason"] for item in files["missing"]).most_common(3))
                    detail = (f"{len(files['missing'])} of {files['snapshot']} {language} files are not in the "
                              "index: " + ", ".join(f"{reason} ({count})" for reason, count in reasons.items()))
                    say(f"{language}: {detail}", {"kind": "files-missing", "files": len(files["missing"]),
                                                  "of": files["snapshot"], "reasons": reasons, "detail": detail},
                        language)
            except Exception as error:  # noqa: BLE001 - one language's report stops no other, nor the graph
                detail = f"{language}: its report could not be read: {error!r}"
                say(detail, {"kind": "unreadable-language-report", "detail": detail,
                             "remedy": "analyze again to refresh the report"}, language)
        unserved = (state or {}).get("no_analyzer") or {}
        for language, files in unserved.items():
            detail = f"{files} {language} files are in the snapshot and no analyzer lists the language: no graph"
            say(detail, {"kind": "no-analyzer", "language": language, "files": files, "detail": detail}, language)
        apart = [list(pair) for pair in AssembleGraph.APART if set(pair) <= set(languages)]
        for one, other in apart:
            detail = (f"calls between {one} and {other} are not resolved: each analyzer reads its own index, so a "
                      "project symbol of the other language can read as external")
            say(detail, {"kind": "not-joined", "languages": [one, other], "detail": detail})
        if dynamic is not None and (dynamic.get("skipped") or dynamic.get("failed")):
            from daodan.core import observed_entries, protocol_stores
            from daodan.core.snapshot_store import logical_digest, open_snapshot
            try:
                with open_snapshot(context.manifest) as snap_store:
                    snap_digest = logical_digest(snap_store)
            except (OSError, ValueError):
                snap_digest = None
            if snap_digest:
                prior_controls = observed_entries.apps(context.manifest, snap_digest)
                if any(app_row.get("pages") for app_row in prior_controls):
                    detail = f"{observed_entries.FILE}: browser observations from an earlier run remain active. {absent}"
                    say(detail, {"kind": "observed-earlier", "source": observed_entries.FILE, "detail": detail})
                stores_file = Path(context.manifest).with_name(protocol_stores.OBSERVED_STORES_FILE)
                if stores_file.is_file():
                    try:
                        raw_stores = json.loads(stores_file.read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        raw_stores = None
                    if (isinstance(raw_stores, dict) and raw_stores.get("digest") == snap_digest
                            and raw_stores.get("observers")):
                        detail = (f"{protocol_stores.OBSERVED_STORES_FILE}: protocol observations from an earlier run "
                                  f"remain active. {absent}")
                        say(detail, {"kind": "observed-earlier", "source": protocol_stores.OBSERVED_STORES_FILE,
                                     "detail": detail})
        consolidation: dict[str, dict] = {}

        def consolidate(name, operation):
            try:
                consolidation[name] = operation(context.manifest)
                # Events only: a call the model left unanswered makes no hole in the static graph's verdict.
                for gap in consolidation[name].get("gaps") or ():
                    context.bus.emit("gap", gap["detail"], step=AssembleGraph.NAME, gap=gap)
            except Exception as error:  # noqa: BLE001 - optional enrichment must not block static assembly
                context.bus.emit("log", f"{name} consolidation unavailable", step=AssembleGraph.NAME,
                                 level="warning", cause=type(error).__name__,
                                 remedy="check the snapshot and configured profile, then retry graph assembly")

        enrich = state is not None and not context.fast_scan
        if state is not None:
            from daodan.core import graph_consolidation
            consolidate("links", lambda manifest: graph_consolidation.consolidate_links(manifest, ask=enrich))
        routes = AssembleGraph.routes(context, say) if state is not None else None
        if enrich and graph["state"] == "fresh":
            consolidate("system_map", graph_consolidation.consolidate_system_map)
            consolidate("cards", graph_consolidation.consolidate_cards)
        ui_controls = (dynamic or {}).get("ui_controls", [])
        ui_gaps = (dynamic or {}).get("ui_gaps", [])
        optional = {"not-observed"} if dynamic is None else set()
        missing = [gap for gap in gaps if gap["kind"] not in optional]
        verdict = ("failed" if graph["state"] != "fresh" else "partial" if missing or ui_gaps else "ready")
        assembly = {"state": verdict, "gaps": gaps}
        if missing or ui_gaps:
            assembly["reason"] = (missing or ui_gaps)[0].get("detail") or "the assembly has gaps"
        event = "graph.failed" if verdict == "failed" else "graph.ready"
        message = {"failed": "the graph could not be assembled", "partial": "the graph is ready with gaps",
                   "ready": "the graph is ready"}[verdict]
        context.bus.emit(event, message, step=AssembleGraph.NAME, assembly=assembly,
                         **({"observation_requested": dynamic["requested"]} if dynamic and "requested" in dynamic else {}),
                         **({"ui_controls": ui_controls} if ui_controls else {}),
                         **({"ui_gaps": ui_gaps} if ui_gaps else {}),
                         languages={language: {"state": entry.get("state"), "engine": entry.get("engine")}
                                    for language, entry in languages.items()})
        return {"languages": languages, "module_graph": graph["state"], "assembly": assembly,
                **({"routes": routes} if routes else {}),
                **({"consolidation": consolidation} if consolidation else {}),
                **({"no_analyzer": unserved} if unserved else {}), **({"not_joined": apart} if apart else {})}

    @staticmethod
    def routes(context: Context, say) -> dict | None:
        """The routes of the static links (`flows.cached_links`, with the recorded link rules or none): how many are
        offered, how many HTTP calls ask for one and how many are linked, and a gap with the calls no single route
        answers. The envelope reads the same links back from their cache; links that cannot be computed stop no other
        report, nor the graph."""
        from daodan.core import flows
        recorded = Path(context.manifest).with_name("flow-rules.json")
        try:
            rules = flows.load_rules(recorded) if recorded.is_file() else []
            links = flows.cached_links(Path(context.manifest), rules)
            routes = dict(links["routes"])
        except Exception as error:  # noqa: BLE001 - the links are one report of the union, not its graph
            detail = f"the static links could not be computed: {error!r}"
            say(detail, {"kind": "routes-unavailable", "detail": detail,
                         "remedy": "analyze again to compute links from the snapshot"})
            return None
        for gap in links.get("source_gaps") or ():
            detail = gap.get("detail") or f"entry source {gap.get('source') or 'unknown'}: {gap['kind']}"
            say(detail, {**gap, "detail": detail})
        routes.setdefault("observed", 0)
        if unjoined := max(0, routes["called"] - routes["linked"]):
            detail = (f"{unjoined} of {routes['called']} HTTP calls are linked to no route: none or several of the "
                      f"{routes['offered']} offered answer each")
            say(detail, {"kind": "routes-not-joined", "calls": unjoined, **routes, "detail": detail})
        return routes

    @staticmethod
    def observed(language: str, coverage: dict, reason: str | None, bus, say, remedy: str | None = None) -> None:
        """What a run observed for `language` (its `coverage`'s `observed`), and what stayed unobserved, each a
        gap: no edge of a run at all (with the dynamic step's `reason` when it gave one), the tests that did not run
        to their end, the files with calls no test executed, the observed edges against a proven one."""
        seen = coverage.get("observed") or {}
        for test in seen.get("tests") or ():
            if test["state"] != "ran":
                detail = (f"{language}: the tests of {test['root']} ({test['runner']}) ended {test['state']}: what "
                          "they call is not observed")
                say(detail, {"kind": "tests-not-run", "path": test["root"], "state": test["state"],
                             "detail": detail}, language)
        if not seen.get("edges"):
            why = reason or ("a run placed no call on a reference of this language" if seen else
                             "the dynamic step has not observed this language")
            say(f"{language}: static graph only", {"kind": "not-observed", "detail":
                f"no edge observed in a run: {why}", **({"remedy": remedy} if remedy else {})}, language)
            return
        bus.emit("log", f"{language}: {seen['sites']} sites observed in a run, "
                        f"{sum(seen['closed'].values())} holes closed", step=AssembleGraph.NAME, language=language,
                 resolver=seen.get("resolver"), sites=seen["sites"], edges=seen["edges"], closed=seen["closed"])
        idle = (seen.get("files") or {}).get("not_executed") or []
        if idle:
            detail = (f"{language}: no test executed {len(idle)} files with calls, which stay as the static steps "
                      f"left them: {', '.join(idle[:5])}")
            say(detail, {"kind": "files-not-executed", "count": len(idle), "files": idle[:60], "detail": detail},
                language)
        for run, facts in [(None, seen), *((run, seen[run]) for run in edge_store.RUNS
                                           if isinstance(seen.get(run), dict))]:
            conflicts = facts.get("conflicts") or {}
            if conflicts.get("count"):
                detail = (f"{language}: {conflicts['count']} observed edges"
                          f"{f' of the run {run}' if run else ''} contradict a proven edge at the same call, "
                          f"a defect of one of the two steps; both are kept: {conflicts['examples'][0]['site']}")
                say(detail, {"kind": "observed-conflict", "count": conflicts["count"],
                             "examples": conflicts["examples"], "detail": detail, **({"run": run} if run else {})},
                    language)


class CheckDependencies(Step[Context]):
    NAME, INPUTS = "check_dependencies", ("snapshot", "premap", "technologies", "edges")
    OPTIONAL = ("premap", "technologies", "edges")
    PRODUCTS = {"security": Product({"checked": COUNT, "findings": COUNT},
                                    lambda r: {"checked": r["checked"], "findings": r["findings"]}
                                    if "checked" in r else None)}
    DISCOVERY = True
    WITHOUT, EXECUTES = "the graph stays available; retry daodan security scan on the snapshot", "no"

    @staticmethod
    def run(context: Context) -> dict:
        from daodan.security import scan
        summary = scan.run(context.manifest)
        message = summary.get("reason") or (f"{summary['checked']} dependencies checked, "
                                            f"{summary['findings']} matches, {summary['possible']} possible, "
                                            f"{summary['registry']} tag warnings, {summary['releases']} release notices")
        context.bus.emit("log", f"Dependency security ({summary['state']}): {message}",
                         step=CheckDependencies.NAME, security=summary)
        return summary


STEPS = (RecognizeStack, FindModules, LinkCalls, FindEntryPoints, RunAndObserve, AssembleGraph, CheckDependencies)
# The nine ids in order: the first two run before the pipeline (`snapshot.read_project`), the others are `STEPS`.
REGISTRY = Registry((ListFiles, ReadCode, *STEPS))
IDS = tuple(REGISTRY.by_name)

# What the pipeline is given, the snapshot `read_project` wrote (its inventory, and the files read): every other input of a
# step is the output of a step before it.
INPUTS = ("inventory", "snapshot")


class StepFailed(Exception):
    def __init__(self, cause: str, remedy: str):
        super().__init__(cause)
        self.cause, self.remedy = cause, remedy


def _require_premap(manifest: Path) -> None:
    """Keep the caller's start/stop bounds. Recovery must select the producer explicitly."""
    from daodan.core import premap
    try:
        premap.current(manifest)
    except premap.Unavailable as error:
        raise StepFailed(str(error), error.remedy) from error


@contextlib.contextmanager
def analysis_scope(manifest: Path, *, allow_all_hosts: bool = False):
    """Keep preparation volumes and network approvals scoped to one analysis, even for stepwise callers."""
    from daodan.core import egress
    from daodan.core import node_preparation
    try:
        project = egress.project_of(Path(manifest).resolve())
    except (OSError, ValueError, KeyError):  # an unreadable store: the first step says why, with its remedy
        project = None
    flagged = bool(allow_all_hosts and project)
    with node_preparation.analysis(), \
            egress.analysis(project, allow_all_hosts=flagged) if project else contextlib.nullcontext():
        yield project if flagged else None


def initial_map(manifest: Path, *, standalone: bool = False, allow_all_hosts: bool = False) -> dict:
    """Defer build and route commands to the engine pass. A standalone CLI discovery has no later pass."""
    return run(manifest, discovery_only=True, fast_scan=not standalone, allow_all_hosts=allow_all_hosts)


@contextlib.contextmanager
def detached_profile(profile: str | None):
    """Select a profile only for a detached whole pass. Standalone indexers never consult it."""
    import os
    from daodan.core import engines

    key = engines.PROFILE_ENV
    previous = os.environ.get(key)
    if not profile and not any(os.environ.get(k) for k in ("DAODAN_TASK", key, "DAODAN_ENGINE")):
        folder = engines._work_folder()
        if folder and (folder / engines.STORE).is_file():
            profile = engines.recalled(folder).get("profile_id")
    if not profile:
        yield
        return
    os.environ[key] = profile
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous


def run(manifest: Path, listeners=(), *, start: str | None = None, stop: str | None = None,
        report_path: Path | None = None, fast_scan: bool = False, run_commands: str | None = None,
        allow_all_hosts: bool = False, discovery_only: bool = False, registry: Registry = REGISTRY) -> dict:
    """Discovery-only callers select 3, 4, 6 and 9. Explicit start/stop bounds still apply.
    `_run` as one analysis: the shared Node volumes (`node_preparation.analysis`) and the hosts its steps ask for,
    from the pre-map's to the dynamic step's, under the project's name (`egress.analysis`): what the user answered
    "once" or "no" serves every step of the next analysis and ends with it. `allow_all_hosts` is the command line's
    `--dangerously-allow-all-hosts` (`egress.analysis`): the journal says so when the analysis starts and, when it
    ends, which hosts the flag answered for (`_flagged`)."""
    from daodan.core import egress
    with analysis_scope(manifest, allow_all_hosts=allow_all_hosts) as project:
        flagged = project is not None
        names = [step.NAME for step in registry.steps[2:]]  # the flag's events carry a step, as the journal's readers ask
        first = start if start in names else names[0]
        if flagged:
            _flagged(manifest, listeners, first)
        try:
            return _run(manifest, listeners, start=start, stop=stop, report_path=report_path, fast_scan=fast_scan,
                        run_commands=run_commands, discovery_only=discovery_only, registry=registry)
        finally:
            if flagged:  # before the analysis's answers end with it
                _flagged(manifest, listeners, stop if stop in names else names[-1], egress.answered(project))


def _flagged(manifest: Path, listeners, step: str, answers: list[dict] | None = None) -> None:
    """The warning of an analysis run with `--dangerously-allow-all-hosts`, on the journal and to `listeners`: when it
    starts (`answers` None) that no host waits for an approval, when it ends the `answers` the flag gave
    (`egress.answered`: each host, its answer and its author)."""
    bus = events.Bus(Path(manifest).resolve().with_name(events.JOURNAL))
    for listener in listeners:
        bus.subscribe(listener)
    cause = "the analysis was started with --dangerously-allow-all-hosts"
    remedy = ("analyse a repository that is not trusted without the flag: the person then approves each host in the "
              "app")
    if answers is None:
        bus.emit("log", "every public host the project's code asks for is allowed for this analysis, with no approval",
                 step=step, level="warning", cause=cause, remedy=remedy, allow_all_hosts=True)
        return
    opened = [row["host"] for row in answers if row["answer"] == "once"]
    bus.emit("log", f"--dangerously-allow-all-hosts allowed {len(opened)} hosts for this analysis"
             + (f": {', '.join(opened)}" if opened else ""),
             step=step, level="warning", cause=cause, remedy=remedy, allow_all_hosts=True, answers=answers)


def _run(manifest: Path, listeners, *, start, stop, report_path, fast_scan: bool,
         run_commands: str | None = None, discovery_only: bool = False, registry: Registry = REGISTRY) -> dict:
    """The steps in order on the snapshot `manifest`, from `start` through `stop` (default: all), with
    `listeners` on the bus and the journal beside it; each step's result by its name. A step that fails says
    why and stops the ones after it: its result is `{"failed": cause, "remedy": ...}`. One the others can do
    without (`WITHOUT`) says why as an error and the run goes on with its remedy, and its
    `step.finished` carries `failed`. An error a step the others need does not foresee is said as `step.failed`
    and reaches the caller, and so is an interruption (Ctrl-C, the interpreter's exit). A `start` or `stop` that
    names no step is refused before any event. A step whose records are fresh (`_fresh`) is not run: its
    `step.skipped` carries its `outputs`, and its result is the one its records give; a step whose result says
    `skipped` ends with `step.skipped`, with that `cause` and any `remedy`. `run_commands` is what `run_and_observe`
    runs (`Context`)."""
    steps = registry.steps[2:]
    names = [step.NAME for step in steps]
    for asked in (start, stop):
        if asked is not None and asked not in names:
            raise ValueError(f"no step {asked!r}: the steps are {', '.join(names)}")
    context = execution_context(manifest, listeners, report_path=report_path,
                                fast_scan=fast_scan, run_commands=run_commands)
    chosen = steps[names.index(start) if start else 0:names.index(stop) + 1 if stop else len(steps)]
    if discovery_only:  # snapshot and interactive scans do not index, observe or assemble
        chosen = tuple(step for step in chosen if step.DISCOVERY)
    return execute(context, chosen)


def execution_context(manifest: Path, listeners=(), *, report_path=None, fast_scan=False, run_commands=None) -> Context:
    """One bus, runner and history for both batched and stepwise calls."""
    manifest = Path(manifest).resolve()
    bus = events.Bus(manifest.with_name(events.JOURNAL))
    for listener in listeners:
        bus.subscribe(listener)
    return Context(manifest, bus, report_path, fast_scan=fast_scan, runner=None if fast_scan else _runner(manifest),
                   run_commands=run_commands)


def execute(context: Context, chosen: tuple[type[Step], ...]) -> dict:
    """Run selected services and publish the final pass verdict only at assembly."""
    from daodan.core import premap
    premap.check_output(context.manifest, context.report_path)
    _run_steps(context, chosen)
    results = context.results
    report, assembled = results.get(LinkCalls.NAME, {}), results.get(AssembleGraph.NAME)
    if (report.get("pass") and assembled is not None and "failed" not in assembled
            and any(step.NAME == AssembleGraph.NAME for step in chosen)):
        from daodan.core import engine_pass
        # `pipeline_complete`: the run reached the union, so `engine_pass.pass_state` does not start it again (a step
        # that fails the same way would fail on every start). The verdict also accounts for recorded gaps.
        failed = {name: said["failed"] for name, said in results.items() if isinstance(said, dict) and "failed" in said}
        report.update(failed_steps=failed, module_graph=assembled["module_graph"], assembly=assembled["assembly"],
                      complete=assembled["assembly"]["state"] == "ready")
        report["pipeline_complete"] = True
        engine_pass._write_report(context.report_path or context.manifest.with_name(engine_pass.REPORT_NAME), report)
    return {step.NAME: results[step.NAME] for step in chosen if step.NAME in results}


def _run_steps(context: Context, chosen: tuple) -> None:
    results, bus = context.results, context.bus
    run_commands = context.run_commands
    for step in chosen:
        context.views.pop(step.NAME, None)
        decision = {"requested": run_commands != "none"} if step.NAME == RunAndObserve.NAME else {}
        failed = None
        try:
            step.prepare(context)
            if (done := _fresh(step, context)) is not None:
                bus.emit("step.skipped", f"{step.NAME}: inputs unchanged", step=step.NAME,
                         outputs=list(context.views[step.NAME][1]),
                         reason="inputs unchanged")
                results[step.NAME] = done
                continue
            bus.emit("step.started", step.NAME, step=step.NAME, inputs=list(step.INPUTS), **decision)
            results[step.NAME] = step.checked(step.run(context), views=context.views)
        except StepFailed as failure:
            bus.emit("step.failed", failure.cause, step=step.NAME, level="error", cause=failure.cause,
                     remedy=failure.remedy)
            results[step.NAME] = {"failed": failure.cause, "remedy": failure.remedy}
            context.views[step.NAME] = ("failed", {})
            context.stopped = True
            _continue_after_failure(step, context, chosen)
            break
        except Exception as error:  # noqa: BLE001 - every step's failure is said, whatever it is
            cause = f"{type(error).__name__}: {error}"
            if step.WITHOUT is None:
                remedy = "an error the step does not foresee: report it with its cause"
                bus.emit("step.failed", cause, step=step.NAME, level="error", cause=cause, remedy=remedy)
                results[step.NAME] = {"failed": cause, "remedy": remedy}
                context.views[step.NAME] = ("failed", {})
                context.stopped = True
                _continue_after_failure(step, context, chosen)
                raise
            bus.emit("log", f"the {step.NAME} step failed: {error}", step=step.NAME, level="error", cause=cause,
                     remedy=step.WITHOUT)
            failed = cause
            results[step.NAME] = {"failed": cause, "remedy": step.WITHOUT}
            context.views[step.NAME] = ("failed", {})
        except BaseException as stop:  # an interruption: the step says it ends here, then the run leaves
            cause = f"interrupted: {type(stop).__name__}"
            bus.emit("step.failed", cause, step=step.NAME, level="error", cause=cause,
                     remedy="run the analysis again: this step did not end")
            context.views[step.NAME] = ("failed", {})
            raise
        said = results[step.NAME]
        outputs = list(context.views[step.NAME][1]) if step.NAME in context.views else []
        if step.NAME == RunAndObserve.NAME:
            decision.update({key: said[key] for key in ("requested", "outcome", "work") if key in said})
            if failed and decision["requested"]:
                decision["outcome"] = "none"
        if isinstance(said, dict) and said.get("skipped"):  # it ran nothing, and says why
            bus.emit("step.skipped", f"{step.NAME}: {said['skipped']}", step=step.NAME, outputs=outputs,
                     cause=said["skipped"], **decision, **({"remedy": said["remedy"]} if said.get("remedy") else {}))
            continue
        bus.emit("step.finished", step.NAME, step=step.NAME, outputs=outputs, **decision,
                 **({"failed": failed} if failed else {}))


def _continue_after_failure(step, context, chosen):
    # Keep the user's bounds. A continuation can itself fail before the final check.
    following = tuple(other for other in chosen if other.NAME in step.AFTER_FAILURE)
    if following:
        _run_steps(context, following)


def _fresh(step, context: Context) -> dict | None:
    """What a step with `fresh` gave last time, read from its records, when they are fresh: the one place that decides
    whether a step runs. The fingerprints stay their records' owners'; a record that cannot be read is not fresh, and
    the step that runs says why. `link_calls` and `run_and_observe` skip per analyzer (`analyzer.finished` with
    `fresh`). Steps 8 and 9 run whenever selected. The runtime view reads the last assembly from the journal."""
    try:
        result = step.fresh(context)
        return step.checked(result, views=context.views) if result is not None else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


# The gaps of `assemble_graph` that say what a run did not observe (`AssembleGraph.observed`).
RUNTIME_GAPS = ("tests-not-run", "not-observed", "observed-earlier", "files-not-executed", "observed-conflict")


def runtime(manifest: Path) -> dict:
    """What the last analysis's dynamic step observed, for a report's runtime coverage: `state` (`running` while
    the analysis may still observe, `not-run` before any union or when disabled, else `observed` or `none`), per observed
    language its recorder (`resolver`), `sites`, `edges` and holes `closed`, the `files` with calls its tests
    `executed` and those `not_executed` (counts), how each test run ended (`tests`), and the union's `gaps` of
    what stayed unobserved, each with its `language`. `ui_controls`, when present, counts Playwright's
    control/event/state observations independently of placed call edges."""
    from daodan.core import resolve_edges
    manifest = Path(manifest).resolve()
    state = resolve_edges.edge_state(manifest)
    if state.get("state") == "running":
        return {"state": "running", "languages": {}, "gaps": []}
    recorded, _ = events.read(manifest.with_name(events.JOURNAL))
    ready = [n for n, event in enumerate(recorded) if event.get("kind") in {"graph.ready", "graph.failed"}]
    if not ready or recorded[ready[-1]]["data"].get("observation_requested") is False:
        # A previous pass on this snapshot can still have observed edges in the store.
        return {"state": "not-run", "languages": {}, "gaps": []}
    last = recorded[ready[-2] + 1 if len(ready) > 1 else 0:ready[-1]]
    gaps = [{**event["data"]["gap"], "language": event["data"].get("language") or event["data"]["gap"].get("language")}
            for event in last if event["kind"] == "gap" and event["step"] == AssembleGraph.NAME
            and event["data"].get("gap", {}).get("kind") in RUNTIME_GAPS]
    languages = {}
    for language, entry in sorted((state.get("languages") or {}).items()):
        coverage = entry.get("coverage") or {}
        seen = coverage.get("observed") or {}
        if seen.get("edges"):
            files = seen.get("files") or {}
            resolver = seen.get("resolver") or next((seen[run].get("resolver") for run in edge_store.RUNS
                                                     if isinstance(seen.get(run), dict)), None)
            languages[language] = {
                "resolver": resolver, "sites": seen.get("sites", 0), "edges": seen.get("edges", 0),
                "closed": sum((seen.get("closed") or {}).values()),
                "files": {"executed": files.get("executed", 0), "not_executed": len(files.get("not_executed") or ())},
                "tests": [{key: test.get(key) for key in ("root", "runner", "state")}
                          for test in seen.get("tests") or ()]}
    last_union = recorded[ready[-1]]["data"]
    ui_controls = last_union.get("ui_controls", [])
    gaps.extend(last_union.get("ui_gaps", []))
    observed = bool(languages) or any(run.get("observed", 0) for run in ui_controls)
    return {"state": "observed" if observed else "none", "languages": languages, "gaps": gaps,
            **({"ui_controls": ui_controls} if ui_controls else {})}
