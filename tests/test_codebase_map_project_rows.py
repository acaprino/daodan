"""The rows of a project file revision from the map's envelope and from the snapshot's inventory
(`docs/specs/project-file.md`, «Project file»), and how a node is recognised at the next analysis.

    modal run tests/modal_pytest.py --args "tests/test_codebase_map_project_rows.py tests/test_codebase_map_project_file.py -q"
"""
from __future__ import annotations

import hashlib
import random
import struct
import sys
from contextlib import closing
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
from daodan.core import node_model
from daodan.core import project_file
from daodan.core import project_rows

A = hashlib.sha256(b"def run():\n    return helper()\n").hexdigest()
B = hashlib.sha256(b"def helper():\n    return 1\n").hexdigest()


def _entity(ref, kind, name, **fields):
    entity = {"ref": ref, "type": kind, "name": name, "technical": ref.split(":", 1)[1], "description": "",
              "evidence": [], "gaps": [], **fields}
    entity["species"] = node_model.species_of(entity)
    entity.setdefault("concrete", node_model.concrete(entity["species"]))
    return entity


def envelope():
    """`src/a.py` and `src/b.py` in `src`, `a.py` in two modules, a service and a framework, and a flow of two steps
    from `run` through `helper` to the service."""
    entities = [
        _entity("directory:src", "directory", "src", path="src", location="internal"),
        _entity("file:src/a.py", "file", "a.py", path="src/a.py", location="internal"),
        _entity("file:src/b.py", "file", "b.py", path="src/b.py", location="internal"),
        _entity("module:core", "module", "core", location="internal", status="confirmed", languages=["Python"],
                description="Il nucleo", evidence=[{"path": "codebase-modules.json", "line": 2}]),
        _entity("component:web", "component", "web", location="internal", status="inferred"),
        _entity("symbol:src/a.py::run", "symbol", "run", path="src/a.py", location="internal"),
        _entity("symbol:src/b.py::helper", "symbol", "helper", path="src/b.py", location="internal"),
        _entity("external:stripe", "external", "Stripe", location="external", node_type="servizio o API",
                status="inferred", mark="stripe", provenance="registry"),
        _entity("technology:flask", "technology", "Flask", location="external", node_type="altro", status="inferred"),
        _entity("group:technologies", "group", "Tecnologie", location="internal"),
    ]
    relations = [
        {"ref": "contains:directory:src->file:src/a.py", "kind": "contains", "source": "directory:src",
         "target": "file:src/a.py", "status": "confirmed", "evidence": []},
        {"ref": "contains:directory:src->file:src/b.py", "kind": "contains", "source": "directory:src",
         "target": "file:src/b.py", "status": "confirmed", "evidence": []},
        {"ref": "calls:file:src/a.py->file:src/b.py", "kind": "calls", "source": "file:src/a.py",
         "target": "file:src/b.py", "status": "confirmed", "counts": {"calls": 1},
         "evidence": [{"path": "src/a.py", "line": 2}]},
    ]
    memberships = [
        {"member": "file:src/a.py", "group": "directory:src", "view": "physical"},
        {"member": "file:src/b.py", "group": "directory:src", "view": "physical"},
        {"member": "file:src/a.py", "group": "module:core", "view": "logical"},
        {"member": "file:src/a.py", "group": "component:web", "view": "logical"},
        {"member": "technology:flask", "group": "group:technologies", "view": "logical"},
    ]
    flows = [{"ref": "flow:abc", "entry": "symbol:src/a.py::run", "entry_kind": "rotta", "site": "src/a.py:1",
              "label": "GET /run", "complete": True, "nodes": ["external:stripe", "symbol:src/a.py::run", "symbol:src/b.py::helper"],
              "steps": [{"source": "symbol:src/a.py::run", "target": "symbol:src/b.py::helper", "type": "chiama",
                         "origin": "statico", "site": "src/a.py:2"},
                        {"source": "symbol:src/b.py::helper", "target": "external:stripe", "type": "usa",
                         "origin": "statico", "site": "src/b.py:2"}],
              "gaps": []}]
    gaps = [{"refs": ["component:web"], "reason": "external module without resolved evidence"}]
    return {"schema": "daodan/visual@1", "meta": {}, "entities": entities, "relations": relations,
            "memberships": memberships, "gaps": gaps, "flows": flows, "technologies": []}


def _by_key(rows):
    return {row["key"]: row for row in rows}


def test_every_entity_is_a_node_of_an_admitted_species():
    rows = _by_key(project_rows.from_envelope(envelope(), {"src/a.py": A, "src/b.py": B}))
    nodes = {key: row for key, row in rows.items() if row["kind"] == "node"}
    assert sorted(nodes) == sorted(item["ref"] for item in envelope()["entities"])
    assert all(row["fields"]["species"] in node_model.SPECIES for row in nodes.values())
    file = nodes["file:src/a.py"]["fields"]
    assert file["attributes"]["identity"] == {"producer": "daodan/visual@1", "key": "file:src/a.py",
                                             "path": "src/a.py", "sha256": A}
    assert (file["position"], file["status"], file["abstraction"]) == ("interno", "confermato", "concreto")
    stripe = nodes["external:stripe"]["fields"]
    assert (stripe["position"], stripe["status"], stripe["catalog_id"]) == ("esterno", "dedotto", "stripe")
    core = nodes["module:core"]
    assert core["fields"]["attributes"]["description"] == "Il nucleo" and core["fields"]["attributes"]["languages"] == ["Python"]
    assert core["evidence"] == [{"kind": "source", "locator": "codebase-modules.json", "start_line": 2}]
    assert nodes["group:technologies"]["fields"]["abstraction"] == "astratto"
    assert nodes["technology:flask"]["fields"]["parent_id"] == "group:technologies"


