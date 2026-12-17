"""The decisions of `benchmarks/secret-detection/measure_rules.py` that need no scanner: which rules the measure takes
(rule 7) and how rules 17 and 24 of the benchmark's README read the raw findings. Synthetic values only.

    python -B -m pytest -q -p no:cacheprovider tests/test_secrets_measure_rules.py
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "benchmarks" / "secret-detection"
_spec = importlib.util.spec_from_file_location("measure_rules", HERE / "measure_rules.py")
measure_rules = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(measure_rules)


def test_the_measure_takes_a_part_a_harm_keeps_out_as_it_takes_the_rules_left_out(monkeypatch):
    """Rules 7 and 9: the measure runs every rule with nothing left out, so a harm is measured again; a part of another
    rule that the register leaves out under `except` is measured too, as one it takes under `components` (INTAKE-10)."""
    register = {"betterleaks": {"components": ["polymarket-passphrase"],
                                "except": {"aws-secret-access-key": "a harm", "generic-api-key": "a harm"}}}
    monkeypatch.setattr(measure_rules.patterns, "load", lambda path=None: register)
    rules = [{"id": "generic-api-key", "regex": r"key=(\w{20})", "keywords": ["key="]},
             {"id": "aws-secret-access-key", "regex": r"secret=(\w{40})", "keywords": ["secret="], "skipReport": True},
             {"id": "polymarket-passphrase", "regex": r"pass=(\w{64})", "keywords": ["pass="], "skipReport": True},
             {"id": "sentry-org", "regex": r"o(\d{6})", "keywords": ["o"], "skipReport": True}]
    taken, refused, unreported = measure_rules.candidates("betterleaks", rules)
    assert [entry["name"] for entry in taken] == [
        "betterleaks:generic-api-key", "betterleaks:aws-secret-access-key", "betterleaks:polymarket-passphrase"]
    assert (refused, unreported) == ({}, ["sentry-org"])
