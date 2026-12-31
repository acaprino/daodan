"""Probe the shipped mask for explicit technology/credential pairs. Never infer coverage from names."""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "tests"))
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from stack_fixtures import probes  # noqa: E402

from daodan.core import secret_mask, stack_analyser  # noqa: E402
from daodan.secrets import catalog  # noqa: E402


def inventory() -> dict[str, dict]:
    """Cross-check the actual bundled CLI against the derived registry, including removed and renamed IDs."""
    rules = stack_analyser.catalogue()
    inventory = {rule["tech"]: rule for rule in rules}
    registry = json.loads((ROOT / "daodan/data/service-registry.json").read_text(encoding="utf-8"))
    if registry["versions"]["stack-analyser"] != stack_analyser.VERSION:
        raise ValueError("refresh service-registry.json for the bundled Mercury package")
    technologies = [row["id"] for row in registry["entries"] if "stack-analyser" in row["from"]]
    unique = len(technologies) == len(inventory) == len(rules)
    if not inventory or not unique or set(technologies) != inventory.keys():
        raise ValueError("the bundled Mercury package and the service registry disagree on technology IDs")
    return inventory


def check(path: str, prefix: str, value: str, suffix: str = "", identity: str | None = None) -> dict:
    """Never include samples, variables' values or matched text in the report."""
    sample = prefix + value + suffix + "\n"
    mask = secret_mask.masked(sample, path)
    # Fixtures are ASCII. The production mask preserves the line breaks inside a multiline secret.
    expected = prefix + "\n".join("*" * len(line) for line in value.split("\n")) + suffix + "\n"
    interval = (len(prefix), len(prefix) + len(value))
    exact = sorted({hit.rule for hit in secret_mask._engine().findings(sample, path)
                    if (hit.start, hit.end) == interval})
    placeholder = prefix + "${DEMO_TOKEN}" + suffix + "\n"
    return {"path": path, "id": identity, "expected_range": interval, "exact_rules": exact, "hits": mask["kinds"],
            "exact_mask": mask["text"] == expected, "exact_span": identity in exact if identity else bool(exact),
            "placeholder_kept": secret_mask.masked(placeholder, path)["text"] == placeholder}


def controls(tech: str, rule: dict) -> dict:
    """Public recognition data and a separate namespace sensitivity experiment for every entry."""
    signals = [rule["name"], *rule.get("hosts", []), *rule.get("pythonImports", [])]
    signals.extend(dep["name"] for dep in rule.get("dependencies", []) if "name" in dep)
    public = "\n".join(signals) + "\n"
    env = rule.get("dotenv", [])
    default = tech.upper().replace(".", "_").replace("-", "_") + "_"
    namespace = next((key for key in env if key.endswith("_")), default)
    key = namespace + "API_KEY"
    placeholder = "".join((name + "TOKEN" if name.endswith("_") else name) + "=${DEMO_TOKEN}\n" for name in env)
    opaque = check(".env", key + "=", hashlib.sha256(tech.encode()).hexdigest()[:32])
    clean = secret_mask.masked(placeholder, ".env")["text"] == placeholder
    return {"public_kept": secret_mask.masked(public, "signals.txt")["text"] == public,
            "placeholder_kept": opaque["placeholder_kept"] and clean,
            "variable": key, "opaque_masked": opaque["exact_mask"] and opaque["exact_span"], "hits": opaque["hits"]}


def run_case(tech, identity, name, prefix, value, suffix="", label=""):
    """Keep the original case key when a previously unassigned example gains a canonical ID."""
    result = check(name, prefix, value, suffix, identity=identity)
    variable = prefix.partition("=")[0] if name == ".env" else None
    context = variable or name
    if identity and (not variable or variable == "TOKEN"):
        context += "/" + identity
    result["variable"] = variable
    result["passed"] = result["exact_span"] and result["exact_mask"] and result["placeholder_kept"]
    return tech, f"{tech or 'protocol'}/{label or context}", result


