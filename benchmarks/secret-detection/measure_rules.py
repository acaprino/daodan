"""A catalogue's rules in Daodan's engine: each taken rule on the corpus and the seeded values, beside its own tool.

    python -I benchmarks/secret-detection/measure_rules.py <work> [--source NAME] [--seeded FOLDER] [--out results.json] [case ...]
    python -I benchmarks/secret-detection/measure_rules.py <work> [--source NAME] --report [--queue queue.jsonl] [--out summary.json]
    python -I benchmarks/secret-detection/measure_rules.py <work> --times [--out engine-times.json] [case ...]

`--source`: a catalogue of `daodan.secrets.patterns.SOURCES` (`betterleaks`, the default, `kingfisher` or `titus`).

Measure (rules 18 and 19): on each case of `measure.CASES`, fetched as `measure.py` does, Daodan's engine
(`daodan.secrets.engine`) with every rule `patterns.engine_rule` writes from the catalogue, with nothing left out
(`rules`, each rule timed on each file), and the catalogue's own tool with the same expressions, secret groups and
paths and nothing else of its rules (`<source>_bare`): Betterleaks 2.0.3 with the keywords too, without the rules'
filters, the catalogue's prefilter and filter, an ignore file, allow markers (`betterleaks:allow`), decoding,
archives and validation; Kingfisher 2.22.0 without the rules' entropy and requirements, inline ignores, decoding,
archives, validation and deduplication; Titus 1.3.1 without the rules' entropy and requirements, its ignore list,
size limit, git history, extraction and validation (its deduplication, which no option turns off, as rule 15 says).
The bare tool's findings of the measure before (`<work>/<case>/<stem>.json`, of Secretlint's pattern rule, at commit
`c29f5a1f`) are read again for the rules they hold when that measure is of the same version of the catalogue; the
others run in the bare tool now. Nothing of a project runs; it needs `measure.py`'s fetch and its
`<work>/<case>/secrets.json`. The raw findings stay in `<work>/<case>/<stem>-engine.json` (the seeded ones in
`<work>/seeded-rules`, the examples' in `<work>/<source>-examples-rules`; `<stem>`: `rules` for Betterleaks, else the
catalogue's name); the results hold how many each rule has, and no value. `--seeded` adds the folder `seeded.py`
writes as the case `seeded`. A catalogue that gives its rules examples (Kingfisher and Titus: `examples` and
`negative_examples`) adds them as the case `<source>-examples`, each example a file of
`<work>/<source>-examples/<rule id>/`.

Report: the findings of each taken rule, grouped with the canary preset's findings of `measure.py`
(`<work>/<case>/secrets.json`) as `report.groups` groups them. A group takes the label of a group of the first measure
that shares a place or a value with it, else of `labels.json` under its own key; of the examples, only what a rule
finds in one the catalogue gives as no secret of that rule is labelled. `--queue` writes the unlabelled ones, with
their lines, wherever it is pointed (never the repository). Then, rule by rule, rules 7 to 10, 13 to 15, 17, 19 and
24 of the README, 17 and 24 as rule 32 reads them: on intervals, with the catalog's placeholders on both sides.

`--times` (rule 20): the engine with Daodan's configuration, timed on the corpus.
"""
from __future__ import annotations

import argparse
import collections
import functools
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

from daodan.secrets import catalog, engine, patterns  # noqa: E402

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
    """The rules `entries` takes with nothing left out, the reason of each refused one, and those the catalogue
    never reports alone that the register does not name as secrets (`components`, or `except` for a part a harm
    keeps out: it is measured again as the other rules left out are)."""
    block = patterns.load()[source]
    parts = {rule["id"] for rule in rules if rule.get("skipReport")}
    components = [*block.get("components", []), *sorted(parts & set(block.get("except", {})))]
    taken = patterns.entries({source: {"except": {}, "components": components}}, source, rules)
    names = {entry["name"] for entry in taken}
    refused, unreported = {}, []
    for rule in rules:
        if f"{source}:{rule['id']}" in names:
            continue
        if rule.get("skipReport"):
            unreported.append(rule["id"])
        else:
            refused[rule["id"]] = patterns.engine_rule(rule, source)
    return taken, refused, unreported


