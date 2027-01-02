"""Compare the npm overrides that Mercury relates to each unit with npm's own reading. README says how to run it.

The units are those of the recorded Kiri analysis of each project, of every kind, so nothing here decides who owns a
lockfile. What npm says comes from npm's published class (`mercury/benchmarks/npm-pairs.mjs`). Nothing of a project runs.
"""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile

import yaml

from daodan.core import mercury, modules, premap, service_registry, snapshot, stack_recognition, technologies
from daodan.core.premap import npm_lock, stack_packages

HERE = Path(__file__).resolve().parent
CASES = HERE.parent / "step4-baseline/cases"
TABLE = HERE / "npm-overrides.csv"
# The npm selections that Mercury .42 and the revision with Renovate read from the 14 lockfiles of the table.
BASELINE = "44c4e9cd969f19a21116abd45a4ed621491829c76fa682987e0082ccbfa15231"
INPUTS = {"package.json", ".npmrc", *npm_lock.SOURCES, *mercury.LOCKS}
# A build relation that Daodan records nowhere, found by reading the source of the project.
MISSING = {("spring-boot-admin", "maven-module"): "pom.xml runs npm here through frontend-maven-plugin"}


def chain(rule):
    return ">".join(s["name"] + ("@" + s["range"] if "range" in s else "") for s in rule["selector"])


def copy(source: Path, project: Path, units: list) -> None:
    """Only what the npm readers take, and the file that made each recorded unit."""
    wanted = {unit["manifest"] for unit in units if unit.get("manifest")}
    for folder, folders, files in os.walk(source):
        folders[:] = [name for name in folders if name not in (".git", "node_modules")]
        for name in files:
            path = Path(folder, name)
            rel = path.relative_to(source)
            if (name in INPUTS or rel.as_posix() in wanted) and not path.is_symlink():
                (project / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, project / rel)


def derive(source: Path, work: str, whole: bool = False) -> tuple:
    """The facts of steps 3 and 4 that need no container, on the units that the recorded Kiri analysis found.

    `whole` reads every file of the project, and otherwise only what the npm readers take."""
    units = json.loads((CASES / f"{source.name}.json").read_text(encoding="utf-8"))["runnable_baseline"]
    project, manifest = Path(work, source.name), Path(work, "map/manifest.sqlite")
    if whole:
        shutil.copytree(source, project, symlinks=True, ignore=shutil.ignore_patterns(".git", "node_modules", ".done"))
    else:
        project.mkdir()
        copy(source, project, units)
    snapshot.read_project(project, manifest)
    stack = stack_recognition.ensure(manifest)
    facts = premap.write(manifest, sources=(npm_lock, stack_packages))
    assert "stack-analyser" in stack["ran"], (source.name, stack["gaps"])
    broken = [g for g in facts["gaps"] if g["kind"] in ("source_failed", "evidence_malformed")]
    assert not broken, (source.name, broken)
    files = [p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file()]
    graph = {"modules": [{"id": u["id"], "kind": u["kind"], "name": u["unit"], "provenance": u["provenance"],
                          "paths": [u["root"]], "excluded": [], "evidence": [], "manifests": [u["manifest"]] if u.get("manifest") else []}
                         for u in units]}
    owners = {rel: modules.owners_of(graph, rel) for rel in files}
    for module in graph["modules"]:
        module["files"] = [rel for rel in files if module["id"] in owners[rel]]
    view = technologies.derive(manifest, service_registry.load(), facts, recognized=stack,
                               inputs=("replay", str(project), ".", graph))
    return units, project, stack, facts, owners, view


