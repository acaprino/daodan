"""The project file `.daodan` (`docs/specs/project-file.md`, «Project file»): a SQLite file of format version 4 that
Daodan recognises by its identity, its version and its schema, and refuses with the cause otherwise.

    modal run tests/modal_pytest.py --args "tests/test_codebase_map_project_file.py -q"
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
from daodan.core import egress
from daodan.core import node_model
from daodan.core import project_file
from daodan.core import project_rows
from daodan.core import sealing
from daodan.core.project_file import ProjectError


def _raw(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(path, isolation_level=None)


def _base(db: sqlite3.Connection) -> None:
    """A snapshot, an analysis and revision 1, the least a node's version needs."""
    db.execute("INSERT INTO source_snapshots (source_id, git_commit) VALUES (1, ?)", ("a" * 40,))
    db.execute("INSERT INTO analyses VALUES (1, 1, 'test', '{}', '2026-11-28T00:00:00+00:00')")
    db.execute("INSERT INTO revisions VALUES (1, 'r1', NULL, 1, 'analysis', 'test', '2026-11-28T00:00:00+00:00', 'r1')")
    db.execute("INSERT INTO producers (producer_id, origin) VALUES (1, 'analysis')")


def _node(db: sqlite3.Connection, number: int, species: str) -> None:
    db.execute("INSERT INTO objects VALUES (?, 'node')", (f"n{number}",))
    db.execute("INSERT INTO versions VALUES (?, ?, 1, NULL, 1)", (number, f"n{number}"))
    db.execute("INSERT INTO nodes (version_id, name, species, position, status, abstraction) "
               "VALUES (?, ?, ?, 'interno', 'confermato', 'concreto')", (number, f"n{number}", species))


def test_a_new_file_has_the_identity_the_version_and_the_26_tables(tmp_path):
    path = tmp_path / "project.daodan"
    project_file.create(path)
    with closing(project_file.open_project(path)) as db:
        assert db.execute("PRAGMA application_id").fetchone()[0] == 0x44414F44
        assert db.execute("PRAGMA user_version").fetchone()[0] == 4
        assert db.execute("SELECT count(*) FROM sqlite_schema WHERE type = 'table'").fetchone()[0] == 26
        assert db.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
    assert sorted(item.name for item in tmp_path.iterdir()) == ["project.daodan"]
    with pytest.raises(ProjectError, match="esiste già"):
        project_file.create(path)


@pytest.mark.parametrize(("change", "cause"), [
    ("PRAGMA application_id = 1", "non è un file di progetto"),
    ("PRAGMA user_version = 3", "chiede la versione 3 del formato di Daodan, questa legge la 4"),
    ("CREATE TABLE extra (x INTEGER) STRICT", "in più: table extra"),
    ("DROP INDEX edge_out", "mancante: index edge_out"),
])
def test_another_identity_version_or_schema_is_refused_with_the_cause(tmp_path, change, cause):
    path = tmp_path / "project.daodan"
    project_file.create(path)
    with closing(_raw(path)) as db:
        db.execute(change)
    with pytest.raises(ProjectError, match=cause):
        project_file.open_project(path).close()


def test_a_file_that_is_no_database_and_a_link_are_refused(tmp_path):
    other = tmp_path / "other.daodan"
    other.write_bytes(b"not a database, only some bytes" * 4)
    with pytest.raises(ProjectError, match="non è un file di progetto"):
        project_file.open_project(other).close()
    path = tmp_path / "project.daodan"
    project_file.create(path)
    link = tmp_path / "link.daodan"
    link.symlink_to(path)
    with pytest.raises(ValueError, match="linked"):
        project_file.open_project(link).close()


def test_every_species_of_the_code_enters_and_an_invented_one_is_refused_by_the_check(tmp_path):
    """The code's list and the DDL's cannot drift apart."""
    path = tmp_path / "project.daodan"
    project_file.create(path)
    with closing(project_file.open_project(path, write=True)) as db:
        _base(db)
        for number, species in enumerate(node_model.SPECIES, 1):
            _node(db, number, species)
        assert db.execute("SELECT count(*) FROM nodes").fetchone()[0] == len(node_model.SPECIES) == 24
        with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
            _node(db, 100, "drago")


def test_the_foreign_keys_hold_on_every_connection_also_read_only(tmp_path):
    path = tmp_path / "project.daodan"
    project_file.create(path)
    with closing(project_file.open_project(path)) as db:
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert db.execute("PRAGMA trusted_schema").fetchone()[0] == (0 if project_file.untrusted_schema_allowed() else 1)
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            db.execute("INSERT INTO objects VALUES ('x', 'node')")
    with closing(project_file.open_project(path, write=True)) as db:
        _base(db)  # the JSON CHECKs of the DDL run on this connection
        with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
            db.execute("INSERT INTO versions VALUES (1, 'missing', 1, NULL, 1)")


# ---------------------------------------------------------------------------------------------------------------
# The writer: creation and revisions, with the integrity checks

SOURCE = {"git_commit": "a" * 40, "git_committed_at": "2026-11-28T09:00:00+00:00"}
ANALYSIS = {"daodan_version": "1.4.1", "config": {"run_id": "r1"}}


def _node_row(object_id, name, species, parent=None):
    return {"id": object_id, "kind": "node", "fields": {"parent_id": parent, "name": name, "species": species,
                                                        "position": "interno", "status": "confermato",
                                                        "abstraction": "concreto", "attributes": {}}}


def _rows():
    """A folder, a file in it, two of its symbols, a call between them and a flow of two steps along it."""
    return [_node_row("dir", "src", "cartella"), _node_row("file", "a.py", "file", "dir"),
            _node_row("run", "run", "simbolo", "file"), _node_row("helper", "helper", "simbolo", "file"),
            {"id": "call", "kind": "edge", "fields": {"source_id": "run", "target_id": "helper", "kind": "chiama",
                                                      "grade": "confirmed", "attributes": {"site": "src/a.py:3"}},
             "evidence": [{"kind": "source", "locator": "src/a.py", "start_line": 3}]},
            {"id": "flow", "kind": "flow", "fields": {"name": "Pagamento", "attributes": {}}},
            {"id": "variant", "kind": "variant", "fields": {"flow_id": "flow", "name": "predefinita"},
             "endpoints": [{"role": "entry", "node_id": "run"}]},
            {"id": "s1", "kind": "step", "fields": {"variant_id": "variant", "display_order": 0, "label": "chiama"},
             "edges": ["call"], "transitions": [{"to_step_id": "s2"}]},
            {"id": "s2", "kind": "step", "fields": {"variant_id": "variant", "display_order": 1, "label": "torna"},
             "edges": ["call"]}]


def _project(tmp_path) -> Path:
    path = tmp_path / "project.daodan"
    project_file.create(path, name="demo", source=SOURCE, analysis=ANALYSIS, rows=_rows(), author="ada")
    return path


def _dump(db) -> dict:
    tables = [name for (name,) in db.execute("SELECT name FROM sqlite_schema WHERE type = 'table' ORDER BY name")]
    return {table: sorted(db.execute(f"SELECT * FROM {table}"), key=repr) for table in tables}


def test_artifact_cannot_cite_missing_or_superseded_records(tmp_path):
    with closing(project_file.open_project(_project(tmp_path), write=True)) as db:
        def commit(**kwargs):
            return project_file.commit(db, expected_head=project_file.head(db), kind="analysis", author="ada",
                                       summary="tool", **kwargs)

        node = _node_row("page", "Home", "schermata")
        proof = {"kind": "artifact", "locator": "/alerts/0", "record_id": "result"}
        node["evidence"] = [proof]
        record = {"kind": "record", "id": "result", "fields": {"kind": "zap", "payload": {"alerts": [{"risk": "Low"}]}}}
        before = _dump(db)
        with pytest.raises(ProjectError, match="evidenza"):
            commit(opened=[node])
        assert _dump(db) == before
        commit(opened=[node, record])
        before = _dump(db)
        version = project_file.state(db)["result"]["version_id"]
        with pytest.raises(ProjectError, match="evidenza"):
            commit(closed=["result"])
        assert _dump(db) == before
        node["evidence"] = [{"kind": "artifact", "record_version": version, "locator": "/alerts/0"}]
        with pytest.raises(ProjectError, match="evidenza"):
            commit(closed=["result", "page"], opened=[node, record])
        assert _dump(db) == before


def test_a_minimal_project_is_created_and_read_back(tmp_path):
    path = _project(tmp_path)
    assert sorted(item.name for item in tmp_path.iterdir()) == ["project.daodan"]
    with closing(project_file.open_project(path)) as db:
        assert project_file.head(db) == 1
        assert db.execute("SELECT name, head_rev FROM project").fetchone() == ("demo", 1)
        kind, author, parent, created = db.execute("SELECT kind, author, parent_rev, created_at FROM revisions").fetchone()
        assert (kind, author, parent) == ("analysis", "ada", None) and created.endswith("+00:00")
        found = project_file.state(db)
        assert sorted(found) == sorted(row["id"] for row in _rows())
        assert found["file"]["fields"]["parent_id"] == "dir"
        assert found["call"]["evidence"] == [{"kind": "source", "locator": "src/a.py", "start_line": 3, "end_line": None,
                                              "symbol": None, "blob_ref": None}]
        assert found["variant"]["endpoints"] == [{"role": "entry", "node_id": "run", "description": None}]
        assert found["s1"]["edges"] == ["call"] and found["s1"]["transitions"] == [{"to_step_id": "s2", "condition": None}]
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    with pytest.raises(ProjectError, match="esiste già"):
        project_file.create(path, name="demo", source=SOURCE, analysis=ANALYSIS, rows=_rows())


def test_a_project_that_breaks_its_integrity_is_never_created(tmp_path):
    path = tmp_path / "project.daodan"
    with pytest.raises(ProjectError, match="padre non è un nodo attivo"):
        project_file.create(path, name="demo", source=SOURCE, analysis=ANALYSIS,
                            rows=[_node_row("file", "a.py", "file", "dir"), _node_row("dir", "src", "cartella", "gone"),
                                  {"id": "gone", "kind": "gap", "fields": {"description": "x", "cause": "x"}}])
    assert list(tmp_path.iterdir()) == []


def test_the_network_answers_are_a_log_whose_last_row_of_a_host_holds_and_no_author_is_rewritten(tmp_path):
    path = tmp_path / "project.daodan"
    project_file.create(path)
    with closing(project_file.open_project(path, write=True)) as db:
        first = project_file.keep_answer(db, "Git.Example.com", "always", "ada")
        project_file.keep_answer(db, "bad.example.com", "always", "bob")
        last = project_file.keep_answer(db, "bad.example.com", "block", "ada")  # the latest answer of the host holds
        held = project_file.answers(db)
        assert held == [last, first] and all(row["answered_at"].endswith("+00:00") for row in held)
        assert [(row["host"], row["answer"], row["author"]) for row in held] == [
            ("bad.example.com", "block", "ada"), ("git.example.com", "always", "ada")]
        # a fingerprint names one row by its content, author and instant, and no other
        prints = {project_file.fingerprint("network", row) for row in project_file.answer_log(db)}
        assert len(prints) == 3 and project_file.fingerprint("network", {**last, "author": "bob"}) not in prints
        assert project_file.fingerprint("commands", last) not in prints
        with pytest.raises(ProjectError, match="always, block"):
            project_file.keep_answer(db, "x.example.com", "once", "ada")
        for row in (("x.example.com", "maybe", "ada", "t"), ("X.example.com", "always", "ada", "t"),
                    ("x.example.com", "always", "", "t")):
            with pytest.raises(sqlite3.IntegrityError):
                db.execute("INSERT INTO network_answers (host, answer, author, answered_at) VALUES (?, ?, ?, ?)", row)
        # bob's answers wait (the caller says which: `waiting`): ada confirms two, the third is forgotten
        for host, said in (("a.example.com", "always"), ("b.example.com", "block"), ("c.example.com", "always")):
            project_file.keep_answer(db, host, said, "bob")
        waiting = ["a.example.com", "b.example.com", "c.example.com"]
        before = project_file.answer_log(db)
        with pytest.raises(ProjectError, match="nessuna risposta da confermare per git.example.com"):
            project_file.adopt(db, ["a.example.com", "git.example.com"], "ada", waiting)  # all or nothing
        assert project_file.answer_log(db) == before
        confirmed = project_file.adopt(db, ["B.example.com", "a.example.com"], "ada", waiting)
        assert [(row["host"], row["answer"], row["author"]) for row in confirmed] == [
            ("a.example.com", "always", "ada"), ("b.example.com", "block", "ada")]
        assert [row["host"] for row in project_file.answers(db)] == [
            "a.example.com", "b.example.com", "bad.example.com", "git.example.com"]
        log = project_file.answer_log(db)
        assert log[:len(before)] == before  # nothing changed or deleted: bob's rows are there, by bob
        assert [(row["host"], row["answer"], row["author"]) for row in log[len(before):]] == [
            ("a.example.com", "always", "ada"), ("b.example.com", "block", "ada"), ("c.example.com", "forget", "ada")]
        assert project_file.path_of(db) == path.resolve()


