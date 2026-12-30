"""What Stack Analyzer matches by a file's name, kept as data: `data/stack-analyzer-files.json`, written from the
rules and reader selectors the release prints (`--inventory`), never by hand. The snapshot records the files it
lists (`daodan.core.source_files.is_stack_file`): a rule that names a file the snapshot leaves out never fires, and
nothing says so.

Standard library only, as the rest of `daodan.formats`: the catalogue is given, as the rules or as the file the
release wrote.
"""
from __future__ import annotations

import json
import re
from typing import Iterable

from . import register

PATH = register.STACK_PATH
SCHEMA = register.STACK_SCHEMA
LISTS = ("files", "extensions", "folders")


def selectors(catalogue: object) -> list[dict]:
    """Use one format for file selectors. Reject a rules-only export before it can erase the readers."""
    if (not isinstance(catalogue, dict) or not isinstance(catalogue.get("rules"), list)
            or not catalogue["rules"] or not all(isinstance(rule, dict) and rule.get("tech") for rule in catalogue["rules"])):
        raise ValueError("use Stack Analyzer --inventory to include the reader inputs")
    readers = catalogue.get("readers")
    if (not isinstance(readers, dict) or not all(isinstance(readers.get(key), list) and readers[key]
                                                for key in ("files", "extensions", "patterns"))
            or not all(isinstance(s, str) and s for s in readers["files"] + readers["extensions"])
            or not all(isinstance(p, dict) and isinstance(p.get("pattern"), str) and p["pattern"]
                       and isinstance(p.get("flags", ""), str) for p in readers["patterns"])):
        raise ValueError("invalid or missing Stack Analyzer reader inputs")
    return [*catalogue["rules"], readers, *({"files": pattern} for pattern in readers["patterns"])]


def names(rules: Iterable[dict]) -> dict:
    """The data of `rules`, the catalogue of a release: the file names, the extensions, the file-name expressions and
    the folder names its rules give, each sorted. A rule whose files the catalogue cannot hold (`computed`) is a
    `ValueError`: the release has to print them before Daodan can record them."""
    files, extensions, folders, patterns = set(), set(), set(), set()
    for rule in rules:
        given = rule.get("files")
        if isinstance(given, list):
            for name in given:
                (folders if name.endswith("/") else files).add(name.rstrip("/"))
        elif isinstance(given, dict) and isinstance(given.get("pattern"), str):
            patterns.add((given["pattern"], given.get("flags", "")))
        elif given is not None:
            raise ValueError(f"{rule.get('tech')}: the catalogue does not hold the files of this rule")
        extensions.update(rule.get("extensions") or ())
    return {"schema": SCHEMA, "files": sorted(files), "extensions": sorted(extensions), "folders": sorted(folders),
            "patterns": [{"pattern": pattern, **({"flags": flags} if flags else {})}
                         for pattern, flags in sorted(patterns)]}


def text(value: dict) -> str:
    """The data as it is written: one name per line."""
    return json.dumps(value, indent=1, ensure_ascii=False) + "\n"


def check(value: object | None = None, rules: Iterable[dict] | None = None) -> list[str]:
    """What breaks the rules of the data, one line each; empty when they hold. With `rules`, the catalogue of the
    release, the data must be what `names` gives for it."""
    if value is None:
        value = json.loads(PATH.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema") != SCHEMA:
        return [f"{PATH.name}: schema is not {SCHEMA}"]
    problems = []
    for name in LISTS:
        listed = value.get(name)
        if not isinstance(listed, list) or not all(isinstance(item, str) and item for item in listed):
            problems.append(f"{PATH.name}: {name} is a list of names")
        elif listed != sorted(set(listed)):
            problems.append(f"{PATH.name}: {name} is sorted, each name once")
    patterns = value.get("patterns")
    if not isinstance(patterns, list) or not all(isinstance(entry, dict) and isinstance(entry.get("pattern"), str)
                                                 for entry in patterns):
        problems.append(f"{PATH.name}: patterns is a list of expressions")
    else:
        for entry in patterns:  # the release's expressions are JavaScript's; each is read with `re`
            try:
                register.stack_pattern(entry)
            except (re.error, ValueError) as error:
                problems.append(f"{PATH.name}: {entry['pattern']!r} does not compile with `re` ({error})")
    if rules is not None and not problems:
        wanted = names(rules)
        for name in (*LISTS, "patterns"):
            if value.get(name) != wanted[name]:
                key = json.dumps if name == "patterns" else str
                differing = sorted({key(item) for item in value[name]} ^ {key(item) for item in wanted[name]})
                problems.append(f"{PATH.name}: {name} differ from the release's catalogue on {', '.join(differing)}; "
                                "run `daodan formats scanner`")
    return problems