def study(source: Path) -> dict:
    """What one project shows: the npm selections, both readings of the rules, and the releases linked to each unit."""
    with tempfile.TemporaryDirectory() as work:
        units, project, stack, facts, owners, view = derive(source, work)
        declarations = facts.get("node_declarations", [])
        # For npm's own class, each folder where npm is the package manager in use, and not one that Bun's lockfile governs.
        locks = {d["root"]: row["path"] for d in declarations if d.get("manager", "npm") == "npm" for row in d.get("locked", ())}
        answer = subprocess.run(["node", HERE.parents[1] / "mercury/benchmarks/npm-pairs.mjs", *locks], cwd=project,
                                check=True, capture_output=True, text=True).stdout if locks else "{}"
        npm = {locks[root]: found for root, found in json.loads(answer).items()}
        pnpm = {(project / d["root"] / "pnpm-workspace.yaml"): d.get("overrides", ()) for d in declarations
                if d.get("manager") == "pnpm"}
        return {"units": [{**u, "manifests": [u["manifest"]] if u.get("manifest") else []} for u in units],
                "owners": {rel: found for rel, found in owners.items() if rel.endswith("package.json")},
                "selections": sorted({(r["path"], r["location"], r["name"], r["version"])
                                      for d in declarations for r in d.get("locked", ())}),
                "npm": npm, "gaps": [g for g in stack["gaps"] if g["kind"].startswith("override_")],
                "mercury": sorted({(rule["lock"], chain(rule), place) for d in declarations for rule in d.get("overrides", ())
                                   if rule.get("lock") in locks.values() for place in rule["locations"]}),
                "pnpm": [(path.parent.relative_to(project).as_posix(), sorted((chain(r), r["version"]) for r in rules), sorted(written.items())) for path, rules in
                         pnpm.items() if path.is_file() and rules
                         and (written := (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("overrides"))],
                "pins": {m["id"]: [r for r in m.get("resolved_libraries", ()) if r["ecosystem"] == "npm"]
                         for m in view["modules"]}}


def from_kiri(found: dict, run: dict) -> dict:
    """The same study with what a run in Kiri recorded (`kiri_evidence.npm`) in the place of the replayed analysis. What
    npm's class says stays."""
    return {**found, **{key: run[key] for key in ("units", "owners", "pins", "gaps", "installed", "trees")},
            "selections": [tuple(row) for row in run["selections"]],
            "mercury": [tuple(row) for row in run["mercury"] if row[0] in found["npm"]]}


def installed(found: dict) -> dict:
    """The releases that npm put in the container at the places of the rules, against the lockfile."""
    locked = {(path, place): (name, version) for path, place, name, version in found["selections"]}
    here = {at: (name, version) for at, name, version in found["installed"]}
    counts = Counter()
    for lock, place in sorted({(lock, place) for lock, _, place in found["mercury"]}):
        folder = PurePosixPath(lock).parent
        at = (folder / place).as_posix()
        # A workspace lists what it reaches, so the packages of one lockfile are in the trees of its folder and below.
        tree = any(t["count"] and PurePosixPath(root).is_relative_to(folder) for root, t in found["trees"].items())
        counts["no installation" if not tree else "absent" if at not in here else
               "same" if here[at] == locked[lock, place] else "different"] += 1
    return dict(counts)


def check(case: str, found: dict, wrong: list) -> dict:
    """Mercury's pairs are npm's, and each unit has those of the project it is built from. Returns them by unit and name."""
    expected = {(lock, ">".join(p["rule"]), p["location"]) for lock, said in found["npm"].items()
                for p in said["pairs"] if not p.get("elsewhere") and not p.get("kept")}
    wrong += [(case, "only Mercury", *row) for row in sorted(set(found["mercury"]) - expected)]
    wrong += [(case, "only npm", *row) for row in sorted(expected - set(found["mercury"]))]
    built = defaultdict(set)
    for unit in found["units"]:
        for manifest in unit["manifests"]:
            built[manifest].add(unit["id"])
    governed = defaultdict(lambda: defaultdict(list))
    for lock, said in found["npm"].items():
        site = PurePosixPath(lock).with_name("package.json").as_posix()
        for pair in said["pairs"]:
            if (lock, ">".join(pair["rule"]), pair["location"]) in expected:
                for unit in built[site] or found["owners"][site]:
                    governed[unit][lock, pair["name"]].append(pair)
    for unit in found["units"]:
        mine = {(r["path"], r["location"], r["name"], r["version"]) for r in found["pins"].get(unit["id"], ())}
        asked = {(lock, p["location"], p["name"], p["version"]) for (lock, _), pairs in governed[unit["id"]].items()
                 for p in pairs}
        by_rule = {(r["path"], r["location"], r["name"], r["version"]) for r in found["pins"].get(unit["id"], ())
                   if r.get("role") == "override" and r["path"] in found["npm"]}
        wrong += [(case, "not in " + unit["id"], *row) for row in sorted(asked - mine)]
        wrong += [(case, "only in " + unit["id"], *row) for row in sorted(by_rule - asked)]
    return governed


def classify(row: dict, found: dict, governed: dict) -> dict:
    """One row of the table: an association that the revision with Renovate had and the first Mercury had not."""
    name = row["name"].removeprefix("'")  # CSV protects scoped names from spreadsheet formula interpretation.
    unit = next(u for u in found["units"] if u["id"] == row["unit_id"] and u["kind"] == row["unit_kind"])
    site = PurePosixPath(row["lockfile"]).with_name("package.json").as_posix()
    assert (row["lockfile"], name, row["previous_version"]) in {(p, n, v) for p, _, n, v in found["selections"]}, row
    pairs = governed[unit["id"]].get((row["lockfile"], name), [])
    builder = next(u for u in found["units"] if site in u["manifests"])
    related = {builder["id"], builder["unit"]} & {*unit["uses"], *unit["used_by"]}
    if pairs:
        kind = "recovered" if row["previous_version"] in {p["version"] for p in pairs} else "wrong-version"
    elif (row["case"], row["unit_kind"]) in MISSING or related:
        kind = "missing"
    else:
        kind = "wrong-attribution"
    return {**{k: row[k] for k in ("case", "unit_kind", "unit_id")}, "unit_manifest": unit["manifests"][0],
            **{k: row[k] for k in ("name", "previous_version", "lockfile")}, "classification": kind,
            "governed_versions": "|".join(sorted({p["version"] for p in pairs})),
            "rules": "|".join(sorted({">".join(p["rule"]) for p in pairs}))}


def repeat(checkouts: Path, records: Path) -> None:
    """The same comparison on the runs in Kiri that `capture.py` recorded, one `<case>.log` each: nothing of the replayed
    analysis is used. Ends with 1 when a run differs from npm's reading, from the table or from the replay."""
    with TABLE.open(encoding="utf-8") as stream:
        table = list(csv.DictReader(stream))
    wrong, rows, more = [], [], []
    for log in sorted(records.glob("*.log")):
        run = json.loads(log.read_text(encoding="utf-8"))
        case, old, before, after = run["case"], run["npm"].get("a"), run.get("before", {}), run["after"]
        replayed = study(checkouts / case)
        found = from_kiri(replayed, run["npm"]["b"])
        governed = check(case, found, wrong)
        mine = [row for row in table if row["case"] == case]
        for row in mine:
            name = row["name"].removeprefix("'")
            said = classify(row, found, governed)
            wrong += [(case, "table", row["unit_id"], name, key, row[key], said[key]) for key in row if said[key] != row[key]]
            if old and (row["lockfile"], name, row["previous_version"]) not in {
                    (r["path"], r["name"], r["version"]) for r in old["pins"].get(row["unit_id"], ())}:
                wrong.append((case, "not in the earlier run", row["unit_id"], name, row["previous_version"]))
        if found["selections"] != replayed["selections"]:
            wrong.append((case, "selections", len(replayed["selections"]), len(found["selections"])))
        units = [{(u["id"], u["kind"]) for u in said["units"]} for said in (replayed, found)]
        wrong += [(case, "no unit", *unit) for unit in sorted(units[0] - units[1])]
        more += [(case, *unit) for unit in sorted(units[1] - units[0])]
        here = installed(found)
        rows.append({"case": case, "run": after["slot"], "order": run["order"], "old_s": before.get("s", ""),
                     "mercury_s": after["s"], "old_step4_s": before.get("modules", ""), "mercury_step4_s": after["modules"],
                     "units": len(found["units"]), "npm_selections": len(found["selections"]), "associations": len(mine),
                     "checked_on_the_earlier_revision": len(mine) if old else 0, "rule_places": len(found["mercury"]),
                     **{f"installed_{key.replace(' ', '_')}": here.get(key, 0)
                        for key in ("same", "different", "absent", "no installation")}})
    with (HERE / "npm-kiri.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    totals = {key: sum(row[key] for row in rows) for key, value in rows[0].items()
              if isinstance(value, int)}
    print(len(rows), "runs,", len(wrong), "differences,", totals)
    for row in wrong:
        print("DIFFERENT", *row)
    print("units that the recorded analysis did not have:", more)
    sys.exit(1 if wrong else 0)


def main(checkouts: Path) -> None:
    with TABLE.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    with ProcessPoolExecutor(4) as pool:
        folders = sorted(p for p in checkouts.iterdir() if p.is_dir())
        found = dict(zip([p.name for p in folders], pool.map(study, folders)))
    wrong = []
    governed = {case: check(case, said, wrong) for case, said in found.items()}
    table = [classify(row, found[row["case"]], governed[row["case"]]) for row in rows]
    with TABLE.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, table[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    locks = {(row["case"], row["lockfile"]) for row in rows}
    held = sorted((f"{case}/{p}", at, name, version) for case, said in found.items()
                  for p, at, name, version in said["selections"] if (case, p) in locks)
    digest = hashlib.sha256(json.dumps(held, separators=(",", ":")).encode()).hexdigest()
    assert digest == BASELINE, (len(held), digest)
    print("the", len(locks), "lockfiles of the table hold", len(held), "npm selections:", dict(Counter(r["classification"] for r in table)))
    print(len(found), "projects,", sum(bool(s["npm"]) for s in found.values()), "with an npm lockfile:",
          sum(len(s["selections"]) for s in found.values()), "npm selections,", sum(len(s["mercury"]) for s in found.values()),
          "pairs of a rule and a release,", len(wrong), "differences")
    for row in wrong:
        print("DIFFERENT", *row)
    print("refused by npm:", {c: r["error"] for c, s in found.items() for r in s["npm"].values() if "error" in r})
    print("gaps:", dict(Counter(g["kind"] for s in found.values() for g in s["gaps"])))
    for case, said in found.items():
        for folder, mine, written in said["pnpm"]:
            print(case, folder, len(mine), "of", len(written), "pnpm rules", "" if mine == written else
                  f"only Mercury {sorted(set(mine) - set(written))} only the file {sorted(set(written) - set(mine))}")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    (repeat if len(sys.argv) > 2 else main)(*(Path(one).resolve() for one in sys.argv[1:3]))
