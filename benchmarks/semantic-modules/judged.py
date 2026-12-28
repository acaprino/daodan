"""Two lists of the modules of one project side by side, for a judge who does not know who wrote which, and the count of the verdicts.

A judge gives one verdict for every module and part of both lists: `same` (the other list has it), `parts` (several of the other list make
it up), `inside` (it is a part of a bigger one there), `none`. So the lists are compared by what the modules do, not by their names.
"""
from __future__ import annotations

import hashlib
import re
from collections import Counter

VERDICTS = ("same", "parts", "inside", "none")
ENTRY = re.compile(r"^\s*([AB]\d+(?:\.\d+)?) (.*?):", re.MULTILINE)  # a line this module writes itself


def _side(letter: str, modules: list[dict]) -> str:
    out = []
    for at, module in enumerate(modules, 1):
        out.append(f"{letter}{at} {module['name']}: {module['does']}")
        out += [f"    {letter}{at}.{n} {part['name']}: {part['does']}" for n, part in enumerate(module["parts"], 1)]
    return "\n".join(out)


def pair(case: str, label: str, made: list[dict], true: list[dict]) -> tuple[str, str]:
    """The page for the judge and the letter of the written list. The letter comes from a digest, so it says nothing."""
    written = "AB"[int(hashlib.sha256(f"{case}/{label}".encode()).hexdigest(), 16) % 2]
    sides = {written: true, "BA"["AB".index(written)]: made}
    return f"# Two lists of the modules of {case}\n\n## List A\n{_side('A', sides['A'])}\n\n## List B\n{_side('B', sides['B'])}\n", written


def as_tree(listed: dict) -> list[dict]:
    """A written list as `pair` takes it."""
    return [{"name": top["name"], "does": top["does"], "parts": [one for one in listed["modules"] if one["inside"] == top["name"]]}
            for top in listed["modules"] if not top["inside"]]


def wrong(page: str, verdicts: list[dict]) -> list[str]:
    """What a verdict file lacks or says badly."""
    known = [entry for entry, _ in ENTRY.findall(page)]
    given = Counter(one["id"] for one in verdicts)
    out = [f"{entry}: {given[entry]} verdicts" for entry in known if given[entry] != 1] + [f"{entry}: unknown" for entry in given if entry not in known]
    for one in verdicts:
        if one["verdict"] not in VERDICTS or any(other not in known or other[0] == one["id"][0] for other in one["with"]):
            out.append(f"{one['id']}: the verdict or the entries it rests on")
        elif (one["verdict"] == "none") == bool(one["with"]) or one["verdict"] == "parts" and len(one["with"]) < 2:
            out.append(f"{one['id']}: {one['verdict']} on {len(one['with'])} entries")
    return out


def by_meaning(verdicts: list[dict], written: str) -> dict[str, int]:
    """How many written modules are there, as a box or as a part, and how many of the shown boxes are right: a written module or a part of one."""
    top = [one for one in verdicts if one["id"][0] == written and "." not in one["id"]]
    box = [one for one in verdicts if one["id"][0] != written and "." not in one["id"]]
    part = [one for one in verdicts if one["id"][0] != written and "." in one["id"]]
    count = lambda rows, *said: sum(one["verdict"] in said for one in rows)  # noqa: E731
    return {"written": len(top), "there": count(top, "same"), "as_box": sum(one["verdict"] == "same" and any("." not in other for other in one["with"]) for one in top),
            "split": count(top, "parts"), "in_wider": count(top, "inside"), "gone": count(top, "none"),
            "boxes": len(box), "right": count(box, "same", "inside"), "wide": count(box, "parts"), "wrong": count(box, "none"),
            "parts": len(part), "parts_right": count(part, "same", "inside"), "parts_wrong": count(part, "none", "parts")}


def tied(verdicts: list[dict], written: str) -> set[tuple[int, int]]:
    """(box, written module) by position, where a verdict on either of them, or on a part, rests on the other."""
    at = lambda entry: int(entry[1:].partition(".")[0]) - 1  # noqa: E731
    return {(at(other), at(one["id"])) if one["id"][0] == written else (at(one["id"]), at(other)) for one in verdicts for other in one["with"]}
