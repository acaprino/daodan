"""The npm override rules of 14 projects on the units that Daodan finds for them, and on what `npm ci` installs, in Kiri.

`node_overrides.py` receives the recorded units. Here they come from steps 1 to 4 of Daodan, with no model. By hand only,
on the Windows containers workflow, one item per case, so a lost one runs again alone:

    benchmarks/mercury-kiri/native/test_01_npm.py -k "bruno or owncast"

Each item writes `<case>.log`: the units that share the folder of the lock, the rules with their slots, the 82 rows
of `npm-overrides.csv`, and the release that npm installs at each slot (no lifecycle script runs). Both the scan and the
install list the answers that their hosts got, each host as a digest. It holds names, versions and folders, never a command
or an address. Without Kiri only the reduction runs, on an invented shop.
"""
from __future__ import annotations

from collections import Counter
import csv
import json
import os
from pathlib import Path, PurePosixPath
import sys

import pytest

BENCHMARK = Path(__file__).resolve().parents[1]
REPO = BENCHMARK.parents[1]
sys.path[:0] = [str(REPO), str(REPO / "tests"), str(BENCHMARK), str(REPO / "benchmarks/module-discovery"),
                str(REPO / "benchmarks/step4-baseline")]

import baseline  # noqa: E402
import discovery  # noqa: E402
import kiri_evidence  # noqa: E402
from node_overrides import chain  # noqa: E402
from real_build_tools import checkout_source  # noqa: E402

from daodan.core import container_runner, egress, stack_analyser  # noqa: E402
from daodan.core.premap import npm_lock  # noqa: E402

SMOKE = "DAODAN_NPM_OVERRIDES_SMOKE"
with (BENCHMARK / "npm-overrides.csv").open(encoding="utf-8") as _rows:
    ROWS = list(csv.DictReader(_rows))
CASES = sorted({row["case"] for row in ROWS})
# npm refuses these locks beside their own package.json (EUSAGE), so an install says nothing about them: the rows alone do.
REFUSED = {"owncast"}
# `npm ci` also refuses a lock that does not agree with the rules of package.json.
INSTALL = 'npm ci --ignore-scripts --no-audit --no-fund >&2 && node -e "$0" "$@"'
# What each installed folder says of itself, never what the lock expects.
INSTALLED = ('const { readFileSync } = require("node:fs"); const found = {};'
             ' for (const place of process.argv.slice(1)) {'
             ' try { const { name, version } = JSON.parse(readFileSync(place + "/package.json", "utf8"));'
             ' found[place] = [name, version]; } catch { found[place] = null; } }'
             ' console.log(JSON.stringify(found));')


def answer(row: dict, pins: list[dict], lock: str) -> tuple[str, list[str]]:
    """What the rules give a unit under the name of one row, in the words of the table."""
    name = row["name"].removeprefix("'")  # CSV protects scoped names from spreadsheet formula interpretation.
    versions = sorted({pin["version"] for pin in pins
                       if (pin["name"], pin["path"], pin.get("role")) == (name, lock, "override")})
    if not versions:
        return "not-governed", versions
    return "recovered" if row["previous_version"] in versions else "wrong-version", versions


def reduced(rows: list[dict], technologies: dict, facts: dict, graph: dict) -> dict:
    """The units in the folder of the lock with their override pins, the rules, and each historical row against them."""
    [lock] = {row["lockfile"] for row in rows}
    folder = PurePosixPath(lock).parent.as_posix()
    here = [unit for unit in technologies["units"] if folder in unit["paths"]]
    manifests = {module["id"]: module.get("manifests", []) for module in graph["modules"]}
    [declared] = [item for item in facts["node_declarations"] if item["root"] == folder]
    slots = {slot["location"]: slot for slot in declared["locked"]}
    found = []
    for row in rows:
        owners = [unit for unit in here if unit["kind"] == row["unit_kind"]]
        outcome, releases = answer(row, owners[0].get("resolved_libraries", []), lock) if len(owners) == 1 else ("no-unit", [])
        # The table also says why a unit is under no rule, which its packages alone do not.
        known = row["classification"] if row["classification"] in ("recovered", "wrong-version") else "not-governed"
        expected = [known, row["governed_versions"]]
        found.append({"name": row["name"], "unit_kind": row["unit_kind"], "outcome": outcome, "versions": releases,
                      "expected": expected, "agrees": [outcome, "|".join(releases)] == expected})
    return {
        "lock": lock,
        "units": [{"kind": unit["kind"], "name": unit["name"], "paths": unit["paths"], "manifests": manifests[unit["id"]],
                   "direct_npm": sum(pin["ecosystem"] == "npm" and pin["direct"] for pin in unit.get("resolved_libraries", ())),
                   "overrides": sorted([pin["name"], pin["version"], pin["location"]]
                                       for pin in unit.get("resolved_libraries", ()) if pin.get("role") == "override")}
                  for unit in here],
        "edges": sorted([edge["kind"], edge["source"], edge["target"]] for edge in graph["edges"]
                        if {edge["source"], edge["target"]} <= {unit["id"] for unit in here}),
        "rules": [{"rule": chain(rule), "group": rule["group"], "version": rule["version"],
                   "slots": {place: [slots[place]["name"], slots[place]["version"]] for place in rule.get("locations", ())}}
                  for rule in declared.get("overrides", ())],
        "rows": found,
    }


