"""A catalogue's rules in Secretlint's engine: each taken rule on the corpus and the seeded values, beside its own tool.

    python -I benchmarks/secret-detection/measure_rules.py <work> [--source NAME] [--seeded FOLDER] [--out results.json] [case ...]
    python -I benchmarks/secret-detection/measure_rules.py <work> [--source NAME] --report [--queue queue.jsonl] [--out summary.json]

`--source`: a catalogue of `daodan.secrets.patterns.SOURCES` (`betterleaks`, the default, `kingfisher` or `titus`).
`--times` (rule 16): `time_rules.js`, run by the pinned Secretlint executable as Bun, times each taken entry alone on
every file of the corpus, and writes `--out`.

Measure: on each case of `measure.CASES`, fetched as `measure.py` does, Secretlint 14.1.0 with Secretlint's own rules
of the register (`own`, timed), with those plus every rule `daodan.secrets.patterns.entries` takes from the
catalogue with nothing left out (`rules`, timed) and with Daodan's configuration as built (`daodan`, timed: the rules
of every catalogue without those left out), and the catalogue's own tool with the same expressions, secret groups and
paths and nothing else of its rules (`<source>_bare`): Betterleaks 1.10.1 with the keywords too, without the rules'
filters, the catalogue's prefilter and filter, a project's `.betterleaksignore` or `betterleaks:allow`, decoding,
archives and validation; Kingfisher 2.22.0 without the rules' entropy and requirements, inline ignores, decoding,
archives, validation and deduplication; Titus 1.3.1 without the rules' entropy and requirements, its ignore list,
size limit, git history, extraction and validation (its deduplication, which no option turns off, as rule 15 says).
Nothing of a project runs; it needs `measure.py`'s fetch and its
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
their lines, wherever it is pointed (never the repository). Then, rule by rule, rules 7 to 10 and 12 to 17 of the README (16 from `results/titus-times.json`).
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import os
import re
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


def _titus_rules() -> list[dict]:
    """Titus's rules as its module holds them (`pkg/rule/rules/*.yml`), examples and all."""
    import io
    import yaml
    import zipfile
    with zipfile.ZipFile(io.BytesIO(patterns.files("titus")[0])) as module:
        return [rule for name in sorted(module.namelist()) if "/pkg/rule/rules/" in name and name.endswith(".yml")
                for rule in yaml.safe_load(module.read(name))["rules"]]


BARE_ID = "bare."  # Titus runs its own rules beside those of `--rules`: the taken ones go under this prefix


def _titus_bare(work: Path, taken: set[str]) -> Path:
    """A rules file of Titus with the `taken` rules bare: expression and `secret_group`, as the catalogue writes them,
    under `BARE_ID` (a score is required). No entropy and no requirements: a rule without them is not filtered."""
    import yaml
    bare = [{"name": rule["name"], "id": BARE_ID + rule["id"], "pattern": rule["pattern"], "base_score": 50}
            | ({"secret_group": rule["secret_group"]} if rule.get("secret_group") else {})
            for rule in _titus_rules() if rule["id"] in taken]
    rules = work / "titus-bare" / "rules.yml"
    rules.parent.mkdir(exist_ok=True)
    rules.write_text(yaml.safe_dump({"rules": bare}, sort_keys=False, allow_unicode=True, width=10 ** 9),
                     encoding="utf-8")
    return rules


def _titus_examples(work: Path, taken: set[str]) -> Path:
    """The examples Titus gives its `taken` rules, as `_kingfisher_examples` writes Kingfisher's."""
    folder = work / "titus-examples"
    if not (folder / ".git").is_dir():
        for rule in _titus_rules():
            for kind, key in (("pos", "examples"), ("neg", "negative_examples")) if rule["id"] in taken else ():
                for number, text in enumerate(rule.get(key) or []):
                    target = folder / rule["id"] / f"{kind}-{number}.txt"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(text, encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(folder)], check=True)
        subprocess.run(["git", "-C", str(folder), "add", "-A", "-f"], check=True)
    return folder


