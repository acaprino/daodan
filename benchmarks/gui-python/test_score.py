"""The measures of `score.py` on hand-made shards and references, without Modal.

    python -m pytest benchmarks/gui-python/test_score.py -q
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("gui_python_score", Path(__file__).with_name("score.py"))
score = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(score)

DESKTOP = {"kind": "starts", "root": ".", "argv": ["viewer"], "surface": "desktop"}
CLI = {"kind": "starts", "root": ".", "argv": ["viewer-cli"], "surface": "cli"}


def _write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def root(tmp_path):
    _write(tmp_path / "benchmarks/gui-python/corpus.json", {"cases": {
        "viewer": {"toolkit": "pyqt6", "role": "mixed", "window": "Viewer"},
        "tui": {"toolkit": "textual", "role": "negative", "window": None},
        "later": {"toolkit": "kivy", "role": "gui", "window": "Later"}}})
    for folder, name, starts in (("examples", "tui", [{"kind": "starts", "root": ".", "argv": ["tui"], "surface": "tui"}]),
                                 ("benchmarks/gui-python/cases", "viewer", [DESKTOP, CLI]),
                                 ("benchmarks/gui-python/cases", "later", [])):
        _write(tmp_path / folder / name / "source.json", {"commit": name})
        _write(tmp_path / folder / name / "commands.json", {"commands": starts})
    return tmp_path


def _run(folder: Path, projects: dict) -> Path:
    _write(folder / "kiri-corpus-0.json", {"daodan": "x", "projects": projects})
    return folder


def test_local_and_model_starts_the_window_and_false_desktop_are_counted_apart(root):
    run = _run(root / "run", {
        "viewer": {"state": "ran", "starts": [{"root": ".", "argv": ["viewer"]}, {"root": ".", "argv": ["viewer-cli"]}],
                   "discovery": {"output": {"commands": [{**DESKTOP}, {**CLI, "surface": "desktop"}]}},
                   "apps": [{"state": "ready", "window": {"title": "Viewer — untitled"}}]},
        "tui": {"state": "ran", "starts": [{"root": ".", "argv": ["tui"], "surface": "desktop"}], "apps": []}})
    result = score.score(run, root=root)
    viewer = result["casi"]["viewer"]
    assert (viewer["avvio_locale"], viewer["superficie_locale"]) == ("si", "no")  # found, on no surface
    assert (viewer["avvio_modello"], viewer["superficie_modello"], viewer["finestra"]) == ("si", "si", "sua")
    assert viewer["falsi_desktop"] == ["viewer-cli"] and result["casi"]["tui"]["falsi_desktop"] == ["tui"]
    assert result["casi"]["later"] == {"toolkit": "kivy", "ruolo": "gui", "esito": "non_misurato"}
    assert result["totali"] | {"non_misurati": None} == {
        "casi_gui": 1, "avvio_locale": 1, "superficie_locale": 0, "avvio_modello": 1, "superficie_modello": 1,
        "finestra_sua": 1, "finestra_altra": 0, "falsi_desktop": 2, "toolkit_con_chiamate": [], "non_misurati": None,
        "modello_non_misurati": [], "toolkit_con_controlli": [], "toolkit_con_pressioni": []}


def test_a_model_that_did_not_answer_measured_nothing_and_says_why(root):
    gap = {"kind": "box_engine_failed", "detail": "the provider did not answer in time, twice"}
    run = _run(root / "run", {"viewer": {"state": "ran", "starts": [{"root": ".", "argv": ["viewer"]}],
                                         "discovery": {"state": "failed", "output": None, "gaps": [gap]}}})
    result = score.score(run, root=root)
    viewer = result["casi"]["viewer"]
    assert (viewer["avvio_locale"], viewer["avvio_modello"], viewer["superficie_modello"]) == ("si", "non_misurato", "-")
    assert viewer["causa_modello"] == "box_engine_failed: the provider did not answer in time, twice"
    assert result["totali"]["avvio_modello"] == 0 and result["totali"]["modello_non_misurati"] == ["viewer"]


def test_a_window_that_is_not_the_cases_is_named_and_a_lost_window_is_a_regression(root):
    base = _run(root / "base", {"viewer": {"state": "ran", "apps": [{"state": "ready", "window": {"title": "Viewer"}}]}})
    run = _run(root / "run", {"viewer": {"state": "ran", "apps": [{"state": "ready", "window": {"title": "Error"}}]}})
    result = score.score(run, base, root=root)
    viewer = result["casi"]["viewer"]
    assert (viewer["avvio_modello"], viewer["finestra"], viewer["causa"]) == ("-", "altra", "finestra «Error»")
    assert result["regressioni"] == ["viewer"]


def test_a_case_not_measured_on_one_side_is_no_regression_and_the_start_calls_are_counted(root):
    base = _run(root / "base", {
        "viewer": {"state": "ran", "apps": [{"state": "ready", "window": {"title": "Viewer"}, "startup": 3}]},
        "later": {"state": "ran", "apps": [{"state": "ready", "window": {"title": "Later"}}]}})
    run = _run(root / "run", {"viewer": {"state": "blocked", "phase": "checkout", "cause": "git: timed out"}})
    result = score.score(run, base, root=root)
    assert result["casi"]["viewer"] == {"toolkit": "pyqt6", "ruolo": "mixed", "esito": "non_misurato",
                                        "causa": "checkout: git: timed out"}
    assert result["regressioni"] == [] and result["totali"]["non_misurati"] == ["later", "tui", "viewer"]
    before = score.score(base, root=root)
    assert before["casi"]["viewer"]["chiamate_avvio"] == 3 and before["totali"]["toolkit_con_chiamate"] == ["pyqt6"]
    blocked = _run(root / "late", {"viewer": {"state": "blocked", "phase": "run", "cause": "Daodan failed"}})
    assert score.score(blocked, base, root=root)["regressioni"] == ["viewer"]  # Daodan's own failure counts


def test_an_app_that_did_not_start_gives_its_gap_as_the_cause(root):
    run = _run(root / "run", {"viewer": {"state": "ran", "apps": [{"state": "not_started"}],
                                         "gaps": [{"kind": "explore_failed"}, {"kind": "restore_failed", "detail": "wx"}]}})
    assert score.score(run, root=root)["casi"]["viewer"]["causa"] == "restore_failed: wx"


def test_a_project_in_two_shards_is_refused(root):
    run = _run(root / "run", {"viewer": {"state": "ran"}})
    _write(run / "kiri-corpus-1.json", {"projects": {"viewer": {"state": "ran"}}})
    with pytest.raises(ValueError, match="two shards"):
        score.rows(run)


def test_handler_ids_are_distinct_and_a_press_counts_once_even_if_it_reaches_two(root):
    sites = [{"id": name, "tech": tech} for name, tech in (
        ("a", "tkinter"), ("a", "tkinter"), ("b", "tkinter"), ("c", "customtkinter"))]
    sites[-1]["symbol"] = "c"  # a lambda: the site's symbol is its own declaration
    row = {"state": "ran", "link_calls": {"handlers": {"sites": sites, "doubt": {"partial": 2}}},
           "apps": [{"state": "ready", "window": {"title": "Viewer"}, "explored": {"recorded": 3}}],
           "presses": [{"state": "pressed", "recorded": True, "joined": ids}
                       for ids in (["a", "b"], ["other"], [])] + [{"state": "failed", "joined": ["c"]}]}
    run = _run(root / "run", {"viewer": row, "later": {**row, "apps": []}})
    result = score.score(run, root=root)
    assert result["casi"]["viewer"]["gestori"] == {
        "distinti": 3, "per_toolkit": {"tkinter": 2, "customtkinter": 1}, "raggiunti": 2,
        "non_raggiunti": 1, "pressioni_con_gestore": 1, "senza_join": 1, "dubbi": {"partial": 2},
        "scritti": {"distinti": 1, "raggiunti": 0}}
    assert result["totali"]["casi_con_gestori_non_raggiunti"] == ["viewer"]


def test_missing_graph_or_missing_presses_cannot_qualify_as_unreached():
    assert score.handlers({"link_calls": {"handlers": {"gap": ["no graph"]}}}, 0) == {}
    with pytest.raises(ValueError, match="recorded intervals"):
        score.handlers({"link_calls": {"handlers": {"sites": [], "doubt": {}}}}, 1)


def test_seven_window_run_reproduces_the_handler_intersections():
    result = score.score(score.HERE / "results" / "49752491758")
    assert result["totali"]["finestra_sua"] == 7
    counts = {}
    for name, row in result["casi"].items():
        if "gestori" in row:
            found = row["gestori"]
            assert found["senza_join"] == 0
            counts[name] = (found["distinti"], found["non_raggiunti"], row.get("con_chiamate", 0),
                            found["pressioni_con_gestore"])
    assert counts == {
        "ctk-theme-builder": (54, 50, 6, 6), "gtimelog": (0, 0, 1, 0), "normcap": (37, 34, 2, 2),
        "porcupine": (156, 121, 5, 5), "suncal": (286, 284, 2, 2), "syncplay": (0, 0, 4, 0),
        "tap-adql-sandbox": (9, 9, 0, 0)}
    assert result["casi"]["ctk-theme-builder"]["gestori"]["per_toolkit"] == {"tkinter": 54}
    assert len(result["totali"]["casi_con_gestori_non_raggiunti"]) == 5


def test_the_run_with_the_lambdas_keeps_the_named_handlers_and_counts_the_written_ones_apart():
    before, after = (score.rows(score.HERE / "results" / run) for run in ("49752491758", "49795830086"))
    for name, row in after.items():
        assert row["commit"] == before[name]["commit"]
        named = [{s["id"] for s in one["link_calls"]["handlers"]["sites"] if s["symbol"] != s["id"]} for one in (before[name], row)]
        assert named[0] == named[1]  # the 542 of the earlier run, by declaration
    result = score.score(score.HERE / "results" / "49795830086")
    written = {name: tuple(row["gestori"]["scritti"].values()) for name, row in result["casi"].items() if "gestori" in row}
    assert written == {"ctk-theme-builder": (21, 1), "gtimelog": (0, 0), "normcap": (14, 0), "porcupine": (15, 0),
                       "suncal": (92, 0), "syncplay": (0, 0), "tap-adql-sandbox": (15, 0)}  # 157, as `dubbi` counted them
    assert all(row["gestori"]["scritti"]["distinti"] == row["gestori"]["dubbi"].get("lambda", 0)
               for row in result["casi"].values() if "gestori" in row)
    reached = sum(row["gestori"]["raggiunti"] - row["gestori"]["scritti"]["raggiunti"]
                  for row in result["casi"].values() if "gestori" in row)
    assert reached == 43  # 44 in the earlier run: `run_in_thread.check`, a thread's poll, is in no interval of this one


def test_every_original_handler_site_is_reviewed_once_before_counting_functions():
    folder = score.HERE / "results" / "49752491758"
    original = score.rows(folder)
    review = json.loads((folder / "handler-audit.json").read_text(encoding="utf-8"))
    assert review["original"] == folder.name
    projects = review["projects"]
    assert set(projects) == {name for name, row in original.items() if row["link_calls"]["handlers"]["sites"]}
    counts = {}
    observed_actions = set()
    for name, project in projects.items():
        row = original[name]
        assert row["commit"] == project["commit"]
        grades = {grade: set() for grade in ("action", "widget", "custom", "indirect", "data",
                                            "schedule", "remove", "logging", "io")}
        sites = row["link_calls"]["handlers"]["sites"]
        assert len({(s["site"], s["column"], s["argument"]) for s in sites}) == len(sites)
        for source, inspected in zip(sites, project["sites"], strict=True):
            site, column, arg, call, value, _, grade = inspected
            assert (site, column, arg) == (source["site"], source["column"], source["argument"])
            assert call and value
            grades[grade].add(source["id"])
        actions = grades["action"]
        ui = actions | grades["widget"]
        unknown = (grades["custom"] | grades["indirect"]) - ui
        other = {s["id"] for s in sites} - ui - unknown
        intervals = [set(p.get("joined", [])) for p in row["presses"] if p["state"] == "pressed" and p["recorded"]]
        hits = [len(ui & interval) for interval in intervals]
        for interval in intervals:
            action_hits = actions & interval
            if ui & interval:
                assert len(action_hits) == 1
            observed_actions.update((name, declaration) for declaration in action_hits)
        counts[name] = (len(actions), len(ui - actions), len(unknown), len(other),
                        len(ui.intersection(set().union(*intervals))), hits.count(1), sum(n > 1 for n in hits))
    assert len(observed_actions) == 6
    assert counts == {
        "ctk-theme-builder": (42, 6, 1, 5, 2, 0, 6), "normcap": (7, 2, 15, 13, 1, 1, 0),
        "porcupine": (61, 29, 46, 20, 15, 0, 3), "suncal": (116, 88, 67, 15, 1, 1, 0),
        "tap-adql-sandbox": (9, 0, 0, 0, 0, 0, 0)}


def test_every_case_of_the_corpus_is_in_the_catalogue_with_the_starts_its_role_needs():
    folders = score.catalogue(score.ROOT, score.CATALOGUE)
    for name, one in json.loads((score.HERE / "corpus.json").read_text(encoding="utf-8"))["cases"].items():
        starts = [start for start in json.loads((folders[name] / "commands.json").read_text(encoding="utf-8"))["commands"]
                  if start["kind"] == "starts"]
        surfaces = {start.get("surface") == "desktop" for start in starts}
        assert (True in surfaces) == (one["role"] != "negative"), name  # a gui case may state a tool beside its window
        assert False in surfaces or one["role"] != "mixed", name
        assert bool(one["window"]) == (one["role"] != "negative"), name
