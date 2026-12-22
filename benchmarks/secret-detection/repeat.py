"""Repeat Daodan's detection on the labelled groups of 18 December, exporting only counts and timings."""
import argparse
import hashlib
import importlib.util
import json
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
# Names, repository URLs and commits of the original 80 cases, independent of additions to examples/.
SAMPLE = "ec78d7108b0cd80d6add21b6997b1e9c822c077ceb4b6d382685396bc6306f61"

spec = importlib.util.spec_from_file_location("secret_report", HERE / "report.py")
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)
measure = report._measure()


def reference():
    cases = json.loads((RESULTS / "corpus.json").read_bytes())["cases"]
    labels = json.loads((HERE / "labels.json").read_bytes())
    summary = json.loads((RESULTS / "summary.json").read_bytes())
    pins = hashlib.sha256()
    counts = Counter()
    for name, case in sorted(cases.items()):
        source = json.loads((measure.EXAMPLES / name / "source.json").read_bytes())
        pins.update(f"{name} {source['repo']} {source['commit']}\n".encode())
        case["commit"] = source["commit"]
        case["groups"] = report.groups(case["findings"])
        for group in case["groups"]:
            key = f"{name}:{group['file']}:{group['line']}:{group['sha256']}"
            group["label"] = labels.get(key, {}).get("label")
            if group["label"] not in report.LABELS:
                raise ValueError("Missing or unknown baseline label")
            counts[group["label"], "daodan" in group["scanners"]] += 1
    if pins.hexdigest() != SAMPLE:
        raise ValueError("The sample changed")
    for label in report.LABELS:
        baseline = summary["by_label"][label]
        if (counts[label, True] != baseline["found_by_daodan"]
                or counts[label, False] != baseline["missed_by_daodan"]):
            raise ValueError("Baseline detection differs from summary")
    return cases


def score(groups, findings):
    """Match the original groups without letting new detections change the denominator."""
    places = {(item["file"], item["line"]) for item in findings}
    values = {item["sha256"] for item in findings if item["length"]}
    # A store has no matched text. Two different archives cannot match by the digest of an empty string.
    known_places, known_values = set(), set()
    changes = {label: Counter() for label in report.LABELS}
    for group in groups:
        found = False
        for file, line, digest in group["members"]:
            known_places.add((file, line))
            known_values.add(digest)
            if (file, line) in places or digest in values:
                found = True
        before = "daodan" in group["scanners"]
        if before:
            outcome = "kept" if found else "lost"
        else:
            outcome = "gained" if found else "missed"
        changes[group["label"]][outcome] += 1
    outside = sum((item["file"], item["line"]) not in known_places
                  and (not item["length"] or item["sha256"] not in known_values) for item in findings)
    return {"by_label": {key: counts for key, counts in changes.items() if counts}, "outside": outside}


def run_case(name, case, checkout):
    with tempfile.TemporaryDirectory() as work:
        project = checkout.fetched(name, Path(work))
        if checkout._git(project, "rev-parse", "HEAD").stdout.strip() != case["commit"]:
            raise ValueError("Wrong revision")
        files = measure.tracked(project)
        if len(files) != case["files"]:
            raise ValueError("Tracked file count changed")
        start = time.perf_counter()
        findings = measure.daodan(project, files)
        elapsed = round(1000 * (time.perf_counter() - start), 2)
        return {"files": len(files), "ms": elapsed, "findings": len(findings), **score(case["groups"], findings)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="+", help="Repeat only failed cases in an existing result")
    args = parser.parse_args()
    cases = reference()
    checkout = measure._cases_module()
    results = json.loads(args.out.read_bytes())["cases"] if args.only else {}
    for name in args.only or sorted(cases):
        if name not in cases or (args.only and "error" not in results[name]):
            parser.error("Expected a failed case from the sample")
        try:
            row = run_case(name, cases[name], checkout)
        except Exception as error:  # Neither project contents nor subprocess output can leave the worker.
            row = {"error": type(error).__name__}
        results[name] = row
        print(name, row.get("error", row.get("ms")), flush=True)
    args.out.write_text(json.dumps({"cases": results}, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    return int(set(results) != set(cases) or any(row.get("error") or row["outside"] for row in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