def test_a_file_with_the_network_answers_alone_is_no_project_yet_and_the_first_analysis_fills_it(tmp_path):
    path = tmp_path / "project.daodan"
    assert not project_file.started(path)
    project_file.create(path)
    with closing(project_file.open_project(path, write=True)) as db:
        project_file.keep_answer(db, "git.example.com", "always", "ada")
    assert not project_file.started(path)
    project_file.create(path, name="demo", source=SOURCE, analysis=ANALYSIS, rows=_rows(), author="daodan")
    assert project_file.started(path)
    with closing(project_file.open_project(path)) as db:
        assert project_file.head(db) == 1 and [row["host"] for row in project_file.answers(db)] == [
            "git.example.com"]
    with pytest.raises(ProjectError, match="esiste già"):
        project_file.create(path, name="demo", source=SOURCE, analysis=ANALYSIS, rows=_rows())
    with pytest.raises(ProjectError, match="esiste già"):
        project_file.create(path)


COMMAND = {"kind": "tests", "root": ".", "runner": "pytest", "argv": ["pytest", "-q"], "by": "user", "author": "ada",
           "stated_at": "2026-11-28T10:00:00+00:00"}


def test_the_commands_and_the_choice_are_logs_whose_last_row_holds_with_author_and_instant(tmp_path):
    """`add_command` adds one row, read and written in one transaction; the DDL refuses one that breaks its rules,
    and the log stays as it was. A command confirmed or removed, and a choice changed or forgotten, is a new row."""
    path = tmp_path / "project.daodan"
    project_file.ensure(path)
    project_file.ensure(path)  # there already: no error
    start = {"kind": "starts", "root": "web", "argv": ["npm", "run", "dev"], "port": 5173, "surface": "web",
             "by": "assistant", "author": "bob", "stated_at": "2026-11-28T11:00:00+00:00"}
    with closing(project_file.open_project(path, write=True)) as db:
        assert project_file.commands_kept(db) == [] and project_file.choice_kept(db) is None
        assert project_file.add_command(db, lambda rows: ("set", start)) == (start, [start])
        assert project_file.add_command(db, lambda rows: ("set", COMMAND)) == (COMMAND, [start, COMMAND])
        for bad in ({**COMMAND, "kind": "lint"}, {**COMMAND, "runner": None}, {**start, "runner": "npm"},
                    {**COMMAND, "argv": []}, {**start, "port": 0}, {**COMMAND, "by": "ci"}, {**COMMAND, "author": ""}):
            with pytest.raises(ProjectError, match="comando non valido"):
                project_file.add_command(db, lambda rows, bad=bad: ("set", bad))
        with pytest.raises(ProjectError, match="azione sconosciuta"):
            project_file.add_command(db, lambda rows: ("drop", COMMAND))
        with pytest.raises(ValueError, match="no"):  # what `decide` raises leaves the log as it was
            project_file.add_command(db, lambda rows: (_ for _ in ()).throw(ValueError("no")))
        assert project_file.commands_kept(db) == [start, COMMAND]
        # ada confirms bob's proposal: a new row by ada; bob's stays in the log, by bob
        mine = {**start, "by": "user", "proposed_by": "assistant", "author": "ada", "stated_at": "2026-11-28T12:00:00+00:00"}
        assert project_file.add_command(db, lambda rows: ("confirm", mine))[1] == [mine, COMMAND]  # where it was
        gone = {**COMMAND, "author": "carla", "stated_at": "2026-11-28T13:00:00+00:00"}
        assert project_file.add_command(db, lambda rows: ("remove", gone))[1] == [mine]
        assert project_file.command_log(db) == [{"action": "set", **start}, {"action": "set", **COMMAND},
                                                {"action": "confirm", **mine}, {"action": "remove", **gone}]
        assert project_file.fingerprint("commands", mine) != project_file.fingerprint("commands", start)
        project_file.keep_choice(db, [], "ada")
        held = project_file.keep_choice(db, [{"kind": "tests", "root": ".", "source": None}], "bob")
        assert held == project_file.choice_kept(db)
        assert (held["choices"], held["author"]) == ([{"kind": "tests", "root": ".", "source": None}], "bob")
        assert held["chosen_at"].endswith("+00:00")
        with pytest.raises(ProjectError, match="scelta non valida"):
            project_file.keep_choice(db, [], "")
        assert project_file.keep_choice(db, None, "ada") is None and project_file.choice_kept(db) is None
        assert [(choices, author) for choices, author in db.execute(
            "SELECT choices_json, author FROM command_choice ORDER BY entry_id")] == [
            ("[]", "ada"), ('[{"kind": "tests", "root": ".", "source": null}]', "bob"), (None, "ada")]
    assert not project_file.started(path)  # outside the revisions: the first analysis fills the file


STEP_S1 = {"id": "s1", "kind": "step", "fields": {"variant_id": "variant", "display_order": 0, "label": "chiama"},
           "edges": ["call"], "transitions": [{"to_step_id": "s3"}]}