def _betterleaks_bare(work: Path, taken: set[str]) -> Path:
    """Betterleaks's configuration with the `taken` rules bare: expression, keywords, value group and path."""
    lines = []
    for rule in patterns.catalogue("betterleaks"):
        if rule["id"] not in taken:
            continue
        assert "'''" not in rule["regex"]
        lines += ["[[rules]]", f"id = {json.dumps(rule['id'])}", f"regex = '''{rule['regex']}'''",
                  f"keywords = {json.dumps(rule.get('keywords', []))}"]
        lines += [f"valueGroup = {rule['valueGroup']}"] if "valueGroup" in rule else []
        lines += [f"path = '''{rule['path']}'''"] if "path" in rule else []
        lines.append("")
    toml = work / "rules.betterleaks.toml"
    toml.write_text("\n".join(lines), encoding="utf-8")
    return toml


def _kingfisher_rules() -> list[dict]:
    import yaml
    return [rule for text in patterns.files("kingfisher") for rule in yaml.safe_load(text)["rules"]]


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


def _examples(work: Path, source: str, rules: list[dict], taken: set[str]) -> Path:
    """The examples the catalogue gives its `taken` rules, each a file of `<rule id>/`: `pos-<n>.txt` holds a secret
    of the rule, `neg-<n>.txt` none. A rule whose folder is there keeps it."""
    folder = work / f"{source}-examples"
    written = False
    for rule in rules:
        if rule["id"] not in taken or (folder / rule["id"]).is_dir():
            continue
        for kind, key in (("pos", "examples"), ("neg", "negative_examples")):
            for number, text in enumerate(rule.get(key) or []):
                target = folder / rule["id"] / f"{kind}-{number}.txt"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8")
                written = True
    if not (folder / ".git").is_dir():
        subprocess.run(["git", "init", "-q", str(folder)], check=True)
    if written:
        subprocess.run(["git", "-C", str(folder), "add", "-A", "-f"], check=True)
    return folder


def _kingfisher_examples(work: Path, taken: set[str]) -> Path:
    return _examples(work, "kingfisher", _kingfisher_rules(), taken)


def _betterleaks(work: Path, project: Path, folder: Path, bare: Path) -> tuple[list[dict], int]:
    """`filesystem` of Betterleaks 2.0 on `project` with only the rules of `bare` (`cmd/directory.go`): no decoding,
    no archives, no allow markers; it reads an ignore file only when told (`--ignore-file`). Its JSON report
    (`report/finding.go`) gives the value it takes (`match.value`) and the line where the whole match starts."""
    report = folder / "betterleaks.json"
    try:
        run = subprocess.run([str(measure.tool("betterleaks", work)), "filesystem", str(project), "--config", str(bare),
                              "--no-banner", "--output", str(report), "--exit-code", "0", "--log-level", "error",
                              "--max-decode-depth", "0", "--max-archive-depth", "0", "--no-allow-signatures"],
                             capture_output=True, timeout=measure.TIMEOUT)
        if run.returncode:
            raise RuntimeError(f"betterleaks exit {run.returncode}: {run.stderr.decode(errors='replace')[-400:]}")
        found = json.loads(report.read_text(encoding="utf-8"))["findings"]
    finally:
        report.unlink(missing_ok=True)
    out = []
    for item in found:
        file = os.path.relpath(item["location"]["path"], project)
        if not file.startswith(".git/"):
            out.append(measure._finding(project, file, item["location"].get("start_line", 0), item["rule_id"],
                                        item["match"]["value"]))
    return out, 0


def _kingfisher(work: Path, project: Path, folder: Path, bare: Path) -> tuple[list[dict], int]:
    """`scan` of Kingfisher on the files of `project` as they are, with only the rules of `bare`, and how many
    matches it says its safe list dropped (`src/safe_list.rs`: no option turns it off, `--verbose` logs each)."""
    report = folder / "kingfisher.jsonl"
    try:
        run = subprocess.run(
            [str(measure.tool("kingfisher", work)), "scan", str(project), "--load-builtins=false", "--rules-path", str(bare),
             "--no-validate", "--no-dedup", "--no-base64", "--no-extract-archives", "--no-ignore", "--no-ignore-if-contains",
             "--git-history", "none", "--confidence", "low", "--no-update-check", "--verbose", "--format", "jsonl",
             "--output", str(report)], capture_output=True, timeout=measure.TIMEOUT)
        if run.returncode not in (0, 200):  # 200: it found something
            raise RuntimeError(f"kingfisher exit {run.returncode}: {run.stderr.decode(errors='replace')[-400:]}")
        found = [json.loads(line) for line in report.read_text(encoding="utf-8").splitlines() if line]
    finally:
        report.unlink(missing_ok=True)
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
    return _examples(work, "titus", _titus_rules(), taken)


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


SLOW = 0.05  # seconds of one rule on one file below which the engine measure keeps no time


def _engine(rules: list[dict]) -> engine.Engine:
    return engine.Engine(patterns.rules_of(rules))


