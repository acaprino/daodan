"""The project file `.daodan` (`docs/specs/project-file.md`, «Project file»): a SQLite database of format version 4, its
DDL in `project_schema.sql`, the one place it lives. This module creates, opens and recognises the file, writes its
revisions and reads its state, and keeps the project's network answers (`answers`, for `egress`) and its commands with
the choice of what runs (`commands_kept`, `choice_kept`, for `commands`); it has no interface.

Standard library `sqlite3` only: the format's version is `PRAGMA user_version`, its identity `PRAGMA application_id`,
and the expected schema is compared by SQLite itself with a database created in memory from the same DDL (no parser
of the DDL).

A copy can be protected with a password (`copy(sealed_with=...)`): the same database, sealed whole (`sealing`). It is
opened in memory with the key the password makes (`unlock`) and never written in the clear. SQLCipher and SQLite3
Multiple Ciphers, which encrypt a database in place, were not chosen: a second SQLite in the runtime, for files of a few
MB that `sqlite3` serializes itself.

A row is one object's version as the writer takes it and `state` gives it back: `id` (the stable `object_id`),
`kind` (`node`, `edge`, `flow`, `variant`, `step`, `gap`, `record`), `provenance`, `fields` (the columns of the
kind's table, with `attributes` and `payload` as JSON values), `evidence` (`{kind, locator, start_line, end_line,
symbol, blob_ref, record_version}`), and for a variant its `endpoints` (`{role, node_id, description}`), for a step its `edges`
(object ids, in order) and `transitions` (`{to_step_id, condition}`).
Optional `version_producer` gives the tool, version and model where known. `sources` holds field overrides.
"""
from __future__ import annotations

import contextlib
import functools
import hashlib
import json
import os
import sqlite3
import threading
import uuid
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from jsonpointer import JsonPointer, JsonPointerException, resolve_pointer, set_pointer  # RFC 6901: not in the stdlib
from daodan.core import sealing
from daodan.core.snapshot_store import _plain

__all__ = ["ABSENT", "APPLICATION_ID", "FORMAT_VERSION", "ProjectError", "Protected", "add_command", "adopt", "analyse",
           "answer_log", "answers", "applied", "changes", "choice_kept", "command_log", "commands_kept", "commit",
           "confirm", "confirm_field", "conflicts", "copy", "create", "edit", "edit_details", "ensure",
           "fact", "field_history", "find", "fingerprint", "head", "history", "incoming", "keep_answer", "keep_choice",
           "key_of", "object_fields", "object_history", "open_project", "pair", "path_of", "protected", "read", "release", "resolve", "source_of", "started", "state", "unlock"]

SCHEMA_FILE = Path(__file__).with_name("project_schema.sql")
APPLICATION_ID = 0x44414F44  # "DAOD"
FORMAT_VERSION = 4  # the schema changes in place with no migration, and each change raises the version
SQLITE_MINIMUM = (3, 38)  # JSON functions and STRICT tables
BUSY_TIMEOUT_S = 10
PROTECTED = "daodan.protected-project/1"  # the schema of a protected copy, a sealed file (`sealing`)

TABLES = {"node": "nodes", "edge": "edges", "flow": "flows", "variant": "variants", "step": "steps", "gap": "gaps",
          "record": "technical_records"}
COLUMNS = {"node": ("parent_id", "name", "species", "position", "status", "abstraction", "catalog_id", "attributes"),
           "edge": ("source_id", "target_id", "kind", "grade", "profile", "attributes"),
           "flow": ("name", "feature_id", "attributes"),
           "variant": ("flow_id", "name", "profile", "condition"),
           "step": ("variant_id", "display_order", "label"),
           "gap": ("subject_id", "description", "cause", "remedy"),
           "record": ("kind", "payload")}
REFERENCES = {"node": ("parent_id",), "edge": ("source_id", "target_id"), "flow": ("feature_id",),
              "variant": ("flow_id",), "step": ("variant_id",), "gap": ("subject_id",), "record": ()}
JSON_COLUMNS = {"attributes": "attributes_json", "payload": "payload_json"}
EVIDENCE = ("kind", "locator", "start_line", "end_line", "symbol", "blob_ref", "record_version")
PRODUCER_FIELDS = ("origin", "producer", "version", "model")  # who produced a value: the columns of `producers`
SOURCE = ("repository_uri", "git_commit", "git_committed_at", "tree_sha256", "inventory_policy")
REVISION_KINDS = ("analysis", "manual", "resolution", "import")


class ProjectError(ValueError):
    """A project file that cannot be used, or a revision that cannot be written, with the cause."""


class Protected(ProjectError):
    """A copy protected with a password, asked for without its key."""


@functools.cache
def ddl() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


@functools.cache
def untrusted_schema_allowed() -> bool:
    """Whether this SQLite marks its JSON functions innocuous, so that the DDL's CHECKs still run with
    `trusted_schema=OFF` (older builds refuse them with «unsafe use of json_type()»)."""
    with closing(sqlite3.connect(":memory:")) as memory:
        memory.execute("CREATE TABLE probe (value TEXT CHECK (json_valid(value)))")
        memory.execute("PRAGMA trusted_schema=OFF")
        try:
            memory.execute("INSERT INTO probe VALUES ('{}')")
        except sqlite3.DatabaseError:
            return False
        return True


