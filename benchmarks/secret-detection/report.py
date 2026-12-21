"""The findings of `measure.py` grouped as secrets, the queue to label, and the counts the decision rule reads.

    python -I benchmarks/secret-detection/report.py <work> [--queue queue.jsonl] [--out results.json]

A secret is a group of findings on the same file and line, or with the same value. `--queue` writes, in `<work>`
or wherever it is pointed (never the repository: it holds the lines), every group that needs a label: each one
`daodan` or `canary` reports, and each one a second opinion reports that `daodan` lacks. `labels.json` beside this
file holds the labels by key (`case:file:line:sha256`); `--out` writes the counts, by label and by scanner.

Two counts answer two questions. `found_by_<scanner>` is detection: the scanner has a finding in the group, however
little of the value it spans. `masked_whole_by_daodan` is masking: every place each member's value is written in its
file comes out of `secret_mask.masked` masked, a line break aside (a mask keeps it), with or without a finding of
Daodan's in the group. A group none of whose values is written in a text file (a binary file, a value a scanner
decoded) is `not_in_text`: it still counts in `found_by_<scanner>`, and `masked_whole_by_daodan` leaves it out.
`found_not_masked_whole` names each secret Daodan finds and does not mask whole: the scanner whose value keeps the most
units in the clear at one place, those units and its length.
"""
from __future__ import annotations

import argparse
import collections
import functools
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEASURE = Path(__file__).resolve().with_name("measure.py")
LABELS = ("provider_token", "chosen_secret", "placeholder", "not_secret")
SECRETS = ("provider_token", "chosen_secret")
SCANNERS = ("daodan", "canary", "gitleaks", "trufflehog")
BREAKS = (b"\n\x00", b"\r\x00")  # a line break in UTF-16LE, which a mask keeps


