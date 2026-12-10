"""Partial Kiri runs at one revision can contribute to one corpus report."""
import csv
import json
from pathlib import Path
import runpy

import pytest

SUMMARY = runpy.run_path(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime/summarize.py"))["summary"]


def shard(folder, projects, **settings):
    folder.mkdir(exist_ok=True)
    data = {"daodan": "same-build", "automatic_approvals": True, **settings, "projects": projects}
    (folder / "kiri-corpus-0.json").write_text(json.dumps(data), encoding="utf-8")


@pytest.fixture
def runs(tmp_path):
    for name in ("alpha", "beta"):
        folder = tmp_path / "examples" / name
        folder.mkdir(parents=True)
        (folder / "source.json").write_text(json.dumps({"commit": name}), encoding="utf-8")
        (folder / "commands.json").write_text('{"commands": []}', encoding="utf-8")
    first, second = tmp_path / "first", tmp_path / "second"
    shard(first, {"alpha": {"commit": "alpha", "state": "ran", "seconds": 2}})
    return first, second


def test_supplement_fills_missing_projects_and_counts_repeated_measurements_once(tmp_path, runs):
    first, second = runs
    shard(second, {"alpha": {"commit": "alpha", "state": "ran", "seconds": 5},
                   "beta": {"commit": "beta", "state": "ran", "seconds": 7}}, discovery=False)
    report = SUMMARY(tmp_path, first, tmp_path / "report", supplement=second)
    assert (report["attesi"], report["misurati"], report["mancanti"]) == (2, 2, [])
    assert report["presenti_in_entrambe_le_corse"] == ["alpha"]
    with (tmp_path / "report/kiri-corpus.csv").open(encoding="utf-8", newline="") as stream:
        assert [(r["progetto"], r["secondi"]) for r in csv.DictReader(stream)] == [("alpha", "2"), ("beta", "7")]


@pytest.mark.parametrize(("settings", "message"), [
    ({"daodan": "other-build"}, "different Daodan commits"),
    ({"automatic_approvals": False}, "different network approval policies"),
    ({"discovery": True}, "different command discovery modes"),
])
def test_supplement_rejects_incompatible_measurements(tmp_path, runs, settings, message):
    first, second = runs
    shard(second, {"beta": {"commit": "beta", "state": "ran"}}, **settings)
    with pytest.raises(ValueError, match=message):
        SUMMARY(tmp_path, first, tmp_path / "report", supplement=second)
