"""D03. Read pinned Git objects and frozen observations only. Never load a project or run a detector."""
import argparse
import csv
import gzip
import io
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

import tree_sitter_language_pack as pack
from tree_sitter import Query, QueryCursor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = "4b2384202d86de08d56bbcbabdae7ec4b19bf5ab"
OLD = "3e5513e9d43836af1997fa17a81bd8787339b722"
MODEL = "tests/fixtures/benchmarks/project-model/"
RULES = "stack-analyzer/src/rules/"
REVIEW = "benchmarks/stack-review/"
FIELDS = {"detect", "dependencies", "hosts", "dotenv", "files", "extensions", "pythonImports"}
REGISTRIES = {
    "npm": "https://www.npmjs.com/package/", "pypi": "https://pypi.org/project/",
    "cargo": "https://crates.io/crates/", "nuget": "https://www.nuget.org/packages/",
    "go": "https://pkg.go.dev/", "packagist": "https://packagist.org/packages/",
    "hex": "https://hex.pm/packages/", "rubygems": "https://rubygems.org/gems/",
    "dart": "https://pub.dev/packages/",
}


def objects(revision: str, *paths: str) -> dict[str, bytes]:
    """cat-file reads the original bytes even in a checkout with CRLF or concurrent edits."""
    def git(*args: str, data: bytes = b"") -> bytes:
        return subprocess.run(["git", *args], input=data, capture_output=True, check=True,
                              timeout=120, cwd=ROOT).stdout

    blobs = {}
    for line in git("ls-tree", "-r", revision, "--", *paths).decode().splitlines():
        meta, name = line.split("\t", 1)
        if name.startswith("examples/") and Path(name).name not in {
            "graph.json", "system.json", "expected.json", "source.json"
        }:
            continue
        if revision == OLD and not name.endswith("/source.json"):
            continue
        if name.startswith(RULES) and (not name.endswith(".ts") or name.endswith(".test.ts")
                                       and not name.endswith("/quality.test.ts")):
            continue
        blobs[name] = meta.split()[-1]
    stream = io.BytesIO(git("cat-file", "--batch", data="".join(v + "\n" for v in blobs.values()).encode()))
    result = {}
    for path in blobs:
        length = int(stream.readline().split()[2])
        result[path] = stream.read(length)
        stream.read(1)
    return result


def catalogue(files: dict) -> tuple[dict, dict, dict]:
    # The CLI catalogue omits detect callbacks. Tree-sitter queries retain those and the registration site.
    ts = pack.get_parser("typescript")
    py = pack.get_parser("python")
    register = Query(ts.language, '(call_expression function: (identifier) @f arguments: '
                     '(arguments (object) @rule) (#eq? @f "register"))')
    pairs = Query(ts.language, '(object (pair key: (property_identifier) @key value: (_) @value)) @obj')
    deps = Query(ts.language, '(object (pair key: (property_identifier) @type value: (string '
                 '(string_fragment) @eco)) (pair key: (property_identifier) @key value: (string '
                 '(string_fragment) @package)) (#eq? @type "type") (#eq? @key "name"))')
    suffixes = Query(ts.language, '(array (string (string_fragment) @suffix))')
    formats = json.loads(files["daodan/formats/data/file-formats.json"])
    accepted = set(formats["documents"] + formats["presentation"])
    for language in formats["languages"].values():
        accepted.update(language["extensions"])
    for items in formats["stack_sources"].values():
        accepted.update(items)
    groups = Query(ts.language, '(variable_declarator name: (identifier) @group value: '
                   '(array (string (string_fragment) @id)))')
    exceptions = {}
    for _, match in QueryCursor(groups).matches(ts.parse(files[RULES + "quality.test.ts"]).root_node):
        group = match["group"][0].text.decode()
        if group in {"sharedReaderIds", "parentIds", "catalogueOnly"}:
            exceptions[match["id"][0].text.decode()] = group
    rules = {}
    literals = defaultdict(set)
    for path, data in files.items():
        if not path.startswith(RULES) or path.endswith(".test.ts"):
            continue
        root = ts.parse(data).root_node
        if root.has_error:
            raise ValueError(path)
        for obj in QueryCursor(register).captures(root).get("rule", []):
            props = {m["key"][0].text.decode(): m["value"][0]
                     for _, m in QueryCursor(pairs).matches(obj) if m["obj"][0] == obj}
            tech = props["tech"].text.decode()[1:-1]
            fields = {k for k in FIELDS & props.keys() if props[k].type != "array" or props[k].named_child_count}
            kind = "mention_only" if fields and fields <= {"dotenv", "hosts"} else "direct"
            if tech in rules or bool(fields) == (tech in exceptions):
                raise ValueError(f"Review registration and quality.test.ts for {tech}")
            rules[tech] = {"kind": exceptions.get(tech, kind), "channels": sorted(fields),
                           "at": f"{path}:{obj.start_point.row + 1}"}
            if "extensions" in fields:
                nodes = QueryCursor(suffixes).captures(props["extensions"]).get("suffix", [])
                endings = {node.text.decode() for node in nodes}
                rules[tech]["extensions"] = sorted(endings)
                rules[tech]["outside_format_lists"] = sorted(endings - accepted)
            if "dependencies" in fields:
                for _, m in QueryCursor(deps).matches(props["dependencies"]):
                    package = m["package"][0].text.decode()
                    literals[package.casefold()].add((m["eco"][0].text.decode(), package, tech))
    readers = Query(py.language, '(assignment left: (identifier) @name right: (dictionary '
                    '(pair key: (string (string_content) @id) value: (string (string_content) @path))) '
                    '(#eq? @name "READERS"))')
    root = py.parse(files["daodan/core/registry_build.py"]).root_node
    return rules, literals, {m["id"][0].text.decode(): "daodan/core/" + m["path"][0].text.decode()
                             for _, m in QueryCursor(readers).matches(root)}


