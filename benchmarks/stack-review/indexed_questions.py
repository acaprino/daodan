"""Pair the current stack review with indexed uses of each unassigned candidate seen in a single file: the first by
path (B), or one per way the scan reaches it (C). D shows the source of one use, for assigned technologies too."""
from collections import defaultdict
from contextlib import contextmanager, nullcontext
from functools import partial
import json
from pathlib import Path
from unittest import mock

import corpus
from daodan.core import (delegated_tasks, ecosystems, edge_store, edge_view, engine_pass, flows, graph_algorithms,
                         module_inventory, modules, semantic_store, snapshot_store, technologies)
from daodan.core.delegated_tasks import stack_review

RADIUS = 3  # the lines shown on each side of a use, as in benchmarks/service-hosts/judgement.py
BATCH = 8  # the questions of one call of D: with 21 in one call Healthchecks ran past 300 seconds


def _key(manager: str, package: str) -> tuple[str, str]:
    eco = ecosystems.canonical(manager)
    return eco, ecosystems.key(eco, package)


def reach(manifest: Path) -> tuple[dict[str, tuple[int, str, str]], int]:
    """For each file an entry point reaches, the fewest calls and that entry point's kind and symbol; and the count of
    entry points. Breadth-first search (`graph_algorithms.breadth_first_search`) over the calls `flows.reached_symbols`
    follows: that function gives the set alone, and a shown use needs the depth and the start."""
    links = flows.cached_links(manifest, [])
    outgoing = defaultdict(set)
    for edge in links["edges"]:
        if edge["type"] in ("chiama", "attiva") and not edge_view.uncertainty(edge):
            outgoing[edge["from"]].add(edge["to"])
    kinds = {}
    for entry in links["entries"]:
        if not edge_view.uncertainty(entry):
            kinds.setdefault(entry["symbol"], entry["kind"])
    found = graph_algorithms.breadth_first_search(sorted(kinds), lambda node: sorted(outgoing.get(node, ())))
    files = {}
    for symbol, (depth, parent) in found.items():  # a parent comes before its children
        start = symbol if parent is None else found[parent][2]
        found[symbol] = (depth, parent, start)
        file = symbol.split("::", 1)[0]
        files[file] = min(files.get(file, (depth, kinds[start], start)), (depth, kinds[start], start))
    return files, len(kinds)


def first(uses, reached):
    """B: the first use by path."""
    return [(*min(uses), "")]


def by_role(uses, reached):
    """C: one use per way the scan reaches it. A reached file says how; a file nothing reaches says nothing more."""
    shown = {}
    for path, engine in sorted(uses):
        if semantic_store._is_test_path(path):
            shown.setdefault("test", (0, path, engine, "; a test file"))
        elif path in reached:
            depth, kind, start = reached[path]
            how = (f"; entry point {stack_review._value(kind) or '?'} {stack_review._value(start) or '?'} "
                   + ("is in this file" if not depth else f"reaches this file in {depth} calls"))
            shown["entry"] = min(shown.get("entry", (depth, path, engine, how)), (depth, path, engine, how))
        else:
            shown.setdefault("neither", (0, path, engine, ""))
    return [shown[role][1:] for role in ("entry", "test", "neither") if role in shown]


def one_use(uses, reached):
    """D: the first use by path outside the tests, else the first in a test."""
    return [(*min(uses, key=lambda use: (semantic_store._is_test_path(use[0]), use)), "")]


def excerpt(text: str, places: list[tuple[int, bool]]) -> tuple[int, str] | None:
    """The numbered lines around the first use of a file and the first one inside a declaration, secrets masked; None
    where the masked file no longer has the same lines. `places` holds each use's line and whether it is inside one."""
    masked = delegated_tasks._masked(text)
    lines = masked.split("\n") if masked is not None else []
    if not places or len(lines) != len(text.split("\n")) or max(places)[0] > len(lines):
        return None
    first = min(places)[0]
    shown = {first, min((line for line, inside in places if inside), default=first)}
    near = sorted({n for line in shown for n in range(max(1, line - RADIUS), min(len(lines), line + RADIUS) + 1)})
    return first, "\n".join(f"{n}: {lines[n - 1][:stack_review.FIELD]}" for n in near if lines[n - 1].strip())


