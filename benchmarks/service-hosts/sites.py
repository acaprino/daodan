"""I1: check reviewed coordinates and keep the shipped scanner's evidence as a separate control."""
import hashlib
import json
import shutil

import pytest

from corpus import CASES
from judgement import RADIUS, read_source
from measure import BASELINE, EXPECTED, read_once, sample
from daodan.core import file_inventory, pipeline, premap, snapshot


def flow_literal(manifest, site):
    """Compare the same string node with the existing flow reader, without an index or project settings."""
    from daodan.core import address_sites, entries, flows, semantic_store
    from daodan.core.snapshot_store import open_snapshot

    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        facts = flows.Facts(store, db)
        tree = facts.tree(site["file"])
        if isinstance(tree, flows.Tree):
            query = entries._query(tree.grammar, "strings")
            for node, _, holes, _ in address_sites._strings(tree.grammar, query, tree.root, tree.source):
                if entries._at(node) == (site["line"], site["column"]):
                    if holes:
                        print("I1 reads", read_outcomes(facts, tree.file, holes))
                    return facts.literal(node, tree)
    pytest.fail("the flow reader could not locate the verified string", pytrace=False)


def read_outcomes(facts, file, holes):
    """Keep lexical diagnostics free of source text, identifiers and values."""
    outcomes = []
    for (path, line, column), reads in facts.reads.items():
        if path != file or not any(h.start_point <= (line - 1, column) < h.end_point for h in holes):
            continue
        for ref in reads:
            declaration = facts.declarations.get(ref.get("binding_id") or ref.get("target_id"))
            reason = declaration["kind"] if declaration else ref.get("lexical_reason")
            outcomes.append(reason if reason in {"parameter", "binding", "ambiguous-binding", "scope-unresolved",
                                                 "unbound-name", "member-access"} else "other")
    return sorted(outcomes)


def evidence(case, matches, folded):
    """Return grades only. Neither reader has access to the expected host or proof lines."""
    from config_census import literal_host

    if len(matches) != 1:
        return "ambiguous", "ambiguous", False, False, False
    site = matches[0]
    if site["pattern"] is None:
        return "withheld", "withheld", False, False, False

    def grade(value):
        if not (host := literal_host(value or "")):
            return "unanswered"
        expected = case.get("proof_hosts") or [case["host"]]
        return "exact" if {host} == set(expected) else "wrong"

    proof = case["proof"]
    required = set(proof if isinstance(proof, list) else [proof])
    linked = set(range(site["line"], site["end_line"] + 1))
    linked.update(item["line"] for part in site["parts"] for item in part if item.get("file") == case["path"])
    nearby = set(range(case["line"] - RADIUS, case["line"] + RADIUS + 1))
    return grade(site["pattern"]), grade(folded), required <= linked, required <= nearby, required <= (nearby | linked)


def test_evidence_scoring():
    case = {"path": "api.py", "line": 10, "proof": [8, 40], "proof_hosts": ["a.example", "b.example"]}
    site = {"line": 10, "end_line": 10, "pattern": "https://${}/x",
            "parts": [[{"file": "other.py", "line": 8}, {"file": "api.py", "line": 40}]]}
    assert evidence(case, [site], "https://a.example/x") == ("unanswered", "wrong", False, False, True)
    assert evidence(case, [site, site], None)[:2] == ("ambiguous", "ambiguous")
    assert evidence(case, [dict(site, pattern=None)], "https://a.example/x")[:2] == ("withheld", "withheld")
    assert evidence(dict(case, proof=10, proof_hosts=["a.example"]), [dict(site, pattern="https://a.example/${}")],
                    None) == ("exact", "unanswered", True, True, True)


def candidate(tmp_path, number):
    from daodan.core import address_sites

    case = CASES[number - 1]
    project = tmp_path / "input"
    source = project / case["path"]
    source.parent.mkdir(parents=True)
    source.write_text(read_source(number, case), encoding="utf-8", newline="")

    manifest = tmp_path / "out/manifest.sqlite"
    snapshot.read_project(project, manifest)
    digest = premap.write(manifest)["binding"]["inventory_digest"]
    result = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points", fast_scan=True)
    assert "failed" not in result["find_entry_points"]
    record = address_sites.for_inventory(manifest, digest)
    matches = [site for site in record["sites"]
               if site["file"] == case["path"] and site["line"] <= case["line"] <= site["end_line"]]
    hit = bool(matches)
    print("I1", number, "hit", hit, "candidates", len(record["sites"]), "gaps", len(record["gaps"]))
    assert hit
    return manifest, matches


