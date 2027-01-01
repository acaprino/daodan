"""The commands the user and the assistant state for a folder of the project: what runs its tests, starts or builds it.

They live in the project's file, the `.daodan` the app keeps beside a checkout of its own (`egress.project_file_of`,
named `FILE`), never in the analysed project, beside its network answers: a log in addition only, whose last row of a
kind, folder and runner is the command that holds (`project_file.commands_kept`), with who stated it, its author
(`egress.person`, as for a manual edit) and its instant. A command confirmed or removed is a new row: the earlier
ones stay with their authors (`project_file.command_log`).
A project with no project file (MCP and the command line, on a folder of their own) keeps them in this process alone
(`HELD`): they hold for its run and are not saved. An entry is `{kind, root, argv, by, author, stated_at}`, with
`port`, `surface` (one of `registry_build.SURFACES`) and, for `tests`, the `runner` where given: `kind` one of
`KINDS`, `root` the folder from the project's root (`.` the root), `argv` the command's words. `by` says who stated
it, `user` or `assistant`; an entry the user confirmed keeps `proposed_by`. One entry per kind, folder and, for
`tests`, runner: a new one takes its place, but the assistant never takes the place of the user's.

`listed` gives each its `grade`: `confermato` for the user's of the person who runs Daodan, `proposto` for the
assistant's and for any the person did not approve on this computer (`egress.approved`: a file received from
someone, whatever author it names), which is listed with its author and never
preselected (`dynamic.preselected`, `dynamic.app.chosen`), so that MCP and the command line never run it, until the
person confirms it (`confirm`) and it is theirs.

`merged` puts them before the pre-map's entries of the same kind, which `dynamic.declared` and `dynamic.app.plan` rank
by `dynamic.PRECEDENCE` (user, assistant, CI). A command runs only in the container, as every other does, and the hosts
it reaches are approved only in the app (`egress`). The app sets, confirms and removes (`/api/app/command`, `user`);
MCP only proposes (`codebase_map_set_command`, always `assistant`).

What the person chose to run lives beside them, one row with its author and instant (`choose`, `chosen`,
`project_file.choice_kept`): a list of choices `{kind, root, runner, source, declared_in, argv}`, one a slot
(`dynamic.slot`), `source` None for none of its alternatives. A project with no choice never pressed the button, `[]`
pressed it with nothing ticked; a choice the person did not approve on this computer is none, until the person
presses the button.
"""
from __future__ import annotations

import base64
import contextlib
import json
import os
import posixpath
import sqlite3
import tempfile
import threading
from pathlib import Path, PureWindowsPath

from daodan.core import egress  # noqa: E402
from daodan.core import project_file  # noqa: E402
from daodan.core import repository  # noqa: E402
from daodan.core import test_runners  # noqa: E402
from daodan.core import vault  # noqa: E402
from daodan.core.embedding_worker import shared_cache_dir  # noqa: E402

FILE = repository.PROJECT  # where a command is kept, its `declared_in` (`merged`): the project file
KINDS = ("tests", "starts", "builds")
GRADES = {"user": "confermato", "assistant": "proposto"}
ENV_PROFILES = ("ci", "example", "kubernetes")  # whole-source profiles a person can pick for a slot's variables (`T3.B.35`)
# The values and the files the person gave are in the vault (`vault`). They were in these plain files before it.
PLAIN = {"values": "command-env-values.json", "files": "start-files.json"}
MAX_START_FILE = 1024 * 1024  # bytes: the limit Kubernetes gives a Secret and a ConfigMap
MEMORY_FILE = "run-memory.json"  # per-user machine cache: the memory a project's runs may take on this machine
HELD: dict[str, dict] = {}  # {<project>: {"commands": [entry], "choice": {choices, author} | None}}, with no file
_HELD_LOCK = threading.Lock()


def _env_name(name) -> bool:
    """Whether `name` is a valid environment variable name (`[A-Za-z_][A-Za-z0-9_.-]*`)."""
    return (isinstance(name, str) and bool(name) and name[0].isascii()
            and (name[0].isalpha() or name[0] == "_")
            and all(ch.isascii() and (ch.isalnum() or ch in "_.-") for ch in name[1:]))


