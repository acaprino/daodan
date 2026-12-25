"""Score runs of Step 4 (`discovery.py` results) against the reference corpus, and write the report.

The expected structure of a case is its `examples/<case>/graph.json`, written from the source at the pinned commit
without Daodan (docs/reference/reference-corpus.md): its `modules` are the build units, and the internal dependencies
are its `module_edges` of a build kind whose citation is a build file. Step 4 writes no `imports` or `calls`, so an
edge the reference took from code (`via: imports`, a client call) is not asked of it.

A detected build unit matches an expected one when both have the same folder and the same ecosystem family
(`module_taxonomy.ecosystem_family`); among several, the one with the same manifest, then the same name, wins. A
file's expected owner is the expected unit whose folder holds it at the most specific path (docs/concepts/modules.md,
«File membership»), its detected owner the module whose `files` list it.

    uv run python benchmarks/module-discovery/compare.py --results <folder> [--out <folder>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import posixpath
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests" / "references"))
from daodan.core.module_taxonomy import ecosystem_family, norm_root  # noqa: E402
from real_references import _lookup_ref, _unit_lookup  # noqa: E402  (the corpus's own resolution of an edge's ends)

# The reference's build edge kinds (module_taxonomy.MODULE_EDGE_KINDS) and Step 4's, by the relation they state.
REFERENCE_EDGES = {"workspace-member": "member", "dependency": "depends", "dev-dependency": "depends",
                   "build-dependency": "depends", "project-reference": "depends"}
DAODAN_EDGES = {"contains": "member", "declares": "depends"}
# Files that declare a build relation besides each unit's own manifest: the manifests of "The build unit" in
# docs/concepts/modules.md, with the workspace files beside them. A file name is text without a grammar, so a set of
# names is enough here (AGENTS.md: expressions on file names are allowed).
BUILD_FILES = {"package.json", "pnpm-workspace.yaml", "lerna.json", "nx.json", "workspace.json", "project.json",
               "angular.json", "turbo.json", "deno.json", "deno.jsonc", "pyproject.toml", "setup.py", "setup.cfg",
               "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
               "libs.versions.toml", "build.sbt", "Cargo.toml", "go.mod", "go.work", "build.zig.zon", "Package.swift",
               "mix.exs", "composer.json", "Gemfile", "pubspec.yaml", "melos.yaml", "CMakeLists.txt", "deps.edn",
               "stack.yaml", "Project.toml", "dune-project", "buf.yaml", "plugin.toml"}
BUILD_SUFFIXES = (".csproj", ".fsproj", ".vbproj", ".vcxproj", ".vcproj", ".sln", ".slnx", ".gemspec", ".gradle",
                  ".gradle.kts", ".cabal", ".tf", ".tf.json")
SAMPLES = 3  # paths shown per misassigned owner pair


def daodan_families() -> set[str]:
    """The ecosystem families whose manifests Step 4 claims as build units: its readers' and its models' (Daodan's
    declared scope, read from its code; a reference unit of another family is counted apart, not hidden)."""
    from daodan.core import build_units, module_derive
    claimed = [*build_units.ECOSYSTEMS, *module_derive.PREMAP_KIND_ECOSYSTEM.values()]
    return {ecosystem_family(one) for one in claimed} - {"daodan"}


@dataclass(frozen=True)
class Unit:
    key: str
    name: str | None
    root: str
    family: str
    manifest: str


@dataclass(frozen=True)
class Detected:
    id: str
    name: str | None
    root: str
    families: frozenset[str]
    manifests: tuple[str, ...]
    files: tuple[str, ...]
    build: bool
    named: bool


def _is_build_file(path: str, manifests: set[str]) -> bool:
    name = posixpath.basename(path)
    return path in manifests or name in BUILD_FILES or name.endswith(BUILD_SUFFIXES)


def _cited(edge: dict) -> list[str]:
    """The files an edge cites, from `at` and `declared_in` (each a `path[:line]` or a list of them)."""
    places = []
    for field in ("at", "declared_in"):
        value = edge.get(field)
        for one in [value] if isinstance(value, str) else value or ():
            places.append(one.split("#")[0].rsplit(":", 1)[0] if ":" in one else one.split("#")[0])
    return places


def reference(graph: dict) -> tuple[list[Unit], set[tuple[str, str, str]], int]:
    """The expected units, the expected build edges `(from, to, relation)` by unit key, and how many edges of a
    build kind were left out because the reference cites code for them."""
    modules = graph["modules"]
    by_key, ref_to_key, _, _ = _unit_lookup(modules)
    units = [Unit(key, module.get("name"), norm_root(module.get("root")), ecosystem_family(module.get("tool")) or "",
                  module.get("manifest") or "") for key, module in by_key.items()]
    manifests = {unit.manifest for unit in units}
    edges, from_code = set(), 0
    for edge in graph.get("module_edges") or ():
        relation = REFERENCE_EDGES.get(edge.get("kind"))
        if relation is None:
            continue
        if not any(_is_build_file(place, manifests) for place in _cited(edge)):
            from_code += 1
            continue
        ends = _lookup_ref(edge.get("from"), ref_to_key), _lookup_ref(edge.get("to"), ref_to_key)
        if None not in ends and ends[0] != ends[1]:
            edges.add((ends[0], ends[1], relation))
    return units, edges, from_code


def _families(module: dict) -> frozenset[str]:
    found = {ecosystem_family(one) for one in module.get("ecosystems") or ()}
    if not found and module.get("kind"):  # a unit whose ecosystem is only in its kind (`maven-module`)
        found = {ecosystem_family(part.split("-")[0]) for part in module["kind"].split("+")}
    return frozenset(found - {None})


def detected(result: dict) -> tuple[list[Detected], list[tuple[str, str, str]]]:
    modules = [Detected(one["id"], one.get("name"), norm_root(one.get("root")), _families(one),
                        tuple(one.get("manifests") or ()), tuple(one.get("files") or ()),
                        one.get("provenance") == "build", bool(one.get("named"))) for one in result["modules"]]
    return modules, [tuple(edge) for edge in result.get("edges") or ()]


def match(units: list[Unit], found: list[Detected]) -> tuple[dict[str, str], list[str], list[str]]:
    """`{expected key: detected id}`, the duplicates (a second detected unit for one expected unit, or the same
    folder, family, name and manifests twice) and the detected units the reference does not have."""
    builds = [one for one in found if one.build]
    pairs = []
    for unit in units:
        for one in builds:
            if one.root == unit.root and unit.family in one.families:
                score = 2 * (unit.manifest in one.manifests) + (unit.name is not None and unit.name == one.name)
                pairs.append((-score, unit.key, one.id))
    matched: dict[str, str] = {}
    taken: set[str] = set()
    for _, key, ident in sorted(pairs):
        if key not in matched and ident not in taken:
            matched[key], taken = ident, taken | {ident}
    candidates = {ident for _, key, ident in pairs if key in matched}
    seen: dict[tuple, str] = {}
    duplicates, extras = [], []
    for one in sorted(builds, key=lambda d: d.id):
        if one.id in taken:
            seen.setdefault((one.root, one.families, one.name, one.manifests), one.id)
            continue
        if one.id in candidates or (one.root, one.families, one.name, one.manifests) in seen:
            duplicates.append(one.id)
        else:
            extras.append(one.id)
            seen.setdefault((one.root, one.families, one.name, one.manifests), one.id)
    return matched, duplicates, extras


def ownership(units: list[Unit], found: list[Detected], matched: dict[str, str], scope: set[str],
              *, samples: int | None = SAMPLES) -> dict:
    """Each file of the detected modules against the expected unit that holds it most specifically; a wrong file
    whose expected units are all of a family outside Step 4's scope is marked so."""
    by_id = {one.id: one for one in found}
    family = {unit.key: unit.family for unit in units}
    back = {ident: key for key, ident in matched.items()}
    by_root: dict[str, set[str]] = defaultdict(set)
    for unit in units:
        by_root[unit.root].add(unit.key)
    owners: dict[str, set[str]] = defaultdict(set)
    for one in found:
        for path in one.files:
            owners[path].add(one.id)
    wrong: dict[tuple[str, str, bool], list[str]] = defaultdict(list)
    correct = shared = 0
    for path, idents in owners.items():
        folder, expected = path, set()
        while True:
            if folder in by_root:
                expected = set(by_root[folder])
                break
            if folder == ".":
                break
            folder = posixpath.dirname(folder) or "."
        shared += len(idents) > 1
        got = {back.get(ident) or (f"+{by_id[ident].root}" if by_id[ident].build else "(virtual)")
               for ident in idents}
        if (expected & got) or (not expected and got == {"(virtual)"}):
            correct += 1
        else:
            inside = not expected or any(family[key] in scope for key in expected)
            wrong[(" | ".join(sorted(expected)) or "(no unit)", " | ".join(sorted(got)), inside)].append(path)
    return {"files": len(owners), "correct": correct, "shared": shared,
            "wrong": [{"expected": exp, "detected": got, "in_scope": inside, "count": len(paths),
                       "sample": sorted(paths)[:samples]}
                      for (exp, got, inside), paths in sorted(wrong.items(), key=lambda item: (-len(item[1]), item[0]))]}


