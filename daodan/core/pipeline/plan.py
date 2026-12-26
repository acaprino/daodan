"""The plan (`docs/architecture/services/pipeline-orchestration.md`, «The adapter graph of steps 2, 5 and 7 (`plan.plan`)»): which adapter runs on which files, and what each needs first, as plain data.

`plan(rows)` takes `(path, {"language": ...})` pairs, `stored` reads them from a store (every executor takes its rows
from it); a row may carry the file's `status` and, when it stands for a group of files, their number (`files`).
It reads the adapters' own declarations (`engine_pass.ENGINES`, which the stages are built from, and
`dynamic.observers()`), and gives `{"nodes": [...], "gaps": [...]}`. It states no fact about
the project, only choices; the steps run the nodes it gives and nothing else (`snapshot.write_reading`,
`engine_pass.pass_plan`, `dynamic.run`).

A node is `{id, step, adapter, [version], on, container, needs}`: `step` is the id of the step that runs it and `id` is
`<step>:<adapter>` (`read_code:<language>`, `read_code:file-level` for the files with no language,
`link_calls:<analyzer name>`, `run_and_observe:<observer entry>`); `on` is
`{"languages", "files"}` (counts, never paths), and for a resolver also `unit_kinds`; `container` is whether it runs
in Daodan's container; `needs` are the ids of the nodes it waits for. A gap is `{kind, language, files, detail}`:
`no-analyzer` (a language no analyzer lists) or `no-observer` (a language with a resolver and no observer).

A node whose need failed does not start, and says which (`blocked`), per language: a resolver needs the parser of
each of its languages, an observer the resolver of each of its.

`current(manifest)` is the one plan for the app, MCP and the command line: the steps with their state, the policy, the
actions with theirs and the gaps, computed at each call from the store, the journal and `egress`; it is never saved.
"""
from __future__ import annotations

import collections
import posixpath
from pathlib import Path

FILE_LEVEL = "file-level"  # the adapter of the files with no language: their entry holds no reading
# The steps that run the nodes, by their ids: the reading (`snapshot.write_reading`), `engine_pass.STEP`, `dynamic.STEP`.
READ_CODE, LINK_CALLS, RUN_AND_OBSERVE = "read_code", "link_calls", "run_and_observe"
TIMES = ("started_at", "ended_at")  # of a step and of an action, from the journal (`_steps`, `_events`)


def node_of(row: dict) -> str:
    """The reading's node a file belongs to, from its inventory row."""
    return f"{READ_CODE}:{row.get('language') or FILE_LEVEL}"


def coverage(connection) -> list[tuple[str, dict]]:
    """The snapshot's files as grouped rows: per language and parse status, how many (`sem_coverage`)."""
    return [("", {"language": language, "status": status, "files": count}) for language, status, count in
            connection.execute("SELECT language, status, COUNT(*) FROM sem_coverage GROUP BY language, status")]


def stored(store) -> list[tuple[str, dict]]:
    """The rows of a snapshot, one source for every step: the parse status of each language once the snapshot is read
    (`coverage`), else its inventory, else, for a store that has none (JSON, a store written before it), its files'
    headers' languages."""
    connection = getattr(store, "connection", None)
    if connection is not None and connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='sem_coverage'").fetchone():
        rows = coverage(connection)
        if rows:
            return rows
    return list(store.iter_listed())


def _analyzers() -> list:
    """Use the same descriptors as the stage, including any pass-local engine overrides."""
    from daodan.core import engine_pass
    return [spec.descriptor for spec in engine_pass.ENGINES]


def _owner(language: str):
    """The analyzer that resolves `language`: the first that lists it."""
    return next((analyzer for analyzer in _analyzers() if language in analyzer.emits_languages), None)


def need(node: dict, language: str) -> str | None:
    """The id of the node of `node`'s `needs` that `language` waits for: its parser (a resolver), its resolver (an
    observer); None where it waits for none."""
    if node["step"] == LINK_CALLS:
        needed = node_of({"language": language})
    else:
        owner = _owner(language)
        needed = f"{LINK_CALLS}:{owner.name}" if owner else None
    return needed if needed in node["needs"] else None


def blocked(node: dict, failed: dict) -> dict[str, tuple[str, str]]:
    """The languages of `node` whose need failed, each with the need and why: `failed` maps a node id to the reason
    it failed, or to `{language: reason}` where it failed for some of the languages that wait for it."""
    found = {}
    for language in node["on"]["languages"]:
        needed = need(node, language)
        reason = failed.get(needed) if needed else None
        if isinstance(reason, dict):
            reason = reason.get(language)
        if reason is not None:
            found[language] = (needed, reason)
    return found


def _node(step: str, adapter: str, version, on: dict, container: bool, needs: list[str]) -> dict:
    return {"id": f"{step}:{adapter}", "step": step, "adapter": adapter, **({"version": version} if version else {}),
            "on": on, "container": container, "needs": needs}


def _tally(rows) -> tuple[collections.Counter, dict, set]:
    """The files per language (None: no language), the statuses each language's files have, and the languages
    held at all, outside the perimeter or not."""
    files, statuses, held = collections.Counter(), collections.defaultdict(set), set()
    for _path, row in rows:
        language = row.get("language")
        if language:
            held.add(language)
        if row.get("status") == "excluded":  # outside the perimeter: in no node, and the inventory says why
            continue
        files[language] += row.get("files", 1)
        statuses[language].add(row.get("status"))
    return files, statuses, held


