"""A catalogue's rules in Secretlint's engine: each taken rule on the corpus and the seeded values, beside its own tool.

    python -I benchmarks/secret-detection/measure_rules.py <work> [--source NAME] [--seeded FOLDER] [--out results.json] [case ...]
    python -I benchmarks/secret-detection/measure_rules.py <work> [--source NAME] --report [--queue queue.jsonl] [--out summary.json]

`--source`: a catalogue of `daodan.secrets.patterns.SOURCES` (`betterleaks`, the default, or `kingfisher`).

Measure: on each case of `measure.CASES`, fetched as `measure.py` does, Secretlint 14.1.0 with Secretlint's own rules
of the register (`own`, timed), with those plus every rule `daodan.secrets.patterns.entries` takes from the
catalogue with nothing left out (`rules`, timed) and with Daodan's configuration as built (`daodan`, timed: the rules
of every catalogue without those left out), and the catalogue's own tool with the same expressions, secret groups and
paths and nothing else of its rules (`<source>_bare`): Betterleaks 1.10.1 with the keywords too, without the rules'
filters, the catalogue's prefilter and filter, a project's `.betterleaksignore` or `betterleaks:allow`, decoding,
archives and validation; Kingfisher 2.22.0 without the rules' entropy and requirements, inline ignores, decoding,
archives, validation and deduplication. Nothing of a project runs; it needs `measure.py`'s fetch and its
`<work>/<case>/secrets.json`. The raw findings stay in `<work>/<case>/<stem>.json` (the seeded ones in
`<work>/seeded-rules`, the examples' in `<work>/<source>-examples-rules`; `<stem>`: `rules` for Betterleaks, else the
catalogue's name); the results hold how many each rule has, and no value. `--seeded` adds the folder `seeded.py`
writes as the case `seeded`. A catalogue that gives its rules examples (Kingfisher: `examples` and
`negative_examples`) adds them as the case `<source>-examples`, each example a file of
`<work>/<source>-examples/<rule id>/`.

Report: the findings of each taken rule, grouped with the canary preset's findings of `measure.py`
(`<work>/<case>/secrets.json`) as `report.groups` groups them. A group takes the label of a group of the first measure
that shares a place or a value with it, else of `labels.json` under its own key; of the examples, only what a rule
finds in one the catalogue gives as no secret of that rule is labelled. `--queue` writes the unlabelled ones, with
their lines, wherever it is pointed (never the repository). Then, rule by rule, rules 7 to 10 and 12 of the README.
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from daodan.secrets import patterns  # noqa: E402

ENGINES = ("canary", "rules")
STEMS = {"betterleaks": "rules"}  # the name of a catalogue's files, when it is not the catalogue's


def _module(name: str):
    spec = importlib.util.spec_from_file_location(f"secret_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


measure, report = _module("measure"), _module("report")


def _named(source: str) -> str:
    """How `measure.secretlint` names a finding of a taken rule of `source`."""
    return f"/PATTERN/{source}:"


def candidates(source: str, rules: list[dict]) -> tuple[list[dict], dict, list[str]]:
    """The rules `entries` takes with nothing left out, the reason of each refused one, and those the catalogue never
    reports alone that the register does not name as secrets (`components`)."""
    components = patterns.load()[source].get("components", [])
    taken = patterns.entries({source: {"except": {}, "components": components}}, source, rules)
    names = {entry["name"] for entry in taken}
    refused, unreported = {}, []
    for rule in rules:
        if f"{source}:{rule['id']}" in names:
            continue
        if rule.get("skipReport"):
            unreported.append(rule["id"])
        else:
            refused[rule["id"]] = patterns.convert(rule, source)
    return taken, refused, unreported


def _betterleaks_bare(work: Path, taken: set[str]) -> Path:
    """Betterleaks's configuration with the `taken` rules bare: expression, keywords, secret group and path."""
    lines = []
    for rule in patterns.catalogue("betterleaks"):
        if rule["id"] not in taken:
            continue
        assert "'''" not in rule["regex"]
        lines += ["[[rules]]", f"id = {json.dumps(rule['id'])}", f"regex = '''{rule['regex']}'''",
                  f"keywords = {json.dumps(rule.get('keywords', []))}"]
        lines += [f"secretGroup = {rule['secretGroup']}"] if "secretGroup" in rule else []
        lines += [f"path = '''{rule['path']}'''"] if "path" in rule else []
        lines.append("")
    toml = work / "rules.betterleaks.toml"
    toml.write_text("\n".join(lines), encoding="utf-8")
    return toml


def _kingfisher_rules() -> list[dict]:
    import yaml
    return [rule for text in patterns.texts("kingfisher") for rule in yaml.safe_load(text)["rules"]]


