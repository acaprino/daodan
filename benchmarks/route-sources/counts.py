"""The counts of `measure.py`, pure: from the rows of a route source and Noir's, as Daodan's binder left them, to what the README's decision
rule reads. A route is (method, `flows.path_schema` of its path or the path, function); the function is the declaration the row's symbol is
(`function`, set by `measure.identify`), else the symbol. `test_counts.py` proves it on rows written by hand.
"""
from __future__ import annotations

import random
from collections import Counter

SAMPLE = 20
SEED = 24


def _key(row: dict, schema) -> tuple:
    path = row.get("path")
    return (row.get("method") or None, (schema(path) or path) if path is not None else None)


def bound(rows: list[dict], schema) -> set[tuple]:
    """The routes a binding ties to one function of the project: (method, schema or path, function), once each."""
    return {(*_key(row, schema), row.get("function") or row["symbol"]) for row in rows if not row.get("gap") and row.get("symbol")}


def cause(gap: str) -> str:
    """A gap's cause without the route and the sites it names (`express route GET /x: cause at a.js:3`)."""
    said = gap.partition(": ")[2] or gap
    return said.partition(" at ")[0]


def compare(source: list[dict], noir: list[dict], schema) -> dict:
    """`source`: the route source's rows as the binder left them; `noir`: Noir's `http` rows as the step binds them. `only_source` are the
    routes the source binds to a function Noir does not bind with that method; `same_function_other_path`, those where both bind the same
    function with that method under different paths (the one sample says whose path the application serves)."""
    ours, theirs = bound(source, schema), bound(noir, schema)

    def known(route: tuple, others: set[tuple], same_path: bool) -> bool:
        """Whether `others` binds the function of `route` with its method (a row with no method, as Django writes a function view,
        answers any method, and is answered by any), under its path when `same_path`."""
        method, path, symbol = route
        return any(s == symbol and (not same_path or p == path) and (method is None or m is None or m == method)
                   for m, p, s in others)
    same = [r for r in ours if known(r, theirs, True)]
    other_path = sorted((list(r) for r in ours if not known(r, theirs, True) and known(r, theirs, False)), key=str)
    return {"source_rows": len(source), "source_bound": len(ours), "noir_rows": len(noir), "noir_bound": len(theirs),
            "same_route_and_function": len(same), "same_function_other_path": len(other_path),
            "source_gaps": dict(Counter(cause(row["gap"]) for row in source if row.get("gap")).most_common()),
            "noir_gaps": sum(1 for row in noir if row.get("gap")),
            "only_source": sorted((list(r) for r in ours if not known(r, theirs, False)), key=str),
            "only_noir": sorted((list(r) for r in theirs if not known(r, ours, False)), key=str),
            "other_path": other_path}


def sample(compared: dict[str, dict], field: str, count: int = SAMPLE, seed: int = SEED) -> list[dict]:
    """`count` items of `field` (`only_source` or `other_path`) over every application, in a fixed order, then shuffled by `seed`."""
    every = [{"application": name, "method": m, "path": p, "function": s} for name in sorted(compared)
             for m, p, s in compared[name][field]]
    random.Random(seed).shuffle(every)
    return every[:count]


def verdict(results: dict[str, dict], framework: str, real: tuple, condition: str) -> dict:
    """The numbers of the README's rule for one framework in one condition, over its real applications (`real`) in `results` (name ->
    answer of `measure.run`, a condition per key). The hand-read samples are not here: a person reads them (`measure.py --sample`) and
    writes the answer in the README."""
    mine = {name: answer.get(condition) or {} for name, answer in results.items() if answer.get("framework") == framework and name in real}
    compared = [found["compare"] for found in mine.values() if found.get("compare")]
    noir = sum(c["noir_bound"] for c in compared)
    only = sum(len(c["only_source"]) for c in compared)
    return {"framework": framework, "condition": condition, "applications": len(mine),
            "loaded": sum(1 for found in mine.values() if found.get("loaded")), "noir_bound": noir, "only_source": only,
            "share": round(only / noir, 4) if noir else None, "other_path": sum(c["same_function_other_path"] for c in compared)}