def history(files: dict, pins: dict) -> dict:
    """Only real fixtures at the same repository AND commit, regardless of folder renames."""
    old = objects(OLD, "benchmarks/project-model/fixtures")
    names = {(s["repo"], s["commit"]): case for case, s in pins.items()}
    records = json.loads(files[MODEL + "results/daodan_stack.json"])["fixtures"]
    observed = {}
    for path, raw in old.items():
        pin = json.loads(raw)
        case = names.get((pin["repo"], pin["commit"]))
        key = Path(path).parent.name
        if case and "ids" in records.get(key, {}):
            pins[case]["fixture_08"] = key
            observed[case] = set(records[key]["ids"])
    return observed


def references(files: dict, entries: dict, pins: dict, policy: dict) -> tuple[dict, dict, dict, dict]:
    aliases = policy["aliases"]
    contextual = policy.get("contextual_aliases", {})
    format_aliases = policy.get("format_aliases", {})
    non_formats = set(policy.get("non_format_candidates", ()))
    ids = {key.casefold(): key for key in entries}
    names = defaultdict(set)
    for key, entry in entries.items():
        names[entry["name"].casefold()].add(key)
    refs = defaultdict(lambda: defaultdict(dict))
    spellings = defaultdict(set)
    contexts = defaultdict(set)
    locators = defaultdict(dict)

    def add(raw: str, field: str, site: str, tool: str = "") -> None:
        if not raw:
            return
        label = raw.strip().casefold()
        key = raw if field in {"system", "external_id"} else aliases.get(label, ids.get(label))
        if not key and len(names[label]) == 1:
            key = next(iter(names[label]))
        if (mapped := contextual.get(label, {}).get(tool)) and mapped in entries:
            key = mapped
        key = key or "candidate:" + label
        if field in {"format", "language"}:
            if label in format_aliases:
                key = format_aliases[label]
            elif key.startswith("candidate:") and label not in non_formats:
                key = "format:" + label
        spellings[key].add(raw)
        if tool:
            contexts[key].add(tool)
        # One locator per project and facet. A module manifest locates its owner, not a declaration.
        refs[key][case].setdefault(field, site)

    for case in pins:
        stem = f"examples/{case}/"
        graph = json.loads(files[stem + "graph.json"])
        expected = json.loads(files[stem + "expected.json"])
        for module in graph["modules"]:
            tool, manifest = module["tool"], module["manifest"]
            add(tool, "tool", manifest)
            lock = module.get("lockfile")
            if lock and (owner := policy["lockfiles"].get(Path(lock).name)):
                locators[owner].setdefault(case, lock)
            for name in module["technologies"]:
                add(name, "module", manifest, tool)
            for name in module["languages"]:
                add(name, "language", manifest)
            for chain in module.get("toolchains", []):
                add(chain["tool"], "toolchain", chain["declared_in"])
        for item in graph["externals"]:
            paths = item.get("declared_in") or item.get("used_by") or []
            add(item.get("registry") or item.get("name"), "external_id" if item.get("registry") else "external",
                paths if isinstance(paths, str) else next(iter(paths), ""))
        for node in json.loads(files[stem + "system.json"])["nodes"]:
            if node.get("registry"):
                add(node["registry"], "system", node["proof"][0]["at"])
            elif node.get("family"):
                add(node["name"], "external_name", node["proof"][0]["at"])
        for field in ("frameworks", "services"):
            for item in expected[field]:
                add(item["name"], field, item["evidence"])
                filename = Path(item["evidence"].partition("#")[0]).name
                if field == "services" and (owner := policy["service_files"].get(filename)):
                    locators[owner].setdefault(case, item["evidence"])
        for item in expected.get("toolchains", []):
            add(item["tool"], "chain_site", item["declared_in"])
        for item in expected.get("languages", []):
            add(item["language"], "format", item.get("path", ""))
    for row in csv.DictReader(files[MODEL + "service-rule-evidence.tsv"].decode().splitlines(), delimiter="\t"):
        if row["fixture"] in pins:
            refs[row["id"]][row["fixture"]]["service_site"] = row["path"] + ":" + row["line"]
    return refs, spellings, contexts, locators