def _titus_secret(item: dict, groups: dict) -> str:
    """The secret of one match of Titus's JSON, as `SecretCapture` takes it; the whole match without a group."""
    import base64
    named = {name: base64.b64decode(value) for name, value in (item.get("NamedGroups") or {}).items()}
    positional = [base64.b64decode(value) for value in item.get("Groups") or []]
    wanted = groups.get(item["RuleID"])
    value = (named.get(wanted) if wanted in named else
             next((value for name, value in named.items() if name.lower() == "token"),
                  next(iter(named.values())) if len(named) == 1 else
                  positional[1] if len(positional) > 1 else positional[0] if positional else
                  base64.b64decode(item["Snippet"]["Matching"])))
    return value.decode("utf-8", "replace")


def _titus_scan(work: Path, project: Path, bare: Path, only: str = "") -> list[dict]:
    """The matches of Titus's JSON, from `scan` on the files of `project` (a folder, or one file) as they are, with
    only the rules of `bare` (`only`: one of them), each with its secret under `secret`."""
    import yaml
    groups = {rule["id"]: rule.get("secret_group") for rule in yaml.safe_load(bare.read_text("utf-8"))["rules"]}
    include = "^" + re.escape(BARE_ID + only) + "$" if only else "^" + re.escape(BARE_ID)
    run = subprocess.run(
        [str(measure.tool("titus", work)), "scan", str(project), "--rules", str(bare), "--rules-include", include,
         "--format", "json", "--output", ":memory:", "--context-lines", "0", "--accessibility", "public",
         "--ignore", os.devnull, "--max-file-size", str(1 << 40), "--quiet"],
        capture_output=True, timeout=measure.TIMEOUT)
    if run.returncode:
        raise RuntimeError(f"titus exit {run.returncode}: {run.stderr.decode(errors='replace')[-400:]}")
    return [dict(item, secret=_titus_secret(item, groups)) for item in json.loads(run.stdout or b"[]") or []]


def _titus(work: Path, project: Path, folder: Path, bare: Path) -> tuple[list[dict], int]:
    """`scan` of Titus on the files of `project` as they are, with only the rules of `bare`."""
    return [measure._finding(project, os.path.relpath(item["locations"][0]["absolute_path"], project),
                             item["Location"]["Source"]["Start"]["Line"], item["RuleID"].removeprefix(BARE_ID),
                             item["secret"]) for item in _titus_scan(work, project, bare)], 0


BLANKED = 50  # the most times one file is scanned again with what Titus reported blanked


def _titus_alone(work: Path, project: Path, bare: Path, raw: dict) -> list[dict]:
    """Rule 15: where `rules` finds a value of a rule in a file that Titus does not, Titus with that rule alone on a
    copy of that file, again and again with the matches it reported blanked (each byte a space, line breaks kept),
    until it reports nothing new: its findings take the place of the others of that rule and file. Alone, no other
    rule shares a value with it; blanked, no match it reported shares one with the next."""
    found = collections.defaultdict(set)
    for item in raw["titus_bare"]:
        found[item["rule"], item["file"]].add(item["value"].strip("\n"))
    more = {(_rule(item, "titus"), item["file"]) for item in raw["rules"]
            if item["value"].strip("\n") not in found[_rule(item, "titus"), item["file"]]}
    kept = [item for item in raw["titus_bare"] if (item["rule"], item["file"]) not in more]
    for rule, file in sorted(more):
        copy = work / "titus-alone" / Path(file).name
        copy.parent.mkdir(exist_ok=True)
        text = bytearray((project / file).read_bytes())
        for _ in range(BLANKED):
            copy.write_bytes(text)
            matches = _titus_scan(work, copy, bare, rule)
            if not matches:
                break
            for item in matches:
                offset = item["Location"]["Offset"]
                text[offset["Start"]:offset["End"]] = bytes(b if b == 0x0a else 0x20
                                                            for b in text[offset["Start"]:offset["End"]])
                kept.append(measure._finding(project, file, item["Location"]["Source"]["Start"]["Line"], rule,
                                             item["secret"]))
        copy.unlink(missing_ok=True)
    return kept


BARE = {"betterleaks": (_betterleaks_bare, _betterleaks), "kingfisher": (_kingfisher_bare, _kingfisher),
        "titus": (_titus_bare, _titus)}
