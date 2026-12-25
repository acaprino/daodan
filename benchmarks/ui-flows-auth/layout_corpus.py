"""Which projects the second trial of `layout.md` reads, chosen by what the corpus says of them and nothing else.

    python -B benchmarks/ui-flows-auth/layout_corpus.py

A project qualifies when `examples/<case>/commands.json`, written by hand from the source, gives it a start of the project
itself on the surface `web`, for an interface with a name that is not its documentation, and the whole project has no
login and no start in a window or on a phone, and that start needs no required variable, no service and no cluster. Those with
the fewest modules in `graph.json` come first, then the alphabet.
"""
from __future__ import annotations

import json
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
MANY = 8
WINDOWS = {"webview", "desktop", "windows", "android", "ios"}
CLUSTER = {"tilt", "kubectl", "skaffold", "helm", "minikube", "kind"}


def _free(start: dict, required: set) -> bool:
    named = start.get("interface") or ""
    return (start.get("surface") == "web" and start["source"] == "project" and bool(named) and "doc" not in named.lower()
            and start["unit"] not in required and not (start.get("needs") or {}).get("services")
            and not CLUSTER & set(start["argv"]))


def qualifies(commands: dict) -> bool:
    starts = [one for one in commands["commands"] if one["kind"] == "starts"]
    required = {unit for one in commands["environment"] if one.get("required") and "starts" in (one.get("used_for") or ())
                for unit in one.get("units") or ()}
    return (not commands["logins"] and not any(one.get("surface") in WINDOWS for one in starts)
            and any(_free(one, required) for one in starts))


def ranked(already: set) -> list[tuple[int, str]]:
    found = []
    for file in EXAMPLES.glob("*/commands.json"):
        name = file.parent.name
        if name not in already and qualifies(json.loads(file.read_text(encoding="utf-8"))):
            found.append((len(json.loads(file.with_name("graph.json").read_text(encoding="utf-8"))["modules"]), name))
    return sorted(found)


if __name__ == "__main__":
    from modal_measure import CASES
    for place, (modules, name) in enumerate(ranked({name for name, case in CASES.items() if "layout" not in case}), 1):
        print(place if place <= MANY else "-", name, modules)
