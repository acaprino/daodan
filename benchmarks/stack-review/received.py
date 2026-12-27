"""Say which labelled errors reached the model, and why the others did not, from the frozen inputs alone.

    python benchmarks/stack-review/received.py
    pytest benchmarks/stack-review/received.py

It asks nothing and runs nothing: it reads inputs/ and cases.json, writes one row per error, control and label without a
module in received.json, and prints the counts. The rule is in the README, «Which errors reach the model».
"""
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]

import score  # noqa: E402
from corpus import CASES, frozen, labels  # noqa: E402
from daodan.core.delegated_tasks import stack_review  # noqa: E402

FILE = HERE / "received.json"
REASONS = ("module_missing", "context_not_enough", "question_not_generated")
CONTEXT = ("over_budget", "one_place")  # the states of a technology the record holds with too little to ask or to send


def _key(row: dict) -> tuple[str, int]:
    return row["module"], row["label"]


def _held(label: dict, module: dict, aliases: dict) -> list[str]:
    """What names the label's technology in the module's frozen record: the registry id of each assignment and of each
    declared package that does, "" for a package with none."""
    names = [*((tech, tech) for tech in module["technologies"]),
             *((ident, f"{ecosystem}:{name}") for ident, ecosystem, name in module["libraries"])]
    return [ident for ident, name in names if score._level(label, module, name, aliases) is not None]


def _changes(question: dict, sites: list[dict]) -> bool:
    """Whether the review's own checks would keep an answer that changes the assignment: a `challenge` of an assigned
    technology, a `suggest` of a missing one, citing every site the question has."""
    answer = {"question": question["id"], "decision": "challenge" if question["assignment"] else "suggest",
              "scope": "mixed", "evidence": question["evidence"]}
    return stack_review._drop(answer, question, {site["id"]: site for site in sites}, set()) is None


def classified(case: dict, wanted: list[dict]) -> dict[str, list[dict]]:
    """The errors, the controls and the labels without a module of one case, each with what the model received of it."""
    rows, aliases = score.baseline(case, wanted)["rows"], score._aliases(case)
    every = [(q["module"], q["candidate"], q["issue"]) for q in case["open"]]
    fits = {_key(row) for issue, row in score.answered(case, wanted, rows, every) if score.corrects(issue, row)}
    reached, received, changes = set(), set(), set()
    for call in case["given"]["calls"]:
        for q in call["questions"]:
            for issue, row in score.answered(case, wanted, rows, [(call["module"], q["candidate"], q["issue"])]):
                reached.add(_key(row))
                if score.corrects(issue, row):
                    received.add(_key(row))
                if _changes(q, call["sites"]):
                    changes.add(_key(row))
    called, asking = {call["module"] for call in case["given"]["calls"]}, {module for module, _, _ in every}
    errors, controls = [], []
    for row in rows:
        key, label, module = _key(row), wanted[row["label"]], case["modules"][row["module"]]
        said = {"case": case["case"], "label": row["label"], "root": label["module"], "module": row["module"],
                "ids": label["ids"], "scope": label.get("scope")}
        if not row["error"]:
            controls.append({**said, "control": "presence" if label["present"] else "absence",
                             "received": key in reached, "can_change": key in changes})
            continue
        place = "sent" if row["module"] in called else "over_budget" if row["module"] in asking else "no_question"
        named = any(asker == row["module"] and score._level(label, module, name, aliases) is not None
                    for asker, name, _ in every)
        held = _held(label, module, aliases)
        technology = ("sent" if key in received else "over_budget" if key in fits else "unfit" if named else
                      "one_place" if held else "not_in_record")
        reason = (None if technology == "sent" else REASONS[0] if place != "sent" else
                  REASONS[1] if technology in CONTEXT else REASONS[2])
        errors.append({**said, "error": row["error"], "received": technology == "sent", "reason": reason,
                       "module_state": place, "technology_state": technology,
                       "can_change": key in received & changes,
                       "registry_ids": sorted({ident for ident in held if ident}), "basis": label["basis"],
                       "files": len({site.rpartition(":")[0] for site in label["sites"]})})
    placed = {row["label"] for row in rows}
    return {"errors": errors, "controls": controls, "no_module": [
        {"case": case["case"], "label": index, "root": label["module"], "ids": label["ids"],
         "present": label["present"], "scope": label.get("scope")}
        for index, label in enumerate(wanted) if index not in placed]}


def table() -> dict[str, list[dict]]:
    wanted = {case["case"]: case["labels"] for case in labels()["cases"]}
    found = [classified(frozen(name), wanted[name]) for name in CASES]
    return {part: [row for one in found for row in one[part]] for part in ("errors", "controls", "no_module")}


def possible_wins(rows: dict[str, list[dict]]) -> list[str]:
    """Upper bound before any inference. Even perfect answers must beat A on two distinct projects."""
    recoverable = Counter(row["case"] for row in rows["errors"] if row["can_change"])
    wanted = {case["case"]: case["labels"] for case in labels()["cases"]}
    return [name for name in CASES if recoverable[name] > score.baseline(frozen(name), wanted[name])["credit"]]


