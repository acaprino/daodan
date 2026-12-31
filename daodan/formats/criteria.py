"""Write `data/file-criteria.json`, the one register of the files step 1 collects, from what its consumers declare.

Two sources, each refreshed without the other:

- a module of Daodan that chooses project files declares them in its own `PROJECT_FILES`, a dict from a technology of
  `service-registry.json` (or `None`, for no single one) to its criteria. `daodan.core.file_criteria` gathers them.
- Stack Analyzer prints what its rules match and its readers open (`cli.mjs --inventory FILE`).

    daodan formats criteria                     # what the modules declare now; the scanner's part stays
    daodan formats criteria --catalogue FILE    # the scanner's part too, from the file a release wrote
    daodan formats criteria --check             # compare and write nothing

A criterion nobody asks for any more leaves the register. One that several consumers share stays until the last one.

Standard library only, as the rest of `daodan.formats`: what the modules declare is given by the caller.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
import json
import re

from . import register

# The project files of each consumer: technology (None for no single one) to criteria.
Needs = Mapping[str | None, Iterable[str]]


def scanner_needs(inventory: object) -> tuple[str, dict[str | None, set[str]]]:
    """The version of a release and what its rules and readers ask for. The rules alone are refused: written without the
    readers, the register would lose their files."""
    if not isinstance(inventory, dict) or not all(inventory.get(key) for key in ("version", "rules", "readers")):
        raise ValueError("not the file Stack Analyzer writes with --inventory: version, rules and readers are needed")
    needs: dict[str | None, set[str]] = {}
    for rule in inventory["rules"]:
        files = rule.get("files") or []
        if isinstance(files, dict) and "pattern" not in files:
            raise ValueError(f"{rule.get('tech')}: the inventory does not hold the files of this rule")
        needs.setdefault(rule["tech"], set()).update(
            _written(files) if isinstance(files, list) else _written([files]),
            (f"*{extension}" for extension in rule.get("extensions") or ()))
    for reader in inventory["readers"]:
        needs.setdefault(reader.get("tech"), set()).update(_written(reader["reads"]))
    return inventory["version"], needs


def _written(selectors: list) -> list[str]:
    return [s if isinstance(s, str) else f"/{s['pattern']}/{s.get('flags', '')}" for s in selectors]


def build(current: dict, modules: Mapping[str, Needs] | None = None, inventory: object | None = None) -> dict:
    """The register once `modules` (every module that declares files, by its path) and the scanner's `inventory` replace
    what `current` holds of them. A source that is not given keeps what it has."""
    version, given = current.get("scanner"), dict(modules or {})
    if inventory is not None:
        version, given[register.SCANNER] = scanner_needs(inventory)
    criteria: dict[str, dict[str, set[str]]] = {}
    for criterion, consumers in current["criteria"].items():
        for consumer, technologies in consumers.items():
            if (inventory if consumer == register.SCANNER else modules) is None:
                criteria.setdefault(criterion, {})[consumer] = set(technologies)
    for consumer, needs in given.items():
        for technology, wanted in needs.items():
            for criterion in [wanted] if isinstance(wanted, str) else wanted:
                criteria.setdefault(criterion, {}).setdefault(consumer, set()).update([technology] if technology else [])
    for criterion in [c for c in criteria if not register.is_expression(c) and c != c.lower() and c.lower() in criteria]:
        for consumer, technologies in criteria.pop(criterion).items():  # `makefile` holds for `Makefile` too
            criteria[criterion.lower()].setdefault(consumer, set()).update(technologies)
    return {"schema": register.CRITERIA_SCHEMA, "scanner": version,
            "criteria": {criterion: {consumer: sorted(technologies) for consumer, technologies in sorted(consumers.items())}
                         for criterion, consumers in sorted(criteria.items())}}


def text(value: dict) -> str:
    """The register as it is written: one criterion per line."""
    rows = ",\n".join(f"  {json.dumps(criterion, ensure_ascii=False)}: {json.dumps(consumers, ensure_ascii=False)}"
                      for criterion, consumers in value["criteria"].items())
    return (f'{{\n "schema": {json.dumps(value["schema"])},\n "scanner": {json.dumps(value["scanner"])},\n'
            f' "criteria": {{\n{rows}\n }}\n}}\n')


def check(value: dict, modules: Mapping[str, Needs] | None = None, inventory: object | None = None,
          technologies: Iterable[str] | None = None) -> list[str]:
    """What is wrong with the register `value`, one line each. With `modules` or `inventory` it must be what they ask for;
    with `technologies` it names no other."""
    if value.get("schema") != register.CRITERIA_SCHEMA:
        return [f"{register.CRITERIA_PATH.name}: schema is not {register.CRITERIA_SCHEMA}"]
    problems = []
    held, wanted = value["criteria"], build(value, modules, inventory)
    for criterion in sorted(held.keys() | wanted["criteria"].keys()):
        before, after = held.get(criterion) or {}, wanted["criteria"].get(criterion) or {}
        for consumer in sorted(before.keys() | after.keys()):
            if before.get(consumer) != after.get(consumer):
                said = ("is not in the register for it" if consumer not in before else
                        "is in the register, and it no longer asks for it" if consumer not in after else
                        "is there for other technologies")
                problems.append(f"{consumer}: {criterion} {said}; run `daodan formats criteria`")
    if value.get("scanner") != wanted["scanner"]:
        problems.append(f"{register.SCANNER}: the register holds {value.get('scanner')}, not {wanted['scanner']}")
    known = None if technologies is None else set(technologies)
    for criterion, consumers in held.items():
        if not consumers:
            problems.append(f"{criterion}: no consumer")
        for consumer, named in consumers.items():
            if known is not None and set(named) - known:
                problems.append(f"{consumer}: {', '.join(sorted(set(named) - known))} is not in the service registry")
        if register.is_expression(criterion):
            try:
                register.Criteria([criterion])
            except (re.error, ValueError) as error:
                problems.append(f"{criterion}: does not compile with `re` ({error})")
            if any(f"\\{group}" in criterion for group in range(1, 10)):  # all are compiled as one, groups counted together
                problems.append(f"{criterion}: a back-reference would point into another expression")
        elif not criterion.strip("*/") or "\\" in criterion:
            problems.append(f"{criterion!r}: not a criterion")
    if lost := sorted({".git", ".daodan"} & register.dot_folders(held)):
        problems.append(f"{', '.join(lost)}: never collected, whoever asks")
    return problems