def _read(files: collections.Counter) -> list[dict]:
    nodes = [_node(READ_CODE, language, None, {"languages": [language], "files": files[language]}, False, [])
             for language in sorted(language for language in files if language)]
    if files[None]:
        nodes.append(_node(READ_CODE, FILE_LEVEL, None, {"languages": [], "files": files[None]}, False, []))
    return nodes


def parse_nodes(rows) -> list[dict]:
    """The reading's nodes alone, which need no adapter registry: what the reading takes its files from."""
    return _read(_tally(rows)[0])


def plan(rows) -> dict:
    """The nodes and gaps for `rows`."""
    from daodan.core import dynamic
    from daodan.core.semantic_store import READ
    from daodan.core.analysis_services import observer_registry
    files, statuses, held = _tally(rows)
    read = {language for language, found in statuses.items() if found & set(READ)}
    languages = sorted(language for language in files if language)
    nodes = _read(files)
    analyzers = _analyzers()
    owner: dict = {}
    for analyzer in analyzers:  # a language's resolver is the first analyzer that lists it
        for language in analyzer.emits_languages:
            owner.setdefault(language, analyzer)
    planned = set(languages)
    for analyzer in analyzers:  # a graph built from other languages' files is planned when the snapshot holds one
        if held & set(analyzer.snapshot_languages):
            planned.update(analyzer.emits_languages)
    resolved = []
    for analyzer in analyzers:
        mine = [language for language in analyzer.emits_languages if language in planned and owner[language] is analyzer]
        if not mine:
            continue
        sources = sorted(language for language in analyzer.snapshot_languages if files[language])
        # A graph of other languages' files reads them with its own parsers: no reading node of the snapshot is its need.
        needs = [] if analyzer.snapshot_languages else [node_of({"language": language}) for language in mine
                                                        if files[language]]
        nodes.append(_node(LINK_CALLS, analyzer.name, analyzer.release,
                           {"languages": mine, "files": sum(files[language] for language in {*mine, *sources}),
                            "unit_kinds": sorted(analyzer.unit_kinds)}, bool(analyzer.needs_container), needs))
        resolved += mine
    watched = set()
    for observer in observer_registry(dynamic.observers()).values():
        mine = sorted(language for language in observer.LANGUAGES if language in resolved)
        watched.update(observer.LANGUAGES)
        if mine:
            nodes.append(_node(RUN_AND_OBSERVE, observer.NAME, getattr(observer, "VERSION", None),
                               {"languages": mine, "files": sum(files[language] for language in mine)}, True,
                               sorted({f"{LINK_CALLS}:{owner[language].name}" for language in mine})))
    gaps = []
    served = {language for analyzer in analyzers for language in analyzer.snapshot_languages}
    for language in languages:  # a graph of other languages' files serves one whose files it reads no code of
        if language not in owner and (language not in served or language in read):
            gaps.append({"kind": "no-analyzer", "language": language, "files": files[language], "detail":
                         f"{files[language]} {language} files are in the snapshot and no analyzer lists the language: "
                         "no graph"})
    for language in sorted(resolved):
        if language not in watched:
            gaps.append({"kind": "no-observer", "language": language, "files": files[language], "detail":
                         f"{language}: no observer runs its tests, so its graph holds no observed edge"})
    return {"nodes": nodes, "gaps": gaps}


# ---------------------------------------------------------------- the one plan

# The kinds of action, a closed list, each with its step and whether it may run the project's code (only ever in the
# container: an action's `project_code` holds only where its `container` does).
ACTIONS = ("read", "recognize", "model", "entries", "resolve", "observe", "explore", "assemble", "security")
KINDS = {"read": (READ_CODE, False), "recognize": ("recognize_stack", False), "model": ("find_modules", True),
         "entries": ("find_entry_points", True), "resolve": (LINK_CALLS, True), "observe": (RUN_AND_OBSERVE, True),
         "explore": (RUN_AND_OBSERVE, True), "assemble": ("assemble_graph", False),
         "security": ("check_dependencies", False)}
NODE_KIND = {READ_CODE: "read", LINK_CALLS: "resolve", RUN_AND_OBSERVE: "observe"}
STEPWIDE = ("recognize", "model", "entries", "assemble", "security")  # the steps with no adapter: one action each
STATES = ("pending", "running", "done", "failed", "skipped")  # a step's; an action adds these
ACTION_STATES = (*STATES, "not_possible", "awaiting_approval")
DOWNLOADS = {"kind": "download_size_unknown",
             "detail": "how much a run downloads is not known before it runs: no source gives its size"}