@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_candidate(tmp_path, number):
    case = CASES[number - 1]
    manifest, matches = candidate(tmp_path, number)
    folded = flow_literal(manifest, matches[0]) if len(matches) == 1 and matches[0]["pattern"] is not None else None
    direct, flow, linked, nearby, combined = evidence(case, matches, folded)
    print("I1 evidence", number, "pattern", direct, "flow", flow, "linked", linked, "nearby", nearby, "union", combined)


@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_flow_addresses(tmp_path, number):
    from daodan.core import flows

    case = CASES[number - 1]
    manifest, matches = candidate(tmp_path, number)
    assert len(matches) == 1
    site = matches[0]
    links = flows.cached_links(manifest, [])
    addresses = [row for row in links.get("addresses", ()) if
                 (row["file"], row["line"], row["column"]) == (site["file"], site["line"], site["column"])]
    assert len(addresses) == 1
    row = addresses[0]
    expected = case.get("proof_hosts") or [case["host"]]
    grade = "unanswered" if not row["host"] else "exact" if {row["host"]} == set(expected) else "wrong"
    print("GRAPH", number, row["grade"], grade, "services", len(row["services"]))
    assert grade != "wrong"
    compare_callers(number, links, row, expected)
    if evidence(case, matches, flow_literal(manifest, site))[1] == "exact":
        assert grade == "exact"
    if case["basis"] == "literal":
        assert grade == "exact" and row["grade"] == "mentioned"


def compare_callers(number, links, row, expected):
    """Measure conditional answers separately from the site's unconditional host."""
    from daodan.core import flows

    callers = {arg["caller"]["function"] for arg in row.get("arguments", ())}
    found = set()
    for caller in sorted(callers):
        trace = flows.trace(links, caller, "from")
        hosts = {item["host"] for item in trace.get("addresses", ()) if item["host"]
                 and item.get("caller", {}).get("function") == caller
                 and all(item[k] == row[k] for k in ("file", "line", "column"))}
        assert hosts == {arg["host"] for arg in row["arguments"]
                         if arg["caller"]["function"] == caller and arg.get("host")}
        found.update(hosts)
    print("CALLERS", number, len(callers), "hosts", len(found), "exact", found == set(expected))
    assert found <= set(expected)


def test_replacement_coverage(tmp_path):
    from daodan.core import flows

    project = tmp_path / "input"
    project.mkdir()
    sample("literals", project)
    manifest = tmp_path / "out/manifest.sqlite"
    snapshot.read_project(project, manifest)
    premap.write(manifest)
    result = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points", fast_scan=True)
    assert "failed" not in result["find_entry_points"]
    links = flows.cached_links(manifest, [])
    actual = {(row["file"], row["line"]) for row in links.get("addresses", ())
              if row["grade"] == "mentioned" and "telegram" in row["services"]}
    print("PARITY", len(actual & EXPECTED), "of", len(EXPECTED),
          "missing", sorted(EXPECTED - actual), "extra", sorted(actual - EXPECTED))
    assert actual == EXPECTED


@pytest.mark.parametrize("name", ["literals", *BASELINE])
def test_scanner(tmp_path, name):
    project = tmp_path / "input"
    project.mkdir()
    sample(name, project)
    manifest = tmp_path / "inventory.sqlite"
    file_inventory.write(project, manifest)
    reading = read_once(manifest, shutil.which("node"))
    sites = reading["sites"]
    digest = hashlib.sha256(json.dumps(sites).encode()).hexdigest()
    print("SCANNER", reading["version"], name, "sites", len(sites), "digest", digest)
    assert not {"host_contract_missing", "checker_failed"}.intersection(reading["gaps"])
    if name == "literals":
        assert sites == sorted(["telegram", "api.telegram.org", path, line] for path, line in EXPECTED)
    else:
        assert digest == BASELINE[name]