def test_a_file_in_two_modules_has_one_parent_and_two_member_edges():
    given = envelope()
    given["memberships"] += [{"member": "file:src/a.py", "group": "module:core", "view": "physical"},  # twice
                             {"member": "file:src/a.py", "group": "directory:src", "view": "logical"}]  # the parent
    rows = project_rows.from_envelope(given)
    by_key = _by_key(rows)
    assert by_key["file:src/a.py"]["fields"]["parent_id"] == "directory:src"
    members = sorted(row["fields"]["target_id"] for row in rows
                     if row["kind"] == "edge" and row["fields"]["kind"] == "member" and row["fields"]["source_id"] == "file:src/a.py")
    assert members == ["component:web", "module:core"]
    assert not [row for row in rows if row["kind"] == "edge" and row["fields"]["kind"] == "contains"]  # the parent says it
    calls = by_key["calls:file:src/a.py->file:src/b.py"]
    assert calls["fields"]["grade"] == "confirmed" and calls["fields"]["attributes"]["counts"] == {"calls": 1}


def test_a_flow_of_two_steps_has_two_edges_two_steps_and_one_transition():
    rows = project_rows.from_envelope(envelope())
    flow = [row for row in rows if row["kind"] == "flow"]
    assert [row["fields"]["name"] for row in flow] == ["GET /run"]
    (variant,) = [row for row in rows if row["kind"] == "variant"]
    assert variant["fields"]["profile"] is None and variant["endpoints"] == [{"role": "entry", "node_id": "symbol:src/a.py::run"}]
    steps = sorted((row for row in rows if row["kind"] == "step"), key=lambda row: row["fields"]["display_order"])
    edges = [row for row in rows if row["kind"] == "edge" and row["key"].startswith("step:")]
    assert len(steps) == 2 and len(edges) == 2
    assert [step["edges"][0] for step in steps] == [edge["key"] for edge in edges]
    assert sum(len(step["transitions"]) for step in steps) == 1 and steps[0]["transitions"] == [{"to_step_id": steps[1]["key"]}]
    assert edges[0]["fields"]["attributes"]["site"] == "src/a.py:2"
    assert edges[0]["evidence"] == [{"kind": "source", "locator": "src/a.py", "start_line": 2}]


def test_a_step_takes_every_verb_but_never_walks_a_stessa_informazione_arrow():
    given = envelope()
    given["flows"][0]["steps"][1]["type"] = "invia"
    labels = [row["fields"]["label"] for row in project_rows.from_envelope(given) if row["kind"] == "step"]
    assert labels == ["chiama", "invia"]
    given["flows"][0]["steps"][1]["type"] = "stessa informazione"
    with pytest.raises(ValueError, match="stessa informazione"):
        project_rows.from_envelope(given)


def test_the_rows_make_a_coherent_project(tmp_path):
    rows = project_rows.assign(project_rows.from_envelope(envelope()), {})
    assert len({row["id"] for row in rows}) == len(rows)
    path = tmp_path / "project.daodan"
    project_file.create(path, name="demo", source={"tree_sha256": "0" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "test", "config": {}}, rows=rows)
    with closing(project_file.open_project(path)) as db:
        found = project_file.state(db)
    assert len(found) == len(rows)
    (gap,) = [row for row in found.values() if row["kind"] == "gap"]
    web = next(row["id"] for row in rows if row["key"] == "component:web")
    assert gap["fields"]["subject_id"] == web and gap["fields"]["cause"] == "external module without resolved evidence"


def test_a_received_copy_distinguishes_proposals_ui_registry_and_static_analysis(tmp_path):
    env = envelope()
    web = next(item for item in env["entities"] if item["ref"] == "component:web")
    web["provenance"] = "proposed"
    web.pop("status")  # missing certainty must never upgrade a proposal to confirmed
    env["entities"].append(_entity("applicazione:shop", "applicazione", "Shop", status="inferred",
                                   provenance="ui", generators=["model"], surface="web", root="shop"))
    env["entities"].append(_entity("dispositivo:web", "dispositivo", "Browser", location="external",
                                   status="inferred", provenance="ui", generators=["model"]))
    file = next(item for item in env["entities"] if item["ref"] == "file:src/a.py")
    file.update(generators="unknown", field_provenance={"name": {"origin": "manual", "author": []}})
    path = tmp_path / "source.daodan"
    copy = tmp_path / "received.daodan"
    project_file.create(path, name="demo", source={"git_commit": "a" * 40},
                        analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(env), {}))
    project_file.copy(path, copy)
    with closing(project_file.open_project(copy)) as db:
        nodes = {item["ref"]: item for item in project_rows.to_envelope(db)["entities"]}
    assert (nodes["component:web"]["provenance"], nodes["component:web"]["status"]) == ("proposed", "inferred")
    assert nodes["applicazione:shop"]["provenance"] == "ui"
    assert nodes["applicazione:shop"]["generators"] == ["model"]
    assert nodes["applicazione:shop"]["surface"] == "web"
    device = nodes["dispositivo:web"]
    assert (device["type"], device["provenance"], device["generators"]) == ("dispositivo", "ui", ["model"])
    assert nodes["external:stripe"]["provenance"] == "registry"
    assert nodes["file:src/a.py"]["provenance"] == "analysis"
    assert "field_provenance" not in nodes["file:src/a.py"] and "generators" not in nodes["file:src/a.py"]


