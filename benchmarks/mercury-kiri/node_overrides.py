"""Replay the missing npm rows against inert copies of the input files. See README for the layout.

`node_overrides.py INPUTS [ORACLE]`. ORACLE is the output of `npm_oracle.mjs ARBORIST INPUTS/npm` with npm 11 or later: npm 10
gives a request its rule only while it loads the package, so a workspace, and a package that the lock lists before its
parent, miss theirs. Add the package.json of every workspace to INPUTS for it: npm finds the members on disk.
"""
import csv
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import tempfile

import yaml

from daodan.core import premap, service_registry, snapshot, stack_recognition, technologies
from daodan.core.premap import npm_lock, stack_packages


# Mercury .42 npmLocks on the 14 input pairs, before any unit attribution.
BASELINE = "44c4e9cd969f19a21116abd45a4ed621491829c76fa682987e0082ccbfa15231"


def chain(rule: dict) -> str:
    return ">".join(part["name"] + ("@" + part["range"] if "range" in part else "") for part in rule["selector"])


def named(entry: dict) -> str:
    return entry["name"].removeprefix("'")  # CSV protects scoped names from spreadsheet formula interpretation.


def answer(entry: dict, pins: list[dict], lock: str) -> tuple[str, list[str]]:
    """The outcome of a historical row in the resolved libraries of its unit, and the versions found there."""
    found = [pin for pin in pins if pin["name"] == named(entry) and pin["path"] == lock]
    versions = sorted({pin["version"] for pin in found})
    if any(pin["direct"] for pin in found):
        return "direct", versions
    if not found:
        return "unconfirmed" if entry["unit_kind"] == "npm-package" else "other-unit", versions
    return "matched" if entry["previous_version"] in versions else "different-version", versions


def review(inputs: Path, work: Path, oracle: Path | None = None) -> None:
    with Path(__file__).with_name("npm-overrides.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    project, manifest = work / "project", work / "map/manifest.sqlite"
    modules = {}
    files = set()
    for entry in rows:
        case, kind = entry["case"], entry["unit_kind"]
        key = case + "/" + entry["unit_id"]
        lock = Path(case, entry["lockfile"])
        site = lock.with_name("package.json")
        files.update([lock, site])
        # Only the previously recorded unit identities are supplied. Do not infer native builds from a file pair.
        modules[key] = {"id": key, "kind": kind, "name": key, "provenance": "build",
                        "paths": [site.parent.as_posix()], "files": [site.as_posix(), lock.as_posix()],
                        "manifests": [site.as_posix()] if kind == "npm-package" else []}
    for path in files:
        dest = project / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((inputs / "npm" / path).read_bytes())
    for case in ("react-email", "umami"):
        (project / case).mkdir()
        for name in ("package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml"):
            (project / case / name).write_bytes((inputs / "pnpm" / case / name).read_bytes())

    snapshot.read_project(project, manifest)
    stack = stack_recognition.ensure(manifest)
    facts = premap.write(manifest, sources=(npm_lock, stack_packages))
    assert "stack-analyser" in stack["ran"] and not stack["gaps"], stack["gaps"]
    assert not [g for g in facts["gaps"] if g["kind"] == "source_failed"]
    view = technologies.derive(manifest, service_registry.load(), facts, recognized=stack,
                               inputs=("replay", str(project), ".", {"modules": list(modules.values())}))
    pins = {m["id"]: m.get("resolved_libraries", ()) for m in view["modules"]}
    declarations = {item["root"]: item for item in facts["node_declarations"]}
    selections = sorted((r["path"], r["location"], r["name"], r["version"])
                        for d in declarations.values() for r in d.get("locked", ()))
    digest = hashlib.sha256(json.dumps(selections, separators=(",", ":")).encode()).hexdigest()
    assert digest == BASELINE, (len(selections), digest)
    locked = {(path, name, version) for path, _, name, version in selections}
    counts = Counter()
    for entry in rows:
        case = entry["case"]
        lock = case + "/" + entry["lockfile"]
        assert (lock, named(entry), entry["previous_version"]) in locked, entry
        outcome, versions = answer(entry, pins[case + "/" + entry["unit_id"]], lock)
        assert "|".join(versions) == entry["versions_in_unit"], (entry, versions)
        assert outcome == entry["outcome"], (entry, outcome)
        counts[outcome] += 1
    print("npm slots", len(selections), dict(counts))
    places = Counter()
    for line in oracle.read_text(encoding="utf-8").splitlines() if oracle else ():
        row = json.loads(line)
        rules = {chain(rule): rule.get("locations", []) for rule in declarations[row["project"]].get("overrides", ())}
        for key in rules.keys() | row["locations"].keys():
            # npm also narrows the package of a key such as `paint@1` that only holds other keys. It is no rule of its own.
            kind = "rule" if key in rules else "narrowed by the key"
            assert kind != "rule" or rules[key] == row["locations"].get(key, []), (row["project"], key)
            places[kind] += len(row["locations"].get(key, []))
    if oracle:
        print("places npm selects", dict(places))
    for case in ("react-email", "umami"):
        expected = yaml.safe_load((project / case / "pnpm-workspace.yaml").read_text(encoding="utf-8"))["overrides"]
        rules = declarations[case]["overrides"]
        actual = {chain(rule): rule["version"] for rule in rules}
        assert actual == expected and not any("locations" in r for r in rules)
        print(case, len(actual), "pnpm selectors")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        review(Path(sys.argv[1]), Path(folder), *map(Path, sys.argv[2:3]))