def edge_score(units: list[Unit], expected: set, found: list[Detected], edges: list, matched: dict) -> dict:
    back = {ident: key for key, ident in matched.items()}
    roots = {one.id: one.root for one in found}
    got, extra_ends = set(), []
    for kind, source, target in edges:
        relation = DAODAN_EDGES[kind]
        ends = back.get(source), back.get(target)
        if None in ends:
            extra_ends.append(f"{kind} {source} ({roots.get(source, '?')}) -> {target} ({roots.get(target, '?')})")
        else:
            got.add((ends[0], ends[1], relation))
    present = set(matched)
    hit = expected & got
    missing = sorted(expected - got)
    pairs = {(a, b) for a, b, _ in got}
    expected_pairs = {(a, b) for a, b, _ in expected}
    return {"expected": len(expected), "detected": len(got) + len(extra_ends), "correct": len(hit),
            "missing_ends_found": [list(e) for e in missing if e[0] in present and e[1] in present],
            "missing_end_absent": [list(e) for e in missing if e[0] not in present or e[1] not in present],
            "extra_other_relation": [list(e) for e in sorted(got - expected) if (e[0], e[1]) in expected_pairs],
            "extra": [list(e) for e in sorted(got - expected) if (e[0], e[1]) not in expected_pairs],
            "extra_unexpected_end": sorted(extra_ends), "detected_pairs": len(pairs)}