def review(files: dict, pins: dict, refs: dict, aliases: dict) -> tuple[dict, dict, dict]:
    """Use only literal technology IDs for module controls. Keep package-only labels distinct."""
    assignments = defaultdict(set)
    controls = defaultdict(list)
    packages = defaultdict(set)
    for group in json.loads(files[REVIEW + "cases.json"])["cases"]:
        case = group["case"]
        record = json.loads(files[REVIEW + "inputs/" + case + ".json"])
        if not (record["commit"] == pins[case]["commit"] == group["commit"] and record["repo"] == pins[case]["repo"]):
            raise ValueError(case)
        pins[case]["review_18"] = True
        for module in record["modules"].values():
            for key in module["technologies"]:
                assignments[key].add(case)
        for index, label in enumerate(group["labels"]):
            keys = [k for k in label["ids"] if ":" not in k]
            if not keys:
                if label["present"]:
                    for package in label["ids"]:
                        name = package.split(":", 1)[1].casefold()
                        key = "candidate:rust nix" if package == "cargo:nix" else aliases.get(name, "candidate:" + name)
                        packages[key].add(package)
                        refs[key][case].setdefault("component", label["sites"][0])
                continue
            owners = [m for m in record["modules"].values() if label["module"] in m["paths"]]
            for key in keys:
                if label["present"] and len(keys) == 1:
                    refs[key][case].setdefault("label", label["sites"][0])
                observed = any(key in m["technologies"] for m in owners) if owners else None
                controls[key].append({"case": case, "label": index, "root": label["module"],
                                      "expected": label["present"], "assigned": observed})
    return assignments, controls, packages


def recorded_packages(files: dict, pins: dict, refs: dict, packages: dict) -> None:
    """Corroborate an existing name only at its owner's manifest. No commands from a recording run."""
    for case, pin in pins.items():
        path = MODEL + "results/premap-runs/" + case + ".json.gz"
        if "fixture_08" not in pin or path not in files:
            continue
        for run in json.loads(gzip.decompress(files[path]))["runs"]:
            if run["command"]["argv"][0] != "renovate" or run["result"]["returncode"]:
                continue
            groups = json.loads(run["result"]["stdout"])["repositories"]["local"]["packageFiles"]
            for group in groups.values():
                for item in group:
                    for dep in item["deps"]:
                        source = dep.get("datasource")
                        name = dep.get("packageName") or dep.get("depName")
                        if not name or dep.get("skipReason") or dep.get("registryUrls"):
                            continue
                        ecosystem = "cargo" if source == "crate" else source
                        key = "candidate:" + name.casefold()
                        sites = refs.get(key, {}).get(case, {})
                        if ecosystem in REGISTRIES and sites.get("module") == item["packageFile"]:
                            identity = f"{ecosystem}:{name}"
                            packages[key].add(identity)
                            sites["renovate"] = identity


def priority(row: dict) -> tuple:
    return -row["score"], -row["impact"], -row["confidence"], -row["projects"], row["key"]