def evaluate(fixtures, review: dict) -> tuple[dict, dict, list[str]]:
    """One result per context. A known miss must stay a complete miss until reviewed, and names its cause. Hits on a
    gap without an intended ID come from another rule: a reviewed diagnostic in `known_other_rules`, never coverage.
    A rule that misreads the context also masks the placeholder: each such case is listed in `known_placeholder_masks`."""
    misses, causes = review["known_misses"], review["causes"]
    if not isinstance(misses, dict) or not set(misses.values()) <= causes.keys():
        raise ValueError("known_misses maps each case key to a cause in causes")
    if unused := sorted(causes.keys() - set(misses.values())):
        raise ValueError(f"causes without a known miss {unused}")
    direct = collections.defaultdict(list)
    cases = {}
    errors = []
    for fixture in fixtures:
        tech, key, result = run_case(*fixture)
        if key in cases:
            raise ValueError(f"duplicate probe {key}")
        if tech:
            direct[tech].append(key)
        result["cause"] = None if result["passed"] else misses.get(key)
        cases[key] = result
        diagnostic = not result["id"] and key in misses
        if not result["passed"] and result["hits"] and not diagnostic:
            errors.append(f"unexpected interval, identity or placeholder change for {key}")

    gaps = {key for key, case in cases.items() if not case["passed"]}
    for key in sorted(gaps ^ misses.keys()):
        errors.append(f"review changed result for {key}")
    masked = {key for key, case in cases.items() if not case["placeholder_kept"]}
    for key in sorted(masked ^ set(review["known_placeholder_masks"])):
        errors.append(f"review changed placeholder result for {key}")
    # A correct full mask can still introduce a wrong provider or an additional partial match.
    other = {key: sorted(set(case["hits"]) - {case["id"]}) for key, case in cases.items()
             if case["passed"] or not case["id"]}
    other = {key: ids for key, ids in other.items() if ids}
    for key in sorted(other.keys() | review["known_other_rules"].keys()):
        if other.get(key) != review["known_other_rules"].get(key):
            errors.append(f"review changed additional rules for {key}")
    return cases, direct, errors


def setting(identity: str, rules: dict) -> bool:
    """A `dotenv.*` ID, or one whose every catalog variant reads only named files (a dotenv adapter rule under a
    technology ID, a literal in `settings.py` or `settings.xml`): a named setting, never an issuer's token shape."""
    variants = rules.get(identity) or []
    return identity.startswith("dotenv.") or bool(variants) and all("path" in variant for variant in variants)


def status(keys: list[str], own: list[str], cases: dict, settings: set[str], shared: set[str], scope: str) -> str:
    passed = sum(cases[k]["passed"] for k in keys)
    if passed == 0:
        return "missed"
    if passed < len(keys):
        # A pass with no intended ID is another issuer's rule, a diagnostic: beside a miss it covers nothing.
        return "partial" if any(cases[k]["passed"] and cases[k]["id"] for k in keys) else "missed"
    if any(not cases[k]["id"] for k in keys):
        return "other_rule"
    if any(k not in settings and cases[k]["id"] not in shared for k in own):
        return "direct"
    return "setting" if any(k in settings for k in own) else scope