@contextmanager
def reader(manifest: Path):
    """`excerpt` of a package in a file of this scan, from the uses `engine_pass.indexed_dependencies` counts and the
    text the snapshot verified."""
    with snapshot_store.open_snapshot(manifest) as store:
        edges, _, reason = edge_store.read_edge_store(edge_store.default_edge_store(manifest), store)
        if edges is None:
            raise ValueError(reason)
        places = defaultdict(list)
        for edge in edges:
            package = edge.get("external")
            if package and edge["confidence"] != "uncertain" and edge["reference_id"] and edge["l0"]:
                places[_key(package["manager"], package["package"]), edge["file"]].append(
                    (edge["l0"], bool(edge["caller"])))
        inventory = module_inventory._Inventory(store)
        yield lambda key, path: excerpt(inventory.text(path), places[key, path])


def _fits(call: dict) -> bool:
    return stack_review.RESERVED + len(stack_review._text(call)) <= stack_review.CHARS


def batches(given: dict) -> dict:
    """The same questions in calls of at most `BATCH`, each within the review's own characters."""
    calls, left = [], 0
    for call in given["calls"]:
        sites, chosen = {site["id"]: site for site in call["sites"]}, []
        packed = partial(stack_review._call, call["module"], coverage=call["coverage"])

        for question in call["questions"]:
            question = {**question, "sites": [sites[i] for i in question["evidence"]]}
            if not _fits(packed([question])):
                left += 1
                continue
            if len(chosen) == BATCH or not _fits(packed([*chosen, question])):
                calls.append(packed(chosen))
                chosen = []
            chosen.append(question)
        if chosen:
            calls.append(packed(chosen))
    left += sum(len(call["questions"]) for call in calls[stack_review.CALLS:])
    skipped = [delegated_tasks.gap("box_stack_review_questions_skipped", f"{left} questions left out")] if left else []
    return {**given, "calls": calls[:stack_review.CALLS], "gaps": [*given["gaps"], *skipped]}


def prepare(manifest: Path, case: str) -> dict:
    """Freeze the inputs from the same verified scan. The caller checks coverage and the checkout pin."""
    record, facts, graph = stack_review._verified(manifest)
    physical = [m for m in graph["modules"] if m.get("provenance") in modules.PHYSICAL]
    paths = {m["id"]: m["paths"] for m in physical}
    units = {u["id"]: {
        "paths": paths[u["id"]], "technologies": sorted(u.get("technologies") or ()),
        "libraries": sorted({(lib.get("id") or "", lib["ecosystem"], lib["name"])
                             for lib in u.get("libraries") or ()}),
    } for u in record["units"] if u["id"] in paths}
    base = stack_review.build(record, facts, graph, stack_review.ON)
    requirements = technologies.requirements_of(facts)
    owned = {m["id"]: technologies.owned_files(m, physical, requirements) for m in physical}
    _, references, _ = engine_pass.indexed_dependencies(manifest)
    used = defaultdict(set)
    for row in references:
        if row.get("manager") and row.get("package"):
            used[_key(row["manager"], row["package"])].add((row["path"], row["source"]))

    original = stack_review._module_sites
    reached, entries = reach(manifest)
    roles, code = defaultdict(int), dict.fromkeys(("assigned", "omission", "withheld"), 0)

    def indexed(unit, signs, services, tests, images, known, pick=first, read=None):
        sites = original(unit, signs, services, tests, images, known)
        declared = defaultdict(list)
        for lib in unit.get("libraries") or ():
            declared[_key(lib["ecosystem"], lib.get("package_name") or lib["name"])].append(lib)
        for key in sorted(declared.keys() & used.keys()):
            libraries = declared[key]
            if len({lib["name"] for lib in libraries}) != 1:
                continue  # An indexed package cannot choose between local aliases.
            # Ask the production builder which candidate names this declaration, including catalogue aliases.
            candidates = original({"libraries": libraries}, (), (), (), {}, known).by
            if len(candidates) != 1:
                continue
            [candidate] = candidates
            places = {s["path"] for s in sites.of(candidate)}
            assigned = candidate in units[unit["id"]]["technologies"]
            if not (assigned and read) and (assigned or len(places) != 1):
                continue  # Leave existing questions and their evidence unchanged; D adds a use to an assigned one.
            uses = {(path, engine) for path, engine in used[key]
                    if path in owned[unit["id"]] and path not in places}
            for path, engine, how in pick(uses, reached) if uses else ():
                # The v1 schema has only stack and premap. Name the actual indexer in the visible fact.
                fact = f"Step 5 {engine} reference to {key[0]} package {stack_review._value(key[1]) or '?'}{how}"
                line = None
                if read:
                    seen = read(key, path)
                    code["withheld" if seen is None else "assigned" if assigned else "omission"] += 1
                    if seen:
                        line, fact = seen[0], f"{fact}; source:\n{seen[1]}"
                sites.add(candidate, ("indexed", candidate, path), "source", "stack", fact, path, line)
                if pick is by_role:
                    roles["test" if how == "; a test file" else "entry" if how else "neither"] += 1
        return sites

    with mock.patch.object(stack_review, "_module_sites", indexed):
        enriched = stack_review.build(record, facts, graph, stack_review.ON)
    with mock.patch.object(stack_review, "_module_sites", partial(indexed, pick=by_role)):
        by_reach = stack_review.build(record, facts, graph, stack_review.ON)
    with (reader(manifest) as read, mock.patch.object(stack_review, "CHARS", 10**9),
          mock.patch.object(stack_review, "_module_sites", partial(indexed, pick=one_use, read=read))):
        by_code = stack_review.build(record, facts, graph, stack_review.ON)
    return {"case": case, "commit": corpus.source(case)["commit"], "modules": units, "A": base, "B": enriched,
            "C": by_reach, "D": batches(by_code), "code": code, "reach": {"entries": entries, "files": len(reached), **roles}}


