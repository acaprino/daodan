"""gitleaks's rules in Secretlint's engine: each converted rule on the corpus and the seeded values, beside gitleaks.

    python -I benchmarks/secret-detection/measure_rules.py <work> [--seeded FOLDER] [--out results.json] [case ...]
    python -I benchmarks/secret-detection/measure_rules.py <work> --report [--queue queue.jsonl] [--out summary.json]

Measure: on each case of `measure.CASES`, fetched as `measure.py` does, Secretlint 14.1.0 with Daodan's configuration
(`daodan`, timed) and with that configuration plus every rule `daodan.secrets.patterns.convert` writes from gitleaks's
catalogue (`rules`, timed), and gitleaks 8.30.1 with the same expressions and keywords, without their entropy and
allowlists, the global allowlist, a project's `.gitleaksignore` or `gitleaks:allow` and decoding (`gitleaks_bare`).
Nothing of a project runs; it needs `measure.py`'s fetch and its `<work>/<case>/secrets.json`. The raw findings stay in `<work>/<case>/rules.json`; the results hold no value. `--seeded` adds the
folder `seeded.py` writes as the case `seeded`.

Report: the findings of each converted rule, grouped with the canary preset's findings of `measure.py`
(`<work>/<case>/secrets.json`) as `report.groups` groups them. A group takes the label of a group of the first measure
that shares a place or a value with it, else of `labels.json` under its own key; `--queue` writes the unlabelled ones,
with their lines, wherever it is pointed (never the repository). Then, rule by rule, rules 7 to 10 and 12 of the
README.
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from daodan.secrets import patterns  # noqa: E402

ENGINES = ("canary", "rules")


def _module(name: str):
    spec = importlib.util.spec_from_file_location(f"secret_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


measure, report = _module("measure"), _module("report")


def candidates(catalogue: dict) -> tuple[dict, dict]:
    """The converted rules by id, and the reason of each refused one."""
    converted, refused = {}, {}
    for rule in catalogue["rules"]:
        entry = patterns.convert(rule)
        (converted if isinstance(entry, dict) else refused)[rule["id"]] = entry
    return converted, refused


def configurations(work: Path, catalogue: dict, converted: dict) -> tuple[Path, Path]:
    """Secretlint's configuration with every converted rule, and gitleaks's with the same rules bare."""
    rules = {rule["id"]: rule for rule in catalogue["rules"]}
    register = dict(patterns.load(), gitleaks=sorted(converted), patterns=[])
    secretlintrc = work / "rules.secretlintrc.json"
    secretlintrc.write_text(json.dumps(patterns.configuration(register, patterns.entries(register, rules)), indent=1),
                            encoding="utf-8")
    lines = []
    for rule_id in sorted(converted):
        expression = rules[rule_id]["regex"]
        assert "'''" not in expression
        lines += ["[[rules]]", f"id = {json.dumps(rule_id)}", f"regex = '''{expression}'''",
                  f"keywords = {json.dumps(rules[rule_id].get('keywords', []))}", ""]
    toml = work / "rules.gitleaks.toml"
    toml.write_text("\n".join(lines), encoding="utf-8")
    return secretlintrc, toml


def measured(case: str, project: Path, folder: Path, work: Path, secretlintrc: Path, toml: Path) -> dict:
    files = measure.tracked(project)
    tracked_files = set(files)
    binary = measure.tool("secretlint-14.1.0", work)
    raw, seconds = {}, collections.defaultdict(list)
    for engine, config in (("daodan", patterns.CONFIG), ("rules", secretlintrc)) * 2:  # the faster of two, in turn
        start = time.monotonic()
        raw[engine] = measure.secretlint(binary, config, project, files, ("--no-maskSecrets",))
        seconds[engine].append(time.monotonic() - start)
    seconds = {engine: round(min(times), 2) for engine, times in seconds.items()}
    raw["rules"] = [item for item in raw["rules"] if "/PATTERN/gitleaks:" in item["rule"]]
    raw["gitleaks_bare"] = [item for item in measure.gitleaks(
        measure.tool("gitleaks", work), project, folder,
        ("--config", str(toml), "--max-decode-depth", "0", "--ignore-gitleaks-allow",
         "--gitleaks-ignore-path", str(work / "no-gitleaksignore")))
        if item["file"] in tracked_files]
    (folder / "rules.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return {"files": len(files), "seconds": seconds, "findings": {engine: by_rule(raw[engine])
                                                                  for engine in ("rules", "gitleaks_bare")}}


def by_rule(items: list[dict]) -> dict:
    """`{gitleaks id: [[file, line, sha256, length], ...]}`: the findings without their values."""
    out: dict[str, list] = collections.defaultdict(list)
    for item in items:
        out[item["rule"].rsplit("gitleaks:", 1)[-1]].append([item["file"], item["line"], item["sha256"],
                                                             item["length"]])
    return dict(sorted(out.items()))


def measure_all(arguments) -> int:
    work = arguments.work.resolve()
    (work / "no-gitleaksignore").mkdir(parents=True, exist_ok=True)
    catalogue = patterns.catalogue()
    converted, refused = candidates(catalogue)
    secretlintrc, toml = configurations(work, catalogue, converted)
    results: dict = {"gitleaks": patterns.VERSION, "converted": sorted(converted), "refused": refused, "cases": {}}
    places = [(case, measure._cases_module().fetched(case, work), work / case)
              for case in arguments.cases or measure.CASES]
    if arguments.seeded:
        places.append(("seeded", arguments.seeded.resolve(), work / "seeded"))
    for case, project, folder in places:
        folder.mkdir(parents=True, exist_ok=True)
        try:
            results["cases"][case] = measured(case, project, folder, work, secretlintrc, toml)
        except Exception as error:  # one project that cannot be read is a row with its cause, not the end of the run
            results["cases"][case] = {"error": f"{type(error).__name__}: {error}"[:400]}
        row = results["cases"][case]
        print(case, row.get("seconds"), {k: sum(map(len, v.values())) for k, v in row.get("findings", {}).items()}
              or row.get("error"), flush=True)
    if arguments.out:
        arguments.out.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


def _first_measure_labels(case: str, first: dict, labels: dict) -> dict:
    """The label of each place and value of the first measure's labelled groups in `case`."""
    known = {}
    for group in report.groups(first):
        label = labels.get(f"{case}:{group['file']}:{group['line']}:{group['sha256']}", {}).get("label")
        if label:
            for file, line, sha256 in group["members"]:
                known.setdefault((file, line), label)
                known.setdefault(sha256, label)
    return known