def _root(project: str | None, root) -> str:
    """A folder inside the project. Without a checkout check only the relative name, never resolve it on this host."""
    if not isinstance(root, str) or not root.strip() or PureWindowsPath(root).anchor:
        raise ValueError(f"root must be a folder of the project, relative to its root: {root!r}")
    rel = posixpath.normpath(root.replace("\\", "/"))
    if rel == ".." or rel.startswith("../") or PureWindowsPath(rel).anchor:
        raise ValueError(f"root is outside the project: {root!r}")
    if project is None:
        return root  # match the exact key shown in the document, even if it also holds a normalised spelling
    base = Path(project).resolve()
    if not (base / rel).resolve().is_relative_to(base):
        raise ValueError(f"root is outside the project: {root!r}")
    return rel


def _runner(argv: list[str]) -> str:
    """The test runner a command starts: the longest an observer declares that its words begin with (the CI's rule,
    `premap.mercury_ci._runners`), else its first word. A suite of cargo-nextest is `cargo test`'s, which runs it
    (`dynamic.slot`)."""
    from daodan.core.premap import mercury_ci
    if test_runners.starts_nextest(argv):
        return test_runners.RUST_RUNNER
    return next((name for name in mercury_ci._runners() if argv[:len(name.split())] == name.split()), argv[0])


def _words(argv) -> bool:
    return isinstance(argv, list) and bool(argv) and all(isinstance(word, str) and word for word in argv)


def entry(project: str, given: dict, by: str) -> dict:
    """The entry `given` as it is kept, stated now by the person who runs Daodan, checked: a ValueError names what is
    wrong."""
    if by not in GRADES:
        raise ValueError(f"by must be one of {', '.join(GRADES)}: {by!r}")
    if not isinstance(given, dict):
        raise ValueError("a command is an object")
    kind, argv = given.get("kind"), given.get("argv")
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}: {kind!r}")
    if not _words(argv):
        raise ValueError("argv must be a nonempty list of nonempty strings")
    from daodan.core.registry_build import SURFACES
    port, surface = _port(given), given.get("surface")
    if surface is not None and surface not in SURFACES:
        raise ValueError(f"surface must be one of {', '.join(SURFACES)}: {surface!r}")
    kept = {"kind": kind, "root": _root(project, given.get("root", ".")), "argv": list(argv), "by": by,
            "author": egress.person(), "stated_at": project_file._now()}
    if kind == "tests":
        kept["runner"] = given["runner"] if isinstance(given.get("runner"), str) and given["runner"] else _runner(argv)
    return {**kept, **({"port": port} if port is not None else {}), **({"surface": surface} if surface else {})}


def _key(entry: dict) -> tuple:
    return entry["kind"], entry["root"], entry.get("runner")


def _approved(db: sqlite3.Connection | None, area: str) -> frozenset[str] | None:
    """The fingerprints of the rows of the log `area` the person approved on this computer (`egress.approved`). None
    with no project file: the rows held in this process are the process's own."""
    if db is None:
        return None
    return egress.approved(project_file.path_of(db), area)


def _graded(row: dict, approved: frozenset[str] | None) -> dict:
    """The entry with its `grade`: `proposto` for the assistant's, and for any the person did not approve on this
    computer (a file received from someone)."""
    mine = approved is None or project_file.fingerprint("commands", row) in approved
    return {**row, "grade": GRADES[row["by"]] if mine else GRADES["assistant"]}


@contextlib.contextmanager
def _file(project: str | sqlite3.Connection, write: bool = False):
    """The project file of `project`, open; to `write`, made with the schema alone where there is none yet
    (`project_file.ensure`). None where the project has none, and, to read, where it is not there yet."""
    if isinstance(project, sqlite3.Connection):  # the App owns the open document, which has no checkout
        yield project
        return
    path = egress.project_file_of(project)
    if path is None or not (write or path.exists()):
        yield None
        return
    if write:
        project_file.ensure(path)
    with contextlib.closing(project_file.open_project(path, write=write)) as db:
        yield db


