"""Two runs of `modal_stack.py` side by side: the expected names each one finds that the other misses, the ids only one
of them gives, and the totals. Written for the change of the pinned stack-analyser release (`1.27.6-daodan.6` to `.8`):
a name of `expected.json` found before and missed after is a loss.

    python benchmarks/project-model/compare_stack_runs.py BEFORE.json AFTER.json [--out FILE]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

MEASURES = ("frameworks_by_name", "frameworks", "services")


def compare(before: dict, after: dict) -> dict:
    """Per fixture present in both with a score: names lost and gained per measure, ids new and gone; and totals."""
    lost, gained, new, gone, totals = {}, {}, {}, {}, {m: [0, 0, 0] for m in MEASURES}  # expected, found before, after
    both = sorted(set(before["fixtures"]) & set(after["fixtures"]))
    scored = [f for f in both if before["fixtures"][f].get("score") and after["fixtures"][f].get("score")]
    for fixture in scored:
        old, now = before["fixtures"][fixture], after["fixtures"][fixture]
        for measure in MEASURES:
            was, nows = old["score"][measure], now["score"][measure]
            totals[measure][0] += nows["expected"]
            totals[measure][1] += was["found"]
            totals[measure][2] += nows["found"]
            if (out := sorted(set(nows["missed"]) - set(was["missed"]))):
                lost.setdefault(fixture, {})[measure] = out
            if (back := sorted(set(was["missed"]) - set(nows["missed"]))):
                gained.setdefault(fixture, {})[measure] = back
        if (ids := sorted(set(now.get("ids", [])) - set(old.get("ids", [])))):
            new[fixture] = ids
        if (ids := sorted(set(old.get("ids", [])) - set(now.get("ids", [])))):
            gone[fixture] = ids
    return {"fixtures": {"before": len(before["fixtures"]), "after": len(after["fixtures"]), "both_scored": len(scored),
                         "errors_after": sorted(f for f in after["fixtures"] if not after["fixtures"][f].get("score"))},
            "versions": {"before": before.get("version"), "after": after.get("version")},
            "totals": {m: dict(zip(("expected", "found_before", "found_after"), v)) for m, v in totals.items()},
            "lost": lost, "gained": gained, "new_ids": new, "gone_ids": gone}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    result = compare(*(json.loads(p.read_text(encoding="utf-8")) for p in (args.before, args.after)))
    text = json.dumps(result, ensure_ascii=False, indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("fixtures", "totals")}, indent=1))
    print("lost:", json.dumps(result["lost"]))
    return 1 if result["lost"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
