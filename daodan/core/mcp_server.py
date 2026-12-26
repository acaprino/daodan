# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=2.0.0,<3", "networkx>=3.4,<4", "tree-sitter==0.26.0", "tree-sitter-language-pack==1.13.5", "sqlglot>=30", "PyYAML>=6", "protobuf==7.36.2", "pip-requirements-parser==32.0.1", "jsonpointer==3.0.0", "jsonschema>=4.20", "packaging>=26.4", "semver==3.0.4", "node-semver==0.9.2", "poetry-core==2.5.0", "cryptography>=43", "google-re2==1.1.20261208", "pyahocorasick==2.3.1"]
# ///
"""Local stdio access to the project-bound Codebase Map service.

The host owns LLM workers and continuation. This transport exposes deterministic
operations, persisted run events and request-scoped progress, without a scheduler.
"""

from __future__ import annotations

import argparse
from functools import partial
import json
from pathlib import Path
from typing import Literal

import anyio
from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from daodan.core.mcp_service import launch_project, MapService
from daodan.core import secret_mask


async def _invoke(ctx: Context, operation, *args, **kwargs) -> dict:
    """Report operation milestones; let an in-flight atomic mutation finish."""
    await ctx.report_progress(0, message=f"Starting {operation.__name__}")
    try:
        result = await anyio.to_thread.run_sync(partial(operation, *args, **kwargs))
    except (ValueError, OSError, TypeError, KeyError) as error:
        safe = await anyio.to_thread.run_sync(partial(secret_mask.tool_result, {"error": str(error)}))
        raise ToolError(safe["error"]) from None
    except Exception as error:
        # Any other failure is still a tool result the client can read, never
        # a protocol fault that ends the session.
        raise ToolError(f"internal error in {operation.__name__}: {type(error).__name__}") from None
    await ctx.report_progress(1, message=f"Finished {operation.__name__}")
    session = getattr(ctx, "session", None)
    notify = getattr(session, "send_resource_updated", None)
    if callable(notify) and operation.__name__ in ("create_run", "modules", "index", "checkpoint", "publish", "stop",
                                                   "ui_requests", "ui_done"):
        try:
            await notify("daodan://project/live")
        except Exception:  # noqa: BLE001 - optional notification must never fail the tool call
            pass
    return await anyio.to_thread.run_sync(partial(secret_mask.tool_result, result))


def _mcp_task_environment() -> dict[str, str]:
    """Propagate configured AI profile (`DAODAN_PROFILE` / `DAODAN_ENGINE` / saved active profile) to detached MCP passes."""
    import os
    from daodan.core import engines, repository

    env: dict[str, str] = {}
    if os.environ.get("DAODAN_TASK"):
        return env
    if (os.environ.get(engines.PROFILE_ENV) or "").strip():
        payload = engines.profile_task_setting(os.environ)
        if payload:
            raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
            env["DAODAN_TASK"] = raw
            if not os.environ.get("DAODAN_UI_ENGINE"):
                env["DAODAN_UI_ENGINE"] = raw
        return env
    if (os.environ.get("DAODAN_ENGINE") or "").strip():
        return env
    work = Path(os.environ[engines.WORK_ENV]) if os.environ.get(engines.WORK_ENV) else repository.default_work()
    if (work / engines.STORE).is_file():
        chosen = engines.recalled(work, os.environ)
        payload = engines.task_setting(chosen)
        if payload:
            raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
            env["DAODAN_TASK"] = raw
            if not os.environ.get("DAODAN_UI_ENGINE"):
                env["DAODAN_UI_ENGINE"] = raw
    return env


