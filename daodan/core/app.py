#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=2.0.0,<3", "networkx>=3.4,<4", "tree-sitter==0.26.0", "tree-sitter-language-pack==1.13.5", "sqlglot>=30", "keyring>=25", "PyYAML>=6", "protobuf==7.36.2", "pip-requirements-parser==32.0.1", "jsonpointer==3.0.0", "jsonschema>=4.20", "packaging>=26.4", "semver==3.0.4", "node-semver==0.9.2", "poetry-core==2.5.0", "cryptography>=43", "google-re2==1.1.20261208", "pyahocorasick==2.3.1"]
# ///
"""The standalone app: one local server, from the address of a public repository to its graph.

    uv run --no-project --script app.py [--work DIR] [--port N] [--desktop]

The launcher composes what exists and owns its end: `repository` gives the checkout, `MapService` the run (snapshot,
pre-map, stack, and the pass that builds the graph beside it), `visual.make_server` the transport on 127.0.0.1 with
its token, `engines` the model a question is given to, `app_view` the run in the shapes the page draws (the
pre-map, the graph with its groups open in place), and `service_registry` the mark of an external node. It prints the page's
address, which carries the token.

One repository and branch is active at a time. Selecting it is work off the request: the page asks, observes
`/api/stream` (the app's state whenever it changes, the run's events as they are written), and opens the explorer of
the graph (`/`, the compiled viewer) on the run.
The explorer's routes are the service's own (`visual.live_routes`), bound to the active checkout; before one is
selected they answer that none is.

A question to the engine is the same: asked, then read. The engine reads the project only through Daodan's
operations (functions of this process for an API, the MCP server for a command line): nothing of the analysed
project runs on this machine. The chosen engine is kept in the work folder for the next start and its key in the
system's deposit of secrets (`engines.kept`); the key is said `set` or `missing`, never itself.
Finding the links between modules is a task of the engine too: it writes the project's link rules through the flows
tool and corrects them on what stays unlinked; what they link is the service's answer, never the engine's words.
When the selected run's pass ends fresh, the app reads the links and the system map recorded before, asks no engine and
records the graph in the repository's project file (`project_file`, `repositories/<owner>/<name>/project.daodan`):
a revision `analysis` each time, with the names and descriptions chosen by hand kept and shown on the graph, their
conflicts and the history read and settled through `/api/app/project/*`. The same file keeps the project's network
answers «always» and «block» (`egress`); those of a file received from someone apply once the person confirms them
(`/api/app/project/network`). It keeps the project's commands and the choice of what runs too (`commands`): one of a
file received from someone is `proposto` until the person confirms it (`/api/app/command`). MCP reads the analysis as
before.
A copy saved elsewhere can be protected with a password (`project_file.copy`). One received is shown once the person
gives its password (`/api/app/project/unlock`), and stays sealed on the disk.
The UI exploration talks to the person through its conversation (`ui_dialogue`): the page reads it and answers what it
asks at `/api/app/dialogue`. A request of an analysis that is over no longer waits (`_end_unread`).
An analysis always runs the project's tests and starts its apps in Daodan's container (what the person chose, else
each slot's preselection); only the person turns that off, before it starts (`_off`).
"""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import closing, contextmanager
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import app_view  # noqa: E402
from daodan.core import commands  # noqa: E402
from daodan.core import commit_changes  # noqa: E402
from daodan.core import confinement  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import engine_pass  # noqa: E402
from daodan.core.dynamic import ui_dialogue  # noqa: E402
from daodan.core import engines  # noqa: E402
from daodan.core import llm_orchestrator  # noqa: E402
from daodan.core import machine  # noqa: E402
from daodan.core import project_file  # noqa: E402
from daodan.core import project_recording  # noqa: E402
from daodan.core import repository  # noqa: E402
from daodan.core import sealing  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import vault  # noqa: E402
from daodan.core import view_cache  # noqa: E402
from daodan.core import visual  # noqa: E402
from daodan.core.llm_orchestrator import LINKS, MAP, ROUNDS, SYSTEM  # noqa: E402
from daodan.core.mcp_service import EVENT_FILE, MapService  # noqa: E402
from daodan.core.pipeline import events as pipeline_events  # noqa: E402
from daodan.core.snapshot_store import resolve_run_snapshot  # noqa: E402

PACKAGE = SCRIPT_DIR.parent
VIEWER, PAGE = PACKAGE / "assets" / "viewer", PACKAGE / "assets" / "app"
UNLINKED = 500  # how many calls joined to nothing the page is given, beside how many they are
LINKED = {"routes": "routes", "stores": "store_count", "gaps": "gap_count"}  # what the state says of the links
DRAWN = {"nodes": "nodes", "flows": "flows", "left": "coverage"}  # what the state says of the system map
WRITING = "the engine is writing the link rules or the system map: wait for it"  # `link` and `map`: one at a time
STALE_MAP = "the recorded map still has stale or incomplete records"  # `viewer/app/notices.ts` words this one
FINAL = ("fresh", "partial", "unavailable", "failed", "off", "stopped")  # the pass's states that change no more by themselves
STOPPED = "the person turned the Linux machine off"  # the cause of the step it ends: `viewer/app/plan.ts` words it
LEVELS = view_cache.LEVELS
TURN, RECHECK = 0.5, 1.5  # seconds between two reads of the stream, and between two reads of a running pass's state
APP_API_KEY_ENV = "DAODAN_APP_API_KEY"  # child-process memory variable carrying the App's configured remote key


def _cause(error: Exception) -> str:
    """Why a piece of work failed, as the page reads it."""
    return str(error) if isinstance(error, ValueError) else f"{type(error).__name__}: {error}"


_refusals = llm_orchestrator.capture_refusals
_why = llm_orchestrator.failure_reason


def _author() -> str:
    """Who signs a revision made by hand: the person's one label, the same that signs a command and a network
    answer (`egress.person`). A person the system does not name signs nothing: no attribution is made up."""
    person = egress.person()
    if not person:
        raise ValueError("the system gives no user name: a change made by hand needs its author")
    return person


def _mcp_launch(context: dict | None) -> dict | None:
    """The command that starts Daodan's MCP server on the checkout of `context`, None without one. `-m` alone puts
    the folder the command is started in first on `sys.path`, and a harness starts it in the analysed project's
    folder (`daodan/__main__.py`), where a file named as a module would be imported as code on the host: `-I` as
    the app itself runs, else `-P`, which leaves that folder out."""
    if context is None or not context.get("path"):
        return None
    return {"command": sys.executable, "args": ["-I" if sys.flags.isolated else "-P", "-m", "daodan.core.mcp_server",
                                                "--project", Path(context["path"]).parent.as_posix()]}


def _off(body: dict) -> dict:
    """What `MapService` is told of the dynamic step for the analysis `body` starts: nothing, so it runs, or
    `{"run_commands": "none"}` where the person turned it off before the start (`{"run_commands": "none"}` in the
    body); any other word is refused."""
    asked = body.get("run_commands")
    if asked not in (None, "none"):
        raise ValueError('run_commands is "none", which turns the dynamic step off for this analysis, or absent')
    return {"run_commands": asked} if asked else {}


def _stat_stamp(path: Path | None) -> tuple[int, int] | None:
    if path is None:
        return None
    try:
        status = path.stat()
        return (status.st_mtime_ns, status.st_size)
    except OSError:
        return None


def _env_stamp(environment) -> tuple[tuple[str, str], ...]:
    if not environment:
        return ()
    return tuple(sorted(
        (key, str(value))
        for key, value in environment.items()
        if key in ("PATH", "DAODAN_VAGO", "DAODAN_MUKADE", "DAODAN_TOOLS_DIR", "MUKADE_DATA_DIR")
        or key.endswith("_API_KEY")
    ))

NO_VAULT = "Apri prima la cassaforte: i valori e i file che dai a Daodan stanno solo lì."