def test_a_relation_and_a_step_keep_their_origin_and_generators_in_the_file(tmp_path):
    """How a link was found (`origin`) and who generated it (`generators`) are attributes of its edge: a relation
    and a step read back from the `.daodan` file have them. The remedy of a gap of the envelope is kept too."""
    given = envelope()
    link = "calls:file:src/a.py->file:src/b.py rest api GET /x"
    given["relations"].append({"ref": link, "kind": "calls", "source": "file:src/a.py", "target": "file:src/b.py",
                               "status": "confirmed", "origin": "dedotto", "generators": ["model"], "link_type": "rest",
                               "key": "api GET /x", "counts": {"calls": 1}, "evidence": [{"path": "src/a.py", "line": 2}]})
    given["flows"][0]["field_provenance"] = {"entry_kind": {"origin": "model", "producer": "entries"}}
    given["flows"][0]["steps"][0]["generators"] = ["analysis", "run"]
    given["gaps"].append({"kind": "incoherent_relation", "refs": ["module:core"], "relation": link,
                          "reason": f"incoherent_relation: {link}: it names no node of the map: file:gone.py",
                          "remedy": "run the analysis again"})
    rows = project_rows.assign(project_rows.from_envelope(given), {})
    edge = next(row for row in rows if row["key"] == link)
    assert {key: edge["fields"]["attributes"][key] for key in ("origin", "generators")} == {
        "origin": "dedotto", "generators": ["model"]}
    assert [row["fields"]["remedy"] for row in rows if row["kind"] == "gap"] == [None, "run the analysis again"]
    path = tmp_path / "generators.daodan"
    project_file.create(path, name="demo", source={"tree_sha256": "0" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "test", "config": {}}, rows=rows)
    with closing(project_file.open_project(path)) as db:
        rebuilt = project_rows.to_envelope(db)
    relation = next(item for item in rebuilt["relations"] if item["ref"] == link)
    assert (relation["status"], relation["origin"], relation["generators"]) == ("confirmed", "dedotto", ["model"])
    plain = next(item for item in rebuilt["relations"] if item["ref"] == "calls:file:src/a.py->file:src/b.py")
    assert "origin" not in plain and "generators" not in plain  # only what the envelope said
    assert given["gaps"][-1] in rebuilt["gaps"]
    assert rebuilt["flows"][0]["field_provenance"] == given["flows"][0]["field_provenance"]
    first = rebuilt["flows"][0]["steps"][0]
    assert (first["origin"], first["generators"]) == ("statico", ["analysis", "run"])
    assert "generators" not in rebuilt["flows"][0]["steps"][1]