def current(manifest, *, recorded=None, history: bool = False) -> dict:
    """The one plan of the snapshot `manifest`, computed at each call from its owners (no file of its own):

    - `steps`: the nine ids in order, each `{id, state, executes, stops}`, `state` one of `STATES` (with `cause` and
      `remedy` when failed, and `started_at` and `ended_at` where the journal has them): `list_files` and `read_code`
      from the store's header (`reading`), the others from the journal (`events.read`); `executes` is the step's
      `EXECUTES`, `stops` whether the steps after it need it (`WITHOUT is None`).
    - `policy`: what a run may reach (`egress`), the container engine (`container.unavailable`) and the memory of
      the project's containers (`commands.memory_gb`).
    - `actions`: each `{id, step, kind, target, project_code, container, state}`, `kind` one of `ACTIONS`: the nodes
      of the plan of the store (`plan(stored(store))`, `target` their `on`, with `needs` when non-empty); those the
      steps 3, 4 and 6 find in their fresh
      records (`_found`: `recognize`, `model` and `entries` per source, with its `tools` and `network`, `explore` per
      app), else one for the step. The state, one of `ACTION_STATES`, comes from the step's `analyzer.*` events since
      it began (`fresh` is `skipped`) or the record, and with it the `started_at` and `ended_at` of an analyzer that
      started (`_events`; the apps of one exploration share its times, and the actions a record gives have none);
      `not_possible`, with `cause` and `remedy`, from
      `analyzer.unavailable`, a need that failed (`blocked`) or a host the user refused (`host_denied`);
      `awaiting_approval`, with `hosts`, while a request of one of its tools waits for an answer (`_asked`), and a
      running step's own action while a connection of its run waits for the person (`held`). An `observe` and an
      `explore` action carry their `alternatives` (`_alternatives`) and the slots chosen as none (`_listed`): an
      observer's, those the last run of the step wrote (`dynamic.offered_of`), read and never planned here (the plan
      is asked every 1.5 s, and under MCP's read-only status); an app's, the starts that run wrote, else those of the
      fresh pre-map (`_found`).
    - `gaps`: the plan's, and the size of the downloads, which no source gives.

    With `history`, return only the steps and their results for the project file."""
    from daodan.core import dynamic
    from daodan.core.pipeline import events
    manifest = Path(manifest).resolve()
    header, rows, unparsed, unreadable = None, [], {}, None
    if manifest.is_file():
        from daodan.core.snapshot_store import open_snapshot
        try:
            with open_snapshot(manifest) as store:
                header, rows = dict(store.metadata), stored(store)
                if header.get("reading") != "not-started" and getattr(store, "connection", None) is not None:
                    from daodan.core import engine_pass
                    unparsed = {node_of({"language": language}): reason
                                for language, reason in engine_pass.unparsed(store.connection).items()}
        except (OSError, ValueError) as error:  # a refused or broken store: the plan says why, and holds no node
            header, unreadable = None, f"{type(error).__name__}: {error}"
    if header is None:
        recorded = []
    elif recorded is None:
        recorded, _ = events.read(manifest.with_name(events.JOURNAL))
    steps, begun = _steps(header, unreadable, recorded)
    planned = plan(rows) if header is not None else {"nodes": [], "gaps": []}
    by_step = {step["id"]: step for step in steps}
    project = _project(manifest) if header is not None else None
    asked = _asked(project) if not history else lambda *args, **kwargs: None
    offers = _offers(manifest, project) if header is not None else ({}, [], None)
    offered, units, choices = offers
    env_ctx = _env_context(manifest, project) if header is not None and not history else None
    actions = [_node_action(node, by_step, begun, recorded, unparsed, asked,
                            _listed(_alternatives(offered.get(node["adapter"]) or [], units, choices), choices, env_ctx)
                            if node["step"] == RUN_AND_OBSERVE else None) for node in planned["nodes"]]
    stages = offered.get(dynamic.STAGES, [])
    if stages:
        state = _waiting(asked({dynamic.STAGES}), _events(RUN_AND_OBSERVE, dynamic.STAGES, begun, recorded))
        actions.append(_action(f"{RUN_AND_OBSERVE}:{dynamic.STAGES}", RUN_AND_OBSERVE, "observe",
                               {"languages": ["Dockerfile"]}, True, True,
                               {**state, "tools": ["BuildKit"], **_listed(_alternatives(stages, units, choices), choices)}))
    found = _found(manifest, by_step, begun, recorded, asked, project, offers, env_ctx, history=history) if header is not None else {}
    for kind in STEPWIDE:
        if found.get(kind) is not None:  # the actions the step's fresh record shows
            actions.extend(found[kind])
            continue
        step = by_step[KINDS[kind][0]]
        container = step["executes"] == "container"
        state = {key: step[key] for key in ("state", "cause", "remedy") if key in step}
        if step["state"] == "running":  # no record yet: a connection of its run that waits for the person stops it
            state = asked((), held=True) or state
        actions.append(_action(step["id"], step["id"], kind, {}, KINDS[kind][1] and container, container, state))
    actions.extend(found.get("explore") or ())
    _results(by_step, actions, begun, recorded)
    if history:
        # A revision keeps results only. The targets, command alternatives and variables belong to the live plan.
        for action in actions:
            if action["id"] != action["step"]:
                own = by_step[action["step"]].setdefault("actions", [])
                own.append({key: action[key] for key in ("id", "kind", "state", "outcome", "reused", "cause", "remedy")
                            if key in action})
        return {"steps": steps}
    gaps = [gap for gap in planned["gaps"]
            if gap["kind"] != "no-observer" or by_step[RUN_AND_OBSERVE].get("requested") is not False]
    return {"steps": steps, "policy": _policy(project), "actions": actions,
            "gaps": [*gaps, *(env_ctx or {}).get("gaps", ()), DOWNLOADS]}


def _offers(manifest, project: str | None) -> tuple[dict, list[dict], list[dict] | None]:
    """What the alternatives of the actions are read from: those the last run of `run_and_observe` wrote
    (`dynamic.offered_of`), the modules of the stack record as last written (`technologies.recorded`), and the person's
    choices for the `project` (`commands.chosen`, None where they never pressed the button)."""
    from daodan.core import commands
    from daodan.core import dynamic
    from daodan.core import technologies
    return (dynamic.offered_of(manifest), technologies.recorded(manifest).get("units") or [],
            commands.chosen(project) if project else None)


def _starts(offered: dict, record: dict) -> list[dict]:
    """The starts the last run of `run_and_observe` offered, else the pre-map's."""
    from daodan.core import dynamic
    return ([one for ones in offered.values() for one in ones if one.get("kind") == "starts"]
            or dynamic.offered(None, record))