def _listed(db, rows, approved):
    """Attribution is a view. Local approvals still name only the exact signed log row."""
    writers = project_file.command_writers(db) if rows else {}
    result = [_graded(row, approved) for row in rows]
    for row in result:
        if writer := writers.get(_key(row)):
            row["written_by"] = writer
    return result


def listed(project: str | sqlite3.Connection) -> list[dict]:
    """The project's commands that hold, each with its `grade` (see the module's docstring); none where its file
    cannot be read."""
    try:
        with _file(project) as db:
            if db is None:
                return [_graded(dict(row), None) for row in HELD.get(project, {}).get("commands", ())]
            rows = project_file.commands_kept(db)
            approved = _approved(db, "commands")
            return _listed(db, rows, approved)
    except (sqlite3.Error, ValueError, OSError):  # `ProjectError` is a ValueError
        return []


def _add(project: str | sqlite3.Connection, decide) -> list[dict]:
    """The project's commands after the row `decide(rows, approved) -> (action, row)` gives is added to their log
    (`project_file.add_command`, else `HELD`), each with its `grade`. A row the user states or confirms is approved
    on this computer once it is written: if the approval is not kept, the command waits as a proposal."""
    with _file(project, write=True) as db:
        if db is None:
            with _HELD_LOCK:
                held = HELD.setdefault(project, {})
                rows = [dict(row) for row in held.get("commands", ())]
                action, row = decide(rows, None)
                rows = held["commands"] = [other for other in rows if _key(other) != _key(row)] + \
                    ([] if action == "remove" else [row])
            return [_graded(row, None) for row in rows]
        place = project_file.path_of(db)
        row, rows = project_file.add_command(db, lambda rows: decide(rows, egress.approved(place, "commands")))
        egress.approve(place, "commands", [project_file.fingerprint("commands", other) for other in rows],
                       [project_file.fingerprint("commands", row)] if row in rows and row["by"] == "user" else [])
        approved = egress.approved(place, "commands")
        return _listed(db, rows, approved)


def set(project: str, given: dict, by: str) -> list[dict]:  # noqa: A001 - the module's verb, `commands.set`
    """Keep the command `given`, stated `by` the user or the assistant, in place of the one of the same kind, folder
    and runner; the assistant's never replaces the user's. The project's commands after it."""
    kept = entry(project, given, by)

    def decide(rows: list[dict], approved) -> tuple[str, dict]:
        there = next((row for row in rows if _key(row) == _key(kept)), None)
        if there is not None and there["by"] == "user" and by == "assistant":
            raise ValueError(f"the user set the {kept['kind']} command of {kept['root']}: the assistant does not "
                             "replace it")
        return "set", kept
    return _add(project, decide)


def _match(rows: list[dict], kind: str, root: str, runner: str | None) -> dict:
    found = [row for row in rows if row["kind"] == kind and row["root"] == root
             and (runner is None or row.get("runner") == runner)]
    if len(found) != 1:
        raise ValueError(f"no single {kind} command of {root} is kept" + (f" for {runner}" if runner else ""))
    return found[0]


def _signed(row: dict) -> dict:
    """`row` as the person's act of now: their label and this instant. A person the system does not name signs
    nothing."""
    person = egress.person()
    if not person:
        raise ValueError("the system gives no user name: a command needs its author")
    return {**row, "author": person, "stated_at": project_file._now()}


def confirm(project: str | sqlite3.Connection, kind: str, root: str, runner: str | None = None) -> list[dict]:
    """The person confirms a command that is `proposto`, the assistant's or one not approved on this computer: a row
    `confirm` makes it the person's, the user's (`confermato`), given now, and the assistant's keeps who proposed it.
    The row confirmed stays in the log with its author."""
    root = _root(None if isinstance(project, sqlite3.Connection) else project, root)

    def decide(rows: list[dict], approved) -> tuple[str, dict]:
        row = _match(rows, kind, root, runner)
        if not _words(row.get("argv")):
            raise ValueError("argv must be a nonempty list of nonempty strings")
        if _graded(row, approved)["grade"] == GRADES["user"]:
            raise ValueError(f"the {kind} command of {root} is the user's: there is nothing to confirm")
        return "confirm", _signed({**row, "by": "user", **({"proposed_by": "assistant"} if row["by"] == "assistant" else {})})
    return _add(project, decide)