def network(answers: list[dict]) -> list[list]:
    return [[kiri_evidence.digest(one["host"]), one["port"], one["answer"]] for one in answers]


def install(manifest: Path, project: Path, facts: dict, row: dict) -> dict:
    """The releases that `npm ci` puts at the slots of the rules, beside those of the lock."""
    expected = {place: release for rule in row["rules"] for place, release in rule["slots"].items()}
    command = {"tool": "npm", "argv": ["sh", "-c", INSTALL, INSTALLED, *sorted(expected)], "phase": "prepare",
               "cwd": PurePosixPath(row["lock"]).parent.as_posix(), "env": {"npm_config_update_notifier": "false"}}
    name = str(project.resolve())
    with egress.analysis(name, allow_all_hosts=True):
        [result] = container_runner.runner(manifest, toolchains=facts.get("toolchains", ()))([command])
        answers = network(egress.answered(name))  # they end with the analysis
    if result["returncode"]:
        # npm's code says why, its text can quote an address.
        codes = {word for word in result["stderr"].split() if word.isascii() and word.isupper() and word.startswith("E")}
        return {"state": "failed", "codes": sorted(codes)[:10], "network": answers}
    got = json.loads(result["stdout"].splitlines()[-1])
    # An optional package of another system stays out.
    return {"state": "ran", "slots": len(expected), "absent": sorted(place for place in expected if not got[place]),
            "different": {place: [release, got[place]] for place, release in expected.items()
                          if got[place] and got[place] != release}, "network": answers}


@pytest.mark.timeout(70 * 60)
@pytest.mark.skipif(os.environ.get(SMOKE) != "1", reason=f"set {SMOKE}=1 to run a real container")
@pytest.mark.parametrize("case", CASES)
def test_case(tmp_path, case):
    project, snap = tmp_path / "project", tmp_path / "map"
    source = baseline.read(REPO / "examples" / case / "source.json")
    checkout_source(project, source)
    with baseline.no_model():
        baseline.require_kiri()
        result = discovery.measure(project, snap, fast_scan=False)
        baseline.verify_stubs(snap)
        assert result["state"] == "ran", result.get("failed")
        technologies, facts, graph = (baseline.read(snap / name) for name in ("technologies.json", "premap.json", "modules.json"))
        row = {"case": case, "commit": source["commit"], "readers": [stack_analyser.VERSION, npm_lock.VERSION],
               "seconds": result["seconds"],
               "network": network(result["network"]),
               "gaps": Counter(f"{gap['kind']} {str(gap.get('source', '')).partition('@')[0]}" for gap in facts["gaps"]),
               **reduced([entry for entry in ROWS if entry["case"] == case], technologies, facts, graph)}
        log = tmp_path / f"{case}.log"
        log.write_text(json.dumps(row), encoding="utf-8")  # an install that is lost keeps the units
        row["installed"] = install(snap / "manifest.sqlite", project, facts, row)
    log.write_text(json.dumps(row), encoding="utf-8")
    assert all(one["agrees"] for one in row["rows"]), [one for one in row["rows"] if not one["agrees"]]
    if case in REFUSED:
        assert row["installed"]["state"] == "failed" and "EUSAGE" in row["installed"]["codes"], row["installed"]
    else:
        assert row["installed"]["state"] == "ran" and not row["installed"]["different"], row["installed"]