def _ratio(part: int, whole: int) -> float | None:
    return round(part / whole, 3) if whole else None


def gaps_at(result: dict, unit: Unit) -> list[str]:
    """The pre-map and module gaps that name the unit's manifest or folder: why a missing unit is missing."""
    said = []
    for gap in [*result.get("premap", {}).get("gaps", ()), *result.get("module_gaps", ())]:
        where = gap.get("path") or gap.get("unit") or ""
        if where and (where == unit.manifest or where == unit.root or posixpath.dirname(where) == unit.root):
            text = " ".join(str(gap.get("cause") or gap.get("detail") or "").split())  # one line in a table
            said.append(f"{gap['kind']}: {text}"[:200])
    return sorted(set(said))


def score(graph: dict, result: dict, scope: set[str]) -> dict:
    """One run against its case: units, files and edges, with every deviation named."""
    units, expected_edges, from_code = reference(graph)
    found, edges = detected(result)
    matched, duplicates, extras = match(units, found)
    by_key = {unit.key: unit for unit in units}
    by_id = {one.id: one for one in found}
    missing = [unit for unit in units if unit.key not in matched]
    in_scope = [unit for unit in units if unit.family in scope]
    renamed = [{"unit": key, "expected": by_key[key].name, "detected": by_id[ident].name}
               for key, ident in sorted(matched.items())
               if by_key[key].name is not None and by_key[key].name != by_id[ident].name]
    files = ownership(units, found, matched, scope)
    links = edge_score(units, expected_edges, found, edges, matched)
    builds = sum(one.build for one in found)
    return {
        "units": {"expected": len(units), "detected": builds, "correct": len(matched),
                  "missing": len(missing), "extra": len(extras), "duplicate": len(duplicates),
                  "precision": _ratio(len(matched), builds), "recall": _ratio(len(matched), len(units)),
                  "expected_in_scope": len(in_scope),
                  "recall_in_scope": _ratio(sum(unit.key in matched for unit in in_scope), len(in_scope)),
                  "virtual": sorted(one.root for one in found if not one.build)},
        "files": {**{k: v for k, v in files.items() if k != "wrong"},
                  "wrong": sum(row["count"] for row in files["wrong"]),
                  "wrong_outside_scope": sum(row["count"] for row in files["wrong"] if not row["in_scope"]),
                  "accuracy": _ratio(files["correct"], files["files"])},
        "edges": {"expected": links["expected"], "detected": links["detected"], "correct": links["correct"],
                  "from_code_not_asked": from_code,
                  "precision": _ratio(links["correct"], links["detected"]),
                  "recall": _ratio(links["correct"], links["expected"]),
                  "recall_ends_found": _ratio(links["correct"],
                                              links["correct"] + len(links["missing_ends_found"]))},
        "deviations": {
            "missing": [{"unit": unit.key, "root": unit.root, "family": unit.family, "manifest": unit.manifest,
                         "in_scope": unit.family in scope, "gaps": gaps_at(result, unit)} for unit in missing],
            "extra": [{"root": by_id[i].root, "name": by_id[i].name, "families": sorted(by_id[i].families),
                       "manifests": list(by_id[i].manifests)} for i in extras],
            "duplicate": [{"root": by_id[i].root, "name": by_id[i].name, "families": sorted(by_id[i].families),
                           "manifests": list(by_id[i].manifests)} for i in duplicates],
            "renamed": renamed,
            "files": files["wrong"],
            "edges_missing_ends_found": links["missing_ends_found"],
            "edges_missing_end_absent": links["missing_end_absent"],
            "edges_other_relation": links["extra_other_relation"],
            "edges_extra": links["extra"], "edges_extra_unexpected_end": links["extra_unexpected_end"]},
    }