class App:
    """The active repository, the work that prepares it and the question asked of the engine."""

    def __init__(self, work: Path, environment=os.environ, *, desktop_session: str | None = None):
        self.work = Path(work).resolve()
        self.work.mkdir(parents=True, exist_ok=True)
        self.service: MapService | None = None
        self.context: dict | None = None
        self.job = {"state": "idle", "step": None, "detail": ""}
        self.mcp_ready = "not prepared"  # whether the MCP server starts: said in the state
        self.environment = environment  # what `setting` reads again when a key is forgotten
        self.engine = engines.recalled(self.work, environment)
        self._harnesses: dict | None = None
        self._saving = threading.Lock()  # one `configure` at a time: the folder, the deposit and `engine` agree
        self.asked = {"state": "idle", "question": "", "text": "", "events": [], "cause": None}
        self._ask_cancel: threading.Event | None = None
        self.linked = {"state": "idle", "cause": None}  # the links between modules: see `link`
        self.mapped = {"state": "idle", "cause": None}  # the system map: see `map`
        self.recorded = {"state": "idle", "rev": None, "cause": None}  # the project file: see `_record`
        self._following = self._followed = None  # the selection whose pass's end is followed, and followed: `_follow`
        self._key: sealing.Key | None = None  # what opens the file shown, where a password protects it: kept only here
        # The opened copy that waits for its password, its name, and whether it is the one a server before this one
        # showed: that one holds what the person changed in it.
        self._awaiting: tuple[Path, str, bool] | None = None
        self._finalizing = False  # True while `_follow` runs card consolidation or records `project.daodan`
        self.offered = {"state": "idle", "cause": None}  # the commands planned again: see `_replan`
        self.marks = service_registry.Marks()  # the logos the two pages ask for
        self.machine = machine.Machine()  # Daodan's Linux machine, for its page
        self._lock, self._stop = threading.Lock(), threading.Event()
        self._wake, self._version = threading.Condition(), 0  # wakes SSE listeners on state changes or shutdown
        self._catalog_rev = self._commands_rev = 0
        self._new_password: str | None = None  # a new password of the vault, until the answer after it repeats it: `_opened_with`
        self._engine_cache: tuple | None = None
        self._commands_cache: tuple | None = None
        self._views = view_cache.ViewCache(LEVELS)  # shared graph/flow/symbols cache for the active run or file

        self._session = desktop_session
        if desktop_session:
            self._restore_selection()

    def _notify(self) -> None:
        with self._wake:
            self._version += 1
            self._wake.notify_all()

    def _prune_opened(self) -> None:
        """Remove stale `.daodan` copies in `work/opened/`, keeping the one shown, the one that waits for its password
        and any file referenced by the desktop marker."""
        opened_dir = self.work / "opened"
        if not opened_dir.is_dir():
            return
        with self._lock:
            in_use = (self.context or {}).get("project"), self._awaiting and self._awaiting[0]
        preserved = {Path(path).resolve() for path in in_use if path}
        marker = self.work / ".desktop-selection.json"
        try:
            saved = json.loads(marker.read_text(encoding="utf-8"))
            if isinstance(saved, dict) and isinstance(saved.get("file"), str) \
                    and re.fullmatch(r"file-[0-9a-f]{32}", saved["file"]):
                preserved.add((opened_dir / (saved["file"][5:] + ".daodan")).resolve())
        except (OSError, ValueError):
            pass
        for candidate in opened_dir.glob("*.daodan"):
            try:
                if candidate.is_file() and not candidate.is_symlink() and candidate.resolve() not in preserved:
                    candidate.unlink(missing_ok=True)
            except OSError:
                pass

    def _remember_selection(self) -> None:
        """Only the current window may recover this selection. Never save a token or a command."""
        if not self._session:
            return
        marker = self.work / ".desktop-selection.json"
        try:
            if self.context is None:
                marker.unlink(missing_ok=True)
                return
            context = self.context
            if self.service is None:
                selection = {"file": context["run_id"], "display": context["opened_file"]}
            else:
                selection = {"url": context["repository"]["url"], "branch": context["branch"],
                             "commit": context["commit"], "committed_at": context.get("committed_at", "")}
            snapshot._write_json_atomic(marker, {"session": self._session, **selection})
        except (OSError, ValueError):
            # Recovery is optional on a read-only or full volume.
            pass

    def _restore_selection(self) -> None:
        """Rebind existing data only. Do not fetch a checkout, start a pass or grant approvals."""
        marker = self.work / ".desktop-selection.json"
        try:
            confinement.reject_link_chain(marker)
            saved = json.loads(marker.read_text(encoding="utf-8"))
            if not isinstance(saved, dict) or saved.get("session") != self._session:
                return
            if "file" in saved:
                run = saved["file"]
                if not re.fullmatch(r"file-[0-9a-f]{32}", run) or not isinstance(saved["display"], str):
                    return
                target = self.work / "opened" / (run[5:] + ".daodan")
                confinement.reject_link_chain(target)
                if not target.is_file():
                    return
                try:
                    context, head_rev, _ = self._file_context(target, run, saved["display"])
                except project_file.Protected:
                    self._awaiting = target, saved["display"], True
                    return
                self.recorded = {"state": "done", "rev": head_rev, "cause": None}
                self.context = context
            else:
                found = repository.parse(saved["url"])
                commit = saved["commit"]
                if not re.fullmatch(r"[0-9a-f]{40,64}", commit) or not isinstance(saved["branch"], str):
                    return
                checkout = self.work / "repositories" / found["owner"] / found["name"] / commit / repository.CHECKOUT
                confinement.reject_link_chain(checkout)
                if not checkout.is_dir():
                    return
                service = MapService(checkout.parent, task_environment=self._task_environment)
                run = f"app-{commit[:12]}"
                if not any(item.get("readable") and item["run_id"] == run for item in service.runs()["runs"]):
                    return
                self.context = {"repository": found, "branch": saved["branch"], "commit": commit,
                                "committed_at": saved.get("committed_at", ""), "path": str(checkout),
                                "run_id": run, "initiated_by": egress.person(),
                                "project": str(repository.project_path(checkout))}
                self.service = service
                project_path = Path(self.context["project"])
                if project_path.exists():
                    try:
                        with self._opened(project_path) as db:
                            if db.execute("SELECT 1 FROM project").fetchone() is not None:
                                self.recorded = {"state": "done", "rev": project_file.head(db), "cause": None}
                    except (ValueError, OSError, sqlite3.Error):
                        pass
                self.job = {"state": "ready", "step": None, "detail": ""}
                try:
                    status = service.status(run, delivery=False)
                except (confinement.ProjectBusy, OSError, ValueError):
                    status = None
                if isinstance(status, dict):
                    threading.Thread(target=self._warm, daemon=True).start()
                    if (status.get("engine") or {}).get("state") == "running":
                        threading.Thread(target=self._follow, daemon=True).start()
                return
            self.job = {"state": "ready", "step": None, "detail": ""}
        except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as error:
            # Missing or superseded data leaves the normal selection screen available.
            if not isinstance(error, FileNotFoundError):
                print(f"daodan: restore_selection skipped: {type(error).__name__}: {error}", file=sys.stderr)
            return

    # -- the repository -------------------------------------------------------------------------------------------

    def check(self, body: dict) -> dict:
        return repository.branches(body["url"], self.work)

    def select(self, body: dict) -> dict:
        """Start preparing `branch` of the repository at `url`; the state says how it goes. Its analysis runs the
        project's commands unless the person turned that off (`_off`), and activates `profile` when named."""
        found, branch, off = repository.parse(body["url"]), body["branch"], _off(body)
        if not isinstance(branch, str):
            raise ValueError("the branch is a name")
        asked_profile = body.get("profile")
        if asked_profile is not None:
            if not isinstance(asked_profile, str) or not asked_profile.strip():
                raise ValueError("profile must be a non-empty profile id")
        with self._lock:
            if "running" in (self.asked["state"], self.linked["state"], self.mapped["state"]) \
                    or self.job["state"] == "preparing" or self._finalizing:
                raise ValueError("work is in progress: wait for it, or stop the app")
        if asked_profile:
            self.configure({"select_profile": asked_profile.strip()})
        with self._lock:
            if "running" in (self.asked["state"], self.linked["state"], self.mapped["state"]) \
                    or self.job["state"] == "preparing" or self._finalizing:
                raise ValueError("work is in progress: wait for it, or stop the app")
            self.job = {"state": "preparing", "step": "checkout", "detail": f"{found['url']} at {branch}"}
            self.service = self.context = self._key = self._awaiting = None
            self._remember_selection()
            self.linked = {"state": "idle", "cause": None}
            self.mapped = {"state": "idle", "cause": None}
            self.recorded = {"state": "idle", "rev": None, "cause": None}
            self.mcp_ready = "not prepared"
        self._prune_opened()
        self._notify()
        threading.Thread(target=self._prepare, args=(found["url"], branch, off), daemon=True).start()
        return self.state({})

    def _prepare(self, url: str, branch: str, off: dict | None = None) -> None:
        try:
            checked = repository.checkout(url, branch, self.work)
            with self._lock:
                self.job = {"state": "preparing", "step": "snapshot", "detail": f"commit {checked['commit'][:12]}"}
            checkout = Path(checked["path"])
            service = MapService(checkout.parent, task_environment=self._task_environment)  # the analysis beside the checkout, never inside the project
            run_id = f"app-{checked['commit'][:12]}"
            if run_id not in [run["run_id"] for run in service.runs()["runs"]]:
                service.create_run(checkout.name, run_id, **(off or {}))
            else:
                service.index(run_id, **(off or {}))  # a run already there: a pass that failed starts again
            with self._lock:
                self.service, self.context = service, {**checked, "run_id": run_id,
                                                       "initiated_by": egress.person(),
                                                       "project": str(repository.project_path(checkout))}
                self.job = {"state": "ready", "step": None, "detail": ""}
                self._remember_selection()
        except Exception as error:  # noqa: BLE001 - the page reads why the preparation failed
            with self._lock:
                self.job = {"state": "failed", "step": self.job["step"], "detail": _cause(error)[:600]}
            return
        self._warm()
        self._follow()

    def retry(self, body: dict) -> dict:
        """Make the selected run's analysis again, whatever the end of the last one: what did not change is reused, and
        what the person chose to run runs again (each slot's preselection where they chose nothing), so the graph
        keeps what a run observes; nothing of the project runs where they turned that off (`_off`). Refused while it
        runs."""
        service, run_id = self._active()
        how = _off(body) or {"run_commands": "chosen"}
        asked_profile = body.get("profile")
        if asked_profile is not None:
            if not isinstance(asked_profile, str) or not asked_profile.strip():
                raise ValueError("profile must be a non-empty profile id")
        self._idle("start it again when it ends")
        if asked_profile:
            self.configure({"select_profile": asked_profile.strip()})
        self._start(service.index(run_id, **how, again=True)["engine"])
        return self.state({})

    def _idle(self, what: str) -> None:
        """Refuse while the analysis, or the engine's work on it, runs."""
        with self._lock:
            if self._following is self.context or "running" in (self.linked["state"], self.mapped["state"]):
                raise ValueError(f"the analysis is running: {what}")

    def _start(self, engine: dict, kept: str = "") -> None:
        """Follow again the end of the pass that has just started; one that did not says why."""
        if engine.get("action") != "started":
            raise ValueError(f"the analysis did not start ({engine.get('state')}: {engine.get('reason') or ''}){kept}")
        with self._lock:
            self.context["initiated_by"] = egress.person()
            self._followed = None  # this pass's end is followed again
        threading.Thread(target=self._follow, daemon=True).start()

    def _follow(self) -> None:
        """When the selected run's pass ends `fresh`, read the rules and the system map recorded before (`link`, `map`
        with `ask=False`: only the person asks the engine for them) and record the graph in the project file
        (`_record`): once for a selection, however often it is followed again, and once more after each pass `run` or
        `retry` starts. A pass that ends otherwise starts nothing; another selection or the app's end stops the wait.
        Links that cannot be read leave the map unread, with their cause; a failure of the chain is the map's cause."""
        with self._lock:
            service, context = self.service, self.context
            if context is None or context is self._following or context is self._followed:
                return
            self._following = context
        try:
            if self._pass_end(service, context) != "fresh":
                with self._lock:
                    if self._following is context:
                        self._following = None
                return
            for held in ("linked", "mapped"):
                self._settled(held)  # what the person asked meanwhile ends first: what it records is not asked again
            self.link({}, ask=False)
            linked = self._settled("linked")
            ended = None
            if linked["state"] in ("done", "idle"):
                self.map({}, ask=False)
                self._settled("mapped")
                if service is not None and (service.root / "runs" / context["run_id"] / "state.json").is_file():
                    from daodan.core import graph_consolidation
                    run_dir = service.root / "runs" / context["run_id"]
                    try:
                        built_engine = engines.configured(self.engine, self.environment)
                    except ValueError:
                        built_engine = None
                    if built_engine is not None:
                        with self._lock:
                            still_selected = self.context is context and not self._stop.is_set()
                            if still_selected:
                                self._finalizing = True
                        if still_selected:
                            try:
                                manifest_path = resolve_run_snapshot(
                                    run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
                                )
                                cards = graph_consolidation.consolidate_cards(manifest_path, engine=built_engine,
                                                                             cancelled=self._stop.is_set)
                                for gap in cards.get("gaps") or ():
                                    print(f"daodan: consolidate_cards: {gap['detail']}", file=sys.stderr)
                            except Exception as error:  # noqa: BLE001 - cards never block recording the project file
                                print(f"daodan: consolidate_cards skipped: {type(error).__name__}: {error}",
                                      file=sys.stderr)
                            finally:
                                with self._lock:
                                    self._finalizing = False
            else:
                ended = {"state": linked["state"], "cause": f"the links are not found: {linked['cause']}"}
        except Exception as error:  # noqa: BLE001 - the page reads why the chain stopped
            ended = {"state": "failed", "cause": _cause(error)}
        with self._lock:
            if ended and self.context is context and self.mapped["state"] != "running" and not self._stop.is_set():
                self.mapped = ended
            should_record = self.context is context and not self._stop.is_set()
            if should_record:
                self._finalizing = True
        try:
            if should_record:
                self._record(context)  # the graph the pass left, mapped or not: the person sees and edits it
        finally:
            with self._lock:
                self._finalizing = False
                if self._following is context:
                    self._following, self._followed = None, context
            self._notify()

    def _pass_end(self, service: MapService, context: dict) -> str | None:
        """How the selected run's pass ends, read every RECHECK seconds while it runs; None when another selection or
        the app's end comes first."""
        while self.context is context and not self._stop.is_set():
            try:
                engine = service.status(context["run_id"], delivery=False).get("engine") or {}
                if engine.get("state") != "running":
                    return "failed" if (engine.get("assembly") or {}).get("state") == "failed" else engine.get("state")
            except confinement.ProjectBusy:
                pass  # another helper holds the project now: the next turn reads again
            self._stop.wait(RECHECK)
        return None

    def _settled(self, held: str) -> dict:
        """The work kept in `held` once it does not run, read every TURN seconds; as it is when the app ends."""
        while getattr(self, held)["state"] == "running" and not self._stop.wait(TURN):
            pass
        return getattr(self, held)

    def _warm(self) -> None:
        """Try the MCP server now, so that the state says whether a command-line engine will find it."""
        launch = self.mcp()
        if launch is None:
            return
        try:
            done = subprocess.run([launch["command"], *launch["args"][:-2], "--help"], cwd=SCRIPT_DIR.parents[1],
                                  capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL, check=False)
            ready = "ready" if done.returncode == 0 else f"not ready: {done.stderr.strip()[-300:]}"
        except (OSError, subprocess.TimeoutExpired) as error:
            ready = f"not ready: {type(error).__name__}: {error}"
        with self._lock:
            self.mcp_ready = ready
        self._notify()

    def mcp(self) -> dict | None:
        """How a command-line engine, or a session of the person's, starts Daodan's MCP server on the checkout."""
        with self._lock:
            context = self.context
        return _mcp_launch(context)

    def _held(self) -> dict:
        """The part of the state this process holds, cheap to read: the run's states are read from its store."""
        with self._lock:
            job = dict(self.job)
            context = dict(self.context) if self.context is not None else None
            mcp_ready = self.mcp_ready
            awaiting = self._awaiting
            asked = {key: self.asked[key] for key in ("state", "question", "cause")}
            linked = dict(self.linked)
            mapped = dict(self.mapped)
            recorded = dict(self.recorded)
            offered = dict(self.offered)
            engine = self.engine
            harnesses = self._harnesses
            catalog_rev = self._catalog_rev
            commands_rev = self._commands_rev
            engine_cache = self._engine_cache
            commands_cache = self._commands_cache
        has_checkout = context is not None and bool(context.get("path"))
        mcp = _mcp_launch(context)
        project = str(Path(context["path"]).resolve()) if has_checkout else None
        approvals_stamp = _stat_stamp(egress.shared_cache_dir() / egress.APPROVALS_FILE)
        person = egress.person()
        if context and "opened_file" in context:
            db_path = Path(context["project"])
            cmd_key = (commands.listed, "file", str(db_path), commands_rev, _stat_stamp(db_path),
                       _stat_stamp(Path(f"{db_path}-wal")), approvals_stamp, person)
            if commands_cache is not None and commands_cache[0] == cmd_key:
                kept = commands_cache[1]
            else:
                with self._opened(db_path) as db:
                    kept = commands.listed(db)
                with self._lock:
                    self._commands_cache = (cmd_key, kept)
        elif project is not None:
            project_db = Path(context["project"]) if context and context.get("project") else None
            db_stamp = _stat_stamp(project_db)
            if db_stamp is None:
                kept = commands.listed(project)
            else:
                cmd_key = (commands.listed, "project", project, commands_rev, db_stamp,
                           _stat_stamp(Path(f"{project_db}-wal")), approvals_stamp, person)
                if commands_cache is not None and commands_cache[0] == cmd_key:
                    kept = commands_cache[1]
                else:
                    kept = commands.listed(project)
                    with self._lock:
                        self._commands_cache = (cmd_key, kept)
        else:
            kept = []
        data_dir = (self.environment or {}).get("MUKADE_DATA_DIR") or ""
        endpoints_path = Path(data_dir) / "endpoints.json" if data_dir and Path(data_dir).is_absolute() else None
        store_path = self.work / engines.STORE
        engine_key = (engines.catalog_profiles, engines.described, catalog_rev,
                      json.dumps(engine, sort_keys=True, default=str), id(harnesses),
                      _stat_stamp(store_path), _stat_stamp(Path(f"{store_path}-wal")),
                      _stat_stamp(endpoints_path), _env_stamp(self.environment))
        if engine_cache is not None and engine_cache[0] == engine_key:
            described_engine = engine_cache[1]
        else:
            profiles, active_profile = engines.catalog_profiles(
                self.work, engine, self.environment, harnesses=harnesses,
            )
            described_engine = engines.described(
                engine, self.environment, profiles=profiles, active_profile=active_profile,
            )
            with self._lock:
                self._engine_cache = (engine_key, described_engine)
        return {"job": job, "context": context, "locked_file": awaiting and awaiting[1],
                "locked_file_edited": bool(awaiting and awaiting[2]),
                "engine": described_engine, "mcp": mcp,
                "mcp_ready": mcp_ready, "asked": asked, "links": linked, "mapped": mapped, "project": recorded,
                "offer": offered,
                "egress": egress.groups([project]) if project is not None else [],
                "dialogue": ui_dialogue.summary(project) if project is not None else None,
                "vault": self._vault_state(),
                "commands": kept}

    def _project(self, context: dict | None = None) -> str:
        """The name `egress` knows the selected checkout by: its folder, the snapshot's root."""
        if context is None:
            with self._lock:
                context = self.context
        if context is None or not context.get("path"):
            raise ValueError("no repository is selected")
        return str(Path(context["path"]).resolve())

    def hosts(self, body: dict) -> dict:
        """The person's answer to a group of the host requests the state shows: `{"hosts": [...], "reply": "always"
        | "once" | "no" | "block"}` (`egress.reply`). Only this action answers: MCP and the command line only read."""
        egress.reply(self._project(), body.get("hosts"), body.get("reply"), analysis=body.get("analysis"))
        return self.state({})

    def dialogue(self, query: dict) -> dict:
        """The conversation of the selected checkout's UI exploration after message `after` (`ui_dialogue.messages`)."""
        return ui_dialogue.messages(self._project(), int(query.get("after", 0)))

    def dialogue_reply(self, body: dict) -> dict:
        """What the person says in that conversation: `{"ask": id, "value": text | null}` answers or declines a
        request (`ui_dialogue.reply`), `{"say": text}` writes to the exploration (`ui_dialogue.tell`). Only this
        action answers: MCP and the command line only read. While a secret is asked `say` is refused: the conversation
        keeps what is written there, and a value typed in the wrong field would stay in the clear."""
        if "ask" in body:
            ui_dialogue.reply(self._project(), body.get("ask"), body.get("value"))
            self._opened_with(body["ask"], body.get("value"))
        else:
            with egress.locked():
                if ui_dialogue.asks_secret(self._project()):
                    raise ValueError("Scrivi il valore nel campo che lo nasconde: qui resterebbe leggibile.")
                ui_dialogue.tell(self._project(), body.get("say"))
        return self.state({})

    def _opened_with(self, ask: str, value) -> None:
        """The password an analysis asked opens the vault of the app too, or makes it once written twice, so that it is
        asked once. The analysis finds the vault made with the same password."""
        new, self._new_password = self._new_password, None
        part = ui_dialogue.password_of(self._project(), ask) if value is not None else None
        if part == "new":
            self._new_password = value
        elif (part == "open" and vault.state() == "locked"
              or part == "again" and value == new and vault.state() == "none"):
            with contextlib.suppress(ValueError):  # a wrong one: the analysis says so and asks again
                vault.unlock(value)
                commands.into_vault()

    @staticmethod
    def _vault_state() -> dict:
        """Whether the vault is open, and where its file is, for a person who takes it to another computer. `plain`:
        whether values kept before the vault still wait for its password."""
        try:
            now = {"state": vault.state(), "cause": None}
        except (OSError, ValueError) as error:
            now = {"state": "unreadable", "cause": _cause(error)}
        return {**now, "path": str(vault.path()), "plain": commands.outside_vault()}

    def open_vault(self, body: dict) -> dict:
        """`{"password": text}` opens the vault for this run of the app, or makes it with that password where there is
        none. `{"restart": true}` sets aside one whose password is lost. The password is not kept."""
        if body.get("restart") is True:
            vault.restart()
            return self.state({})
        try:
            vault.unlock(body.get("password"))
        except vault.WrongPassword:
            raise ValueError("La password non apre la cassaforte.") from None
        commands.into_vault()
        self._answer_with(body["password"])
        self._notify()
        return self.state({})

    def _answer_with(self, password: str) -> None:
        """`_opened_with` the other way round: the password that opened the vault in its window answers the analysis
        that asks for it in the conversation, so that it is asked once."""
        try:
            project = self._project()
        except ValueError:
            return  # no repository is selected: no analysis asks
        for ask in ui_dialogue.summary(project)["waiting"]:
            if ui_dialogue.password_of(project, ask) == "open":
                with contextlib.suppress(ValueError):  # answered or expired meanwhile
                    ui_dialogue.reply(project, ask, password)

    def command(self, body: dict) -> dict:
        """The person's command of a folder of the selected checkout, kept as the user's (`confermato`, `commands`):
        `{"action": "set", "command": {kind, root, argv, port?, surface?}}`, or `{"action": "confirm" | "remove", kind,
        root, runner?}` for the one kept, `confirm` making the person's a `proposto` one, the assistant's or another
        author's. They are kept in the repository's project file (`commands.FILE`). The run's alternatives
        are planned again with it (`_replan`); it runs when chosen (`run`), in the container. A received document
        allows only confirmation in the opened copy. It has no run to plan or start."""
        with self._lock:
            context = self.context
        if context is None:
            raise ValueError("no repository is selected")
        if "run_id" in body and body["run_id"] != context["run_id"]:
            raise ValueError("La selezione è cambiata. Controlla il comando nel progetto aperto.")
        action = body.get("action")
        if "opened_file" in context:
            if action != "confirm":
                raise ValueError("Nel file aperto puoi solo confermare i comandi.")
            with self._opened(Path(context["project"]), write=True) as db:
                commands.confirm(db, body.get("kind"), body.get("root"), body.get("runner"))
            with self._lock:
                self._commands_rev += 1
            self._notify()
            return self.state({})
        project = self._project(context)
        if action == "set":
            commands.set(project, body.get("command"), "user")
        elif action in ("confirm", "remove"):
            getattr(commands, action)(project, body.get("kind"), body.get("root"), body.get("runner"))
        else:
            raise ValueError(f"action must be set, confirm or remove: {action!r}")
        with self._lock:
            self._commands_rev += 1
        self._notify()
        if self.service is not None:
            threading.Thread(target=self._replan, daemon=True).start()
        return self.state({})

    def _replan(self) -> None:
        """Plan the selected run's commands again (`MapService.offer`), off the request, so the list follows a command
        just set; how it goes is the state's `offer`."""
        with self._lock:
            self.offered = {"state": "running", "cause": None}
        try:
            service, run_id = self._active()
            planned = service.offer(run_id)["planned"]
            result = {"state": "done", "cause": None} if planned else {
                "state": "skipped", "cause": "an analysis that runs plans them itself; a JSON snapshot plans none"}
        except Exception as error:  # noqa: BLE001 - the page reads why the list did not follow
            result = {"state": "failed", "cause": _cause(error)}
        with self._lock:
            self.offered = result

    def run(self, body: dict) -> dict:
        """One decision for all observation. Overrides select alternatives and variable sources.
        The local approval still names concrete commands. Typed values go in the vault."""
        from daodan.core import dynamic
        service, run_id = self._active()
        project, enabled = self._project(), body.get("enabled")
        if not isinstance(enabled, bool) or "preselected" in body:
            raise ValueError("the body needs a boolean enabled")
        self._idle("run the commands when it ends")
        if enabled:
            overrides = body.get("choices", [])
            if not isinstance(overrides, list):
                raise ValueError("the choices are a list")
            reviewed = [commands._choice(project, one) for one in overrides]
            choices = dynamic.all_commands(service.offer(run_id, check=True)["offered"], reviewed)
            if "choices" in body and (len(choices) != len(reviewed) or any(one not in reviewed for one in choices)):
                raise ValueError("L’elenco dei comandi è cambiato. Controlla i comandi e riprova.")
        else:
            if "choices" in body or "env_values" in body:
                raise ValueError("a disabled run takes no commands or variables")
            choices = None
        if body.get("env_values") and vault.state() not in ("open", "memory"):  # before anything of the body is kept
            raise ValueError(NO_VAULT)
        if "memory_gb" in body:
            commands.set_memory_gb(project, body["memory_gb"])
        if body.get("env_values") is not None:
            commands.set_env_values(project, body["env_values"])
        commands.choose(project, choices)
        self._start(service.index(run_id, run_commands="chosen" if enabled else "none", again=True)["engine"])
        return self.state({})

    def machine_state(self, query: dict) -> dict:
        """Daodan's Linux machine as it is now (`machine.Machine.read`), read when its page asks: never with the state,
        which the stream reads all the time. `analysis`: whether it is the selected run's analysis that holds it."""
        return {**self.machine.read(), "analysis": self._analysing()}

    def machine_log(self, query: dict) -> dict:
        return self.machine.log(str(query.get("name") or ""))

    def machine_start(self, body: dict) -> dict:
        try:
            self.machine.start()
        except container.Gap as gap:
            raise ValueError(f"{gap.cause}: {gap.remedy}") from gap
        return self.machine_state({})

    def machine_stop(self, body: dict) -> dict:
        """Turn the machine off, and first the selected run's analysis with it: its run stays the selected one, so
        «Rianalizza» starts it again (`MapService.stop` would close the run). An analysis that does not end keeps nothing
        on: the machine goes off all the same, and then the person reads why."""
        left = None
        if self._analysing():
            ended = engine_pass.stop_pass(self._manifest(self.service, self.context), STOPPED)
            left = ended["reason"] if ended["state"] == "running" else None
            self._notify()
        try:
            self.machine.stop()
        except container.Gap as gap:
            raise ValueError(f"{gap.cause}: {gap.remedy}") from gap
        if left:
            raise ValueError(left)
        return self.machine_state({})

    @staticmethod
    def _manifest(service: MapService, context: dict) -> Path:
        run = service.root / "runs" / context["run_id"]
        return resolve_run_snapshot(run, json.loads((run / "state.json").read_text(encoding="utf-8")))

    def _analysing(self) -> bool:
        """Whether the analysis of the selected run is running."""
        with self._lock:
            service, context = self.service, self.context
        if service is None or context is None or not context.get("path"):
            return False
        try:
            last = engine_pass.pass_state(self._manifest(service, context))
        except (ValueError, OSError):
            return False
        return last is not None and last["state"] == "running"

    def foresee(self, body: dict) -> dict:
        """What each start lacks with the choices in view and not sent (`plan.foresee`): `choices` as `run` takes them,
        `typed` the names of the values written and not sent. Nothing is kept and nothing runs."""
        service, run_id = self._active()
        project, given, typed = self._project(), body.get("choices"), body.get("typed", [])
        if not isinstance(given, list) or not isinstance(typed, list) or not all(
                isinstance(one, dict) and isinstance(one.get("root"), str) and isinstance(one.get("names"), list)
                and all(isinstance(name, str) for name in one["names"]) for one in typed):
            raise ValueError("the body needs the choices, and the names of the typed values by folder")
        return {"starts": service.foresee(run_id, project, [commands._choice(project, one) for one in given], typed)}

    def start_file(self, data: bytes | None, query: dict) -> dict:
        """Keep the file the person chose for `path`, a file the manifests of a start of `root` mount (`commands.start_files`):
        in the vault alone. Without `data`, forget it."""
        service, run_id = self._active()
        self._idle("change the files when it ends")
        project, root, path = self._project(), query.get("root"), query.get("path")
        plan = service.status(run_id, delivery=False).get("plan") or {}
        if data is not None and not any(one["root"] == root and file["path"] == path for action in plan.get("actions") or ()
                                        for one in action.get("alternatives") or () for file in one.get("files") or ()):
            raise ValueError(f"no start of {root} has the file {path}")
        try:
            commands.set_start_file(project, root, path, data)
        except vault.Locked:
            raise ValueError(NO_VAULT) from None
        return self.state({})

    def state(self, query: dict) -> dict:
        with self._lock:
            service, context = self.service, self.context
        status = service.status(context["run_id"], delivery=False) if service is not None and context is not None else {}
        if status and context.get("path"):
            self._end_unread(service, context, status.get("state") or {})  # before `_held` reads the conversation
        engine = status.get("engine") or {}
        pass_state = {key: engine.get(key) for key in ("state", "reason", "memory")}
        if assembly := engine.get("assembly"):
            pass_state["assembly"] = assembly
            pass_state["reason"] = assembly.get("reason") or pass_state["reason"]
            if assembly["state"] == "failed":
                pass_state["state"] = "failed"
        return {**self._held(),
                "run": {"plan": status.get("plan"), "progress": status.get("progress"),
                         "pass": pass_state} if status else None}

    def _end_unread(self, service: MapService, context: dict, run_state: dict) -> None:
        """End the requests of the conversation that nobody will read the answer of: the ones that still wait once the
        pass of the selected run is known to be over. Its record says so: a final state, or a process that is gone
        (`engine_pass.pass_state`). No record is not that: a pass that starts has none for an instant, and a request
        ended by mistake silences the rest of its analysis. Every request that waits at that instant is ended: a pass
        that has just started has not asked yet, as it needs seconds before its first question."""
        project = self._project(context)
        if not ui_dialogue.summary(project)["waiting"]:
            return
        try:
            last = engine_pass.pass_state(resolve_run_snapshot(service.root / "runs" / context["run_id"], run_state))
        except (ValueError, OSError):
            return  # no snapshot to read the pass of: nothing is known
        if last is not None and last["state"] != "running":
            ui_dialogue.end(project)

    @staticmethod
    def _journals(root: Path, run: str) -> list:
        """What a frame of `run` is read from, as it is now: its state, its events, its pipeline's and the live pulse."""
        stamps = []
        for path in (root / snapshot.LIVE_PULSE, *(root / "runs" / run / name for name in (
                "state.json", EVENT_FILE, f"snapshot/{pipeline_events.JOURNAL}"))):
            try:
                status = path.stat()
                stamps.append((status.st_mtime_ns, status.st_size))
            except OSError:
                stamps.append(None)
        return stamps

    def stream(self, explorer):
        """`/api/stream` of the app, for a page that observes: the explorer's frames on the active run (`explorer`
        is `visual.live_stream`'s, read once a turn from the cursors so far), and an `app` frame with the app's state
        first and whenever it changes. Before a selection the state alone; after one, the new run from its start.
        The run's states are read again after its events, and every RECHECK seconds while its pass runs. An idle run is
        not read again until one of its journals changes (`_journals`): a read checks every file of the run. A failure
        ends the stream with a `failure` frame; a project another helper holds is busy, not failed: that turn gives
        nothing and the next reads again. The stream ends after `max_seconds` (15, at most 60), and the page opens it
        again from its cursors."""
        def frames(query: dict, should_stop):
            raw_max = float(query.get("max_seconds", 15))
            if not math.isfinite(raw_max) or raw_max < 0:
                raise ValueError("max_seconds must be a finite non-negative number")
            deadline = time.monotonic() + min(raw_max, 60.0)
            run, kind = query.get("run"), "snapshot"
            cursors = {key: int(query.get(key, 0)) for key in ("after", "pipeline_after", "pulse_after")}
            held = shown = seen = None
            checked, news = 0.0, False
            while not should_stop() and not self._stop.is_set():
                with self._wake:
                    version = self._version
                try:
                    with self._lock:
                        service, context = self.service, self.context
                    found, moved = None, cursors
                    if context is not None and service is not None:
                        if context["run_id"] != run:
                            run, kind, cursors = context["run_id"], "snapshot", dict.fromkeys(cursors, 0)
                        journals = self._journals(service.root, run)  # before the read: what comes meanwhile is the next turn's
                        if kind == "snapshot" or news or journals != seen:
                            [(_, found)] = explorer({"run": run, "once": "1", **cursors}, should_stop)
                            seen = journals
                            events, pulse = found["run_events"], found["pulse"]
                            moved = {"after": events["next_cursor"], "pipeline_after": events["pipeline"]["next_cursor"],
                                     "pulse_after": pulse["next_cursor"]}
                    news = bool(found) and moved != cursors
                    now = self._held()
                    running = service is not None and (not shown or not shown["run"] or shown["run"]["pass"]["state"] not in FINAL)
                    if now != held or news or (running and time.monotonic() - checked >= RECHECK):
                        state = self.state({})
                        held, checked = now, time.monotonic()
                        if state != shown:  # before the events it follows, so that the page knows their run
                            shown = state
                            yield "app", state
                    if news or (found and kind == "snapshot"):
                        yield kind, found
                        kind = "update"
                    cursors = moved  # the turn is over: what it read is given
                except confinement.ProjectBusy:
                    pass  # another helper holds the project now: the turn is skipped, the next one reads it again
                except (ValueError, KeyError, TypeError, OSError) as error:
                    yield "failure", {"error": str(error)}
                    return
                remaining = deadline - time.monotonic()
                if remaining <= 0 or should_stop() or self._stop.is_set():
                    return
                if found and found["run_events"]["pipeline"].get("has_more"):
                    continue  # a page of the journal a turn: the rest is there already
                with self._wake:
                    if self._version == version and not self._stop.is_set():
                        self._wake.wait(min(TURN, remaining))

        return frames

    # -- the views of the page -------------------------------------------------------------------------------------

    def _active(self) -> tuple[MapService, str]:
        with self._lock:
            service, context = self.service, self.context
        if service is None or context is None:
            raise ValueError("no repository is selected")
        return service, context["run_id"]

    def paths(self, query: dict) -> dict:
        """A page of entries or the directed evidence for the selected entry in this run."""
        service, run = self._active()
        if query.get("effects") == "1":
            return service.flows(run, effect_offset=int(query.get("offset", 0)), limit=int(query.get("limit", 20)))
        return service.flows(run, trace_id=query.get("id"), trace_offset=int(query.get("offset", 0)),
                             limit=int(query.get("limit", 20)))

    def security(self, query: dict) -> dict:
        service, run = self._active()
        return service.security(run)

    def premap(self, query: dict) -> dict:
        """The pre-map as the page draws it: the stack's units and libraries beside the snapshot's files."""
        service, run = self._active()
        return app_view.premap(service.stack(run), service.modules(run), *app_view.reading(service.root / "runs" / run))

    def entries(self, query: dict) -> dict:
        """The entry points of the run, as the step that finds them wrote them."""
        service, run = self._active()
        return app_view.entries(service.root / "runs" / run)

    def unlinked(self, query: dict) -> dict:
        """The calls the link rules of the run join to nothing, with why; the page asks once the links are found."""
        service, run = self._active()
        return app_view.unlinked(service.flows(run, limit=UNLINKED))

    def graph(self, query: dict) -> dict:
        """The run's graph at the system map's `levels` (a JSON list; `app_view.levels`: the app builds codice and
        fisico) with the groups of `open` (a JSON list of node ids) open in place, filtered by the optional `natures`
        (a JSON list) in the optional `mode` (`highlight`, the default, or `hide`) and optional `profile` in the same
        computation (`app_view.view`); the explorer (`/`) calls the same view through `/api/view`."""
        shown, groups, natures, mode, profile = view_cache.view_params(query)
        return self._kept(("graph", shown, groups, natures, mode, profile), lambda envelope, symbols_of: app_view.view(
            envelope, groups, shown, symbols_of, None if natures is None else list(natures), mode, profile=profile))

    def flow(self, query: dict) -> dict:
        """The run's flow `id` (a `flow:` ref of the envelope) step by step with the groups of `open` open in place,
        and optional `natures`, `mode` and `profile` (`app_view.flow`); without `id`, returns the summary list of flows
        (`app_view.flows_list`)."""
        ref = query.get("id")
        groups, natures, mode, profile = view_cache.flow_params(query)
        if ref is None or ref == "":
            return self._kept(("flows", profile), lambda envelope, _symbols_of: app_view.flows_list(envelope, profile=profile))
        if not isinstance(ref, str):
            raise ValueError("id is the ref of a flow")
        return self._kept(("flow", ref, groups, natures, mode, profile), lambda envelope, symbols_of: app_view.flow(
            envelope, ref, groups, symbols_of, profile=profile,
            natures=None if natures is None else list(natures), mode=mode))

    def symbols(self, query: dict) -> dict:
        """The inspector's data of the run's `file` (a node id), open or not: its symbols and their calls, with lines
        (`app_view.symbols`), read for that file only."""
        file = query.get("file")
        return self._kept(("symbols", file), lambda envelope, symbols_of: app_view.symbols(envelope, file, symbols_of))

    def source(self, query: dict) -> dict:
        """The text of the run's `file` (a repository-relative path), as the service reads it for an engine
        (`MapService.read`, the whole file): verified against the snapshot, never a path outside the perimeter.
        `{file, text, lines}`; a project file opened without its checkout has no source to read. The text is the file as it is on disk, so `lines` counts the empty line after a last newline."""
        with self._lock:
            service, context = self.service, self.context
        if context is None:
            raise ValueError("no repository is selected")
        if service is None:
            raise ValueError("the source is read from a checkout: an opened project file has none")
        file = query.get("file")
        packet = service.read(context["run_id"], [{"path": file, "full_file": True}])
        if "files" not in packet:
            raise ValueError(packet.get("reason") or "the snapshot cannot be read now")
        # `read_packet` numbers each line («12: text»): the page numbers them itself.
        numbered = "".join(block["source"] for block in packet["files"][0]["blocks"]).split("\n")[:-1]
        lines = [line.partition(": ")[2] for line in numbered]
        return {"file": file, "text": "\n".join(lines), "lines": len(lines)}

    def changes(self, query: dict) -> dict:
        """What changed between the commit `base` (the parent when none is asked) and the analysed one
        (`commit_changes.changes`); a project file opened without its checkout has no commits to compare."""
        with self._lock:
            service, context = self.service, self.context
        if context is None:
            raise ValueError("no repository is selected")
        if service is None:
            raise ValueError("the changes are read from a checkout: an opened project file has none")
        return commit_changes.changes(context["path"], self.work, query.get("base"))

    def _overlay(self, envelope: dict, state: dict) -> tuple:
        """Apply manual edits from the selected project file's head onto `envelope`, cached by `(project_uuid, head)`."""
        path = self._project_path(required=False)
        mark = None
        if path is not None and project_file.started(path):
            with self._opened(path) as db:
                mark = (db.execute("SELECT project_uuid FROM project").fetchone(), project_file.head(db))
                if state.get("mark") != mark:
                    state["applied"] = project_file.applied(envelope, db)
        if mark is None:
            state["applied"] = envelope
        state["mark"] = mark
        return mark, state["applied"]

    def _kept(self, key: tuple, compute):
        """What `compute(envelope, symbols_of)` answers for `key`, kept via `self._views` (`view_cache.ViewCache`):
        handles both live runs (with `.daodan` manual edits overlaid) and opened `.daodan` files without a run."""
        with self._lock:
            service, context = self.service, self.context
        if context is None:
            raise ValueError("no repository is selected")
        if service is None:
            return self._views.for_project_file(self._project_path(), self._opened, key, compute)
        run_dir = service.root / "runs" / context["run_id"]
        return self._views.for_run(run_dir, key, compute, overlay=self._overlay)

    def mark(self, query: dict) -> Path | None:
        """The mark of the registry entry `id` (`service_registry.Marks`); an id of no entry is refused."""
        if query["id"] not in self.marks.entries:
            raise ValueError("the registry has no entry with this id")
        return self.marks.file(query["id"])

    # -- the project file -----------------------------------------------------------------------------------------

    def _project_path(self, required: bool = True) -> Path | None:
        """The selected repository's project file (`repository.project_path`), which may not exist yet."""
        with self._lock:
            found = (self.context or {}).get("project")
        if found is None and required:
            raise ValueError("no repository is selected")
        return None if found is None else Path(found)

    def _record(self, context: dict) -> None:
        """Append the graph at the end of the selected pass, preserving choices made by hand."""
        try:
            service, run = self._active()
            run_dir = service.root / "runs" / run
            found = context.get("repository") or {}
            name = f"{found['owner']}/{found['name']}" if found.get("owner") else Path(context["path"]).name
            rev = project_recording.record(
                run_dir, self._views.envelope(run_dir), path=Path(context["project"]), name=name, via="app",
                initiated_by=context.get("initiated_by"), commit=context.get("commit"),
                committed_at=context.get("committed_at"), repository_uri=found.get("url"))
            with self._lock:
                self.recorded = {"state": "done", "rev": rev, "cause": None}
        except Exception as error:  # noqa: BLE001 - the page reads why the graph was not recorded
            with self._lock:
                self.recorded = {"state": "failed", "rev": None, "cause": _cause(error)}

    def _keep(self, context: dict, result: dict) -> dict:
        """Record the graph with what the person asked the engine for, before `result` says it ended: the page reads the
        graph again at a new revision. While a pass is followed, its end records it."""
        if result["state"] in ("done", "incomplete") and self.context is context and self._following is None:
            self._record(context)
        return result

    def _opened(self, path: Path, write: bool = False):
        """The project file at `path` (`project_file.open_project`), closed when the block ends."""
        return closing(project_file.open_project(path, write=write, key=self._key))

    @contextmanager
    def _reading(self, write: bool = False):
        path = self._project_path()
        if not path.exists():
            raise ValueError("the project has no file yet: it is written when the analysis ends")
        with self._opened(path, write) as db:
            if db.execute("SELECT 1 FROM project").fetchone() is None:
                raise ValueError("the project has no file yet: it is written when the analysis ends")
            yield db

    def project_history(self, query: dict) -> dict:
        """The project file's revisions with author, kind, summary and the fields changed (`project_file.history`)."""
        with self._reading() as db:
            return {"head": project_file.head(db), "revisions": project_file.history(db)}

    def project_logs(self, query: dict) -> dict:
        """The two append-only logs for the file history. Reading them grants no approval."""
        with self._reading() as db:
            return {"commands": project_file.command_log(db), "answers": project_file.answer_log(db)}

    @staticmethod
    def _field_path(field) -> str | None:
        """The field a history or a confirmation names: `name` or `description` of a node or a flow
        (`project_file.FIELDS`), or a field of a record's payload as its pointer (`/payload/purpose`), whole."""
        if not isinstance(field, str):
            return None
        if field in project_file.FIELDS:
            return project_file.FIELDS[field]
        from jsonpointer import JsonPointer, JsonPointerException
        try:
            parts = JsonPointer(field).parts
        except JsonPointerException:
            return None
        return field if len(parts) == 2 and parts[0] == "payload" and parts[1] else None

    @staticmethod
    def _pointer_of(field) -> str | None:
        """The field a history, a confirmation or a release names: `name` or `description` (`project_file.FIELDS`), or
        the pointer of any other field, which `project_file.fact` checks on the object (`/status`,
        `/attributes/module_kind`, `/payload/purpose`)."""
        return project_file.FIELDS.get(field, field) if isinstance(field, str) else None

    def project_records(self, query: dict) -> dict:
        """The records of the head of `kind` (`project_records.KINDS`, `card` if left out), each with who wrote and
        who confirmed the fields a choice holds on (`fields`, from `project_file.edit_details`, by pointer), and the
        fields of the kind a person changes by hand (`project_records.EDITABLE`), with the closed lists some are chosen
        from (`project_records.choices`): `{"head", "editable", "choices", "records": [{id, kind, key, payload,
        provenance, sources, fields}]}`. Cards also give `updated_at` when the analysis recorded it."""
        from daodan.core import project_records
        kind = query.get("kind", "card")
        if kind not in project_records.KINDS:
            raise ValueError(f"a kind of record is one of {', '.join(project_records.KINDS)}")
        with self._reading() as db:
            rev = project_file.head(db)
            details = project_file.edit_details(db, rev)
            return {"head": rev, "editable": list(project_records.EDITABLE[kind]), "choices": project_records.choices(kind),
                    "records": [{**item, "fields": details.get(item["id"], {}).get("field_provenance", {})}
                                             for item in project_records.kept(db, rev, kind)]}

    def project_field(self, query: dict) -> dict:
        """The history of one field of a node, a flow, an edge or a record active at the head, `ref` (its id in the
        graph, or its key) and `field` (`_pointer_of`): who produced, changed and confirmed its value, revision by
        revision (`project_file.field_history`)."""
        field = self._pointer_of(query.get("field"))
        if field is None or not isinstance(query.get("ref"), str):
            raise ValueError(f"a field's history is a ref and a field ({', '.join(project_file.FIELDS)}, or a pointer)")
        with self._reading() as db:
            return {"head": project_file.head(db),
                    "history": project_file.field_history(db, project_file.find(db, query["ref"]), field)}

    def project_object(self, query: dict) -> dict:
        """The history of a node, a flow, an edge or a record active at the head, `ref` (its id in the graph, or its
        key): every revision that changed it, an analysis's as well as a person's (`project_file.object_history`)."""
        if not isinstance(query.get("ref"), str):
            raise ValueError("an object's history is a ref")
        with self._reading() as db:
            object_id = project_file.find(db, query["ref"])
            return {"head": project_file.head(db), **project_file.object_fields(db, object_id),
                    "history": project_file.object_history(db, object_id)}

    def project_conflicts(self, query: dict) -> dict:
        """The conflicts of the head, open or settled, each with the key of its object (the graph's node id)."""
        with self._reading() as db:
            now = project_file.state(db)
            keys = {row["id"]: project_file.key_of(row) for row in now.values()}
            return {"head": project_file.head(db),
                    "conflicts": [{**item, "key": keys.get(item["object_id"])} for item in project_file.conflicts(db)],
                    # the open identity proposals: a node that may be one of before, to confirm with `/confirm`
                    "proposals": [{"match": row["id"], **row["fields"]["payload"]} for row in now.values()
                                  if row["kind"] == "record" and row["fields"]["kind"] == "identity_match"]}

    def project_edit(self, body: dict) -> dict:
        """A choice made by hand: `{"ref": <node or flow id of the graph, or a record's key>, "field": "name" |
        "description" | "/payload/<field>", "value": <a text, or a list of texts for a card's list>, "base_rev": <the
        head it was made on, the head if left out>, "summary": <optional reason on one line>}`, by the person using the app. A node or a flow takes a text in its
        name or description; a record a value its store would take (`project_records.checked`)."""
        field, value = self._field_path(body.get("field")), body.get("value")
        if field is None or not isinstance(body.get("ref"), str):
            raise ValueError(f"an edit is a ref, a field ({', '.join(project_file.FIELDS)}, /payload/<field>) and a value")
        summary = body.get("summary", "")
        if not isinstance(summary, str) or len(summary.strip().splitlines()) > 1:
            raise ValueError("the reason for an edit is a single line of text")
        with self._reading(write=True) as db:
            base = body.get("base_rev", project_file.head(db))
            if type(base) is not int:
                raise ValueError("base_rev is a revision number")
            object_id = project_file.find(db, body["ref"])
            row = project_file.state(db, base, [object_id]).get(object_id)
            allowed = ("record",) if field.startswith("/payload/") else ("node", "flow")
            if row is not None and row["kind"] not in allowed:
                raise ValueError("a node or a flow takes a name or a description, a record a field of its payload")
            if field.startswith("/payload/"):
                value = self._record_value(db, base, object_id, row, field, value)
            elif not isinstance(value, str):
                raise ValueError("a name or a description is a text")
            rev = project_file.edit(db, object_id=object_id, field_path=field, value=value,
                                    author=_author(), base_rev=base, summary=summary.strip())
        return {"rev": rev}

    def _record_value(self, db, base: int, object_id: str, row: dict | None, field: str, value):
        """The value written by hand in a field of a record, as its store would take it (`project_records.checked`):
        with the other records of its kind at `base`, and, for a flow card's text, the active run that checks it on the
        flow's steps (`MapService.check_flow_card`)."""
        from daodan.core import project_records
        fields = row and row["fields"]
        kind = fields.get("kind") if isinstance(fields, dict) else None
        # only a node's name, and a flow's, is compared with the others of its kind: the rest pays no read of the whole file
        siblings = [item["payload"] for item in project_records.kept(db, base, kind) if item["id"] != object_id] \
            if kind == "map_node" or (kind == "map_flow" and field == "/payload/name") else []
        with self._lock:
            service, context = self.service, self.context
        check = None
        if kind == "flow_card" and service is not None and context and context.get("run_id"):
            start, run = fields["payload"].get("start"), context["run_id"]
            check = lambda card: service.check_flow_card(run, start, card)  # noqa: E731
        return project_records.checked(fields, field, value, siblings=siblings, flow_card=check)

    def project_release(self, body: dict) -> dict:
        """Let a field follow the analysis again: `{"ref": <node or flow id of the graph, or a record's key>,
        "field": "name" | "description" | <a pointer, `project_file.fact`>, "base_rev": <the head it was made on, the
        head if left out>}`."""
        field = self._pointer_of(body.get("field"))
        if field is None or not isinstance(body.get("ref"), str):
            raise ValueError(f"a release is a ref and a field ({', '.join(project_file.FIELDS)}, or a pointer)")
        with self._reading(write=True) as db:
            base = body.get("base_rev", project_file.head(db))
            if not isinstance(base, int) or isinstance(base, bool):
                raise ValueError("base_rev is a revision number")
            rev = project_file.release(db, object_id=project_file.find(db, body["ref"]), field_path=field,
                                       author=_author(), base_rev=base)
        return {"rev": rev}

    def project_resolve(self, body: dict) -> dict:
        """Settle a conflict: `{"conflict_id": <id>, "keep": "manual" | "incoming" | "analysis"}`."""
        if type(body.get("conflict_id")) is not int or not isinstance(body.get("keep"), str):
            raise ValueError("a resolution is a conflict id and one of " + ", ".join(project_file.KEEP))
        with self._reading(write=True) as db:
            return {"rev": project_file.resolve(db, body["conflict_id"], body["keep"], author=_author())}

    def project_confirm(self, body: dict) -> dict:
        """Settle an identity proposal, `{"match": <its record's id>, "same": <a candidate's id, or null>}`, or say that
        a node is one of before, `{"new": <its ref>, "same": <the ref of the one before>}`: a file renamed with
        changes, whose edited original the analysis left with a conflict (`project_file.pair`). Or confirm the value
        a field has, `{"ref": <node, flow or edge id of the graph, or a record's key>, "field": "name" | "description" |
        <a pointer, `project_file.fact`>, "base_rev": <the head it was read on, the head if left out>}`: the value and who wrote it
        stay, the person is who confirmed it (`project_file.confirm_field`)."""
        if "field" in body:
            field = self._pointer_of(body.get("field"))
            if field is None or not isinstance(body.get("ref"), str):
                raise ValueError(f"a confirmation of a value is a ref and a field ({', '.join(project_file.FIELDS)}, or a pointer)")
            with self._reading(write=True) as db:
                base = body.get("base_rev", project_file.head(db))
                if type(base) is not int:
                    raise ValueError("base_rev is a revision number")
                return {"rev": project_file.confirm_field(db, object_id=project_file.find(db, body["ref"]),
                                                          field_path=field, author=_author(), base_rev=base)}
        if isinstance(body.get("new"), str) and isinstance(body.get("same"), str):
            with self._reading(write=True) as db:
                return {"rev": project_file.pair(db, project_file.find(db, body["new"]), project_file.find(db, body["same"]),
                                                 author=_author())}
        if not isinstance(body.get("match"), str) or not isinstance(body.get("same"), (str, type(None))):
            raise ValueError("a confirmation is a proposal's id and a candidate's id or null, or two refs")
        with self._reading(write=True) as db:
            return {"rev": project_file.confirm(db, body["match"], body.get("same"), author=_author())}

    def project_network(self, query: dict) -> dict:
        """The network's answers of the project file that are someone else's, from a file received
        (`egress.answers_of`): `{"answers": [{host, answer, author, answered_at}]}`. None applies until the person
        confirms it (`network_confirm`); a file not written yet has none."""
        path = self._project_path()
        if not path.exists():
            return {"answers": []}
        with self._opened(path) as db:
            return {"answers": egress.answers_of(db)[1]}

    def network_confirm(self, body: dict) -> dict:
        """The person confirms the answers of `{"hosts": [...]}` among those `project_network` lists: they become the
        person's and apply; the others are dropped, and their hosts ask again (`project_file.adopt`)."""
        hosts = body.get("hosts")
        if not isinstance(hosts, list) or not all(isinstance(host, str) for host in hosts):
            raise ValueError("hosts is the list of the hosts confirmed, empty for none")
        path = self._project_path()
        if not path.exists():
            raise ValueError("the project has no file yet: it is written when the analysis ends")
        with self._opened(path, write=True) as db:
            egress.adopt(db, hosts)
            return {"answers": egress.answers_of(db)[1]}

    def _busy_locked(self) -> bool:
        """Whether checkout, analysis pipeline, or engine work is currently active (caller holds `self._lock`)."""
        return (
            "running" in (self.asked["state"], self.linked["state"], self.mapped["state"])
            or self.job["state"] == "preparing"
            or self._following is not None
            or self._finalizing
        )

    @staticmethod
    def _file_context(path: Path, run: str, display: str, key: sealing.Key | None = None) -> tuple[dict, int, dict]:
        with closing(project_file.open_project(path, key=key)) as db:
            head_rev = project_file.head(db)
            project_name = db.execute("SELECT name FROM project").fetchone()[0]
            source = project_file.source_of(db)
        address = source.get("repository_uri") or ""
        try:
            found = repository.parse(address)
        except ValueError:
            found = {"owner": "", "name": project_name, "url": address}
        return {
            "repository": {key: found[key] for key in ("owner", "name", "url")},
            "branch": "", "commit": source.get("git_commit") or "",
            "committed_at": source.get("git_committed_at"),
            "run_id": run, "project": str(path), "opened_file": display, "name": project_name,
            "protected": key is not None,
        }, head_rev, found

    def _show_locked(self, context: dict, head_rev: int, key: sealing.Key | None = None) -> None:
        """Make an opened copy the selection (caller holds `self._lock`)."""
        self.service = self._awaiting = None
        self.context, self._key = context, key
        self._remember_selection()
        self.job = {"state": "ready", "step": None, "detail": ""}
        self.linked = {"state": "idle", "cause": None}
        self.mapped = {"state": "idle", "cause": None}
        self.recorded = {"state": "done", "rev": head_rev, "cause": None}
        self.mcp_ready = "not prepared"
        self._following = self._followed = None

    def _open_file(self, received: Path, display_name: str) -> dict:
        """Validate and open an independent copy of a project document, with its approvals pending. The copy of one that
        a password protects is as it came, and waits for the password (`project_unlock`)."""
        with self._lock:
            if self._busy_locked():
                raise ValueError("work is in progress: wait for it, or stop the app")
            previous = self.context
        opened_dir = self.work / "opened"
        confinement.reject_link_chain(opened_dir)
        opened_dir.mkdir(parents=True, exist_ok=True)
        safe_id = secrets.token_hex(16)
        target = opened_dir / f"{safe_id}.daodan"
        with tempfile.TemporaryDirectory(prefix=".import-", dir=opened_dir) as temporary:
            staged = Path(temporary) / "project.daodan"
            try:
                project_file.copy(received, staged)
            except project_file.Protected:
                shutil.copyfile(received, staged)
                with self._lock:
                    os.replace(staged, target)
                    self._awaiting = target, display_name, False
                self._prune_opened()
                self._notify()
                return {"project": None, "repository": None, "state": self.state({})}
            context, head_rev, found = self._file_context(staged, f"file-{safe_id}", display_name)
            context["project"] = str(target)
            with self._lock:
                if self._busy_locked() or self.context is not previous:
                    raise ValueError("the selection changed while opening the file; open it again")
                os.replace(staged, target)
                self._show_locked(context, head_rev)
        self._views.clear()
        self._prune_opened()
        self._notify()
        return {"project": str(target), "repository": found, "state": self.state({})}

    def project_unlock(self, body: dict) -> dict:
        """`{"password": text}` shows the copy that waits for its password, which is not kept, and `{"forget": true}`
        leaves it closed: asked twice, as a double click does, it is so already."""
        with self._lock:
            waiting = self._awaiting
        if body.get("forget") is True:
            with self._lock:
                self._awaiting = None
                self._remember_selection()
        elif waiting is None:
            raise ValueError("Nessun file aspetta la password.")
        else:
            target, display_name, _ = waiting
            try:
                key = project_file.unlock(target, body.get("password"))
            except sealing.WrongPassword:
                raise ValueError("La password non apre questo file.") from None
            context, head_rev, _ = self._file_context(target, f"file-{target.stem}", display_name, key)
            with self._lock:
                if self._busy_locked() or self._awaiting is not waiting:
                    raise ValueError("the selection changed while opening the file; open it again")
                self._show_locked(context, head_rev, key)
            self._views.clear()
        self._prune_opened()
        self._notify()
        return self.state({})

    def project_open(self, body: dict) -> dict:
        """Open a `.daodan` project file from a local path (`{"path": ...}`): recognised, copied into `self.work`,
        and shown directly in the app."""
        raw = body.get("path")
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("serve il percorso di un file .daodan")
        received = Path(raw).expanduser()
        confinement.reject_link_chain(received)
        return self._open_file(received, received.name)

    def project_upload(self, data: bytes, query: dict) -> dict:
        """Open a `.daodan` project file uploaded from the GUI (`application/octet-stream`), staged and validated."""
        raw_name = Path(query.get("name") or "project.daodan").name
        if not raw_name.lower().endswith(".daodan"):
            raise ValueError("serve un file .daodan")
        staging_dir = self.work / "uploads"
        staging_dir.mkdir(parents=True, exist_ok=True)
        staging = staging_dir / f".upload.{secrets.token_hex(8)}.daodan"
        try:
            staging.write_bytes(data)
            return self._open_file(staging, raw_name)
        finally:
            staging.unlink(missing_ok=True)

    def project_save(self, body: dict) -> dict:
        """A copy of the selected repository's project file where the person chooses (`{"path": ...}`), with
        `backup`. Confined to `.daodan` files, refusing links and refusing to overwrite non-Daodan files. With
        `"protect": true` only `password` opens the copy, or the password of the file shown where none is given; without
        `protect`, a copy is protected where the file shown is."""
        raw = body.get("path")
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("the copy needs a path")
        target = Path(raw).expanduser()
        if target.suffix.lower() != ".daodan":
            raise ValueError("the project copy path must end with .daodan")
        confinement.reject_link_chain(target)
        resolved = target.resolve()
        if any(resolved.is_relative_to(self.work / name) for name in ("repositories", "opened", "uploads")):
            raise ValueError("save the copy outside Daodan's managed project folders")
        if target.exists():
            if not target.is_file():
                raise ValueError("the target path is not a regular file")
            try:
                project_file.open_project(target).close()
            except project_file.Protected:
                pass  # a copy of Daodan's too
            except (OSError, ValueError) as error:
                raise ValueError(f"refusing to overwrite an existing non-Daodan file: {error}") from error
        source = self._project_path()
        with self._lock:
            key = self._key
        protect = body.get("protect", key is not None)
        if type(protect) is not bool:
            raise ValueError("protect is true or false")
        seal = sealing.key_of(body["password"]) if protect and body.get("password") else key if protect else None
        if protect and seal is None:
            raise ValueError("Scrivi la password che protegge la copia.")
        if not project_file.started(source, key):
            raise ValueError("the project has no file yet: it is written when the analysis ends")
        project_file.copy(source, target, key=key, sealed_with=seal)
        return {"path": str(target.resolve())}

    def _task_environment(self) -> dict[str, str]:
        """Environment overrides for detached passes so delegated tasks and UI detection use the App's chosen engine."""
        with self._lock:
            chosen = dict(self.engine)
        env: dict[str, str] = {}
        for name in ("DAODAN_TOOLS_DIR", "MUKADE_DATA_DIR", "MUKADE_INTENT_DIR", "DAODAN_VAGO", "DAODAN_MUKADE"):
            if self.environment.get(name):
                env[name] = str(self.environment[name])
        env |= vault.handed()
        has_key = bool(chosen.get("api_key")) and not chosen.get("endpoint")
        payload = engines.task_setting(chosen, api_key_env=APP_API_KEY_ENV if has_key else None)
        if payload is None:
            return env
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        if not self.environment.get("DAODAN_TASK"):
            env["DAODAN_TASK"] = raw
        if not self.environment.get("DAODAN_UI_ENGINE"):
            env["DAODAN_UI_ENGINE"] = raw
        if has_key:
            env[APP_API_KEY_ENV] = str(chosen["api_key"])
        return env

    # -- the engine -----------------------------------------------------------------------------------------------

    def _chosen(self, body: dict) -> dict:
        """The setting `body` asks for over the one in use: the engine and, for an endpoint, its address, model,
        protocol and key, or a Vago/Mukade harness's options. A key left out stays as it is ONLY when `base_url`
        keeps the same origin (preventing stored-key exfiltration to an attacker-supplied endpoint); an empty key
        leaves the key a start would find without it."""
        from daodan.core import network_guard
        fields = ("engine", "endpoint", "base_url", "model", "protocol", "effort", "harness_exe", "harness_root", "harness_target")
        base = {
            "engine": None, "endpoint": "", "base_url": "", "model": "", "protocol": "openai-chat",
            "effort": "", "harness_exe": "", "harness_root": "", "harness_target": "", "api_key": "",
        }
        current = {**base, **self.engine}
        if "engine" in body and body["engine"] != current["engine"]:
            for stale in ("endpoint", "model", "effort", "harness_exe", "harness_root", "harness_target"):
                if stale not in body:
                    current[stale] = ""
            if "protocol" not in body and body["engine"] != "remote":
                current["protocol"] = "openai-chat"
        chosen = {**current, **{key: body[key] for key in fields if key in body}}
        if body.get("endpoint") and "base_url" not in body:
            chosen["base_url"] = ""
        elif body.get("base_url") and "endpoint" not in body:
            chosen["endpoint"] = ""
        if "api_key" in body:
            if not isinstance(body["api_key"], str):
                raise ValueError("api_key must be a string")
            chosen["api_key"] = (body["api_key"] or self.environment.get("DAODAN_API_KEY")
                                 or engines.general_key(self.environment, chosen["base_url"]))
        elif "base_url" in body and isinstance(body["base_url"], str) and isinstance(current.get("base_url"), str):
            if network_guard.url_origin(body["base_url"]) != network_guard.url_origin(current["base_url"]):
                chosen["api_key"] = ""
        text_fields = ("endpoint", "base_url", "model", "protocol", "effort", "harness_exe", "harness_root", "harness_target", "api_key")
        accepted = (None, *engines.ENGINES)
        if any(not isinstance(chosen[key], str) or "\x00" in chosen[key] for key in text_fields) \
                or chosen["engine"] not in accepted:
            raise ValueError(f"the engine is one of {', '.join(engines.ENGINES)}, with text for its settings")
        engines._check_endpoint(chosen["endpoint"])
        if chosen["endpoint"]:
            if chosen["engine"] not in (None, "remote"):
                raise ValueError("endpoint is only valid for remote engines")
            if chosen["base_url"]:
                raise ValueError("endpoint profile cannot be combined with base_url")
            if body.get("api_key"):
                raise ValueError("endpoint profile reads its key from key_env in endpoints.json; do not pass api_key")
            chosen["api_key"] = ""
        if chosen["model"].startswith("-"):
            raise ValueError("model must not start with '-'")
        if chosen["effort"].startswith("-"):
            raise ValueError("effort must not start with '-'")
        if chosen["protocol"] and chosen["protocol"] not in engines.MUKADE_PROTOCOLS:
            raise ValueError(f"protocol must be one of {', '.join(engines.MUKADE_PROTOCOLS)}")
        if chosen["harness_exe"] and not Path(chosen["harness_exe"]).is_absolute():
            raise ValueError("harness_exe must be an absolute path")
        if chosen["harness_root"] and not Path(chosen["harness_root"]).is_absolute():
            raise ValueError("harness_root must be an absolute path")
        return chosen

    def configure(self, body: dict) -> dict:
        """Use the setting `body` asks for and keep it for the next start: supports named profiles (`profile_id`,
        `profile_label`, `select_profile`, `delete_profile`) alongside direct engine updates."""
        from daodan.core import network_guard
        if "select_profile" in body and body["select_profile"] is not None:
            wanted = body["select_profile"]
            if not isinstance(wanted, str) or not wanted.strip():
                raise ValueError("select_profile must be a non-empty profile id")
            wanted = wanted.strip()
            with self._lock:
                harnesses = self._harnesses
            if harnesses is None and wanted.startswith("vago-"):
                harnesses = self.engine_harnesses({})
            with self._saving:
                resolved = engines.resolve_profile(wanted, self.work, self.environment, harnesses=harnesses)
                if resolved is None:
                    raise ValueError(f"unknown AI profile: {wanted!r}")
                cause = engines.kept(
                    resolved,
                    self.work,
                    None,
                    profile_id=resolved["profile_id"],
                    profile_label=resolved.get("profile_label"),
                )
                resolved["unread"] = None
                if cause:
                    resolved["unkept"] = cause
                with self._lock:
                    self.engine = resolved
                    self._catalog_rev += 1
                    harnesses = self._harnesses
                self._notify()
                profiles, active_profile = engines.catalog_profiles(
                    self.work, resolved, self.environment, harnesses=harnesses,
                )
                return engines.described(resolved, self.environment, profiles=profiles, active_profile=active_profile)

        if "delete_profile" in body and body["delete_profile"] is not None:
            del_id = engines.check_profile_id(body["delete_profile"])
            with self._saving:
                _, _, _, saved_list, _ = engines.read_saved_profiles(self.work)
                remaining = [item for item in saved_list if item["id"] != del_id]
                if remaining:
                    nxt = remaining[0]
                    key, unkept = (engines.deposit_key(nxt["id"])
                                   if nxt["engine"] == "remote" and not nxt.get("endpoint") else (None, None))
                    chosen = {
                        **engines.setting(self.environment, {**nxt, **({"api_key": key} if key else {})}),
                        "profile_id": nxt["id"],
                        "profile_label": nxt["label"],
                        "unread": None,
                        "unkept": unkept,
                    }
                    cause = engines.kept(
                        chosen, self.work, None,
                        profile_id=nxt["id"], profile_label=nxt["label"], delete_profile=del_id,
                    )
                else:
                    chosen = {**engines.setting(self.environment, {"engine": None}),
                              "profile_id": None, "profile_label": "", "unread": None, "unkept": None}
                    cause = engines.kept(chosen, self.work, None, delete_profile=del_id)
                if cause:
                    chosen["unkept"] = cause
                with self._lock:
                    self.engine = chosen
                    self._catalog_rev += 1
                    harnesses = self._harnesses
                self._notify()
                profiles, active_profile = engines.catalog_profiles(
                    self.work, chosen, self.environment, harnesses=harnesses,
                )
                return engines.described(chosen, self.environment, profiles=profiles, active_profile=active_profile)

        with self._saving:
            raw_pid = body.get("profile_id")
            raw_label = body.get("profile_label")
            if raw_label is not None and (not isinstance(raw_label, str) or "\x00" in raw_label):
                raise ValueError("profile_label must be a string")
            is_new_profile = raw_pid in ("new", "__new__")
            current_pid = self.engine.get("profile_id") or engines.DEFAULT_PROFILE_ID
            target_pid: str | None
            if is_new_profile:
                _, _, _, saved_list, _ = engines.read_saved_profiles(self.work)
                existing_ids = {item["id"] for item in saved_list}
                base_for_new = {**self.engine, "engine": None, "api_key": "", "profile_id": None, "profile_label": ""}
                prev_engine = self.engine
                self.engine = base_for_new
                try:
                    chosen = self._chosen(body)
                finally:
                    self.engine = prev_engine
                seed = (raw_label or "").strip() or engines.default_profile_label(chosen)
                target_pid = engines.slugify_profile_id(seed, existing_ids)
                origin_changed = False
            elif raw_pid is not None:
                target_pid = engines.check_profile_id(raw_pid)
                switching_saved = target_pid != current_pid
                if switching_saved:
                    existing = engines.resolve_profile(target_pid, self.work, self.environment, harnesses=self._harnesses)
                    prev_engine = self.engine
                    if existing is not None:
                        self.engine = existing
                    try:
                        chosen = self._chosen(body)
                    finally:
                        self.engine = prev_engine
                    origin_changed = False
                else:
                    origin_changed = (
                        "api_key" not in body
                        and "base_url" in body
                        and isinstance(body["base_url"], str)
                        and isinstance(self.engine.get("base_url"), str)
                        and network_guard.url_origin(body["base_url"]) != network_guard.url_origin(self.engine["base_url"])
                    )
                    chosen = self._chosen(body)
            else:
                target_pid = current_pid
                origin_changed = (
                    "api_key" not in body
                    and "base_url" in body
                    and isinstance(body["base_url"], str)
                    and isinstance(self.engine.get("base_url"), str)
                    and network_guard.url_origin(body["base_url"]) != network_guard.url_origin(self.engine["base_url"])
                )
                chosen = self._chosen(body)

            label_text = (raw_label.strip() if isinstance(raw_label, str)
                          else (chosen.get("profile_label") or "") if target_pid == current_pid and not is_new_profile
                          else "")
            chosen["profile_id"] = target_pid if chosen.get("engine") else None
            chosen["profile_label"] = (label_text or engines.default_profile_label(chosen)) if chosen.get("engine") else ""
            key_arg = (body["api_key"] or "") if "api_key" in body else ("" if origin_changed else None)
            cause = engines.kept(
                chosen,
                self.work,
                key_arg,
                profile_id=target_pid,
                profile_label=chosen["profile_label"],
            )
            chosen["unread"] = None  # the folder holds this setting now
            if "api_key" in body or origin_changed:
                chosen["unkept"] = cause
            with self._lock:
                self.engine = chosen
                self._catalog_rev += 1
                harnesses = self._harnesses
            self._notify()
            profiles, active_profile = engines.catalog_profiles(
                self.work, chosen, self.environment, harnesses=harnesses,
            )
        return engines.described(chosen, self.environment, profiles=profiles, active_profile=active_profile)

    def probe(self, body: dict) -> dict:
        """Whether the engine of the setting `body` asks for answers; nothing of it is used or kept."""
        folder = self.work / "engine"
        folder.mkdir(exist_ok=True)
        return engines.probe(engines.configured(self._chosen(body), self.environment), folder)

    def engine_harnesses(self, query: dict) -> dict:
        """List local harness installations via Vago CLI (`vago list --json`), cached until `?refresh=1`."""
        refresh = query.get("refresh") in ("1", "true", "yes")
        with self._lock:
            cached = None if refresh else self._harnesses
        if cached is not None:
            return cached
        found = engines.discover_harnesses(self.environment)
        if found.get("error") is None:
            with self._lock:
                self._harnesses = found
                self._catalog_rev += 1
                first_unconfigured = self.engine.get("engine") is None and not (self.work / engines.STORE).is_file()
            self._notify()
            if first_unconfigured:
                profiles, _ = engines.catalog_profiles(self.work, self.engine, self.environment, harnesses=found)
                if len(profiles) == 1:
                    resolved = engines.resolve_profile(profiles[0]["id"], self.work, self.environment, harnesses=found)
                    if resolved is not None:
                        with self._lock:
                            if self.engine.get("engine") is None:
                                self.engine = resolved
        return found

    def engine_models(self, body: dict) -> dict:
        """List usable models for the chosen harness or remote API endpoint via Mukade CLI (`mukade models --json`)."""
        chosen = self._chosen(body)
        if not chosen["engine"]:
            raise ValueError("choose an engine before listing its models")
        return engines.list_models(
            chosen["engine"],
            endpoint=chosen["endpoint"],
            base_url="" if chosen["endpoint"] else chosen["base_url"],
            protocol=chosen["protocol"] or "openai-chat",
            api_key="" if chosen["endpoint"] else chosen["api_key"],
            exe=chosen["harness_exe"],
            root=chosen["harness_root"],
            offline=bool(body.get("offline")),
            environment=self.environment,
        )

    def _tools(self) -> list[dict]:
        """The service's operations on the active run, as the tools of an engine asked over an API: they read, and
        the flows tool records the project's link rules and its system map."""
        service, run = self.service, self.context["run_id"]
        text, names = {"type": "string"}, {"type": "array", "items": {"type": "string"}}

        def tool(name, description, properties, required, call):
            def checked(arguments):
                from daodan.core import secret_mask
                try:
                    result = call(arguments)
                except Exception as error:
                    result = {"error": str(error)}
                return secret_mask.tool_result(result)

            return {"name": name, "description": description, "call": checked,
                    "parameters": {"type": "object", "properties": properties, "required": required}}

        return [
            tool("codebase_map_modules", "The project's modules, or the candidates for a name.", {"query": text}, [],
                 lambda a: service.modules(run, query=a.get("query"), brief=not a.get("query"))),
            tool("codebase_map_stack", "Frameworks, libraries, services and tools of every module, or of one.",
                 {"module": text}, [], lambda a: service.stack(run, module=a.get("module"))),
            tool("codebase_map_search", "Rank symbols and files for a query; returns ids, paths and spans, no source.",
                 {"query": text}, ["query"], lambda a: service.search(run, a["query"], limit=12)),
            tool("codebase_map_graph", "Verified static links around the given paths.", {"paths": names}, ["paths"],
                 lambda a: service.graph(run, paths=a["paths"], hops=1, limit=60)),
            tool("codebase_map_read", "Read source by path: requests are objects with `path` and, where wanted, "
                                      "`symbols` or `ranges`.",
                 {"requests": {"type": "array", "items": {"type": "object"}}}, ["requests"],
                 lambda a: service.read(run, a["requests"])),
            tool("codebase_map_flows", "The project's link rules and its system map. `rules` records the rules, and the "
                                       "answer is what they link (routes, stores, gaps), the rules that match nothing "
                                       "(unmet_rules) or why a rule is refused; with "
                                       "nothing, what the recorded rules link or the rule format. `brief` gives the "
                                       "system brief and the map format; `map` records a proposal and reports it; "
                                       "`about` answers for an area, a flow or a node. shape_offset pages unknown "
                                       "forms and shape_answers classifies them. trace_offset lists cards; trace_id "
                                       "reads numbered steps. effect_offset pages writes without a proven entry. "
                                       "next_question gives one card to review. trace_decision "
                                       "records a proved path by its step numbers or an unresolved/excluded reason.",
                 {"rules": {"type": "array", "items": {"type": "object"}}, "brief": {"type": "boolean"},
                  "map": {"type": "object"}, "about": text, "entry_offset": {"type": "integer", "minimum": 0},
                  "shape_offset": {"type": "integer", "minimum": 0}, "shape_answers": {"type": "object"},
                  "trace_offset": {"type": "integer", "minimum": 0}, "trace_id": text,
                  "trace_decision": {"type": "object"}, "next_question": {"type": "boolean"},
                  "effect_offset": {"type": "integer", "minimum": 0},
                  "limit": {"type": "integer", "minimum": 1}}, [],
                 lambda a: service.flows(run, **{key: a[key] for key in
                                                  ("rules", "brief", "map", "about", "entry_offset", "limit", "shape_answers",
                                                   "shape_offset", "trace_id", "trace_offset", "trace_decision",
                                                   "next_question", "effect_offset") if key in a})),
        ]

    def _engage(self, held: str, busy: str, running: dict, start, beside: tuple = (), next_prompt=None,
                before_engine=None, cancel: threading.Event | None = None) -> None:
        """The engine's work kept in `held` (asked, linked, mapped), one at a time: it is `running` until it ends, and
        another asked meanwhile, or while a work `beside` names runs, is refused with `busy`. `start()` gives its end at
        once, or its task, what is said while the engine runs and what the engine's outcome ends as; the engine runs in
        a thread of its own. Without an engine the end is `no_engine` and nothing is written; a failure anywhere is an
        end with its cause."""
        with self._lock:
            if any(getattr(self, name)["state"] == "running" for name in (held, *beside)):
                raise ValueError(busy)
            setattr(self, held, running)
            if held == "asked":
                self._ask_cancel = cancel

        def failed(error: Exception) -> dict:
            return {**running, "state": "failed", "cause": _cause(error)}

        def set_held(value: dict) -> None:
            with self._lock:
                setattr(self, held, value)
                if held == "asked" and self._ask_cancel is cancel:
                    self._ask_cancel = None

        try:
            begun = start()
            if isinstance(begun, dict):  # ended before an engine was needed
                set_held(begun)
                return
            try:
                engine = engines.configured(self.engine, self.environment)
            except ValueError as error:  # no engine is chosen, or it lacks what it needs: the engine screen says
                set_held({**running, "state": "no_engine",
                          "cause": f"{error}; set the engine on its screen, then ask again"})
                return
            task, said, ended = begun
            task = {**task, "prompt": llm_orchestrator.mask_prompt(task["prompt"])}
            folder = self.work / "engine"
            folder.mkdir(exist_ok=True)
            task = {**task, "tools": self._tools(), "mcp": self.mcp(), "cwd": str(folder)}
        except Exception as error:  # noqa: BLE001 - the page reads why the work failed
            set_held(failed(error))
            return

        is_cancelled = (lambda: self._stop.is_set() or cancel.is_set()) if cancel is not None else self._stop.is_set

        def work():
            try:
                outcome = llm_orchestrator.run_task(
                    engine, task, said, is_cancelled,
                    next_prompt=next_prompt, before_engine=before_engine,
                )
            except Exception as error:  # noqa: BLE001 - the page reads why the engine failed
                outcome = {"state": "failed", "text": "", "session": None, "cause": f"{type(error).__name__}: {error}"}
            try:
                set_held(ended(outcome))
            except Exception as error:  # noqa: BLE001 - the page reads why the work failed
                set_held(failed(error))

        threading.Thread(target=work, daemon=True).start()

    def ask(self, body: dict) -> dict:
        """Give the engine a question about the active run; `answer` reads how it goes."""
        question = body["question"]
        if not isinstance(question, str) or not question.strip():
            raise ValueError("the question is text")
        engines.configured(self.engine, self.environment)  # without an engine the question is refused, before anything starts
        _, run = self._active()
        started = time.monotonic()
        cancel = threading.Event()
        asked = {"state": "running", "question": question, "text": "", "events": [], "cause": None, "elapsed_ms": None}

        def said(kind, **data):
            with self._lock:
                asked["events"].append({"kind": kind, **data})
                if kind == "text":
                    asked["text"] += data["text"]

        def ended(outcome):
            elapsed_ms = int((time.monotonic() - started) * 1000)
            with self._lock:
                return {**asked, "events": list(asked["events"]), "state": outcome["state"],
                        "cause": outcome["cause"], "text": outcome["text"] or asked["text"],
                        "elapsed_ms": elapsed_ms}

        self._engage("asked", "the engine is answering: wait for it", asked, lambda: (
            {"system": SYSTEM, "prompt": f"The run is `{run}`.\n\n{question}"}, said, ended), cancel=cancel)
        with self._lock:
            return {"state": self.asked["state"]}

    def stop_ask(self, body: dict) -> dict:
        """Cancel an in-flight question cleanly, if one is running."""
        with self._lock:
            cancel = self._ask_cancel
        if cancel is not None:
            cancel.set()
        return {"stopping": cancel is not None}

    def answer(self, query: dict) -> dict:
        after = int(query.get("after", 0))
        with self._lock:
            events = list(self.asked["events"][after:])
            total = len(self.asked["events"])
            summary = {key: self.asked[key] for key in ("state", "question", "text", "cause")}
            elapsed_ms = self.asked.get("elapsed_ms")
        if elapsed_ms is not None:
            summary["elapsed_ms"] = elapsed_ms
        return {**summary, "events": events, "next": total}

    def link(self, body: dict, *, ask: bool = True) -> dict:
        """Find the links between the active run's modules. Without recorded rules the engine is given the rule format
        the service answers and writes the rules through the flows tool; at its end the service says what they link.
        Rules recorded before are the service's already: no engine is asked again. Without `ask` they are only read."""
        service, run = self._active()
        context, refused = self.context, []
        unfinished = self.linked["cause"] if self.linked["state"] == "done" else None

        def start():
            needs = service.flows(run)
            if needs.get("status") != "needs_rules":
                recorded = self._counted(needs)  # the rules an unfinished session left keep its cause
                return {**recorded, "cause": recorded["cause"] or unfinished}
            if not ask:
                return {"state": "idle", "cause": None}
            if blocked := needs.get("blocked"):  # the engine would write rules that nothing can apply
                return {"state": "failed", "cause": blocked}
            technologies = needs.get("technologies") or needs.get("technologies_unavailable")
            if "technologies_remaining" in needs:
                technologies = {"units": needs["technologies"], "remaining": needs["technologies_remaining"],
                                "lookup": needs["technologies_lookup"]}
            task = {"prompt": LINKS.format(run=run, rounds=ROUNDS, format=needs["format"],
                                           technologies=json.dumps(technologies, ensure_ascii=False),
                                           shapes=json.dumps(needs.get("shapes", {}), ensure_ascii=False))}
            return task, _refusals(refused), lambda outcome: self._keep(context, ended(outcome))

        def ended(outcome):
            why = _why(outcome, refused, "rules")
            result = self._counted(service.flows(run), why)
            # rules recorded before the engine failed still link: the cause says the session did not finish
            return result if outcome["state"] == "done" or result["state"] != "done" else {
                **result, "cause": outcome["cause"] or why}

        self._engage("linked", WRITING, {"state": "running", "cause": None}, start, beside=("mapped",))
        return self.state({})

    def map(self, body: dict, *, ask: bool = True) -> dict:
        """Map the active run's system: the engine follows the sequence of the map format the service gives, writing
        the link rules first when the run has none; at its end the service says the recorded map's nodes and flows
        and what its coverage leaves out. Reuse fresh maps and revisit stale or incomplete records once per call.
        Without `ask` the recorded map is only read."""
        service, run = self._active()
        context, refused = self.context, []
        running = {"state": "running", "cause": None}

        from daodan.core.flow_questions import Review
        review = Review(service, run)
        budget = body.get("question_budget")
        if budget is not None and (type(budget) is not int or budget < 0):
            raise ValueError("question_budget must be a nonnegative number of model questions per run")

        def needs_structure(recorded):
            """The parts of the system are asked whatever the entries proved: a system whose writes the links miss
            has them all the same."""
            return recorded.get("needs_structure") or (
                recorded.get("status") == "no_map" and review.counts.get("count", 0) > 0)

        def start():
            recorded = service.system_map(run)
            if not ask and recorded.get("status") != "ok":
                return {"state": "idle", "cause": None}
            needs_review = recorded.get("needs_review")
            prompt = review.prompt()
            if review.counts.get("count") or "effect_coverage" in review.counts or review.counts.get("remaining_shapes"):
                with self._lock:
                    running["discovery"] = review.counts
            if not ask:
                return finish({"state": "done", "cause": None}, recorded)
            if prompt:
                return {"prompt": prompt}, _refusals(refused), kept
            if (not needs_review and not needs_structure(recorded)
                    and (review.counts.get("count") or recorded.get("status") == "ok")):
                return finish({"state": "done", "cause": None}, recorded)
            return {"prompt": structural_prompt(recorded)}, _refusals(refused), kept

        def kept(outcome):
            return self._keep(context, finish(outcome))

        def structural_prompt(recorded):
            needs_review = recorded.get("needs_review")
            prompt = MAP.format(run=run)
            if needs_review:
                with self._lock:
                    running["needs_review"] = needs_review
                prompt = (f"Review the stale or incomplete records in the recorded map of run `{run}`. "
                          "Read their current evidence through codebase_map_flows, then submit corrected records. "
                          "Keep unresolved steps and report what still needs project confirmation. "
                          f"Counts and record ids: {json.dumps(needs_review, ensure_ascii=False)}")
            if needs_structure(recorded):
                prompt += (" Complete the whole-system structure: record the product node and its parts. "
                           "Reuse the event paths and decisions already recorded for this snapshot.")
            return prompt

        def advance(outcome):
            if review.current is None:
                return None
            following = review.advance(outcome)
            if following:
                return following
            recorded = service.system_map(run)
            if needs_structure(recorded) or recorded.get("needs_review"):
                return structural_prompt(recorded)
            return None

        def finish(outcome, recorded=None):
            if recorded is None:
                recorded = service.system_map(run)
            review.recount()
            result = self._counted(recorded, _why(outcome, refused, "map"), DRAWN)
            if outcome["state"] != "done" and result["state"] == "done":
                result.update(state="incomplete", cause=outcome.get("cause") or "mapping interrupted")
            if review.counts.get("remaining_shapes"):
                result.update(state="incomplete", cause=outcome.get("cause") or "entry forms still pending",
                              discovery=review.counts)
            if review.counts.get("count") or "effect_coverage" in review.counts:
                counts = review.counts
                result["discovery"] = counts
                orphans = counts.get("effect_coverage", {}).get("without_entry", 0)
                if orphans:
                    result.update(state="incomplete", cause=outcome.get("cause") or
                                  f"{orphans} writes without an evidenced entry")
                left, reviewed = counts["remaining"], counts["reviewed"]
                if left or reviewed.get("unresolved"):
                    forms = "entry forms still pending; " if counts.get("remaining_shapes") else ""
                    result.update(state="incomplete", cause=outcome.get("cause") or (
                        f'{forms}{left} entries pending; {reviewed["unresolved"]} unresolved'
                        if left or forms or orphans or proved(recorded) else
                        f'every entry is answered and no flow is proved: {reviewed["unresolved"]} unresolved, '
                        f'{reviewed["excluded"]} excluded'))
            if pending := recorded.get("needs_review"):
                result.update(state="incomplete", needs_review=pending,
                              cause=outcome.get("cause") or STALE_MAP)
            if needs_structure(recorded):
                result.update(state="incomplete", needs_structure=True)
            return explained(result, recorded)

        def proved(recorded):
            """A flow proved from an entry, or recorded with the whole map."""
            return review.counts["reviewed"].get("accepted") or recorded.get("reachability", {}).get("verified")

        def explained(result, recorded):
            """What the map says beside its cause: the questions left open, and links that lead no entry to a store.
            The page words the cause of stale records itself and knows it by its whole text: nothing joins that one."""
            causes, counts = [result["cause"]], review.counts
            if unanswered := counts.get("unanswered"):
                many = unanswered["count"]
                causes.append(f"{many} question{'s' if many > 1 else ''} left without an answer that could be taken")
            if result.get("needs_structure"):
                causes.append("the product node still needs to be recorded")
            if counts.get("count") and counts.get("effect_coverage", {}).get("writes") == 0 and not proved(recorded):
                why = self.linked["cause"]
                causes.append("no entry can be followed to a store: the links prove no write to one"
                              + (f" (the link session did not finish: {why})" if why else ""))
            if result["state"] not in ("done", "incomplete") or result["cause"] == STALE_MAP:
                return result
            return {**result, "cause": "; ".join(filter(None, causes)) or None}

        def reserve():
            if review.current is not None:
                service.reserve_question(run, review.current, budget)
                with self._lock:
                    running["discovery"] = review.counts
            else:
                service.reserve_question(run, "system-map", budget)

        self._engage("mapped", WRITING, running, start, beside=("linked",), next_prompt=advance,
                     before_engine=reserve)
        return self.state({})

    @staticmethod
    def _counted(answer: dict, cause: str | None = None, kept: dict = LINKED) -> dict:
        """What the service says was recorded, its fields `kept` (the state's name: the answer's), or why it says
        nothing."""
        if answer.get("status") != "ok":
            return {"state": "failed", "cause": cause or answer.get("reason") or f"the service answered {answer}"[:600]}
        return {"state": "done", "cause": None, **{name: answer[field] for name, field in kept.items()}}

    # -- the transport --------------------------------------------------------------------------------------------

    def serve(self, port: int = 0, token: str | None = None):
        """The server over this app: the explorer's routes on the active service, and the app's own."""
        app = self

        class Active:  # the service of the checkout selected now, for routes built once
            def __getattr__(self, name):
                if app.service is None:
                    raise ValueError("no repository is selected")
                return getattr(app.service, name)

        active = Active()
        explorer_routes = visual.live_routes(active, cache=self._views)

        def _is_active_run(query: dict) -> bool:
            with self._lock:
                service, context = self.service, self.context
            if context is None:
                return False
            asked = query.get("run")
            return service is None or asked in (None, "", context["run_id"])

        def runs_route(query: dict) -> dict:
            with self._lock:
                service, context = self.service, self.context
            if service is None and context is not None:
                return {"runs": [{"run_id": context["run_id"], "readable": True}], "session": False}
            if service is not None and context is not None:
                # The service owns the parent folder. The selected checkout is its source child.
                return {**service.runs(), "target": Path(context["path"]).name}
            return explorer_routes["/api/runs"](query)

        def events_route(query: dict) -> dict:
            with self._lock:
                service, context = self.service, self.context
            if service is None and context is not None:
                return {"run_id": context["run_id"], "events": [], "next_cursor": 0, "has_more": False,
                        "pipeline": {"events": [], "next_cursor": 0}}
            return explorer_routes["/api/events"](query)

        def visual_route(query: dict) -> dict:
            with self._lock:
                service, context = self.service, self.context
            if service is None and context is not None:
                return self._kept(("envelope",), lambda envelope, _: envelope)
            return explorer_routes["/data/visual.json"](query)

        def view_route(query: dict) -> dict:
            return self.graph(query) if _is_active_run(query) else explorer_routes["/api/view"](query)

        def flow_route(query: dict) -> dict:
            return self.flow(query) if _is_active_run(query) else explorer_routes["/api/flow"](query)

        def symbols_route(query: dict) -> dict:
            return self.symbols(query) if _is_active_run(query) else explorer_routes["/api/symbols"](query)

        routes = {**explorer_routes, "/api/runs": runs_route, "/api/events": events_route,
                  "/api/view": view_route, "/api/flow": flow_route, "/api/symbols": symbols_route,
                  "/data/visual.json": visual_route, "/api/app/state": self.state, "/api/app/answer": self.answer,
                  "/api/app/security": self.security,
                  "/api/app/paths": self.paths, "/api/app/premap": self.premap, "/api/app/graph": self.graph, "/api/app/symbols": self.symbols,
                  "/api/app/source": self.source, "/api/app/changes": self.changes,
                  "/api/app/entries": self.entries, "/api/app/unlinked": self.unlinked,
                  "/api/app/flow": self.flow, "/api/app/project/history": self.project_history,
                  "/api/app/project/logs": self.project_logs,
                  "/api/app/project/conflicts": self.project_conflicts,
                  "/api/app/project/field": self.project_field,
                  "/api/app/project/object": self.project_object, "/api/app/project/records": self.project_records,
                  "/api/app/project/network": self.project_network,
                  "/api/app/engine/harnesses": self.engine_harnesses,
                  "/api/app/dialogue": self.dialogue,
                  "/api/app/machine": self.machine_state, "/api/app/machine/log": self.machine_log}
        actions = {**visual.live_actions(active), "/api/app/check": self.check, "/api/app/select": self.select,
                   "/api/app/retry": self.retry, "/api/app/egress": self.hosts, "/api/app/command": self.command,
                   "/api/app/dialogue": self.dialogue_reply, "/api/app/vault": self.open_vault,
                   "/api/app/run": self.run, "/api/app/foresee": self.foresee,
                   "/api/app/machine/start": self.machine_start, "/api/app/machine/stop": self.machine_stop,
                   "/api/app/start-file/remove": lambda body: self.start_file(None, body),
                   "/api/app/engine": self.configure, "/api/app/engine/models": self.engine_models,
                   "/api/app/probe": self.probe, "/api/app/ask": self.ask, "/api/app/ask/stop": self.stop_ask,
                   "/api/app/link": self.link, "/api/app/map": self.map, "/api/app/project/edit": self.project_edit,
                   "/api/app/project/release": self.project_release,
                   "/api/app/project/resolve": self.project_resolve, "/api/app/project/confirm": self.project_confirm,
                   "/api/app/project/open": self.project_open, "/api/app/project/save": self.project_save,
                   "/api/app/project/unlock": self.project_unlock,
                   "/api/app/project/network": self.network_confirm}
        uploads = {"/api/app/project/upload": self.project_upload, "/api/app/start-file": self.start_file}
        stream = {"/api/stream": self.stream(visual.live_stream(active)["/api/stream"])}
        return visual.make_server(None, VIEWER, port, routes=routes, actions=actions, token=token, stream=stream,
                                  mounts={"app": PAGE},
                                  files={**visual.mark_files(self.marks), "/api/app/mark": self.mark},
                                  uploads=uploads)

    def close(self) -> None:
        self._stop.set()
        self._notify()
        self.marks.close()
        self.machine.close()