def classify(key: str, sites: dict, rule: dict, hits: list, absent: list, issue: dict) -> str:
    if issue:
        return issue["finding"]
    if not sites:
        return "no_reference"
    if key.startswith("format:"):
        return "format_only"
    if not rule or rule["kind"] == "catalogueOnly":
        return "unresolved" if key.startswith("candidate:") else "no_detector"
    if rule["kind"] == "mention_only":
        return "mention_only"
    if rule["channels"] == ["extensions"] and not hits:
        return "extension_unscored"
    if absent:
        return "historical_mixed" if hits else "historical_absence"
    return "historical_match" if hits else "unmeasured"


def report(files: dict, policy: dict) -> dict:
    registry = json.loads(files["daodan/data/service-registry.json"])
    entries = {e["id"]: e for e in registry["entries"]}
    gates = json.loads(files["daodan/data/build-tools.json"])
    rules, literals, readers = catalogue(files)
    pins = {}
    for path in sorted(files):
        if path.startswith("examples/") and path.endswith("/graph.json"):
            src = json.loads(files[path.replace("/graph.json", "/source.json")])
            pins[Path(path).parent.name] = {k: src[k] for k in ("repo", "commit")}
    historic = history(files, pins)
    aliases = policy["aliases"]
    refs, spellings, contexts, locators = references(files, entries, pins, policy)
    assigned, controls, packages = review(files, pins, refs, aliases)
    recorded_packages(files, pins, refs, packages)
    observed = defaultdict(set)
    for case, ids in historic.items():
        for key in ids:
            observed[key].add(case)
    rows = []
    for key in entries.keys() | rules.keys() | refs.keys() | observed.keys() | assigned.keys():
        e = entries.get(key, {})
        rule = rules.get(key, {})
        sites = dict(sorted(refs.get(key, {}).items()))
        issue = policy["issues"].get(key, {})
        hits = sorted(sites.keys() & observed[key])
        absent = sorted((sites.keys() & historic.keys()) - observed[key]) if rule else []
        finding = classify(key, sites, rule, hits, absent, issue)
        related = sorted(literals.get(key.removeprefix("candidate:"), set())) if not e else []
        if related and finding in {"unresolved", "missing_id", "package_only"}:
            finding = "package_overlap"
        if finding == "unresolved":
            if packages[key]:
                finding = "package_only"
            elif key in policy["signals"]:
                finding = "candidate"
        impact = 3 if key in gates or "/entry_points/" in readers.get(key, "") else 2 if (
            key in readers or e.get("surface") or e.get("category") in {"framework", "tool"}
        ) else 1
        impact = issue.get("impact", impact)
        anchored = sum(bool({"system", "external_name", "services", "frameworks", "label", "component",
                             "chain_site", "service_site", "renovate"} & s.keys()) for s in sites.values())
        confidence = issue.get("confidence", 2 if anchored and e else 1 if sites else 0)
        # A previous omission is evidence about that run only, even when today's rules are similar.
        if finding.startswith("historical_") and absent:
            confidence = 1
        if finding in {"format_only", "no_reference", "historical_match", "unmeasured",
                       "protocol", "role", "extension_unscored", "mention_only"}:
            queue = "inventory"
        elif finding in {"wrong_owner", "metadata_conflict", "overlap"}:
            queue = "other"
        elif finding in {"historical_mixed", "historical_absence", "unresolved", "ambiguous", "routing_risk",
                         "package_only", "package_overlap", "candidate"}:
            queue = "verify"
        else:
            queue = "D03.2"
        score = (min(len(sites), 50) + 10 * impact) * confidence if queue != "inventory" else 0
        row = dict(key=key, name=e.get("name", key.partition(":")[2] or key),
                   registry=bool(e), category=e.get("category"), support=e.get("support"),
                   rule=rule or None, reader=readers.get(key), finding=finding, projects=len(sites),
                   impact=impact, confidence=confidence, score=score, queue=queue)
        if e.get("site"):
            row["registry_site"] = e["site"]
        if key in gates:
            row["step4"] = gates[key]
        if key in locators:
            row["file_hints"] = locators[key]
        if key in policy["independent"]:
            row["independent_step4"] = policy["independent"][key]
        if related:
            row["literal_rules"] = [{"type": eco, "package": package, "key": tech}
                                    for eco, package, tech in related]
        if e.get("surface"):
            row["surface"] = e["surface"]
        if finding == "package_overlap":
            row["review"] = "Compare ecosystem and owner first. An existing rule may already name a related product at 4."
        elif issue:
            row["review"] = issue["note"]
        elif sites:
            if key in gates:
                row["review"] = "Check alternative selectors before attributing missing step 4 sources."
            elif key in readers:
                row["review"] = ("Check step 6 reader selection." if "/entry_points/" in readers[key]
                                 else "Check step 5 styles independently of step 6 selection.")
            elif any({"external", "system", "external_name", "external_id", "services"} & s.keys()
                     for s in sites.values()):
                row["review"] = "Check external identity at step 4. A mention cannot prove a call at step 7."
            elif finding == "format_only":
                row["review"] = "Format evidence concerns steps 1 and 2. Establish product identity separately."
            else:
                row["review"] = "Check step 4 classification. Step 9 may retain package facts independently."
        if key in policy["signals"]:
            row["signal"] = policy["signals"][key]
        if sites:
            row["evidence"] = sites
            row["spellings"] = sorted(spellings[key])
            row["anchored_projects"] = anchored
        if contexts[key] and not e:
            row["module_tools"] = sorted(contexts[key])
        if packages[key]:
            row["components"] = sorted(packages[key])
            row["package_lookups"] = [REGISTRIES[eco] + quote(name, safe="@/") for eco, name in
                                      (p.split(":", 1) for p in row["components"]) if eco in REGISTRIES]
        if not e and sites:
            case = next((c for c, s in sites.items() if "component" in s), next(iter(sites)))
            pin = pins[case]
            row["project_source"] = pin["repo"] + "/tree/" + pin["commit"]
            if "signal" not in row and not packages[key]:
                tools = contexts[key]
                registry_urls = {url + quote(row["name"], safe="@/") for tool, url in policy["lookups"].items()
                                 if tool in tools and " " not in row["name"]}
                if registry_urls:
                    row["candidate_lookups"] = sorted(registry_urls)
        for name, value in (("hit_08", hits), ("absent_08", absent),
                            ("unlabelled_08", sorted(observed[key] - sites.keys())),
                            ("assigned_18", sorted(assigned[key])), ("module_labels_18", controls[key])):
            if value:
                row[name] = value
        rows.append(row)
    rows.sort(key=priority)
    return {"base": BASE, "fixture_pins": OLD, "versions": registry["versions"], "summary": {
        "projects": len(pins), "registrations": len(rules), "registry": len(entries),
        "registry_only": len(entries.keys() - rules.keys()),
        "registry_with_reference": sum(r["registry"] and r["projects"] > 0 for r in rows),
        "direct_or_shared": sum(r["kind"] in {"direct", "sharedReaderIds"} for r in rules.values()),
        "rows_with_signals": sum("signal" in r for r in rows),
        "readers": len(readers), "runs_08": len(historic), "assignments_18": sum("review_18" in p for p in pins.values()),
        "queues": dict(sorted(Counter(row["queue"] for row in rows).items())),
        "positive_pairs_08": sum(len(r.get("hit_08", [])) for r in rows),
        "technologies_with_positive_08": sum("hit_08" in r for r in rows),
        "rules": dict(sorted(Counter(rule["kind"] for rule in rules.values()).items())),
        "findings": dict(sorted(Counter(row["finding"] for row in rows).items())),
    }, "D03.2": [r["key"] for r in rows if r["queue"] == "D03.2"], "projects": pins, "matrix": rows}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("grammars", type=Path, help="Preinstalled Daodan tree-sitter-language-pack libs directory")
    args = parser.parse_args()
    pack.configure(pack.PackConfig(cache_dir=str(args.grammars.resolve(strict=True))))
    files = objects(BASE, "examples", RULES, "daodan/core/registry_build.py", "daodan/data/build-tools.json",
                    "daodan/formats/data/file-formats.json",
                    "daodan/data/service-registry.json", MODEL + "service-rule-evidence.tsv",
                    MODEL + "results/daodan_stack.json", MODEL + "results/premap-runs",
                    REVIEW + "cases.json", REVIEW + "inputs")
    data = report(files, json.loads((HERE / "review.json").read_bytes()))
    rows = data.pop("matrix")
    # One line per technology, so a change can be reviewed without reformatting the full matrix.
    body = ",\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows)
    output = json.dumps(data, ensure_ascii=False, indent=2)[:-2] + ',\n  "matrix": [\n' + body + "\n  ]\n}\n"
    (HERE / "matrix.json").write_text(output, encoding="utf-8", newline="\n")
    print(json.dumps(data["summary"], indent=2))


if __name__ == "__main__":
    main()