def classify(technologies: dict, cases: dict, direct: dict, review: dict) -> dict:
    """A case under a reviewed shared ID (a database URL, a Bearer header) or a named setting is never the
    technology-specific case. A shared credential's other documented forms (`contexts`) belong to every technology
    in its group, and a technology's own cases add to the group's: one missed form makes the technology `partial`.
    A documented form left out of the probes names its reason on the technology's row (`outside_probes`): the
    status stays what the cases prove."""
    shared = set(review["shared_ids"])
    rules = catalog.read()["rules"]
    settings = {k for k, case in cases.items() if case["id"] and setting(case["id"], rules)}
    owner = {key: tech for tech, keys in direct.items() for key in keys}
    contexts = review["contexts"]
    member = {}
    for scope in ("account", "protocol", "consumer", "pending"):
        for group, ids in review[scope].items():
            if scope in ("account", "protocol") and (
                    group not in cases or not cases[group]["passed"] or not cases[group]["id"]):
                raise ValueError(f"missing or failing shared credential {group}")
            for tech in ids:
                if tech in member or scope in ("consumer", "pending") and tech in direct:
                    raise ValueError(f"multiple classifications for {tech}")
                if scope in ("consumer", "pending") and tech in technologies and technologies[tech]["type"] != group:
                    raise ValueError(f"review changed Stack Analyzer category for {tech}")
                member[tech] = scope, group
    for group, keys in contexts.items():
        if group not in review["account"] and group not in review["protocol"]:
            raise ValueError(f"contexts of no shared credential {group}")
        for key in keys:
            if key not in cases or owner.get(key) not in (None, owner.get(group)):
                raise ValueError(f"context {key} is not a case of the shared credential {group}")
    rows = {}
    for tech in direct.keys() | member.keys():
        scope, group = member.get(tech, ("protocol", None))
        if scope in ("consumer", "pending"):
            rows[tech] = {"status": scope, "cases": []}
            continue
        own = direct.get(tech, [])
        keys = own + [k for k in (group, *contexts.get(group, ())) if group and k not in own]
        rows[tech] = {"status": status(keys, own, cases, settings, shared, scope), "cases": keys}
        if group:
            rows[tech]["group"] = group
    if rows.keys() != technologies.keys():
        raise ValueError(f"review missing or obsolete technology IDs {sorted(rows.keys() ^ technologies.keys())}")
    if cases.keys() != {key for row in rows.values() for key in row["cases"]}:
        raise ValueError("unassigned credential fixture")
    outside = review["outside_probes"]
    if unknown := sorted(outside.keys() - rows.keys()):
        raise ValueError(f"outside_probes of no technology {unknown}")
    for tech, reason in outside.items():
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"outside_probes without a reason for {tech}")
        rows[tech]["outside"] = reason
    return rows


def measure() -> dict:
    technologies = inventory()
    review = json.loads(Path(__file__).with_name("stack-review.json").read_text(encoding="utf-8"))
    cases, direct, errors = evaluate(probes(), review)
    unknown = sorted(set(review["shared_ids"]) - catalog.read()["rules"].keys())
    if unknown:
        raise ValueError(f"shared_ids not in the catalog {unknown}")
    rows = classify(technologies, cases, direct, review)
    for tech, rule in technologies.items():
        control = controls(tech, rule)
        if not control["public_kept"] or not control["placeholder_kept"]:
            errors.append(f"public signal or placeholder masked for {tech}")
        rows[tech].update(type=rule["type"], controls=control)
    counts = collections.Counter(row["status"] for row in rows.values())
    passed = sum(case["passed"] for case in cases.values())
    counts.update(technologies=len(rows), probes=len(cases), passed=passed, failed=len(cases) - passed,
                  opaque_masked=sum(row["controls"]["opaque_masked"] for row in rows.values()))
    gaps = collections.Counter(case["cause"] for case in cases.values() if not case["passed"])
    return {"stack": stack_analyser.VERSION, "catalog": catalog.read()["sha256"], "counts": dict(counts),
            "gaps": dict(sorted(gaps.items(), key=str)), "causes": review["causes"], "errors": errors,
            "cases": dict(sorted(cases.items())), "technologies": dict(sorted(rows.items()))}


def write_matrix(report: dict, path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["technology", "category", "status", "masked_cases", "failed_cases", "exact_rules",
                         "public_kept", "placeholder_kept", "opaque_variable", "opaque_masked", "opaque_hits",
                         "group", "gap_causes", "outside_probes"])
        for tech, row in report["technologies"].items():
            cases = {key: report["cases"][key] for key in row["cases"]}
            rules = {rule for case in cases.values() for rule in case["exact_rules"]}
            control = row["controls"]
            writer.writerow([tech, row["type"], row["status"],
                             " ".join(k for k, case in cases.items() if case["passed"]),
                             " ".join(k for k, case in cases.items() if not case["passed"]),
                             " ".join(sorted(rules)), control["public_kept"], control["placeholder_kept"],
                             control["variable"], control["opaque_masked"], " ".join(control["hits"]),
                             row.get("group", ""),
                             " ".join(sorted({case["cause"] for case in cases.values() if case["cause"]})),
                             row.get("outside", "")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    report = measure()
    args.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    if args.csv:
        write_matrix(report, args.csv)
    print(report["counts"])
    for error in report["errors"]:
        print(error)
    sys.exit(int(bool(report["errors"])))