def test_indexed_questions_require_an_owned_use_and_an_unambiguous_declaration(tmp_path, monkeypatch):
    graph = {"modules": [
        {"id": "app", "provenance": "build", "kind": "python-package", "paths": ["."],
         "files": ["app.py", "other.py"], "manifests": ["pyproject.toml"]},
        {"id": "worker", "provenance": "build", "kind": "python-package", "paths": ["worker"],
         "files": ["worker/main.py"], "manifests": ["worker/pyproject.toml"]}]}

    def library(name, **more):
        return {"name": name, "ecosystem": "pypi", "path": "pyproject.toml", **more}

    record = {"units": [{"id": "app", "libraries": [
        library("cache", id="cache-service"), library("a_lib"), library("sibling"), library("same-file"),
        library("alias-a", package_name="ambiguous"), library("alias-b", package_name="ambiguous")]},
        {"id": "worker", "libraries": [library("cache", path="worker/pyproject.toml")]}]}
    refs = [{"manager": "pip", "package": package, "path": path, "source": "scip-python"}
            for package, path in [("cache", "other.py"), ("cache", "app.py"), ("A-lib", "app.py"),
                                  ("ambiguous", "app.py"), ("sibling", "worker/main.py"),
                                  ("same-file", "pyproject.toml")]]
    refs.append({"manager": "npm", "package": "sibling", "path": "app.py", "source": "scip-typescript"})
    monkeypatch.setattr(stack_review, "_verified", lambda _: (record, {"inputs_digest": "scan"}, graph))
    monkeypatch.setattr(engine_pass, "indexed_dependencies", lambda _: ({"packages": {}}, refs, False))
    monkeypatch.setattr(corpus, "source", lambda _: {"commit": "pin"})
    monkeypatch.setattr(flows, "cached_links", lambda *_: {"entries": [], "edges": []})
    monkeypatch.setattr(f"{__name__}.reader", lambda _: nullcontext(lambda *_: None))
    pair = json.loads(json.dumps(prepare(tmp_path / "manifest.sqlite", "shop")))
    assert pair["C"] == pair["B"] and pair["reach"] == {"entries": 0, "files": 0, "neither": 2}
    assert not pair["A"]["calls"] and pair["A"]["guidance"] == pair["B"]["guidance"]
    assert stack_review.TASK.accepts(pair["A"]) and stack_review.TASK.accepts(pair["B"])
    [call] = pair["B"]["calls"]
    assert call["module"] == "app"
    assert [(q["candidate"], q["component"]) for q in call["questions"]] == [
        ("cache-service", False), ("pypi:a_lib", True)]
    assert all(len(q["evidence"]) == 2 and q["issue"] == "omission" for q in call["questions"])

    engine = mock.Mock(NAME="offline", model="", DECODES=True)
    engine.run.return_value = {"state": "done", "text": json.dumps({"reviews": [
        {"question": q["id"], "scope": "application", "decision": "suggest", "evidence": q["evidence"]}
        for q in call["questions"]]})}
    result = delegated_tasks.run(stack_review.TASK, pair["B"], engine)
    assert result["state"] == "ran" and not result["gaps"]
    assert len(result["output"]["proposals"]) == 2
    sent = json.loads(engine.run.call_args.args[0]["prompt"])
    indexed = [s for s in sent["sites"] if s["kind"] == "source"]
    assert len(indexed) == 2 and all(s["path"] == "app.py" and "scip-python" in s["fact"] for s in indexed)