def signature(result: dict) -> dict[str, str]:
    """Digests of what a run found, by folder and never by id (an unnamed unit takes its folder's name, and the
    checkout folder differs between machines): equal digests in two runs mean the same units, the same owner for
    every file and the same edges."""
    found, edges = detected(result)
    key = {one.id: (one.root, sorted(one.families), one.build) for one in found}
    parts = {"units": sorted((one.root, sorted(one.families), one.name if one.named else "", list(one.manifests),
                              one.build) for one in found),
             "files": sorted((path, key[one.id]) for one in found for path in one.files),
             "edges": sorted((kind, key.get(s), key.get(t)) for kind, s, t in edges)}
    return {name: hashlib.sha256(json.dumps(value, default=str).encode()).hexdigest()[:16]
            for name, value in parts.items()}


def _rows(results: Path) -> dict[str, dict[str, list[dict]]]:
    """`{mode: {case: [run rows in run order]}}` from the `<mode>/<case>-<run>.json` files of `results`."""
    found: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for path in sorted(results.glob("*/*.json")):
        row = json.loads(path.read_text(encoding="utf-8"))
        found[row["mode"]][row["case"]].append(row)
    return {mode: {case: sorted(rows, key=lambda r: r["run"]) for case, rows in cases.items()}
            for mode, cases in found.items()}


def _merged(scored: list[dict]) -> dict[str, list[dict]]:
    """Every deviation of the runs once, with the number of runs that had it."""
    merged: dict[str, Counter] = defaultdict(Counter)
    for one in scored:
        for kind, items in one["deviations"].items():
            for item in {json.dumps(item, sort_keys=True) for item in items}:  # once per run
                merged[kind][item] += 1
    def entry(item: str, count: int) -> dict:
        value = json.loads(item)
        return {**value, "runs": count} if isinstance(value, dict) else {"item": value, "runs": count}

    return {kind: [entry(item, count) for item, count in sorted(counts.items())] for kind, counts in merged.items()}


def case_report(graph: dict, rows: list[dict], scope: set[str]) -> dict:
    runs, scored, signatures = [], [], []
    for row in rows:
        entry = {"run": row["run"], "state": row["state"], "seconds": row.get("seconds"),
                 "vm_seconds": row.get("vm_seconds"), "daodan": row.get("daodan")}
        if row["state"] != "ran":
            runs.append({**entry, "cause": row.get("cause") or row.get("failed")})
            continue
        one = score(graph, row, scope)
        scored.append(one)
        signatures.append(signature(row))
        sources = row.get("premap", {}).get("sources", {})
        counts = {kind: len(items) for kind, items in one["deviations"].items() if kind != "files"}
        counts["missing_in_scope"] = sum(item["in_scope"] for item in one["deviations"]["missing"])
        runs.append({**entry, **{part: one[part] for part in ("units", "files", "edges")},
                     "deviation_counts": counts, "signature": signatures[-1],
                     "sources_not_ran": sorted(f"{name}: {state['state']}" for name, state in sources.items()
                                               if state["state"] not in ("ran", "not_needed")),
                     "network": row.get("network", [])})
    differing = sorted({part for sig in signatures for part in sig if sig[part] != signatures[0][part]})
    return {"runs": runs, "deviations": _merged(scored),
            "repeatability": {"runs": len(rows), "ran": len(scored),
                              "identical": len(scored) > 1 and not differing, "differing": differing}}