def foresee(manifest, project: str, choices: list[dict], typed: list[dict]) -> list[dict]:
    """What the recipe says of the starts the person is about to approve with `choices`, before they are sent: `{root,
    state, reasons}` each. `typed` names the variables whose value the person wrote and did not send, `{root, names}`
    each: the value stays in the page. It writes nothing."""
    from daodan.core import commands, dynamic
    from daodan.core.dynamic import recipe
    ctx, (offered, units, _) = _env_context(manifest, project), _offers(manifest, project)
    values = {**ctx["user_values"]}
    for one in typed:
        key = commands.env_slot_key("starts", one["root"])
        values[key] = {**dict.fromkeys(one["names"], ""), **values.get(key, {})}
    picked = dynamic.picked(_starts(offered, ctx["record"]), choices)
    said = recipe.foreseen(ctx["record"], picked, choices, units, ctx["ui"], project,
                           {**{key: ctx[key] for key in ("tracked", "examples", "start_files")}, "user_values": values})
    return [{"root": one["root"], **said[id(one)]} for one in picked if id(one) in said]


def _alternatives(offered: list[dict], units, choices: list[dict] | None, ui_record: dict | None = None) -> list[dict]:
    """The alternatives of an `observe` or `explore` action as `dynamic.offered` gives them (`{kind, root, runner,
    source, declared_in, argv, ...}`), each with the module of the map that holds its folder, by exact folder
    (`unit`, `{id, name}`, None where none does: `dynamic.app.unit_root`), whether it arrives chosen (`preselected`,
    `dynamic.preselected`) and whether the person chose it (`chosen`, `dynamic.picked` of `choices`: none where they
    never pressed the button). A start shows the surface it runs on (`dynamic.app.surface`) and, beside the `port` its
    declaration gives, the one the person gave it (`given_port`)."""
    from daodan.core import dynamic
    from daodan.core.dynamic import app
    held: dict = {}
    for unit in units:
        held.setdefault(app.unit_root(unit), unit)
    on = app.surfaces(units, ui_record=ui_record) if any(one.get("kind") == "starts" for one in offered) else {}
    ui_roots = app.ui_roots(ui_record)
    by_root = app.ui_targets_by_root(ui_record)
    first = {id(one) for one in dynamic.preselected(offered)}
    picks = {id(one) for one in dynamic.picked(offered, choices)} if choices is not None else set()
    shown = []
    for (_, _, _, suite), one in dynamic.command_slots(offered):
        unit = held.get(dynamic.slot(one)[0])
        start = {}
        if one["kind"] == "starts":
            own = app.stated(one, by_root)  # the run's rule (`app.plan`), so the plan shows where it runs
            service = ui_roots is not None and one["root"] not in ui_roots and not own
            given = dynamic.given_port(one, choices)
            start = {"surface": None if service else app.surface({**one, "surface": own}, on),
                     **({"given_port": given} if given else {})}
        shown.append({**one, **start, **({"suite": suite} if suite else {}),
                      "unit": {"id": unit.get("id"), "name": unit.get("name")} if unit else None,
                      "preselected": id(one) in first, "chosen": id(one) in picks})
    return shown


def _env_context(manifest, project: str | None, *, history: bool = False) -> dict:
    """Shared context for listing command variables across actions (`_listed`): pre-map record, tracked environment files and
    locally saved user variable keys (never exposing user values in the plan)."""
    from daodan.core import commands, container, dynamic, premap, script_discovery, ui_context
    ui = ui_context.recorded(manifest)
    try:
        record = premap.load_record(manifest)
        record = commands.merged(record, project) if project else record
        record = script_discovery.proposed(manifest, record, ui_record=ui)
    except (OSError, ValueError):
        record = {}
    if history:
        return {"record": record, "ui": ui}
    tracked: dict = {}
    if project:
        try:
            tracked = dynamic.tracked_environment(Path(project))
        except (container.Gap, OSError):
            tracked = {}
    user_vals = commands.env_values(project) if project else {}
    examples = commands._read_store(dynamic.example_store(project)) if project else {}
    return {"record": record, "ui": ui, "project": project, "tracked": tracked, "user_values": user_vals,
            "examples": examples, "start_files": commands.start_files(project) if project else {}, "gaps": []}


