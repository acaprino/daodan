"""D05.1. Compare labelled sites with existing Step 5 stores. Never launch an indexer."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from daodan.core import edge_view, engine_pass  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402


def table(name):
    with (HERE / name).open(encoding="utf-8") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def labelled_site(row, path, span, parts):
    # Snapshot.callee locates the last name. A chained receiver can start several lines earlier.
    return path == row["file"] and span[2] == int(row["line"]) and parts[-1:] == [row["call"]]


def compare(case, commit, rows, directory, *, edited=False, engine_store=None):
    manifest = directory / case / "manifest.sqlite"
    if not manifest.is_file():
        for row in rows:
            yield {**row, "commit": commit, "result": "pending-snapshot"}
        return
    with open_snapshot(manifest) as store:
        git = store.get("git") or {}
        if git.get("commit") != commit[:12] or git.get("dirty") is not edited:
            raise ValueError(f"{case}: expected {commit} with dirty={edited}")
        view = edge_view.load_edge_view(store, engine_store=engine_store)
        declarations = {i: f"{path}:{line}" for i, path, line in store.connection.execute(
            "SELECT id,file,l0 FROM sem_declarations")}
    for row in rows:
        result = {**row, "commit": commit}
        language = row["language"]
        if language not in engine_pass.ENGINE_LANGUAGES:
            yield {**result, "result": "no-analyzer"}
            continue
        if language not in view["coverage"]["languages"]:
            yield {**result, "result": "pending-index", "coverage": view["coverage"]["status"]}
            continue
        sites = [ref for ref in view["references"] if labelled_site(row, ref["file"], ref["span"], ref["parts"])]
        if len(sites) != 1:
            yield {**result, "result": "absent-site" if not sites else "ambiguous-site"}
            continue
        ref = sites[0]
        candidate = ref.get("engine_candidate") or {}
        ids = ref.get("implementation_candidates") or candidate.get("target_ids") or [candidate.get("target_id")]
        locations = sorted({declarations[i] for i in ids if i in declarations})
        target = declarations.get(ref.get("target_id"))
        result.update(target=target, candidates=locations, hole=ref.get("hole"), resolver=ref["resolver"])
        if edited:
            result.update(coverage=view["coverage"]["languages"][language]["state"],
                          confidence=ref.get("confidence"), target_kind=ref.get("target_kind"))
        if ref.get("declaration_id"):
            result.update(declaration=declarations.get(ref["declaration_id"]),
                          implementation_gap=ref.get("implementation_gap"))
        expected = set(row["admissible_or_examples"].split())
        if row["scenario"] == "no-document":
            # Never score an ordinary indexed file as a failed missing-document experiment.
            status = "match" if ref.get("hole") == "no-document" else "pending-omission"
        elif row["scenario"] == "direct":
            engine = any(r != view["profile"]["lexical_resolver"] for r in ref["provenance"])
            status = "match" if (engine and ref["confidence"] == "confirmed" and not candidate
                                 and not ref.get("hole") and target in expected) else "unproven-or-wrong"
        elif ref.get("implementation_gap"):
            status = "candidate-implementations" if locations else "declaration-only"
        elif not candidate or target:
            status = "single-or-missing"
        elif set(locations) - expected:
            status = "review-other-implementations"
        else:
            status = "match" if len(locations) >= 2 else "incomplete-candidates"
        yield {**result, "result": status}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stores", type=Path)
    args = parser.parse_args()
    pins = {row["case"]: row["commit"] for row in table("cases.tsv") if row["languages"] != "-"}
    sample = table("calls.tsv")
    for case in sorted({row["case"] for row in sample}):
        rows = [row for row in sample if row["case"] == case]
        for record in compare(case, pins[case], rows, args.stores):
            print(json.dumps(record))