def test_uses_by_role_show_the_nearest_entry_a_test_and_no_claim_for_an_unreached_file(tmp_path, monkeypatch):
    graph = {"modules": [{"id": "app", "provenance": "build", "kind": "python-package", "paths": ["."],
                          "files": ["a_helper.py", "jobs/prune.py", "tests/test_prune.py", "views.py"],
                          "manifests": ["requirements-dev.txt"]}]}
    record = {"units": [{"id": "app", "libraries": [
        {"name": "client", "ecosystem": "pypi", "path": "requirements-dev.txt"}]}]}
    refs = [{"manager": "pip", "package": "client", "path": path, "source": "scip-python"}
            for path in graph["modules"][0]["files"]]
    links = {"entries": [{"symbol": "manage.py::main", "kind": "comando"},
                         {"symbol": "views.py::guess", "kind": "route", "confidence": "uncertain"}],
             "edges": [{"from": "manage.py::main", "to": "jobs/run.py::run", "type": "chiama"},
                       {"from": "jobs/run.py::run", "to": "jobs/prune.py::prune", "type": "chiama"},
                       {"from": "manage.py::main", "to": "a_helper.py::sort", "type": "chiama", "conflict": True},
                       {"from": "manage.py::main", "to": "views.py::page", "type": "legge"}]}
    monkeypatch.setattr(stack_review, "_verified", lambda _: (record, {"inputs_digest": "scan"}, graph))
    monkeypatch.setattr(engine_pass, "indexed_dependencies", lambda _: ({"packages": {}}, refs, False))
    monkeypatch.setattr(corpus, "source", lambda _: {"commit": "pin"})
    monkeypatch.setattr(flows, "cached_links", lambda *_: links)
    monkeypatch.setattr(f"{__name__}.reader", lambda _: nullcontext(lambda *_: None))
    data = json.loads(json.dumps(prepare(tmp_path / "manifest.sqlite", "shop")))
    assert data["reach"] == {"entries": 1, "files": 3, "entry": 1, "test": 1, "neither": 1}
    assert stack_review.TASK.accepts(data["C"])

    def shown(arm):
        [call] = data[arm]["calls"]
        return [(s["path"], s["fact"].partition("client")[2]) for s in call["sites"] if s["kind"] == "source"]

    assert shown("B") == [("a_helper.py", "")]
    # An uncertain entry and an uncertain or non-call edge reach nothing: a_helper.py and views.py get no claim.
    assert shown("C") == [("a_helper.py", ""),
                          ("jobs/prune.py", "; entry point comando manage.py::main reaches this file in 2 calls"),
                          ("tests/test_prune.py", "; a test file")]


def test_code_shows_the_first_use_and_the_first_inside_a_declaration_with_secrets_masked():
    token = "ghp_" + "a1B2" * 9
    text = "\n".join(["import client", "", f"TOKEN = '{token}'", *(f"x{n} = {n}" for n in range(4, 20)),
                      "def prune():", "    client.delete()"])
    line, shown = excerpt(text, [(21, True), (1, False)])
    assert line == 1 and token not in shown
    assert [row.split(":")[0] for row in shown.split("\n")] == ["1", "3", "4", "18", "19", "20", "21"]
    assert excerpt(text, []) is None and excerpt(text, [(22, True)]) is None
    with mock.patch.object(delegated_tasks, "_masked", return_value=None):
        assert excerpt(text, [(1, False)]) is None