def _listed(shown: list[dict], choices: list[dict] | None, env_ctx: dict | None = None) -> dict:
    """What an `observe` or `explore` action says of its commands: its `alternatives` (`_alternatives`),
    `none_chosen`, the slots explicitly declined or with a default outside the saved selection on replay, each
    `{kind, root, runner}` (`runner` None for a start). A fresh Yes still asks for all eligible slots.
    `variables` lists every slot's environment variables and CI pre-steps with
    values, sources, profiles and active choice (`dynamic.variables_of`). What the Kubernetes manifests give depends on
    which start runs, so another start of the folder has `variables` of its own where they differ, None where it has none."""
    from daodan.core import commands, dynamic

    def key(one: dict) -> tuple:  # a slot as `dynamic.preselected` keys it: a start's is its folder alone
        root, runner = dynamic.slot(one)
        return one["kind"], root, runner if one["kind"] == "tests" else None
    held = {key(one) for one in shown}
    none = {key(choice) for choice in choices or () if choice.get("source") is None} & held
    if choices is not None:
        none.update({key(one) for one in shown if one.get("preselected")}
                    - {key(one) for one in shown if one.get("chosen")})

    def held_any(bundle: dict) -> bool:
        return bool(bundle["items"] or bundle["ci_steps"] or bundle.get("file_env"))
    variables = []
    if env_ctx is not None and held:
        by_slot: dict[tuple, list[dict]] = {}
        for one in shown:
            by_slot.setdefault((*key(one), one.get("suite")), []).append(one)
        for (kind, root, runner, suite), slot_alts in by_slot.items():
            active_alt = next((a for a in slot_alts if a.get("chosen")), None) or next(
                (a for a in slot_alts if a.get("preselected")), None)
            c = next((c for c in choices or () if active_alt and dynamic._same(c, active_alt)), None)
            uvals = env_ctx["user_values"].get(commands.env_slot_key(kind, root, runner, suite)) or {}
            bundle = dynamic.variables_of(env_ctx["record"], env_ctx["project"], kind, root, runner, choice=c,
                                          user_values=uvals, tracked=env_ctx["tracked"], cached_examples=env_ctx["examples"],
                                          declared_in=active_alt.get("declared_in") if active_alt else None)
            for gap in bundle.get("gaps", ()):
                if gap not in env_ctx["gaps"]:
                    env_ctx["gaps"].append(gap)
            if held_any(bundle):
                variables.append({**bundle, **({"suite": suite} if suite else {})})
            if kind != "starts" or len(slot_alts) == 1 or not env_ctx["record"].get("workload_containers"):
                continue
            for one in slot_alts:
                if one is active_alt:
                    continue
                own = dynamic.variables_of(env_ctx["record"], env_ctx["project"], kind, root, runner, choice=one,
                                           user_values=uvals, tracked=env_ctx["tracked"], cached_examples=env_ctx["examples"],
                                           declared_in=one.get("declared_in"))
                if own["items"] != bundle["items"]:
                    one["variables"] = own if held_any(own) else None
    return {"alternatives": shown,
            "none_chosen": [{"kind": kind, "root": root, "runner": runner} for kind, root, runner
                            in sorted(none, key=lambda slot: (slot[0], slot[1], slot[2] or ""))],
            "variables": variables}


def _asked(project: str | None):
    """The state of an action that asked for hosts, from `egress`: `awaiting_approval` with the `hosts` a request of one of
    its `tools` waits for (`egress.pending`: the tool `egress.asking` named), else `not_possible` with `host_denied` for
    the hosts of its gaps the user refused (`egress.decide`), else None. The requests' ports, addresses and declaring
    files stay in `egress.groups`. With `held`, also a request a running step's connection waits on (its `held`, from
    `egress.collect`'s `waits`: in the app the run stops there for the person), whichever tool asked it."""
    from daodan.core import egress
    waiting = egress.pending(project) if project else []
    state, answers = (egress.load(project), egress.session(project)) if project else (None, None)

    def asked(tools, hosts=(), held=False) -> dict | None:
        found = sorted({row["host"] for row in waiting if row.get("tool") in tools or held and row.get("held")})
        if found:
            return {"state": "awaiting_approval", "hosts": found}
        refused = sorted({host for host in hosts if project and egress.decide(host, project, state, answers) == "deny"})
        if refused:
            return {"state": "not_possible", "gap": "host_denied", "hosts": refused,
                    "cause": f"the user refused {', '.join(refused)}", "remedy": "analyze again: the hosts are asked again"}
        return None
    return asked