def remove(project: str, kind: str, root: str, runner: str | None = None) -> list[dict]:
    """The command is no longer kept: the pre-map's, or the tool's convention, run again. A row `remove` says who
    removed it and when; the command stays in the log."""
    root = _root(project, root)

    def decide(rows: list[dict], approved) -> tuple[str, dict]:
        return "remove", _signed(_match(rows, kind, root, runner))
    return _add(project, decide)


def _port(given: dict) -> int | None:
    port = given.get("port")
    if port is not None and (type(port) is not int or not 0 < port < 65536):
        raise ValueError(f"port must be a number from 1 to 65535: {port!r}")
    return port


def _choice(project: str, given: dict) -> dict:
    """The choice `given` as it is kept, checked: a ValueError names what is wrong. Optional `env_profile`, `env`
    (variable name -> source id or null, never a secret value), `ci_steps` (list of `declared_in` paths) and, for a
    start, the `port` the app answers on are kept when given."""
    from daodan.core.dynamic import SOURCES, private_choice
    from daodan.core.dynamic.runner import STAGE_RUNNER
    if not isinstance(given, dict):
        raise ValueError("a choice is an object")
    kind, source, argv = given.get("kind"), given.get("source"), given.get("argv")
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}: {kind!r}")
    if source is not None and source not in SOURCES:
        raise ValueError(f"source must be one of {', '.join(SOURCES)}, or null for none: {source!r}")
    if argv is not None and not _words(argv):
        raise ValueError("argv must be a nonempty list of nonempty strings, or null")
    for key in ("runner", "declared_in"):
        if given.get(key) is not None and not (isinstance(given[key], str) and given[key]):
            raise ValueError(f"{key} must be a nonempty string, or null: {given[key]!r}")
    out = {"kind": kind, "root": _root(project, given.get("root", ".")), "runner": given.get("runner"),
           "source": source, "declared_in": given.get("declared_in"), "argv": None if argv is None else list(argv)}
    passive = given.get("passive_scan", False)
    if type(passive) is not bool or (passive and (kind != "starts" or not argv or source in (None, "assistant"))):
        raise ValueError("passive_scan requires an explicit start command and a boolean choice")
    if passive:
        out["passive_scan"] = True  # part of the locally approved fingerprint of the entire choice
    if (port := _port(given)) is not None:
        if kind != "starts":
            raise ValueError("only a start has a port")
        out["port"] = port
    if "env_profile" in given:
        profile = given["env_profile"]
        if profile is not None and profile not in ENV_PROFILES:
            raise ValueError(f"env_profile must be one of {', '.join(ENV_PROFILES)}, or null: {profile!r}")
        out["env_profile"] = profile
    if given.get("env") is not None:
        from daodan.core.container import MARKER
        raw_env = given["env"]
        if not isinstance(raw_env, dict):
            raise ValueError("env must be an object mapping variable names to source ids or null")
        clean_env = {}
        for var_name, src_id in raw_env.items():
            if src_id is not None and not (isinstance(src_id, str) and src_id):
                raise ValueError(f"env source for {var_name} must be a nonempty string or null: {src_id!r}")
            from_file = src_id is None or src_id.startswith(("example:", "dotenv:"))
            if not isinstance(var_name, str) or not (
                MARKER.fullmatch("${" + var_name + "}") if from_file else _env_name(var_name)
            ):
                raise ValueError(f"invalid environment variable name: {var_name!r}")
            clean_env[var_name] = src_id
        if clean_env:
            out["env"] = clean_env
    if given.get("file_env") is not None:
        from daodan import secrets
        from daodan.core.container import MARKER
        files = given["file_env"]
        if kind not in ("starts", "tests") or not isinstance(files, dict):
            raise ValueError("file_env maps private environment files to selected keys for a start or test")
        for path, names in files.items():
            if (_root(project, path) != path or not secrets.is_env_file(path) or secrets.is_env_example(path)
                    or not _words(names) or not all(MARKER.fullmatch("${" + name + "}") for name in names)):
                raise ValueError("file_env requires a project-relative private environment file and explicit keys")
        if files:
            out["file_env"] = {path: list(dict.fromkeys(names)) for path, names in files.items()}
    if kind == "tests" and out["runner"] == STAGE_RUNNER and private_choice(out):
        raise ValueError("BuildKit test stages cannot isolate private test settings")
    if given.get("ci_steps") is not None:
        raw_steps = given["ci_steps"]
        if not isinstance(raw_steps, list) or not all(isinstance(s, str) and s for s in raw_steps):
            raise ValueError("ci_steps must be a list of nonempty declared_in strings")
        out["ci_steps"] = list(dict.fromkeys(raw_steps))
    return out