def _sum(cases: dict, part: str, field: str) -> int:
    return sum(run[part][field] for case in cases.values() for run in case["runs"] if run["state"] == "ran")


def totals(cases: dict) -> dict:
    """Micro sums over every run that ran: each run of each case weighs the same."""
    units = {field: _sum(cases, "units", field) for field in
             ("expected", "detected", "correct", "missing", "extra", "duplicate")}
    files = {field: _sum(cases, "files", field) for field in ("files", "correct", "wrong")}
    edges = {field: _sum(cases, "edges", field) for field in ("expected", "detected", "correct")}
    return {"runs": sum(case["repeatability"]["ran"] for case in cases.values()),
            "units": {**units, "precision": _ratio(units["correct"], units["detected"]),
                      "recall": _ratio(units["correct"], units["expected"])},
            "files": {**files, "accuracy": _ratio(files["correct"], files["files"])},
            "edges": {**edges, "precision": _ratio(edges["correct"], edges["detected"]),
                      "recall": _ratio(edges["correct"], edges["expected"])}}


def report(results: Path, *, rows: dict[str, dict[str, list[dict]]] | None = None) -> dict:
    listed = {one["case"]: one["groups"] for one in
              json.loads((HERE / "cases.json").read_text(encoding="utf-8"))["cases"]}
    scope = daodan_families()
    out: dict = {"scope_families": sorted(scope), "modes": {}}
    for mode, cases in (_rows(results) if rows is None else rows).items():
        done = {}
        for case, rows in sorted(cases.items()):
            graph = json.loads((REPO / "examples" / case / "graph.json").read_text(encoding="utf-8"))
            done[case] = {"groups": listed.get(case, []), "commit": rows[0]["commit"],
                          **case_report(graph, rows, scope)}
        groups = sorted({group for case in done.values() for group in case["groups"]})
        out["modes"][mode] = {"cases": done, "totals": totals(done),
                              "groups": {group: totals({k: v for k, v in done.items() if group in v["groups"]})
                                         for group in groups}}
    return out


def _pct(value: float | None) -> str:
    return "–" if value is None else f"{100 * value:.0f}%"


def _spread(case: dict, part: str, field: str) -> str:
    values = [run[part][field] for run in case["runs"] if run["state"] == "ran" and run[part][field] is not None]
    if not values:
        return "–"
    low, high = min(values), max(values)
    return _pct(low) if low == high else f"{_pct(low)}–{_pct(high)}"