@pytest.mark.parametrize(("change", "cause"), [
    ({"closed": ["dir"], "opened": [_node_row("dir", "src", "cartella", "file")]}, "ciclo"),
    ({"closed": ["dir"]}, "padre non è un nodo attivo"),
    ({"opened": [{"id": "lost", "kind": "edge", "fields": {"source_id": "file", "target_id": "gone", "kind": "usa",
                                                           "grade": "confirmed"}}]}, "estremo dell'arco"),
    ({"closed": ["s1"], "opened": [{"id": "variant2", "kind": "variant", "fields": {"flow_id": "flow", "name": "altra"}},
                                   {"id": "s3", "kind": "step", "edges": ["call"],
                                    "fields": {"variant_id": "variant2", "display_order": 0, "label": "x"}}, STEP_S1]},
     "transizione va a un passo che non è della stessa variante"),
])
def test_a_revision_that_breaks_the_integrity_is_refused_and_the_file_stays_as_it_was(tmp_path, change, cause):
    path = _project(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        db.execute("INSERT INTO objects VALUES ('gone', 'node')")  # an object with no active version
        before = _dump(db)
        with pytest.raises(ProjectError, match=cause):
            project_file.commit(db, expected_head=1, kind="manual", author="ada", summary="prova", **change)
        assert _dump(db) == before and project_file.head(db) == 1


def test_a_revision_closes_and_opens_versions_and_moves_the_head(tmp_path):
    path = _project(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        renamed = _node_row("file", "b.py", "file", "dir")
        assert project_file.commit(db, expected_head=1, kind="manual", author="ada", summary="rinomina",
                                   closed=["file"], opened=[renamed]) == 2
        assert project_file.state(db)["file"]["fields"]["name"] == "b.py"
        assert project_file.state(db, 1)["file"]["fields"]["name"] == "a.py"
        assert db.execute("SELECT parent_rev, analysis_id FROM revisions WHERE rev = 2").fetchone() == (1, 1)
        with pytest.raises(ProjectError, match="è un node, non un edge"):
            project_file.commit(db, expected_head=2, kind="manual", author="ada", summary="x", closed=["dir"],
                                opened=[{"id": "dir", "kind": "edge", "fields": {"source_id": "file", "target_id": "run",
                                                                                 "kind": "usa", "grade": "confirmed"}}])
        assert project_file.head(db) == 2


def test_of_two_writers_from_the_same_head_the_second_is_refused(tmp_path):
    path = _project(tmp_path)
    with closing(project_file.open_project(path, write=True)) as first, \
            closing(project_file.open_project(path, write=True)) as second:
        assert project_file.head(first) == project_file.head(second) == 1
        project_file.commit(first, expected_head=1, kind="manual", author="ada", summary="prima",
                            closed=["file"], opened=[_node_row("file", "b.py", "file", "dir")])
        with pytest.raises(ProjectError, match="la testa è cambiata, rileggi"):
            project_file.commit(second, expected_head=1, kind="manual", author="bob", summary="seconda",
                                closed=["file"], opened=[_node_row("file", "c.py", "file", "dir")])
        assert project_file.state(second)["file"]["fields"]["name"] == "b.py"


# ---------------------------------------------------------------------------------------------------------------
# Manual edits, conflicts at the next analysis and their resolution (the example of the spec, R1-R4)


HASHES = {"src/a.py": "1" * 64, "src/b.py": "2" * 64}


def _envelope(label="Pagamento", grade="confirmed", languages=("Python",), module="core", declared=False):
    """A module with a file and two symbols, a call between the files and the flow «label» from `run` to `helper`."""
    def entity(ref, kind, name, **fields):
        found = {"ref": ref, "type": kind, "name": name, "description": "", "evidence": [], "location": "internal", **fields}
        found["species"] = node_model.species_of(found)
        return found
    entities = [entity("directory:src", "directory", "src", path="src"),
                entity("file:src/a.py", "file", "a.py", path="src/a.py"),
                entity("file:src/b.py", "file", "b.py", path="src/b.py"),
                entity("module:core", "module", module, status="confirmed", description="Il nucleo",
                       languages=list(languages), **({"provenance": "declared"} if declared else {})),
                entity("symbol:src/a.py::run", "symbol", "run", path="src/a.py"),
                entity("symbol:src/b.py::helper", "symbol", "helper", path="src/b.py")]
    return {"entities": entities,
            "relations": [{"ref": "calls:file:src/a.py->file:src/b.py", "kind": "calls", "source": "file:src/a.py",
                           "target": "file:src/b.py", "status": grade, "evidence": [{"path": "src/a.py", "line": 2}]}],
            "memberships": [{"member": "file:src/a.py", "group": "directory:src", "view": "physical"},
                            {"member": "file:src/b.py", "group": "directory:src", "view": "physical"},
                            {"member": "file:src/a.py", "group": "module:core", "view": "logical"}],
            "flows": [{"ref": "flow:pay", "entry": "symbol:src/a.py::run", "label": label, "complete": True,
                       "steps": [{"source": "symbol:src/a.py::run", "target": "symbol:src/b.py::helper", "type": "chiama",
                                  "origin": "statico", "site": "src/a.py:2"}], "gaps": []}],
            "gaps": []}


def _analysed(tmp_path) -> Path:
    path = tmp_path / "project.daodan"
    project_file.create(path, name="demo", source={"git_commit": "a" * 40}, analysis=ANALYSIS,
                        rows=project_rows.assign(project_rows.from_envelope(_envelope(), HASHES), {}), author="daodan")
    return path


def _reanalyse(db, **change) -> int:
    return project_file.analyse(db, rows=project_rows.from_envelope(_envelope(**change), HASHES), hashes=HASHES,
                                source={"git_commit": "a" * 40}, analysis=ANALYSIS, author="daodan")


def _object(db, key):
    (found,) = [row["id"] for row in project_file.state(db).values() if project_rows._key(row) == key]
    return found


def test_history_fields_include_past_attributes_and_choices_on_edges_and_steps(tmp_path):
    with closing(project_file.open_project(_analysed(tmp_path), write=True)) as db:
        module, edge, flow = "module:core", "calls:file:src/a.py->file:src/b.py", "flow:pay"
        module_id = project_file.find(db, module)
        _reanalyse(db, label="Ordine")
        _reanalyse(db, label="Ordine", languages=())
        _reanalyse(db, label="Ordine", languages=())
        assert [item["rev"] for item in project_file.object_history(db, module_id)] == [1, 3]
        fields = project_file.object_fields(db, module_id)["fields"]
        assert "/attributes/languages" in fields and "/status" in fields
        assert "/attributes/identity" not in fields and "/parent_id" not in fields
        step, = project_file.object_fields(db, project_file.find(db, flow))["steps"]
        assert step["order"] == 0 and step["label"] == "chiama"
        for ref, pointer in ((module, "/status"), (flow, "/attributes/complete"), (edge, "/grade"), (step["ref"], "/label")):
            oid = project_file.find(db, ref)
            before = project_file.head(db)
            assert pointer in project_file.object_fields(db, oid)["fields"]
            project_file.confirm_field(db, object_id=oid, field_path=pointer, author="ada", base_rev=before)
            assert project_file.changes(db, before, before + 1)["changed"] == []
            assert project_file.history(db)[-1]["edits"][0]["key"] == ref
            assert project_file.field_history(db, oid, pointer)[-1]["confirmed_by"] == "ada"
        edge_id = project_file.find(db, edge)
        _reanalyse(db, grade="inferred")
        assert project_file.find(db, edge) == edge_id
        for view in (project_file.applied(_envelope(grade="inferred"), db), project_rows.to_envelope(db)):
            relation = next(item for item in view["relations"] if item["ref"] == edge)
            assert relation["status"] == "confirmed" and relation["field_provenance"]["grade"]["confirmed_by"] == "ada"


def test_a_moved_call_keeps_the_edge_step_and_confirmations_but_updates_the_citation(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        step, = [row for row in project_file.state(db).values() if row["kind"] == "step"]
        edge, = step["edges"]
        project_file.confirm_field(db, object_id=edge, field_path="/grade", author="ada", base_rev=1)
        project_file.confirm_field(db, object_id=step["id"], field_path="/label", author="bob", base_rev=2)
        env = _envelope()
        env["flows"][0]["steps"][0].update(site="src/a.py:12")
        hashes = {**HASHES, "src/a.py": "9" * 64}
        project_file.analyse(db, rows=project_rows.from_envelope(env, hashes), hashes=hashes,
                             source={"git_commit": "b" * 40}, analysis=ANALYSIS, author="daodan")
    with closing(project_file.open_project(path)) as db:
        assert not project_file.conflicts(db)
        assert [project_file.state(db, rev)[edge]["evidence"][0]["start_line"] for rev in (3, 4)] == [2, 12]
        assert project_rows.to_envelope(db)["flows"][0]["steps"][0]["site"] == "src/a.py:12"
        assert project_file.state(db)[step["id"]]["edges"] == [edge]
        change = project_file.object_history(db, edge)[-1]
        assert change["change"] == "changed" and change["evidence"] and "site" in change["fields"]
        assert project_file.field_history(db, edge, "/grade")[-1]["confirmed_by"] == "ada"
        assert project_file.field_history(db, step["id"], "/label")[-1]["confirmed_by"] == "bob"
        assert project_file.changes(db, 3, 4)["added"] == project_file.changes(db, 3, 4)["removed"] == []


@pytest.mark.parametrize("old,new,kept", [
    (["a:1", "a:5"], ["a:5", "a:3"], {"a:5": "a:5", "a:3": "a:1"}),
    (["a:1", "a:5"], ["a:5", "a:8"], {"a:5": "a:5"}),  # the new line is past the exact one: another call, or a shift
    (["a:1", "a:5"], ["a:8", "a:9"], {}),
    (["a:1"], ["a:8", "a:9"], {}),
    (["a:1", "a:5"], ["a:8"], {}),
    (["a:1"], ["b:1"], {}),
    (["a"], ["a:1"], {}),
])
def test_exact_sites_match_first_and_a_line_shift_must_be_unambiguous(tmp_path, old, new, kept):
    def rows(sites):
        env = _envelope()
        flow = env["flows"][0]
        flow["steps"] = [{**flow["steps"][0], "site": site} for site in sites]
        return project_rows.from_envelope(env, HASHES)

    def sites(rows):
        return {row["fields"]["attributes"]["site"]: row["id"] for row in rows
                if row["kind"] == "edge" and "site" in row["fields"]["attributes"]}

    path = tmp_path / "sites.daodan"
    project_file.create(path, name="demo", source={"git_commit": "a" * 40}, analysis=ANALYSIS,
                        rows=project_rows.assign(rows(old), {}))
    with closing(project_file.open_project(path)) as db:
        before = sites(project_file.state(db).values())
        after = sites(project_rows.reconcile(db, 1, rows(new), HASHES))
        assert {place: prior for place, oid in after.items() for prior, prev in before.items() if oid == prev} == kept


@pytest.mark.parametrize("old,new,kept", [
    ([(2, 4)], [(9, 4)], {9: 2}),
    ([(2, 4), (5, 8)], [(9, 4), (12, 8)], {9: 2, 12: 5}),  # the column tells two buttons apart
    ([(2, 4), (5, 4)], [(2, 4), (9, 4)], {2: 2, 9: 5}),
    ([(2, 4), (5, 4)], [(9, 4), (12, 4)], {}),
    ([(2, 4)], [(9, 4), (12, 4)], {}),
    ([(2, 4), (5, 4)], [(9, 4)], {}),
    ([(2, 4), (5, 4)], [(5, 4), (8, 4)], {5: 5}),  # a shift equal to their distance: the two never exchange their ids
])
@pytest.mark.parametrize("name", ["run", "function@{0}:{1}"], ids=["named", "called after its place"])
def test_a_moved_binding_keeps_the_flow_its_steps_and_its_handler_only_when_it_is_unambiguous(tmp_path, name, old, new, kept):
    def rows(places):
        env = _envelope()
        handler, flow = env["entities"][4], env["flows"][0]
        refs = {place: f"symbol:src/a.py::{name.format(*place)}" for place in places}
        env["entities"] = [*env["entities"], *({**handler, "ref": ref, "name": ref.rpartition("::")[2]}
                                               for ref in dict.fromkeys(refs.values()) if ref != handler["ref"])]
        env["flows"] = [{**flow, "ref": f"flow:{line}:{column}", "entry": ref, "site": f"src/a.py:{line}", "column": column,
                         "event": "click", "steps": [{**flow["steps"][0], "source": ref,  # `run` holds one call, a handler in place its own
                                                      "site": f"src/a.py:{line if 'function' in ref else 40}"}]}
                        for (line, column), ref in refs.items()]
        return project_rows.from_envelope(env, HASHES)

    def found(db, rev):
        state = project_file.state(db, rev)
        steps = {state[row["fields"]["variant_id"]]["fields"]["flow_id"]: row["id"] for row in state.values() if row["kind"] == "step"}
        entries = {row["fields"]["flow_id"]: row["endpoints"][0]["node_id"] for row in state.values() if row["kind"] == "variant"}
        return {int(row["fields"]["attributes"]["site"].rpartition(":")[2]): (row["id"], entries[row["id"]], steps[row["id"]])
                for row in state.values() if row["kind"] == "flow"}

    path = tmp_path / "bindings.daodan"
    project_file.create(path, name="demo", source={"git_commit": "a" * 40}, analysis=ANALYSIS,
                        rows=project_rows.assign(rows(old), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        first = found(db, 1)
        project_file.analyse(db, rows=rows(new), hashes=HASHES, source={"git_commit": "b" * 40}, analysis=ANALYSIS, author="daodan")
        second = found(db, 2)
        assert {line: before for line, ids in second.items() for before, was in first.items() if ids[0] == was[0]} == kept
        for line, before in kept.items():
            assert second[line] == first[before]
        fresh = {ids[0] for line, ids in second.items() if line not in kept}
        assert len(fresh) == len(second) - len(kept) and not fresh & {ids[0] for ids in first.values()}


def _bindings(*places, name="function@{0}:{1}", file="src/a.py", **fields):
    """The rows of `_envelope` with one flow for each (line, column) of `places`, whose handler is called `name`."""
    env = _envelope()
    handler, flow = env["entities"][4], env["flows"][0]
    refs = {place: f"symbol:src/a.py::{name.format(*place)}" for place in places}
    env["entities"] = [*env["entities"], *({**handler, "ref": ref, "name": ref.rpartition("::")[2]}
                                           for ref in dict.fromkeys(refs.values()) if ref != handler["ref"])]
    env["flows"] = [{**flow, "ref": f"flow:{file}:{line}:{column}", "entry": ref, "site": f"{file}:{line}", "column": column,
                     "event": "click", **fields, "steps": [{**flow["steps"][0], "source": ref, "site": f"src/a.py:{line}"}]}
                    for (line, column), ref in refs.items()]
    return project_rows.from_envelope(env, HASHES)


def _recorded(path, *revisions):
    """A project file with one analysis for each of `revisions`, and the flow ids by line after each."""
    project_file.create(path, name="demo", source={"git_commit": "a" * 40}, analysis=ANALYSIS,
                        rows=project_rows.assign(revisions[0], {}))
    out = []
    with closing(project_file.open_project(path, write=True)) as db:
        for rows in revisions[1:]:
            project_file.analyse(db, rows=rows, hashes=HASHES, source={"git_commit": "b" * 40}, analysis=ANALYSIS, author="daodan")
        for rev in range(1, len(revisions) + 1):
            out.append({row["fields"]["attributes"]["site"]: row["id"] for row in project_file.state(db, rev).values()
                        if row["kind"] == "flow"})
    return out


@pytest.mark.parametrize("name", ["run", "function@{0}:{1}"], ids=["named", "called after its place"])
@pytest.mark.parametrize("between", [[], [(15, 4), (20, 4)]], ids=["removed", "ambiguous"])
def test_an_object_that_had_two_keys_comes_back_under_one_of_them(tmp_path, name, between):
    first, moved, _, back = _recorded(tmp_path / "back.daodan", *(
        _bindings(*places, name=name) for places in ([(10, 4)], [(11, 4)], between, [(10, 4), (11, 4)])))
    assert first["src/a.py:10"] == moved["src/a.py:11"] == back["src/a.py:11"] != back["src/a.py:10"]


@pytest.mark.parametrize("before,after", [
    ({}, {"file": "src/b.py"}), ({}, {"event": "submit"}), ({"shape": "jsx"}, {"shape": "listener"}),
], ids=["another file", "another event", "another shape"])
def test_a_binding_that_changes_more_than_its_line_is_another_flow(tmp_path, before, after):
    first, second = _recorded(tmp_path / "other.daodan", _bindings((2, 4), name="run", **before), _bindings((9, 4), name="run", **after))
    assert not set(first.values()) & set(second.values())


@pytest.mark.parametrize("field,values", [("route", ("/a", "/b")), ("condition", ("if ready", "if late"))])
def test_a_moved_call_with_another_route_or_condition_is_another_call(tmp_path, field, values):
    def rows(site, value):
        env = _envelope()
        env["flows"][0]["steps"][0].update(site=site, **{field: value})
        return project_rows.from_envelope(env, HASHES)

    def call(rows):
        edge, = [row for row in rows if row["kind"] == "edge" and "site" in row["fields"]["attributes"]]
        assert edge["fields"]["attributes"][field] in values
        return edge["id"]

    path = tmp_path / "calls.daodan"
    project_file.create(path, name="demo", source={"git_commit": "a" * 40}, analysis=ANALYSIS,
                        rows=project_rows.assign(rows("a:1", values[0]), {}))
    with closing(project_file.open_project(path)) as db:
        first = call(project_file.state(db).values())
        assert call(project_rows.reconcile(db, 1, rows("a:8", values[0]), HASHES)) == first
        assert call(project_rows.reconcile(db, 1, rows("a:8", values[1]), HASHES)) != first


def test_a_function_called_after_its_place_inside_another_follows_both_lines(tmp_path):
    first, second = _recorded(tmp_path / "nested.daodan", _bindings((2, 4), name="function@1:2.function@{0}:{1}"),
                              _bindings((9, 4), name="function@8:2.function@{0}:{1}"))
    assert first["src/a.py:2"] == second["src/a.py:9"]


def test_a_handler_kept_only_for_a_persons_choice_is_no_candidate_for_a_moved_one(tmp_path):
    path = tmp_path / "gone.daodan"
    project_file.create(path, name="demo", source={"git_commit": "a" * 40}, analysis=ANALYSIS,
                        rows=project_rows.assign(_bindings((10, 4), (20, 4)), {}))

    def analyse(db, *places):
        project_file.analyse(db, rows=_bindings(*places), hashes=HASHES, source={"git_commit": "b" * 40}, analysis=ANALYSIS, author="daodan")

    with closing(project_file.open_project(path, write=True)) as db:
        named, sibling = (_object(db, f"symbol:src/a.py::function@{line}:4") for line in (10, 20))
        project_file.edit(db, object_id=named, field_path="/name", value="Deletes the account", author="ada", base_rev=1)
        analyse(db, (20, 4))  # the named one is deleted, and stays with an open conflict
        analyse(db, (25, 4))
        assert _object(db, "symbol:src/a.py::function@25:4") == sibling
        analyse(db)
        analyse(db, (77, 4))
        assert _object(db, "symbol:src/a.py::function@77:4") not in (named, sibling)
        assert project_file.state(db)[named]["fields"]["name"] == "Deletes the account"
        assert [one["object_id"] for one in project_file.conflicts(db) if one["open"]] == [named]


def test_a_moved_flow_keeps_the_name_a_person_gave_it(tmp_path):
    with closing(project_file.open_project(_analysed(tmp_path), write=True)) as db:
        env = _envelope()
        env["flows"][0].update(ref="flow:2", site="src/a.py:2", column=4, event="click")
        project_file.analyse(db, rows=project_rows.from_envelope(env, HASHES), hashes=HASHES, source={"git_commit": "a" * 40},
                             analysis=ANALYSIS, author="daodan")
        flow = _object(db, "flow:2")
        project_file.edit(db, object_id=flow, field_path="/name", value="Pay now", author="ada", base_rev=2)
        env["flows"][0].update(ref="flow:9", site="src/a.py:9")
        project_file.analyse(db, rows=project_rows.from_envelope(env, HASHES), hashes=HASHES, source={"git_commit": "b" * 40},
                             analysis=ANALYSIS, author="daodan")
        assert _object(db, "flow:9") == flow and not project_file.conflicts(db)
        assert project_file.state(db)[flow]["fields"]["name"] == "Pay now"
        assert [entry["value"]["value"] for entry in project_file.field_history(db, flow, "/attributes/site")] == [
            "src/a.py:2", "src/a.py:9"]


def test_the_reason_for_an_edit_survives_in_all_three_histories(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        project_file.edit(db, object_id=module, field_path="/name", value="Core", author="ada", base_rev=1,
                          summary="As in the manual")
    with closing(project_file.open_project(path)) as db:
        for entries in (project_file.history(db), project_file.object_history(db, module),
                        project_file.field_history(db, module, "/name")):
            assert entries[-1]["summary"] == "As in the manual"



def test_edits_name_the_person_without_claiming_the_proposal_or_its_classification(tmp_path):
    env = _envelope()
    core = next(item for item in env["entities"] if item["ref"] == "module:core")
    model = {"origin": "model", "producer": "runnable"}
    core.update(provenance="proposed", status="inferred", runnable=False, field_provenance={"runnable": model})
    path = tmp_path / "proposal.daodan"
    source = {"git_commit": "a" * 40}
    project_file.create(path, name="demo", source=source, analysis=ANALYSIS,
                        rows=project_rows.assign(project_rows.from_envelope(env, HASHES), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        project_file.edit(db, object_id=module, field_path="/name", value="Core", author="ada", base_rev=1)
        project_file.edit(db, object_id=module, field_path="/attributes/description", value="Note", author="bob", base_rev=2)
        project_file.analyse(db, rows=project_rows.from_envelope(env, HASHES), hashes=HASHES,
                             source=source, analysis=ANALYSIS, author="daodan")
        for result in (project_file.applied(env, db), project_rows.to_envelope(db)):
            node = next(item for item in result["entities"] if item["ref"] == "module:core")
            assert (node["provenance"], node["status"]) == ("proposed", "inferred")
            assert node["field_provenance"] == {
                "name": {"origin": "manual", "author": "ada"},
                "description": {"origin": "manual", "author": "bob"},
                "runnable": model,
            }
        project_file.release(db, object_id=module, field_path="/name", author="ada", base_rev=4)
        project_file.release(db, object_id=module, field_path="/attributes/description", author="bob", base_rev=5)
        node = next(item for item in project_rows.to_envelope(db)["entities"] if item["ref"] == "module:core")
        assert node["provenance"] == "proposed" and node["field_provenance"] == {"runnable": model}
        assert "manual" not in node and "base_provenance" not in project_file.read(db, module)["attributes"]
        # an edit never rewrites where the object came from: no version of the file says `manual`
        assert db.execute("SELECT count(*) FROM producers WHERE origin = 'manual'").fetchone() == (0,)


def _classified(**producers):
    """The envelope with `module:core` and a second module, both classified, each field by the producer given."""
    env = _envelope()
    core = next(item for item in env["entities"] if item["ref"] == "module:core")
    core.update(runnable=False, module_kind="library", field_provenance=producers)
    env["entities"].append({**core, "ref": "module:other", "name": "other"})
    return env


def test_a_producer_is_written_once_and_a_change_of_producer_alone_is_a_new_version(tmp_path):
    model = {"origin": "model", "producer": "runnable", "version": "10", "model": "m1"}
    path = tmp_path / "producers.daodan"
    source = {"git_commit": "a" * 40}
    project_file.create(path, name="demo", source=source, analysis=ANALYSIS, rows=project_rows.assign(
        project_rows.from_envelope(_classified(runnable=model, module_kind=model), HASHES), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        assert db.execute("SELECT origin, producer, version, model FROM producers WHERE origin = 'model'").fetchall() == \
            [("model", "runnable", "10", "m1")]  # four fields of two modules name one row
        assert db.execute("SELECT count(*), count(DISTINCT producer_id) FROM versions").fetchone()[1] == 1  # all `analysis`
        assert db.execute("SELECT count(*) FROM version_fields").fetchone() == (4,)
        module = _object(db, "module:core")
        assert "field_provenance" not in project_file.read(db, module)["attributes"]
        assert project_file.state(db, only=[module])[module]["sources"] == {"runnable": model, "module_kind": model}
        # the same values, the kind now declared by the project: only that field of the two modules changes hands
        declared = {"origin": "declared", "producer": "codebase-modules.json"}
        changed = project_rows.from_envelope(_classified(runnable=model, module_kind=declared), HASHES)
        assert project_file.analyse(db, rows=changed, hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan") == 2
        assert sorted(project_file.changes(db, 1, 2)["changed"]) == sorted([module, _object(db, "module:other")])
        assert project_file.state(db, 1, [module])[module]["sources"]["module_kind"] == model
        now = project_file.state(db, 2, [module])[module]
        assert now["sources"] == {"runnable": model, "module_kind": declared}
        assert now["fields"]["attributes"]["module_kind"] == "library"
        # an equal analysis writes nothing
        assert project_file.analyse(db, rows=changed, hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan") == 3
        assert project_file.changes(db, 2, 3) == {"added": [], "removed": [], "changed": []}
        assert db.execute("SELECT count(*) FROM producers").fetchone() == (3,)  # analysis, the model, the declaration
        # a hand edit of the name leaves the producers of the other fields as they were
        project_file.edit(db, object_id=module, field_path="/name", value="Nucleo", author="ada", base_rev=3)
        edited = project_file.state(db, only=[module])[module]
        assert (edited["provenance"], edited["sources"]) == (now["provenance"], now["sources"])
        node = next(item for item in project_rows.to_envelope(db)["entities"] if item["ref"] == "module:core")
        assert node["field_provenance"] == {"runnable": model, "module_kind": declared,
                                            "name": {"origin": "manual", "author": "ada"}}


def test_a_revision_with_a_producer_that_does_not_read_writes_nothing(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        now = project_file.state(db, only=[module])[module]
        known = db.execute("SELECT count(*) FROM producers").fetchone()
        for wrong in ({"producer": "runnable"}, {"origin": "model", "author": "ada"}, {"origin": "model", "model": 3}, "model"):
            with pytest.raises(ProjectError, match="produttore non valido|non valido"):
                project_file.commit(db, expected_head=1, kind="analysis", author="daodan", summary="x", closed=[module],
                                    opened=[{**now, "sources": {"runnable": wrong}}])
        assert project_file.head(db) == 1 and db.execute("SELECT count(*) FROM producers").fetchone() == known
        assert project_file.state(db, only=[module])[module]["version_id"] == now["version_id"]


def test_the_example_of_the_spec_rename_reanalyse_conflict_and_resolution(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        flow = _object(db, "flow:pay")
        # R2: a person renames the flow, on the same analysis
        assert project_file.edit(db, object_id=flow, field_path="/name", value="Pagamento a un contatto",
                                 author="ada", base_rev=1) == 2
        assert db.execute("SELECT rev, base_rev, action, base_json, value_json FROM manual_edits").fetchone() == \
            (2, 1, "set", '{"present": true, "value": "Pagamento"}', '{"present": true, "value": "Pagamento a un contatto"}')
        assert db.execute("SELECT analysis_id FROM revisions WHERE rev = 2").fetchone() == (1,)
        assert project_file.read(db, flow)["name"] == "Pagamento a un contatto"
        assert project_file.read(db, flow, 1)["name"] == "Pagamento"
        # R3: a new analysis that changes only an edge keeps the name chosen by hand
        edges = sorted(row["id"] for row in project_file.state(db).values() if row["kind"] == "edge")
        assert _reanalyse(db, grade="inferred") == 3
        # the grade is no part of an edge's identity: the same edges, one with a new version that says the new grade
        now = {row["id"]: row["fields"]["grade"] for row in project_file.state(db).values() if row["kind"] == "edge"}
        (edge,) = [object_id for object_id, grade in now.items() if grade == "inferred"]
        assert sorted(now) == edges and edge in project_file.changes(db, 2, 3)["changed"]
        assert project_file.changes(db, 2, 3)["added"] == [] and project_file.changes(db, 2, 3)["removed"] == []
        assert [project_file.read(db, edge, rev)["grade"] for rev in (2, 3)] == ["confirmed", "inferred"]
        assert db.execute("SELECT analysis_id FROM revisions WHERE rev = 3").fetchone() == (2,)
        assert project_file.read(db, flow)["name"] == "Pagamento a un contatto"
        assert project_file.conflicts(db) == []
        assert project_rows.to_envelope(db)["flows"][0]["field_provenance"] == {
            "label": {"origin": "manual", "author": "ada"}}
        assert flow not in project_file.changes(db, 2, 3)["changed"]
        # R4: the analysis proposes a third name: a conflict tied to the edit of R2, the choice still shown
        assert _reanalyse(db, grade="inferred", label="Pagare un contatto") == 4
        assert project_file.read(db, flow)["name"] == "Pagamento a un contatto"
        (conflict,) = project_file.conflicts(db)
        assert conflict["open"] and conflict["detected_rev"] == 4 and conflict["object_id"] == flow
        assert conflict["incoming"] == {"present": True, "value": "Pagare un contatto"}
        assert conflict["provenance"] == {"analysis": 3, "origin": "analysis", "producer": "daodan/visual@1"}
        assert conflict["edit_id"] == db.execute("SELECT edit_id FROM manual_edits WHERE rev = 2").fetchone()[0]
        assert _reanalyse(db, grade="inferred", label="Pagare un contatto") == 5  # the same value: no second conflict
        assert len(project_file.conflicts(db)) == 1
        # R5: the resolution, with its author; reopening R4 the conflict is open, from R5 on it holds the outcome
        assert project_file.resolve(db, conflict["conflict_id"], "incoming", author="bob") == 6
        assert project_file.read(db, flow)["name"] == "Pagare un contatto"
        assert db.execute("SELECT kind, author FROM revisions WHERE rev = 6").fetchone() == ("resolution", "bob")
        assert project_file.conflicts(db, 4)[0]["open"] and project_file.conflicts(db, 5)[0]["open"]
        (settled,) = project_file.conflicts(db, 6)
        assert not settled["open"] and settled["resolved_rev"] == 6
        assert _reanalyse(db, grade="inferred", label="Pagare un contatto") == 7
        assert project_file.read(db, flow)["name"] == "Pagare un contatto" and len(project_file.conflicts(db)) == 1


def test_a_confirmation_holds_as_a_choice_and_never_replaces_who_wrote_the_value(tmp_path):
    """The owner's example: R1 library, proposed by the model; R2 alfio confirms; R3 mario sets service; R4 alfio
    confirms. Each revision says who wrote the value and who confirmed it, apart, and the other fields keep theirs."""
    model = {"origin": "model", "producer": "runnable", "version": "10", "model": "m1"}
    other = {"origin": "model", "producer": "runnable", "version": "11", "model": "m2"}
    source, field = {"git_commit": "a" * 40}, "/attributes/module_kind"

    def rows(kind="library", by=model):
        env = _classified(runnable=model, module_kind=by)
        for item in env["entities"]:
            if item["ref"].startswith("module:"):
                item["module_kind"] = kind
        return project_rows.from_envelope(env, HASHES)

    def kind(db):
        node = next(item for item in project_rows.to_envelope(db)["entities"] if item["ref"] == "module:core")
        return node["module_kind"], node["field_provenance"], node.get("manual", False)

    path = tmp_path / "confirmed.daodan"
    project_file.create(path, name="demo", source=source, analysis=ANALYSIS, rows=project_rows.assign(rows(), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        version = project_file.state(db, only=[module])[module]["version_id"]
        assert kind(db) == ("library", {"runnable": model, "module_kind": model}, False)  # R1: a proposal, confirmed by no one
        with pytest.raises(ProjectError, match="non si conferma un valore che manca"):
            project_file.confirm_field(db, object_id=module, field_path="/attributes/absent", author="alfio", base_rev=1)
        # R2: the confirmation changes neither the value nor its producer, opens no version and holds
        assert project_file.confirm_field(db, object_id=module, field_path=field, author="alfio", base_rev=1) == 2
        assert project_file.state(db, only=[module])[module]["version_id"] == version
        assert db.execute("SELECT action, base_json, value_json, value_of FROM manual_edits WHERE rev = 2").fetchone() == \
            ("confirm", '{"present": true, "value": "library"}', '{"present": true, "value": "library"}', None)
        assert kind(db) == ("library", {"runnable": model, "module_kind": {**model, "confirmed_by": "alfio"}}, False)
        with pytest.raises(ProjectError, match="già confermato da alfio"):
            project_file.confirm_field(db, object_id=module, field_path=field, author="alfio", base_rev=2)
        # R3: mario sets another value: he wrote it, nobody confirmed it
        assert project_file.edit(db, object_id=module, field_path=field, value="service", author="mario", base_rev=2) == 3
        assert kind(db) == ("service", {"runnable": model, "module_kind": {"origin": "manual", "author": "mario"}}, True)
        # R4: alfio confirms mario's value: mario stays who wrote it
        assert project_file.confirm_field(db, object_id=module, field_path=field, author="alfio", base_rev=3) == 4
        (mario,) = db.execute("SELECT edit_id FROM manual_edits WHERE rev = 3").fetchone()
        assert db.execute("SELECT action, base_json, value_of FROM manual_edits WHERE rev = 4").fetchone() == \
            ("confirm", '{"present": true, "value": "library"}', mario)
        held = {"origin": "manual", "author": "mario", "confirmed_by": "alfio"}
        assert kind(db) == ("service", {"runnable": model, "module_kind": held}, True)
        # R5: an analysis with the base again, by another model: the choice holds with no conflict, the other field too
        assert project_file.analyse(db, rows=rows(by=other), hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan") == 5
        assert kind(db) == ("service", {"runnable": model, "module_kind": held}, True) and project_file.conflicts(db) == []
        # R6: the analysis brings a third value: a conflict on the confirmation, the confirmed value still shown
        assert project_file.analyse(db, rows=rows("tool", other), hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan") == 6
        (conflict,) = project_file.conflicts(db)
        assert conflict["open"] and conflict["incoming"] == {"present": True, "value": "tool"} and kind(db)[0] == "service"
        assert conflict["provenance"] == {"analysis": 3, **other}
        with pytest.raises(ProjectError, match="ha un conflitto aperto"):
            project_file.confirm_field(db, object_id=module, field_path=field, author="carla", base_rev=6)
        # R7: carla keeps the value held by hand: a confirmation by carla of mario's value, never a `set` of hers
        assert project_file.resolve(db, conflict["conflict_id"], "manual", author="carla") == 7
        resolution = project_file.history(db)[-1]
        assert resolution["opened"] == resolution["closed"] == 0
        assert project_file.object_history(db, module)[-1]["change"] is None
        assert project_file.conflicts(db, 6)[0]["open"] and project_file.conflicts(db)[0]["resolved_rev"] == 7
        assert db.execute("SELECT action, value_of FROM manual_edits WHERE rev = 7").fetchone() == ("confirm", mario)
        assert kind(db) == ("service", {"runnable": model, "module_kind": {**held, "confirmed_by": "carla"}}, True)
        # R8, R9: a fourth value, and bob takes it: the value is the analysis's, by its model, confirmed by bob
        assert project_file.analyse(db, rows=rows("plugin", other), hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan") == 8
        (again,) = [item for item in project_file.conflicts(db) if item["open"]]
        assert project_file.resolve(db, again["conflict_id"], "incoming", author="bob") == 9
        assert project_file.changes(db, 8, 9)["changed"] == [module]
        assert db.execute("SELECT action, value_of FROM manual_edits WHERE rev = 9").fetchone() == ("confirm", None)
        assert kind(db) == ("plugin", {"runnable": model, "module_kind": {**other, "confirmed_by": "bob"}}, False)
        # R10: the same value again keeps the confirmation; R11: released, the field follows the analysis, unconfirmed
        assert project_file.analyse(db, rows=rows("plugin", other), hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan") == 10
        assert kind(db)[1]["module_kind"] == {**other, "confirmed_by": "bob"} and not [c for c in project_file.conflicts(db) if c["open"]]
        assert project_file.release(db, object_id=module, field_path=field, author="bob", base_rev=10) == 11
        assert project_file.changes(db, 10, 11)["changed"] == []
        assert kind(db) == ("plugin", {"runnable": model, "module_kind": other}, False)
        # the history of the field alone, revision by revision: value, who wrote it, who confirmed it, what was done
        told = [(item["rev"], item["author"], item.get("action"), item["value"]["value"], item["producer"],
                 item.get("confirmed_by"), [(c["state"], c["incoming"]["value"]) for c in item["conflicts"]])
                for item in project_file.field_history(db, module, field)]
        by_mario = {"origin": "manual", "author": "mario"}
        assert told == [
            (1, "daodan", None, "library", model, None, []),
            (2, "alfio", "confirm", "library", model, "alfio", []),
            (3, "mario", "set", "service", by_mario, None, []),
            (4, "alfio", "confirm", "service", by_mario, "alfio", []),
            (6, "daodan", None, "service", by_mario, "alfio", [("opened", "tool")]),
            (7, "carla", "confirm", "service", by_mario, "carla", [("settled", "tool")]),
            (8, "daodan", None, "service", by_mario, "carla", [("opened", "plugin")]),
            (9, "bob", "confirm", "plugin", other, "bob", [("settled", "plugin")]),
            (11, "bob", "release", "plugin", other, None, []),
        ]
        assert [item["rev"] for item in project_file.field_history(db, module, "/attributes/runnable")] == [1]
        with pytest.raises(ProjectError, match="nessun oggetto"):
            project_file.field_history(db, "missing", field)
        # a confirmation that names a `set` of another value is refused, and nothing is written
        with pytest.raises(ProjectError, match="una conferma nomina una modifica"):
            project_file.commit(db, expected_head=11, kind="manual", author="eve", summary="x", edits=[
                {"object_id": module, "field_path": field, "action": "confirm", "base_rev": 11, "value_of": mario,
                 "base": {"present": True, "value": "plugin"}, "value": {"present": True, "value": "plugin"}}])
        assert project_file.head(db) == 11


@pytest.mark.parametrize("version", [None, "10", "11"])
def test_accepting_a_proposal_already_entered_by_hand_only_versions_a_change_of_producer(tmp_path, version):
    """The person has typed the proposed name while the conflict is open. The proposal can have a new producer."""
    source = {"git_commit": "a" * 40}

    def rows(name, producer_version):
        env = _envelope(module=name)
        if producer_version:
            core = next(item for item in env["entities"] if item["ref"] == "module:core")
            core["field_provenance"] = {"name": {"origin": "model", "producer": "runnable", "version": producer_version}}
        return project_rows.from_envelope(env, HASHES)

    path = tmp_path / "resolution.daodan"
    project_file.create(path, name="demo", source=source, analysis=ANALYSIS,
                        rows=project_rows.assign(rows("core", "10" if version else None), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        project_file.edit(db, object_id=module, field_path="/name", value="Uno", author="ada", base_rev=1)
        project_file.analyse(db, rows=rows("Due", version), hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan")
        conflict, = project_file.conflicts(db)
        project_file.edit(db, object_id=module, field_path="/name", value="Due", author="ada", base_rev=3)
        assert project_file.resolve(db, conflict["conflict_id"], "incoming", author="bob") == 5

    with closing(project_file.open_project(path)) as db:
        assert project_file.changes(db, 4, 5)["changed"] == ([module] if version == "11" else [])
        last = project_file.object_history(db, module)[-1]
        assert last["rev"] == 5 and last["fields"] == [] and last["edits"] == [{"field_path": "/name", "action": "confirm"}]
        assert last["producers"] == (["name"] if version == "11" else [])
        field = project_file.field_history(db, module, "/name")[-1]
        assert field["confirmed_by"] == "bob" and field["conflicts"][0]["state"] == "settled"
        assert field["producer"].get("version") == version and field["producer"]["origin"] != "manual"


def test_version_producer_survives_reopen_and_a_conflict_keeps_each_producer_with_its_value(tmp_path):
    path = _analysed(tmp_path)
    source = {"git_commit": "a" * 40}
    first = {"producer": "detector", "version": "2", "model": "one"}
    second = {**first, "model": "two"}
    other = {"origin": "model", "producer": "runnable", "version": "10"}

    def analyse(tool, name="core"):
        env = _envelope(module=name)
        core = next(node for node in env["entities"] if node["ref"] == "module:core")
        core.update(version_producer=tool, runnable=True, field_provenance={"runnable": other})
        return project_file.analyse(db, rows=project_rows.from_envelope(env, HASHES), hashes=HASHES,
                                    source=source, analysis=ANALYSIS, author="daodan")

    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        assert "version_producer" not in project_file.state(db)[module]  # an older file
        assert analyse(first) == 2
        project_file.confirm_field(db, object_id=module, field_path="/name", author="ada", base_rev=2)
        assert analyse(second) == 4
        changed = project_file.object_history(db, module)[-1]
        assert changed["origin"] and not changed["fields"]
        assert analyse(second) == 5
        assert not project_file.changes(db, 4, 5)["changed"]
    with closing(project_file.open_project(path, write=True)) as db:
        shown = next(node for node in project_rows.to_envelope(db)["entities"] if node["ref"] == "module:core")
        assert shown["version_producer"] == second
        assert shown["field_provenance"]["name"] == {"origin": "analysis", **second, "confirmed_by": "ada"}
        assert project_file.field_history(db, module, "/attributes/runnable")[-1]["producer"] == other
        assert analyse(first, "kernel") == 6
        conflict, = project_file.conflicts(db)
        assert conflict["provenance"]["model"] == "one"
        kept = project_file.field_history(db, module, "/name")[-1]
        assert kept["producer"]["model"] == "two" and kept["confirmed_by"] == "ada"
        assert project_file.resolve(db, conflict["conflict_id"], "incoming", author="bob") == 7
        assert project_file.field_history(db, module, "/name")[-1]["producer"]["model"] == "one"
        assert analyse(first, "kernel") == 8
        assert not project_file.changes(db, 7, 8)["changed"]


def test_a_confirmed_value_tells_who_brings_it_now_and_a_kept_value_never_takes_the_incoming_producer(tmp_path):
    """R1 the model v10 says library; R2 alfio confirms; R3 v11 says library too: the history tells the new producer
    under alfio's confirmation. R4 v10 says tool: a conflict, and the value kept still names v11, never v10. R5 bob
    takes tool: the field names v10. The object's own history tells each revision that changed it, and what."""
    v10 = {"origin": "model", "producer": "runnable", "version": "10", "model": "m1"}
    v11 = {"origin": "model", "producer": "runnable", "version": "11", "model": "m2"}
    source, field = {"git_commit": "a" * 40}, "/attributes/module_kind"

    def rows(kind, by):
        env = _classified(runnable=v10, module_kind=by)
        for item in env["entities"]:
            if item["ref"].startswith("module:"):
                item["module_kind"] = kind
        return project_rows.from_envelope(env, HASHES)

    def analyse(kind, by):
        return project_file.analyse(db, rows=rows(kind, by), hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan")

    def shown(db):
        node = next(item for item in project_rows.to_envelope(db)["entities"] if item["ref"] == "module:core")
        return node["module_kind"], node["field_provenance"]["module_kind"]

    path = tmp_path / "newer.daodan"
    project_file.create(path, name="demo", source=source, analysis=ANALYSIS, rows=project_rows.assign(rows("library", v10), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        assert project_file.confirm_field(db, object_id=module, field_path=field, author="alfio", base_rev=1) == 2
        assert analyse("library", v11) == 3
        assert shown(db) == ("library", {**v11, "confirmed_by": "alfio"})
        assert [(item["rev"], item.get("action"), item["producer"], item.get("confirmed_by"))
                for item in project_file.field_history(db, module, field)] == [
            (1, None, v10, None), (2, "confirm", v10, "alfio"), (3, None, v11, "alfio")]
        assert analyse("tool", v10) == 4
        (conflict,) = project_file.conflicts(db)
        assert conflict["provenance"]["version"] == "10" and project_file.read(db, module)["attributes"]["module_kind"] == "library"
        assert project_file.state(db, only=[module])[module]["sources"]["module_kind"] == v11
        assert shown(db) == ("library", {**v11, "confirmed_by": "alfio"})
        env = _classified(module_kind=v10)
        next(item for item in env["entities"] if item["ref"] == "module:core")["module_kind"] = "tool"
        node = next(item for item in project_file.applied(env, db)["entities"] if item["ref"] == "module:core")
        assert node["module_kind"] == "library" and node["field_provenance"]["module_kind"] == {**v11, "confirmed_by": "alfio"}
        assert project_file.resolve(db, conflict["conflict_id"], "incoming", author="bob") == 5
        assert shown(db) == ("tool", {**v10, "confirmed_by": "bob"})
        told = [(item["rev"], item["change"], item["fields"], item["producers"], [edit["action"] for edit in item["edits"]])
                for item in project_file.object_history(db, module)]
        # R4 kept the value and its producer: no version, no entry; at R5 a producer that changes with its value is the value's
        assert told == [(1, "added", [], [], []), (2, None, [], [], ["confirm"]), (3, "changed", [], ["module_kind"], []),
                        (5, "changed", ["module_kind"], [], ["confirm"])]


def test_any_field_but_a_reference_or_the_identity_is_followed_and_an_edge_is_found_by_its_key(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        module, edge = _object(db, "module:core"), project_file.find(db, "calls:file:src/a.py->file:src/b.py")
        assert project_file.state(db, only=[edge])[edge]["kind"] == "edge"
        for wrong in ("/parent_id", "/attributes/identity", "/attributes", "/nope", "status", "/status/x"):
            with pytest.raises(ProjectError, match="non è un"):
                project_file.fact(db, module, wrong)
        with pytest.raises(ProjectError, match="nessun oggetto"):
            project_file.fact(db, "missing", "/status")
        assert project_file.confirm_field(db, object_id=edge, field_path="/grade", author="alfio", base_rev=1) == 2
        assert project_file.confirm_field(db, object_id=module, field_path="/status", author="alfio", base_rev=2) == 3
        assert [item.get("confirmed_by") for item in project_file.field_history(db, edge, "/grade")] == [None, "alfio"]
        # the edge leaves and comes back: the object's history tells both, the same object
        row = project_file.state(db, only=[edge])[edge]
        project_file.commit(db, expected_head=3, kind="manual", author="ada", summary="via", closed=[edge])
        project_file.commit(db, expected_head=4, kind="manual", author="ada", summary="torna", opened=[row])
        assert [(item["rev"], item["change"]) for item in project_file.object_history(db, edge)] == [
            (1, "added"), (2, None), (4, "removed"), (5, "returned")]


def test_an_absent_field_is_not_a_null_one_and_release_follows_the_analysis_again(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        project_file.edit(db, object_id=module, field_path="/attributes/description", value=project_file.ABSENT,
                          author="ada", base_rev=1)
        assert "description" not in project_file.read(db, module)["attributes"]
        project_file.edit(db, object_id=module, field_path="/attributes/description", value=None, author="ada", base_rev=2)
        assert project_file.read(db, module)["attributes"]["description"] is None
        values = [json.loads(value) for (value,) in db.execute("SELECT value_json FROM manual_edits ORDER BY rev")]
        assert values == [{"present": False}, {"present": True, "value": None}]
        project_file.release(db, object_id=module, field_path="/attributes/description", author="ada", base_rev=3)
        assert project_file.read(db, module)["attributes"]["description"] == "Il nucleo"
        assert db.execute("SELECT action FROM manual_edits WHERE rev = 4").fetchone() == ("release",)
        _reanalyse(db)
        assert project_file.read(db, module)["attributes"]["description"] == "Il nucleo"
        with pytest.raises(ProjectError, match="non si toglie"):
            project_file.edit(db, object_id=module, field_path="/name", value=project_file.ABSENT, author="ada", base_rev=5)


def test_an_edit_on_a_list_compares_the_whole_field(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        with pytest.raises(ProjectError, match="un elenco si modifica intero"):
            project_file.edit(db, object_id=module, field_path="/attributes/languages/0", value="Go", author="ada", base_rev=1)
        project_file.edit(db, object_id=module, field_path="/attributes/languages", value=["Python", "Go"],
                          author="ada", base_rev=1)
        _reanalyse(db)  # the analysis brings the base again: the choice stays
        assert project_file.read(db, module)["attributes"]["languages"] == ["Python", "Go"] and not project_file.conflicts(db)
        _reanalyse(db, languages=("Go", "Python"))  # the same items in another order are another value
        assert project_file.read(db, module)["attributes"]["languages"] == ["Python", "Go"]
        (conflict,) = project_file.conflicts(db)
        assert conflict["incoming"] == {"present": True, "value": ["Go", "Python"]}


def test_an_edit_needs_the_head_it_was_made_on(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        flow = _object(db, "flow:pay")
        project_file.edit(db, object_id=flow, field_path="/name", value="Uno", author="ada", base_rev=1)
        with pytest.raises(ProjectError, match="la testa è cambiata"):
            project_file.edit(db, object_id=flow, field_path="/name", value="Due", author="bob", base_rev=1)


@pytest.mark.parametrize("keep", ["analysis", "incoming"])
def test_an_edited_object_the_analysis_removes_stays_with_a_conflict_and_comes_back_as_itself(tmp_path, keep):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        project_file.edit(db, object_id=module, field_path="/name", value="Nucleo", author="ada", base_rev=1)
        gone = _envelope()
        gone["entities"] = [item for item in gone["entities"] if item["ref"] != "module:core"]
        gone["memberships"] = [item for item in gone["memberships"] if item["group"] != "module:core"]
        project_file.analyse(db, rows=project_rows.from_envelope(gone, HASHES), hashes=HASHES, source={"git_commit": "a" * 40},
                             analysis=ANALYSIS, author="daodan")
        assert project_file.read(db, module)["name"] == "Nucleo"
        (conflict,) = project_file.conflicts(db)
        assert conflict["incoming"] == {"present": False} and conflict["provenance"]["object"] == "removed"
        assert project_file.resolve(db, conflict["conflict_id"], keep, author="ada") == 4
        assert project_file.read(db, module) is None
        assert db.execute("SELECT action FROM manual_edits WHERE rev = 4").fetchone() == ("release",)  # nothing to hold
        # the analysis brings the module again: the same object with its history, as the analysis says it
        assert _reanalyse(db) == 5
        assert _object(db, "module:core") == module and project_file.read(db, module)["name"] == "core"
        assert [item["open"] for item in project_file.conflicts(db)] == [False]
        assert [(item["rev"], item["active"], item["value"].get("value"), item.get("action"), item["producer"].get("author"))
                for item in project_file.field_history(db, module, "/name")] == [
            (1, True, "core", None, None), (2, True, "Nucleo", "set", "ada"), (3, True, "Nucleo", None, "ada"),
            (4, False, None, "release", None), (5, True, "core", None, None)]
        # taken away and brought again with no choice on it: the same id, and one more span in its history
        project_file.analyse(db, rows=project_rows.from_envelope(gone, HASHES), hashes=HASHES, source={"git_commit": "a" * 40},
                             analysis=ANALYSIS, author="daodan")
        assert project_file.read(db, module) is None and _reanalyse(db) == 7 and _object(db, "module:core") == module
        assert db.execute("SELECT count(*) FROM versions WHERE object_id = ?", (module,)).fetchone()[0] >= 4


def test_publication_records_one_history_for_cli_and_mcp(tmp_path, monkeypatch, capsys):
    """Use a prepared snapshot and a fixed graph. Exercise the delivery gate, mirror and real SQLite revisions."""
    from types import SimpleNamespace
    from daodan.core import card_store, egress, mcp_service, project_records, repository, snapshot, visual
    from daodan.core.pipeline import plan
    from daodan.core.snapshot_store import SnapshotWriter

    project = tmp_path / "repo"
    target = project / "src"
    target.mkdir(parents=True)
    service = mcp_service.MapService(project)
    work = tmp_path / "work"
    monkeypatch.setattr(repository, "default_work", lambda: work)
    monkeypatch.setattr(snapshot, "parser_fingerprint", lambda: "fixture")
    monkeypatch.setattr(plan, "current", lambda manifest, history: {"steps": []})
    monkeypatch.setattr(visual, "build_envelope", lambda run, *, symbols: {**_envelope(), "meta": {}})

    def prepare(name, stamp):
        run = service.root / "runs" / name
        manifest = run / "snapshot/manifest.sqlite"
        with SnapshotWriter(manifest) as writer:
            for file, digest in HASHES.items():
                writer.put_inventory(file, {"raw_hash": digest})
            writer.finish({"schema": 1, "root": str(target), "target": ".", "parser_fingerprint": "fixture"})
        state = {"run_id": name, "target": "src", "mode": "classic", "status": "in_progress", "flags": {},
                 "snapshot": {"path": "snapshot/manifest.sqlite", "format": "sqlite", "storage_version": 1}}
        (run / "state.json").write_text(json.dumps(state), encoding="utf-8")
        monkeypatch.setattr(egress, "person", lambda: "starter#local")
        args = SimpleNamespace(run_dir=run, mode=None, flags=None, resume_from=None, phase=None, stop_after=None)
        assert snapshot.cmd_prepare(args) == 0
        capsys.readouterr()
        monkeypatch.setattr(egress, "person", lambda: "publisher#other")
        assert snapshot.publish_run(run)["published"] is False
        for file in ("knowledge/navigation.md", "knowledge/documentation-leads.md", *snapshot.PHASE_FILES[:7]):
            (run / file).parent.mkdir(exist_ok=True)
            (run / file).write_text("delivered", encoding="utf-8")
        cards = card_store.default_cards_path(manifest)
        card_store.write_cards(cards, str(target), [{
            "symbol_id": "s1", "file": "src/a.py", "symbol": "run", "kind": "function", "body_hash": "b",
            "interface_hash": "i", "effects_hash": "e", "callee_digest": "c", "payload": {"purpose": "Runs"}}])
        with closing(sqlite3.connect(cards)) as db, db:
            db.execute("UPDATE cards SET updated_at = ?", (stamp,))
        manifest.with_name(project_records.SYSTEM_MAP).write_text(
            json.dumps({"nodes": [{"id": "n1", "name": "Jobs", "type": "funzionalità"}]}), encoding="utf-8")
        return args

    first, second = "2026-12-01T10:00:00Z", "2026-12-02T10:00:00Z"
    args = prepare("one", first)
    assert not work.exists()
    assert snapshot.cmd_publish(args) == 0
    saved = json.loads(capsys.readouterr().out)["project"]
    assert saved["state"] == "done" and saved["rev"] == 1, saved
    path = Path(saved["path"])
    assert path.is_relative_to(work) and not path.is_relative_to(project)
    with pytest.raises(snapshot.RunControlError, match="in-progress"):
        snapshot.publish_run(args.run_dir)

    prepare("two", second)
    assert service.publish("two")["project"] == {**saved, "rev": 2}
    with closing(project_file.open_project(path)) as db:
        history = project_file.history(db)
        assert [(r["via"], r["author"], r["initiated_by"]) for r in history] == [
            ("cli", "daodan", "starter#local"), ("mcp", "daodan", "starter#local")]
        assert history[1]["opened"] == history[1]["closed"] == 0
        assert [project_records.kept(db, rev, "card")[0]["updated_at"] for rev in (1, 2)] == [first, second]
        assert project_records.kept(db, kind="map_node")[0]["key"] == "map_node:n1"

    args = prepare("three", second)
    monkeypatch.setattr(repository, "default_work", lambda: project)
    result = snapshot.publish_run(args.run_dir)
    assert result["published"] and result["project"]["state"] == "failed"
    assert result["project"]["rev"] is None and "inside" in result["project"]["cause"]
    assert json.loads((service.root / "state.json").read_text())["status"] == "complete"
    assert not (project / "local").exists()
    with closing(project_file.open_project(path)) as db:
        assert project_file.head(db) == 2


def test_project_publications_share_only_the_app_checkout_and_isolate_partial_targets(tmp_path, monkeypatch):
    from daodan.core import project_recording, repository
    monkeypatch.setattr(repository, "default_work", lambda: tmp_path)
    checkout = tmp_path / "repositories" / "owner" / "name" / ("a" * 40) / "source"
    destination = project_recording._destination
    assert destination(checkout.parent, checkout, checkout) == repository.project_path(checkout)
    other = tmp_path / "another" / checkout.relative_to(tmp_path)
    assert destination(other.parent, other, other) != repository.project_path(other)
    assert destination(other, other, other / "a") != destination(other, other, other / "b")


def test_portable_card_keeps_a_conflict_and_a_reason_across_publication_retries(tmp_path):
    from daodan.core import card_store, project_records

    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    manifest.parent.mkdir()
    path = tmp_path / "example.daodan"
    source = {"tree_sha256": "c" * 64, "inventory_policy": "tracked", "git_commit": "a" * 40}
    field = "/payload/purpose"

    def read_card(purpose):
        card_store.write_cards(card_store.default_cards_path(manifest), "root", [{
            "symbol_id": "s1", "file": "src/a.py", "symbol": "run", "kind": "function", "body_hash": "b",
            "interface_hash": "i", "effects_hash": "e", "callee_digest": "c", "payload": {"purpose": purpose}}])
        return project_rows.from_envelope(_envelope(), HASHES) + project_records.rows(manifest, "root")

    project_file.create(path, name="demo", source=source, analysis=ANALYSIS, author="daodan",
                        rows=project_rows.assign(read_card("Queues a job"), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        card = project_file.find(db, "card:s1")
        assert project_file.edit(db, object_id=card, field_path=field, value="Queues an invoice", author="ada",
                                 base_rev=1, summary="Checked the billing contract") == 2
        rows = read_card("Schedules the invoice")
        other = {"daodan_version": "1.4.1", "config": {"run_id": "r2"}}
        for _ in range(2):
            assert project_file.analyse(db, rows=rows, hashes=HASHES, source=source,
                                        analysis=other, author="daodan") == 3

    portable = tmp_path / "copy.daodan"
    project_file.copy(path, portable)
    with closing(project_file.open_project(portable, write=True)) as db:
        assert project_file.head(db) == 3
        assert project_file.read(db, card, 1)["payload"]["purpose"] == "Queues a job"
        assert project_file.read(db, card)["payload"]["purpose"] == "Queues an invoice"
        manual = project_file.history(db)[1]
        assert (manual["author"], manual["summary"]) == ("ada", "Checked the billing contract")
        [conflict] = project_file.conflicts(db)
        assert conflict["open"] and conflict["object_id"] == card and conflict["detected_rev"] == 3
        assert conflict["incoming"]["value"] == "Schedules the invoice"
        assert conflict["provenance"]["producer"] == "meta_code"
        # A genuinely different run is evidence even when the fields are identical.
        third = {"daodan_version": "1.4.1", "config": {"run_id": "r3"}}
        assert project_file.analyse(db, rows=rows, hashes=HASHES, source=source, analysis=third, author="daodan") == 4
        assert len(project_file.conflicts(db)) == 1


@pytest.fixture
def portable_token():
    """The standalone file-format suite runs without conftest.py on GitHub."""
    return "ghp_" + hashlib.sha256(b"synthetic portable record").hexdigest()[:36]


@pytest.fixture
def protected(tmp_path, monkeypatch):
    """An analysed project, a copy of it that a password protects, and the key the password makes."""
    monkeypatch.setattr(sealing, "COST", {"n": 2**4, "r": 8, "p": 1})  # the cost of a real one is not what is tried here
    path, sent = _analysed(tmp_path), tmp_path / "sent" / "demo.daodan"
    key = sealing.key_of("correct horse")
    project_file.copy(path, sent, sealed_with=key)
    return path, sent, key


def _names(sent) -> list[str]:
    return [item.name for item in sent.parent.iterdir()]


def test_a_protected_copy_opens_only_with_its_password_and_shows_nothing_in_the_clear(protected):
    path, sent, _ = protected
    assert b"Pagamento" in path.read_bytes() and not project_file.protected(path)
    assert project_file.protected(sent) and _names(sent) == ["demo.daodan"]
    assert not any(word in sent.read_bytes() for word in (b"Pagamento", b"SQLite", b"correct horse"))
    with pytest.raises(project_file.Protected, match="protetto da una password"):
        project_file.open_project(sent)
    with pytest.raises(sealing.WrongPassword):
        project_file.unlock(sent, "another password")
    key = project_file.unlock(sent, "correct horse")
    with closing(project_file.open_project(path)) as db, closing(project_file.open_project(sent, key=key)) as same:
        assert _dump(same) == _dump(db) and project_file.path_of(same) == sent.resolve()
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            same.execute("DELETE FROM project")
    with pytest.raises(project_file.Protected):  # the same password, but the key of another file
        project_file.open_project(sent, key=sealing.key_of("correct horse"))


def test_a_change_in_a_protected_copy_is_sealed_again_and_leaves_nothing_in_the_clear(protected):
    _, sent, key = protected
    with closing(project_file.open_project(sent, write=True, key=key)) as db:
        project_file.edit(db, object_id=_object(db, "module:core"), field_path="/name", value="Cassa", author="ada", base_rev=1)
        assert _names(sent) == ["demo.daodan"]
    assert b"Cassa" not in sent.read_bytes() and _names(sent) == ["demo.daodan"]
    with closing(project_file.open_project(sent, key=project_file.unlock(sent, "correct horse"))) as db:
        assert project_file.head(db) == 2
        assert project_file.read(db, _object(db, "module:core"))["name"] == "Cassa"


def test_a_protected_copy_keeps_only_what_was_committed_and_survives_a_write_that_fails(protected, monkeypatch):
    _, sent, key = protected
    with closing(project_file.open_project(sent, write=True, key=key)) as db:
        db.execute("BEGIN")
        db.execute("INSERT INTO network_answers (host, answer, author, answered_at) VALUES ('a.test', 'always', 'ada', 'now')")
    with closing(project_file.open_project(sent, key=key)) as db:
        assert project_file.answers(db) == []
    before = sent.read_bytes()
    with monkeypatch.context() as full:
        full.setattr(project_file.os, "replace", lambda *_: (_ for _ in ()).throw(OSError("no space left")))
        with pytest.raises(OSError, match="no space left"), closing(project_file.open_project(sent, write=True, key=key)) as db:
            project_file.keep_answer(db, "a.test", "always", "ada")
    assert sent.read_bytes() == before and _names(sent) == ["demo.daodan"]
    with closing(project_file.open_project(sent, write=True, key=key)) as db:  # the failed one holds nothing
        project_file.keep_answer(db, "b.test", "always", "ada")
        assert [row["host"] for row in project_file.answers(db)] == ["b.test"]


def test_a_protected_copy_is_on_the_disk_before_it_takes_its_place_and_waits_for_who_holds_the_file(protected, tmp_path, monkeypatch):
    path, sent, key = protected
    done, flush, replace = [], os.fsync, os.replace

    def moved(source, target):  # Windows, while another process holds the target open: refused twice, then done
        done.append("move")
        if done.count("move") < 3:
            raise PermissionError(13, "The process cannot access the file because it is being used by another process")
        replace(source, target)
    monkeypatch.setattr(os, "fsync", lambda descriptor: done.append("flush") or flush(descriptor))
    monkeypatch.setattr(os, "replace", moved)
    monkeypatch.setattr(egress, "REPLACE_WAIT", 0, raising=False)
    project_file.copy(path, sent, sealed_with=key)
    assert done == ["flush", "move", "move", "move"]
    done.clear()
    with closing(project_file.open_project(sent, write=True, key=key)) as db:
        project_file.keep_answer(db, "a.test", "always", "ada")
    assert done == ["flush", "move", "move", "move"] and _names(sent) == ["demo.daodan"]
    with closing(project_file.open_project(sent, key=key)) as db:
        assert [row["host"] for row in project_file.answers(db)] == ["a.test"]


def test_changes_made_together_in_a_protected_copy_are_all_kept(protected):
    _, sent, key = protected

    def answer(number):
        with closing(project_file.open_project(sent, write=True, key=key)) as db:
            project_file.keep_answer(db, f"h{number}.test", "always", "ada")

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(answer, range(12)))
    with closing(project_file.open_project(sent, key=key)) as db:
        assert len(project_file.answers(db)) == 12


def test_a_protected_copy_is_copied_in_the_clear_or_under_another_password(protected, tmp_path):
    path, sent, key = protected
    clear, other = tmp_path / "clear.daodan", tmp_path / "other.daodan"
    project_file.copy(sent, clear, key=key)
    project_file.copy(sent, other, key=key, sealed_with=sealing.key_of("battery staple"))
    with pytest.raises(sealing.WrongPassword):
        project_file.unlock(other, "correct horse")
    with (closing(project_file.open_project(path)) as db, closing(project_file.open_project(clear)) as one,
          closing(project_file.open_project(other, key=project_file.unlock(other, "battery staple"))) as two):
        assert _dump(one) == _dump(db) == _dump(two)
    with pytest.raises(project_file.Protected):
        project_file.copy(sent, clear)
    assert project_file.started(sent, key=key)


def test_a_damaged_protected_copy_and_one_that_holds_no_project_are_refused(protected):
    _, sent, key = protected
    whole = sent.read_text(encoding="utf-8")
    sent.write_text(whole[:-40], encoding="utf-8")
    for attempt in (lambda: project_file.open_project(sent, key=key), lambda: project_file.unlock(sent, "correct horse")):
        with pytest.raises(ProjectError, match="rovinato"):
            attempt()
    sent.write_text(whole[:-40] + "A" * 38 + '"}', encoding="utf-8")
    with pytest.raises(ProjectError, match="rovinato"):
        project_file.open_project(sent, key=key)
    sent.write_text(sealing.seal(b"no database, only some bytes" * 40, key, project_file.PROTECTED), encoding="utf-8")
    with pytest.raises(ProjectError, match="non è un file di progetto"):
        project_file.open_project(sent, key=key)
    with pytest.raises(ProjectError, match="non è un file di progetto"):
        project_file.open_project(sent, write=True, key=key)
    sent.write_text(whole, encoding="utf-8")
    project_file.open_project(sent, write=True, key=key).close()  # a refused opening holds nothing


def test_an_imported_card_cannot_put_a_secret_in_the_portable_copy(tmp_path, portable_token):
    from daodan.core import card_store, project_records

    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    manifest.parent.mkdir()
    card_store.write_cards(card_store.default_cards_path(manifest), "root", [{
        "symbol_id": "s1", "file": "src/a.py", "symbol": "run", "kind": "function", "body_hash": "b",
        "interface_hash": "i", "effects_hash": "e", "callee_digest": "c",
        "payload": {"purpose": "Check " + portable_token, "side_effects": ["writes the ledger"]}}])
    manifest.with_name(project_records.FLOW_CARDS).write_text(json.dumps({
        "cards": {"entry": {"name": "Settle", "text": "Check " + portable_token}}}), encoding="utf-8")
    path = tmp_path / "example.daodan"
    rows = project_rows.from_envelope(_envelope(), HASHES) + project_records.rows(manifest, "root")
    project_file.create(path, name="demo", source={"git_commit": "a" * 40}, analysis=ANALYSIS, author="daodan",
                        rows=project_rows.assign(rows, {}))
    with closing(project_file.open_project(path)) as db:
        [card] = project_records.kept(db, kind="card")
        assert card["payload"]["purpose"].startswith("Check ")
        assert card["payload"]["side_effects"] == ["writes the ledger"]
        [flow] = project_records.kept(db, kind="flow_card")
        assert flow["payload"]["name"] == "Settle"
    assert portable_token.encode() not in path.read_bytes()


@pytest.mark.parametrize("part", ["value", "summary"])
def test_a_secret_in_an_edit_or_its_reason_never_reaches_the_project_file(tmp_path, portable_token, part):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        fields = {"value": "Billing", "summary": "Verified", part: portable_token}
        with pytest.raises(ProjectError) as caught:
            project_file.edit(db, object_id=_object(db, "module:core"), field_path="/name",
                              author="ada", base_rev=1, **fields)
        assert portable_token not in str(caught.value)
        assert project_file.head(db) == 1
    assert portable_token.encode() not in path.read_bytes()


def test_cards_the_system_map_and_entry_decisions_are_versioned_records_with_producer_edits_and_history(tmp_path):
    """What a run keeps beside the map enters the project file as records (`project_records`): one object each,
    recognised by key, with the same versions, producers, confirmations, conflicts and history as a node."""
    from daodan.core import card_store, project_records
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    manifest.parent.mkdir()
    source = {"git_commit": "a" * 40}

    def card(purpose):
        card_store.write_cards(card_store.default_cards_path(manifest), "root", [{
            "symbol_id": "s1", "file": "src/a.py", "symbol": "run", "kind": "function", "body_hash": "b",
            "interface_hash": "i", "effects_hash": "e", "callee_digest": "c",
            "payload": {"purpose": purpose, "side_effects": ["writes the ledger"]}}])

    def rows():
        return project_rows.from_envelope(_envelope(), HASHES) + project_records.rows(manifest, "root")

    card("Runs the job")
    flow_cards, system = manifest.with_name(project_records.FLOW_CARDS), manifest.with_name(project_records.SYSTEM_MAP)
    flow_cards.write_text(json.dumps({"schema": "daodan/flow-cards/v1", "cards": {"from:src/a.py::run": {
        "name": "Run", "type": "servizio", "text": "src/a.py:2 writes", "files": {"src/a.py": "x"}}}}), encoding="utf-8")
    mapped = json.dumps({"nodes": [{"id": "n1", "name": "Pagamenti", "type": "funzionalità"}],
                         "flows": [{"id": "f1", "name": "Paga"}], "areas": [{"name": "Dàti", "present": True}]})
    system.write_text(mapped, encoding="utf-8")
    with closing(sqlite3.connect(manifest.with_name(project_records.ENTRY_REVIEWS))) as reviews, reviews:
        reviews.execute("CREATE TABLE reviews (id TEXT PRIMARY KEY, disposition TEXT, reason TEXT)")
        reviews.execute("INSERT INTO reviews VALUES ('v2-abc', 'excluded', 'a test helper')")
    path = tmp_path / "records.daodan"
    project_file.create(path, name="demo", source=source, analysis=ANALYSIS, rows=project_rows.assign(rows(), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        kept = {item["key"]: item for item in project_records.kept(db)}
        assert sorted(kept) == ["card:s1", "entry_review:v2-abc", "flow_card:from:src/a.py::run", "map_area:dati",
                                "map_flow:f1", "map_node:n1"]
        one = kept["card:s1"]
        assert (one["payload"]["purpose"], one["payload"]["symbol"], one["payload"]["digests"]["body_hash"]) == \
            ("Runs the job", "run", "b") and "identity" not in one["payload"] and "updated_at" not in one["payload"]
        assert (one["provenance"], one["sources"]) == ("model", {"payload": {"origin": "model", "producer": "meta_code"}})
        assert kept["entry_review:v2-abc"]["payload"] == {"entry": "v2-abc", "disposition": "excluded", "reason": "a test helper"}
        assert kept["map_node:n1"]["sources"]["payload"]["producer"] == "system_map"
        assert [item["key"] for item in project_records.kept(db, kind="map_area")] == ["map_area:dati"]
        ids = {key: item["id"] for key, item in kept.items()}
        # R2: the same stores again write nothing new; R3: alfio confirms the card's purpose, which holds
        analyse = lambda: project_file.analyse(db, rows=rows(), hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan")  # noqa: E731
        assert analyse() == 2 and project_file.changes(db, 1, 2) == {"added": [], "removed": [], "changed": []}
        assert project_file.confirm_field(db, object_id=ids["card:s1"], field_path="/payload/purpose", author="alfio",
                                          base_rev=2) == 3
        # R4: the assistant writes the card again: a conflict on the confirmed purpose, the other fields follow
        card("Runs the nightly job")
        assert analyse() == 4
        (conflict,) = project_file.conflicts(db)
        assert conflict["open"] and conflict["incoming"] == {"present": True, "value": "Runs the nightly job"}
        assert conflict["provenance"] == {"analysis": 3, "origin": "model", "producer": "meta_code"}
        assert project_records.kept(db, kind="card")[0]["payload"]["purpose"] == "Runs the job"
        assert project_file.resolve(db, conflict["conflict_id"], "incoming", author="alfio") == 5
        # R6: the system map is gone and a store cannot be read: their records end, with a gap that says why
        system.unlink()
        flow_cards.write_text("not json", encoding="utf-8")
        assert analyse() == 6
        assert sorted(item["key"] for item in project_records.kept(db)) == ["card:s1", "entry_review:v2-abc"]
        assert any("flow_card: lo store non si legge" in row["fields"]["description"]
                   for row in project_file.state(db).values() if row["kind"] == "gap")
        # R7: they come again: the same objects, with their history
        system.write_text(mapped, encoding="utf-8")
        flow_cards.write_text(json.dumps({"cards": {"from:src/a.py::run": {"name": "Run again"}}}), encoding="utf-8")
        assert analyse() == 7
        assert {item["key"]: item["id"] for item in project_records.kept(db)} == ids
        assert [(item["rev"], item["author"], item.get("action"), item["active"], item["value"].get("value"),
                 item.get("confirmed_by")) for item in project_file.field_history(db, ids["card:s1"], "/payload/purpose")] == [
            (1, "daodan", None, True, "Runs the job", None), (3, "alfio", "confirm", True, "Runs the job", "alfio"),
            (4, "daodan", None, True, "Runs the job", "alfio"), (5, "alfio", "confirm", True, "Runs the nightly job", "alfio")]
        assert [(item["rev"], item["active"], item["value"].get("value")) for item in
                project_file.field_history(db, ids["flow_card:from:src/a.py::run"], "/payload/name")] == [
            (1, True, "Run"), (6, False, None), (7, True, "Run again")]


def test_a_field_of_a_record_written_by_hand_is_taken_only_as_its_store_would_take_it():
    """`project_records.checked`: the fields a person may write (`EDITABLE`), each checked by its store's own rule."""
    from daodan.core import flows, project_records, system_map
    card = {"kind": "card", "payload": {"symbol_id": "s1", "file": "a.py", "symbol": "run", "purpose": "Runs",
                                        "digests": {"body_hash": "b"}}}
    assert project_records.checked(card, "/payload/notes", "Nightly") == "Nightly"
    assert project_records.checked(card, "/payload/invariants", ["one", "two"]) == ["one", "two"]
    flow = {"kind": "map_flow", "payload": {"id": "f1", "name": "Paga", "types": ["funzionale"]}}
    assert project_records.checked(flow, "/payload/intent", "  Pagare un ordine ") == "Pagare un ordine"
    assert project_records.checked(flow, "/payload/types", ["dati", "funzionale"]) == ["dati", "funzionale"]
    assert project_records.checked(flow, "/payload/name", "Paga un ordine", siblings=[{"name": "Rimborsa"}]) == "Paga un ordine"
    node = {"kind": "map_node", "payload": {"id": "n1", "name": "Pagamenti", "type": "funzionalità", "position": "internal",
                                            "members": ["src/pay.py"], "evidence": [], "on": [], "status": "kept"}}
    assert project_records.checked(node, "/payload/type", "servizio o API") == "servizio o API"
    assert project_records.checked(node, "/payload/name", " Incassi ", siblings=[{"name": "Ordini"}]) == "Incassi"
    review = {"kind": "entry_review", "payload": {"entry": "v2", "disposition": "excluded", "reason": "helper"}}
    assert project_records.checked(review, "/payload/reason", " a test helper ") == "a test helper"
    assert project_records.checked(review, "/payload/disposition", "unresolved") == "unresolved"
    flow_card = {"kind": "flow_card", "payload": {"start": "from:a.py::run", "name": "Run", "type": "dati", "text": "a.py:1 x"}}
    assert project_records.checked(flow_card, "/payload/type", "ux") == "ux"
    seen = []
    assert project_records.checked(flow_card, "/payload/text", "a.py:2 y",
                                   flow_card=lambda given: seen.append(given) or given) == "a.py:2 y"
    assert seen == [{"name": "Run", "type": "dati", "text": "a.py:2 y"}]  # the whole card goes to the flow's check
    # the closed lists are the store modules' own
    assert project_records.choices("map_flow") == {"types": list(system_map.FLOW_TYPES)}
    assert project_records.choices("flow_card") == {"type": list(flows.CARD_TYPES)}
    assert project_records.choices("entry_review") == {"disposition": ["excluded", "unresolved"]}
    assert project_records.choices("card") == {}

    def refuse(given):
        raise ValueError("card line 1 cites no step of the flow")

    for fields, pointer, value, more in (
            (card, "/payload/digests", {}, {}), (card, "/payload/purpose", 3, {}), (card, "/payload/invariants", "one", {}),
            (card, "/payload/invariants", ["x"] * 41, {}), (flow, "/payload/types", ["nessuno"], {}), (flow, "/payload/types", [], {}),
            (flow, "/payload/name", "", {}), (flow, "/payload/name", "x" * 201, {}), (flow, "/payload/name", "Gestione ordini", {}),
            (flow, "/payload/name", "PAGA", {"siblings": [{"name": "paga"}]}), (flow, "/payload/area", "Dati", {}),
            (node, "/payload/type", "nessuno", {}), (node, "/payload/position", "external", {}),
            (node, "/payload/name", "Ordini", {"siblings": [{"name": "ordini"}]}),
            (review, "/payload/disposition", "accepted", {}), (review, "/payload/reason", " ", {}),
            ({"kind": "map_area", "payload": {"name": "Dati"}}, "/payload/name", "Altro", {}),
            (flow_card, "/payload/type", "altro", {}), (flow_card, "/payload/text", "free text", {}),
            (flow_card, "/payload/text", "free text", {"flow_card": refuse}),
            ({"kind": "component", "attributes": {}}, "/payload/name", "x", {}), (None, "/payload/name", "x", {})):
        with pytest.raises(ValueError):
            project_records.checked(fields, pointer, value, **more)


# ---------------------------------------------------------------------------------------------------------------
# Who owns a manual edit (T2.E.7, provisional): the `.daodan`; a declared file stays an input of the analysis


def test_a_declared_module_renamed_by_hand_keeps_its_name_until_the_declaration_changes(tmp_path):
    path = tmp_path / "project.daodan"
    project_file.create(path, name="demo", source={"git_commit": "a" * 40}, analysis=ANALYSIS, author="daodan",
                        rows=project_rows.assign(project_rows.from_envelope(_envelope(declared=True), HASHES), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        assert project_file.state(db)[module]["provenance"] == "declared"
        project_file.edit(db, object_id=module, field_path="/name", value="Nucleo", author="ada", base_rev=1)
        _reanalyse(db, declared=True)  # the same declaration: the name chosen by hand stays, no conflict
        assert project_file.read(db, module)["name"] == "Nucleo" and project_file.conflicts(db) == []
        _reanalyse(db, declared=True, module="kernel")  # codebase-modules.json names it again: a conflict
        assert project_file.read(db, module)["name"] == "Nucleo"
        (conflict,) = project_file.conflicts(db)
        assert conflict["incoming"] == {"present": True, "value": "kernel"}
        assert conflict["provenance"] == {"analysis": 3, "origin": "declared", "producer": "daodan/visual@1"}
    # the rule is one function: the value and the provenance the analysis brings for an edit's field
    edit = {"field_path": "/name"}
    assert project_file.incoming(edit, {"provenance": "declared", "fields": {"name": "kernel", "attributes": {}}}) == \
        ({"present": True, "value": "kernel"}, {"origin": "declared", "producer": None})
    model = {"origin": "model", "producer": "runnable"}
    row = {"provenance": "declared", "sources": {"runnable": model}, "fields": {"attributes": {"runnable": False}}}
    assert project_file.incoming({"field_path": "/attributes/runnable"}, row) == (
        {"present": True, "value": False}, model)


def test_renamed_node_exposes_analysis_name_in_history_applied_and_envelope_until_released(tmp_path):
    path = _analysed(tmp_path)
    with closing(project_file.open_project(path, write=True)) as db:
        module = _object(db, "module:core")
        project_file.edit(db, object_id=module, field_path="/name", value="Nucleo", author="ada", base_rev=1)
        project_file.edit(db, object_id=module, field_path="/name", value="Il nucleo", author="ada", base_rev=2)
        project_file.edit(db, object_id=module, field_path="/attributes/description", value="Scritto a mano",
                          author="ada", base_rev=3)

        revs = project_file.history(db)
        assert revs[1]["edits"][0]["base"] == {"present": True, "value": "core"}
        assert revs[2]["edits"][0]["base"] == {"present": True, "value": "core"}

        applied_env = project_file.applied(_envelope(), db)
        core_applied = next(item for item in applied_env["entities"] if item["ref"] == "module:core")
        other_applied = next(item for item in applied_env["entities"] if item["ref"] == "file:src/a.py")
        assert core_applied["name"] == "Il nucleo" and core_applied["analysis_name"] == "core" and core_applied["manual"] is True
        assert "analysis_name" not in other_applied

        rebuilt = project_rows.to_envelope(db)
        core_rebuilt = next(item for item in rebuilt["entities"] if item["ref"] == "module:core")
        assert core_rebuilt["name"] == "Il nucleo" and core_rebuilt["analysis_name"] == "core" and core_rebuilt["manual"] is True

        project_file.release(db, object_id=module, field_path="/name", author="ada", base_rev=4)
        after_applied = next(item for item in project_file.applied(_envelope(), db)["entities"] if item["ref"] == "module:core")
        after_rebuilt = next(item for item in project_rows.to_envelope(db)["entities"] if item["ref"] == "module:core")
        assert after_applied["name"] == "core" and after_applied["manual"] is True and "analysis_name" not in after_applied
        assert after_rebuilt["name"] == "core" and after_rebuilt["manual"] is True and "analysis_name" not in after_rebuilt
        last_edit = project_file.history(db)[-1]["edits"][0]
        assert last_edit["action"] == "release" and last_edit["base"] == {"present": True, "value": "core"}