def env_slot_key(kind: str, root: str, runner: str | None = None, suite: str | None = None) -> str:
    """Stable key identifying a command slot for local user-written variable values."""
    norm = posixpath.normpath((root or ".").replace("\\", "/"))
    if suite:
        return json.dumps([kind, norm, runner, suite])
    return f"{kind}:{norm}:{runner or '' if kind == 'tests' else ''}"


def _read_store(name: str) -> dict:
    """A file of this user's machine cache (`shared_cache_dir`), `{<project>: value}`; `{}` where it is not there."""
    try:
        data = json.loads((shared_cache_dir() / name).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_store(name: str, data: dict) -> None:
    path = shared_cache_dir() / name
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{name}-", dir=path.parent)
    try:
        if os.name != "nt":
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, sort_keys=True)
        os.replace(tmp, path)
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def memory_gb(project: str) -> int | None:
    """The memory, in GB, the person gave the containers that build, test and start `project` on this machine
    (`set_memory_gb`), None where they set none: the runner's own limit holds (`dynamic.runner.memory`). It is in
    this user's machine cache, never in `.daodan`: it says what this machine can give, not what the project is."""
    with egress.locked():
        held = _read_store(MEMORY_FILE).get(str(Path(project).resolve()))
    return held if isinstance(held, int) and not isinstance(held, bool) and held >= 1 else None


def set_memory_gb(project: str, value: int | None) -> int | None:
    """Keep `value` GB as the memory of `project`'s runs (`memory_gb`); None forgets it. A whole number from 1: the
    run that starts says when the machine has less free (`container.run_once`)."""
    if value is not None and (not isinstance(value, int) or isinstance(value, bool) or value < 1):
        raise ValueError(f"memory_gb is a whole number of GB from 1, or null: {value!r}")
    key = str(Path(project).resolve())
    with egress.locked():
        store = _read_store(MEMORY_FILE)
        if value is None:
            store.pop(key, None)
        else:
            store[key] = value
        _write_store(MEMORY_FILE, store)
    return value


def _vault_key(project: str) -> str:
    """The project's place in the vault: the repository of a checkout of the app, the same for every commit, on every
    computer and however its address was written (GitHub reads `Acme/Shop` and `acme/shop` as one), or the folder of any
    other project."""
    folder = Path(project).resolve()
    if egress.project_file_of(str(folder)) is not None:
        owner, name = folder.parts[-4:-2]
        return f"{owner}/{name}".lower()
    return str(folder)


def _slots(held) -> dict:
    """`held` as the slots it has, each with what it holds by name; whatever has another shape is not there."""
    return {slot: named for slot, named in held.items() if isinstance(named, dict)} if isinstance(held, dict) else {}


def _given(section: str, project: str) -> dict:
    """What the person gave to the commands of `project`: `values` or `files`. The plain files that kept them before
    the vault are read until it is opened (`into_vault`), and what is kept lies over them name by name."""
    with egress.locked():
        kept = _slots(vault.read().get(section, {}).get(_vault_key(project)))
        plain = _slots(_read_store(PLAIN[section]).get(str(Path(project).resolve())))
    return {slot: {**plain.get(slot, {}), **kept.get(slot, {})} for slot in {**plain, **kept}}