def engine_scan(scanner: engine.Engine, project: Path, files: list[str], source: str) -> tuple[list[dict], dict]:
    """The findings of `scanner` on `files` of `project`, as `Engine.findings` makes them, each with its interval in
    the file's UTF-8 (`start`, `end`), each rule timed on each file (rule 19): `{rule id: [seconds, file]}` where a rule
    took more than `SLOW`. A value the scanner's placeholders take is dropped, as `Engine.findings` drops it. A file with
    a NUL in its first 8 kB is binary and not read, as Betterleaks does; a text is read as UTF-8 without its BOM, as
    Secretlint does."""
    found, slowest, placeholder = [], {}, scanner._placeholder
    for name in files:
        data = (project / name).read_bytes()
        if b"\0" in data[:8192]:
            continue
        text = data.decode("utf-8", "replace").removeprefix("\ufeff")
        encoded = text.encode("utf-8", "surrogatepass")
        lowered = encoded.lower()
        for compiled in scanner._candidates(text, name):
            start = time.perf_counter()
            spans = engine.spans_of(compiled, encoded, lowered, name)
            took = time.perf_counter() - start
            rule = compiled.rule.name.split(":", 1)[1]
            if took > max(SLOW, slowest.get(rule, [0])[0]):
                slowest[rule] = [round(took, 3), name]
            for begin, end in spans:
                value = encoded[begin:end].decode("utf-8", "surrogatepass")
                if end > begin and not (placeholder and placeholder(value)):
                    found.append(dict(measure._finding(project, name, encoded.count(b"\n", 0, begin) + 1,
                                                       _named(source) + rule, value), start=begin, end=end))
    return found, slowest


def _placeholders() -> engine.Placeholders:
    """The placeholders of the shipped catalog (rule 22), which `Engine.findings` drops in every rule's secret."""
    policy = catalog.read(patterns.RULES)["placeholders"]
    return engine.Placeholders(tuple(policy["matches"]), tuple(policy["contains"]))


@functools.cache
def _configured(source: str) -> engine.Engine:
    """The engine with the rules Daodan's register takes from every catalogue but `source`, and the catalog's
    placeholders (rules 17 and 24, as rule 32 reads them)."""
    return engine.Engine((rule for rule in patterns.rules(by_origin=True) if not rule.name.startswith(source + ":")),
                         _placeholders())


def measured_engine(source: str, project: Path, folder: Path, work: Path, scanner: engine.Engine, ids: set[str],
                    new_bare: Path | None, bare: Path, before: dict) -> dict:
    """`measured` with the engine in the place of Secretlint (`rules`), beside the bare tool's findings of the measure
    before; the rules of `new_bare`, which were not in it, run in the bare tool now."""
    stem, named = STEMS.get(source, source), f"{source}_bare"
    files = measure.tracked(project)
    tracked_files = set(files)
    first = folder / f"{stem}.json"  # the bare tool's findings of the measure before, when there is one
    raw = json.loads(first.read_text(encoding="utf-8")) if first.is_file() else {named: []}
    raw[named] = [item for item in raw[named] if item["rule"] in ids]
    # without the measure before of this version, every rule runs in the bare tool; so do they on the examples, where
    # the new rules bring files the measure before did not read
    again = not before or not first.is_file() or (new_bare is not None and folder.name.endswith("-examples-rules"))
    if again:
        raw[named] = []
    filtered = 0 if again else before.get("filtered", 0)
    run = bare if again else new_bare
    if run is not None:
        found, more = BARE[source][1](work, project, folder, run)
        raw[named] += [item for item in found if item["file"] in tracked_files]
        filtered += more
    start = time.monotonic()
    raw["rules"], slowest = engine_scan(scanner, project, files, source)
    seconds = round(time.monotonic() - start, 2)
    if source == "titus":
        raw["titus_bare"] = _titus_alone(work, project, bare, raw)
        # rules 17 and 24: the engine with the other catalogues, Secretlint's included, where `rules` finds something
        raw["daodan"] = engine_scan(_configured(source), project, sorted({item["file"] for item in raw["rules"]}),
                                    source)[0]
    (folder / f"{stem}-engine.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return {"files": len(files), "seconds": {"engine": seconds}, "filtered": filtered, "slowest": slowest,
            "findings": {engine_name: by_rule(raw[engine_name], source) for engine_name in ("rules", named)}}