def report_all(arguments) -> int:
    work = arguments.work.resolve()
    labels = json.loads((HERE / "labels.json").read_text(encoding="utf-8"))
    results = json.loads((HERE / "results" / "rules.json").read_text(encoding="utf-8"))
    per_rule: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    differs: dict[str, list] = collections.defaultdict(list)
    projects: dict[str, set] = collections.defaultdict(set)  # rule 9: the projects of its tokens the canary misses
    raws, queue, seconds = {}, [], collections.Counter()
    for case, row in results["cases"].items():
        if "error" in row:
            continue
        if case != "seeded":  # rule 12 times the corpus
            seconds.update(row["seconds"])
        raws[case] = raw = json.loads((work / case / "rules.json").read_text(encoding="utf-8"))
        bare = {(item["rule"], item["file"], item["line"], item["sha256"]) for item in raw["gitleaks_bare"]}
        ours = {(item["rule"].rsplit("gitleaks:", 1)[1], item["file"], item["line"], item["sha256"])
                for item in raw["rules"]}
        for rule, file, line, sha256 in sorted(bare ^ ours):
            differs[rule].append([case, file, line, "gitleaks_bare" if (rule, file, line, sha256) in bare else "rules"])
    for case, raw in raws.items():
        if case == "seeded":
            continue
        first = json.loads((work / case / "secrets.json").read_text(encoding="utf-8"))
        known = _first_measure_labels(case, first, labels)
        for group in report.groups({"canary": first["canary"], "rules": raw["rules"]}, ENGINES):
            rules = {item.split("gitleaks:", 1)[1] for item in group["rules"] if item.startswith("rules:")}
            if not rules:
                continue
            key = f"{case}:{group['file']}:{group['line']}:{group['sha256']}"
            label = labels.get(key, {}).get("label") or next(
                (known[k] for file, line, sha256 in group["members"] for k in ((file, line), sha256) if k in known),
                None)
            missed = "canary" not in group["scanners"]
            for rule in rules:
                per_rule[rule][(label or "unlabelled") + ("" if missed else "+canary")] += 1
                if missed and label == "provider_token":
                    projects[rule].add(case)
            if label is None and any(rule not in differs for rule in rules):  # rule 8 decides the others
                project = work / case / "project"
                lines = (project / group["file"]).read_text(encoding="utf-8", errors="replace").splitlines()
                line = lines[group["line"] - 1][:300] if 0 < group["line"] <= len(lines) else ""
                queue.append({"key": key, "rules": sorted(rules), "line": line, "value": group["value"][:120]})
    ratio = round(seconds["rules"] / seconds["daodan"], 2) if seconds["daodan"] else None
    decisions = {}
    for rule in results["converted"]:
        counts = per_rule.get(rule, collections.Counter())
        if rule in differs:
            decision = "out: the engines differ (8)"
        elif any(label.startswith("not_secret") for label in counts):
            decision = "out: not_secret (9)"
        elif any(label.startswith("unlabelled") for label in counts):
            decision = "pending: unlabelled findings"
        elif len(projects[rule]) >= 2:
            decision = "the owner chooses: time (12)" if ratio is None or ratio > 1.5 else "enters (9)"
        else:
            decision = "candidate (10)"
        decisions[rule] = {"decision": decision, "findings": dict(sorted(counts.items())),
                           "token_projects": sorted(projects[rule]),
                           "differs": len(differs.get(rule, [])), "differs_first": differs.get(rule, [])[:10]}
    summary = {"gitleaks": results["gitleaks"], "refused": len(results["refused"]),
               "converted": len(results["converted"]), "seconds": dict(seconds),
               "time_ratio": ratio,
               "decisions": collections.Counter(d["decision"] for d in decisions.values()),
               "unlabelled": len(queue), "rules": decisions}
    print(json.dumps({k: v for k, v in summary.items() if k != "rules"}, indent=1))
    if arguments.queue:
        arguments.queue.write_text("".join(json.dumps(item) + "\n" for item in queue), encoding="utf-8")
    if arguments.out:
        arguments.out.write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("work", type=Path)
    parser.add_argument("cases", nargs="*")
    parser.add_argument("--seeded", type=Path)
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    return report_all(arguments) if arguments.report else measure_all(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
