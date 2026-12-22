"""The decisions of `benchmarks/secret-detection/measure_rules.py` that need no scanner: which rules the measure takes
(rule 7) and how rules 17 and 24 of the benchmark's README read the raw findings. Synthetic values only.

    python -B -m pytest -q -p no:cacheprovider tests/test_secrets_measure_rules.py
"""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path

from daodan.secrets import engine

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


def _value(seed: str, size: int = 32) -> str:
    """A synthetic value drawn from a hash: no credential, and no placeholder of the catalog."""
    return hashlib.sha256(seed.encode()).hexdigest()[:size]


def _found(rule: str, file: str, value: str, start: int, line: int = 1, *, source: str = "titus") -> dict:
    """A finding as `engine_scan` writes it, of the engine (`rule` a catalogue's id) or of the configuration."""
    return {"file": file, "line": line, "rule": measure_rules._named(source) + rule, "length": len(value),
            "sha256": hashlib.sha256(value.encode()).hexdigest()[:16], "value": value, "start": start,
            "end": start + len(value)}


def test_the_scan_keeps_each_findings_interval_and_drops_what_the_placeholders_take(tmp_path):
    """Rule 32: the engine's findings carry their interval in the file's UTF-8, and a scanner with the catalog's
    placeholders drops a value they take, as `Engine.findings` does."""
    secret = _value("scan")
    (tmp_path / "notes.txt").write_text(f"é key={secret}\nkey={'x' * 32}\n", encoding="utf-8")
    rule = engine.Rule(name="titus:np.sample.1", expression=r"key=([0-9a-fx]{32})", take=1, keywords=("key=",))
    bare, = measure_rules.engine_scan(engine.Engine([rule]), tmp_path, ["notes.txt"], "titus")[0][:1]
    assert (bare["start"], bare["end"], bare["value"]) == (7, 39, secret)  # `é` is two bytes
    held = measure_rules.engine_scan(engine.Engine([rule], measure_rules._placeholders()), tmp_path, ["notes.txt"],
                                     "titus")[0]
    assert [item["value"] for item in held] == [secret]
    configured = measure_rules._configured("titus")
    assert configured._placeholder is not None and configured.rules
    assert not any(compiled.rule.name.startswith("titus:") for compiled in configured.rules)


def test_rule_17_asks_whether_the_configuration_masks_the_secrets_interval():
    """Rule 17 as rule 32 reads it (SEC-ADV-06, CORP-02): a rule is left out when the configuration without Titus's
    rules masks each secret of its examples where the rule finds it, wholly; a value the placeholders take is masked by
    neither engine. The value alone is not enough: the same value elsewhere in the example is another place."""
    one, two, three, four = (_value(name) for name in ("one", "two", "three", "four"))
    raw = {"rules": [_found("np.twice.1", "np.twice.1/pos-0", one, 4),  # the first of two places
                     _found("np.pieces.1", "np.pieces.1/pos-0", two, 0),
                     _found("np.placeholder.1", "np.placeholder.1/pos-0", "x" * 32, 0),
                     _found("np.part.1", "np.part.1/pos-0", three, 0),
                     _found("np.whole.1", "np.whole.1/pos-0", four, 6),
                     _found("np.whole.1", "np.other.1/pos-0", four, 0)],  # another rule's example: not read
           "daodan": [_found("k.1", "np.twice.1/pos-0", one, 4 + 32 + 5, source="kingfisher"),
                      _found("k.1", "np.pieces.1/pos-0", two[:20], 0, source="kingfisher"),
                      _found("k.2", "np.pieces.1/pos-0", two[12:], 12, source="kingfisher"),
                      _found("k.1", "np.part.1/pos-0", three[:31], 0, source="kingfisher"),
                      _found("k.1", "np.whole.1/pos-0", "key=" + four, 2, source="kingfisher")]}
    raw["titus_bare"] = [dict(item, rule=item["rule"].rsplit(":", 1)[1]) for item in raw["rules"]]
    assert measure_rules._needless(raw, "titus") == {"np.pieces.1", "np.placeholder.1", "np.whole.1"}
    assert measure_rules._covered((3, 9), [(6, 9), (0, 4), (4, 6)]) and not measure_rules._covered((3, 9), [(0, 5), (6, 9)])


