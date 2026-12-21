"""The identities between two real revisions of a project, replayed from the rows
`benchmarks/project-history/revisions.py` recorded. Git's own line mapping says which object is which; nothing is
mapped again here, and no code of the projects is read or executed."""
from __future__ import annotations

import importlib.util
import json
from contextlib import closing
from pathlib import Path

import pytest

from daodan.core import project_file

BENCHMARK = Path(__file__).resolve().parents[1] / "benchmarks" / "project-history"
spec = importlib.util.spec_from_file_location("project_history_revisions", BENCHMARK / "revisions.py")
revisions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(revisions)

# Kind -> the objects whose line moved and kept their id, and the ambiguous ones, as the benchmark's README gives them.
COUNTS = {"actual": {"node": (5, 4), "flow": (51, 4), "call": (69, 13)},
          "linkding": {"node": (0, 0), "flow": (18, 0), "call": (63, 8)},
          "viewer": {"node": (6, 0), "flow": (9, 0), "call": (1, 0)}}


@pytest.fixture(scope="module")
def history(request, tmp_path_factory):
    """The project file with both revisions, the ids of their objects and how they went on."""
    record = json.loads((revisions.RESULTS / f"{request.param}.json").read_text(encoding="utf-8"))
    path = tmp_path_factory.mktemp("history") / f"{request.param}.daodan"
    revisions.replayed(record, path)
    with closing(project_file.open_project(path)) as db:
        states = [project_file.state(db, rev) for rev in (1, 2)]
        before, after = map(revisions.objects, states)
        yield request.param, db, states, before, after, revisions.compared(record, before, after)


every = pytest.mark.parametrize("history", COUNTS, indirect=True)


@every
def test_a_unique_correspondence_keeps_its_id_and_no_id_goes_to_another_object(history):
    case, *_, found = history
    for kind, said in found.items():
        assert not said["lost"] and not said["swapped"], kind
        assert (len(said["moved"]), len(said["ambiguous"])) == COUNTS[case][kind], kind


@pytest.mark.parametrize("history", ["actual", "linkding"], indirect=True)
def test_ambiguous_calls_stay_separate_and_each_revision_shows_its_own(history):
    _, db, (first, second), before, after, found = history
    changes = project_file.changes(db, 1, 2)
    places = {(source, target, site.rpartition(":")[0]) for source, target, *_, site in found["call"]["ambiguous"]}
    old, new = ({object_id: key for key, object_id in side["call"].items()
                 if (key[0], key[1], key[-1].rpartition(":")[0]) in places} for side in (before, after))
    ended = {before["call"][key] for key in found["call"]["ambiguous"]}
    assert ended <= old.keys() & set(changes["removed"]) and not ended & second.keys()
    begun = new.keys() - old.keys()
    assert len(begun) >= 2 and begun <= set(changes["added"])  # an object for each
    for state, calls in ((first, old), (second, new)):
        for object_id, key in calls.items():
            assert state[object_id]["fields"]["attributes"]["site"] == key[-1]


@every
def test_a_moved_call_and_a_moved_flow_show_the_line_before_and_the_line_after(history):
    _, db, states, before, after, found = history
    for kind in ("call", "flow"):
        now = {object_id: key[-1] for key, object_id in after[kind].items()}
        sites = {before[kind][key]: [key[-1], now[before[kind][key]]] for key in found[kind]["moved"]}
        sites = {object_id: pair for object_id, pair in sites.items() if pair[0] != pair[1]}  # not a use of a whole file
        assert sites
        for object_id, pair in sites.items():
            rows = [state[object_id] for state in states]
            assert [row["fields"]["attributes"]["site"] for row in rows] == pair
            if kind == "call":
                assert [f"{row['evidence'][0]['locator']}:{row['evidence'][0]['start_line']}" for row in rows] == pair
        object_id, pair = next(iter(sites.items()))
        assert [entry["value"]["value"] for entry in project_file.field_history(db, object_id, "/attributes/site")] == pair
        last = project_file.object_history(db, object_id)[-1]
        assert last["change"] == "changed" and "site" in last["fields"]