def test_gap_scope_profile_and_mixed_proof_survive_reopen_and_reanalysis(tmp_path):
    from daodan.core import app_view

    given = envelope()
    gap = {"scope": "link", "site": "src/a.py:2", "symbol": "src/a.py::run", "kind": "ambiguous_link",
           "candidates": ["a", "b"], "offered": ["a:1", "b:2"], "key": ["svc", "GET", "/x"],
           "reason": "unknown destination", "cause": "two handlers", "remedy": "check deployment"}
    top = {"refs": ["module:core", "component:web"], **gap}
    given["gaps"] = [top]
    proof = {"grades": ["confirmed", "observed"], "observed": {"request": {"method": "GET", "path": "/x"}}}
    relation = next(r for r in given["relations"] if r["kind"] == "calls")
    relation.update(proof)
    flow = given["flows"][0]
    flow["steps"][0].update(proof, confidence="observed", route=gap["key"])
    flow.update(complete=False, gaps=[gap], variants=[
        {"profile": "dev", "complete": False, "steps": [], "gaps": [gap]},
        {"profile": "prod", "complete": True, "steps": flow["steps"], "gaps": []}])
    hashes = {"src/a.py": A, "src/b.py": B}
    path = tmp_path / "scoped.daodan"
    analysis = {"daodan_version": "test", "config": {}}
    project_file.create(path, name="demo", source=_source(hashes), analysis=analysis,
                        rows=project_rows.assign(project_rows.from_envelope(given, hashes), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        for index in range(2):
            rebuilt = project_rows.to_envelope(db)
            assert len(rebuilt["gaps"]) == 1
            saved = rebuilt["gaps"][0]
            assert set(saved["refs"]) == set(top["refs"])
            assert saved == {**top, "refs": saved["refs"]}
            edge = next(r for r in rebuilt["relations"] if r["ref"] == relation["ref"])
            step = rebuilt["flows"][0]["steps"][0]
            assert all(edge[key] == step[key] == value for key, value in proof.items())
            assert rebuilt["flows"][0]["gaps"] == [gap]
            for profile in ("prod", "dev"):
                detail = app_view.flow(rebuilt, flow["ref"], profile=profile)
                assert detail["complete"] == (profile == "prod")
                assert detail["gaps"] == ([] if profile == "prod" else [gap])
                assert detail["evidence_summary"]["observed_steps"] == int(profile == "prod")
                assert detail["evidence_summary"]["observed_requests"] == int(profile == "prod")
            if index == 0:
                gap["remedy"] = top["remedy"] = "inspect route declarations"
                project_file.analyse(db, rows=project_rows.from_envelope(given, hashes), hashes=hashes,
                                     source=_source(hashes), analysis=analysis, author="daodan")


def test_reopening_keeps_a_barrier_visible_without_reaching_its_destination(tmp_path):
    given = envelope()
    flow = given["flows"][0]
    step = flow["steps"][0]
    step.update(conflict=True, confidence="observed")
    flow.update(complete=False, steps=[step], gaps=[{"site": step["site"], "reason": "conflict"}])
    path = tmp_path / "conflict.daodan"
    project_file.create(path, name="demo", source=_source({"src/a.py": A, "src/b.py": B}),
                        analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(given), {}))
    with closing(project_file.open_project(path)) as db:
        restored, = project_rows.to_envelope(db)["flows"]
        assert restored["steps"][0]["conflict"]
        assert restored["nodes"] == [flow["entry"]]
        assert not restored["complete"]


def test_the_tree_digest_is_the_rule_of_the_spec_and_ignores_the_order_of_the_inventory():
    hashes = {"src/b.py": B, "src/a.py": A}
    by_hand = hashlib.sha256()
    for path in ("src/a.py", "src/b.py"):  # binary order of the UTF-8 paths
        by_hand.update(struct.pack(">Q", len(path.encode())) + path.encode() + bytes.fromhex(hashes[path]))
    assert project_rows.tree_sha256(hashes) == by_hand.hexdigest()
    shuffled = list(hashes.items())
    random.Random(1).shuffle(shuffled)
    assert project_rows.tree_sha256(dict(reversed(shuffled))) == project_rows.tree_sha256(dict(shuffled)) == by_hand.hexdigest()
    assert project_rows.tree_sha256({"é": A, "z": B}) != project_rows.tree_sha256({"é": B, "z": A})


def _presses():
    """The envelope with two screens and two controls of the first that both lead to the second (`visual._ui_nodes`)."""
    given = envelope()
    given["entities"] += [_entity(f"schermata:web/route-{name}", "schermata", f"/{name}", location="internal",
                                  node_type="schermata", status="confirmed") for name in ("home", "orders")]
    given["relations"] += [{"ref": f"attiva:schermata:web/route-home->schermata:web/route-orders click:{name}",
                            "kind": "attiva", "source": "schermata:web/route-home", "target": "schermata:web/route-orders",
                            "status": "observed", "evidence": [], "control_name": name, "control_role": role,
                            "event": "click"} for name, role in (("Orders", "link"), ("Open orders", "button"))]
    return given


def test_two_presses_between_the_same_screens_are_two_edges_that_keep_their_ids(tmp_path):
    hashes = {"src/a.py": A, "src/b.py": B}
    rows = project_rows.from_envelope(_presses(), hashes)
    presses = {row["key"]: row for row in rows if row["kind"] == "edge" and row["fields"]["kind"] == "attiva"}
    assert sorted(row["fields"]["attributes"]["control_name"] for row in presses.values()) == ["Open orders", "Orders"]
    assert {row["fields"]["grade"] for row in presses.values()} == {"observed"}
    assert len({project_rows._signature(row) for row in presses.values()}) == 2
    # any other edge's signature: ends, kind, profile and its four attributes, never its grade
    calls = _by_key(rows)["calls:file:src/a.py->file:src/b.py"]
    assert project_rows._signature(calls) == ("edge", "file:src/a.py", "file:src/b.py", "calls", None,
                                              "null", "null", "null", "null")
    path = tmp_path / "project.daodan"
    project_file.create(path, name="demo", source=_source(hashes), analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(rows, {}))
    with closing(project_file.open_project(path, write=True)) as db:
        before = {key: _id(db, key) for key in presses}
        again = _presses()  # the same presses in the other order: each keeps its own id, not the other's
        again["relations"][-2:] = reversed(again["relations"][-2:])
        project_file.analyse(db, rows=project_rows.from_envelope(again, hashes), hashes=hashes, source=_source(hashes),
                             analysis={"daodan_version": "test", "config": {}}, author="daodan")
        assert {key: _id(db, key) for key in presses} == before
    assert len(set(before.values())) == 2


def test_a_step_whose_confidence_changes_walks_the_same_edge_with_a_new_version(tmp_path):
    hashes = {"src/a.py": A, "src/b.py": B}
    path = tmp_path / "project.daodan"
    project_file.create(path, name="demo", source=_source(hashes), analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(envelope(), hashes), {}))

    def walked(db, rev=None):  # the edges the steps walk, by their site: their key names the grade, the site does not
        return {row["fields"]["attributes"]["site"]: (row["id"], row["fields"]["grade"])
                for row in project_file.state(db, rev).values()
                if row["kind"] == "edge" and row["fields"]["attributes"].get("site")
                and row["fields"]["kind"] in ("chiama", "usa")}

    with closing(project_file.open_project(path, write=True)) as db:
        before = walked(db)
        again = envelope()
        again["flows"][0]["steps"][0]["confidence"] = "inferred"
        rev = project_file.analyse(db, rows=project_rows.from_envelope(again, hashes), hashes=hashes,
                                   source=_source(hashes), analysis={"daodan_version": "test", "config": {}}, author="daodan")
        after = walked(db)
        changes = project_file.changes(db, rev - 1, rev)
    assert {site: grade for site, (_, grade) in before.items()} == {"src/a.py:2": "confirmed", "src/b.py:2": "confirmed"}
    assert after["src/a.py:2"] == (before["src/a.py:2"][0], "inferred") and after["src/b.py:2"] == before["src/b.py:2"]
    assert before["src/a.py:2"][0] in changes["changed"] and not changes["added"] and not changes["removed"]


# ---------------------------------------------------------------------------------------------------------------
# The same node at the next analysis

PAYMENT = hashlib.sha256(b"def pay():\n    return 1\n").hexdigest()
OTHER = hashlib.sha256(b"x = 1\n").hexdigest()


def _tree(files: dict[str, str], symbols=()) -> tuple[dict, dict]:
    """An envelope of the files `files` (name in `src` -> digest) and of the symbols `symbols` (`name::symbol`), with
    the inventory of the same files."""
    entities = [_entity("directory:src", "directory", "src", path="src", location="internal")]
    memberships = []
    for name in files:
        entities.append(_entity(f"file:src/{name}", "file", name, path=f"src/{name}", location="internal"))
        memberships.append({"member": f"file:src/{name}", "group": "directory:src", "view": "physical"})
    for symbol in symbols:
        name, short = symbol.split("::")
        entities.append(_entity(f"symbol:src/{symbol}", "symbol", short, path=f"src/{name}", location="internal"))
    return ({"schema": "daodan/visual@1", "meta": {}, "entities": entities, "relations": [], "memberships": memberships,
             "gaps": [], "flows": [], "technologies": []},
            {f"src/{name}": digest for name, digest in files.items()})


def _source(hashes):
    return {"tree_sha256": project_rows.tree_sha256(hashes), "inventory_policy": "{}"}


