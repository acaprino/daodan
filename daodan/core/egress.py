"""Which hosts a container run may reach: canonical, approved by the user, blocked, or still to ask.

Without asking, a run reaches only the canonical hosts (`container.REGISTRIES`, from `package-managers.json`) and
the hosts the user approved for the project. A host in neither list asks; a host the user blocked for the project is
refused with no question. A project is named by the caller, one string for one project (`project_of`). The four
answers: "always" and "block" (this project, kept), "once" and "no" (this analysis: the `session`).

The project's lists (`load`) are in its project file, the `.daodan` the app keeps beside a checkout of its own
(`repository.project_path`), never in the analysed project: one row a host with its answer, its author and its instant
(`project_file.answers`), added to a log by the app's answer alone (`reply`). Only the rows the person approved on
this computer apply (`approved`, kept in the person's own folder, by the place of the file); those of a file received
from someone wait until that person confirms them in the app (`adopt`), and MCP and the command line apply none of
them. A folder that is no checkout of the app has no
project file: no lists, and "always" and "block" are refused for it.

The requests still to answer and the answers that last for an analysis are shared between processes, which differ:
the child that is refused, the app that answers, the analysis that reads the answer. They are two files in the
per-user shared folder (`embedding_worker.shared_cache_dir`; `PENDING_FILE`, `SESSION_FILE`), written whole with a
temporary file and `os.replace`, under an OS lock
(`locked`); a missing or corrupt file is an empty one. `begin` claims replies given between analyses for one fresh identifier and
`end` its answers when it ends (`analysis`), so "once" lasts for the analysis the answer is used by. `PENDING` is this
process's copy of the requests; the answers are read from their file each time, so one that an analysis ended
elsewhere has forgotten is never kept here.

Where a person can answer (`answerable`: the analyses the app starts), a run asks as a PC's firewall does: its proxy holds
each connection to a host that asks (`container.PROXY_SCRIPT`, `ASKED`), the request is pending at once, and the
connection waits for its answer up to `ANSWER_TIMEOUT` (`container.Asked`); a run that has not started waits for its
tool's hosts the same way (`preflight`). Elsewhere (MCP, the command line) nobody answers: the proxy refuses at once and
the request stays (`approval_required`).

One analysis may run with every public host allowed (`analysis` with `allow_all_hosts`, set only by the command
line's `--dangerously-allow-all-hosts`): each request is answered at once in the person's place, "once" for a public
host and "no" for the user's own network, and each such answer is kept with its author (`FLAG`, `answered`) beside the
analysis's answers and ends with them. Nothing is written to the project's lists or to the canonical hosts, and the
proxy still connects to public addresses only (`egress_proxy.connect_public`). The App, MCP and the environment
cannot turn it on.
"""
from __future__ import annotations

import argparse
from collections.abc import Callable
import concurrent.futures
import contextlib
import contextvars
import getpass
import ipaddress
import json
import os
import secrets
import socket
import sqlite3
import sys
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path

from daodan.core import egress_proxy  # noqa: E402
from daodan.core.embedding_worker import shared_cache_dir  # noqa: E402
from daodan.core.review_experience import REPLACE_TRIES, REPLACE_WAIT  # noqa: E402  how long a refused `replace` is tried again
from daodan.core.run_store import _try_lock  # noqa: E402  the OS byte-range lock the store takes for its registry

# Daodan's canonical package/toolchain whitelist (`package-managers.json`), passed explicitly into `egress_proxy`
# at initialization (`POLICY`); `egress_proxy` itself holds no default whitelist.
_HOSTS = json.loads((Path(__file__).resolve().parents[1] / "data/package-managers.json").read_text(encoding="utf-8"))
REGISTRIES: tuple[str, ...] = tuple(
    dict.fromkeys(host for part in ("managers", "toolchains") for hosts in _HOSTS[part].values() for host in hosts)
)
POLICY = egress_proxy.EgressPolicy(canonical=REGISTRIES)

PENDING_FILE, SESSION_FILE, LOCK = "egress-pending.json", "egress-session.json", "egress.lock"
LOCK_SECONDS = 5  # past it the file is read and written without the lock: a stuck holder must not stop an analysis
PENDING: dict[str, dict] = {}  # analysis -> its requests still to answer, by (host, port): the analysis's register
WHERE: dict[str, dict] = {}  # analysis -> {host: [files that declare it]}, from `declare`
MARK = egress_proxy.MARK_REFUSED
UNREACHED = egress_proxy.MARK_UNREACHED
FULL = egress_proxy.MARK_FULL
ASKED = egress_proxy.MARK_ASKED
GONE = egress_proxy.MARK_GONE
ANSWERS = "DAODAN_ANSWERS"  # "app" in the processes the app starts, where a person answers (`answerable`)
POLL = 0.5  # how often a run that waits for an answer reads the answers again, in seconds
ANSWER_TIMEOUT = 600  # seconds for a person to answer a preflight, or one host a run's proxy holds
LOOKUPS = 16  # the names one analysis looks up at most, counted in its row of `SESSION_FILE` ("looked")
LOOKUP_SECONDS = 5  # how long the names of one run's refusals are looked up, all together
REPLIES = ("always", "once", "no", "block")
EMPTY = {"always": [], "block": []}  # the lists of a project with none (`load`): "always" and "block" are kept
ASKER = contextvars.ContextVar("egress_asker", default="")  # the tool whose runs ask now (`asking`); "" none named
PROJECT = contextvars.ContextVar("egress_project", default="")  # the analysed project's name (`within`); "" none
FLAG = "flag"  # the author of the answers `--dangerously-allow-all-hosts` gives (`answered`)
SCOPE = contextvars.ContextVar("egress_scope", default=("", ""))  # (project, analysis id), also in analyzer stages
ALLOWS_ALL: set[str] = set()  # the analyses this process analyses with the flag (`allowing_all`); its threads share it
_ALLOWS_ALL_LOCK = threading.Lock()
_ALLOWS_ALL_COUNTS: Counter[str] = Counter()


