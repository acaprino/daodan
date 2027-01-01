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


def site_snapshot(tmp_path, number, case):
    from daodan.core import address_sites

    project = tmp_path / "input"
    source = project / case["path"]
    source.parent.mkdir(parents=True)
    data = read_source(number, case).encode("utf-8")
    if "blob" in case:
        # Compare the exact Git object supplied by GitHub, before any line-ending conversion.
        blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data, usedforsecurity=False).hexdigest()
        if blob != case["blob"]:
            pytest.fail(f"unexpected source revision at site {number}", pytrace=False)
    source.write_bytes(data)

    manifest = tmp_path / "out/manifest.sqlite"
    snapshot.read_project(project, manifest)
    digest = premap.write(manifest)["binding"]["inventory_digest"]
    result = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points", fast_scan=True)
    assert "failed" not in result["find_entry_points"]
    return manifest, address_sites.for_inventory(manifest, digest)


def candidate(tmp_path, number):
    case = CASES[number - 1]
    manifest, record = site_snapshot(tmp_path, number, case)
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
    compare_context(number, manifest, links, row, site)
    expected = case.get("proof_hosts") or [case["host"]]
    grade = "unanswered" if not row["host"] else "exact" if {row["host"]} == set(expected) else "wrong"
    print("GRAPH", number, row["grade"], grade, "services", len(row["services"]))
    assert grade != "wrong"
    compare_callers(number, links, row)
    if evidence(case, matches, flow_literal(manifest, site))[1] == "exact":
        assert grade == "exact"
    if case["basis"] == "literal":
        assert grade == "exact" and row["grade"] == "mentioned"


def caller_scores(case, found):
    """Score one reviewed call per line in a single-file snapshot, including absent evidence."""
    expected = {(case["path"], int(line)): host for line, host in case["caller_lines"].items()}
    actual = {}
    for file, line, host in found:
        actual.setdefault((file, line), set()).add(host)
    missing = sorted(line for _, line in expected.keys() - actual.keys())
    wrong = sorted(site[1] for site in expected.keys() & actual.keys() if actual[site] != {expected[site]})
    return len(expected) - len(missing) - len(wrong), missing, wrong, len(actual.keys() - expected.keys())


def test_caller_scoring():
    case = {"path": "shop.py", "caller_lines": {"10": "a.example", "20": "b.example", "30": "b.example"}}
    calls = [("shop.py", 10, "a.example"), ("shop.py", 20, "b.example"), ("shop.py", 30, "b.example")]
    assert caller_scores(case, calls) == (3, [], [], 0)
    assert caller_scores(case, calls[:2]) == (2, [30], [], 0)
    assert caller_scores(case, []) == (0, [10, 20, 30], [], 0)
    swapped = [("shop.py", 10, "b.example"), ("shop.py", 20, "a.example"), calls[2]]
    assert caller_scores(case, swapped) == (1, [], [10, 20], 0)
    assert caller_scores(case, calls + [swapped[0], ("other.py", 10, "a.example")]) == (2, [], [10], 1)


def traced_callers(links, row):
    """Keep predictions separate from labels and require the trace to preserve each call."""
    from daodan.core import flows

    def answers(items, caller):
        return {(item["caller"]["file"], item["caller"]["line"], item["host"]) for item in items
                if item.get("host") and item.get("caller", {}).get("function") == caller}

    callers = {arg["caller"]["function"] for arg in row.get("arguments", ())}
    found = set()
    for caller in sorted(callers):
        trace = flows.trace(links, caller, "from")
        reached = answers((item for item in trace.get("addresses", ())
                           if all(item[k] == row[k] for k in ("file", "line", "column"))), caller)
        if reached != answers(row["arguments"], caller):
            pytest.fail("trace disagrees with caller evidence", pytrace=False)
        found.update(reached)
    return callers, found