def test_rule_24_takes_a_rule_rule_17_leaves_out_where_alone_it_masks_a_provider_token(tmp_path, monkeypatch):
    """Rule 24 in the report (CORP-02): a rule whose examples the configuration masks is taken when, on the corpus, it
    alone masks a value labelled `provider_token`, unless it masks a negative example the configuration leaves too
    (rule 23); a value it alone masks that has no label waits for one."""
    import argparse
    import json

    bench, work = tmp_path / "bench", tmp_path / "work"
    (bench / "results").mkdir(parents=True)
    monkeypatch.setattr(measure_rules, "HERE", bench)
    rules = ["np.alone.1", "np.masked.1", "np.negative.1", "np.unlabelled.1"]
    corpus, examples, configured, labels = [], [], [], {}
    for rule in rules:
        secret, token = _value(rule + " example"), _value(rule + " token")
        examples.append(_found(rule, f"{rule}/pos-0", secret, 0))
        configured.append(_found("k.1", f"{rule}/pos-0", secret, 0, source="kingfisher"))
        (work / "titus-examples" / rule).mkdir(parents=True)
        (work / "titus-examples" / rule / "pos-0").write_text(secret + "\n", encoding="utf-8")
        file = rule + ".env"
        corpus.append(_found(rule, file, token, 4))
        (work / "demo" / "project").mkdir(parents=True, exist_ok=True)
        (work / "demo" / "project" / file).write_text(f"KEY={token}\n", encoding="utf-8")
        if rule != "np.unlabelled.1":
            labels[f"demo:{file}:1:{corpus[-1]['sha256']}"] = {"label": "provider_token"}
    masked = [_found("k.1", "np.masked.1.env", corpus[1]["value"], 4, source="kingfisher")]
    negative = _found("np.negative.1", "np.negative.1/neg-0", _value("a sample of the docs"), 0)
    (work / "titus-examples" / "np.negative.1" / "neg-0").write_text(negative["value"] + "\n", encoding="utf-8")
    labels[f"titus-examples:np.negative.1/neg-0:1:{negative['sha256']}"] = {"label": "placeholder"}
    (bench / "labels.json").write_text(json.dumps(labels), encoding="utf-8")
    row = {"seconds": {"engine": 0.1}, "filtered": 0, "slowest": {}, "findings": {}}
    (bench / "results" / "titus-engine.json").write_text(json.dumps(
        {"titus": "1.3.1", "taken": rules, "refused": {}, "unreported": [], "cases": {"demo": row, "titus-examples": row}}),
        encoding="utf-8")
    (work / "demo" / "secrets.json").write_text(json.dumps({"canary": []}), encoding="utf-8")
    for folder, found, daodan in ((work / "demo", corpus, masked),
                                  (work / "titus-examples-rules", examples + [negative], configured)):
        folder.mkdir(exist_ok=True)
        bare = [dict(item, rule=item["rule"].rsplit(":", 1)[1]) for item in found]
        (folder / "titus-engine.json").write_text(json.dumps({"rules": found, "titus_bare": bare, "daodan": daodan}),
                                                  encoding="utf-8")
    out, queue = tmp_path / "summary.json", tmp_path / "queue.jsonl"
    assert measure_rules.report_all(argparse.Namespace(work=work, source="titus", queue=queue, out=out)) == 0
    decided = {rule: row["decision"] for rule, row in json.loads(out.read_text(encoding="utf-8"))["rules"].items()}
    assert decided == {
        "np.alone.1": "taken: alone it masks a provider_token of the corpus (24)",
        "np.masked.1": "out: the configuration masks its examples (17)",
        "np.negative.1": "out: alone it masks a provider_token of the corpus, and a negative example (23, 24)",
        "np.unlabelled.1": "pending: unlabelled findings"}
    assert [json.loads(line)["rules"] for line in queue.read_text(encoding="utf-8").splitlines()] == [["np.unlabelled.1"]]


def test_the_measure_reports_a_key_store_as_gitleaks_does_a_file(tmp_path):
    """Line 0 and no value, so the label of gitleaks's `pkcs12-file` holds for Daodan's finding too."""
    from daodan.core import secret_mask
    pfx = b"\x30\x80\x02\x01\x03\x30\x80" + bytes.fromhex("06092a864886f70d010701") + b"\0" * 9
    (tmp_path / "cert.p12").write_bytes(pfx)
    (tmp_path / "keystore.p12").write_text("a placeholder of the build\n", encoding="utf-8")
    assert measure_rules.measure.daodan(tmp_path, ["cert.p12", "keystore.p12"]) == [
        {"file": "cert.p12", "line": 0, "rule": secret_mask.KEY_STORE, "length": 0, "value": "",
         "sha256": hashlib.sha256(b"").hexdigest()[:16]}]
