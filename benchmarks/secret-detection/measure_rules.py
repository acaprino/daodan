"""Betterleaks's rules in Secretlint's engine: each taken rule on the corpus and the seeded values, beside Betterleaks.

    python -I benchmarks/secret-detection/measure_rules.py <work> [--seeded FOLDER] [--out results.json] [case ...]
    python -I benchmarks/secret-detection/measure_rules.py <work> --report [--queue queue.jsonl] [--out summary.json]

Measure: on each case of `measure.CASES`, fetched as `measure.py` does, Secretlint 14.1.0 with Secretlint's own rules
of the register (`own`, timed), with those plus every rule `daodan.secrets.patterns.entries` takes from Betterleaks's
catalogue with nothing left out (`rules`, timed) and with Daodan's configuration as built (`daodan`, timed: the rules
without those left out), and Betterleaks 1.10.1 with the same expressions, keywords, secret groups and paths, without
their filters, the catalogue's prefilter and filter, a project's `.betterleaksignore` or `betterleaks:allow`,
decoding, archives and validation (`betterleaks_bare`). Nothing of a project runs; it needs `measure.py`'s fetch and
its `<work>/<case>/secrets.json`. The raw findings stay in `<work>/<case>/rules.json` (the seeded ones in
`<work>/seeded-rules`); the results hold how many each rule has, and no value.
`--seeded` adds the folder `seeded.py` writes as the case `seeded`.

Report: the findings of each taken rule, grouped with the canary preset's findings of `measure.py`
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
NAMED = f"/PATTERN/{patterns.SOURCE}:"  # how measure.secretlint names a finding of a taken rule


def _module(name: str):
    spec = importlib.util.spec_from_file_location(f"secret_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


measure, report = _module("measure"), _module("report")


def candidates(catalogue: dict) -> tuple[list[dict], dict, list[str]]:
    """The rules `entries` takes with nothing left out, the reason of each refused one, and those Betterleaks never
    reports alone that the register does not name as secrets (`components`)."""
    components = patterns.load()[patterns.SOURCE].get("components", [])
    taken = patterns.entries({patterns.SOURCE: {"except": {}, "components": components}}, catalogue["rules"])
    names = {entry["name"] for entry in taken}
    refused, unreported = {}, []
    for rule in catalogue["rules"]:
        if f"{patterns.SOURCE}:{rule['id']}" in names:
            continue
        if rule.get("skipReport"):
            unreported.append(rule["id"])
        else:
            refused[rule["id"]] = patterns.convert(rule)
    return taken, refused, unreported


def configurations(work: Path, catalogue: dict, taken: list[dict]) -> tuple[Path, Path, Path]:
    """Secretlint's configuration with its own rules, the same with every taken rule, and Betterleaks's with the same
    rules bare."""
    register = dict(patterns.load(), patterns=[])
    own = work / "own.secretlintrc.json"
    own.write_text(json.dumps({"rules": [{"id": rule_id} for rule_id in register["secretlint"]]}, indent=1),
                   encoding="utf-8")
    secretlintrc = work / "rules.secretlintrc.json"
    secretlintrc.write_text(json.dumps(patterns.configuration(register, taken), indent=1), encoding="utf-8")
    rules = {rule["id"]: rule for rule in catalogue["rules"]}
    lines = []
    for entry in taken:
        rule = rules[entry["name"].split(":", 1)[1]]
        assert "'''" not in rule["regex"]
        lines += ["[[rules]]", f"id = {json.dumps(rule['id'])}", f"regex = '''{rule['regex']}'''",
                  f"keywords = {json.dumps(rule.get('keywords', []))}"]
        lines += [f"secretGroup = {rule['secretGroup']}"] if "secretGroup" in rule else []
        lines += [f"path = '''{rule['path']}'''"] if "path" in rule else []
        lines.append("")
    toml = work / "rules.betterleaks.toml"
    toml.write_text("\n".join(lines), encoding="utf-8")
    return own, secretlintrc, toml


def measured(case: str, project: Path, folder: Path, work: Path, own: Path, secretlintrc: Path, toml: Path) -> dict:
    files = measure.tracked(project)
    tracked_files = set(files)
    binary = measure.tool("secretlint-14.1.0", work)
    raw, seconds = {}, collections.defaultdict(list)
    # the faster of two, in turn; `daodan` is the configuration as built, without the rules left out
    for engine, config in (("own", own), ("rules", secretlintrc), ("daodan", patterns.CONFIG)) * 2:
        start = time.monotonic()
        raw[engine] = measure.secretlint(binary, config, project, files, ("--no-maskSecrets",))
        seconds[engine].append(time.monotonic() - start)
    seconds = {engine: round(min(times), 2) for engine, times in seconds.items()}
    del raw["own"], raw["daodan"]
    raw["rules"] = [item for item in raw["rules"] if NAMED in item["rule"]]
    raw["betterleaks_bare"] = [item for item in measure.leaks(
        measure.tool("betterleaks", work), project, folder,
        ("--config", str(toml), "--max-decode-depth", "0", "--max-archive-depth", "0", "--ignore-gitleaks-allow",
         "--gitleaks-ignore-path", str(work / "no-betterleaksignore")))
        if item["file"] in tracked_files]
    (folder / "rules.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return {"files": len(files), "seconds": seconds, "findings": {engine: by_rule(raw[engine])
                                                                  for engine in ("rules", "betterleaks_bare")}}


def _folder(work: Path, case: str) -> Path:
    """Where the raw findings of `case` stay: never inside the folder that is scanned."""
    return work / ("seeded-rules" if case == "seeded" else case)


def _same(item: dict) -> tuple[str, str, str]:
    """What rule 8 compares of a finding: its rule, its file and its value without the line breaks at its ends,
    which Betterleaks trims. Not the line: Betterleaks reports where the whole match starts, Secretlint the secret."""
    return _rule(item), item["file"], item["value"].strip("\n")


def _rule(item: dict) -> str:
    """The Betterleaks id of a finding of either engine."""
    return item["rule"].rsplit(NAMED, 1)[-1]


def by_rule(items: list[dict]) -> dict:
    """`{Betterleaks id: how many findings}`: the results hold no value, and the places stay in `<work>`."""
    return dict(sorted(collections.Counter(map(_rule, items)).items()))


def measure_all(arguments) -> int:
    work = arguments.work.resolve()
    (work / "no-betterleaksignore").mkdir(parents=True, exist_ok=True)
    catalogue = patterns.catalogue()
    taken, refused, unreported = candidates(catalogue)
    own, secretlintrc, toml = configurations(work, catalogue, taken)
    results: dict = {"betterleaks": patterns.VERSION, "taken": [entry["name"].split(":", 1)[1] for entry in taken],
                     "refused": refused, "unreported": unreported, "cases": {}}
    places = [(case, measure._cases_module().fetched(case, work), work / case)
              for case in arguments.cases or measure.CASES]
    if arguments.seeded:
        places.append(("seeded", arguments.seeded.resolve(), _folder(work, "seeded")))
    for case, project, folder in places:
        folder.mkdir(parents=True, exist_ok=True)
        try:
            results["cases"][case] = measured(case, project, folder, work, own, secretlintrc, toml)
        except Exception as error:  # one project that cannot be read is a row with its cause, not the end of the run
            results["cases"][case] = {"error": f"{type(error).__name__}: {error}"[:400]}
        row = results["cases"][case]
        print(case, row.get("seconds"), {k: sum(v.values()) for k, v in row.get("findings", {}).items()}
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
    harms: dict[str, list] = collections.defaultdict(list)  # rule 9: where it masks a `not_secret`
    projects: dict[str, set] = collections.defaultdict(set)  # the projects of its tokens the canary misses
    raws, queue, seconds = {}, [], collections.Counter()
    for case, row in results["cases"].items():
        if "error" in row:
            continue
        if case != "seeded":  # rule 12 times the corpus
            seconds.update(row["seconds"])
        raws[case] = raw = json.loads((_folder(work, case) / "rules.json").read_text(encoding="utf-8"))
        found = {engine: collections.Counter(map(_same, raw[engine])) for engine in ("betterleaks_bare", "rules")}
        lines = {_same(item): item["line"] for engine in found for item in raw[engine]}
        for engine, other in (("betterleaks_bare", "rules"), ("rules", "betterleaks_bare")):
            for same, times in sorted((found[engine] - found[other]).items()):  # the values one engine finds more
                differs[same[0]].append([case, same[1], lines[same], engine, times])
    for case, raw in raws.items():
        if case == "seeded":
            continue
        first = json.loads((work / case / "secrets.json").read_text(encoding="utf-8"))
        known = _first_measure_labels(case, first, labels)
        for group in report.groups({"canary": first["canary"], "rules": raw["rules"]}, ENGINES):
            rules = {item.split(NAMED, 1)[1] for item in group["rules"] if item.startswith("rules:")}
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
                if label == "not_secret":
                    harms[rule].append([case, group["file"], group["line"]])
            if label is None:
                project = work / case / "project"
                lines = (project / group["file"]).read_text(encoding="utf-8", errors="replace").splitlines()
                line = lines[group["line"] - 1][:300] if 0 < group["line"] <= len(lines) else ""
                queue.append({"key": key, "rules": sorted(rules), "line": line, "value": group["value"][:120]})
    decided = differs.keys() | harms.keys()  # rules 8 and 9 need no other label of these rules
    queue = [item for item in queue if not decided.issuperset(item["rules"])]
    ratio = round(seconds["daodan"] / seconds["own"], 2) if seconds["own"] and "daodan" in seconds else None
    decisions = {}
    for rule in results["taken"]:
        counts = per_rule.get(rule, collections.Counter())
        if rule in differs:
            decision = "out: the engines differ (8)"
        elif rule in harms:
            decision = "out: masks a not_secret (9)"
        elif any(label.startswith("unlabelled") for label in counts):
            decision = "pending: unlabelled findings"
        elif ratio is None or ratio > 1.5:
            decision = "the owner chooses: time (12)"
        else:
            decision = "taken (7, 10)"
        decisions[rule] = {"decision": decision, "findings": dict(sorted(counts.items())),
                           "token_projects": sorted(projects[rule]), "not_secret": harms.get(rule, [])[:10],
                           "differs": len(differs.get(rule, [])), "differs_first": differs.get(rule, [])[:10]}
    summary = {"betterleaks": results["betterleaks"], "refused": len(results["refused"]),
               "unreported": len(results["unreported"]), "taken": len(results["taken"]), "seconds": dict(seconds),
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
