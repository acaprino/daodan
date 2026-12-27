"""Pair the current stack review with one indexed use per unassigned candidate seen in a single file."""
from collections import defaultdict
import json
from pathlib import Path
from unittest import mock

import corpus
from daodan.core import delegated_tasks, ecosystems, engine_pass, modules, technologies
from daodan.core.delegated_tasks import stack_review


def _key(manager: str, package: str) -> tuple[str, str]:
    eco = ecosystems.canonical(manager)
    return eco, ecosystems.key(eco, package)


def prepare(manifest: Path, case: str) -> dict:
    """Freeze both inputs from the same verified scan. The caller checks coverage and the checkout pin."""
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

    def indexed(unit, signs, services, tests, images, known):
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
            if candidate in units[unit["id"]]["technologies"] or len(places) != 1:
                continue  # Leave existing questions and their evidence unchanged.
            hit = min(((path, engine) for path, engine in used[key]
                       if path in owned[unit["id"]] and path not in places), default=None)
            if hit:
                path, engine = hit
                # The v1 schema has only stack and premap. Name the actual indexer in the visible fact.
                fact = f"Step 5 {engine} reference to {key[0]} package {stack_review._value(key[1]) or '?'}"
                sites.add(candidate, ("indexed", candidate, path), "source", "stack", fact, path, None)
        return sites

    with mock.patch.object(stack_review, "_module_sites", indexed):
        enriched = stack_review.build(record, facts, graph, stack_review.ON)
    return {"case": case, "commit": corpus.source(case)["commit"], "modules": units, "A": base, "B": enriched}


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
    pair = json.loads(json.dumps(prepare(tmp_path / "manifest.sqlite", "shop")))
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