def _found(manifest, steps: dict, begun: dict, recorded: list[dict], asked, project: str | None = None,
           offers: tuple | None = None, env_ctx: dict | None = None, *, history: bool = False) -> dict:
    """The actions `recognize_stack`, `find_modules` and `find_entry_points` find, by kind, from their records when the
    records' owners say they are fresh (a kind without one is None): the stack's tool, the pre-map's and the entry points'
    sources that are not `not_needed` (of the pre-map, those with commands; a source with no command reads files), and the apps the pre-map declares
    (`starts`) or the user or the assistant states for the `project` (`commands`), which `run_and_observe` explores: its
    target is the root with the `argv`, `surface` and `declared_in` of the start that runs there (`_started`), and an
    app whose start is a stated command carries that start's `by` and `grade`; while a host the exploration's run
    asked for (the tool `dynamic.APP`) waits for an answer, each is `awaiting_approval` with the hosts. A folder on a
    surface not run yet (`dynamic.app.plan`, with the modules of the stack record as last written,
    `technologies.recorded`) is `not_possible` with the gap `ui_execution_deferred:<surface>`, also where no start is
    declared. Each carries the `alternatives` of its folder (`_alternatives`): the starts the last run of the step
    offered (`dynamic.offered_of`, `kind` `starts`), else the pre-map's (`dynamic.offered(None, record)`); `offers` is `_offers`' reading,
    made here where it is not given."""
    import json
    from daodan.core import commands
    from daodan.core import confinement
    from daodan.core import entry_points
    from daodan.core import premap
    from daodan.core import stack_recognition
    from daodan.core import dynamic
    from daodan.core.dynamic import APP, app
    found = {}
    try:
        if record := stack_recognition.fresh(manifest):
            checker = next((c for c in record.get("checkers", ()) if c.get("checker") == "stack-analyser"), {})
            state = ({"state": "done"} if checker.get("state") == "ran" else
                     {"state": "failed", "cause": checker.get("reason")} if checker else {"state": "pending"})
            found["recognize"] = [_action("recognize_stack:stack-analyser", "recognize_stack", "recognize",
                                          {"technologies": len(stack_recognition.ids(record) or ())}, False, False, state)]
        for kind, owner in (("model", premap), ("entries", entry_points)):
            if owner.state(manifest)["state"] != "fresh":
                continue
            if kind == "model":
                ctx = env_ctx if env_ctx is not None else _env_context(manifest, project, history=history)
                record, ui_record = ctx["record"], ctx["ui"]
            else:
                entries_path = owner.path(manifest)
                confinement.reject_link_chain(entries_path)
                record = json.loads(entries_path.read_text(encoding="utf-8"))
            step = KINDS[kind][0]
            found[kind] = [_source_action(step, kind, status, record.get("gaps", ()), asked)
                           for status in record.get("sources", ()) if status.get("state") != "not_needed"]
            if kind == "model":
                waiting = {}  # the roots on a surface not run yet: never run, whatever the app's events say
                offered, units, choices = offers or _offers(manifest, project)
                shown = _alternatives(_starts(offered, record), units, choices, ui_record=ui_record)
                chosen = {one["root"]: one for flag in ("preselected", "chosen") for one in shown if one[flag]}
                app_plan = app.plan(record, units=units, ui_record=ui_record, picked=list(chosen.values()))
                for gap in app_plan["gaps"]:  # a folder that starts on an active surface runs
                    if gap["kind"].startswith(f"{app.DEFERRED}:") and chosen.get(gap["root"], {}).get("surface") not in app.ACTIVE:
                        waiting.setdefault(gap["root"], []).append(gap)
                # the hosts its run asked for (`dynamic._app`) first, then its events
                state = _waiting(asked({APP}), _events(RUN_AND_OBSERVE, APP, begun, recorded))
                if history:
                    ctx = None
                # Non-UI services start too. Only browser exploration is omitted.
                if not history:
                    from daodan.core.dynamic import recipe
                    said = recipe.foreseen(record, shown, choices, units, ui_record, project,
                                            {key: ctx[key] for key in ("tracked", "user_values", "examples", "start_files")})
                    shown = [{**one, **({"readiness": said[id(one)]} if id(one) in said else {}),
                              **({"files": [{"path": path, "saved": path in (ctx["start_files"].get(
                                  commands.env_slot_key("starts", one["root"])) or {})} for path in one["files"]]}
                                 if one.get("files") else {})} for one in shown]
                start_roots = {one["root"] for one in shown}
                found["explore"] = [_action(f"{RUN_AND_OBSERVE}:{APP}:{root}", RUN_AND_OBSERVE, "explore",
                                            {"root": root, **{key: chosen[root][key] for key in ("argv", "surface", "declared_in")
                                                              if root in chosen}}, True, True,
                                            {**{key: value for key, value in state.items()  # not run: no times
                                                if not (root in waiting and key in TIMES)},
                                             **{key: value for key, value in chosen.get(root, {}).items()
                                                if key in ("by", "grade")}, **_deferred(waiting.get(root)),
                                             **_listed([one for one in shown
                                                        if one["root"] == posixpath.normpath(root or ".")], choices, ctx)})
                                    for root in sorted(start_roots | set(waiting))]
    except (OSError, ValueError, KeyError):  # a record that cannot be read: its step's own action says the step
        pass
    return found


def _deferred(gaps: list[dict] | None) -> dict:
    """The state of an app whose surface is not run yet (`dynamic.app.DEFERRED`): `not_possible` with the gap, its
    causes and remedy; nothing without one."""
    if not gaps:
        return {}
    return {"state": "not_possible", "gap": gaps[0]["kind"], "cause": "; ".join(gap["detail"] for gap in gaps),
            "remedy": gaps[0]["remedy"]}


def _source_action(step: str, kind: str, status: dict, gaps, asked) -> dict:
    """A source of a record as an action: `done` when it ran, `failed`, `not_possible` where it could not run (with the
    `model_not_run` gap where a cause is known), `pending` where its commands wait for a runner; or waiting for, or refused,
    the hosts it asked for."""
    from daodan.core.premap import DEFERRED_CAUSE
    name, tools = status["source"], status.get("tools") or ()
    mine = [gap for gap in gaps if gap.get("source") == name]
    unrun = next((gap for gap in mine if gap.get("kind") == "model_not_run"), None)
    state = ({"state": "done"} if status["state"] == "ran" else
             {"state": "failed", "cause": status.get("reason")} if status["state"] == "failed" else
             {"state": "not_possible", "cause": status.get("reason"), "remedy": status.get("install")}
             if status["state"] == "unavailable" else
             {"state": "not_possible", "gap": "model_not_run", "cause": unrun.get("cause") or unrun["detail"],
              "remedy": unrun["remedy"]} if unrun and unrun.get("remedy") and unrun.get("cause") != DEFERRED_CAUSE else
             {"state": "pending", **({"gap": "model_not_run"} if unrun else {})})
    hosts = {host for gap in mine for host in (gap.get("hosts") or [gap.get("host")] if gap.get("kind") in
                                                  ("approval_required", "host_denied") else ()) if host}
    state = asked(tools, hosts) or state
    container = bool(tools)  # its commands run in Daodan's container; a reader runs nothing
    return _action(f"{step}:{name}", step, kind, {"source": name}, KINDS[kind][1] and container, container,
                   {**({"tools": list(tools)} if tools else {}),
                    **({"phases": status["phases"]} if status.get("phases") else {}), **state})


