"""What the App answers of a flow against a sheet of facts read in the source by someone who had not seen the reference.

A sheet is `tests/references/flow_facts/<case>.json`: the `flow`, the `commit` and its `facts`. A fact has the line of the
source that does it (`at`, with `has`), whether a reader cannot do without it (`critical`), the conditions it is `under`
(each the line that decides it, and whether it `holds`) and the facts right before it (`after`). The two texts are written apart, in different words, so they meet only
on the lines of the source: the App's steps must lead from one fact to another exactly as the sheet says, and under the
same conditions. A fact can also be the line of a passage between two steps. The order the steps are listed in plays no part.

The same act can be cited where it is called or where it is done. `same` on a fact lists the other lines of its call
chain. `left_out` says why the map has no step for a fact: finer than its nodes, outside the flow, said in the words of
another step or told by another flow. `beyond` names the lines of true steps the sheet left out. `conditions` says what a
condition the map cites means in the sheet's terms, where they differ: `when` and `else` are the conditions of the sheet
each way out implies. `unsaid` gives the reason the map does not state a condition. Each is verified in the source.

A flow whose every step follows another has no start and cannot be judged: it is refused. An `else` lost where both ways
meet again passes: it changes the conditions of no fact.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from daodan.core import graph_algorithms

SHEETS = Path(__file__).resolve().parent / "flow_facts"


def sheet_of(case: str) -> dict | None:
    path = SHEETS / f"{case}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


class _Walk:
    """The App's steps as a graph: what they lead to and under which conditions."""

    def __init__(self, steps: list[dict], conditions: dict[str, dict]):
        self.next = {step["n"]: step.get("next", []) for step in steps}
        self.starts = set(self.next) - {follower["to"] for followers in self.next.values() for follower in followers}
        self.at: dict[str, set[int]] = defaultdict(set)
        for step in steps:
            self.at[step["relation"]["site"]].add(step["n"])
        # Each condition of the map, as its line and whether it holds, with what it means in the sheet.
        self.means: dict[tuple[str, bool], set[tuple[str, bool]]] = {}
        for followers in self.next.values():
            for follower in followers:
                if guard := _guard(follower):
                    line, holds = guard
                    told = conditions.get(line, {}).get("when" if holds else "else")
                    self.means[guard] = {(item["at"], item["holds"]) for item in told} if told else {guard}
        self.known = {(line, side) for line, _ in set().union(*self.means.values()) for side in (True, False)}

    def reached(self, starts: set[int], without: frozenset = frozenset()) -> set[int]:
        return graph_algorithms.reachable(starts, lambda n: [
            follower["to"] for follower in self.next[n] if _guard(follower) not in without])

    def needs(self, steps: frozenset[int], guards: set[tuple[str, bool]]) -> bool:
        """Whether every way to these steps goes through one of these conditions."""
        return not self.reached(self.starts, frozenset(guards)) & steps

    def after(self, steps: frozenset[int], placed: set[int]) -> set[int]:
        """The steps right after these, seen through the ones that hold no fact."""
        follow = lambda n: [follower["to"] for follower in self.next[n]]
        return graph_algorithms.reachable({to for n in steps for to in follow(n)}, lambda n: () if n in placed else follow(n))


def _guard(follower: dict) -> tuple[str, bool] | None:
    """The condition a passage needs, as its line and whether it holds; None for a passage always taken."""
    return (follower["site"], not follower.get("else")) if follower.get("else") or follower.get("when") else None


def problems(answer: dict, sheet: dict) -> list[str]:
    """Each critical fact the App's `answer` (`app_view.flow`) lacks, and each thing it says that the sheet does not."""
    steps, facts = answer["steps"], sheet["facts"]
    if not any("next" in step for step in steps):
        return ["the flow declares no succession"]
    walk = _Walk(steps, sheet.get("conditions", {}))
    if not walk.starts:
        return ["every step follows another: the flow has no start"]
    found = [f"step {step['n']}: nobody verified what follows it" for step in steps if "next" not in step]
    found += [f"step {step['n']}: the condition to step {follower['to']} is not known"
              for step in steps for follower in step.get("next", ()) if "when" in follower and follower["when"] is None]
    passages = {follower["site"] for followers in walk.next.values() for follower in followers}

    here = {fact["id"]: frozenset(n for line in (fact["at"], *fact.get("same", ())) for n in walk.at.get(line, ())) for fact in facts}
    for fact in facts:
        if not here[fact["id"]] and fact["critical"] and not fact.get("left_out") and fact["at"] not in passages:
            found.append(f"missing {fact['id']} ({fact['at']}): {fact['what']}")
    told = {n for line in sheet.get("beyond", {}) for n in walk.at.get(line, ())}.union(*here.values())
    found += [f"step {step['n']} ({step['relation']['site']}): the sheet has no such fact" for step in steps if step["n"] not in told]

    # One place of the map can hold several facts: a click and a page load that end in the same write.
    follows, places = defaultdict(set), defaultdict(list)
    for fact in facts:
        for before in fact["after"]:
            follows[before].add(fact["id"])
        if here[fact["id"]]:
            places[here[fact["id"]]].append(fact)
    placed = set().union(*places)
    for place, held in places.items():
        name = ", ".join(fact["id"] for fact in held)
        under = set.intersection(*({(guard["at"], guard["holds"]) for guard in fact["under"]} for fact in held))
        found += [f"{name}: the App puts it under {guard}, the source does not"
                  for guard, means in walk.means.items() if not means & under and walk.needs(place, {guard})]
        found += [f"{name}: the source puts it under {one}, the App does not" for one in sorted(under & walk.known)
                  if not walk.needs(place, {guard for guard, means in walk.means.items() if one in means})]
        for fact in held:
            last = next(((guard["at"], guard["holds"]) for guard in reversed(fact["under"]) if guard["at"] not in sheet.get("unsaid", {})), None)
            if fact["critical"] and last and last not in walk.known:
                found.append(f"{fact['id']}: the App does not know the condition {last}")
        led = walk.after(place, placed)
        later = graph_algorithms.reachable({one for fact in held for one in follows[fact["id"]]},
                                           lambda one: () if here[one] else follows[one])
        for other, reached in places.items():
            if place & other and place != other:
                continue
            expected, given = bool(later & {fact["id"] for fact in reached}), bool(led & other)
            if expected != given and (given or place != other):
                ends = f"{name} -> {', '.join(fact['id'] for fact in reached)}"
                found.append(f"{ends}: the App leads straight there, the source does not" if given else f"{ends}: the source leads straight there, the App does not")
    return found