def analysis_id(project: str) -> str:
    owner, identifier = SCOPE.get()
    return identifier if project == owner else ""


def _key(project: str) -> str:
    """Only transient state uses this key. A path cannot contain NUL."""
    identifier = analysis_id(project)
    return f"{project}\0{identifier}" if identifier else project


def flagged(project: str) -> bool:
    return _key(project) in ALLOWS_ALL


@contextlib.contextmanager
def scope(project: str, identifier: str):
    """Join the caller's temporary register without starting an analysis or changing its lifetime."""
    if not isinstance(identifier, str) or (identifier and (
            len(identifier) != 32 or any(c not in "0123456789abcdef" for c in identifier))):
        raise ValueError("invalid network analysis identifier")
    token = SCOPE.set((project, identifier))
    try:
        yield
    finally:
        SCOPE.reset(token)


def project_of(manifest: Path) -> str:
    """The name of a snapshot's project: its store's root, whatever folder below it the snapshot targets. The analysis,
    its stages and the app name one project by it."""
    from daodan.core.snapshot_store import open_snapshot
    with open_snapshot(Path(manifest)) as store:
        return str(Path(store["root"]).resolve())


def name(folder: Path | str) -> str:
    """The project whose runs ask now: the analysis's (`within`), else the `folder` a run copies."""
    return PROJECT.get() or str(Path(folder).resolve())


@contextlib.contextmanager
def within(project: str):
    """Within it the runs over any folder of the project ask, and are answered, under its name (`project_of`)."""
    token = PROJECT.set(project)
    try:
        yield
    finally:
        PROJECT.reset(token)


@contextlib.contextmanager
def allowing_all(project: str):
    """Within it this process answers the project's requests in the person's place (`collect`): "once" for a public
    host, "no" for the user's own network. `analysis` enters it for an analysis started with the flag, and a stage of
    that analysis in its own process enters it alone (`resolve_edges`): the answers are the analysis's, not the stage's."""
    key = _key(project)
    with _ALLOWS_ALL_LOCK:
        _ALLOWS_ALL_COUNTS[key] += 1
        ALLOWS_ALL.add(key)
    try:
        yield
    finally:
        with _ALLOWS_ALL_LOCK:
            _ALLOWS_ALL_COUNTS[key] -= 1
            if _ALLOWS_ALL_COUNTS[key] <= 0:
                _ALLOWS_ALL_COUNTS.pop(key, None)
                ALLOWS_ALL.discard(key)


@contextlib.contextmanager
def analysis(project: str, *, allow_all_hosts: bool = False):
    """One analysis of the project, all its steps: the requests of the one before are gone when it starts (`begin`),
    its "once" and "no" answers when it ends, however it ends (`end`); its runs ask under the project's name.
    `allow_all_hosts` is the command line's `--dangerously-allow-all-hosts`, the one way in (`allowing_all`): it says
    so on stderr, and the answers it gave (`answered`) end with the analysis as every other."""
    with within(project), scope(project, secrets.token_hex(16)):
        begin(project)
        try:
            if allow_all_hosts:
                print(f"warning: --dangerously-allow-all-hosts: the analysis of {project} reaches every public host its "
                      "code asks for, with no approval", file=sys.stderr, flush=True)
            with allowing_all(project) if allow_all_hosts else contextlib.nullcontext():
                yield
        finally:
            end(project)


@contextlib.contextmanager
def asking(tool: str):
    """Within it the requests a run makes are the `tool`'s: the app asks about them together, one group a tool."""
    token = ASKER.set(tool)
    try:
        yield
    finally:
        ASKER.reset(token)


def new_session() -> dict:
    """The answers that last for one analysis: hosts allowed ("once") and hosts refused ("no")."""
    return {"allow": [], "deny": []}


_HOLDING = threading.local()  # this thread's depth inside `locked`