def test_the_rows_read_the_units_that_share_a_folder(monkeypatch, tmp_path):
    def pin(name, version, location, **more):
        return {"ecosystem": "npm", "name": name, "version": version, "path": "shop/package-lock.json",
                "location": location, "direct": False, **more}

    leaf = pin("@shop/leaf", "2.1.0", "node_modules/@shop/leaf", role="override")
    nested = pin("leaf", "3.0.0", "node_modules/parent/node_modules/leaf", role="override")
    parent = pin("parent", "1.0.0", "node_modules/parent", direct=True)
    rule = {"path": "shop/package.json", "group": "overrides", "selector": [{"name": "@shop/leaf", "range": "^1"}],
            "version": "^2", "locations": [leaf["location"]]}
    inner = {**rule, "selector": [{"name": "parent"}, {"name": "leaf"}], "version": "3", "locations": [nested["location"]]}
    units = [{"id": "web", "kind": "npm-package", "name": "shop", "paths": ["shop"], "resolved_libraries": [parent, leaf, nested]},
             {"id": "site", "kind": "python-project", "name": "shop", "paths": ["shop"], "resolved_libraries": [parent]},
             {"id": "other", "kind": "npm-package", "name": "other", "paths": ["other"]}]
    graph = {"modules": [{"id": unit["id"], "manifests": ["shop/package.json"]} for unit in units], "edges": []}
    facts = {"node_declarations": [{"root": "shop", "overrides": [rule, inner], "locked": [parent, leaf, nested]}]}

    def row(kind, name, outcome, found, previous="2.1.0"):
        return {"lockfile": "shop/package-lock.json", "unit_kind": kind, "name": name, "previous_version": previous,
                "classification": outcome, "governed_versions": found}

    rows = [row("npm-package", "'@shop/leaf", "recovered", "2.1.0"), row("npm-package", "leaf", "wrong-version", "3.0.0", "1.0.0"),
            row("python-project", "'@shop/leaf", "wrong-attribution", ""), row("maven-module", "leaf", "missing", ""),
            row("npm-package", "parent", "recovered", "1.0.0", "1.0.0")]
    shop = reduced(rows, {"units": units}, facts, graph)
    # No Maven module has that folder, and a library that package.json asks for is no answer of a rule.
    assert [one["outcome"] for one in shop["rows"]] == ["recovered", "wrong-version", "not-governed", "no-unit", "not-governed"]
    assert [one["agrees"] for one in shop["rows"]] == [True, True, True, False, False]
    assert [(unit["kind"], unit["direct_npm"], len(unit["overrides"])) for unit in shop["units"]] == [
        ("npm-package", 1, 2), ("python-project", 1, 0)]
    assert shop["rules"][0] == {"rule": "@shop/leaf@^1", "group": "overrides", "version": "^2",
                                "slots": {"node_modules/@shop/leaf": ["@shop/leaf", "2.1.0"]}}
    assert shop["rules"][1]["rule"] == "parent>leaf"
    units[1]["resolved_libraries"] = [leaf]  # a pin of the rule on the unit that only shares the folder
    assert [one["agrees"] for one in reduced(rows, {"units": units}, facts, graph)["rows"]] == [True, True, False, False, False]

    def runner(manifest, toolchains=()):
        def run(commands):
            [command] = commands
            assert command["cwd"] == "shop" and command["argv"][4:] == ["node_modules/@shop/leaf", nested["location"]]
            egress.respond("registry.example.org", egress.name(tmp_path), "once", by=egress.FLAG, request={"port": "443"})
            return [answered]
        return run

    monkeypatch.setattr(container_runner, "runner", runner)
    monkeypatch.setattr(egress, "shared_cache_dir", lambda: tmp_path / "shared")
    asked = [[kiri_evidence.digest("registry.example.org"), "443", "once"]]
    found = {"node_modules/@shop/leaf": ["@shop/leaf", "2.1.0"], nested["location"]: ["leaf", "2.9.0"]}
    answered = {"returncode": 0, "stdout": "notice\n" + json.dumps(found) + "\n", "stderr": ""}
    assert install(tmp_path / "manifest.sqlite", tmp_path, facts, shop) == {
        "state": "ran", "slots": 2, "absent": [], "different": {nested["location"]: [["leaf", "3.0.0"], ["leaf", "2.9.0"]]},
        "network": asked}
    answered = {"returncode": 1, "stdout": "", "stderr": "npm error code EUSAGE\nnpm error https://name:word@example.org ENV"}
    assert install(tmp_path / "manifest.sqlite", tmp_path, facts, shop) == {
        "state": "failed", "codes": ["ENV", "EUSAGE"], "network": asked}


def test_every_case_has_one_lock_and_a_pinned_commit():
    for case in CASES:
        assert len({row["lockfile"] for row in ROWS if row["case"] == case}) == 1
        assert len(baseline.read(REPO / "examples" / case / "source.json")["commit"]) == 40
    assert len(CASES) == 14 and len(ROWS) == 82 and REFUSED <= {*CASES}