def _kingfisher_bare(work: Path, taken: set[str]) -> Path:
    """Kingfisher's rules file with the `taken` rules bare: expression, secret group and path, as the catalogue
    writes them (so which group is the secret is Kingfisher's reading, not `patterns`'s). `min_entropy` is -1
    because Kingfisher drops a value whose entropy is not above it, and at 0 that is still `****` and `aaaa`."""
    import yaml
    bare = [{key: rule[key] for key in ("name", "id", "pattern", "betterleaks_secret_group", "path") if key in rule}
            | {"min_entropy": -1} for rule in _kingfisher_rules() if rule["id"] in taken]
    rules = work / "kingfisher-bare" / "rules.yml"
    rules.parent.mkdir(exist_ok=True)
    rules.write_text(yaml.safe_dump({"rules": bare}, sort_keys=False, allow_unicode=True, width=10 ** 9),
                     encoding="utf-8")
    return rules


def _kingfisher_examples(work: Path, taken: set[str]) -> Path:
    """The examples Kingfisher gives its `taken` rules, each a file of `<rule id>/`: `pos-<n>.txt` holds a secret
    of the rule, `neg-<n>.txt` none."""
    folder = work / "kingfisher-examples"
    if not (folder / ".git").is_dir():
        for rule in _kingfisher_rules():
            for kind, key in (("pos", "examples"), ("neg", "negative_examples")) if rule["id"] in taken else ():
                for number, text in enumerate(rule.get(key) or []):
                    target = folder / rule["id"] / f"{kind}-{number}.txt"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(text, encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(folder)], check=True)
        subprocess.run(["git", "-C", str(folder), "add", "-A", "-f"], check=True)
    return folder


def _betterleaks(work: Path, project: Path, folder: Path, bare: Path) -> tuple[list[dict], int]:
    return measure.leaks(measure.tool("betterleaks", work), project, folder,
                         ("--config", str(bare), "--max-decode-depth", "0", "--max-archive-depth", "0",
                          "--ignore-gitleaks-allow", "--gitleaks-ignore-path", str(work / "no-betterleaksignore"))), 0


def _kingfisher(work: Path, project: Path, folder: Path, bare: Path) -> tuple[list[dict], int]:
    """`scan` of Kingfisher on the files of `project` as they are, with only the rules of `bare`, and how many
    matches it says its safe list dropped (`src/safe_list.rs`: no option turns it off, `--verbose` logs each)."""
    report = folder / "kingfisher.jsonl"
    run = subprocess.run(
        [str(measure.tool("kingfisher", work)), "scan", str(project), "--load-builtins=false", "--rules-path", str(bare),
         "--no-validate", "--no-dedup", "--no-base64", "--no-extract-archives", "--no-ignore", "--no-ignore-if-contains",
         "--git-history", "none", "--confidence", "low", "--no-update-check", "--verbose", "--format", "jsonl",
         "--output", str(report)], capture_output=True, timeout=measure.TIMEOUT)
    if run.returncode not in (0, 200):  # 200: it found something
        raise RuntimeError(f"kingfisher exit {run.returncode}: {run.stderr.decode(errors='replace')[-400:]}")
    found = [json.loads(line) for line in report.read_text(encoding="utf-8").splitlines() if line]
    report.unlink()
    return [measure._finding(project, os.path.relpath(item["finding"]["path"], project), item["finding"]["line"],
                             item["rule"]["id"], item["finding"]["snippet"]) for item in found if "finding" in item
            ], run.stderr.count(b"Skipping match: safe-list match")


BARE = {"betterleaks": (_betterleaks_bare, _betterleaks), "kingfisher": (_kingfisher_bare, _kingfisher)}
EXAMPLES = {"kingfisher": _kingfisher_examples}


def configurations(work: Path, source: str, taken: list[dict]) -> tuple[Path, Path, Path]:
    """Secretlint's configuration with its own rules, the same with every taken rule of `source`, and the
    configuration of `source`'s own tool with the same rules bare."""
    register = dict(patterns.load(), patterns=[])
    own = work / "own.secretlintrc.json"
    own.write_text(json.dumps({"rules": [{"id": rule_id} for rule_id in register["secretlint"]]}, indent=1),
                   encoding="utf-8")
    secretlintrc = work / f"{STEMS.get(source, source)}.secretlintrc.json"
    alone = {name: taken if name == source else [] for name in patterns.SOURCES}
    secretlintrc.write_text(json.dumps(patterns.configuration(register, alone), indent=1), encoding="utf-8")
    return own, secretlintrc, BARE[source][0](work, {entry["name"].split(":", 1)[1] for entry in taken})


def measured(source: str, project: Path, folder: Path, work: Path, own: Path, secretlintrc: Path, bare: Path) -> dict:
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
    raw["rules"] = [item for item in raw["rules"] if _named(source) in item["rule"]]
    found, filtered = BARE[source][1](work, project, folder, bare)
    raw[f"{source}_bare"] = [item for item in found if item["file"] in tracked_files]
    (folder / f"{STEMS.get(source, source)}.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return {"files": len(files), "seconds": seconds, "filtered": filtered,
            "findings": {engine: by_rule(raw[engine], source) for engine in ("rules", f"{source}_bare")}}


def _folder(work: Path, case: str) -> Path:
    """Where the raw findings of `case` stay: never inside the folder that is scanned."""
    return work / (f"{case}-rules" if case == "seeded" or case.endswith("-examples") else case)