def _events(step: str, analyzer: str, begun: dict, recorded: list[dict]) -> dict:
    """The state the last `analyzer.*` event of `analyzer` gives since `step` began; `pending` without one. An analyzer
    that started carries its times (`TIMES`): `started_at`, the `at` of its last `analyzer.started`, and `ended_at`, the
    `at` of the event that ended it. One that never started (already fresh, not able to run here) has neither."""
    state, began, ended = {"state": "pending"}, None, None
    for event in recorded[begun[step]:] if step in begun else ():
        if event.get("step") != step or event.get("analyzer") != analyzer:
            continue
        if str(event.get("kind")).startswith("analyzer."):
            state = _analyzer_state(event)
            began, ended = (event.get("at"), None) if event["kind"] == "analyzer.started" else (began, event.get("at"))
        elif event["kind"] == "gap" and (gap := event.get("data", {}).get("gap", {})).get("kind") == "no-static-graph":
            # An observer blocked on all its languages never emits analyzer.started.
            state = {"state": "not_possible", "cause": gap["detail"], "remedy": "check the link_calls step"}
    return {**state, **({"started_at": began, **({"ended_at": ended} if ended else {})} if began else {})}


def _waiting(asked: dict | None, seen: dict) -> dict:
    """The request that waits for an answer (`_asked`), with the times of the analyzer that made it; else what its
    events say (`_events`)."""
    return {**{key: seen[key] for key in TIMES if key in seen}, **asked} if asked else seen


def _steps(header: dict | None, unreadable: str | None, recorded: list[dict]) -> tuple[list[dict], dict]:
    """The nine steps with their state, and the journal's index where each of the pipeline's began last. A step's last
    event decides its state; one older than the last event of a step before it belongs to an analysis before, and the
    step is `pending` in this one. A step of the pipeline carries its times from the journal: `started_at`, the `at` of
    its `step.started` or `step.skipped`, and `ended_at`, the `at` of its `step.finished`, `step.failed` or
    `step.skipped`. A failed step carries its `cause` and `remedy`, and so does a skipped one whose `step.skipped`
    says them (`run_and_observe` with nothing to run)."""
    from daodan.core import pipeline
    listed = ({"state": "failed", "cause": unreadable, "remedy": "write the snapshot again"} if unreadable else
              {"state": "pending" if header is None else "done"})
    read = {"state": "done" if header is not None and header.get("reading") != "not-started" else "pending"}
    steps = [{"id": step.NAME, **status, "executes": step.EXECUTES, "stops": step.WITHOUT is None}
             for step, status in zip(pipeline.REGISTRY.steps[:2], (listed, read), strict=True)]
    last, begun = {}, {}
    for number, event in enumerate(recorded):
        if str(event.get("kind")).startswith("step."):
            _, before = last.get(event.get("step"), (-1, None))
            last[event.get("step")] = (number, event)
            # a step that ran and found nothing to do began at its `step.started`
            if event["kind"] == "step.started" or event["kind"] == "step.skipped" and (
                    before is None or before["kind"] != "step.started"):
                begun[event.get("step")] = number
    floor = -1
    for step in pipeline.STEPS:
        number, event = last.get(step.NAME, (-1, None))
        entry = {"state": "pending"}
        if event is not None and number > floor:
            floor, data = number, event.get("data") or {}
            entry = {"state": {"step.started": "running", "step.skipped": "skipped", "step.failed": "failed",
                               "step.finished": "failed" if data.get("failed") else "done"}[event["kind"]]}
            if step is pipeline.RunAndObserve:
                entry.update({key: data[key] for key in ("requested", "outcome", "work") if key in data})
            if data.get("reason") == "inputs unchanged":
                entry["reused"] = True
            if entry["state"] == "failed":
                entry.update({"cause": data.get("cause") or data.get("failed") or event.get("message"),
                              "remedy": data.get("remedy") or step.WITHOUT})
            elif entry["state"] == "skipped" and data.get("cause"):  # one that ran nothing says why, as a failed one
                entry.update({"cause": data["cause"], **({"remedy": data["remedy"]} if data.get("remedy") else {})})
            began = recorded[begun[step.NAME]].get("at") if step.NAME in begun else None
            ended = event.get("at") if event["kind"] != "step.started" else None
            entry.update({**({"started_at": began} if began else {}), **({"ended_at": ended} if ended else {})})
        else:
            begun.pop(step.NAME, None)
        steps.append({"id": step.NAME, **entry, "executes": step.EXECUTES, "stops": step.WITHOUT is None})
    return steps, begun


def outcome(parts: list[dict]) -> str:
    """A completed operation with no successful part has no success, including an empty dynamic run."""
    results = {part.get("outcome") for part in parts}
    if not results.intersection({"total", "partial"}):
        return "none"
    return "total" if results == {"total"} else "partial"