def _start(tmp_path, files, symbols=()):
    found, hashes = _tree(files, symbols)
    path = tmp_path / "project.daodan"
    project_file.create(path, name="demo", source=_source(hashes), analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(found, hashes), {}))
    return path


def _again(db, files, symbols=(), unread=()):
    found, hashes = _tree(files, symbols)
    return project_file.analyse(db, rows=project_rows.from_envelope(found, hashes), hashes=hashes, source=_source(hashes),
                                analysis={"daodan_version": "test", "config": {}}, author="daodan", unread=unread)


def _id(db, key, rev=None):
    (found,) = [row["id"] for row in project_file.state(db, rev).values() if project_rows._key(row) == key]
    return found


@pytest.mark.parametrize("root,filename", [("ui", "a.py"), ("client/web", "page.ts")])
@pytest.mark.parametrize("change", ["extra", "url", "identity", "locator-whole", "locator-counts", "locator-syntax",
                                    "locator-index", "locator-huge"])
def test_received_passive_record_is_reduced_again_on_both_read_paths(tmp_path, root, filename, change):
    import json
    from daodan.core import project_records
    path = tmp_path / "received.daodan"
    graph, _ = _tree({filename: A})
    alert = dict(rule="10020", risk="Low", method="GET", url="/", name="Fixture", confidence="Medium", cwe=1021)
    graph["passive"] = [dict(version="2.17.1", root=root, coverage="complete", alerts=[alert])]
    node = next(n for n in graph["entities"] if n["type"] == "file")
    node["evidence"] = [dict(kind="artifact", record_key="zap:" + root, locator="/alerts/0")]
    hashes = {"src/" + filename: A}
    project_file.create(path, name="demo", source=_source(hashes), analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(graph, hashes), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        version, data = db.execute("SELECT version_id, payload_json FROM technical_records WHERE kind='zap'").fetchone()
        payload = json.loads(data)
        if change == "extra":
            payload.update(counts={"High": 90}, headers="PRIVATE-FIELD")
            payload["alerts"][0]["body"] = "PRIVATE-FIELD"
        elif change == "url":
            payload["alerts"][0]["url"] = "/?token=PRIVATE-FIELD"
        elif change == "identity":
            payload["root"] = "PRIVATE-FIELD"
        else:  # a pointer the binder never writes: the whole record, its counts, no leading slash, a leading zero
            locator = {"locator-whole": "", "locator-counts": "/counts", "locator-syntax": "alerts/0",
                       "locator-index": "/alerts/00", "locator-huge": "/alerts/" + "9" * 5000}[change]
            db.execute("UPDATE evidence SET locator=? WHERE kind='artifact'", (locator,))
        db.execute("UPDATE technical_records SET payload_json=? WHERE version_id=?", (json.dumps(payload), version))
        db.commit()
    with closing(project_file.open_project(path)) as db:
        opened, records = project_rows.to_envelope(db), project_records.kept(db, kind="zap")
        assert "PRIVATE-FIELD" not in json.dumps([opened, records])
        assert project_file.head(db) == 1
        restored = next(n for n in opened["entities"] if n["type"] == "file")
        if change.startswith("locator"):
            from daodan.core import passive
            nodes = {e["ref"]: {**e, "kind": e["type"]} for e in opened["entities"]}
            passive.present(opened, nodes)
            assert "alerts" not in nodes[restored["ref"]] and not nodes[restored["ref"]]["evidence"]
        elif change == "extra":
            report, = opened["passive"]
            assert report == records[0]["payload"] and report["counts"] == {"Low": 1}
            assert restored["evidence"][0]["record_version"] == version
        else:
            assert not opened.get("passive") and not records
            assert not any(e.get("kind") == "artifact" for e in restored["evidence"])
            assert any(g["reason"] == "passive_scan_not_finished" for g in opened["gaps"])


def test_versioned_tool_evidence_survives_reopen_change_and_removal(tmp_path):
    from daodan.core import project_records
    hashes = {"src/a.py": A}
    path = tmp_path / "alerts.daodan"
    analysis = {"daodan_version": "test", "config": {}}

    def rows(risk, locator="/alerts/0"):
        graph, _ = _tree({"a.py": A})
        node = next(n for n in graph["entities"] if n["type"] == "file")
        node["evidence"] = [{"path": "src/a.py", "line": 1}]
        alerts = []
        if risk:
            alerts.append({"rule": "10020", "risk": risk, "method": "GET", "url": "/", "name": "Fixture",
                           "confidence": "Medium", "cwe": 1021})
            node["evidence"].append({"kind": "artifact", "record_key": "zap:ui", "locator": locator})
        graph["passive"] = [{"version": "2.17.1", "root": "ui", "coverage": "complete", "alerts": alerts}]
        return project_rows.from_envelope(graph, hashes)

    project_file.create(path, name="demo", source=_source(hashes), analysis=analysis,
                        rows=project_rows.assign(rows("Low"), {}))
    with closing(project_file.open_project(path, write=True)) as db:
        def again(incoming):
            return project_file.analyse(db, rows=incoming, hashes=hashes, source=_source(hashes),
                                        analysis=analysis, author="daodan")
        reopened = project_rows.to_envelope(db)
        node = next(n for n in reopened["entities"] if n["type"] == "file")
        assert node["evidence"][0] == {"path": "src/a.py", "line": 1}
        assert node["evidence"][1]["record_key"] == "zap:ui"
        assert reopened["passive"][0]["alerts"][0]["risk"] == "Low"
        assert reopened["passive"][0]["counts"] == {"Low": 1}
        assert again(rows("Low")) == 2
        assert again(rows("High")) == 3
        for invalid in ("/alerts/1", "/alerts/-", "/identity", "wrong", "/alerts/0/risk"):
            with pytest.raises(project_file.ProjectError, match="evidenza"):
                again(rows("Medium", invalid))
            assert project_file.head(db) == 3
        assert again(rows(None)) == 4
    with closing(project_file.open_project(path)) as db:
        node_id = _id(db, "file:src/a.py")
        target = _id(db, "zap:ui")
        versions = []
        for rev, risk in enumerate(("Low", "Low", "High", None), 1):
            current = project_file.state(db, rev)
            version = current[target]["version_id"]
            cited = current[node_id]["evidence"]
            versions.append(version)
            report, = project_records.kept(db, rev, "zap")
            assert report["sources"]["payload"]["producer"] == "ZAP"
            if risk:
                assert report["payload"]["alerts"][0]["risk"] == risk
                assert cited[1]["record_version"] == version
            else:
                assert not report["payload"]["alerts"] and len(cited) == 1
        assert len(set(versions)) == 3 and versions[0] == versions[1]


def test_a_rename_with_the_same_content_keeps_the_id_and_its_symbols_follow(tmp_path):
    path = _start(tmp_path, {"payment.py": PAYMENT, "other.py": OTHER}, ["payment.py::pay"])
    with closing(project_file.open_project(path, write=True)) as db:
        file, symbol, other = (_id(db, key) for key in ("file:src/payment.py", "symbol:src/payment.py::pay", "file:src/other.py"))
        assert _again(db, {"transfer.py": PAYMENT, "other.py": OTHER}, ["transfer.py::pay"]) == 2
        assert _id(db, "file:src/transfer.py") == file and _id(db, "symbol:src/transfer.py::pay") == symbol
        assert _id(db, "file:src/other.py") == other
        assert project_file.state(db, 1)[file]["fields"]["name"] == "payment.py"
        assert project_file.state(db)[file]["fields"]["name"] == "transfer.py"
        diff = project_file.changes(db, 1, 2)
        assert diff["added"] == [] and diff["removed"] == [] and sorted(diff["changed"]) == sorted([file, symbol])
        assert _again(db, {"transfer.py": PAYMENT, "other.py": OTHER}, ["transfer.py::pay"]) == 3
        assert project_file.changes(db, 2, 3) == {"added": [], "removed": [], "changed": []}


def test_a_copy_beside_its_original_gets_a_new_id(tmp_path):
    path = _start(tmp_path, {"payment.py": PAYMENT})
    with closing(project_file.open_project(path, write=True)) as db:
        file = _id(db, "file:src/payment.py")
        _again(db, {"payment.py": PAYMENT, "copy.py": PAYMENT})
        assert _id(db, "file:src/payment.py") == file and _id(db, "file:src/copy.py") != file
        assert not [row for row in project_file.state(db).values() if row["kind"] == "record"]


def test_two_equal_candidates_ask_for_a_confirmation_and_keep_its_author_and_history(tmp_path):
    path = _start(tmp_path, {"x.py": PAYMENT, "y.py": PAYMENT})
    with closing(project_file.open_project(path, write=True)) as db:
        x, y = _id(db, "file:src/x.py"), _id(db, "file:src/y.py")
        _again(db, {"z.py": PAYMENT})
        z = _id(db, "file:src/z.py")
        assert z not in (x, y)
        now = project_file.state(db)
        (record,) = [row for row in now.values() if row["kind"] == "record"]
        assert record["fields"]["kind"] == "identity_match" and record["provenance"] == "identity"
        assert record["fields"]["payload"]["new"] == z and sorted(record["fields"]["payload"]["candidates"]) == sorted([x, y])
        (gap,) = [row for row in now.values() if row["kind"] == "gap"]
        assert gap["fields"]["subject_id"] == record["id"] and gap["fields"]["cause"] == "identity_match"
        assert _again(db, {"z.py": PAYMENT}) == 3  # an open proposal stays open at the next analysis
        assert record["id"] in project_file.state(db)
        assert project_file.confirm(db, record["id"], x, author="ada") == 4
        now = project_file.state(db)
        assert _id(db, "file:src/z.py") == x and z not in now and record["id"] not in now and gap["id"] not in now
        assert db.execute("SELECT kind, author FROM revisions WHERE rev = 4").fetchone() == ("resolution", "ada")
        assert [row for (row,) in db.execute("SELECT from_rev FROM versions WHERE object_id = ? ORDER BY from_rev", (x,))] == [1, 4]
        assert project_file.state(db, 3)[z]["fields"]["name"] == "z.py"  # the earlier revisions keep their ids


def test_distinct_candidates_keep_the_new_id(tmp_path):
    path = _start(tmp_path, {"x.py": PAYMENT, "y.py": PAYMENT})
    with closing(project_file.open_project(path, write=True)) as db:
        _again(db, {"z.py": PAYMENT})
        z = _id(db, "file:src/z.py")
        (record,) = [row["id"] for row in project_file.state(db).values() if row["kind"] == "record"]
        project_file.confirm(db, record, None, author="ada")
        assert _id(db, "file:src/z.py") == z and record not in project_file.state(db)


def test_a_file_a_partial_analysis_did_not_read_stays_open_with_a_gap(tmp_path):
    path = _start(tmp_path, {"a.py": PAYMENT, "b.py": OTHER})
    with closing(project_file.open_project(path, write=True)) as db:
        b = _id(db, "file:src/b.py")
        _again(db, {"a.py": PAYMENT}, unread={"src/b.py"})
        now = project_file.state(db)
        assert b in now
        (gap,) = [row for row in now.values() if row["kind"] == "gap"]
        assert gap["fields"]["subject_id"] == b and "non è stato letto" in gap["fields"]["description"]
        _again(db, {"a.py": PAYMENT})
        assert b not in project_file.state(db)  # read and gone: it ends


def test_to_envelope_reconstructs_technologies_and_preserves_libraries(tmp_path):
    given = envelope()
    given["entities"].append(_entity("module:web", "module", "web", location="internal", status="confirmed",
                                     technologies=["flask", "zod", "docker-compose"],
                                     libraries=[{"ecosystem": "npm", "name": "zod", "id": "zod", "path": "web/package.json", "line": 7},
                                                "my-helper"],
                                     evidence=[{"path": "codebase-modules.json", "line": 2}]))
    given["entities"].append(_entity("external:adobe.analytics", "external", "Adobe Analytics", location="external",
                                     node_type="servizio o API", status="inferred", provenance="registry"))
    rows = project_rows.assign(project_rows.from_envelope(given), {})
    path = tmp_path / "stack.daodan"
    project_file.create(path, name="demo", source={"tree_sha256": "0" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "test", "config": {}}, rows=rows)
    with closing(project_file.open_project(path)) as db:
        rebuilt = project_rows.to_envelope(db)
    by_ref = {item["ref"]: item for item in rebuilt["entities"]}
    assert by_ref["module:web"]["technologies"] == ["flask", "zod", "docker-compose"]
    assert len(by_ref["module:web"]["libraries"]) == 2
    assert "mark" not in by_ref["external:adobe.analytics"]  # catalog entry without a logo omits `mark`
    techs = {item["id"]: item for item in rebuilt["technologies"]}
    assert techs["zod"]["category"] == "library" and techs["zod"]["evidence"] == [{"path": "web/package.json", "line": 7}]
    assert techs["flask"]["category"] == "framework" and techs["docker-compose"]["category"] == "tool"
    assert "adobe.analytics" in techs and "mark" not in techs["adobe.analytics"]


def test_to_envelope_preserves_system_map_hierarchy_features_and_step_labels(tmp_path):
    rows = project_rows.assign([
        {"key": "node:App", "kind": "node", "provenance": "reference", "evidence": [],
         "fields": {"parent_id": None, "name": "App", "species": "altro", "position": "interno",
                    "status": "dedotto", "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "reference", "key": "node:App"}}}},
        {"key": "node:Voting", "kind": "node", "provenance": "reference", "evidence": [],
         "fields": {"parent_id": "node:App", "name": "Voting", "species": "funzionalità", "position": "interno",
                    "status": "dedotto", "abstraction": "astratto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "reference", "key": "node:Voting"}}}},
        {"key": "node:Page", "kind": "node", "provenance": "reference", "evidence": [],
         "fields": {"parent_id": "node:Voting", "name": "Page", "species": "schermata", "position": "interno",
                    "status": "dedotto", "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "reference", "key": "node:Page"}}}},
        {"key": "feature:checkout", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": None, "name": "checkout", "species": "funzionalità", "position": "interno",
                    "status": "dedotto", "abstraction": "astratto", "catalog_id": None,
                    "attributes": {"identity": {"producer": project_rows.PRODUCER, "key": "feature:checkout"}}}},
        {"key": "node:Voter", "kind": "node", "provenance": "reference", "evidence": [],
         "fields": {"parent_id": None, "name": "Voter", "species": "attore", "position": "esterno",
                    "status": "dedotto", "abstraction": "astratto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "reference", "key": "node:Voter"}}}},
        {"key": "edge:attiva:1", "kind": "edge", "provenance": "reference",
         "evidence": [{"kind": "source", "locator": "vote/app.py", "start_line": 10}],
         "fields": {"source_id": "node:Voter", "target_id": "node:Page", "kind": "attiva",
                    "grade": "dichiarato", "profile": None,
                    "attributes": {"identity": {"producer": "reference", "key": "edge:attiva:1"},
                                   "data": "choice of one option"}}},
        {"key": "flow:Cast", "kind": "flow", "provenance": "reference",
         "fields": {"name": "Cast a vote", "feature_id": None,
                    "attributes": {"identity": {"producer": "reference", "key": "flow:Cast"}}}},
        {"key": "flow:Cast#v", "kind": "variant", "provenance": "reference",
         "fields": {"flow_id": "flow:Cast", "name": "predefinita", "profile": None, "condition": None},
         "endpoints": [{"role": "entry", "node_id": "node:Voter"}]},
        {"key": "flow:Cast#s0", "kind": "step", "provenance": "reference",
         "fields": {"variant_id": "flow:Cast#v", "display_order": 0, "label": "choice of one option"},
         "edges": ["edge:attiva:1"], "transitions": []},
        {"key": "step:chiama:confirmed:node:Voter->node:Page@vote/app.py:12", "kind": "edge", "provenance": "analysis",
         "evidence": [{"kind": "source", "locator": "vote/app.py", "start_line": 12}],
         "fields": {"source_id": "node:Voter", "target_id": "node:Page", "kind": "chiama",
                    "grade": "confirmed", "profile": None,
                    "attributes": {"identity": {"producer": project_rows.PRODUCER,
                                                "key": "step:chiama:confirmed:node:Voter->node:Page@vote/app.py:12"}}}},
        {"key": "flow:Plain", "kind": "flow", "provenance": "analysis",
         "fields": {"name": "Plain", "feature_id": None,
                    "attributes": {"identity": {"producer": project_rows.PRODUCER, "key": "flow:Plain"}}}},
        {"key": "flow:Plain#v", "kind": "variant", "provenance": "analysis",
         "fields": {"flow_id": "flow:Plain", "name": "predefinita", "profile": None, "condition": None},
         "endpoints": [{"role": "entry", "node_id": "node:Voter"}]},
        {"key": "flow:Plain#s0", "kind": "step", "provenance": "analysis",
         "fields": {"variant_id": "flow:Plain#v", "display_order": 0, "label": "chiama"},
         "edges": ["step:chiama:confirmed:node:Voter->node:Page@vote/app.py:12"], "transitions": []},
    ], {})
    path = tmp_path / "sysmap.daodan"
    project_file.create(path, name="Voting App", source={"tree_sha256": "0" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "reference", "config": {}}, rows=rows)
    with closing(project_file.open_project(path)) as db:
        rebuilt = project_rows.to_envelope(db)
    by_ref = {item["ref"]: item for item in rebuilt["entities"]}
    assert by_ref["node:Voting"]["type"] == "funzionalità"
    assert by_ref["feature:checkout"]["type"] == "feature"
    members = {(m["member"], m["group"], m["view"]) for m in rebuilt["memberships"]}
    assert ("node:Voting", "node:App", "logical") in members
    assert ("node:Page", "node:Voting", "logical") in members
    flows = {f["ref"]: f for f in rebuilt["flows"]}
    assert flows["flow:Cast"]["steps"][0]["label"] == "choice of one option"
    assert "label" not in flows["flow:Plain"]["steps"][0]


def test_multi_surface_and_library_with_aux_cli_round_trip(tmp_path):
    """Review Focus #5 (envelope/.daodan/app_view layer): multi-surface app, library with aux CLI, and support workspace
    preserve module_category, module_kind, surfaces, and runnable end-to-end without altering species=='modulo'."""
    from daodan.core import app_view

    entities = [
        _entity("module:bsky", "module", "bsky.app", location="internal", status="confirmed",
                module_category="module", module_kind="app", surfaces=["android", "ios", "web"], runnable=True),
        _entity("module:bp", "module", "@blueprintjs/core", location="internal", status="confirmed",
                module_category="module", module_kind="library", surfaces=[], runnable=False),
        _entity("module:root", "module", "repo-root", location="internal", status="confirmed",
                module_category="support", module_kind="workspace", surfaces=[], runnable=False),
        _entity("file:apps/bsky/index.ts", "file", "index.ts", path="apps/bsky/index.ts", location="internal"),
        _entity("file:packages/core/index.ts", "file", "index.ts", path="packages/core/index.ts", location="internal"),
        _entity("file:package.json", "file", "package.json", path="package.json", location="internal"),
    ]
    memberships = [
        {"member": "file:apps/bsky/index.ts", "group": "module:bsky", "view": "logical"},
        {"member": "file:packages/core/index.ts", "group": "module:bp", "view": "logical"},
        {"member": "file:package.json", "group": "module:root", "view": "logical"},
    ]
    env = {"schema": "daodan/visual@1", "meta": {}, "entities": entities, "relations": [],
           "memberships": memberships, "gaps": [], "flows": [], "technologies": []}
    rows = project_rows.assign(project_rows.from_envelope(env), {})
    path = tmp_path / "taxonomy.daodan"
    project_file.create(path, name="demo", source={"tree_sha256": "0" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "test", "config": {}}, rows=rows)
    with closing(project_file.open_project(path)) as db:
        rebuilt = project_rows.to_envelope(db)
    by_ref = {item["ref"]: item for item in rebuilt["entities"]}
    assert by_ref["module:bsky"]["species"] == "modulo"
    assert "field_provenance" not in by_ref["module:bsky"]  # an older file names no author for the classification
    assert (by_ref["module:bsky"]["module_category"], by_ref["module:bsky"]["module_kind"],
            by_ref["module:bsky"]["surfaces"], by_ref["module:bsky"]["runnable"]) == (
        "module", "app", ["android", "ios", "web"], True
    )
    assert (by_ref["module:bp"]["module_category"], by_ref["module:bp"]["module_kind"],
            by_ref["module:bp"]["surfaces"], by_ref["module:bp"]["runnable"]) == (
        "module", "library", [], False
    )
    assert (by_ref["module:root"]["module_category"], by_ref["module:root"]["module_kind"],
            by_ref["module:root"]["surfaces"], by_ref["module:root"]["runnable"]) == (
        "support", "workspace", [], False
    )
    shown = {node["id"]: node for node in app_view.view(rebuilt)["nodes"]}
    assert (shown["module:bsky"]["module_category"], shown["module:bsky"]["module_kind"],
            shown["module:bsky"]["surfaces"], shown["module:bsky"]["runnable"]) == (
        "module", "app", ["android", "ios", "web"], True
    )
    assert (shown["module:bp"]["module_category"], shown["module:bp"]["module_kind"],
            shown["module:bp"]["surfaces"], shown["module:bp"]["runnable"]) == (
        "module", "library", [], False
    )
    assert (shown["module:root"]["module_category"], shown["module:root"]["module_kind"],
            shown["module:root"]["surfaces"], shown["module:root"]["runnable"]) == (
        "support", "workspace", [], False
    )


def test_visual_inputs_stamp_invalidates_when_runnable_box_changes(tmp_path):
    """Important #1: ViewCache stamp includes runnable-box.json so module classification updates are never stale."""
    import json
    from daodan.core import visual
    from daodan.core.delegated_tasks import runnable

    run_dir = tmp_path / "run1"
    snap = run_dir / "snapshot"
    snap.mkdir(parents=True)
    manifest = snap / "manifest.sqlite"
    manifest.write_bytes(b"")
    (run_dir / "state.json").write_text("{}", encoding="utf-8")

    stamp_before = visual.inputs_stamp(run_dir)
    rpath = runnable.path(manifest)
    rpath.write_text(json.dumps({"state": "ran", "output": {"modules": []}}), encoding="utf-8")
    stamp_after_create = visual.inputs_stamp(run_dir)
    assert stamp_after_create != stamp_before

    rpath.write_text(
        json.dumps({
            "state": "ran",
            "output": {
                "modules": [
                    {"unit": "web", "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True, "description": "Web."}
                ]
            },
        }),
        encoding="utf-8",
    )
    stamp_after_edit = visual.inputs_stamp(run_dir)
    assert stamp_after_edit != stamp_after_create