@contextlib.contextmanager
def _giving(section: str, project: str):
    """The same, to be changed: written in the vault when the block ends (`vault.Locked` where it is not open)."""
    with vault.changed() as content:
        slots = content.setdefault(section, {}).setdefault(_vault_key(project), {})
        yield slots
        for slot in [slot for slot, held in slots.items() if not held]:
            del slots[slot]


def outside_vault() -> bool:
    """Whether the plain files still hold something the person gave."""
    return any((shared_cache_dir() / name).is_file() for name in PLAIN.values())


def _written(path: Path) -> float:
    """When the file or folder at `path` was last written; 0 where it is not there."""
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def into_vault() -> None:
    """Move what the plain files hold into the vault just opened, and remove them. They kept the values by checkout and
    without a date: of the checkouts of one repository the one made last wins, and the vault's own values win unless the
    plain file was written after the vault, as an older Daodan used again does. A file that cannot be read now stays,
    for the next opening."""
    with egress.locked():
        kept_at = _written(vault.path())  # before the first section is moved: moving it writes the vault
        for section, name in PLAIN.items():
            path = shared_cache_dir() / name
            try:
                projects = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(projects, dict):
                continue
            moved: dict = {}
            for project in sorted(projects, key=lambda checkout: _written(Path(checkout))):
                for slot, given in _slots(projects[project]).items():
                    moved.setdefault(_vault_key(project), {}).setdefault(slot, {}).update(given)
            later = _written(path) > kept_at
            with vault.changed() as content:
                for key, slots in moved.items():
                    held = content.setdefault(section, {}).setdefault(key, {})
                    for slot, given in slots.items():
                        held[slot] = {**held.get(slot, {}), **given} if later else {**given, **held.get(slot, {})}
            path.unlink()


def start_files(project: str) -> dict[str, dict[str, bytes]]:
    """The files the person supplied to the starts of `project`, keyed by `env_slot_key` and then by their path in the
    container. They stay in the vault, as `env_values` does."""
    return {slot: {path: base64.b64decode(text) for path, text in files.items()}
            for slot, files in _given("files", project).items()}


def set_start_file(project: str, root: str, path: str, data: bytes | None) -> None:
    """Keep `data` as the file at `path` in the container of the start of `root` (`start_files`); None forgets it."""
    if not isinstance(path, str) or not path.startswith("/") or path != posixpath.normpath(path) or path.startswith("//"):
        raise ValueError(f"path must be the absolute path of a file in the container: {path!r}")
    if data is not None and not 0 < len(data) <= MAX_START_FILE:
        raise ValueError("the file is empty or larger than 1 MiB")
    slot = env_slot_key("starts", _root(project, root))
    with _giving("files", project) as slots:
        files = slots.setdefault(slot, {})
        if data is None:
            files.pop(path, None)
        else:
            files[path] = base64.b64encode(data).decode("ascii")


def env_values(project: str) -> dict[str, dict[str, str]]:
    """User-written custom variable values for `project`, keyed by `env_slot_key`. Stored ONLY in the vault, never in
    `.daodan` (which can be shared with others): none where the vault is closed."""
    return {slot: {k: v for k, v in vals.items() if isinstance(k, str) and isinstance(v, str)}
            for slot, vals in _given("values", project).items() if isinstance(vals, dict)}


