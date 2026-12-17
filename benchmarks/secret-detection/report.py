"""The findings of `measure.py` grouped as secrets, the queue to label, and the counts the decision rule reads.

    python -I benchmarks/secret-detection/report.py <work> [--queue queue.jsonl] [--out results.json]

A secret is a group of findings on the same file and line, or with the same value. `--queue` writes, in `<work>`
or wherever it is pointed (never the repository: it holds the lines), every group that needs a label: each one
`daodan` or `canary` reports, and each one a second opinion reports that `daodan` lacks. `labels.json` beside this
file holds the labels by key (`case:file:line:sha256`); `--out` writes the counts, by label and by scanner.
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = ("provider_token", "chosen_secret", "placeholder", "not_secret")
SCANNERS = ("daodan", "canary", "gitleaks", "trufflehog")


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
    labels = json.loads(labels_file.read_text()) if labels_file.is_file() else {}
    queue, counts, unlabelled = [], collections.Counter(), 0
    by_case: dict[str, collections.Counter] = {}
    gaps = collections.defaultdict(set)
    for raw_file in sorted(arguments.work.glob("*/secrets.json")):
        case = raw_file.parent.name
        project = raw_file.parent / "project"
        for group in groups(json.loads(raw_file.read_text())):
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
                counts[(label, scanner)] += 1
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
    table = {label: {column: counts[(label, column)]
                     for column in (*SCANNERS, "missed_by_daodan", "missed_by_canary")} for label in LABELS}
    summary = {"unlabelled": unlabelled, "by_label": table,
               "cases_by_label": {label: sum(1 for c in by_case.values() if c[label]) for label in LABELS}}
    print(json.dumps(summary, indent=1))
    if arguments.out:
        arguments.out.write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