@contextlib.contextmanager
def locked():
    """The shared files for this process alone (the OS releases the lock if its holder dies). A thread that holds
    it enters again at once: the OS lock is by descriptor and would wait for itself."""
    if getattr(_HOLDING, "depth", 0):
        _HOLDING.depth += 1
        try:
            yield
        finally:
            _HOLDING.depth -= 1
        return
    folder = shared_cache_dir()
    descriptor = None
    try:
        folder.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(folder / LOCK, os.O_CREAT | os.O_RDWR, 0o600)
        deadline = time.monotonic() + LOCK_SECONDS
        while not _try_lock(descriptor) and time.monotonic() < deadline:
            time.sleep(0.02)
    except OSError:
        pass
    _HOLDING.depth = 1
    try:
        yield
    finally:
        _HOLDING.depth = 0
        if descriptor is not None:
            os.close(descriptor)  # closing the descriptor releases its lock


def _read(name: str) -> dict:
    try:
        held = json.loads((shared_cache_dir() / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return held if isinstance(held, dict) else {}


def replace(whole: Path | str, target: Path | str) -> None:
    """`os.replace`, tried again where it is refused: Windows refuses it while another process has either file open, as
    the app has for an instant each time it reads a file that an analysis writes."""
    for left in range(REPLACE_TRIES - 1, -1, -1):
        try:
            return os.replace(whole, target)
        except PermissionError:
            if not left:
                raise
            time.sleep(REPLACE_WAIT)


def _replace(path: Path, value: dict) -> None:
    """`path` holds `value`, written whole: a temporary file of its own beside it, then `replace`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, partial = tempfile.mkstemp(prefix=f"{path.name}.", suffix=".partial", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(json.dumps(value, sort_keys=True, indent=1))
        replace(partial, path)
    except BaseException:
        Path(partial).unlink(missing_ok=True)
        raise


def _write(name: str, value: dict) -> None:
    try:
        _replace(shared_cache_dir() / name, value)
    except OSError:
        pass  # the requests' copy in this process still holds them; a question of the conversation expires or still waits


def _hosts(value) -> list[str]:
    return sorted({h for h in value if isinstance(h, str)}) if isinstance(value, list) else []


def _row(shared: dict, project: str) -> dict:
    row = shared.get(_key(project))
    return row if isinstance(row, dict) else {}


def _looked(project: str) -> int:
    """How many names the project's analysis has looked up (`resolve`), from its row of the shared file."""
    looked = _row(_read(SESSION_FILE), project).get("looked")
    return looked if isinstance(looked, int) and looked >= 0 else 0


def _held(project: str) -> dict | None:
    """The answers of the project's analysis in the shared file, if it has any (a row of lookups alone has none)."""
    row = _row(_read(SESSION_FILE), project)
    if not {"allow", "deny"} & set(row):
        return None
    return {"allow": _hosts(row.get("allow")), "deny": _hosts(row.get("deny"))}


def session(project: str) -> dict:
    """The answers of the project's analysis, as the shared file holds them now: none when it has no entry for the
    project (an analysis that ended, in any process, forgot them). A new value each time: `respond` changes them."""
    return _held(project) or new_session()


def respond(host: str, project: str, reply: str, *, by: str = "", request: dict | None = None) -> None:
    """The user's `reply` about `host`, kept: "always" and "block" in the project file (`keep`), "once" and "no" in
    the analysis's answers, shared; the request is no longer pending. Called by whoever answers, in any process. An
    answer given in the person's place names its author (`by`: `FLAG`) and its `request`, kept beside the analysis's
    answers (`answered`); the person's later answer about the host takes its place."""
    identity = _key(project)
    with locked():
        _, answers = answer(EMPTY, session(project), host, project, reply)
        if reply in ("always", "block"):
            keep(project, host, reply)
        shared = _read(SESSION_FILE)
        row = {**_row(shared, project), **answers}
        said = [one for one in _answered(row) if one["host"] != host.lower()]
        if by:
            said.append({"host": host.lower(), "port": (request or {}).get("port", ""),
                         "tool": (request or {}).get("tool", ""), "answer": reply, "by": by})
        if said or "answered" in row:
            row["answered"] = said
        shared[identity] = row
        _write(SESSION_FILE, shared)
        rows = _read(PENDING_FILE)
        rows[identity] = [row for row in rows.get(identity, []) if row.get("host") != host.lower()]
        _write(PENDING_FILE, rows)
    pending_map = PENDING.get(identity)
    if pending_map:
        for key in [k for k in pending_map if k[0] == host.lower()]:
            pending_map.pop(key, None)


def _answered(row: dict) -> list[dict]:
    said = row.get("answered")
    return [one for one in said if isinstance(one, dict) and isinstance(one.get("host"), str)] \
        if isinstance(said, list) else []


def answered(project: str) -> list[dict]:
    """The answers of the project's analysis that were given in the person's place, in the order given, each
    `{"host", "port", "tool", "answer": "once" | "no", "by": FLAG}`: what `--dangerously-allow-all-hosts` opened and
    what it refused. They end with the analysis (`end`)."""
    return _answered(_row(_read(SESSION_FILE), project))


def begin(project: str) -> None:
    """Claim between-run answers once. Concurrent analyses own distinct registers."""
    identity = _key(project)
    with locked():
        if identity != project:
            shared = _read(SESSION_FILE)
            inherited = shared.pop(project, None)
            if inherited:
                shared[identity] = inherited
                _write(SESSION_FILE, shared)
        rows = _read(PENDING_FILE)
        rows.pop(project, None)
        _write(PENDING_FILE, rows)
        PENDING.pop(project, None)


def end(project: str) -> None:
    """Drop this analysis's temporary permissions. Keep unanswered requests visible for the next run."""
    identity = _key(project)
    with locked():
        shared = _read(SESSION_FILE)
        shared.pop(identity, None)
        _write(SESSION_FILE, shared)
        if identity != project:
            rows = _read(PENDING_FILE)
            if identity in rows:
                remaining = rows.pop(identity)
                if remaining:
                    previous = rows.get(project, [])
                    rows[project] = [*(previous if isinstance(previous, list) else []), *remaining]
                _write(PENDING_FILE, rows)
            PENDING.pop(identity, None)
            WHERE.pop(identity, None)


IDENTITY_FILE = "local-identity"  # machine-local secret outside every `.daodan` file


_FALLBACK_TOKEN: str | None = None


def _local_token() -> str:
    """Persistent 128-bit machine-local token stored under `shared_cache_dir()` (0600), never exported into `.daodan`."""
    global _FALLBACK_TOKEN
    try:
        folder = shared_cache_dir()
    except OSError:
        if _FALLBACK_TOKEN is None:
            _FALLBACK_TOKEN = secrets.token_hex(16)
        return _FALLBACK_TOKEN
    path = folder / IDENTITY_FILE
    try:
        existing = path.read_text(encoding="ascii").strip()
        if len(existing) >= 16:
            return existing
    except OSError:
        pass
    token = _FALLBACK_TOKEN or secrets.token_hex(16)
    try:
        folder.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            os.write(descriptor, (token + "\n").encode("ascii"))
        finally:
            os.close(descriptor)
        return token
    except FileExistsError:
        try:
            existing = path.read_text(encoding="ascii").strip()
            if len(existing) >= 16:
                return existing
        except OSError:
            pass
    except OSError:
        pass
    _FALLBACK_TOKEN = token
    return token


def person() -> str:
    """Local authorship label, including a machine-specific suffix to distinguish equal usernames.

    The label can travel in a project document, where it says who did something. It authorizes nothing: what the
    person approved is kept on this computer (`approved`).
    """
    try:
        user = getpass.getuser()
    except (OSError, KeyError):
        return ""
    if not user:
        return ""
    return f"{user}#{_local_token()[:16]}"


def project_file_of(project: str | None) -> Path | None:
    """The project file of the project, where its lists are: the `.daodan` of the app's checkout (`repository`), which
    may not exist yet; None for any other folder. Validates the `repositories/<owner>/<name>/<commit>/source` layout
    and rejects symlinks/junctions so an untrusted local repo cannot supply a forged `project.daodan`."""
    from daodan.core import confinement
    from daodan.core import repository
    if not project:
        return None
    checkout = Path(project)
    if ".." in checkout.parts or checkout.name != repository.CHECKOUT:
        return None
    parents = checkout.parents
    if len(parents) < 4 or parents[3].name != "repositories":
        return None
    target = repository.project_path(checkout)
    try:
        confinement.reject_link_chain(checkout)
        confinement.reject_link_chain(target)
    except confinement.ConfinementError:
        return None
    return target


APPROVALS_FILE = "local-approvals.json"  # what the person approved on this computer, outside every `.daodan` file
AREAS = ("network", "commands", "choice")  # the logs of a project file whose rows wait for an approval


def approved(path: Path | str, area: str) -> frozenset[str]:
    """The rows of the log `area` of the project file at `path` that the person approved on this computer, by
    fingerprint (`project_file.fingerprint`). A project file carries who gave an answer, stated a command or chose
    what runs, never the permission to apply it: a label in a file can be written by anyone, so a row applies only
    when it is named here, in the person's own folder (beside `_local_token`), under the place of the file. A file
    received, copied or moved is at another place and starts with nothing approved."""
    held = _read(APPROVALS_FILE).get(str(Path(path).resolve()))
    found = held.get(area) if isinstance(held, dict) else None
    return frozenset(item for item in found if isinstance(item, str)) if isinstance(found, list) else frozenset()


def approve(path: Path | str, area: str, holding: list[str], add: list[str] = ()) -> None:
    """The person's approvals of the log `area` of the file at `path` become those among `holding` (the fingerprints
    of the rows that hold now) that were approved, and `add`: read and written under the lock, whole. The places
    whose file is no longer there are dropped. An OSError says the approval was not kept: the row then waits."""
    if area not in AREAS:
        raise ValueError(f"unknown area: {area!r}")
    key = str(Path(path).resolve())
    with locked():
        held = {place: areas for place, areas in _read(APPROVALS_FILE).items()
                if isinstance(areas, dict) and (place == key or Path(place).is_file())}
        before = held.get(key, {}).get(area)
        kept = (set(before) if isinstance(before, list) else set()) & set(holding)
        held[key] = {**held.get(key, {}), area: sorted(kept | set(add))}
        _replace(shared_cache_dir() / APPROVALS_FILE, held)


def answers_of(db: sqlite3.Connection) -> tuple[list[dict], list[dict]]:
    """The network's answers that hold in the open project file, `{host, answer, author, answered_at}` each: those the
    person approved on this computer, which apply, and the others, which wait for the person (`adopt`)."""
    from daodan.core import project_file
    rows, mine = project_file.answers(db), approved(project_file.path_of(db), "network")
    return ([row for row in rows if project_file.fingerprint("network", row) in mine],
            [row for row in rows if project_file.fingerprint("network", row) not in mine])


def _approve_answers(db: sqlite3.Connection, added: list[dict]) -> None:
    from daodan.core import project_file
    approve(project_file.path_of(db), "network",
            [project_file.fingerprint("network", row) for row in project_file.answers(db)],
            [project_file.fingerprint("network", row) for row in added])


def adopt(db: sqlite3.Connection, hosts: list[str]) -> None:
    """The person confirms the waiting answers about `hosts`: each is given again as the person's and approved here;
    the other waiting ones are forgotten and their hosts ask again (`project_file.adopt`). The earlier rows stay in
    the log with their authors."""
    from daodan.core import project_file
    _, waiting = answers_of(db)
    _approve_answers(db, project_file.adopt(db, hosts, _signer(), [row["host"] for row in waiting]))


def _signer() -> str:
    """The person's label, to sign a row: a person the system does not name signs nothing."""
    label = person()
    if not label:
        raise ValueError("the system gives no user name: an answer that lasts needs its author")
    return label


def load(project: str | None) -> dict:
    """The project's lists, `{"always": [<host>], "block": [<host>]}`: the answers of its project file that hold and
    that the person approved on this computer (`answers_of`). A project with no file, or one that cannot be read, has
    none: a run asks again."""
    from daodan.core import project_file
    path = project_file_of(project)
    if path is None or not path.exists():
        return {key: [] for key in EMPTY}
    try:
        with contextlib.closing(project_file.open_project(path)) as db:
            own, _ = answers_of(db)
    except (sqlite3.Error, ValueError, OSError):  # `ProjectError` is a ValueError
        return {key: [] for key in EMPTY}
    return {key: [row["host"] for row in own if row["answer"] == key] for key in EMPTY}


def keep(project: str, host: str, reply: str) -> None:
    """The person's `reply` ("always" or "block") about `host`: added to the project file's log
    (`project_file.keep_answer`) and approved on this computer; a file with the schema alone where there is none yet,
    which the first analysis fills (`project_file.ensure`). The row is written first: if the approval is not kept,
    the answer waits and nothing applies by mistake."""
    from daodan.core import project_file
    path = project_file_of(project)
    if path is None:
        raise ValueError(f"{project} is no checkout of the app, so it has no project file to keep the answer in: "
                         "answer for this analysis")
    project_file.ensure(path)
    with contextlib.closing(project_file.open_project(path, write=True)) as db:
        _approve_answers(db, [project_file.keep_answer(db, host, reply, _signer())])


def decide(host: str, project: str, state: dict, session: dict | None = None, *,
           policy: egress_proxy.EgressPolicy | None = None) -> str:
    """"deny" for a host the project blocked or one refused in this analysis, "allow" for a canonical, an approved or
    a once-allowed host, "ask" for any other. `state` is the project's lists (`load(project)`)."""
    active_session = session or new_session()
    active_policy = policy or (
        POLICY if REGISTRIES == POLICY.canonical else egress_proxy.EgressPolicy(canonical=REGISTRIES)
    )
    return active_policy.decide(
        host,
        always=state["always"],
        block=state["block"],
        allow=active_session["allow"],
        deny=active_session["deny"],
    )


def answer(state: dict, session: dict, host: str, project: str, reply: str) -> tuple[dict, dict]:
    """The project's lists and the analysis's answers after the user's `reply` about `host`, as new values; the
    arguments are not changed. A host is in one list at most: the latest answer stands."""
    if reply not in REPLIES:
        raise ValueError(f"reply must be one of {REPLIES}: {reply!r}")
    host = host.lower()
    always, block, allow, deny = (list(state["always"]), list(state["block"]), list(session["allow"]),
                                  list(session["deny"]))
    if reply in ("always", "once"):  # the latest answer of the analysis stands
        deny = [name for name in deny if name != host]
    if reply == "always":
        always, block = sorted({*always, host}), [name for name in block if name != host]
    elif reply == "once":
        allow = sorted({*allow, host})
    elif reply == "no":
        allow, deny = [name for name in allow if name != host], sorted({*deny, host})
    else:  # blocked: out of every list that would open it
        block, always = sorted({*block, host}), [name for name in always if name != host]
        allow = [name for name in allow if name != host]
    return {"always": always, "block": block}, {"allow": allow, "deny": deny}


def answerable(project: str | None = None) -> bool:
    """Whether the requests of `project` (default: the analysis's, `within`) are answered while a run waits: the
    app's analyses, where a person answers (`ANSWERS`, set by the app for the processes it starts), and an analysis
    started with the flag, answered at once (`allowing_all`). There a held connection waits for the answer; MCP and
    the command line without the flag have nobody, and refuse at once."""
    return os.environ.get(ANSWERS) == "app" or flagged(project or PROJECT.get())


def wait(project: str, hosts, stop=None, *, deadline: float | None = None) -> bool:
    """Return whether every host received a decision. Expiry grants nothing and leaves the requests pending."""
    stop = stop or threading.Event()
    if deadline is None:
        deadline = time.monotonic() + ANSWER_TIMEOUT
    while any(decide(host, project, load(project), session(project)) == "ask" for host in hosts):
        remaining = deadline - time.monotonic()
        if remaining <= 0 or stop.wait(min(remaining, POLL)):
            return False
    return True


def refused(log: str, mark: str = MARK) -> list[dict]:
    """The `{host, port}` of each refusal in a proxy's log, in order and once each; with `mark`, of each line it marks
    (`ASKED`, `GONE`)."""
    return egress_proxy.parse_events(log, mark)


def contacts(log: str, phase: str | None | Callable[[int | None], str | None]) -> tuple[list[dict], list[dict]]:
    """Only established transports. A single shared proxy cannot identify the command that opened one."""
    from daodan.core import secret_mask

    rows, gaps = [], []
    events = egress_proxy.parse_events(log, egress_proxy.MARK_ALLOWED, timed=True)
    safe = {}
    for event in events:
        raw, port = event["host"], event["port"]
        if raw not in safe:
            archive, host, valid = egress_proxy._parse_host_entry(raw)
            safe[raw] = None
            if valid and not archive and len(host) <= 253:
                try:
                    if secret_mask.mask_prompt(host) == host:
                        safe[raw] = host
                except ValueError:
                    pass
        if safe[raw] and port.isascii() and port.isdecimal() and len(port) <= 5 and 0 < int(port) <= 65535:
            current = phase(event.get("ms")) if callable(phase) else phase
            rows.append({"host": safe[raw], "port": int(port), "phase": current})
    if len(events) != len(rows):
        gaps.append({"kind": "contact_private", "detail": "An invalid or sensitive destination was withheld."})
    if egress_proxy.MARK_CONTACT_LIMIT in log.splitlines():
        gaps.append({"kind": "contact_limit", "detail": "The proxy reached its established connection log limit."})
    if any(row["phase"] is None for row in rows):
        gaps.append({"kind": "contact_phase_unknown", "detail": "The proxy cannot assign a phase to these connections."})
    return rows, gaps


def full(log: str, most: int) -> list[dict]:
    """The gap of the connections a proxy closed because it held `most` already, its threads (`container.PROXY_PIDS`);
    none when it closed none."""
    closed = egress_proxy.count_full(log)
    return [{"kind": "proxy_connections_full", "connections": closed,
             "detail": f"the run's proxy holds {most} connections at once and closed {closed} more: the tool that opened "
                       "them saw its connection reset, and what it fetched may be incomplete"}] if closed else []


def private(address: str) -> bool:
    """Whether an address is non-public (private, loopback, link-local, CGNAT, multicast, NAT64, etc.): the user's
    own network, which a host must not reach unasked. Delegates to `network_guard.is_non_public_ip`."""
    from daodan.core import network_guard
    return network_guard.is_non_public_ip(address)


def _name(host: str) -> str | None:
    """The name `resolve` looks up for a host, None for a literal address."""
    host = host.strip("[]")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return host
    return None


def resolve(requests: list[dict], lookups: int = LOOKUPS, seconds: float = LOOKUP_SECONDS) -> list[dict]:
    """Each request with the `address` of its host and whether it is the user's `network`, here on the host and not in
    the proxy: a literal address is read as it is, any other name is looked up once, up to `lookups` names and for
    `seconds` in all (the rest, a name that does not resolve and one that is no valid name have no address)."""
    hosts = [request["host"].strip("[]") for request in requests]
    found = {host: None if _name(host) else host for host in hosts}
    names = [host for host in found if found[host] is None][:max(lookups, 0)]
    if names:
        pool = concurrent.futures.ThreadPoolExecutor(max_workers=len(names))
        asked = {pool.submit(socket.getaddrinfo, name, None, type=socket.SOCK_STREAM): name for name in names}
        done, _ = concurrent.futures.wait(asked, timeout=seconds)
        pool.shutdown(wait=False, cancel_futures=True)  # a lookup past the time is left to end on its own
        for future in done:
            try:
                found[asked[future]] = future.result()[0][4][0]
            except (OSError, ValueError, IndexError):  # ValueError: an empty label or one past 63 characters
                pass
    return [{**request, "address": found[host],
             "network": (found[host] is not None and private(found[host]))
             or host.lower().rstrip(".") == "localhost" or host.lower().rstrip(".").endswith(".localhost")}
            for request, host in zip(requests, hosts)]


def requests(refused: list[dict], project: str, state: dict, session: dict, where: dict | None = None,
             lookups: int = LOOKUPS, known: dict | None = None, *,
             resolve_dns: bool = False, proxy_refused: bool = True) -> tuple[list[dict], list[dict]]:
    """What the refusals of a run (`refused`) are: the requests to answer, each `{host, port, address, network,
    declared_in}` (literal IPs are always classified; host DNS lookup only runs when `resolve_dns=True`, preventing
    unapproved container-triggered DNS exfiltration on the host), and the `host_denied` gaps."""
    where, known = where or {}, known or {}
    decided = [(row, decide(row["host"], project, state, session)) for row in refused]
    effective_lookups = lookups if resolve_dns else 0
    fresh = {(row["host"], row["port"]): row for row in resolve(
        [row for row, decision in decided if decision == "ask" and (row["host"], row["port"]) not in known],
        effective_lookups)}
    asked = [{**row, "address": (fresh.get(key) or known[key]).get("address"),
              "network": bool((fresh.get(key) or known[key]).get("network")), "declared_in": where.get(row["host"], [])}
             for row, decision in decided if decision == "ask" for key in [(row["host"], row["port"])]]
    gaps = []
    for row, decision in decided:
        if decision == "deny":
            reason = "the user blocked it or said no to it"
        elif decision == "allow" and row["port"] != "443":
            reason = "the proxy opens an allowed host at port 443 only (an apt archive at 80, for its files)"
        elif decision == "allow" and proxy_refused:
            reason = "the host is allowed but this run's proxy refused the connection"
        else:
            continue
        gaps.append({"kind": "host_denied", "host": row["host"], "port": row["port"],
                     "declared_in": where.get(row["host"], []),
                     "detail": f"{row['host']}:{row['port']} was refused: {reason}"})
    return asked, gaps


def collect(project: str, refused: list[dict], where: dict | None = None,
            waits: bool = False, *, resolve_dns: bool = False, proxy_refused: bool = True) -> tuple[list[dict], list[dict]]:
    """The refusals of a run (`container.run_in_container`): the requests join the project's pending ones, in this
    process and in the shared file, and come back with the `host_denied` gaps, `(asked, gaps)`. Pass
    `proxy_refused=False` for declarations. A held request is still waiting for an answer. Unapproved hostnames
    are NOT automatically DNS-resolved on the host unless `resolve_dns=True` (blocking DNS exfiltration channels)."""
    identity = _key(project)
    known = {(row["host"], row["port"]): row for row in pending(project)}
    state, answers, budget = load(project), session(project), max(LOOKUPS - _looked(project), 0)
    asks, gaps = requests(refused, project, state, answers, WHERE.get(identity) if where is None else where, budget,
                          known, resolve_dns=resolve_dns, proxy_refused=proxy_refused and not waits)
    asks = [{**row, "tool": (known.get((row["host"], row["port"])) or {}).get("tool", ASKER.get()),
             **({"held": True} if waits else {})} for row in asks]
    looked = (min(len({_name(row["host"]) for row in asks if (row["host"], row["port"]) not in known} - {None}), budget)
              if resolve_dns else 0)
    held = PENDING.setdefault(identity, {})
    for row in asks:
        held.setdefault((row["host"], row["port"]), row)
    if asks:
        with locked():
            rows = _read(PENDING_FILE)
            there = rows.get(identity) if isinstance(rows.get(identity), list) else []
            have = {(row.get("host"), row.get("port")) for row in there if isinstance(row, dict)}
            rows[identity] = [*there, *(row for row in asks if (row["host"], row["port"]) not in have)]
            _write(PENDING_FILE, rows)
            if looked:
                shared = _read(SESSION_FILE)
                shared[identity] = {**_row(shared, project), "looked": _looked(project) + looked}
                _write(SESSION_FILE, shared)
        if flagged(project):  # the flag answers each request once, as the person would, through `respond`
            for row in asks:
                respond(row["host"], project, "no" if row["network"] else "once", by=FLAG, request=row)
            # Reclassify only the new answers. They do not describe a second attempt through the proxy.
            pending_now, blocked = requests(asks, project, state, session(project),
                                            WHERE.get(identity) if where is None else where, proxy_refused=False)
            return pending_now, [*gaps, *blocked]
    return asks, gaps


def declare(project: str, where: dict) -> None:
    """The files that declare each host of the project's run (`preparation.declared`'s `where`), which the requests
    of its runs name; this process's, set by the step that reads them."""
    WHERE[_key(project)] = dict(where)


def preflight(project: str, hosts: tuple[str, ...]) -> tuple[list[dict], list[dict]]:
    """The hosts a run is about to open that the user has not decided, before it starts: `(asked, gaps)`, the requests
    (now pending) and the `approval_required` gap of the step that does not start. A host that is allowed, or that the
    user refused, does not stop it: the proxy refuses the latter and says `host_denied` if the run reaches it. Where a
    person answers (`answerable`), start only when all the answers arrive within the limit (`wait`)."""
    state, answers = load(project), session(project)
    ask = [{"host": host.removeprefix("http://"), "port": "80" if host.startswith("http://") else "443"}
           for host in dict.fromkeys(name.lower() for name in hosts) if decide(host, project, state, answers) == "ask"]
    asked, _ = collect(project, ask, waits=answerable(project), proxy_refused=False)
    if asked and answerable(project):
        if wait(project, [row["host"] for row in asked]):
            return [], []
        state, answers = load(project), session(project)
        asked = [row for row in asked if decide(row["host"], project, state, answers) == "ask"]
    return asked, approval_gap(asked, "before")


def approval_gap(asked: list[dict], how: str = "failed") -> list[dict]:
    """The `approval_required` gap of a step with requests unanswered, none when it asked for nothing: `how` is
    "failed" (it failed asking), "before" (it did not start for them) or "ran" (it ran, and its result stands, without
    hosts its build declares)."""
    if not asked:
        return []
    said = ", ".join(f"{row['host']}:{row['port']}" + (f" (declared in {', '.join(row['declared_in'])})"
                                                        if row["declared_in"] else "") for row in asked)
    what = {"failed": "the step failed and asked for", "before": "the step did not start: it needs",
            "ran": "the step ran without"}[how]
    return [{"kind": "approval_required", "hosts": [row["host"] for row in asked],
              "requests": [{key: row[key] for key in ("host", "port", "tool") if key in row} for row in asked],
             "detail": f"{what} hosts the user has not approved: {said}; answer in the app, then analyze again"}]


def pending(project: str) -> list[dict]:
    """The requests of the project's analysis that wait for an answer, whichever process was refused."""
    identity = _key(project)
    shared = _read(PENDING_FILE).get(identity)
    if isinstance(shared, list):  # the file is the truth: a request answered in another process is gone from it
        return [row for row in shared if isinstance(row, dict) and "host" in row and "port" in row]
    return list(PENDING.get(identity, {}).values())


def groups(projects: list[str]) -> list[dict]:
    """The requests waiting for an answer of `projects` (the names of one analysis), one group a tool that asked, in
    the order asked: `[{"tool", "project", "requests": [{"host", "port", "address", "network", "declared_in"}]}]`;
    `tool` is "" for runs no tool named (`asking`)."""
    found = {}
    shared = _read(PENDING_FILE)
    for project in dict.fromkeys(projects):
        keys = [key for key in shared if key.startswith(project + "\0")]
        for key in [project, *keys]:
            identifier = key.partition("\0")[2]
            requests = shared.get(key)
            if not isinstance(requests, list):
                requests = list(PENDING.get(key, {}).values())
            for row in requests:
                if not isinstance(row, dict) or "host" not in row or "port" not in row:
                    continue
                tool = row.get("tool") if isinstance(row.get("tool"), str) else ""
                group = found.setdefault((key, tool), {"tool": tool, "project": project, "requests": [],
                                                       **({"analysis": identifier} if identifier else {})})
                group["requests"].append({"host": row["host"], "port": row["port"], "address": row.get("address"),
                                          "network": bool(row.get("network")),
                                          "declared_in": list(row.get("declared_in") or ())})
    return list(found.values())


def reply(project: str, hosts: list[str], said: str, *, analysis: str | None = None) -> None:
    """The user's answer `said` (one of `REPLIES`) to the requests of `project` for `hosts`, a group of them: the
    app's action, the only one a person answers with (MCP and the command line only read `groups`; the command line's
    `--dangerously-allow-all-hosts` answers by itself, `allowing_all`). A host that does not wait
    for an answer is refused, so that a page answers what was asked and nothing else."""
    if said not in REPLIES:
        raise ValueError(f"the answer must be one of {', '.join(REPLIES)}")
    if not isinstance(hosts, list) or not hosts or not all(isinstance(host, str) for host in hosts):
        raise ValueError("hosts must be a nonempty list of the hosts asked")
    with locked(), scope(project, analysis_id(project) if analysis is None else analysis):
        waiting = {row["host"] for row in pending(project)}
        if unknown := sorted({host.lower() for host in hosts} - waiting):
            raise ValueError(f"no request waits for an answer for {', '.join(unknown)}")
        for host in dict.fromkeys(host.lower() for host in hosts):
            respond(host, project, said)


def main(argv: list[str] | None = None) -> int:
    """`daodan egress PROJECT...`: the requests waiting for an answer, by tool, as JSON. It never answers one: the
    person does in the app, where they are seen."""
    parser = argparse.ArgumentParser(description="The hosts an analysis waits for the user to approve in the app.")
    parser.add_argument("projects", nargs="+", type=Path, help="the analysed project's folder")
    args = parser.parse_args(argv)
    print(json.dumps(groups([str(path.resolve()) for path in args.projects]), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