def create_server(
    project: str | Path,
    store: str | None = None,
    allow_tools: set[str] | frozenset[str] | None = None,
) -> MCPServer:
    service = MapService(project, store, task_environment=_mcp_task_environment)
    server = MCPServer("codebase-map")
    read_only = ToolAnnotations(read_only_hint=True, open_world_hint=False)
    writes = ToolAnnotations(read_only_hint=False, open_world_hint=False)
    allowed = None if allow_tools is None else frozenset(allow_tools)
    registered: set[str] = set()

    def expose(*, annotations: ToolAnnotations):
        def decorate(func):
            registered.add(func.__name__)
            if allowed is None or func.__name__ in allowed:
                return server.tool(annotations=annotations)(func)
            return func
        return decorate

    def publish(run_id: str) -> dict:
        result = service.publish(run_id)
        if not result.get("published"):
            raise ValueError("Publication refused: " + json.dumps(result, sort_keys=True))
        return result

    @expose(annotations=read_only)
    async def codebase_map_scope(ctx: Context, target: str = ".") -> dict:
        """Count the target inventory and exclusions without starting an analysis."""
        return await _invoke(ctx, service.scope, target)

    @expose(annotations=writes)
    async def codebase_map_create_run(
        ctx: Context, target: str, run_id: str,
        depth: Literal["full", "lite"] = "full", critical: bool = False,
        comments: bool = False, docs_only: bool = False,
        phase: int | None = None, stop_after: int | None = None,
        format: Literal["sqlite", "json"] = "sqlite", engine: bool = True,
        run_commands: Literal["none", "preselected"] | None = None,
    ) -> dict:
        """Prepare a classic run and snapshot, and start the call-resolution engine pass beside it in the background (engine=false skips it); the result's engine reports its state and, per language, its coverage (sites with an answer by class, holes by class, uncertain arcs, complete or lower-bound). The host must dispatch its analysis workers. The pass always runs the project's tests and starts its apps in Daodan's container, to observe the calls they make: with run_commands not given, what the person chose in the App, or each folder's preselected command. It costs time and memory. run_commands=none turns that off for this analysis: pass it only when the person asked for it before the analysis starts; run_commands=preselected runs each folder's preselected command whatever the person chose."""
        return await _invoke(ctx, service.create_run, target, run_id, depth=depth,
                             critical=critical, comments=comments, docs_only=docs_only,
                             phase=phase, stop_after=stop_after, format=format, engine=engine,
                             run_commands=run_commands)

    @expose(annotations=read_only)
    async def codebase_map_runs(ctx: Context) -> dict:
        """List this project's canonical analysis runs and active registry."""
        return await _invoke(ctx, service.runs)

    @expose(annotations=read_only)
    async def codebase_map_status(ctx: Context, run_id: str) -> dict:
        """Read canonical state and actual delivery gaps, including direct worker changes, and the call-resolution engine state and, per language, its coverage (sites with an answer by class, holes by class, uncertain arcs, complete or lower-bound), and the analysis's last progress (step, analyzer, done of total, and `within`: the phase in its container and how far its tool is), the one plan (`plan`: the nine steps with their state, the policy of network and container, the actions with their state, `awaiting_approval` included, and the gaps), and the hosts it waits for the person to approve, by tool (`egress`: read only, they are answered only in Daodan's app)."""
        return await _invoke(ctx, service.status, run_id)

    @expose(annotations=writes)
    async def codebase_map_set_command(
        ctx: Context, run_id: str, kind: Literal["tests", "starts", "builds"], root: str, argv: list[str],
        port: int | None = None, surface: str | None = None,
    ) -> dict:
        """Propose the command that runs the tests of, starts or builds a folder (`root`, from the project's root) of the run's project, as its words (`argv`). It is kept as the assistant's (`proposto`) in the project file of Daodan's app, and listed there, never preselected; for a folder with no such file, for this run alone; only the person confirms, removes or chooses it there, and it never replaces theirs. It runs only in Daodan's container."""
        return await _invoke(ctx, service.set_command, run_id, kind, root, argv, port=port, surface=surface)

    @expose(annotations=read_only)
    async def codebase_map_outline(
        ctx: Context, run_id: str, path: str | None = None,
        pattern: str | None = None, limit: int = 100,
    ) -> dict:
        """Navigate the bound snapshot's symbol metadata; this is not a source read."""
        return await _invoke(ctx, service.outline, run_id, path=path, pattern=pattern, limit=limit)

    @expose(annotations=read_only)
    async def codebase_map_graph(
        ctx: Context, run_id: str, paths: list[str] | None = None,
        hops: int = 2, limit: int = 100, engine_store: str | None = None,
    ) -> dict:
        """Query verified static links and diagnostics for a run's source manifest. A call a recorded run executed lists the run's ends in `observations`, beside its proven target; edge_view.coverage names, per language, the files whose calls no run executed (`observed.files.not_executed`)."""
        return await _invoke(ctx, service.graph, run_id, paths=paths, hops=hops, limit=limit,
                             engine_store=engine_store)

    @expose(annotations=writes)
    async def codebase_map_modules(
        ctx: Context, run_id: str, query: str | None = None, refresh: bool = False, brief: bool = False,
        limit: int = 10, proposals: list[dict] | None = None, replace_proposals: bool = False,
    ) -> dict:
        """Modules of the bound run: build units read from manifests (npm, pnpm, uv, Cargo, Go, Maven, Gradle, .NET, Composer, Gems, pub, Swift, Mix, Deno, Nx, Lerna, CMake, Cabal, Stack, sbt, Terraform, Zig, Julia, dune), modules declared by the project in codebase-modules.json, and modules a model proposed. Without arguments: the summary with every module's provenance, kind, location, status, paths and edges (declares, contains, imports, calls, uses). query: the candidates for a name, alias or path with paths, files, members, relations as read scope, evidence and gaps; status resolved, needs_clarification, incomplete or unknown, never promoting an inferred module. brief: what a model needs before proposing (modules so far, symbols per file, member format, rule). proposals: records {name, kind: component | feature (required), location: internal | external, responsibility, members: [path::Symbol | path] (none when external), evidence: [path#heading], at least one} beside the snapshot, verifies every member and rebuilds; a proposal stays inferred until the project declares it. refresh rebuilds a missing or stale graph."""
        return await _invoke(ctx, service.modules, run_id, query=query, refresh=refresh, brief=brief, limit=limit,
                             proposals=proposals, replace_proposals=replace_proposals)

    @expose(annotations=read_only)
    async def codebase_map_search(
        ctx: Context, run_id: str, query: str, anchors: list[dict] | None = None, limit: int = 20,
    ) -> dict:
        """Rank the bound run's lexical index for a query: exact symbol or traceback anchors first, then subtoken matches. Returns entity ids, kinds, paths, line spans, signatures and scores, never source; read hits with codebase_map_read. A missing, stale or corrupt index is a gap naming codebase_map_index."""
        return await _invoke(ctx, service.search, run_id, query, anchors=anchors, limit=limit)

    @expose(annotations=writes)
    async def codebase_map_index(ctx: Context, run_id: str, check: bool = False, break_lock: bool = False,
                                 targets: list[str] | None = None,
                                 run_commands: Literal["none", "preselected"] | None = None) -> dict:
        """Report the bound run's lexical index state (fresh, missing, stale, corrupt, failed) and repair it unless check is true; break_lock removes the lock a crashed build left behind. Also reports the call-resolution engine store (fresh, running, missing, stale, failed, unavailable) and, per language, its coverage (sites with an answer by class, holes by class, uncertain arcs, complete or lower-bound), and, unless check is true, restarts its pass when it is not fresh or running. targets (working run only): paths of the project inside the run's target (no path::symbol) to index again at once, after you edit them: a changed one is read again into the snapshot and only what its change moves is indexed again; each target comes back with its language's edge state (fresh, running, ...) and, when fresh, its edges and holes by class with their cause. A pass that restarts always runs the project's tests and starts its apps in Daodan's container (with run_commands not given, what the person chose in the App, or each folder's preselected command), which costs time and memory; run_commands=none turns that off for this restart: pass it only when the person asked for it. run_commands=preselected restarts the pass even on a fresh store, its fresh static steps reused, to run each folder's preselected command."""
        return await _invoke(ctx, service.index, run_id, check=check, break_lock=break_lock, targets=targets,
                             run_commands=run_commands)

    @expose(annotations=writes)
    async def codebase_map_flows(ctx: Context, run_id: str, rules: list[dict] | None = None, start: str | None = None,
                                 direction: str = "from", level: str = "codice", limit: int = 100,
                                 card: dict | None = None, brief: bool = False, map: dict | None = None,
                                 about: str | None = None, levels: list[str] | None = None,
                                 entry_offset: int | None = None, shape_offset: int | None = None,
                                 shape_answers: dict | None = None, trace_offset: int | None = None,
                                 trace_id: str | None = None, trace_decision: dict | None = None,
                                 next_question: bool = False, effect_offset: int | None = None) -> dict:
        """Flows of the bound run, from the project's link rules. Without recorded rules it returns the rule format (status needs_rules) and the technologies the registry recognizes in each build unit: read the few files that decide how the project reads and writes its state, calls and declares its routes, reaches its stores and binds user actions, then pass rules to record them. Without start: entry points (routes, user actions, scheduled work), stores with their writers and readers, routes linked, declared gaps and unmet_rules, the rules that match nothing in the code: correct or drop them. With start, a node as file::symbol, store:name/key or module:name: direction from follows what it causes, to follows where its data comes from, through lists the entry points whose flow holds it. level is codice (symbols), moduli (the same code by module), dati (store accesses) or persone (user actions and who shows the data). Links are direct (in the code), deduced (a rule pairs both ends) or declared (an external module); a value a rule cannot read is a gap, never a guess. card {name, type (dati, ux, servizio, dispositivo, misto), text} records your card of the flow at start: read the steps, open the source only where the data is written, read or changed, and write what happens to the data at each step; every line cites a file:line that is a step of this flow, or the card is refused. A flow answer carries its card, with fresh false when its files or supporting flow evidence changed. The system map (named nodes, flows, areas): brief=true returns the system brief, the map format and the areas to go through; map={...} records a proposal and reports accepted and refused evidence and flags incomplete flows with the missing steps, and the coverage; about="name" answers for an area, a flow or a node by id or current name, and with levels, the natures of its nodes (persone, logico, dati, codice, fisico), shows that flow at those levels. level is for a flow from start, levels for the system map. entry_offset=0 pages through unclassified AST entry candidates, even before rules; continue at next_offset. shape_offset pages the unknown forms; classify their rows with shape_answers. trace_offset pages the path cards; trace_id reads one card by numbered steps. next_question returns the next unreviewed card. trace_decision records a named chain by step numbers or an unresolved/excluded reason. These queries reuse snapshot evidence, even before custom link rules.

        Read source_gap_count separately for missing entry sources and expired observations. The trace's
        evidence_summary counts original steps before grouping and paging. A complete search may have zero
        observed_steps. Observed requests prove sending only. No count establishes an end-to-end execution.
        For a recorded passive result the summary includes passive coverage and risk counts per app.
        A uniquely matched entry and its trace card carry passive evidence with origin tool-reported,
        record_key, locator and the sanitised alert. Check gaps for incomplete coverage and unmatched
        alerts. Reading a flow never starts the app or ZAP. A tool report requires independent review."""
        return await _invoke(ctx, service.flows, run_id, rules=rules, start=start, direction=direction,
                             level=level, limit=limit, card=card, brief=brief, map=map, about=about, levels=levels,
                             entry_offset=entry_offset, shape_offset=shape_offset, shape_answers=shape_answers,
                             trace_offset=trace_offset, trace_id=trace_id, trace_decision=trace_decision,
                             next_question=next_question, effect_offset=effect_offset)

    @expose(annotations=read_only)
    async def codebase_map_trace(ctx: Context, run_id: str, start: str, direction: str = "from", level: str = "codice",
                                 limit: int = 100, uncertain: bool = False) -> dict:
        """Follow the bound run's links from start without recording anything.

        Use file::symbol, store:name/key or module:name for start. Direction from follows what start
        causes, to follows where its data comes from, through lists entry points whose flow holds it.
        Level is codice (symbols), moduli, dati (store accesses) or persone.
        complete describes the search within known links. Read gaps, source_gap_count and stopped.
        For from/to, evidence_summary counts original steps before grouping and paging. Check links
        against the source. A link with origin osservato means a recorded run executed that call.
        When the site and target match a proven link, the run executed the proven call. A captured
        request only proves it was sent. Even observing every step cannot establish a single
        end-to-end execution without correlating those steps.
        uncertain=true (from or to, level codice) also follows alternatives where a trace stops.
        Each link carries uncertain_steps. An uncertain link gives its reason. The cut count tells
        you how many links the limit left out."""
        return await _invoke(ctx, service.trace, run_id, start, direction=direction, level=level, limit=limit,
                             uncertain=uncertain)

    @expose(annotations=read_only)
    async def codebase_map_read(ctx: Context, run_id: str, requests: list[dict]) -> dict:
        """Read hash-verified source blocks using path, symbols, ranges or full_file requests."""
        return await _invoke(ctx, service.read, run_id, requests)

    @expose(annotations=writes)
    async def codebase_map_context(
        ctx: Context, run_id: str, request: dict, recipient: dict,
        out: str = 'context', cursor: str | None = None, base_run_id: str | None = None,
        embedding_result: str | None = None,
    ) -> dict:
        """Write bounded static evidence and a resumable cursor. Returns compact paths; no implicit index refresh or model startup."""
        return await _invoke(ctx, service.context, run_id, request, recipient, out=out,
                             cursor=cursor, base_run_id=base_run_id, embedding_result=embedding_result)

    @expose(annotations=read_only)
    async def codebase_map_edit_impact(
        ctx: Context, run_id: str, targets: list[str], neighbors: int = 20,
        history: int = 5, include_source: bool = True, hops: int = 1,
        include_neighbor_source: bool = False, include_slices: bool = False,
        budget_chars: int = 120000, engine_store: str | None = None,
    ) -> dict:
        """Before editing symbols: digests, signatures, cards, L1/L2 neighbours, optional verified neighbour source and lazy slices."""
        return await _invoke(ctx, service.edit_impact, run_id, targets, neighbors=neighbors,
                             history=history, include_source=include_source, hops=hops,
                             include_neighbor_source=include_neighbor_source,
                             include_slices=include_slices, budget_chars=budget_chars,
                             engine_store=engine_store)

    @expose(annotations=read_only)
    async def codebase_map_symbols_at(
        ctx: Context, run_id: str, requests: list[dict] | None = None,
        base_run_id: str | None = None, diff: str | None = None,
    ) -> dict:
        """Map line ranges, or a unified diff between two runs, to symbols and declared gaps."""
        return await _invoke(ctx, service.symbols_at, run_id, requests=requests,
                             base_run_id=base_run_id, diff=diff)

    @expose(annotations=read_only)
    async def codebase_map_stale_callers(
        ctx: Context, run_id: str, base_run_id: str, limit: int = 100,
        base_engine_store: str | None = None, candidate_engine_store: str | None = None,
    ) -> dict:
        """Classify candidate callers of symbols changed since a base run by edit impact, validation impact and GREEN stop."""
        return await _invoke(ctx, service.stale_callers, run_id, base_run_id, limit=limit,
                             base_engine_store=base_engine_store, candidate_engine_store=candidate_engine_store)

    @expose(annotations=read_only)
    async def codebase_map_meta_query(
        ctx: Context, run_id: str, paths: list[str] | None = None, symbol: str | None = None,
        freshness: str | None = None, include_history: bool = True, limit: int = 100,
    ) -> dict:
        """Query Meta-Code symbols, their card freshness and the bounded changeset history."""
        return await _invoke(ctx, service.meta_query, run_id, paths=paths, symbol=symbol,
                             freshness=freshness, include_history=include_history, limit=limit)

    @expose(annotations=read_only)
    async def codebase_map_diff(ctx: Context, run_id: str) -> dict:
        """Compare the bound snapshot to current source without changing the run."""
        return await _invoke(ctx, service.diff, run_id)

    @expose(annotations=read_only)
    async def codebase_map_artifact(ctx: Context, run_id: str, name: str) -> dict:
        """Read one declared analysis artifact with its digest from the exact run."""
        return await _invoke(ctx, service.artifact, run_id, name)

    @expose(annotations=writes)
    async def codebase_map_checkpoint(
        ctx: Context, run_id: str, phase: int,
        event: Literal["phase_started", "phase_completed", "blocked"], message: str = "",
    ) -> dict:
        """Record a host phase hook. Completion requires the phase's actual declared outputs."""
        return await _invoke(ctx, service.checkpoint, run_id, phase, event, message=message)

    @expose(annotations=read_only)
    async def codebase_map_events(
        ctx: Context, run_id: str, after: int = 0, limit: int = 100, pipeline_after: int = 0,
    ) -> dict:
        """Replay persistent service events after a cursor, and in `pipeline` the analysis pipeline's events of the run's snapshot after their own cursor `pipeline_after`; canonical status owns completeness."""
        return await _invoke(ctx, service.events, run_id, after=after, limit=limit,
                             pipeline_after=pipeline_after)

    @expose(annotations=writes)
    async def codebase_map_resume(ctx: Context, run_id: str, phase: int | None = None) -> dict:
        """Prepare the exact unchanged run for host continuation; start no workers."""
        return await _invoke(ctx, service.resume, run_id, phase=phase)

    @expose(annotations=writes)
    async def codebase_map_stop(ctx: Context, run_id: str, reason: str) -> dict:
        """Record a partial run after the host has stopped its workers; does not terminate agents, but ends the run's call-resolution engine pass, which then stays stopped."""
        return await _invoke(ctx, service.stop, run_id, reason)

    @expose(annotations=writes)
    async def codebase_map_publish(ctx: Context, run_id: str) -> dict:
        """Publish after delivery checks. Read project.state for the separate result of saving the revision."""
        return await _invoke(ctx, publish, run_id)

    explorer: list = []

    @expose(annotations=writes)
    async def codebase_map_ui(ctx: Context) -> dict:
        """Start once the explorer of this project on 127.0.0.1 and return its address, which carries the page's token: give it only to the person. The page lists the runs, follows a run's events, creates runs and records requests for the host."""
        if not explorer:
            import atexit
            import secrets
            import threading
            from daodan.core import service_registry
            from daodan.core import visual
            token = secrets.token_urlsafe(24)
            marks = service_registry.Marks()
            atexit.register(marks.close)
            explorer.append((visual.make_server(None, visual.SCRIPT_DIR.parent / "assets" / "viewer",
                                                routes=visual.live_routes(service),
                                                actions=visual.live_actions(service), token=token,
                                                stream=visual.live_stream(service),
                                                files=visual.mark_files(marks)), token))
            threading.Thread(target=explorer[0][0].serve_forever, daemon=True).start()
        server_, token = explorer[0]
        return {"url": f"http://127.0.0.1:{server_.server_address[1]}/?token={token}"}

    @expose(annotations=writes)
    async def codebase_map_ui_requests(ctx: Context, take: bool = False, release: list[int] | None = None) -> dict:
        """List what the person asked in the explorer: kind (map, review), scope (global, changeset, feature, prompt) and their text. take=true moves the pending requests to taken and names them in `taken`; the host runs each with its own method and closes it with codebase_map_ui_done. release names taken requests a stopped session left behind, back to pending."""
        return await _invoke(ctx, service.ui_requests, take=take, release=release or [])

    @expose(annotations=writes)
    async def codebase_map_ui_done(ctx: Context, request_id: int, results: list[str] | None = None, message: str = "") -> dict:
        """Close a taken explorer request. results are project-relative JSON files with a findings or retained_findings list: the explorer shows them."""
        return await _invoke(ctx, service.ui_done, request_id, results=results or [], message=message)

    @expose(annotations=read_only)
    async def codebase_map_stack(ctx: Context, run_id: str, module: str | None = None) -> dict:
        """Get the stack for every module or a named module. Includes languages, toolchains, frameworks, declared libraries, cataloged services and tools. configured_services lists Compose and CI declarations with their source, including services outside the catalog. Global host_review proposals are unconfirmed and never establish configuration or use."""
        return await _invoke(ctx, service.stack, run_id, module=module)

    @expose(annotations=read_only)
    async def codebase_map_security(ctx: Context, run_id: str) -> dict:
        """Recheck selected dependency versions in this run against local advisories and release cycles.
        A match is evidence of a version only. Inspect the gaps, the feed age and the package source."""
        return await _invoke(ctx, service.security, run_id)

    @server.resource("daodan://project/live")
    def codebase_map_live_resource() -> str:
        """Latest reactive store pulse (hook refreshes, run milestones, UI transitions)."""
        try:
            pulse = service.live_pulse(after=0, limit=50)
        except Exception as error:
            pulse = {"error": str(error)}
        return json.dumps(secret_mask.tool_result(pulse), ensure_ascii=False)

    if allowed is not None:
        unknown = sorted(allowed - registered)
        if unknown:
            raise ValueError(f"unknown MCP tool(s) in --allow-tools: {', '.join(unknown)}")
    return server