def groups(raw: dict, scanners: tuple[str, ...] = SCANNERS) -> list[dict]:
    """Findings joined when they share a file and line or a value (union-find over the findings)."""
    items = [dict(item, scanner=scanner) for scanner in scanners for item in raw.get(scanner, [])]
    parent = list(range(len(items)))

    def root(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    first: dict = {}
    for index, item in enumerate(items):
        for key in ((item["file"], item["line"]), ("value", item["sha256"])):
            if key in first:
                parent[root(index)] = root(first[key])
            else:
                first[key] = index
    joined: dict[int, list[dict]] = collections.defaultdict(list)
    for index, item in enumerate(items):
        joined[root(index)].append(item)
    out = []
    for members in joined.values():
        lead = min(members, key=lambda item: (scanners.index(item["scanner"]), item["file"], item["line"]))
        out.append({"file": lead["file"], "line": lead["line"], "sha256": lead["sha256"], "value": lead.get("value"),
                    "members": [(item["file"], item["line"], item["sha256"]) for item in members],
                    "scanners": sorted({item["scanner"] for item in members}, key=scanners.index),
                    "rules": sorted({f"{item['scanner']}:{item['rule']}" for item in members}),
                    "places": len({(item["file"], item["line"]) for item in members})})
    return out


@functools.cache
def _measure():
    """`measure.py`, loaded by its path (`python -I` keeps this folder off `sys.path`): its reader, and `daodan`."""
    spec = importlib.util.spec_from_file_location("secret_measure", MEASURE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def mask_of(project: Path, name: str) -> tuple[bytes, bytes] | None:
    """The file `name` as Daodan reads it and as `secret_mask.masked` gives it out, both in the UTF-16 code units the
    mask counts; None for a file Daodan does not read as text (binary) or that is not there."""
    try:
        text = _measure().readable(project, name)
    except OSError:
        return None
    if text is None:
        return None
    from daodan.core import secret_mask
    return (text.encode("utf-16-le", "surrogatepass"),
            secret_mask.masked(text, name)["text"].encode("utf-16-le", "surrogatepass"))


def left(mask: tuple[bytes, bytes] | None, value: str | None) -> int | None:
    """The most units of `value` that the mask leaves in the clear at one place where it is written, a line break
    aside; None when the value is written nowhere in the text."""
    if mask is None or not value:
        return None
    before, after = mask
    needle = value.encode("utf-16-le", "surrogatepass")
    most, at = None, before.find(needle)
    while at >= 0:
        if at % 2 == 0:  # at a code unit, not inside one
            clear = sum(after[unit:unit + 2] != b"*\x00" and before[unit:unit + 2] not in BREAKS
                        for unit in range(at, at + len(needle), 2))
            most = max(most or 0, clear)
        at = before.find(needle, at + 1)
    return most


def masking(group: dict, values: dict, project: Path, masks: dict) -> tuple[int, str, int] | None:
    """What Daodan's mask leaves of the group: the most units in the clear of one member's value at one place, that
    member's scanner and the value's length in units (0 units: masked whole); None when no value is in a text file."""
    worst = None
    for file, line, sha256 in sorted(set(group["members"])):
        if file not in masks:
            masks[file] = mask_of(project, file)
        for scanner, value in sorted(values.get((file, line, sha256), ()), key=str):
            clear = left(masks[file], value)
            if clear is not None and (worst is None or clear > worst[0]):
                worst = (clear, scanner, len(value.encode("utf-16-le", "surrogatepass")) // 2)
    return worst


def _wanted(group: dict) -> bool:
    return bool({"daodan", "canary"} & set(group["scanners"])) or "daodan" not in group["scanners"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("work", type=Path)
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--intake", type=Path, help="provider-token gaps by detector and number of projects")
    arguments = parser.parse_args()
    labels_file = HERE / "labels.json"
    labels = json.loads(labels_file.read_text(encoding="utf-8")) if labels_file.is_file() else {}
    queue, counts, unlabelled = [], collections.Counter(), 0
    by_case: dict[str, collections.Counter] = {}
    gaps = collections.defaultdict(set)
    partial: dict[str, list] = {label: [] for label in SECRETS}
    for raw_file in sorted(arguments.work.glob("*/secrets.json")):
        case = raw_file.parent.name
        project = raw_file.parent / "project"
        raw = json.loads(raw_file.read_text(encoding="utf-8"))
        values: dict = collections.defaultdict(set)
        for scanner in SCANNERS:
            for item in raw.get(scanner, []):
                values[(item["file"], item["line"], item["sha256"])].add((scanner, item.get("value")))
        masks: dict = {}
        for group in groups(raw):
            if not _wanted(group):
                continue
            key = f"{case}:{group['file']}:{group['line']}:{group['sha256']}"
            label = labels.get(key, {}).get("label")
            if label is None:
                unlabelled += 1
                lines = (project / group["file"]).read_text(encoding="utf-8", errors="replace").splitlines()
                line = lines[group["line"] - 1][:300] if 0 < group["line"] <= len(lines) else ""
                queue.append({"key": key, "scanners": group["scanners"], "rules": group["rules"],
                              "places": group["places"], "line": line, "value": group["value"][:120]})
                continue
            for scanner in group["scanners"]:
                counts[(label, f"found_by_{scanner}")] += 1
            mask = masking(group, values, project, masks)
            if mask is None:
                counts[(label, "not_in_text")] += 1
            elif mask[0] == 0:
                counts[(label, "masked_whole_by_daodan")] += 1
            elif "daodan" in group["scanners"] and label in SECRETS:
                partial[label].append([key, mask[1], mask[0], mask[2]])
            if "daodan" not in group["scanners"]:
                counts[(label, "missed_by_daodan")] += 1
                if label == "provider_token":
                    for detector in group["rules"]:
                        gaps[detector].add(case)
            if "canary" not in group["scanners"]:
                counts[(label, "missed_by_canary")] += 1
            by_case.setdefault(case, collections.Counter())[label] += 1
    if arguments.intake:
        candidates = {name: len(cases) for name, cases in sorted(gaps.items())}
        arguments.intake.write_text(json.dumps(candidates, indent=1) + "\n", encoding="utf-8")
    if arguments.queue:
        arguments.queue.write_text("".join(json.dumps(item) + "\n" for item in queue), encoding="utf-8")
    columns = (*(f"found_by_{scanner}" for scanner in SCANNERS), "missed_by_daodan", "missed_by_canary",
               "masked_whole_by_daodan", "not_in_text")
    table = {label: {column: counts[(label, column)] for column in columns} for label in LABELS}
    summary = {"unlabelled": unlabelled, "by_label": table,
               "cases_by_label": {label: sum(1 for c in by_case.values() if c[label]) for label in LABELS},
               "found_not_masked_whole": {label: sorted(rows) for label, rows in partial.items()}}
    print(json.dumps(summary, indent=1))
    if arguments.out:
        arguments.out.write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