def set_env_values(project: str, entries: list[dict]) -> dict[str, dict[str, str]]:
    """Update locally kept user-written variable values for `project` (`[{kind, root, runner?, values: {k: str|None}}]`).
    A value of None removes that variable's kept value. All entries are validated before anything is written."""
    if not isinstance(entries, list):
        raise ValueError("env_values must be a list of slot entries")
    cleaned: list[tuple[str, dict[str, str | None]]] = []
    for item in entries:
        if not isinstance(item, dict):
            raise ValueError("each env_values entry must be an object")
        kind = item.get("kind")
        if kind not in KINDS:
            raise ValueError(f"kind must be one of {', '.join(KINDS)}: {kind!r}")
        root = _root(project, item.get("root", "."))
        runner = item.get("runner")
        if runner is not None and not (isinstance(runner, str) and runner):
            raise ValueError(f"runner must be a nonempty string or null: {runner!r}")
        raw_vals = item.get("values")
        if not isinstance(raw_vals, dict):
            raise ValueError("values must be an object mapping variable names to strings or null")
        slot_vals: dict[str, str | None] = {}
        for var_name, val in raw_vals.items():
            if not _env_name(var_name):
                raise ValueError(f"invalid environment variable name: {var_name!r}")
            if val is not None and not isinstance(val, str):
                raise ValueError(f"value for {var_name} must be a string or null")
            slot_vals[var_name] = val
        suite = item.get("suite")
        if suite is not None and (kind != "tests" or not isinstance(suite, str) or not suite):
            raise ValueError("suite must name a test declaration")
        cleaned.append((env_slot_key(kind, root, runner, suite), slot_vals))
    if cleaned:
        with _giving("values", project) as slots:
            for slot, slot_vals in cleaned:
                held = slots.setdefault(slot, {})
                for var_name, val in slot_vals.items():
                    if val is None:
                        held.pop(var_name, None)
                    else:
                        held[var_name] = val
    return env_values(project)


def chosen(project: str) -> list[dict] | None:
    """What the person chose to run for the project (`choose`): None where they never pressed the button, or the
    choice kept is not one the person approved on this computer; `[]` where they pressed it with nothing ticked. A choice that is not well formed
    is left out."""
    try:
        with _file(project) as db:
            held = HELD.get(project, {}).get("choice") if db is None else project_file.choice_kept(db)
            approved = _approved(db, "choice")
    except (sqlite3.Error, ValueError, OSError):  # `ProjectError` is a ValueError
        return None
    if not held or not isinstance(held.get("choices"), list):
        return None
    if approved is not None and project_file.fingerprint("choice", held) not in approved:
        return None
    kept = []
    for row in held["choices"]:
        try:
            kept.append(_choice(project, row))
        except ValueError:
            continue
    return kept


def choose(project: str, choices: list[dict] | None) -> list[dict] | None:
    """Keep `choices` as the person's, whole, in place of the earlier ones; None forgets them, as if the button was
    never pressed. All are checked first: a ValueError names what is wrong, and nothing changes."""
    if choices is not None and not isinstance(choices, list):
        raise ValueError("the choices are a list, or null")
    kept = None if choices is None else [_choice(project, one) for one in choices]
    person = egress.person()
    if not person:
        raise ValueError("the system gives no user name: a choice needs its author")
    with _file(project, write=True) as db:
        if db is not None:
            held = project_file.keep_choice(db, kept, person)
            mine = [] if held is None else [project_file.fingerprint("choice", held)]
            egress.approve(project_file.path_of(db), "choice", mine, mine)
        else:
            with _HELD_LOCK:
                HELD.setdefault(project, {})["choice"] = None if kept is None else {"choices": kept, "author": person}
    return kept


def merged(record: dict, project: str) -> dict:
    """The pre-map `record` with the project's commands before its own entries of the same kind, in the pre-map's form:
    a `starts` or `builds` entry runs its `argv` (`mode` `start` or `build`, `runner` its first word, no build before
    it), a start with its `surface` where the row states one (else its module's decides, `dynamic.app.surface`), and
    `declared_in` names the project file (`FILE`); each keeps its `grade` and `author`. The record itself is not
    changed."""
    rows = sorted(listed(project), key=lambda row: list(GRADES).index(row["by"]))
    if not rows:
        return record
    user_builds = {row["root"] for row in rows if row["kind"] == "builds" and row["grade"] == GRADES["user"]}
    merged = dict(record)
    for kind in KINDS:
        mine = [row for row in rows if row["kind"] == kind]
        if not mine:
            continue
        shaped = [{key: value for key, value in row.items() if key not in ("kind", "stated_at")}
                  | {"declared_in": FILE} |
                  ({} if kind == "tests" else {"mode": "start" if kind == "starts" else "build",
                                               "runner": row["argv"][0], "port": row.get("port"),
                                               "needs_build": kind == "starts" and row["root"] in user_builds})
                  | ({"surface": row["surface"]} if kind == "starts" and row.get("surface") else {})
                  for row in mine]
        merged[kind] = [*shaped, *(record.get(kind) or ())]
    return merged