def main(argv: list[str] | None = None) -> None:
    from daodan.core.languages.python import require_minimum_interpreter
    require_minimum_interpreter("the Codebase Map MCP server")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=None,
                        help="project binding, fixed for the lifetime of this server; "
                             "default: the host's CLAUDE_PROJECT_DIR")
    parser.add_argument("--store", default=None,
                        help="project-relative analysis store beginning with a dot directory; "
                             "default .daodan/map, fixed for the lifetime of this server")
    parser.add_argument("--allow-tools", default=None,
                        help="comma-separated list of MCP tool names to expose (default: all tools)")
    parser.add_argument("--hook", action="store_true",
                        help="run the PostToolUse refresh hook in this runtime and exit")
    args = parser.parse_args(argv)
    if args.hook:
        from daodan.core import snapshot
        raise SystemExit(snapshot.main(["hook"]))
    allow_tools = None
    if args.allow_tools is not None:
        allow_tools = {name.strip() for name in args.allow_tools.split(",") if name.strip()}
        if not allow_tools:
            parser.error("--allow-tools must name at least one tool")
    try:
        project = launch_project(args.project)
        server = (
            create_server(project, args.store, allow_tools=allow_tools)
            if allow_tools is not None
            else create_server(project, args.store)
        )
    except ValueError as exc:
        parser.error(str(exc))
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
