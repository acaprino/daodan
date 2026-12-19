"""What a change of the catalog loses and gains (rule 29 of the README): values sampled from the variants it changes.

    python -I benchmarks/secret-detection/containment.py <before catalog> [<after catalog>] [--n 150] [--drop ORIGIN ...]
        [--keepers] [--catalogue FILE ...] [--out FILE]

The catalogs are files of `daodan/data/secret-patterns.json`'s shape; the after one defaults to the shipped catalog
(`git show <commit>:daodan/data/secret-patterns.json` gives an earlier one). For each identity whose variants differ
(their expression, secret, keywords, path or offset; the origins aside), `--n` strings are sampled from each variant
the other catalog lacks (`hypothesis.from_regex`, derandomized, so every run samples the same, as rule 23 sampled
Gitleaks's rules) and the variant alone finds its secret in them; the other catalog then covers that secret `whole`,
in `part` or `none` of it. `lost` rows sample the before catalog's variants against the after catalog, `gained` rows the
reverse. `--drop ORIGIN` samples instead the after catalog's variants of only that origin (`titus:np.adobe.1`) against
the after catalog without them: what leaving the rule out loses (rule 17's question, on sampled values).

`--keepers`: for each value a `lost` or `--drop` row leaves, the rules of the pinned catalogues that alone mask its secret
whole, counted by origin, whether the register takes them or leaves them out (`patterns.catalogue`, each rule written by
`patterns.engine_rule`; `--catalogue`: their files already fetched, each taken by its sha256): the rule that would keep
it. A variant scoped to a path is not sampled (`path`), nor one whose expression Python's parser cannot read (`error`):
both are counted. The expression is written as Python's parser reads it by `translate._normalized`, the step
`translate.re2` takes before it parses (`\\z`, `\\x{…}`); a construct Python reads otherwise only moves the samples,
which the variant itself, in RE2, then finds or not. Synthetic strings only, generated at run time and never written;
the result holds counts. The sampler is Hypothesis's, which the tests already use: no generator is written here.
Importing a module before the first sample can change what Hypothesis draws, so every module is imported first.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from hypothesis import HealthCheck, Phase, given, settings, strategies as st  # noqa: E402

from daodan.secrets import catalog, engine, patterns, translate  # noqa: E402

NAME = "example.txt"
SAME = ("expression", "take", "keywords", "path", "behind", "line", "prefer_over")
SOURCES = ("betterleaks", "gitleaks", "kingfisher", "titus")  # the catalogues whose rules can keep a lost value


def _key(variant: dict) -> str:
    return json.dumps({field: variant.get(field) for field in SAME}, sort_keys=True)


def samples(expression: str, n: int) -> list[str]:
    compiled = re.compile(translate._normalized(expression), re.ASCII)  # noqa: SLF001 - the one RE2-to-Python step
    found: list[str] = []

    @settings(max_examples=n, derandomize=True, database=None, deadline=None, phases=[Phase.generate],
              suppress_health_check=list(HealthCheck))
    @given(st.from_regex(compiled, fullmatch=True))
    def collect(value):
        found.append(value)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        collect()
    return found


def covered(span: tuple[int, int], spans: list[tuple[int, int]]) -> int:
    """How many characters of `span` the `spans` cover."""
    return sum(max(0, min(span[1], end) - max(span[0], start)) for start, end in _merged(spans))


def _merged(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[list[int]] = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [(start, end) for start, end in merged]


def _placeholders(policy: dict) -> engine.Placeholders:
    return engine.Placeholders(tuple(policy["matches"]), tuple(policy["contains"]))


def _alone(identity: str, variant: dict, policy: dict) -> engine.Engine:
    alone = {field: value for field, value in variant.items() if field != "prefer_over"}  # names another identity
    return engine.Engine(catalog.rules({"rules": {identity: [alone]}}), _placeholders(policy))


def keepers(fetched: list[Path], policy: dict) -> engine.Engine:
    """Every rule of the pinned catalogues the engine runs, each under its origin, with the placeholders and no
    decoding."""
    written = []
    for source in SOURCES:
        for rule in patterns.catalogue(source, fetched):
            entry = patterns.engine_rule(rule, source)
            if isinstance(entry, dict):
                written.append(entry)
    return engine.Engine(patterns.rules_of(written), _placeholders(policy))


def sample_row(identity: str, variant: dict, policy: dict, other: engine.Engine, n: int,
               every: engine.Engine | None = None) -> dict:
    row = {"from": variant["from"], "samples": 0, "found": 0, "whole": 0, "part": 0, "none": 0}
    if variant.get("path"):
        return dict(row, skipped="path")
    try:
        generated = samples(variant["expression"], n)
    except Exception as error:  # noqa: BLE001 - the sampler's refusal is reported, never hidden
        return dict(row, skipped=f"error: {type(error).__name__}: {str(error)[:100]}")
    alone, kept_by = _alone(identity, variant, policy), collections.Counter()
    for text in generated:
        row["samples"] += 1
        mine = [(hit.start, hit.end) for hit in alone.findings(text, NAME)]
        if not mine:
            continue
        row["found"] += 1
        spans = [(hit.start, hit.end) for hit in other.findings(text, NAME)]
        size = sum(end - start for start, end in mine)
        kept = sum(covered(span, spans) for span in mine)
        row["whole" if kept == size else "part" if kept else "none"] += 1
        if every is not None and kept < size:
            by_rule = collections.defaultdict(list)
            for hit in every.findings(text, NAME):
                by_rule[hit.rule].append((hit.start, hit.end))
            kept_by.update(origin for origin, found in by_rule.items()
                           if sum(covered(span, found) for span in mine) == size)
    if every is not None:
        row["kept_by"] = dict(kept_by.most_common())
    return row


def changed(before: dict, after: dict) -> dict[str, tuple[list[dict], list[dict]]]:
    """Each identity whose variants differ: (variants only before, variants only after)."""
    out = {}
    for identity in sorted(set(before["rules"]) | set(after["rules"])):
        old = {_key(v): v for v in before["rules"].get(identity, [])}
        new = {_key(v): v for v in after["rules"].get(identity, [])}
        if set(old) != set(new):
            out[identity] = ([old[k] for k in old if k not in new], [new[k] for k in new if k not in old])
    return out


def without(data: dict, origins: set[str]) -> tuple[dict, list[tuple[str, dict]]]:
    """`data` without the variants of only `origins`, and those variants."""
    rules, dropped = {}, []
    for identity, variants in data["rules"].items():
        kept = []
        for variant in variants:
            (dropped.append((identity, variant)) if set(variant["from"]) <= origins else kept.append(variant))
        if kept:
            rules[identity] = kept
    return dict(data, rules=rules), dropped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path, nargs="?", default=catalog.RULES)
    parser.add_argument("--n", type=int, default=150)
    parser.add_argument("--drop", action="append", default=[])
    parser.add_argument("--keepers", action="store_true")
    parser.add_argument("--catalogue", action="append", type=Path, default=[])
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    before, after = catalog.read(arguments.before), catalog.read(arguments.after)
    every = keepers(arguments.catalogue, after["placeholders"]) if arguments.keepers else None
    result: dict = {"n": arguments.n, "before": before["sha256"], "after": after["sha256"]}
    if arguments.drop:
        rest, dropped = without(after, set(arguments.drop))
        other = catalog.compile_catalog(rest)
        result["dropped"] = {}
        for identity, variant in dropped:
            row = sample_row(identity, variant, after["placeholders"], other, arguments.n, every)
            result["dropped"].setdefault(identity, []).append(row)
            print(identity, row, flush=True)
    else:
        engines = {"before": catalog.compile_catalog(before), "after": catalog.compile_catalog(after)}
        result["identities"] = {}
        for identity, (only_before, only_after) in changed(before, after).items():
            entry = {"lost": [sample_row(identity, v, before["placeholders"], engines["after"], arguments.n, every)
                              for v in only_before],
                     "gained": [sample_row(identity, v, after["placeholders"], engines["before"], arguments.n)
                                for v in only_after]}
            result["identities"][identity] = entry
            lost = sum(row["part"] + row["none"] for row in entry["lost"])
            gained = sum(row["part"] + row["none"] for row in entry["gained"])
            print(identity, "lost", lost, "gained", gained, flush=True)
    if arguments.out:
        arguments.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