@functools.cache
def _expected_schema() -> frozenset:
    with closing(sqlite3.connect(":memory:")) as memory:
        memory.executescript(ddl())
        return frozenset(memory.execute("SELECT type, name, tbl_name, sql FROM sqlite_schema"))


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _initialize(path: Path) -> None:
    """A new file at `path` with the DDL, in rollback-journal mode: one file to pass on, with no `-wal` beside it."""
    path = Path(path)
    _plain(path)
    if path.exists():
        raise ProjectError(f"il file esiste già: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fresh = sqlite3.connect(path)
    try:
        fresh.execute("PRAGMA journal_mode=DELETE")
        fresh.executescript(ddl())
    finally:
        fresh.close()


_writing = threading.Lock()  # one writer at a time on the protected copies, as SQLite has on a file


class _InMemory(sqlite3.Connection):
    """A protected copy, open in memory alone. What was written is sealed again into its file when it closes."""
    file: Path
    key: sealing.Key
    writes = False

    def close(self) -> None:
        writes, self.writes = self.writes, False
        try:
            if writes:
                if self.in_transaction:
                    self.rollback()  # what was not committed is not kept, as in a file
                if self.total_changes:
                    staging = _staging(self.file)
                    try:
                        staging.write_text(sealing.seal(self.serialize(), self.key, PROTECTED), encoding="utf-8")
                        sealing.put(staging, self.file)
                    finally:
                        staging.unlink(missing_ok=True)
        finally:
            super().close()
            if writes:
                _writing.release()


def _staging(target: Path) -> Path:
    """A file beside `target`, to be moved onto it only once it is whole."""
    return target.with_name(f".{target.name}.{uuid.uuid4().hex}.new")


def protected(path: Path | str) -> bool:
    """Whether the file at `path` is a copy protected with a password."""
    start = sealing.start(PROTECTED)
    with open(path, "rb") as file:
        return file.read(len(start)) == start


def _damaged(path: Path) -> ProjectError:
    return ProjectError(f"il file protetto è rovinato: {path}")


def _sealed(path: Path) -> sealing.Sealed:
    try:
        return sealing.read(path.read_bytes(), PROTECTED)
    except ValueError:
        raise _damaged(path) from None


def unlock(path: Path | str, password: str) -> sealing.Key:
    """The key that opens the protected copy at `path`; `sealing.WrongPassword` where `password` is not its own."""
    path = Path(path)
    _plain(path)
    return sealing.key_of(password, _sealed(path))


def _unsealed(path: Path, write: bool, key: sealing.Key | None) -> sqlite3.Connection:
    """The protected copy at `path`, in memory. Until it closes, one that writes keeps the other writers waiting."""
    if write and not _writing.acquire(timeout=BUSY_TIMEOUT_S):
        raise ProjectError(f"un'altra modifica del file è in corso: {path}")
    try:
        sealed = _sealed(path)
        if key is None or key.salt != sealed.salt:
            raise Protected(f"il file è protetto da una password: {path}")
        try:
            content = sealing.opened(sealed, key)
        except sealing.WrongPassword:
            raise _damaged(path) from None
        db = sqlite3.connect(":memory:", isolation_level=None, factory=_InMemory)
        db.file, db.key = path, key
        db.deserialize(content)
        db.execute("PRAGMA temp_store=MEMORY")  # SQLite's own temporary files would be in the clear
        if not write:
            db.execute("PRAGMA query_only=ON")
        db.writes = write
        return db
    except BaseException:
        if write:
            _writing.release()
        raise


def open_project(path: Path | str, write: bool = False, key: sealing.Key | None = None) -> sqlite3.Connection:
    """A connection to the project file at `path`, read-only unless `write`, with foreign keys on and untrusted
    schema off (both hold per connection, not in the file), after checking SQLite, identity, version and schema.
    A protected copy opens in memory with its `key` (`unlock`), and is `Protected` without it.
    The schema is read before `trusted_schema` is turned off: reading it runs nothing, and a file whose schema is the
    DDL's has no trigger or view; where this SQLite would refuse the DDL's own JSON CHECKs without trust
    (`untrusted_schema_allowed`), that equality is the guard. The caller closes it."""
    path = Path(path)
    _plain(path)
    if not path.is_file():
        raise ProjectError(f"nessun file di progetto: {path}")
    if sqlite3.sqlite_version_info < SQLITE_MINIMUM:
        raise ProjectError(f"il file di progetto chiede SQLite {'.'.join(map(str, SQLITE_MINIMUM))} o successivo, "
                           f"questo Python ha {sqlite3.sqlite_version}")
    uri = path.resolve().as_uri() + ("?mode=rw" if write else "?mode=ro")
    try:
        if protected(path):
            db = _unsealed(path.resolve(), write, key)
        else:
            db = sqlite3.connect(uri, uri=True, timeout=BUSY_TIMEOUT_S, isolation_level=None)
    except (sqlite3.Error, OSError) as error:
        raise ProjectError(f"non si apre {path}: {error}") from error
    try:
        db.execute("PRAGMA foreign_keys=ON")
        try:
            identity = db.execute("PRAGMA application_id").fetchone()[0]
            version = db.execute("PRAGMA user_version").fetchone()[0]
        except sqlite3.DatabaseError as error:
            raise ProjectError(f"non è un file di progetto di Daodan: {path} ({error})") from error
        if identity != APPLICATION_ID:
            raise ProjectError(f"non è un file di progetto di Daodan: {path} (application_id {identity:#x})")
        if version != FORMAT_VERSION:
            raise ProjectError(f"questo file chiede la versione {version} del formato di Daodan, "
                               f"questa legge la {FORMAT_VERSION}: {path}")
        found = frozenset(db.execute("SELECT type, name, tbl_name, sql FROM sqlite_schema"))
        expected = _expected_schema()
        if found != expected:
            extra = sorted(f"{kind} {name}" for kind, name, _, _ in found - expected)
            missing = sorted(f"{kind} {name}" for kind, name, _, _ in expected - found)
            raise ProjectError(f"lo schema non è quello della versione {FORMAT_VERSION}: {path} "
                               f"(in più: {', '.join(extra) or 'niente'}; diverso o mancante: {', '.join(missing) or 'niente'})")
        if untrusted_schema_allowed():
            db.execute("PRAGMA trusted_schema=OFF")
    except BaseException:
        db.close()
        raise
    return db


def create(path: Path | str, *, name: str | None = None, source: dict | None = None, analysis: dict | None = None,
           rows: list[dict] = (), author: str = "daodan") -> None:
    """A project file of this version at `path`. With `source` and `analysis` it holds the project: snapshot,
    analysis, revision 1 (`analysis`, by `author`) with `rows`, and the one row of `project`, written together in a
    file beside `path` and moved onto it only once checked, or in one transaction into a file at `path` that holds no
    project yet (the network's answers and the commands given before the first analysis, `ensure`); without them, the
    empty schema, where no file is. `source` has the columns of `source_snapshots`; `analysis` has `daodan_version`,
    `config` (an object) and optionally `started_at`."""
    path = Path(path)
    _plain(path)
    if source is None and analysis is None:
        if path.exists():
            raise ProjectError(f"il file esiste già: {path}")
        _initialize(path)
        return
    if source is None or analysis is None or name is None:
        raise ProjectError("un progetto nasce con nome, sorgenti e analisi")
    if path.exists():
        with closing(open_project(path, write=True)) as db:
            _first(db, path, name, source, analysis, rows, author)
        return
    staging = _staging(path)
    try:
        _initialize(staging)
        with closing(open_project(staging, write=True)) as db:
            _first(db, path, name, source, analysis, rows, author)
        os.replace(staging, path)
    finally:
        staging.unlink(missing_ok=True)


def _first(db: sqlite3.Connection, path: Path, name: str, source: dict, analysis: dict, rows, author: str) -> None:
    """Snapshot, analysis, revision 1 with `rows` and the row of `project`, all or nothing, in a file with none."""
    _begin(db)
    try:
        if db.execute("SELECT 1 FROM project").fetchone():
            raise ProjectError(f"il file esiste già: {path}")
        analysis_id = _analysis(db, source, analysis)
        db.execute("INSERT INTO revisions VALUES (1, ?, NULL, ?, 'analysis', ?, ?, ?)",
                   (str(uuid.uuid4()), analysis_id, author, _now(), "prima analisi"))
        db.execute("INSERT INTO project VALUES (1, ?, ?, 1)", (str(uuid.uuid4()), name))
        producers: dict = {}
        for row in sorted(rows, key=lambda row: row["kind"] != "record"):
            _open(db, 1, row, analysis_id, producers)
        check(db, 1)
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise


def ensure(path: Path | str) -> None:
    """A file at `path`, with the schema alone where there is none yet (`create`), which the first analysis fills: what
    is kept beside the revisions (the network's answers, the commands) may come before it. One that another writer made
    meanwhile is no error."""
    if not Path(path).exists():
        try:
            create(path)
        except ProjectError:
            if not Path(path).exists():
                raise


def started(path: Path | str, key: sealing.Key | None = None) -> bool:
    """Whether the file at `path` holds a project: none may be there yet, or one with what is kept beside the revisions alone."""
    if not Path(path).exists():
        return False
    with closing(open_project(path, key=key)) as db:
        return db.execute("SELECT 1 FROM project").fetchone() is not None


def head(db: sqlite3.Connection) -> int:
    found = db.execute("SELECT head_rev FROM project").fetchone()
    if found is None:
        raise ProjectError("il file non ha ancora un progetto")
    return found[0]


def commit(db: sqlite3.Connection, *, expected_head: int, kind: str, author: str, summary: str,
           analysis_id: int | None = None, source: dict | None = None, analysis: dict | None = None,
           opened: list[dict] = (), closed: list[str] = (), edits: list[dict] = (), conflicts: list[dict] = (),
           resolved: list[int] = ()) -> int:
    """Write one revision after `expected_head`, all or nothing, and return its number. In one `BEGIN IMMEDIATE`
    transaction: the head is compared with `expected_head`, the revision is inserted on the analysis it names
    (`analysis_id`; a new one from `source` and `analysis`; else the head's, as a manual edit inherits it), the open
    versions of `closed` (object ids) end, the `opened` rows begin, the `edits` (`{object_id, field_path, action,
    base_rev, base, value}`, and `value_of` on a `confirm` of a value set by hand) and the `conflicts` (`{edit_id, incoming, provenance, evidence}`, their provenance
    `incoming`'s with the analysis) are recorded, the `resolved` conflicts get this revision, the resulting
    state is checked (`check`) and the head moves. Any error rolls everything back."""
    if kind not in REVISION_KINDS:
        raise ProjectError(f"tipo di revisione sconosciuto: {kind}")
    _begin(db)
    try:
        current = head(db)
        if current != expected_head:
            raise ProjectError(f"la testa è cambiata, rileggi: attesa {expected_head}, trovata {current}")
        if (kind == "analysis" and analysis is not None and not (opened or closed or edits or conflicts or resolved)
                and _same_run(db, current, source, analysis, author)):
            db.execute("COMMIT")
            return current
        if analysis is not None:
            analysis_id = _analysis(db, source, analysis)
        elif analysis_id is None:
            analysis_id = db.execute("SELECT analysis_id FROM revisions WHERE rev = ?", (current,)).fetchone()[0]
        rev = current + 1
        db.execute("INSERT INTO revisions VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   (rev, str(uuid.uuid4()), current, analysis_id, kind, author, _now(), summary))
        for object_id in closed:
            if db.execute("UPDATE versions SET until_rev = ? WHERE object_id = ? AND until_rev IS NULL",
                          (rev, object_id)).rowcount != 1:
                raise ProjectError(f"nessuna versione aperta da chiudere: {object_id}")
        producers: dict = {}
        # A new artifact can cite the record created in this very transaction.
        for row in sorted(opened, key=lambda row: row["kind"] != "record"):
            _open(db, rev, row, analysis_id, producers)
        try:
            for item in edits:
                db.execute("INSERT INTO manual_edits (rev, base_rev, object_id, field_path, action, base_json, value_json,"
                           " value_of) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                           (rev, item["base_rev"], item["object_id"], item["field_path"], item["action"],
                            json.dumps(item["base"]), json.dumps(item["value"]), item.get("value_of")))
            for item in conflicts:
                provenance = {"analysis": analysis_id, **item["provenance"]}
                conflict = db.execute("INSERT INTO conflicts (detected_rev, edit_id, incoming_json, incoming_provenance)"
                                      " VALUES (?, ?, ?, ?)", (rev, item["edit_id"], json.dumps(item["incoming"]),
                                                               json.dumps(provenance, sort_keys=True))).lastrowid
                for evidence in item.get("evidence", ()):
                    db.execute("INSERT INTO conflict_evidence VALUES (?, ?)", (conflict, _evidence(db, analysis_id, evidence)))
        except sqlite3.IntegrityError as error:
            raise ProjectError(f"modifica o conflitto non validi: {error}") from error
        for conflict in resolved:
            if db.execute("UPDATE conflicts SET resolved_rev = ? WHERE conflict_id = ? AND resolved_rev IS NULL",
                          (rev, conflict)).rowcount != 1:
                raise ProjectError(f"nessun conflitto aperto {conflict}")
        db.execute("UPDATE project SET head_rev = ?", (rev,))
        check(db, rev)
        db.execute("COMMIT")
        return rev
    except BaseException:
        db.execute("ROLLBACK")
        raise


def _begin(db: sqlite3.Connection) -> None:
    """A write transaction whose foreign keys are checked at its end (`check`), so rows may name each other in any
    order; the pragma ends with the transaction."""
    db.execute("BEGIN IMMEDIATE")
    db.execute("PRAGMA defer_foreign_keys=ON")


def _same_run(db, rev, source, analysis, author):
    """Recognize only a repeated publication with a full source inventory, under the head lock."""
    config = analysis.get("config")
    if not source or not source.get("tree_sha256") or not isinstance(config, dict) or not config.get("run_id"):
        return False
    if set(source) - set(SOURCE) or source_of(db) != {key: source.get(key) for key in SOURCE}:
        return False
    previous = db.execute(
        "SELECT a.daodan_version, a.config_json, a.started_at FROM revisions r JOIN analyses a USING (analysis_id)"
        " WHERE r.rev = ? AND r.kind = 'analysis' AND r.author = ?", (rev, author)).fetchone()
    return bool(previous and previous[0] == analysis["daodan_version"]
                and previous[1] == json.dumps(config, sort_keys=True)
                and (not analysis.get("started_at") or previous[2] == analysis["started_at"]))


def _analysis(db: sqlite3.Connection, source: dict, analysis: dict) -> int:
    """The analysis row of `analysis` on the snapshot `source`, which an equal snapshot already written serves."""
    unknown = set(source) - set(SOURCE)
    if unknown:
        raise ProjectError(f"campi sconosciuti delle sorgenti: {sorted(unknown)}")
    values = [source.get(column) for column in SOURCE]
    found = db.execute("SELECT source_id FROM source_snapshots WHERE "
                       + " AND ".join(f"{column} IS ?" for column in SOURCE), values).fetchone()
    try:
        source_id = found[0] if found else db.execute(
            f"INSERT INTO source_snapshots ({', '.join(SOURCE)}) VALUES ({', '.join('?' * len(SOURCE))})", values).lastrowid
        return db.execute("INSERT INTO analyses (source_id, daodan_version, config_json, started_at) VALUES (?, ?, ?, ?)",
                          (source_id, analysis["daodan_version"], json.dumps(analysis.get("config", {}), sort_keys=True),
                           analysis.get("started_at") or _now())).lastrowid
    except sqlite3.IntegrityError as error:
        raise ProjectError(f"sorgenti o analisi non valide: {error}") from error


def _evidence(db: sqlite3.Connection, analysis_id: int, item: dict) -> int:
    if item.get("kind") == "artifact":
        version, target = item.get("record_version"), item.get("record_id")
        record = db.execute(
            "SELECT version_id, kind, payload_json FROM versions JOIN technical_records USING (version_id)"
            " WHERE until_rev IS NULL AND (object_id = ? OR (? IS NULL AND version_id = ?))",
            (target, target, version)).fetchone()
        if not record or (version is not None and (type(version) is not int or record[0] != version)):
            raise ProjectError("evidenza senza una versione attiva del record")
        try:
            payload = json.loads(record[2])
            if record[1] == "zap":
                from daodan.core import passive
                value = passive.alert(payload, item["locator"])
            else:
                value = JsonPointer(item["locator"]).resolve(payload)
            if not isinstance(value, dict):
                raise ProjectError("evidenza con riferimento non valido")
        except (JsonPointerException, KeyError, TypeError, AttributeError) as error:
            raise ProjectError("evidenza con riferimento non valido") from error
        item = {**item, "record_version": record[0]}
    elif item.get("record_version") is not None or item.get("record_id") is not None:
        raise ProjectError("solo un'evidenza artifact può citare un record")
    return db.execute(f"INSERT INTO evidence (analysis_id, {', '.join(EVIDENCE)}) VALUES (?{', ?' * len(EVIDENCE)})",
                      [analysis_id] + [item.get(column) for column in EVIDENCE]).lastrowid


def _version_producer(row: dict) -> dict:
    """The producer inherited by every field without its own source. The origin stays on the row."""
    details = row.get("version_producer", {})
    if not isinstance(details, dict) or set(details) - set(PRODUCER_FIELDS[1:]):
        raise ProjectError(f"produttore di versione non valido: {details!r}")
    return {"origin": row.get("provenance") or "analysis", **{k: v for k, v in details.items() if v}}



def _producer(db: sqlite3.Connection, producer: dict, known: dict) -> int:
    """The row of `producers` that says `producer` (`{origin}` with `producer`, `version` and `model` where known),
    written once however many fields name it; `known` remembers the ids found during one write."""
    if not isinstance(producer, dict) or set(producer) - set(PRODUCER_FIELDS):
        raise ProjectError(f"produttore non valido: {producer!r}")
    values = [producer.get(column) or "" for column in PRODUCER_FIELDS]
    if not all(isinstance(value, str) for value in values):
        raise ProjectError(f"produttore non valido: {producer!r}")
    if (found := known.get(tuple(values))) is not None:
        return found
    db.execute(f"INSERT INTO producers ({', '.join(PRODUCER_FIELDS)}) VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING", values)
    known[tuple(values)] = db.execute("SELECT producer_id FROM producers WHERE "
                                      + " AND ".join(f"{column} = ?" for column in PRODUCER_FIELDS), values).fetchone()[0]
    return known[tuple(values)]


def _open(db: sqlite3.Connection, rev: int, row: dict, analysis_id: int, producers: dict) -> int:
    """Open a version of `row` at `rev`: its object (new, or of the same kind), the version, the row of its kind's
    table, its evidence, the producers of its fields (`sources`) and the rows it owns. The version id."""
    kind, object_id = row["kind"], row["id"]
    if kind not in TABLES:
        raise ProjectError(f"tipo di oggetto sconosciuto: {kind}")
    fields = row["fields"]
    unknown = set(fields) - set(COLUMNS[kind])
    if unknown:
        raise ProjectError(f"campi sconosciuti per {kind} {object_id}: {sorted(unknown)}")
    try:
        db.execute("INSERT INTO objects VALUES (?, ?) ON CONFLICT (object_id) DO NOTHING", (object_id, kind))
        stored = db.execute("SELECT kind FROM objects WHERE object_id = ?", (object_id,)).fetchone()[0]
        if stored != kind:
            raise ProjectError(f"l'oggetto {object_id} è un {stored}, non un {kind}")
        version = db.execute("INSERT INTO versions (object_id, from_rev, producer_id) VALUES (?, ?, ?)", (
            object_id, rev, _producer(db, _version_producer(row), producers))).lastrowid
        columns = ["version_id"] + [JSON_COLUMNS.get(column, column) for column in COLUMNS[kind]]
        values = [version] + [json.dumps(fields.get(column, {} if column == "attributes" else None), sort_keys=True)
                              if column in JSON_COLUMNS else fields.get(column) for column in COLUMNS[kind]]
        db.execute(f"INSERT INTO {TABLES[kind]} ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})", values)
        for item in row.get("evidence", ()):
            db.execute("INSERT INTO version_evidence VALUES (?, ?)", (version, _evidence(db, analysis_id, item)))
        for field, producer in sorted((row.get("sources") or {}).items()):
            db.execute("INSERT INTO version_fields VALUES (?, ?, ?)", (version, field, _producer(db, producer, producers)))
        roles: dict[str, int] = {}
        for item in row.get("endpoints", ()):
            ordinal = roles[item["role"]] = roles.get(item["role"], -1) + 1
            db.execute("INSERT INTO variant_endpoints VALUES (?, ?, ?, ?, ?)",
                       (version, item["role"], ordinal, item["node_id"], item.get("description")))
        for ordinal, edge in enumerate(row.get("edges", ())):
            db.execute("INSERT INTO step_edges VALUES (?, ?, ?)", (version, ordinal, edge))
        for ordinal, item in enumerate(row.get("transitions", ())):
            db.execute("INSERT INTO step_transitions VALUES (?, ?, ?, ?)",
                       (version, ordinal, item["to_step_id"], item.get("condition")))
    except sqlite3.IntegrityError as error:
        raise ProjectError(f"{kind} {object_id} non valido: {error}") from error
    return version


# ---------------------------------------------------------------------------------------------------------------
# Integrity of a revision (`docs/specs/project-file.md`, «Integrity at save»), as queries on the state it leaves

_ACTIVE = ("WITH active AS (SELECT v.version_id, v.object_id, o.kind FROM versions AS v JOIN objects AS o USING (object_id)"
           " WHERE v.from_rev <= :rev AND (v.until_rev IS NULL OR :rev < v.until_rev)),"
           " live_nodes AS (SELECT object_id FROM active WHERE kind = 'node') ")


def _checks():
    """(cause, query): each query lists the object ids that break the cause at revision `:rev`."""
    yield "la testa non è l'ultima revisione", "SELECT 'project' FROM project WHERE head_rev <> (SELECT max(rev) FROM revisions)"
    yield ("un'evidenza cita un record non attivo",
           _ACTIVE + "SELECT a.object_id FROM active a JOIN version_evidence ve USING (version_id)"
                     " JOIN evidence e USING (evidence_id) WHERE e.record_version IS NOT NULL AND"
                     " e.record_version NOT IN (SELECT version_id FROM active WHERE kind = 'record')")
    yield ("due intervalli di validità dello stesso oggetto si sovrappongono",
           "SELECT a.object_id FROM versions AS a JOIN versions AS b ON a.object_id = b.object_id AND a.version_id < b.version_id"
           " WHERE a.from_rev < coalesce(b.until_rev, 9e18) AND b.from_rev < coalesce(a.until_rev, 9e18)")
    yield ("una conferma nomina una modifica che non è un `set` precedente dello stesso campo",
           "SELECT c.object_id FROM manual_edits AS c JOIN manual_edits AS s ON s.edit_id = c.value_of"
           " WHERE s.action <> 'set' OR s.object_id <> c.object_id OR s.field_path <> c.field_path OR s.rev >= c.rev"
           " OR s.value_json <> c.value_json")
    for kind, table in TABLES.items():
        yield (f"una versione di un oggetto {kind} senza la sua riga in {table}",
               f"SELECT v.object_id FROM versions AS v JOIN objects AS o USING (object_id)"
               f" WHERE o.kind = '{kind}' AND v.version_id NOT IN (SELECT version_id FROM {table})")
        yield (f"una riga di {table} per un oggetto che non è {kind}",
               f"SELECT v.object_id FROM {table} AS t JOIN versions AS v USING (version_id) JOIN objects AS o USING (object_id)"
               f" WHERE o.kind <> '{kind}'")
    yield ("il padre non è un nodo attivo",
           _ACTIVE + "SELECT a.object_id FROM active AS a JOIN nodes AS n USING (version_id)"
                     " WHERE n.parent_id IS NOT NULL AND n.parent_id NOT IN live_nodes")
    yield ("la gerarchia dei padri ha un ciclo",
           _ACTIVE + ", tree AS (SELECT a.object_id, n.parent_id FROM active AS a JOIN nodes AS n USING (version_id)),"
                     " up (start, node) AS (SELECT object_id, parent_id FROM tree WHERE parent_id IS NOT NULL"
                     " UNION SELECT up.start, tree.parent_id FROM up JOIN tree ON tree.object_id = up.node"
                     " WHERE tree.parent_id IS NOT NULL)"
                     " SELECT start FROM up WHERE node = start")
    yield ("un estremo dell'arco non è un nodo attivo",
           _ACTIVE + "SELECT a.object_id FROM active AS a JOIN edges AS e USING (version_id)"
                     " WHERE e.source_id NOT IN live_nodes OR e.target_id NOT IN live_nodes")
    yield ("un ingresso o un esito della variante non è un nodo attivo",
           _ACTIVE + "SELECT a.object_id FROM active AS a JOIN variant_endpoints AS p ON p.variant_version = a.version_id"
                     " WHERE p.node_id NOT IN live_nodes")
    yield ("la funzionalità del flusso non è un nodo attivo",
           _ACTIVE + "SELECT a.object_id FROM active AS a JOIN flows AS f USING (version_id)"
                     " WHERE f.feature_id IS NOT NULL AND f.feature_id NOT IN live_nodes")
    yield ("la variante non appartiene a un flusso attivo",
           _ACTIVE + "SELECT a.object_id FROM active AS a JOIN variants AS v USING (version_id)"
                     " WHERE v.flow_id NOT IN (SELECT object_id FROM active WHERE kind = 'flow')")
    yield ("il passo non appartiene a una variante attiva",
           _ACTIVE + "SELECT a.object_id FROM active AS a JOIN steps AS s USING (version_id)"
                     " WHERE s.variant_id NOT IN (SELECT object_id FROM active WHERE kind = 'variant')")
    yield ("un arco del passo non è attivo per il profilo della sua variante",
           _ACTIVE + "SELECT a.object_id FROM active AS a JOIN steps AS s USING (version_id)"
                     " JOIN step_edges AS se ON se.step_version = a.version_id"
                     " JOIN active AS va ON va.object_id = s.variant_id JOIN variants AS v ON v.version_id = va.version_id"
                     " WHERE NOT EXISTS (SELECT 1 FROM active AS ea JOIN edges AS e ON e.version_id = ea.version_id"
                     " WHERE ea.object_id = se.edge_id AND (e.profile IS NULL OR e.profile IS v.profile))")
    yield ("una transizione va a un passo che non è della stessa variante",
           _ACTIVE + "SELECT a.object_id FROM active AS a JOIN steps AS s USING (version_id)"
                     " JOIN step_transitions AS t ON t.from_step_version = a.version_id"
                     " WHERE NOT EXISTS (SELECT 1 FROM active AS ta JOIN steps AS other ON other.version_id = ta.version_id"
                     " WHERE ta.object_id = t.to_step_id AND other.variant_id = s.variant_id)")


def check(db: sqlite3.Connection, rev: int) -> None:
    """ProjectError with every cause the state at `rev` breaks, and the objects that break it; first the foreign
    keys."""
    dangling = sorted({f"{table} {rowid} -> {parent}" for table, rowid, parent, _ in db.execute("PRAGMA foreign_key_check")})
    if dangling:
        raise ProjectError(f"la revisione {rev} cita oggetti che non esistono: {', '.join(dangling[:5])}")
    problems = []
    for cause, query in _checks():
        found = sorted({item for (item,) in db.execute(query, {"rev": rev})})
        if found:
            problems.append(f"{cause}: {', '.join(found[:5])}" + (f" e altri {len(found) - 5}" if len(found) > 5 else ""))
    if problems:
        raise ProjectError(f"la revisione {rev} non è coerente: " + "; ".join(problems))


# ---------------------------------------------------------------------------------------------------------------
# Reading


def state(db: sqlite3.Connection, rev: int | None = None, only=None) -> dict[str, dict]:
    """The objects active at `rev` (the head if None), by id, as rows with their `version_id` and the producers of
    their fields (`sources`, field -> `{origin, producer, version, model}` without what is not recorded); with
    `only`, just those object ids."""
    rev = head(db) if rev is None else rev
    rows: dict[str, dict] = {}
    by_version: dict[int, dict] = {}
    for kind, table in TABLES.items():
        columns = [JSON_COLUMNS.get(column, column) for column in COLUMNS[kind]]
        query = (f"SELECT v.object_id, v.version_id, p.origin, p.producer, p.version, p.model, {', '.join('t.' + column for column in columns)}"
                 f" FROM versions AS v JOIN producers AS p USING (producer_id) JOIN {table} AS t USING (version_id)"
                 f" WHERE v.from_rev <= ? AND (v.until_rev IS NULL OR ? < v.until_rev)")
        chosen = sorted(set(only)) if only is not None else None
        chunks = ([chosen[start:start + 500] for start in range(0, len(chosen), 500)]
                  if chosen is not None else [None])
        for chunk in chunks:
            if chunk is not None and not chunk:
                continue
            sql = query + (f" AND v.object_id IN ({', '.join('?' * len(chunk))})" if chunk is not None else "")
            params = (rev, rev, *(chunk or ()))
            for object_id, version, provenance, producer, producer_version, model, *values in db.execute(sql, params):
                fields = {column: json.loads(value) if column in JSON_COLUMNS else value
                          for column, value in zip(COLUMNS[kind], values)}
                row = {"id": object_id, "kind": kind, "provenance": provenance, "version_id": version, "fields": fields,
                       "evidence": [], "sources": {}}
                if producer or producer_version or model:
                    details = zip(PRODUCER_FIELDS[1:], (producer, producer_version, model))
                    row["version_producer"] = {key: value for key, value in details if value}
                if kind == "variant":
                    row["endpoints"] = []
                if kind == "step":
                    row["edges"], row["transitions"] = [], []
                rows[object_id] = by_version[version] = row
    versions = sorted(by_version)
    for chunk in (versions[start:start + 500] for start in range(0, len(versions), 500)):
        marks = ", ".join("?" * len(chunk))
        for version, *values in db.execute(
                f"SELECT ve.version_id, {', '.join('e.' + column for column in EVIDENCE)} FROM version_evidence AS ve"
                f" JOIN evidence AS e USING (evidence_id) WHERE ve.version_id IN ({marks}) ORDER BY e.evidence_id", chunk):
            item = dict(zip(EVIDENCE, values))
            if item["record_version"] is None:
                del item["record_version"]
            by_version[version]["evidence"].append(item)
        for version, field, *values in db.execute(
                f"SELECT f.version_id, f.field, {', '.join('p.' + column for column in PRODUCER_FIELDS)} FROM version_fields AS f"
                f" JOIN producers AS p USING (producer_id) WHERE f.version_id IN ({marks})", chunk):
            by_version[version]["sources"][field] = {column: value for column, value in zip(PRODUCER_FIELDS, values) if value}
        for version, role, node_id, description in db.execute(
                f"SELECT variant_version, role, node_id, description FROM variant_endpoints"
                f" WHERE variant_version IN ({marks}) ORDER BY variant_version, role, ordinal", chunk):
            by_version[version]["endpoints"].append({"role": role, "node_id": node_id, "description": description})
        for version, edge in db.execute(f"SELECT step_version, edge_id FROM step_edges WHERE step_version IN ({marks})"
                                        f" ORDER BY step_version, ordinal", chunk):
            by_version[version]["edges"].append(edge)
        for version, target, condition in db.execute(
                f"SELECT from_step_version, to_step_id, condition FROM step_transitions"
                f" WHERE from_step_version IN ({marks}) ORDER BY from_step_version, ordinal", chunk):
            by_version[version]["transitions"].append({"to_step_id": target, "condition": condition})
    return rows


# ---------------------------------------------------------------------------------------------------------------
# A new analysis and the identity proposals


def _content(row: dict) -> str:
    """What a version says, for comparing an incoming row with the active one: provenance, fields, the producers of
    its fields and the rows it owns, with every optional column filled. A producer that changes under an equal value
    is a change."""
    return json.dumps({"kind": row["kind"], "producer": _version_producer(row), "fields": row["fields"],
                       "sources": {field: [producer.get(column) or "" for column in PRODUCER_FIELDS]
                                   for field, producer in (row.get("sources") or {}).items()},
                       "evidence": sorted(json.dumps({column: item.get(column) for column in EVIDENCE}, sort_keys=True)
                                          for item in row.get("evidence", ())),
                       "endpoints": [{"role": item["role"], "node_id": item["node_id"], "description": item.get("description")}
                                     for item in row.get("endpoints", ())],
                       "edges": list(row.get("edges", ())),
                       "transitions": [{"to_step_id": item["to_step_id"], "condition": item.get("condition")}
                                       for item in row.get("transitions", ())]}, sort_keys=True, default=str)


def _delta(before: dict[str, dict], rows: list[dict]) -> tuple[list[dict], list[str]]:
    """(opened, closed) that take the state `before` to `rows`: a row new or changed opens, an active object changed
    or missing from `rows` closes."""
    incoming = {row["id"]: row for row in rows}
    if len(incoming) != len(rows):
        raise ProjectError("due righe con lo stesso oggetto")
    # Retain an unchanged citation. A changed record must reopen its citing rows
    # even when the JSON pointer and the node's other fields stay the same.
    retained = {}
    for row in rows:
        for item in row.get("evidence", ()):
            target = item.get("record_id")
            if target and target in before and target in incoming:
                if target not in retained:
                    retained[target] = _content(before[target]) == _content(incoming[target])
                if retained[target]:
                    item.setdefault("record_version", before[target]["version_id"])
    changed = [row for object_id, row in incoming.items()
               if object_id not in before or _content(before[object_id]) != _content(row)]
    closed = [object_id for object_id in before if object_id not in incoming]
    return changed, closed + [row["id"] for row in changed if row["id"] in before]


def analyse(db: sqlite3.Connection, *, rows: list[dict], hashes: dict[str, str], source: dict, analysis: dict,
            author: str, unread=(), summary: str = "rianalisi") -> int:
    """Record a new analysis of the project as a revision `analysis`: its rows (`project_rows.from_envelope`, by
    key) reconciled with the head (`project_rows.reconcile`), the choices made by hand merged on them with the
    conflicts they raise (`_merge`), and the difference written. The revision number."""
    from daodan.core import project_rows  # it reads this module's rows: imported here, not at the top
    current = head(db)
    before = state(db, current)
    incoming, conflicts = _merge_all(db, current, before, project_rows.reconcile(db, current, rows, hashes, unread))
    opened, closed = _delta(before, incoming)
    return commit(db, expected_head=current, kind="analysis", author=author, summary=summary, source=source,
                  analysis=analysis, opened=opened, closed=closed, conflicts=conflicts)


def changes(db: sqlite3.Connection, before: int, after: int) -> dict[str, list[str]]:
    """The diff between two revisions, by object id: `added` (active only at `after`), `removed` (only at `before`)
    and `changed` (active at both, in another version)."""
    active = "SELECT object_id, version_id FROM versions WHERE from_rev <= {0} AND (until_rev IS NULL OR {0} < until_rev)"
    query = (f"WITH a AS ({active.format(':a')}), b AS ({active.format(':b')})"
             " SELECT a.object_id, a.version_id, b.version_id FROM a LEFT JOIN b USING (object_id)"
             " WHERE a.version_id IS NOT b.version_id"
             " UNION ALL SELECT b.object_id, NULL, b.version_id FROM b WHERE b.object_id NOT IN (SELECT object_id FROM a)")
    out = {"added": [], "removed": [], "changed": []}
    for object_id, old, new in db.execute(query, {"a": before, "b": after}):
        out["added" if old is None else "removed" if new is None else "changed"].append(object_id)
    return {key: sorted(value) for key, value in out.items()}


def confirm(db: sqlite3.Connection, match: str, same: str | None, *, author: str) -> int:
    """Settle the `identity_match` proposal `match` in a revision `resolution` by `author`: with `same`, one of its
    candidates, the new node takes that original id back (`_join`); with None they are distinct and the new id
    stays. The proposal and its gap end either way. The revision number."""
    current = head(db)
    now = state(db, current)
    record = now.get(match)
    if record is None or record["kind"] != "record" or record["fields"]["kind"] != "identity_match":
        raise ProjectError(f"nessuna proposta di corrispondenza aperta: {match}")
    proposal = record["fields"]["payload"]
    closed = [match] + [row["id"] for row in now.values() if row["kind"] == "gap" and row["fields"]["subject_id"] == match]
    opened, raised, resolved = [], [], []
    if same is not None:
        if same not in proposal["candidates"]:
            raise ProjectError(f"{same} non è un candidato di {match}")
        opened, raised, resolved = _join(db, current, now, proposal["new"], same, closed)
    summary = f"conferma: {proposal['keys']['new']} è " + (proposal["keys"]["candidates"][proposal["candidates"].index(same)]
                                                          if same is not None else "un oggetto nuovo")
    return commit(db, expected_head=current, kind="resolution", author=author, summary=summary,
                  opened=opened, closed=closed, conflicts=raised, resolved=resolved)


def pair(db: sqlite3.Connection, new: str, same: str, *, author: str) -> int:
    """The person says that the node `new` is the node `same` of an earlier revision, in a revision `resolution` by
    `author`: a file renamed with changes, which no digest pairs (Git's similarity has no part, decision 7 of `T2.E`)
    and whose edited original the analysis left with a conflict `removed`, or one no edit held. `new` takes the id
    `same` back as a confirmed proposal does (`_join`). The revision number."""
    current = head(db)
    now = state(db, current)
    if now.get(new, {}).get("kind") != "node":
        raise ProjectError(f"nessun nodo attivo {new}")
    known = db.execute("SELECT kind FROM objects WHERE object_id = ?", (same,)).fetchone()
    if known != ("node",) or same == new:
        raise ProjectError(f"{same} non è un altro nodo del progetto")
    closed: list[str] = []
    opened, raised, resolved = _join(db, current, now, new, same, closed)
    keys = [key_of(now[new]), key_of(now[same]) if same in now else same]
    return commit(db, expected_head=current, kind="resolution", author=author, summary=f"conferma: {keys[0]} è {keys[1]}",
                  opened=opened, closed=closed, conflicts=raised, resolved=resolved)


def _join(db: sqlite3.Connection, current: int, now: dict[str, dict], provisional: str, same: str,
          closed: list[str]) -> tuple[list[dict], list[dict], list[int]]:
    """(opened, conflicts, resolved) by which the node `provisional` takes the original id `same` back at the head
    `current`, adding to `closed`: the provisional identity ends, every active row that pointed at it points at the
    original, and the choices kept on the original apply to it (a value they disagree with is a conflict). An
    original the analysis had left active for its choices ends too, with its conflicts `removed`, now settled."""
    if provisional not in now:
        raise ProjectError(f"l'identità provvisoria non è più attiva: {provisional}")
    swap = {provisional: same}

    def moved(value):
        return swap.get(value, value)

    resolved = taken_away(db).get(same, [])
    pending = {edit: value for edit, value in _open_conflicts(db, current).items()}
    for conflict in resolved:
        (edit,) = db.execute("SELECT edit_id FROM conflicts WHERE conflict_id = ?", (conflict,)).fetchone()
        pending.pop(edit, None)
    reopened, raised = _merge({**now[provisional], "id": same, "provenance": "resolution"}, _edits(db, current, {same}), pending,
                             now.get(same))
    opened = [reopened]
    closed.append(provisional)
    if same in now:
        closed.append(same)
    for row in now.values():
        if row["id"] in closed:
            continue
        replaced = {**row, "fields": {**row["fields"], **{name: moved(row["fields"].get(name)) for name in REFERENCES[row["kind"]]}}}
        if "endpoints" in row:
            replaced["endpoints"] = [{**item, "node_id": moved(item["node_id"])} for item in row["endpoints"]]
        if "edges" in row:
            replaced["edges"] = [moved(item) for item in row["edges"]]
        if "transitions" in row:
            replaced["transitions"] = [{**item, "to_step_id": moved(item["to_step_id"])} for item in row["transitions"]]
        if _content(replaced) != _content(row):
            opened.append(replaced)
            closed.append(row["id"])
    return opened, raised, resolved


def keep_needed(before: dict[str, dict], rows: list[dict], kept: list[dict]) -> list[dict]:
    """`rows` with the rows of `kept` (active rows of `before`) and, transitively, the active rows they point at
    that `rows` lacks: a row that stays keeps its parent, its ends, its flow and its steps' edges."""
    out = list(rows)
    present = {row["id"] for row in out}
    kept = list(kept)
    while kept:
        row = kept.pop()
        if row["id"] in present:
            continue
        present.add(row["id"])
        out.append(row)
        pointed = [row["fields"].get(name) for name in REFERENCES[row["kind"]]] + list(row.get("edges", ())) + \
            [item["node_id"] for item in row.get("endpoints", ())] + [item["to_step_id"] for item in row.get("transitions", ())]
        kept += [before[item] for item in pointed if item in before and item not in present]
    return out


# ---------------------------------------------------------------------------------------------------------------
# Manual edits, their merge at the next analysis and the resolution of conflicts (`docs/specs/project-file.md`, «Manual edits and conflicts»)

ABSENT = object()  # the value of an edit that removes its field
_ABSENT = {"present": False}
KEEP = ("manual", "incoming", "analysis")


def _present(value) -> dict:
    return {"present": True, "value": value}


def _lookup(document: dict, pointer: str) -> dict:
    """The field at the JSON Pointer `pointer` of `document` as `{"present": …, "value": …}`."""
    if pointer == "":
        return _present(document)
    try:
        return _present(resolve_pointer(document, pointer))
    except JsonPointerException:
        return _ABSENT


def _put(document: dict, pointer: str, value: dict) -> dict:
    """A copy of `document` with the field at `pointer` set to `value` (`{"present": …}`), or removed. A field is
    a whole object or list: a pointer into a list names no element after a reorder, so it is refused."""
    if pointer == "":
        raise ProjectError("l'oggetto intero non si modifica a mano: si modifica un suo campo")
    parts = JsonPointer(pointer).parts
    if len(parts) == 1 and not value["present"]:
        raise ProjectError(f"un campo della tabella non si toglie, si imposta: {pointer}")
    try:
        container = resolve_pointer(document, JsonPointer.from_parts(parts[:-1]).path)
    except JsonPointerException as error:
        raise ProjectError(f"il campo {pointer} non c'è: {error}") from error
    if not isinstance(container, dict):
        raise ProjectError(f"un elenco si modifica intero, non per indice: {pointer}")
    if value["present"]:
        return set_pointer(document, pointer, value["value"], inplace=False)
    copy = json.loads(json.dumps(document))
    resolve_pointer(copy, JsonPointer.from_parts(parts[:-1]).path).pop(parts[-1], None)
    return copy


def read(db: sqlite3.Connection, object_id: str, rev: int | None = None) -> dict | None:
    """The object as an edit's JSON Pointer reads it at `rev` (the head if None): the columns of its table, with
    `attributes` (or `payload`) as JSON. None when it is not active."""
    found = state(db, rev, [object_id]).get(object_id)
    return None if found is None else found["fields"]


def _edits(db: sqlite3.Connection, rev: int, object_ids=None) -> list[dict]:
    """The last edit of each field up to `rev`, when it is a `set` or a `confirm`: the choices that hold. `author`
    is who wrote the value by hand: the author of the `set`, or of the `set` a `confirm` names (`set_id`), None when
    the confirmed value is the analysis's. `confirmed_by` is the author of a `confirm`, else None: a confirmation
    never takes the place of who wrote the value."""
    query = ("SELECT e.edit_id, e.rev, e.object_id, e.field_path, e.action, e.base_json, e.value_json, e.value_of,"
             " r.author, (SELECT author FROM revisions JOIN manual_edits AS s USING (rev) WHERE s.edit_id = e.value_of)"
             " FROM manual_edits AS e JOIN revisions AS r USING (rev)"
             " WHERE e.action IN ('set', 'confirm') AND e.rev = (SELECT max(rev) FROM manual_edits"
             " WHERE object_id = e.object_id AND field_path = e.field_path AND rev <= :rev)")
    values = {"rev": rev}
    if object_ids is not None:  # the index `edits_by_field` starts with the object: one field never reads every edit
        query += " AND e.object_id IN (SELECT value FROM json_each(:objects))"
        values["objects"] = json.dumps(sorted(object_ids))
    return [{"edit_id": edit, "rev": number, "object_id": object_id, "field_path": path, "action": action,
             "base": json.loads(base), "value": json.loads(value),
             "set_id": edit if action == "set" else value_of,
             "author": author if action == "set" else writer,
             "confirmed_by": author if action == "confirm" else None}
             for edit, number, object_id, path, action, base, value, value_of, author, writer
             in db.execute(query + " ORDER BY e.edit_id", values)]


def _choice(db: sqlite3.Connection, rev: int, object_id: str, field_path: str) -> dict | None:
    """The choice that holds on the field at `rev`, or None."""
    found = [item for item in _edits(db, rev, {object_id}) if item["field_path"] == field_path]
    return found[0] if found else None


def _open_conflicts(db: sqlite3.Connection, rev: int) -> dict[int, dict]:
    return {edit: json.loads(incoming) for edit, incoming in db.execute(
        "SELECT edit_id, incoming_json FROM conflicts WHERE detected_rev <= ? AND (resolved_rev IS NULL OR ? < resolved_rev)",
        (rev, rev))}


def taken_away(db: sqlite3.Connection) -> dict[str, list[int]]:
    """Object id -> its open conflicts, for the objects an analysis no longer found and that stay for a person's
    choices (`_merge_all`)."""
    out: dict[str, list[int]] = {}
    for conflict, object_id, provenance in db.execute(
            "SELECT c.conflict_id, e.object_id, c.incoming_provenance FROM conflicts AS c JOIN manual_edits AS e USING (edit_id)"
            " WHERE c.resolved_rev IS NULL"):
        if json.loads(provenance).get("object") == "removed":
            out.setdefault(object_id, []).append(conflict)
    return out


def _field_key(pointer: str) -> str:
    """The map exposes top-level attributes alongside the other fields of the object."""
    parts = JsonPointer(pointer).parts
    if len(parts) == 1 or (len(parts) == 2 and parts[0] == "attributes"):
        return parts[-1]
    return pointer


def _source(sources: dict, pointer: str) -> dict | None:
    """Who produced the field at `pointer` as a version's `sources` name it: the field itself, or the field it is
    inside (`/payload/purpose` of a record has the producer of `payload`)."""
    return sources.get(_field_key(pointer)) or sources.get((JsonPointer(pointer).parts or [""])[0])


def incoming(edit: dict, version: dict) -> tuple[dict, dict]:
    """The value an analysis brings for the field of `edit` in `version` (the incoming row) and its provenance: who
    owns a manual edit, in one place (`docs/specs/project-file.md`, «Manual edits and conflicts»; [deciso, su delega, provvisorio], `T2.E.7`). The `.daodan`
    is the one place the app writes an edit, and Daodan never writes the project's files: `codebase-modules.json`
    and `codebase-system-map.json` stay inputs of the analysis, so a declared value (provenance `declared`) arrives
    as every other value of the analysis does, and its change under an edit is a conflict, never a silent
    precedence. Another answer of the owner changes this function, its test and the sentence of the spec."""
    fields = version["fields"]
    producer = _source(version.get("sources") or {}, edit["field_path"])
    if producer or version.get("version_producer"):
        return _lookup(fields, edit["field_path"]), producer or _version_producer(version)
    return _lookup(fields, edit["field_path"]), {
        "origin": version.get("provenance") or "analysis",
        "producer": ((fields.get("attributes") or {}).get("identity") or {}).get("producer")}


def _merge(row: dict, edits: list[dict], pending: dict[int, dict], before: dict | None = None) -> tuple[dict, list[dict]]:
    """`row` as the analysis brings it with the choices of `edits` on it, and the conflicts it raises: an incoming
    value (`incoming`) equal to the edit's base or to its choice keeps the choice; another one keeps it too and is a
    conflict, unless the same value is already one that is open (`pending`, edit id -> incoming). A field that keeps
    its choice over another incoming value keeps the producer it had in `before` (the object's active version), or
    none: the producer of the incoming value never names a value it did not bring."""
    fields, sources, conflicts = row["fields"], dict(row.get("sources") or {}), []
    for item in edits:
        value, provenance = incoming(item, {**row, "fields": fields})
        if value != item["value"]:
            key = _field_key(item["field_path"])
            sources.pop(key, None)
            if before:
                kept = _field_producer(before, item["field_path"])
                inherited = _source(sources, item["field_path"]) or _version_producer(row)
                if kept != inherited or key in before["sources"]:
                    sources[key] = kept
            if value != item["base"] and pending.get(item["edit_id"]) != value:
                conflicts.append({"edit_id": item["edit_id"], "incoming": value, "evidence": row.get("evidence", ()),
                                  "provenance": provenance})
        fields = _put(fields, item["field_path"], item["value"])
    return {**row, "fields": fields, "sources": sources}, conflicts


def _merge_all(db: sqlite3.Connection, current: int, before: dict[str, dict], incoming: list[dict]) -> tuple[list, list]:
    """The incoming rows with every choice that holds at `current`, and the conflicts; an edited object the analysis
    no longer brings stays, with what it needs, and each of its choices is a conflict with an absent value."""
    edits: dict[str, list] = {}
    for item in _edits(db, current):
        edits.setdefault(item["object_id"], []).append(item)
    pending = _open_conflicts(db, current)
    present = {row["id"] for row in incoming}
    out, conflicts, kept = [], [], []
    for row in incoming:
        merged, raised = _merge(row, edits.get(row["id"], []), pending, before.get(row["id"]))
        out.append(merged)
        conflicts += raised
    for object_id, items in edits.items():
        if object_id not in present and object_id in before:
            kept.append(before[object_id])
            conflicts += [{"edit_id": item["edit_id"], "incoming": _ABSENT, "evidence": (),
                           "provenance": {"origin": "analysis", "producer": None, "object": "removed"}}
                          for item in items if pending.get(item["edit_id"]) != _ABSENT]
    return keep_needed(before, out, kept), conflicts


def edit(db: sqlite3.Connection, *, object_id: str, field_path: str, value, author: str, base_rev: int,
         summary: str | None = None) -> int:
    """A revision `manual` by `author` that sets the field at the JSON Pointer `field_path` of the object (as `read`
    gives it) to `value` (`ABSENT` removes it), on the analysis of `base_rev`, which must be the head. The old
    version ends and one with the value begins, with the origin and the producers the old one had: who chose the
    value is the author of this revision (`edit_details`). The edit's base is the value the
    analysis gave the field: its value at `base_rev`, or, over an earlier choice that still holds, that choice's base
    (the three-way merge compares the analysis with the analysis). The revision number."""
    now = state(db, base_rev, [object_id]).get(object_id)
    if now is None:
        raise ProjectError(f"nessun oggetto attivo {object_id} nella revisione {base_rev}")
    chosen = _ABSENT if value is ABSENT else _present(value)
    from daodan.core import secret_mask
    proposed = {"choice": chosen, "reason": summary}
    if secret_mask.tool_result(proposed) != proposed:
        raise ProjectError("Il valore o la motivazione contiene un segreto o non è verificabile.")
    fields = _put(now["fields"], field_path, chosen)
    earlier = _choice(db, base_rev, object_id, field_path)
    return commit(db, expected_head=base_rev, kind="manual", author=author, summary=summary or f"modifica di {field_path}",
                  opened=[{**now, "fields": fields}], closed=[object_id],
                  edits=[{"object_id": object_id, "field_path": field_path, "action": "set", "base_rev": base_rev,
                          "base": earlier["base"] if earlier else _lookup(now["fields"], field_path), "value": chosen}])


def confirm_field(db: sqlite3.Connection, *, object_id: str, field_path: str, author: str, base_rev: int) -> int:
    """A revision `manual` in which `author` confirms the value the field has at `base_rev`, which must be the head.
    The confirmation is a choice that holds as a `set` does (the next analysis keeps the value and a different one
    is a conflict), and it changes neither the value nor who wrote it: no version opens, the edit names the `set`
    whose value it confirms, or none when the value is the analysis's, and its base is the base of the choice it
    follows, or the value itself. A field whose choice has an open conflict is settled first (`resolve`), and a
    person does not confirm twice in a row. The revision number."""
    now = state(db, base_rev, [object_id]).get(object_id)
    if now is None:
        raise ProjectError(f"nessun oggetto attivo {object_id} nella revisione {base_rev}")
    value = _lookup(now["fields"], fact(db, object_id, field_path))
    if not value["present"]:
        raise ProjectError(f"il campo {field_path} non c'è: non si conferma un valore che manca")
    earlier = _choice(db, base_rev, object_id, field_path)
    if earlier is not None:
        if earlier["edit_id"] in _open_conflicts(db, base_rev):
            raise ProjectError(f"{field_path} ha un conflitto aperto: si risolve, e la scelta tenuta è la conferma")
        if earlier["confirmed_by"] == author:
            raise ProjectError(f"{field_path} è già confermato da {author}")
    return commit(db, expected_head=base_rev, kind="manual", author=author, summary=f"conferma di {field_path}",
                  edits=[{"object_id": object_id, "field_path": field_path, "action": "confirm", "base_rev": base_rev,
                          "base": earlier["base"] if earlier else value, "value": value,
                          "value_of": earlier["set_id"] if earlier else None}])


def release(db: sqlite3.Connection, *, object_id: str, field_path: str, author: str, base_rev: int) -> int:
    """A revision `manual` in which the field follows the analysis again: it takes back the last analysis value
    the choice knew (its base)."""
    choice = _choice(db, base_rev, object_id, field_path)
    if choice is None:
        raise ProjectError(f"nessuna scelta a mano su {field_path} di {object_id}")
    return _settle(db, base_rev, object_id, field_path, choice["base"], "release", choice["base"], author,
                   f"{field_path} torna all'analisi", kind="manual")


def _settle(db, current, object_id, field_path, value, action, base, author, summary, *, kind, resolved=(),
            value_of=None, producer=None) -> int:
    """A revision with the field at `value` and the edit `action`: a `confirm` of that value (of the `set`
    `value_of`, or of the analysis), or a `release`. The edit always goes into the history. Only a change of value
    or producer needs a new version, just as at re-analysis."""
    now = state(db, current, [object_id]).get(object_id)
    if now is None:
        raise ProjectError(f"nessun oggetto attivo {object_id}")
    record = {"object_id": object_id, "field_path": field_path, "action": action, "base_rev": current, "base": base,
              "value": _ABSENT if action == "release" else value, "value_of": value_of}
    fields, sources = _put(now["fields"], field_path, value), dict(now["sources"])
    if producer is not None:
        # A field can already have this producer through its payload or the object's origin.
        previous, previous_producer = incoming(record, now)
        if previous != value or any(previous_producer.get(key) != producer.get(key) for key in PRODUCER_FIELDS):
            key = _field_key(field_path)
            given = {k: producer[k] for k in PRODUCER_FIELDS if producer.get(k)}
            sources.pop(key, None)
            if given != (_source(sources, field_path) or _version_producer(now)):
                sources[key] = given
    opened, closed = _delta({object_id: now}, [{**now, "fields": fields, "sources": sources}])
    return commit(db, expected_head=current, kind=kind, author=author, summary=summary,
                  opened=opened, closed=closed, edits=[record], resolved=resolved)


def resolve(db: sqlite3.Connection, conflict_id: int, keep: str, *, author: str) -> int:
    """Settle the open conflict `conflict_id` in a revision `resolution` by `author`, keeping the choice that holds
    on the field (`manual`), the incoming value (`incoming`) or following the analysis again (`analysis`); the edit
    is recorded in that revision and its number written in `resolved_rev`. Keeping a value is a `confirm` by
    `author`, never a `set`: the value kept by hand stays of who set it, the incoming one of the analysis that
    brought it. The revision number."""
    if keep not in KEEP:
        raise ProjectError(f"scelta sconosciuta: {keep} (una di {', '.join(KEEP)})")
    current = head(db)
    found = db.execute("SELECT c.incoming_json, c.resolved_rev, e.object_id, e.field_path, e.value_json, c.incoming_provenance"
                       " FROM conflicts AS c JOIN manual_edits AS e USING (edit_id) WHERE c.conflict_id = ?",
                       (conflict_id,)).fetchone()
    if found is None or found[1] is not None:
        raise ProjectError(f"nessun conflitto aperto {conflict_id}")
    incoming, object_id, field_path = json.loads(found[0]), found[2], found[3]
    removed = json.loads(found[5]).get("object") == "removed"
    value, value_of = incoming, None
    if keep == "manual":
        held = _choice(db, current, object_id, field_path)
        if held is None:
            raise ProjectError(f"nessuna scelta a mano regge più su {field_path}: si tiene incoming o analysis")
        value, value_of = held["value"], held["set_id"]
    action = "release" if keep == "analysis" else "confirm"
    if removed and keep != "manual":  # the analysis took the object away and the person agrees
        # Nothing is left to hold a value on: the choice ends (`release`) with either word, so that an object the
        # analysis brings again later comes as the analysis says, with no choice of an absent value on it.
        is_open = db.execute(
            "SELECT 1 FROM versions WHERE object_id = ? AND until_rev IS NULL", (object_id,)
        ).fetchone() is not None
        to_close: list[str] = []
        if is_open:
            # Cascade-close active dependent objects in the same commit so `check(db, rev)` stays satisfied.
            active = state(db, current)
            closing_set = {object_id}
            changed = True
            while changed:
                changed = False
                for oid, row in active.items():
                    if oid in closing_set:
                        continue
                    f, kind = row["fields"], row["kind"]
                    if (kind == "node" and f.get("parent_id") in closing_set
                            or kind == "edge" and (f.get("source_id") in closing_set or f.get("target_id") in closing_set)
                            or kind == "flow" and f.get("feature_id") in closing_set
                            or kind == "variant" and (
                                f.get("flow_id") in closing_set
                                or any(ep.get("node_id") in closing_set for ep in row.get("endpoints", ())))
                            or kind == "step" and (
                                f.get("variant_id") in closing_set
                                or any(edge_id in closing_set for edge_id in row.get("edges", ()))
                                or any(t.get("to_step_id") in closing_set for t in row.get("transitions", ())))):
                        closing_set.add(oid)
                        changed = True
            to_close = sorted(closing_set)
        return commit(db, expected_head=current, kind="resolution", author=author, summary=f"conflitto {conflict_id}: {keep}",
                      closed=to_close, resolved=[conflict_id],
                      edits=[{"object_id": object_id, "field_path": field_path, "action": "release", "base_rev": current,
                              "base": incoming, "value": _ABSENT}])
    return _settle(db, current, object_id, field_path, value, action, incoming, author, f"conflitto {conflict_id}: {keep}",
                   kind="resolution", resolved=[conflict_id], value_of=value_of,
                   producer=json.loads(found[5]) if keep != "manual" else None)


def conflicts(db: sqlite3.Connection, rev: int | None = None) -> list[dict]:
    """The conflicts detected up to `rev` (the head if None), each `open` or not at that revision, with the edit's
    field, base and choice, the incoming value and its provenance."""
    rev = head(db) if rev is None else rev
    rows = db.execute("SELECT c.conflict_id, c.detected_rev, c.resolved_rev, c.incoming_json, c.incoming_provenance,"
                      " e.edit_id, e.object_id, e.field_path, e.base_json, e.value_json"
                      " FROM conflicts AS c JOIN manual_edits AS e USING (edit_id) WHERE c.detected_rev <= ?"
                      " ORDER BY c.conflict_id", (rev,))
    return [{"conflict_id": conflict, "detected_rev": detected, "resolved_rev": resolved if resolved and resolved <= rev else None,
             "open": resolved is None or rev < resolved, "incoming": json.loads(incoming), "provenance": json.loads(provenance),
             "edit_id": edit, "object_id": object_id, "field_path": path, "base": json.loads(base), "value": json.loads(value)}
            for conflict, detected, resolved, incoming, provenance, edit, object_id, path, base, value in rows]


# ---------------------------------------------------------------------------------------------------------------
# What the app reads and does with the file: the choices on the envelope, the history, copies


FIELDS = {"name": "/name", "description": "/attributes/description"}  # what the app lets a person change by hand


def key_of(row: dict) -> str | None:
    """The graph or record key. A step has no stored key: address it by its stable object id, never its order."""
    if row["kind"] == "step":
        return "step-id:" + row["id"]
    held = row["fields"].get("attributes") or row["fields"].get("payload")
    return ((held if isinstance(held, dict) else {}).get("identity") or {}).get("key")


def find(db: sqlite3.Connection, key: str) -> str:
    """Resolve an active object's ref, including the individual relations behind a graph arrow."""
    if key.startswith("step-id:"):
        step = key.removeprefix("step-id:")
        if db.execute("SELECT 1 FROM versions JOIN steps USING (version_id)"
                      " WHERE object_id = ? AND until_rev IS NULL", (step,)).fetchone():
            return step
    else:
        tables = (("nodes", "attributes_json"), ("flows", "attributes_json"),
                  ("technical_records", "payload_json"), ("edges", "attributes_json"))
        sql = " UNION ALL ".join(
            f"SELECT v.object_id FROM versions AS v JOIN {table} AS t USING (version_id)"
            f" WHERE v.until_rev IS NULL AND json_type(t.{column}, '$.identity.key') = 'text'"
            f" AND json_extract(t.{column}, '$.identity.key') = :key"
            for table, column in tables)
        found = db.execute(sql, {"key": key}).fetchmany(2)
        if len(found) == 1:
            return found[0][0]
    raise ProjectError(f"nessun oggetto attivo univoco con la chiave {key}")


def fact(db: sqlite3.Connection, object_id: str, pointer: str) -> str:
    """`pointer` when it names a field of the object that a person follows and confirms: a column of its kind's table
    that points at no other object, or one field of its `attributes` or `payload`, whole, never its identity key.
    Otherwise `ProjectError`, as for an object the file does not have."""
    found = db.execute("SELECT kind FROM objects WHERE object_id = ?", (object_id,)).fetchone()
    if found is None:
        raise ProjectError(f"nessun oggetto {object_id}")
    kind = found[0]
    try:
        parts = JsonPointer(pointer).parts
    except JsonPointerException as error:
        raise ProjectError(f"{pointer!r} non è un puntatore JSON: {error}") from error
    column = parts[0] if parts else None
    if column not in COLUMNS[kind] or column in REFERENCES[kind] or \
            len(parts) != (2 if column in JSON_COLUMNS else 1) or (column in JSON_COLUMNS and parts[1] in ("", "identity")):
        raise ProjectError(f"{pointer} non è un campo di un {kind} che si segue o si conferma")
    return pointer


def object_fields(db: sqlite3.Connection, object_id: str) -> dict:
    """The fields of all versions of this object and the stable refs of the steps in the current flow."""
    kind, = db.execute("SELECT kind FROM objects WHERE object_id = ?", (object_id,)).fetchone()
    fields = ["/" + name for name in COLUMNS[kind] if name not in JSON_COLUMNS and name not in REFERENCES[kind]]
    if "attributes" in COLUMNS[kind]:
        names = db.execute(f"SELECT DISTINCT a.key FROM versions JOIN {TABLES[kind]} AS t USING (version_id),"
                           " json_each(t.attributes_json) AS a WHERE versions.object_id = ? ORDER BY a.key", (object_id,))
        fields.extend(JsonPointer.from_parts(["attributes", name]).path for name, in names if name and name != "identity")
    steps = []
    if kind == "flow":
        steps = [{"ref": "step-id:" + step, "profile": profile, "order": order, "label": label}
                 for step, profile, order, label in db.execute(
                     "SELECT sv.object_id, v.profile, s.display_order, s.label FROM variants AS v"
                     " JOIN versions AS vv ON vv.version_id = v.version_id JOIN steps AS s ON s.variant_id = vv.object_id"
                     " JOIN versions AS sv ON sv.version_id = s.version_id"
                     " WHERE v.flow_id = ? AND vv.until_rev IS NULL AND sv.until_rev IS NULL"
                     " ORDER BY v.profile, s.display_order, sv.object_id", (object_id,))]
    return {"fields": fields, "steps": steps}

def _field_producer(row: dict | None, field_path: str) -> dict:
    """Who produced the field of the state row `row`: the producer the version names for it, else the object's
    origin. A field inside one the version names (`/payload/purpose` of a record) has its producer. A row that is
    not there had its absence from the analysis."""
    if row is None:
        return {"origin": "analysis"}
    return dict(_source(row["sources"], field_path) or _version_producer(row))


def edit_details(db: sqlite3.Connection, rev: int) -> dict[str, dict]:
    """Who wrote and who confirmed each field a choice holds on at `rev`, by object: a value set by hand says
    `manual` and its author, from the revision of its `set` even after a reanalysis; a confirmed value of the
    analysis has the producer its version names at `rev`, the one that brought it (a newer producer of the same value
    included); a confirmation adds `confirmed_by` and replaces neither."""
    details: dict[str, dict] = {}
    confirmed: list[dict] = []  # the confirmations of a value of the analysis
    for edit in _edits(db, rev):
        item = details.setdefault(edit["object_id"], {"field_provenance": {}, "values": {}})
        item["values"][edit["field_path"]] = edit["value"]
        if edit["set_id"] is None:
            confirmed.append(edit)
            continue
        by = {"confirmed_by": edit["confirmed_by"]} if edit["confirmed_by"] else {}
        item["field_provenance"][_field_key(edit["field_path"])] = {"origin": "manual", "author": edit["author"], **by}
        if edit["field_path"] == "/name" and edit["base"].get("present"):
            item["analysis_name"] = edit["base"]["value"]
    now = state(db, rev, [edit["object_id"] for edit in confirmed]) if confirmed else {}
    for edit in confirmed:
        details[edit["object_id"]]["field_provenance"][_field_key(edit["field_path"])] = {
            **_field_producer(now.get(edit["object_id"]), edit["field_path"]), "confirmed_by": edit["confirmed_by"]}
    return details


def _revisions(db: sqlite3.Connection, revs: list[int]) -> dict[int, dict]:
    """Revision -> `{rev, kind, author, created_at, summary}` for `revs`."""
    return {rev: {"rev": rev, "kind": kind, "author": author, "created_at": created, "summary": summary}
            for chunk in (revs[start:start + 500] for start in range(0, len(revs), 500))
            for rev, kind, author, created, summary in db.execute(
                f"SELECT rev, kind, author, created_at, summary FROM revisions WHERE rev IN ({', '.join('?' * len(chunk))})",
                chunk)}


def _told(row: dict) -> dict:
    """What a version of an object says, field by field as `_field_key` names them: its columns, the fields of its
    `attributes` or `payload` but the identity, and the rows it owns."""
    told = {}
    for column, value in row["fields"].items():
        if column in JSON_COLUMNS and isinstance(value, dict):
            told.update({key: item for key, item in value.items() if key != "identity"})
        else:
            told[column] = value
    return {**told, **{part: row[part] for part in ("endpoints", "edges", "transitions") if part in row}}


def _cited(row: dict) -> list[str]:
    """The evidence of a version, in an order that compares."""
    return sorted(json.dumps({column: item.get(column) for column in EVIDENCE}, sort_keys=True) for item in row["evidence"])


def object_history(db: sqlite3.Connection, object_id: str) -> list[dict]:
    """The history of one object, oldest first, the analyses' changes as well as a person's: an entry for each
    revision in which a version of it began or ended, or a person changed, confirmed or released one of its fields.
    An entry is the revision (`rev, kind, author, created_at, summary`) with `change` (`added`, `changed`, `removed`,
    `returned` for an object that comes back, None for an edit that opens no version), `fields` (the fields whose
    value changed), `producers` (those whose producer alone changed), `origin` and `evidence` (true when the object's
    origin or its evidence changed) and `edits` (`{field_path, action}`). Only what the file records is told."""
    if db.execute("SELECT 1 FROM objects WHERE object_id = ?", (object_id,)).fetchone() is None:
        raise ProjectError(f"nessun oggetto {object_id}")
    spans = db.execute("SELECT from_rev, until_rev FROM versions WHERE object_id = ? ORDER BY from_rev", (object_id,)).fetchall()
    rows = {start: state(db, start, [object_id])[object_id] for start, _ in spans}
    ended = {end for _, end in spans if end is not None}
    edits: dict[int, list[dict]] = {}
    for rev, path, action in db.execute("SELECT rev, field_path, action FROM manual_edits WHERE object_id = ?"
                                        " ORDER BY edit_id", (object_id,)):
        edits.setdefault(rev, []).append({"field_path": path, "action": action})
    revs = sorted(set(rows) | ended | set(edits))
    revisions = _revisions(db, revs)
    out, last = [], None
    for rev in revs:
        entry = {**revisions[rev], "change": None, "fields": [], "producers": [], "origin": False, "evidence": False,
                 "edits": edits.get(rev, [])}
        row = rows.get(rev)
        if row is None and rev in ended:
            entry["change"] = "removed"
        elif row is not None and (last is None or rev not in ended):
            entry["change"] = "added" if last is None else "returned"
        elif row is not None:
            before, after = _told(last), _told(row)
            entry["change"] = "changed"
            entry["fields"] = sorted(key for key in before.keys() | after.keys() if before.get(key, _ABSENT) != after.get(key, _ABSENT))
            entry["producers"] = sorted(key for key in last["sources"].keys() | row["sources"].keys()
                                        if key not in entry["fields"] and last["sources"].get(key) != row["sources"].get(key))
            entry["origin"] = _version_producer(last) != _version_producer(row)
            entry["evidence"] = _cited(last) != _cited(row)
        out.append(entry)
        last = row if row is not None else last
    return out


def field_history(db: sqlite3.Connection, object_id: str, field_path: str) -> list[dict]:
    """The history of one field of one object, oldest first: an entry for each revision in which its value, who
    produced it or whether the object is there changed, and for each edit and each conflict on it. An entry is the
    revision (`rev, kind, author, created_at, summary`), the field after it (`active`, `value` as `{"present": …}`,
    `producer`: who wrote the value, a person's `{"origin": "manual", "author"}` or the analysis's producer, and
    `confirmed_by` while a confirmation holds), the edit recorded in it (`action`) and the conflicts it opened or
    settled (`conflicts`: `{conflict_id, incoming, provenance, state}`). Only what the file records is told."""
    fact(db, object_id, field_path)
    spans = db.execute("SELECT from_rev, until_rev FROM versions WHERE object_id = ? ORDER BY from_rev", (object_id,)).fetchall()
    actions = dict(db.execute("SELECT rev, action FROM manual_edits WHERE object_id = ? AND field_path = ?",
                              (object_id, field_path)))
    raised: dict[int, list[dict]] = {}
    for conflict, detected, resolved, incoming_json, provenance in db.execute(
            "SELECT c.conflict_id, c.detected_rev, c.resolved_rev, c.incoming_json, c.incoming_provenance FROM conflicts AS c"
            " JOIN manual_edits AS e USING (edit_id) WHERE e.object_id = ? AND e.field_path = ? ORDER BY c.conflict_id",
            (object_id, field_path)):
        for at, what in ((detected, "opened"), (resolved, "settled")):
            if at is not None:
                raised.setdefault(at, []).append({"conflict_id": conflict, "incoming": json.loads(incoming_json),
                                                  "provenance": json.loads(provenance), "state": what})
    revs = sorted({start for start, _ in spans} | {end for _, end in spans if end is not None} | set(actions) | set(raised))
    revisions = _revisions(db, revs)
    out, last = [], None
    for rev in revs:
        row = state(db, rev, [object_id]).get(object_id)
        choice = _choice(db, rev, object_id, field_path)
        now = {"active": row is not None, "value": _lookup(row["fields"], field_path) if row else _ABSENT}
        if choice is not None and choice["set_id"] is not None:
            now["producer"] = {"origin": "manual", "author": choice["author"]}
        else:  # the version names who brought the value it holds (`_merge`), confirmed or not
            now["producer"] = _field_producer(row, field_path)
        if choice is not None and choice["confirmed_by"]:
            now["confirmed_by"] = choice["confirmed_by"]
        if now != last or rev in actions or rev in raised:
            out.append({**revisions[rev], **now, **({"action": actions[rev]} if rev in actions else {}),
                        "conflicts": raised.get(rev, [])})
        last = now
    return out


def mark_edits(item: dict, details: dict, label: str) -> None:
    """Overlay only the chosen fields on the live or reopened map."""
    if any(source.get("origin") == "manual" for source in (details.get("field_provenance") or {}).values()):
        item["manual"] = True
    base = details.get("analysis_name")
    if isinstance(base, str) and base and base != item[label]:
        item["analysis_name"] = base
    if details.get("field_provenance"):
        sources = {**(item.get("field_provenance") or {}), **details["field_provenance"]}
        if label != "name" and "name" in sources:
            sources[label] = sources.pop("name")
        item["field_provenance"] = sources


def applied(envelope: dict, db: sqlite3.Connection) -> dict:
    """Overlay choices on the live envelope in its vocabulary, just as a reopened file shows them."""
    from daodan.core import project_rows
    rev = head(db)
    opened = {item["object_id"] for item in conflicts(db) if item["open"]}
    edits = edit_details(db, rev)
    chosen: dict[str, str] = {}
    held = sorted(edits)  # the objects a choice holds on: read alone, never the whole state
    for chunk in (held[start:start + 500] for start in range(0, len(held), 500)):
        for table in ("nodes", "flows", "edges"):
            for object_id, key in db.execute(
                    f"SELECT v.object_id, json_extract(t.attributes_json, '$.identity.key')"
                    f" FROM versions AS v JOIN {table} AS t USING (version_id)"
                    f" WHERE v.from_rev <= ? AND (v.until_rev IS NULL OR ? < v.until_rev)"
                    f" AND v.object_id IN ({', '.join('?' * len(chunk))})", (rev, rev, *chunk)):
                if key is not None:
                    chosen[key] = object_id

    def marked(item: dict, label: str) -> dict:
        object_id = chosen.get(item["ref"])
        if object_id is None:
            return item
        result = dict(item)
        details = edits[object_id]
        for path, held_value in details["values"].items():
            value = held_value.get("value")
            if path == "/name":
                result[label] = value
            elif path == "/status":
                result["status"] = project_rows.STATUS_BACK.get(value, value)
            elif path == "/grade":
                result["status"] = project_rows.GRADE_BACK.get(value, value)
            elif path == "/position":
                result["location"] = project_rows.POSITION_BACK.get(value, value)
            elif path == "/abstraction":
                result["concrete"] = value == "concreto"
            elif path in ("/species", "/kind", "/profile"):
                result[_field_key(path)] = value
            elif path.startswith("/attributes/"):
                field = _field_key(path)
                if field in ("description", *project_rows.DESCRIPTIVE, *project_rows.MODULE_CLASSIFICATION,
                             *project_rows.FLOW_FIELDS, *project_rows.RELATION_ATTRS):
                    if held_value["present"]:
                        result[field] = value
                    else:
                        result.pop(field, None)
        if object_id in opened and label != "kind":  # a relation's conflict is a fact of the graph
            result["conflict"] = True
        mark_edits(result, details, label)
        return result

    return {**envelope, "entities": [marked(item, "name") for item in envelope["entities"]],
            "flows": [marked(item, "label") for item in envelope["flows"]],
            **({"relations": [marked(item, "kind") for item in envelope["relations"]]} if "relations" in envelope else {})}


def history(db: sqlite3.Connection) -> list[dict]:
    """The revisions in order: number, kind, author, date, summary, the versions opened and closed, and the edits
    (`{edit_id, object_id, key, field_path, action, base_rev, base, value, value_of}`: who changed or confirmed
    what, from which revision; `value_of` is the `set` a `confirm` names)."""
    opened = dict(db.execute("SELECT from_rev, count(*) FROM versions GROUP BY from_rev"))
    closed = dict(db.execute("SELECT until_rev, count(*) FROM versions WHERE until_rev IS NOT NULL GROUP BY until_rev"))
    keys = dict(db.execute(
        "SELECT v.object_id, CASE WHEN o.kind = 'step' THEN 'step-id:' || v.object_id ELSE"
        " json_extract(coalesce(n.attributes_json, f.attributes_json, e.attributes_json, r.payload_json), '$.identity.key') END"
        " FROM (SELECT DISTINCT object_id FROM manual_edits) JOIN versions AS v USING (object_id)"
        " JOIN objects AS o USING (object_id) LEFT JOIN nodes AS n USING (version_id) LEFT JOIN flows AS f USING (version_id)"
        " LEFT JOIN edges AS e USING (version_id) LEFT JOIN technical_records AS r USING (version_id) ORDER BY v.version_id"))
    edits: dict[int, list] = {}
    for edit, rev, object_id, path, action, base_rev, base, value, value_of in db.execute(
            "SELECT edit_id, rev, object_id, field_path, action, base_rev, base_json, value_json, value_of"
            " FROM manual_edits ORDER BY edit_id"):
        edits.setdefault(rev, []).append({"edit_id": edit, "object_id": object_id, "key": keys.get(object_id),
                                          "field_path": path, "action": action, "base_rev": base_rev,
                                          "base": json.loads(base), "value": json.loads(value), "value_of": value_of})
    return [{"rev": rev, "kind": kind, "author": author, "created_at": created, "summary": summary,
             "opened": opened.get(rev, 0), "closed": closed.get(rev, 0), "edits": edits.get(rev, []),
             **({"via": via} if kind == "analysis" and via in ("app", "mcp", "cli") else {}),
             **({"initiated_by": person} if kind == "analysis" and isinstance(person, str) and person else {}),
             **({"pipeline": json.loads(pipeline)} if pipeline else {})}
            for rev, kind, author, created, summary, via, person, pipeline in db.execute(
                "SELECT rev, kind, author, created_at, summary, json_extract(config_json, '$.via'),"
                " CASE WHEN json_type(config_json, '$.initiated_by') = 'text' THEN json_extract(config_json, '$.initiated_by') END,"
                " CASE WHEN kind = 'analysis' AND json_type(config_json, '$.pipeline.steps') = 'array'"
                " THEN json_extract(config_json, '$.pipeline') END"
                " FROM revisions JOIN analyses USING (analysis_id) ORDER BY rev")]


def source_of(db: sqlite3.Connection) -> dict:
    """The sources of the head's analysis, with the columns of `source_snapshots`."""
    found = db.execute(f"SELECT {', '.join('s.' + column for column in SOURCE)} FROM project AS p"
                       " JOIN revisions AS r ON r.rev = p.head_rev JOIN analyses AS a USING (analysis_id)"
                       " JOIN source_snapshots AS s USING (source_id)").fetchone()
    if found is None:
        raise ProjectError("il file non ha ancora un progetto")
    return dict(zip(SOURCE, found))


def copy(source: Path | str, target: Path | str, *, key: sealing.Key | None = None,
         sealed_with: sealing.Key | None = None) -> None:
    """A consistent copy of the project file at `source` at `target`, which it replaces: `Connection.backup` into a
    file beside `target`, recognised by `open_project` before it takes `target`'s place. The copy is whole: its
    network answers, commands and choice keep their authors, and none of them applies at the new place until the
    person approves it there (`egress.approved` goes by the file's place). `key` opens a protected `source`. With
    `sealed_with` the copy is protected, and only sealed content reaches the disk."""
    target = Path(target)
    _plain(target)
    staging = _staging(target)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with (closing(open_project(source, key=key)) as db,
              closing(sqlite3.connect(":memory:" if sealed_with else staging)) as out):
            db.backup(out)
            if sealed_with:
                staging.write_text(sealing.seal(out.serialize(), sealed_with, PROTECTED), encoding="utf-8")
        open_project(staging, key=sealed_with).close()
        sealing.put(staging, target)
    except sqlite3.Error as error:
        raise ProjectError(f"cannot copy the project file: {error}") from error
    finally:
        staging.unlink(missing_ok=True)


# ---------------------------------------------------------------------------------------------------------------
# The logs outside the revisions: network answers, commands and the choice of what runs. Rows are only added; what
# holds is the last row of its key. Whether a row applies on this computer is the caller's (`egress.approved`), by
# the row's `fingerprint`.

NETWORK_ANSWERS = ("always", "block")
_ANSWER = ("host", "answer", "author", "answered_at")
COMMAND_COLUMNS = ("kind", "root", "runner", "argv", "port", "surface", "by", "proposed_by", "author", "stated_at")
COMMAND_ACTIONS = ("set", "confirm", "remove")


def path_of(db: sqlite3.Connection) -> Path:
    """The file the connection reads: the place the person's approvals of its rows go by."""
    if isinstance(db, _InMemory):
        return db.file
    (found,) = [file for _, name, file in db.execute("PRAGMA database_list") if name == "main"]
    return Path(found)


def fingerprint(area: str, row: dict) -> str:
    """The digest that names one row of a log (`area`: `network`, `commands` or `choice`) by its whole content, its
    author and its instant: the same in the file and in the person's approvals, and of no other row."""
    return hashlib.sha256(json.dumps([area, row], sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


@contextlib.contextmanager
def _adding(db: sqlite3.Connection, what: str):
    """One write transaction that adds rows to a log, all or nothing."""
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.execute("COMMIT")
    except sqlite3.IntegrityError as error:
        db.execute("ROLLBACK")
        raise ProjectError(f"{what}: {error}") from error
    except BaseException:
        db.execute("ROLLBACK")
        raise


def answers(db: sqlite3.Connection) -> list[dict]:
    """The network's answers that hold, each `{host, answer, author, answered_at}` in the order of the hosts: the last
    row of each host, unless it forgets the host."""
    return [dict(zip(_ANSWER, row)) for row in db.execute(
        "SELECT host, answer, author, answered_at FROM network_answers AS a"
        " WHERE entry_id = (SELECT max(entry_id) FROM network_answers WHERE host = a.host) AND answer <> 'forget'"
        " ORDER BY host")]


def answer_log(db: sqlite3.Connection) -> list[dict]:
    """Every answer ever given, oldest first, `forget` included: who said what about which host, and when."""
    return [dict(zip(_ANSWER, row)) for row in db.execute(
        "SELECT host, answer, author, answered_at FROM network_answers ORDER BY entry_id")]


def _answer(db: sqlite3.Connection, host: str, answer: str, author: str) -> dict:
    row = dict(zip(_ANSWER, (host.lower(), answer, author, _now())))
    db.execute("INSERT INTO network_answers (host, answer, author, answered_at) VALUES (?, ?, ?, ?)", tuple(row.values()))
    return row


def keep_answer(db: sqlite3.Connection, host: str, answer: str, author: str) -> dict:
    """`author`'s answer about `host` (one of `NETWORK_ANSWERS`), given now, added to the log: it holds in place of
    the host's earlier one, which stays in the log. The row."""
    if answer not in NETWORK_ANSWERS:
        raise ProjectError(f"una risposta che resta è una di {', '.join(NETWORK_ANSWERS)}: {answer!r}")
    with _adding(db, f"risposta non valida per {host!r}"):
        return _answer(db, host, answer, author)


def adopt(db: sqlite3.Connection, hosts: list[str], author: str, waiting: list[str]) -> list[dict]:
    """`author` confirms the answers that hold about `hosts`, among those of `waiting` (the hosts whose answer does
    not apply yet): each is given again, by `author`, now, and the earlier one keeps its author in the log. The other
    hosts of `waiting` are forgotten, by `author`, and ask again. All or nothing. The rows that confirm."""
    wanted, waiting = {host.lower() for host in hosts}, set(waiting)
    with _adding(db, "conferma non valida"):
        held = {row["host"]: row for row in answers(db)}
        if unknown := sorted(wanted - (waiting & set(held))):
            raise ProjectError(f"nessuna risposta da confermare per {', '.join(unknown)}")
        confirmed = [_answer(db, host, held[host]["answer"], author) for host in sorted(wanted)]
        for host in sorted((waiting & set(held)) - wanted):
            _answer(db, host, "forget", author)
        return confirmed


def _command(row: tuple) -> dict:
    held = dict(zip(COMMAND_COLUMNS, row))
    held["argv"] = json.loads(held["argv"])
    return {key: value for key, value in held.items() if value not in (None, "")}


_COMMAND_SELECT = "SELECT kind, root, runner, argv_json, port, surface, stated_by, proposed_by, author, stated_at FROM commands"


def commands_kept(db: sqlite3.Connection) -> list[dict]:
    """The commands that hold, in the order they were kept, each `{kind, root, argv, by, author, stated_at}` with
    `runner`, `port`, `surface` and `proposed_by` where it has them: the last row of each slot (kind, root, runner),
    unless it removes the command. A confirmation leaves a command where it was in the order."""
    slot = "FROM commands WHERE kind = c.kind AND root = c.root AND runner = c.runner"
    return [_command(row) for row in db.execute(
        _COMMAND_SELECT + f" AS c WHERE entry_id = (SELECT max(entry_id) {slot}) AND action <> 'remove'"
        f" ORDER BY (SELECT max(entry_id) {slot} AND action <> 'confirm')")]


def command_writers(db: sqlite3.Connection) -> dict[tuple, str]:
    """The writer of each confirmed command, from its last statement. A removal breaks the chain."""
    slot = "FROM commands WHERE kind = c.kind AND root = c.root AND runner = c.runner"
    return {(kind, root, runner or None): author for kind, root, runner, author in db.execute(
        "SELECT c.kind, c.root, c.runner, s.author FROM commands c JOIN commands s "
        f"ON s.entry_id = (SELECT max(entry_id) {slot} AND action <> 'confirm') "
        f"WHERE c.action = 'confirm' AND c.entry_id = (SELECT max(entry_id) {slot}) AND s.action = 'set' "
        "AND c.author <> s.author AND c.argv_json = s.argv_json AND c.port IS s.port AND c.surface IS s.surface")}


def command_log(db: sqlite3.Connection) -> list[dict]:
    """Every row of the commands' log, oldest first, each a command with its `action` (`set`, `confirm`, `remove`):
    who stated, confirmed or removed what, and when."""
    return [{"action": action, **_command(row)} for action, *row in db.execute(
        "SELECT action, kind, root, runner, argv_json, port, surface, stated_by, proposed_by, author, stated_at"
        " FROM commands ORDER BY entry_id")]


def add_command(db: sqlite3.Connection, decide) -> tuple[dict, list[dict]]:
    """Add to the commands' log the row `decide(commands_kept) -> (action, row)` gives, read and written in one
    transaction: `set` and `confirm` make `row` the command of its slot, `remove` ends it, and `row` says who did it
    and when. The row and the commands that hold after it."""
    with _adding(db, "comando non valido"):
        action, row = decide(commands_kept(db))
        if action not in COMMAND_ACTIONS:
            raise ProjectError(f"azione sconosciuta su un comando: {action!r}")
        db.execute("INSERT INTO commands (action, kind, root, runner, argv_json, port, surface, stated_by, proposed_by,"
                   " author, stated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (action, row["kind"], row["root"], row.get("runner") or "", json.dumps(row["argv"]), row.get("port"),
                    row.get("surface"), row["by"], row.get("proposed_by"), row["author"], row["stated_at"]))
        return row, commands_kept(db)


def choice_kept(db: sqlite3.Connection) -> dict | None:
    """The choice of what runs that holds, `{choices, author, chosen_at}` (`choices` the list `commands.choose`
    keeps): the last row of its log; None where there is none or the last one forgets it."""
    found = db.execute("SELECT choices_json, author, chosen_at FROM command_choice ORDER BY entry_id DESC LIMIT 1").fetchone()
    if found is None or found[0] is None:
        return None
    return {"choices": json.loads(found[0]), "author": found[1], "chosen_at": found[2]}


def keep_choice(db: sqlite3.Connection, choices: list | None, author: str) -> dict | None:
    """`author`'s choice of what runs, made now, added to the log: it holds in place of the earlier one, which stays
    in the log; None forgets the choice. The row that holds, or None."""
    with _adding(db, "scelta non valida"):
        db.execute("INSERT INTO command_choice (choices_json, author, chosen_at) VALUES (?, ?, ?)",
                   (None if choices is None else json.dumps(choices), author, _now()))
        return choice_kept(db)