def measure_all(arguments) -> int:
    """Rules 18 and 19: the engine with every rule `engine_rule` writes, beside the bare tool."""
    work, source = arguments.work.resolve(), arguments.source
    stem = STEMS.get(source, source)
    rules = patterns.catalogue(source)
    taken, refused, unreported = candidates(source, rules)
    ids = {entry["name"].split(":", 1)[1] for entry in taken}
    first = HERE / "results" / f"{stem}.json"
    before = json.loads(first.read_text(encoding="utf-8")) if first.is_file() else {}
    if before.get(source) != patterns.SOURCES[source]["version"]:  # another version's tool and expressions
        before = {"taken": [], "cases": {}}
    new = ids - set(before["taken"])
    bare = BARE[source][0](work, ids)
    new_bare = None
    if new:
        (work / "engine-new").mkdir(exist_ok=True)
        new_bare = BARE[source][0](work / "engine-new", new)
    start = time.monotonic()
    scanner = _engine(taken)
    results: dict = {source: patterns.SOURCES[source]["version"], "taken": sorted(ids), "new": sorted(new),
                     "refused": refused, "unreported": unreported, "compiled_seconds": round(time.monotonic() - start, 2),
                     "cases": {}}
    places = [(case, measure._cases_module().fetched(case, work), work / case)
              for case in arguments.cases or measure.CASES]
    if arguments.seeded:
        places.append(("seeded", arguments.seeded.resolve(), _folder(work, "seeded")))
    if source in EXAMPLES:
        places.append((f"{source}-examples", EXAMPLES[source](work, ids), _folder(work, f"{source}-examples")))
    for case, project, folder in places:
        row = before["cases"].get(case, {})
        folder.mkdir(parents=True, exist_ok=True)
        try:
            results["cases"][case] = measured_engine(source, project, folder, work, scanner, ids, new_bare, bare, row)
        except Exception as error:  # one project that cannot be read is a row with its cause, not the end of the run
            results["cases"][case] = {"error": f"{type(error).__name__}: {error}"[:400]}
        row = results["cases"][case]
        print(case, row.get("seconds"), {k: sum(v.values()) for k, v in row.get("findings", {}).items()}
              or row.get("error"), flush=True)
    if arguments.out:
        arguments.out.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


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


def engine_times(arguments) -> int:
    """Rule 20: the engine with Daodan's configuration (the rules the register takes from every catalogue), compiled
    once and timed on every case of the corpus, one text at a time as `secret_mask` masks: in all, and on the file of
    each case where it is slowest."""
    work = arguments.work.resolve()
    start = time.monotonic()
    scanner = patterns.scanner()
    results: dict = {"rules": len(scanner.rules), "compiled_seconds": round(time.monotonic() - start, 2), "cases": {}}
    for case in arguments.cases or measure.CASES:
        project = measure._cases_module().fetched(case, work)
        took, slowest = 0.0, [0.0, ""]
        for name in measure.tracked(project):
            data = (project / name).read_bytes()
            if b"\0" in data[:8192]:
                continue
            start = time.perf_counter()
            scanner.findings(data.decode("utf-8", "replace").removeprefix("\ufeff"), name)
            one = time.perf_counter() - start
            took += one
            if one > slowest[0]:
                slowest = [round(one, 3), name]
        results["cases"][case] = {"seconds": round(took, 2), "slowest": slowest}
        print(case, results["cases"][case], flush=True)
    results["seconds"] = round(sum(row["seconds"] for row in results["cases"].values()), 1)
    if arguments.out:
        arguments.out.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


def _covered(span: tuple[int, int], spans: list[tuple[int, int]]) -> bool:
    """Interval cover, by a sweep over `spans` sorted by their start: whether their union holds every byte of `span`."""
    reach, end = span
    for begin, finish in sorted(spans):
        if begin > reach:
            break
        reach = max(reach, finish)
    return reach >= end


def _spans(items: list[dict]) -> dict[str, list[tuple[int, int]]]:
    """The intervals of `items` in each file."""
    spans = collections.defaultdict(list)
    for item in items:
        spans[item["file"]].append((item["start"], item["end"]))
    return spans


def _left(items: list[dict], spans: dict, placeholder) -> list[dict]:
    """Rule 32: the findings of `items` that the intervals `spans` (of Daodan's configuration without the source's
    rules) leave or leave in part, in the same file; a value the catalog's placeholders take is masked by neither."""
    return [item for item in items if not placeholder(item["value"])
            and not _covered((item["start"], item["end"]), spans.get(item["file"], []))]


