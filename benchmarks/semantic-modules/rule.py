"""The decision rule of README.md, point by point, on the counts of the verdicts. No model and no judgement here."""
from __future__ import annotations

from collections import Counter

from judged import f1

REPEATS = (1, 2, 3)
REQUESTS = ("one", "one-declares", "every", "every-uses", "every-groups", "every-declares")  # the ways that run; the picture draws the list of `every`
MORE, PROJECTS = 5, 5  # a dearer way takes the place of a cheaper one with this many points of F1 more, and higher in this many projects
SHOWN, RIGHT = 2 / 3, 0.85  # what the map asks of a list it draws as it is


def means(counts: dict[tuple[str, str, int], dict], way: str, cases: list[str]) -> dict:
    """The way over its repetitions: F1 on all the projects together and by project, how many written modules it shows, how many boxes are right."""
    got = {(case, repeat): Counter(counts[case, way, repeat]) for case in cases for repeat in REPEATS}
    whole = [sum((got[case, repeat] for case in cases), Counter()) for repeat in REPEATS]
    mean = lambda values: sum(values) / len(REPEATS)  # noqa: E731
    return {"f1": 100 * mean(map(f1, whole)), "by": {case: 100 * mean(f1(got[case, repeat]) for repeat in REPEATS) for case in cases},
            "shown": mean((one["there"] + one["split"]) / one["written"] for one in whole), "right": mean(one["right"] / max(1, one["boxes"]) for one in whole)}


def higher(dearer: dict, cheaper: dict) -> int:
    """In how many projects the mean F1 of the first is higher."""
    return sum(dearer["by"][case] > cheaper["by"][case] for case in dearer["by"])


def passes(dearer: dict, cheaper: dict) -> bool:
    return dearer["f1"] - cheaper["f1"] >= MORE and higher(dearer, cheaper) >= PROJECTS


def request(mean: dict[str, dict], order: list[str]) -> str:
    """Point 1: the cheapest way stands first, and each dearer one, in order, takes the place of the one that stands when it passes."""
    stands, *dearer = order
    for way in dearer:
        if passes(mean[way], mean[stands]):
            stands = way
    return stands


def decided(counts: dict[tuple[str, str, int], dict], spent: dict[str, int], cases: list[str]) -> dict:
    """The four points of the rule. `without`: the request the same rule would take with each project in turn left out."""
    mean, order = {way: means(counts, way, cases) for way in (*REQUESTS, "every+picture")}, sorted(REQUESTS, key=spent.__getitem__)
    stands = request(mean, order)
    return {"order": order, "mean": mean, "request": stands,
            "without": {out: request({way: means(counts, way, [case for case in cases if case != out]) for way in REQUESTS}, order) for out in cases},
            "show": {way: passes(mean[way], mean[way.partition("-")[0]]) for way in REQUESTS if "-" in way},
            "picture": stands.startswith("every") and mean["every"]["f1"] - mean["every+picture"]["f1"] <= MORE,
            "drawn": mean[stands]["shown"] >= SHOWN and mean[stands]["right"] >= RIGHT}