def _held_input() -> int:
    """The standard input of a server in a window, kept for this process alone: the others it starts get an empty one.
    While a read of a pipe waits, Windows makes any other process that holds the same end wait too, when it starts."""
    held = os.dup(0)
    empty = os.open(os.devnull, os.O_RDONLY)
    os.dup2(empty, 0)
    os.close(empty)
    return held


def _when_ended(held: int, stop) -> None:
    """Call `stop` when the input `held` ends, or cannot be read."""
    try:
        while os.read(held, 4096):
            pass
    except OSError:
        pass
    stop()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--work", type=Path, default=repository.default_work(),
                        help="where checkouts and their analysis live; default: .daodan/app in the home folder")
    parser.add_argument("--port", type=int, default=0, help="the port on 127.0.0.1; default: a free one")
    parser.add_argument("--desktop", action="store_true",
                        help="for Daodan's window: end when the standard input ends, print the address and nothing "
                             "else, and take a free port when the one asked for cannot be had")
    args = parser.parse_args(argv)
    # The analyses this process starts are answered here (`egress.answerable`): their connections wait for the person
    os.environ[egress.ANSWERS] = "app"
    held = _held_input() if args.desktop else None
    session = os.environ.pop("DAODAN_DESKTOP_SESSION", None) if args.desktop else None
    app, token = App(args.work, desktop_session=session), secrets.token_urlsafe(24)
    try:
        server = app.serve(args.port, token)
    except OSError as error:
        if not args.desktop or not args.port:
            raise
        print(f"daodan: port {args.port} unavailable ({error}); using ephemeral port", file=sys.stderr)
        server = app.serve(0, token)
    print(f"http://127.0.0.1:{server.server_address[1]}/app/?token={token}", flush=True)
    if held is not None:
        os.dup2(2, 1)  # what this process or one it starts prints from now on goes where the errors go
        threading.Thread(target=_when_ended, args=(held, lambda: (app.close(), server.shutdown())), daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        app.close()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