def _results(by_id: dict, actions: list[dict], begun: dict, recorded: list[dict]) -> None:
    """Use the same receipts for the live plan and history. A skipped step has no new outcome.
    The assembly's verdict and individual dynamic runs are more precise than an analyzer's end event."""
    from daodan.core import dynamic
    groups, runs = collections.defaultdict(list), collections.defaultdict(list)
    for run in by_id[RUN_AND_OBSERVE].get("work", ()):
        runs[run["analyzer"], run["root"] if run["analyzer"] == dynamic.APP else None].append(run)
    for number, event in enumerate(recorded):
        name, analyzer = event.get("step"), event.get("analyzer")
        if name not in begun or number < begun[name] or name not in by_id:
            continue
        step, data = by_id[name], event.get("data") or {}
        if name == "check_dependencies" and (security := data.get("security")):
            step["outcome"] = {"ready": "total", "partial": "partial", "unavailable": "none"}[security["state"]]
            step["security"] = {key: value for key, value in security.items() if key != "path"}
        if event["kind"] in ("graph.ready", "graph.failed") and data.get("assembly"):
            step["outcome"] = {"ready": "total", "partial": "partial", "failed": "none"}[data["assembly"]["state"]]
        if event["kind"] == "gap" and (gap := data.get("gap")):
            problem = {key: gap[key] for key in ("kind", "language", "cause", "remedy") if gap.get(key)}
        elif event.get("level") in ("error", "warning"):
            problem = {key: data[key] for key in ("cause", "remedy") if data.get(key)}
        else:
            continue
        step.setdefault("problems", []).append({**problem, **({"analyzer": analyzer} if analyzer else {})})
    for action in actions:
        name = action["step"]
        step = by_id[name]
        groups[name].append(action)
        if step.get("requested") is False and step["state"] == "skipped":
            action.update(state="skipped", cause=step.get("cause"))
            action.pop("remedy", None)
            continue
        if step.get("reused") or action["state"] == "skipped":
            action["reused"] = True
        if action["state"] in ("failed", "not_possible"):
            action["outcome"] = "none"
        elif action["state"] in ("done", "skipped"):
            action.setdefault("outcome", step.get("outcome", "total") if action["id"] == name else "total")
        if name == RUN_AND_OBSERVE and "work" in step:
            key = ((dynamic.APP, posixpath.normpath(action["target"]["root"] or ".")) if action["kind"] == "explore"
                   else (action["id"].removeprefix(f"{name}:"), None))
            mine = runs.get(key, [])
            if mine or action["state"] == "done":
                action["outcome"] = outcome(mine)
    for name, step in by_id.items():
        if step["state"] == "failed":
            step["outcome"] = "none"
        elif step.get("reused") and any("outcome" in item and item["id"] != name for item in groups[name]):
            step["outcome"] = outcome(groups[name])
        elif step["state"] == "done" and "outcome" not in step:
            step["outcome"] = outcome(groups[name]) if groups[name] else "total"


def _action(identifier: str, step: str, kind: str, target: dict, project_code: bool, container: bool,
            state: dict) -> dict:
    return {"id": identifier, "step": step, "kind": kind, "target": target, "project_code": project_code,
            "container": container, **state}


def _node_action(node: dict, steps: dict, begun: dict, recorded: list[dict], unparsed: dict, asked,
                 listed: dict | None = None) -> dict:
    """A node of the plan as an action: a reading's from the store; a resolver's or an observer's from its analyzer's
    events since its step began, `not_possible` when the need of each of its languages failed, or waiting for the hosts
    its adapter asked for (the tool `egress.asking` names). Carries `needs` when the node waits on upstream nodes.
    An observer's carries its `alternatives` and `none_chosen` (`listed`, `_listed`)."""
    kind = NODE_KIND[node["step"]]
    state = {"state": "pending"}
    if node["step"] == READ_CODE:
        if node["id"] in unparsed:
            state = {"state": "failed", "cause": unparsed[node["id"]], "remedy": _parser_install()}
        elif steps[READ_CODE]["state"] == "done":
            state = {"state": "done"}
    else:
        state = _events(node["step"], node["adapter"], begun, recorded)
        stopped = blocked(node, unparsed) if node["step"] == LINK_CALLS else {}
        if state["state"] == "pending" and stopped and set(stopped) == set(node["on"]["languages"]):
            state = {"state": "not_possible", "cause": "; ".join(reason for _need, reason in stopped.values()),
                     "remedy": _parser_install()}
        state = _waiting(asked({node["adapter"]}), state)
    return _action(node["id"], node["step"], kind, node["on"], KINDS[kind][1] and node["container"], node["container"],
                   {**state, **({"needs": list(node["needs"])} if node.get("needs") else {}), **(listed or {})})


def _analyzer_state(event: dict) -> dict:
    data = event.get("data") or {}
    said = {key: data[key] for key in ("cause", "remedy", "memory", "outcome") if data.get(key)}
    if event["kind"] == "analyzer.started":
        return {"state": "running"}
    if event["kind"] == "analyzer.unavailable":
        return {"state": "not_possible", **said}
    if event.get("level") == "error":
        return {"state": "failed", **said}
    return {"state": "skipped" if data.get("fresh") else "done", **said}


def _parser_install() -> str:
    from daodan.core import engine_pass
    return engine_pass.PARSER_INSTALL


def _project(manifest) -> str | None:
    from daodan.core import egress
    try:
        return egress.project_of(manifest)
    except (OSError, ValueError, KeyError):
        return None


def _policy(project: str | None) -> dict:
    """What a run may reach and where it runs: the canonical hosts of `package-managers.json` and the project's approved
    ones are open, one the project blocked is refused, every other asks (`egress.load`: the lists of its project file),
    and only the app answers (`egress.reply`); the container
    engine is Daodan's own, its Kiri, else off with the cause and remedy of `container.unavailable` (asked again by
    `container.find_engine` when a run starts). `memory_gb` is the memory of each container that builds, tests and
    starts the project: `kept` what the person set for it on this machine (`commands.memory_gb`, None for none),
    `default` the GB this host gives now without it (`dynamic.runner.automatic`: a CI runner's, or what the free memory
    carries)."""
    from daodan.core import commands
    from daodan.core import container
    from daodan.core import egress
    from daodan.core.dynamic import runner
    state = egress.load(project)
    gap = container.unavailable()
    return {"network": {"canonical": list(container.REGISTRIES), "approved": state["always"],
                        "blocked": state["block"], "other": "ask", "answered_in": "app"},
            "container": ({"engine": "off", "cause": gap.cause, "remedy": gap.remedy} if gap else
                          {"engine": "daodan"}),
            "memory_gb": {"kept": commands.memory_gb(project) if project else None,
                          "default": round(runner.automatic()[1] / 2**30, 1)}}