EXAMPLES = {"kingfisher": _kingfisher_examples, "titus": _titus_examples}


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
    del raw["own"]
    if not folder.name.endswith("-examples-rules"):  # rule 17 reads what the configuration finds in the examples
        del raw["daodan"]
    raw["rules"] = [item for item in raw["rules"] if _named(source) in item["rule"]]
    found, filtered = BARE[source][1](work, project, folder, bare)
    raw[f"{source}_bare"] = [item for item in found if item["file"] in tracked_files]
    if source == "titus":
        raw["titus_bare"] = _titus_alone(work, project, bare, raw)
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


def times_all(arguments) -> int:
    """Rule 16: `time_rules.js`, run by the pinned Secretlint executable as Bun, on every taken entry of the source and
    every case of the corpus."""
    work, source = arguments.work.resolve(), arguments.source
    taken, _refused, _unreported = candidates(source, patterns.catalogue(source))
    entries = work / f"{STEMS.get(source, source)}-entries.json"
    entries.write_text(json.dumps(taken), encoding="utf-8")
    projects = [str(measure._cases_module().fetched(case, work)) for case in arguments.cases or measure.CASES]
    subprocess.run([str(measure.tool("secretlint-14.1.0", work)), "run", str(HERE / "time_rules.js"), str(entries),
                    str(arguments.out), *projects], env={**measure._environment(), "BUN_BE_BUN": "1"}, check=True)
    return 0


def _needless(raw: dict | None, source: str) -> set[str]:
    """Rule 17: the rules each of whose examples that hold a secret (`pos-*`, as the reference reads its secret) holds a
    finding of Daodan's configuration as built, without the source's rules, that holds that secret."""
    if raw is None:
        return set()
    masked = collections.defaultdict(list)
    for item in raw["daodan"]:
        masked[item["file"]].append(item["value"])
    examples = collections.defaultdict(lambda: collections.defaultdict(set))
    for item in raw[f"{source}_bare"]:
        rule_folder, name = item["file"].split("/", 1)
        if name.startswith("pos-") and item["rule"] == rule_folder:
            examples[item["rule"]][item["file"]].add(item["value"])
    return {rule for rule, files in examples.items()
            if all(any(secret in value for value in masked[file]) for file, secrets in files.items() for secret in secrets)}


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
        if source == "titus":  # rule 15: Titus reports a value once per file and rule
            found = {engine: collections.Counter(set(counter)) for engine, counter in found.items()}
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
    slow, needless = {}, set()
    if source == "titus":
        for entry in json.loads((HERE / "results" / f"{stem}-times.json").read_text(encoding="utf-8")):
            if entry["slowest"] > 1000:  # rule 16
                slow[entry["name"].split(":", 1)[1]] = [entry["slowest"], entry["slowestFile"]]
        needless = _needless(raws.get(examples), source)
    decided = differs.keys() | harms.keys() | slow.keys() | needless  # rules 8, 9, 16 and 17 need no label
    queue = [item for item in queue if not decided.issuperset(item["rules"])]
    ratio = round(seconds["daodan"] / seconds["own"], 2) if seconds["own"] and "daodan" in seconds else None
    decisions = {}
    for rule in results["taken"]:
        counts = per_rule.get(rule, collections.Counter())
        if rule in differs:
            decision = "out: the engines differ (8)"
        elif rule in harms:
            decision = "out: masks a not_secret (9)"
        elif rule in slow:
            decision = "out: over 1 s on one file (16)"
        elif rule in needless:
            decision = "out: the configuration masks its examples (17)"
        elif any(label.startswith("unlabelled") for label in counts):
            decision = "pending: unlabelled findings"
        elif ratio is None or ratio > 1.5:
            decision = "the owner chooses: time (12)"
        else:
            decision = "taken (7, 10)"
        decisions[rule] = {"decision": decision, "findings": dict(sorted(counts.items())),
                           "token_projects": sorted(projects[rule]), "not_secret": harms.get(rule, [])[:10],
                           "differs": len(differs.get(rule, [])), "differs_first": differs.get(rule, [])[:10]}
        if rule in slow:
            decisions[rule]["slowest"] = slow[rule]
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
    parser.add_argument("--times", action="store_true")
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    return report_all(arguments) if arguments.report else times_all(arguments) if arguments.times else measure_all(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