def test_the_reader_joins_the_edge_store_with_the_text_of_the_snapshot(tmp_path):
    from daodan.core import snapshot

    project, manifest = tmp_path / "shop", tmp_path / "out" / "manifest.sqlite"
    project.mkdir()
    (project / "prune.py").write_text("from minio import Minio\n\n\ndef prune():\n    Minio()\n", encoding="utf-8")
    snapshot.read_project(project, manifest)
    with snapshot_store.open_snapshot(manifest) as store:
        binding = {"schema": edge_store.EDGE_SCHEMA, "manifest_digest": snapshot_store.logical_digest(store),
                   "parser_fingerprint": store.metadata.get("parser_fingerprint"),
                   "resolver_version": semantic_store.RESOLVER_VERSION}
        with semantic_store.semantic_reader(store) as db:
            [(ident, line, caller)] = db.execute(
                "SELECT id,l0,caller FROM sem_references WHERE kind='call'").fetchall()
    edge = {"file": "prune.py", "language": "python", "kind": "call", "caller": caller, "l0": line,
            "c0": 0, "verdict": "external", "target_id": None, "symbol": "minio", "resolver": "scip-python",
            "confidence": "resolved", "payload": {},
            "external": {"manager": "pip", "package": "minio", "version": "7"}}
    edge_store.write_edge_store(edge_store.default_edge_store(manifest), [
        {**edge, "reference_id": ident},
        {**edge, "reference_id": ident, "l0": 1, "confidence": "uncertain"}], binding)
    with reader(manifest) as read:
        assert read(_key("pypi", "minio"), "prune.py") == (
            5, "4: def prune():\n5:     Minio()")


def test_code_reaches_an_assigned_technology_and_prefers_a_file_outside_the_tests(tmp_path, monkeypatch):
    graph = {"modules": [{"id": "app", "provenance": "build", "kind": "node-package", "paths": ["."],
                          "files": ["a.test.ts", "main.ts"], "manifests": ["package.json"]}]}
    record = {"units": [{"id": "app", "technologies": ["react"],
                         "technology_evidence": {"react": {"path": "package.json", "line": 4}},
                         "libraries": [{"id": "react", "name": "react", "ecosystem": "npm", "path": "package.json",
                                        "line": 4, "group": "devDependencies"},
                                       *({"name": f"lib{n}", "ecosystem": "npm", "path": "package.json",
                                          "line": 5 + n} for n in range(BATCH))]}]}
    refs = [{"manager": "npm", "package": package, "path": path, "source": "scip-typescript"}
            for package in ("react", *(f"lib{n}" for n in range(BATCH))) for path in graph["modules"][0]["files"]]
    monkeypatch.setattr(stack_review, "_verified", lambda _: (record, {"inputs_digest": "scan"}, graph))
    monkeypatch.setattr(engine_pass, "indexed_dependencies", lambda _: ({"packages": {}}, refs, False))
    monkeypatch.setattr(corpus, "source", lambda _: {"commit": "pin"})
    monkeypatch.setattr(flows, "cached_links", lambda *_: {"entries": [], "edges": []})
    monkeypatch.setattr(f"{__name__}.reader", lambda _: nullcontext(lambda key, path: (2, f"2: use {key[1]}")))
    data = json.loads(json.dumps(prepare(tmp_path / "manifest.sqlite", "shop")))
    assert stack_review.TASK.accepts(data["D"]) and data["code"] == {"assigned": 1, "omission": BATCH, "withheld": 0}
    assert [len(call["questions"]) for call in data["D"]["calls"]] == [BATCH, 1]

    def asked(arm):
        return {(c["module"], q["candidate"], q["issue"]) for c in data[arm]["calls"] for q in c["questions"]}

    assert asked("B") == asked("D")
    [react] = [s for s in data["D"]["calls"][0]["sites"] if "package react" in s["fact"] and s["kind"] == "source"]
    assert (react["path"], react["line"]) == ("main.ts", 2) and react["fact"].endswith("source:\n2: use react")
    assert not any("package react" in s["fact"] and s["kind"] == "source"
                   for c in data["B"]["calls"] for s in c["sites"])
