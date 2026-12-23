"""A rule, a saved map and inverse reachability must all respect the same evidence."""
import json

from test_codebase_map_dynamic import code_graph, dynamic, observer, static_store, write_project

from daodan.core import edge_store
from daodan.core import engine_pass
from daodan.core import flow_paths
from daodan.core import flows
from daodan.core import system_map
from daodan.core import visual

FILES = {
    "controls.py": '@trigger("refresh")\ndef dispatch(fn):\n    fn("orders")\n',
    "handlers.py": "def save(key): pass\ndef cancel(key): pass\n",
}
ENTRY = "controls.py::dispatch"
EFFECT = "store:db/orders"
RULES = [
    {"link": "ingresso", "written": "trigger", "entry": "comando", "decorates": True},
    {"link": "scrive", "callee": "handlers.py::save", "store": "db", "key": "arg0"},
]
AREA = "pagamenti e abbonamenti"


def ordinary_map():
    return {"scope": [AREA], "nodes": [
        {"name": "Invio", "type": "funzionalità", "members": [ENTRY]},
        {"name": "Ordini", "type": "entità", "members": [EFFECT]}],
        "flows": [{"name": "Registrazione degli ordini", "types": ["funzionale"], "area": AREA,
                   "nodes": ["Invio", "Ordini"], "entries": ["Invio"], "effects": ["Ordini"],
                   "arrows": [{"from": "Invio", "to": "Ordini", "data": "ordine"}]}]}


def install_observation(manifest, name):
    with code_graph.Snapshot(manifest) as snap:
        out = edge_store.default_edge_store(manifest)
        static, _, _ = edge_store.read_edge_store(out, snap.store)
        line, = snap.connection.execute("SELECT l0 FROM sem_declarations WHERE name=?", (name,)).fetchone()
        line0, col = snap.connection.execute(
            "SELECT l0,c0 FROM sem_references WHERE last_name='fn' AND kind='call'").fetchone()
        sites = [{"file": "controls.py", "line": line0 - 1, "column": col, "name": "fn", "role": "call",
                  "callees": [{"kind": "project", "name": name, "file": "handlers.py", "line": line - 1}]}]
        rows, facts = dynamic.join(snap, "python", sites, static, observer)
        code_graph.write_observed(snap, out, "python", rows, {"resolver": "fixture", **facts})
        return facts


def test_an_exact_observation_disagreeing_with_scip_rechecks_the_saved_flow(tmp_path):
    _, manifest = write_project(tmp_path, FILES)
    with code_graph.Snapshot(manifest) as snap:
        save, = snap.connection.execute("SELECT id FROM sem_declarations WHERE name='save'").fetchone()
    static_store(manifest, {("controls.py", 3, "fn"): save})
    assert system_map.record(manifest, RULES, ordinary_map())["flows"][0]["reachability"] == "verified"
    assert install_observation(manifest, "cancel")["conflicts"]["count"] == 1
    for _ in range(2):
        loaded = system_map.load(manifest, RULES)["flows"][0]
        assert (loaded["reachability"], loaded["fresh"]) == ("unproved", False)
        edges = flows.cached_links(manifest, RULES)["edges"]
        site = [e for e in edges if e["site"] == "controls.py:3"]
        assert {e["to"] for e in site} == {"handlers.py::save", "handlers.py::cancel", EFFECT}
        assert all(e["conflict"] for e in site)
    assert install_observation(manifest, "save")["agree"] == 1
    assert system_map.load(manifest, RULES)["flows"][0]["reachability"] == "verified"


def test_a_test_file_double_monkeypatched_into_product_code_does_not_flag_a_conflict(tmp_path):
    _, manifest = write_project(tmp_path, {**FILES, "tests/test_controls.py": "def fake_save(key): pass\n"})
    with code_graph.Snapshot(manifest) as snap:
        save, = snap.connection.execute("SELECT id FROM sem_declarations WHERE name='save'").fetchone()
    static_store(manifest, {("controls.py", 3, "fn"): save})
    assert system_map.record(manifest, RULES, ordinary_map())["flows"][0]["reachability"] == "verified"
    with code_graph.Snapshot(manifest) as snap:
        out = edge_store.default_edge_store(manifest)
        static, _, _ = edge_store.read_edge_store(out, snap.store)
        line, = snap.connection.execute("SELECT l0 FROM sem_declarations WHERE name='fake_save'").fetchone()
        line0, col = snap.connection.execute(
            "SELECT l0,c0 FROM sem_references WHERE file='controls.py' AND last_name='fn' AND kind='call'").fetchone()
        sites = [{"file": "controls.py", "line": line0 - 1, "column": col, "name": "fn", "role": "call",
                  "callees": [{"kind": "project", "name": "fake_save", "file": "tests/test_controls.py", "line": line - 1}]}]
        rows, facts = dynamic.join(snap, "python", sites, static, observer)
        assert facts["conflicts"]["count"] == 0
        code_graph.write_observed(snap, out, "python", rows, {"resolver": "fixture", **facts})
    assert system_map.load(manifest, RULES)["flows"][0]["reachability"] == "verified"


def test_an_old_callee_based_write_survives_exact_evidence(tmp_path):
    _, manifest = write_project(tmp_path, FILES)
    static_store(manifest)
    assert install_observation(manifest, "save")["joined"] == 1
    card, = flow_paths.page(manifest, RULES)["cards"]
    steps = flow_paths.page(manifest, RULES, card_id=card["card_id"])["steps"]
    write, = [s for s in steps if s["to"] == EFFECT]
    result = flow_paths.record(manifest, RULES, {
        "card_id": card["card_id"], "steps": [write["n"]], "data": ["ordine"],
        "name": "Registrazione degli ordini", "area": AREA, "types": ["funzionale"]})
    assert result["status"] == "accepted"
    path = manifest.with_name(system_map.FILE)
    prior = json.loads(path.read_text())
    pin, = prior["flows"][0]["trace"]["steps"]
    assert pin.pop("confidence") == "observed"
    pin.pop("resolver")
    path.write_text(json.dumps(prior))
    loaded, = system_map.load(manifest, RULES)["flows"]
    assert loaded["fresh"] and loaded["arrows"][0]["proof"][0]["confidence"] == "observed"


def test_live_graph_stamp_tracks_input_files_and_the_indexer_identity(tmp_path, monkeypatch):
    _, manifest = write_project(tmp_path, FILES)
    directory = tmp_path / "run" / "snapshot"
    directory.mkdir(parents=True)
    manifest = manifest.rename(directory / "manifest.sqlite")
    static_store(manifest)
    stamp = visual.inputs_stamp(directory.parent)
    original = engine_pass.adapter_fingerprint
    monkeypatch.setattr(engine_pass, "adapter_fingerprint", lambda name: "changed" if name == "python" else original(name))
    changed = visual.inputs_stamp(directory.parent)
    assert changed != stamp
    from daodan.core.premap import path
    path(manifest).write_text("{}")
    assert visual.inputs_stamp(directory.parent) != changed