def _needless(raw: dict | None, source: str) -> set[str]:
    """Rule 17, as rule 32 reads it: the rules each of whose examples that hold a secret (`pos-*` of the rule's own
    folder) the configuration without the source's rules masks wherever the rule does (`_left`). A rule rule 8 does not
    keep out finds there the values the reference finds."""
    if raw is None:
        return set()
    found = collections.defaultdict(list)
    for item in raw["rules"]:
        rule, (folder, name) = _rule(item, source), item["file"].split("/", 1)
        if rule == folder and name.startswith("pos-"):
            found[rule].append(item)
    placeholder, spans = _placeholders().compiled(), _spans(raw["daodan"])
    return {rule for rule, items in found.items() if not _left(items, spans, placeholder)}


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
    stem += "-engine"
    labels = json.loads((HERE / "labels.json").read_text(encoding="utf-8"))
    results = json.loads((HERE / "results" / f"{stem}.json").read_text(encoding="utf-8"))
    per_rule: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    differs: dict[str, list] = collections.defaultdict(list)
    harms: dict[str, list] = collections.defaultdict(list)  # rule 9: where it masks a `not_secret`
    projects: dict[str, set] = collections.defaultdict(set)  # the projects of its tokens the canary misses
    # rules 23 and 24 (32): by label, the places of the corpus where a rule masks what the configuration leaves, and
    # the negative examples where it does
    alone: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    negatives: collections.Counter = collections.Counter()
    placeholder = _placeholders().compiled()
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
        at, spans = collections.defaultdict(list), _spans(raw["daodan"]) if source == "titus" else {}
        for item in raw["rules"]:
            at[item["file"], item["line"], item["sha256"]].append(item)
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
                if source == "titus" and _left([item for member in dict.fromkeys(group["members"])
                                                for item in at.get(member, []) if _rule(item, source) == rule],
                                               spans, placeholder):
                    if case == examples:
                        negatives[rule] += 1
                    else:
                        alone[rule][label or "unlabelled"] += 1
            if label is None:
                lines = (project / group["file"]).read_text(encoding="utf-8", errors="replace").splitlines()
                line = lines[group["line"] - 1][:300] if 0 < group["line"] <= len(lines) else ""
                queue.append({"key": key, "rules": sorted(rules), "line": line, "value": group["value"][:120]})
    slow, needless = {}, set()
    for case, row in results["cases"].items():  # rule 19: the engine's time of each rule alone on one file
        for rule, (took, file) in row.get("slowest", {}).items() if case not in ("seeded", examples) else ():
            if took > 1 and took > slow.get(rule, [0])[0]:
                slow[rule] = [took, f"{case}/{file}"]
    if source == "titus":
        needless = _needless(raws.get(examples), source)
    # rules 8, 9, 16 and 17 need no label; rule 24 the labels of what a rule rule 17 leaves out masks alone
    decided = differs.keys() | harms.keys() | slow.keys() | {rule for rule in needless if not alone[rule]}
    queue = [item for item in queue if not decided.issuperset(item["rules"])]
    decisions = {}
    for rule in results["taken"]:
        counts = per_rule.get(rule, collections.Counter())
        if rule in differs:
            decision = "out: the engines differ (8)"
        elif rule in harms:
            decision = "out: masks a not_secret (9)"
        elif rule in slow:
            decision = "out: over 1 s on one file (16)"
        elif rule in needless and alone[rule]["provider_token"]:
            decision = ("out: alone it masks a provider_token of the corpus, and a negative example (23, 24)"
                        if negatives[rule] else "taken: alone it masks a provider_token of the corpus (24)")
        elif rule in needless and alone[rule]["unlabelled"]:
            decision = "pending: unlabelled findings"
        elif rule in needless:
            decision = "out: the configuration masks its examples (17)"
        elif any(label.startswith("unlabelled") for label in counts):
            decision = "pending: unlabelled findings"
        else:  # rule 20 reads the time of the whole configuration
            decision = "taken (7, 10, 18)"
        decisions[rule] = {"decision": decision, "findings": dict(sorted(counts.items())),
                           "token_projects": sorted(projects[rule]), "not_secret": harms.get(rule, [])[:10],
                           "differs": len(differs.get(rule, [])), "differs_first": differs.get(rule, [])[:10]}
        if rule in slow:
            decisions[rule]["slowest"] = slow[rule]
        if alone[rule] or negatives[rule]:
            decisions[rule].update(alone=dict(sorted(alone[rule].items())), negatives_left=negatives[rule])
    summary = {source: results[source], "refused": len(results["refused"]),
               "unreported": len(results["unreported"]), "taken": len(results["taken"]), "seconds": dict(seconds),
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
    parser.add_argument("--source", choices=sorted(BARE), default="betterleaks")
    parser.add_argument("--seeded", type=Path)
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--times", action="store_true")
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    if arguments.report:
        return report_all(arguments)
    if arguments.times:
        return engine_times(arguments)
    return measure_all(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
