"""What a Kiri run says of npm overrides, on an invented shop. `python -B -m pytest benchmarks/mercury-kiri/test_npm_evidence.py`."""
import json

import kiri_evidence
import node_overrides

SHOP = {"id": "shop", "name": "shop", "kind": "npm-package", "provenance": "build", "paths": ["."], "excluded": [],
        "manifests": ["package.json"]}
DOCS = {"id": "docs", "name": "docs", "kind": "python-project", "provenance": "build", "paths": ["."], "excluded": [],
        "manifests": ["pyproject.toml"], "dependencies": ["shop", "requests"], "external": ["requests"]}
LOCKED = [{"path": "package-lock.json", "location": "node_modules/color", "name": "color", "version": "1.5.0"},
          {"path": "package-lock.json", "location": "node_modules/paint/node_modules/color", "name": "color", "version": "2.1.0"}]
NESTED = {**LOCKED[1], "ecosystem": "npm", "role": "override", "declared_in": "package.json"}
RULE = {"selector": [{"name": "paint", "range": "^3"}, {"name": "color"}], "version": "2.1.0", "lock": "package-lock.json",
        "locations": [LOCKED[1]["location"]]}
NPM = {"package-lock.json": {"pairs": [{"rule": ["paint@^3", "color"], "location": LOCKED[1]["location"], "name": "color",
                                        "version": "2.1.0"}]}}


def record(pins, installed="2.1.0"):
    """One arm as `capture.read_arm` gives it."""
    return {"modules": {"modules": [SHOP, DOCS], "edges": []},
            "stack": {"gaps": [{"kind": "override_unresolved", "path": "package.json"}, {"kind": "other"}]},
            "premap": {"node_declarations": [{"root": ".", "locked": LOCKED, "overrides": [RULE, {**RULE, "lock": None}]}],
                       "node_installations": [{"root": ".", "partial": False, "installed": [
                           {"name": "color", "version": installed, "location": LOCKED[1]["location"]},
                           {"name": "color", "version": "1.5.0", "location": "node_modules/color"}]}],
                       "gaps": [{"kind": "model_partial"}]},
            "technologies": {"units": [{"id": name, "resolved_libraries": rows} for name, rows in pins.items()]}}


def compared(arm):
    """What the run says, through the JSON of its log, against npm's own reading."""
    wrong = []
    found = node_overrides.from_kiri({"npm": NPM, "units": [], "pins": {}}, json.loads(json.dumps(kiri_evidence.npm(arm))))
    node_overrides.check("shop", found, wrong)
    return found, wrong


def test_the_places_and_the_units_are_those_of_the_real_graph():
    found, wrong = compared(record({"shop": [NESTED], "docs": []}))
    assert not wrong
    assert found["mercury"] == [("package-lock.json", "paint@^3>color", LOCKED[1]["location"])]
    assert found["owners"] == {"package.json": ["shop", "docs"]}
    assert {u["id"]: (u["uses"], u["used_by"]) for u in found["units"]} == {"shop": ([], ["docs"]), "docs": (["shop"], [])}
    assert found["gaps"] == [{"kind": "override_unresolved", "path": "package.json"}]


def test_a_release_linked_to_the_unit_that_shares_the_folder_is_a_difference():
    _, wrong = compared(record({"shop": [NESTED], "docs": [NESTED]}))
    assert wrong == [("shop", "only in docs", *(NESTED[k] for k in ("path", "location", "name", "version")))]


def test_a_release_that_its_unit_lacks_is_a_difference():
    _, wrong = compared(record({"shop": [], "docs": []}))
    assert [row[:2] for row in wrong] == [("shop", "not in shop")]


def test_an_installed_release_is_compared_with_the_lockfile_at_the_same_place():
    assert node_overrides.installed(compared(record({"shop": [NESTED]}))[0]) == {"same": 1}
    assert node_overrides.installed(compared(record({"shop": [NESTED]}, installed="2.0.0"))[0]) == {"different": 1}
    arm = record({"shop": [NESTED]})
    arm["premap"]["node_installations"][0]["installed"].pop(0)
    assert node_overrides.installed(compared(arm)[0]) == {"absent": 1}
    del arm["premap"]["node_installations"]
    assert node_overrides.installed(compared(arm)[0]) == {"no installation": 1}


def test_an_installation_is_found_below_the_folder_of_the_lockfile():
    """npm's installed tree is read from the root of the project, and a member lists what it reaches."""
    arm = json.loads(json.dumps(record({"shop": []})).replace("package-lock.json", "web/package-lock.json"))
    tree, = arm["premap"]["node_installations"]
    tree["root"] = "web/packages/till"
    for row in tree["installed"]:
        row["location"] = "web/" + row["location"]
    found = node_overrides.from_kiri({"npm": {"web/package-lock.json": {}}}, json.loads(json.dumps(kiri_evidence.npm(arm))))
    assert node_overrides.installed(found) == {"same": 1}
    tree["root"] = "other"
    found = node_overrides.from_kiri({"npm": {"web/package-lock.json": {}}}, json.loads(json.dumps(kiri_evidence.npm(arm))))
    assert node_overrides.installed(found) == {"no installation": 1}
