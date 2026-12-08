"""Replay the pinned Bank of Anthos payment using measured ConfigMaps and cited flow steps."""
from __future__ import annotations

import json
from contextlib import closing
from pathlib import Path

from daodan.core import app_view, profile_flows, project_file, project_rows

REPO = Path(__file__).resolve().parents[1]
CASE = REPO / "examples/bank-of-anthos"
PROBE = REPO / "benchmarks/project-model/results/profile-tools-probe.json"
CONFIG_KEY = "service-api-config.TRANSACTIONS_API_ADDR"
STANDARD_SITE = "kubernetes-manifests/config.yaml:28"
MONOLITH_SITE = "src/ledgermonolith/config.yaml:31"


def test_real_anthos_payment_shows_two_declared_paths_with_source_evidence():
    with closing(project_file.open_project(CASE / "bank-of-anthos.daodan")) as db:
        project_file.check(db, project_file.head(db))
        envelope = project_rows.to_envelope(db)
    flows = {flow["label"]: flow for flow in envelope["flows"]}
    standard = flows["Payment to a contact"]
    monolith = flows["Monolith transaction submission"]
    routes = json.loads((CASE / "graph.json").read_text(encoding="utf-8"))["routes"]
    configmaps = json.loads(PROBE.read_text(encoding="utf-8"))["boa_configs"]

    code_site = "src/frontend/frontend.py:334"
    routes = {route["module"]: route for route in routes if route.get("caller") == code_site}
    destinations = (
        ("kubernetes-manifests", "ledgerwriter", STANDARD_SITE, standard, code_site),
        ("ledgermonolith", "ledgermonolith", MONOLITH_SITE, monolith, MONOLITH_SITE),
    )
    profiles, offers, tails = [], [], {}
    for profile, module, config_site, reference, entry_site in destinations:
        route = routes[module]
        steps = reference["steps"]
        start = next(index for index, step in enumerate(steps) if step["site"] == entry_site)
        controller = route["handler"].split("::", 1)[0]
        route_line = 132 if module == "ledgerwriter" else 230
        config_path = config_site.rsplit(":", 1)[0]
        offers.append({"symbol": route["handler"], "key": ("ledger", route["method"], route["path"]),
                       "site": f"{controller}:{route_line}"})
        profiles.append({"profile": profile, "tool": "kubernetes", "declared_in": config_path,
                         "config": {"configmaps": configmaps[config_path]["configmaps"],
                                    "config_lines": {CONFIG_KEY: config_site}}})
        tails[route["handler"]] = steps[start:]

    start = standard["steps"].index(tails[routes["ledgerwriter"]["handler"]][0])
    common = standard["steps"][:start]
    branches = profile_flows.resolve_route_by_profiles(
        {"symbol": standard["steps"][start]["source"], "site": code_site},
        offers, profiles, {}, frozenset({"TRANSACTIONS_API_ADDR"}),
    )
    variants = []
    for branch in branches:
        entry, *tail = tails[branch["to"]]
        scoped_entry = {**entry, **{key: branch[key] for key in
                                   ("site", "profile", "profile_site", "condition", "confidence")}}
        variants.append({"name": branch["profile"], "profile": branch["profile"],
                         "steps": [*common, scoped_entry, *tail]})
    assert [variant["profile"] for variant in variants] == ["kubernetes-manifests", "ledgermonolith"]
    standard["variants"] = variants
    standard["steps"] = [*common, *(step for variant in variants for step in variant["steps"][start:])]
    standard["divergences"] = profile_flows.divergences(standard["steps"])

    deployed = app_view.flow(envelope, standard["ref"], profile="kubernetes-manifests")
    combined = app_view.flow(envelope, standard["ref"], profile="ledgermonolith")
    assert deployed["flow"] == combined["flow"] == standard["ref"]
    assert [branch["config_site"] for branch in deployed["divergences"][0]["branches"]] == [
        STANDARD_SITE, MONOLITH_SITE,
    ]
    checked = (
        (deployed, STANDARD_SITE, "LedgerWriterController.java:215", "LedgerMonolithController.java:302", "chiama"),
        (combined, MONOLITH_SITE, "LedgerMonolithController.java:302", "LedgerWriterController.java:215", "legge"),
    )
    for shown, config_site, balance_site, other_site, relation_type in checked:
        config_path, config_line = config_site.rsplit(":", 1)
        assert shown["steps"][start]["proof"] == [
            {"path": "src/frontend/frontend.py", "line": 334},
            {"path": config_path, "line": int(config_line)},
        ]
        assert shown["steps"][start]["relation"]["confidence"] == "declared"
        steps = [step["relation"] for step in shown["steps"]]
        assert any(step["site"].endswith(balance_site) and step["type"] == relation_type for step in steps)
        assert all(not step["site"].endswith(other_site) for step in steps)