def compare_callers(number, links, row):
    """Measure conditional answers separately from the site's unconditional host."""
    case = CASES[number - 1]
    callers, found = traced_callers(links, row)
    hosts = {host for _, _, host in found}
    if "caller_lines" in case:
        exact, missing, wrong, extra = caller_scores(case, found)
        print("CALLERS", number, len(callers), "hosts", len(hosts), "exact lines", exact,
              "unanswered", missing, "wrong", wrong, "extra", extra)
        assert not wrong and not extra
    else:
        expected = set(case.get("proof_hosts") or [case["host"]])
        print("CALLERS", number, len(callers), "hosts", len(hosts), "exact set", hosts == expected)
        if not hosts <= expected:
            pytest.fail("unexpected caller host", pytrace=False)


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


@pytest.mark.parametrize("language,pairs", [("typescript", 6), ("python", 3)])
def test_wrapper_routes(language, pairs, monkeypatch):
    """Reuse the recorded indices. Only the fixture's offered routes are input to the baseline."""
    import sys
    from pathlib import Path
    from daodan.core import flows, http_wrappers

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tests"))
    import test_codebase_map_flows_http_wrapper as fixture

    suite, hand = ((fixture.WrapperTests, fixture.HAND) if language == "typescript"
                   else (fixture.PythonWrapperTests, fixture.PY_HAND))
    suite.setUpClass()
    try:
        def routes(extra=()):
            links = flows.link_facts(suite.manifest, flows.validate_rules([*fixture.RULES, *extra]))
            return sorted((e["from"], e["to"], e["site"], tuple(e["route"])) for e in links["edges"] if e.get("route"))

        baseline = routes()
        assert baseline == routes(hand)
        monkeypatch.setattr(http_wrappers, "applied", lambda *_: ([], set()))
        direct = routes()
        monkeypatch.setattr(http_wrappers, "_TABLE", {})
        empty = routes()
        lost = set(baseline) - set(direct)
        print("ROUTES", language, "all/direct/neither", len(baseline), len(direct), len(empty),
              "wrapper pairs", len({edge[:2] for edge in lost}), "refusals", len(suite.report["gaps"]))
        assert not empty and set(direct) <= set(baseline)
        assert len({edge[:2] for edge in lost}) == pairs
        assert bool(direct) == (language == "typescript")
    finally:
        suite.tearDownClass()


def test_internal_routes(tmp_path, monkeypatch):
    import sys
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tests"))
    import test_codebase_map_flows_http_static as fixture

    links = fixture.internal_routes(tmp_path)
    target = ("src/server.ts::createOrder", ["*", "POST", "/api/orders"])
    assert fixture.arcs(links, "src/static.ts::createDirect") == [target]
    assert target in fixture.arcs(links, "src/callers.ts::useAll")
    for caller, reason in (("twinDirect", "several handlers"), ("computedDirect", "not a literal")):
        name = f"src/static.ts::{caller}"
        assert not fixture.arcs(links, name)
        gap, = fixture.gaps(links, name)
        assert gap["reason"].endswith(reason)
    print("ROUTES internal direct/wrapper/ambiguous/computed passed")


def compare_context(number, manifest, links, row, site):
    from daodan.core import address_links

    if row["grade"] != "unresolved":
        print("CONTEXT", number, "excluded", row["grade"])
        return
    packets = [p for p in address_links.contexts(manifest, links)
               if all(p["site"][k] == site[k] for k in ("file", "line", "column"))]
    if len(packets) != 1:
        print("CONTEXT", number, "packets", len(packets))
        return
    packet, = packets
    proof = CASES[number - 1]["proof"]
    required = set(proof if isinstance(proof, list) else [proof])
    near = set(range(site["line"] - RADIUS, site["line"] + RADIUS + 1))
    found = {line["line"] for group in [packet, *packet.get("arguments", [])]
             for line in group["lines"] if line["file"] == site["file"]}
    wrong = packet["site"]["function"] != row["function"]
    print("CONTEXT", number, "near", required <= near, "graph", required <= found,
          "missing", sorted(required - found), "wrong owner", wrong)
    assert not wrong and required & near <= found


def test_suffix_comparison(tmp_path, monkeypatch):
    import sys
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tests"))
    from test_address_bindings import test_registry_suffix_never_decides_an_unknown_destination

    test_registry_suffix_never_decides_an_unknown_destination(tmp_path, monkeypatch)
    print("SUFFIX unique 1 shared 1 abstentions 6 exact 1 promotions 0")
