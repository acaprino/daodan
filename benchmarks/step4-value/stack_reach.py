"""Upper bound on omission questions from the frozen step 4 inputs, without assigning a technology."""
from collections import Counter
import json

from value import CASES, corpus, paired, read
from daodan.core import service_registry
from real_references import TECH_ALIASES


def candidates(held: dict) -> dict:
    """Generate questions for every detected unit before pairing it with the reference."""
    project, mentions = set(held["technologies"]), set(held["mentioned"])
    result = {}
    for row in held["modules"]:
        unit = row["unit"]
        assigned = set(row["technologies"])
        elsewhere, mentioned = project - assigned, mentions - assigned
        sent = {name for name, issue in held["stack"]["sent"].get(unit, ()) if issue == "omission"}
        result[unit] = {"sent": sent, "elsewhere": elsewhere, "mentioned": mentioned, "union": elsewhere | mentioned}
    return result


def score(questions: dict, pairs: list, known: set[str]) -> dict:
    totals = Counter(paired_modules=len(pairs), facts=0, missing=0)
    arms = {name: Counter() for name in ("sent", "elsewhere", "mentioned", "union")}
    for truth, row in pairs:
        wanted = {TECH_ALIASES.get(name, name) for name in truth["technologies"]} & known
        missing = wanted - set(row["technologies"])
        totals.update(facts=len(wanted), missing=len(missing))
        for arm, names in questions[row["unit"]].items():
            arms[arm].update(questions=len(names), hits=len(missing & names), absent=len(missing - names),
                             outside_reference=len(names - wanted), without_id=len(names - known))
    totals["projects_missing"] = int(bool(totals["missing"]))
    for arm in arms.values():
        arm["projects_hit"] = int(bool(arm["hits"]))
    return {"totals": totals, **arms}


def reach() -> dict:
    known = {entry["id"] for entry in service_registry.load()["entries"]}
    cases = corpus()
    sums = {}
    for case in cases:
        held = read(CASES / f"{case}.json")
        questions = candidates(held)
        for key, counts in score(questions, paired(case, held["modules"]), known).items():
            sums.setdefault(key, Counter()).update(counts)
    totals = sums.pop("totals")
    return {"cases": len(cases), **totals, **sums}


def test_reach_is_a_ceiling_and_never_assigns_a_neighbours_technology():
    row = {"unit": "shop", "technologies": ["python"]}
    held = {"modules": [row, {"unit": "worker", "technologies": ["redis"]}],
            "technologies": ["python", "redis", "junit"], "mentioned": ["junit", "stripe"],
            "stack": {"sent": {"shop": [["pypi:unknown", "omission"], ["python", "scope"]]}}}
    questions = candidates(held)
    truth = {"technologies": ["python", "junit5", "stripe", "mysql", "unregistered"]}
    result = score(questions, [(truth, row)], {"python", "redis", "junit", "stripe", "mysql"})
    assert result["totals"] == {"paired_modules": 1, "facts": 4, "missing": 3, "projects_missing": 1}
    assert result["sent"] == {"questions": 1, "hits": 0, "absent": 3, "outside_reference": 1,
                              "without_id": 1, "projects_hit": 0}
    assert result["elsewhere"]["hits"] == 1
    assert result["mentioned"]["hits"] == 2
    assert result["union"] == {"questions": 3, "hits": 2, "absent": 1, "outside_reference": 1,
                               "without_id": 0, "projects_hit": 1}
    assert row["technologies"] == ["python"]
    assert not questions["worker"]["sent"]


if __name__ == "__main__":
    print("STACK-REACH", json.dumps(reach(), sort_keys=True))