def counts(rows: dict[str, list[dict]]) -> dict:
    """Per case and in all: the errors by outcome and by the state of module and technology, the controls and the
    labels without a module apart."""
    def of(name):
        errors, controls, apart = ([row for row in rows[part] if name in (None, row["case"])]
                                   for part in ("errors", "controls", "no_module"))
        count = lambda found, **wanted: sum(all(row[k] == v for k, v in wanted.items()) for row in found)  # noqa: E731
        declared = [row for row in errors if row["technology_state"] == "one_place" and row["error"] == "omission"]
        return {"errors": len(errors), "received": count(errors, received=True),
                "received_can_change": count(errors, can_change=True),
                **{reason: count(errors, reason=reason) for reason in REASONS},
                "states": dict(sorted(Counter(f"{row['module_state']} / {row['technology_state']}"
                                              for row in errors).items())),
                "declared_in_one_file": {"all": len(declared), "no_registry_id": count(declared, registry_ids=[]),
                                         "label_cites_two_files": sum(row["files"] > 1 for row in declared)},
                "not_in_record_by_basis": dict(sorted(Counter(row["basis"] for row in errors
                                                              if row["technology_state"] == "not_in_record").items())),
                "controls": {kind: {"all": count(controls, control=kind),
                                    "received": count(controls, control=kind, received=True),
                                    "can_change": count(controls, control=kind, can_change=True)}
                             for kind in ("presence", "absence")},
                "no_module": len(apart)}
    return {**{name: of(name) for name in CASES}, "all": of(None)}


def text(rows: dict[str, list[dict]]) -> str:
    """One row per line, so that a change of one row is a change of one line."""
    parts = [f' "{part}": [\n' + ",\n".join("  " + json.dumps(row, sort_keys=True) for row in found) + "\n ]"
             for part, found in rows.items()]
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main() -> int:
    rows = table()
    FILE.write_text(text(rows), encoding="utf-8")
    print(json.dumps({**counts(rows), "possible_wins": possible_wins(rows)}, indent=1))
    return 0


def _label(ids, present, module="api"):
    return {"module": module, "ids": list(ids), "present": present, "scope": None, "basis": "source",
            "sites": ["api/x:1", "api/y:2"]}


def test_each_state_and_reason():
    """One module with a call, one the budget left out, one with no question, one label with no module at all."""
    question = lambda ident, name, issue, evidence: {"id": ident, "candidate": name, "issue": issue,  # noqa: E731
                                                     "assignment": None if issue == "omission" else "declared",
                                                     "evidence": evidence, "component": False}
    sites = [{"id": 1, "kind": "declaration", "path": "api/p"}, {"id": 2, "kind": "source", "path": "api/x"}]
    questions = [question(1, "redis", "omission", [1, 2]), question(2, "celery", "scope", [1]),
                 question(3, "django", "scope", [1, 2])]
    case = {"case": "p", "gaps": [], "modules": {
        "api": {"paths": ["api"], "technologies": ["celery", "django", "mkdocs"],
                "libraries": [["", "pypi", "lage"], ["redis", "pypi", "redis"]]},
        "web": {"paths": ["web"], "technologies": ["react"], "libraries": [["", "npm", "lage"]]},
        "docs": {"paths": ["docs"], "technologies": [], "libraries": []}},
        "given": {"calls": [{"module": "api", "sites": sites, "questions": questions}], "gaps": []},
        "open": [*({"module": "api", **q} for q in questions),
                 {"module": "api", "candidate": "pypi:gone", "issue": "omission"},
                 {"module": "web", "candidate": "react", "issue": "scope"}]}
    wanted = [_label(["redis"], True), _label(["celery"], False), _label(["django"], True), _label(["pypi:gone"], True),
              _label(["pypi:lage"], True), _label(["mkdocs"], False), _label(["mysql"], True), _label(["kafka"], False),
              _label(["npm:lage"], True, "web"), _label(["mysql"], True, "docs"), _label(["mysql"], True, "elsewhere"),
              _label(["pypi:redis"], True)]
    found = classified(case, wanted)
    assert [(r["label"], r["module_state"], r["technology_state"], r["reason"], r["can_change"])
            for r in found["errors"]] == [
        (0, "sent", "sent", None, True), (1, "sent", "sent", None, False),  # one site: no challenge can stand
        (3, "sent", "over_budget", "context_not_enough", False), (4, "sent", "one_place", "context_not_enough", False),
        (5, "sent", "one_place", "context_not_enough", False),
        (6, "sent", "not_in_record", "question_not_generated", False),
        (8, "over_budget", "one_place", "module_missing", False),
        (9, "no_question", "not_in_record", "module_missing", False),
        (11, "sent", "unfit", "question_not_generated", False)]  # the question answers the closer label, redis
    assert [(r["label"], r["control"], r["received"], r["can_change"]) for r in found["controls"]] == [
        (2, "presence", True, True), (7, "absence", False, False)]
    assert [r["label"] for r in found["no_module"]] == [10]


def test_the_saved_table_is_the_frozen_inputs_own():
    rows = table()
    assert FILE.read_text(encoding="utf-8") == text(rows)
    assert counts(rows)["all"]["errors"] == 132
    assert possible_wins(rows) == []
    # `one_place` rests on this: an assignment with no question rests on a file name, never on an earlier scan's sign
    kinds = {gap["kind"] for name in CASES for gap in frozen(name)["given"]["gaps"]}
    assert "box_stack_review_stale" not in kinds


def test_before_spending_two_distinct_projects_must_be_able_to_beat_the_baseline(monkeypatch):
    monkeypatch.setitem(globals(), "CASES", ("p", "q"))
    monkeypatch.setitem(globals(), "labels", lambda: {"cases": [{"case": name, "labels": [_label(["redis"], True)]}
                                                               for name in CASES]})
    monkeypatch.setitem(globals(), "frozen", lambda name: {**score._case([]),
                                                           "gaps": [{"id": "redis"}] if name == "p" else []})
    rows = {"errors": [{"case": "p", "can_change": True}, {"case": "q", "can_change": False}]}
    assert possible_wins(rows) == []  # p can only tie A, q received no correctable error
    rows["errors"].append({"case": "q", "can_change": True})
    assert possible_wins(rows) == ["q"]


if __name__ == "__main__":
    raise SystemExit(main())