def _same(item: dict, source: str) -> tuple[str, str, str]:
    """What rule 8 compares of a finding: its rule, its file and its value without the line breaks at its ends,
    which Betterleaks trims. Not the line: Betterleaks reports where the whole match starts, Secretlint the secret."""
    return _rule(item, source), item["file"], item["value"].strip("\n")


def _rule(item: dict, source: str) -> str:
    """The catalogue's id of a finding of either engine."""
    return item["rule"].rsplit(_named(source), 1)[-1]


def by_rule(items: list[dict], source: str) -> dict:
    """`{rule id: how many findings}`: the results hold no value, and the places stay in `<work>`."""
    return dict(sorted(collections.Counter(_rule(item, source) for item in items).items()))


def measure_all(arguments) -> int:
    work, source = arguments.work.resolve(), arguments.source
    (work / "no-betterleaksignore").mkdir(parents=True, exist_ok=True)
    taken, refused, unreported = candidates(source, patterns.catalogue(source))
    own, secretlintrc, bare = configurations(work, source, taken)
    ids = [entry["name"].split(":", 1)[1] for entry in taken]
    results: dict = {source: patterns.SOURCES[source]["version"], "taken": ids, "refused": refused,
                     "unreported": unreported, "cases": {}}
    places = [(case, measure._cases_module().fetched(case, work), work / case)
              for case in arguments.cases or measure.CASES]
    if arguments.seeded:
        places.append(("seeded", arguments.seeded.resolve(), _folder(work, "seeded")))
    if source in EXAMPLES:
        places.append((f"{source}-examples", EXAMPLES[source](work, set(ids)), _folder(work, f"{source}-examples")))
    for case, project, folder in places:
        folder.mkdir(parents=True, exist_ok=True)
        try:
            results["cases"][case] = measured(source, project, folder, work, own, secretlintrc, bare)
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
    work, source = arguments.work.resolve(), arguments.source
    stem, named, bare, examples = STEMS.get(source, source), _named(source), f"{source}_bare", f"{source}-examples"
    labels = json.loads((HERE / "labels.json").read_text(encoding="utf-8"))
    results = json.loads((HERE / "results" / f"{stem}.json").read_text(encoding="utf-8"))
    per_rule: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    differs: dict[str, list] = collections.defaultdict(list)
    harms: dict[str, list] = collections.defaultdict(list)  # rule 9: where it masks a `not_secret`
    projects: dict[str, set] = collections.defaultdict(set)  # the projects of its tokens the canary misses
    raws, queue, seconds = {}, [], collections.Counter()
    for case, row in results["cases"].items():
        if "error" in row:
            continue
        if case not in ("seeded", examples):  # rule 12 times the corpus
            seconds.update(row["seconds"])
        raws[case] = raw = json.loads((_folder(work, case) / f"{stem}.json").read_text(encoding="utf-8"))
        found = {engine: collections.Counter(_same(item, source) for item in raw[engine]) for engine in (bare, "rules")}
        lines = {_same(item, source): item["line"] for engine in found for item in raw[engine]}
        for engine, other in ((bare, "rules"), ("rules", bare)):
            more = found[engine] - found[other]  # the values one engine finds more
            if engine == "rules" and more.total() <= row.get("filtered", 0):
                continue  # rule 13: the reference says its own filter dropped that many matches
            for same, times in sorted(more.items()):
                differs[same[0]].append([case, same[1], lines[same], engine, times])
    for case, raw in raws.items():
        if case == "seeded":
            continue
        project = work / case if case == examples else work / case / "project"
        # of the examples, what is labelled is what a rule finds in one given as no secret of that rule
        first = {"canary": []} if case == examples else json.loads(
            (work / case / "secrets.json").read_text(encoding="utf-8"))
        known = _first_measure_labels(case, first, labels)
        for group in report.groups({"canary": first["canary"], "rules": raw["rules"]}, ENGINES):
            rules = {item.split(named, 1)[1] for item in group["rules"] if item.startswith("rules:")}
            if not rules or (case == examples and not Path(group["file"]).name.startswith("neg-")):
                continue
            key = f"{case}:{group['file']}:{group['line']}:{group['sha256']}"
            label = labels.get(key, {}).get("label") or next(
                (known[k] for file, line, sha256 in group["members"] for k in ((file, line), sha256) if k in known),
                None)
            missed = "canary" not in group["scanners"]
            for rule in rules:
                per_rule[rule][(label or "unlabelled") + ("" if missed else "+canary")] += 1
                if missed and label == "provider_token" and case != examples:
                    projects[rule].add(case)
                if label == "not_secret":
                    harms[rule].append([case, group["file"], group["line"]])
            if label is None:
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
    summary = {source: results[source], "refused": len(results["refused"]),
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
    parser.add_argument("--source", choices=sorted(patterns.SOURCES), default="betterleaks")
    parser.add_argument("--seeded", type=Path)
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    return report_all(arguments) if arguments.report else measure_all(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