def markdown(data: dict) -> str:
    lines = []
    for mode, block in data["modes"].items():
        lines += [f"## Mode `{mode}`", "",
                  "| Case | Runs | Units exp / det | Correct | Missing | Extra | Dup. | Unit P | Unit R | R in scope "
                  "| File acc. | Edges exp / det | Edge P | Edge R | Edge R, ends found | Identical runs |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for case, one in block["cases"].items():
            ran = [run for run in one["runs"] if run["state"] == "ran"]
            rep = one["repeatability"]
            if not ran:
                lines.append(f"| {case} | 0/{rep['runs']} | " + " | ".join(["–"] * 13) + " | – |")
                continue
            first = ran[0]
            u, e = first["units"], first["edges"]
            same = "yes" if rep["identical"] else ("–" if rep["ran"] < 2 else "no: " + ", ".join(rep["differing"]))
            lines.append(
                f"| {case} | {rep['ran']}/{rep['runs']} | {u['expected']} / {u['detected']} | {u['correct']} | "
                f"{u['missing']} | {u['extra']} | {u['duplicate']} | {_spread(one, 'units', 'precision')} | "
                f"{_spread(one, 'units', 'recall')} | {_spread(one, 'units', 'recall_in_scope')} | "
                f"{_spread(one, 'files', 'accuracy')} | {e['expected']} / {e['detected']} | "
                f"{_spread(one, 'edges', 'precision')} | {_spread(one, 'edges', 'recall')} | "
                f"{_spread(one, 'edges', 'recall_ends_found')} | {same} |")
        lines += ["", "| Group | Runs | Unit P | Unit R | File acc. | Edge P | Edge R |", "|---|---|---|---|---|---|---|"]
        for group, total in [("all", block["totals"]), *block["groups"].items()]:
            lines.append(f"| {group} | {total['runs']} | {_pct(total['units']['precision'])} | "
                         f"{_pct(total['units']['recall'])} | {_pct(total['files']['accuracy'])} | "
                         f"{_pct(total['edges']['precision'])} | {_pct(total['edges']['recall'])} |")
        lines += ["", f"### Deviation matrix, mode `{mode}`", "",
                  "Counts of one run (the first that ran; the table above says whether the runs agree).", "",
                  "| Case | Units missing, in scope | Units missing, outside | Units extra | Duplicates "
                  "| Files wrong, in scope | Files wrong, outside "
                  "| Edges missing, units found | Edges missing, a unit missing | Other relation | Edges extra "
                  "| Edges to an extra unit | Renamed |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for case, one in block["cases"].items():
            ran = [run for run in one["runs"] if run["state"] == "ran"]
            if not ran:
                continue
            c, files = ran[0]["deviation_counts"], ran[0]["files"]
            outside = files.get("wrong_outside_scope", 0)
            lines.append(f"| {case} | {c['missing_in_scope']} | {c['missing'] - c['missing_in_scope']} | {c['extra']} | "
                         f"{c['duplicate']} | {files['wrong'] - outside} | {outside} | {c['edges_missing_ends_found']} | "
                         f"{c['edges_missing_end_absent']} | {c['edges_other_relation']} | {c['edges_extra']} | "
                         f"{c['edges_extra_unexpected_end']} | {c['renamed']} |")
        lines += ["", f"### Deviations, mode `{mode}`", "",
                  "Each row is one deviation; `runs` is how many runs of the case had it.", ""]
        for case, one in block["cases"].items():
            dev = one["deviations"]
            lines += [f"#### {case}", ""]
            for run in one["runs"]:
                if run["state"] != "ran":
                    lines.append(f"- run {run['run']}: **{run['state']}**: {str(run.get('cause'))[:300]}")
            for item in dev.get("missing", ()):
                why = "; ".join(item["gaps"]) or "no gap names it"
                scope = "" if item["in_scope"] else " (family outside Step 4's scope)"
                lines.append(f"- missing unit `{item['unit']}` at `{item['root']}` ({item['family']}, "
                             f"`{item['manifest']}`){scope}, runs {item['runs']}: {why}")
            for kind in ("extra", "duplicate"):
                for item in dev.get(kind, ()):
                    lines.append(f"- {kind} unit at `{item['root']}` named `{item['name']}` "
                                 f"({', '.join(item['families']) or 'no family'}; "
                                 f"{', '.join(item['manifests']) or 'no manifest'}), runs {item['runs']}")
            for item in dev.get("renamed", ()):
                lines.append(f"- name of `{item['unit']}`: expected `{item['expected']}`, detected "
                             f"`{item['detected']}`, runs {item['runs']}")
            for item in dev.get("files", ()):
                scope = "" if item.get("in_scope", True) else " (expected unit outside Step 4's scope)"
                lines.append(f"- {item['count']} files of `{item['expected']}` owned by `{item['detected']}`{scope}, "
                             f"runs {item['runs']} (e.g. {', '.join(item['sample'])})")
            labels = {"edges_missing_ends_found": "missing edge, both units found",
                      "edges_missing_end_absent": "missing edge, a unit missing",
                      "edges_other_relation": "edge with the other relation",
                      "edges_extra": "edge the reference does not have"}
            for kind, label in labels.items():
                for item in dev.get(kind, ()):
                    source, target, relation = item["item"]
                    lines.append(f"- {label}: `{source}` → `{target}` ({relation}), runs {item['runs']}")
            for item in dev.get("edges_extra_unexpected_end", ()):
                lines.append(f"- edge to a unit the reference does not have: `{item['item']}`, runs {item['runs']}")
            lines.append("")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, required=True, help="the folder of run.py or modal_discovery.py")
    parser.add_argument("--out", type=Path, help="where report.json and report.md go; default: --results")
    args = parser.parse_args()
    data = report(args.results)
    out = args.out or args.results
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n",
                                     encoding="utf-8")
    (out / "report.md").write_text(markdown(data), encoding="utf-8")
    for mode, block in data["modes"].items():
        print(mode, json.dumps(block["totals"]), flush=True)


if __name__ == "__main__":
    main()
