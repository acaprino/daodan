"""Apply the link rules a run recorded to its kept preparation again, with no model: what they link with today's code.

    python replay_rules.py RESULT.json    (the handoff unpacked in /work, where the preparation was made)

Each rule set is applied as recorded, and with one rule for each whole callee joined by `|`.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from blind_driver import RECEIPTS, RUN_ID
from daodan.core import flow_paths, flows, mcp_service
from daodan.core.shared import shared_cache_dir

WORK = Path("/work")


def one_callee_each(rules: list[dict]) -> list[dict]:
    """`a.save|b.save` as two rules; `a.save|delete`, alternatives of one part, as it is."""
    out = []
    for rule in rules:
        callees = rule.get("written", "").split("|")
        out += [{**rule, "written": callee} for callee in callees] if any("." in c for c in callees[1:]) else [rule]
    return out


def replay(rules: list[dict]) -> dict:
    service = mcp_service.MapService(WORK / "analysis")
    run = service.root / "runs" / RUN_ID
    shutil.rmtree(run)
    shutil.copytree(WORK / "prepared-run", run)
    said = service.flows(RUN_ID, rules=rules, limit=1000)
    links = flows.cached_links(run / "snapshot" / "manifest.sqlite", flows.load_rules(run / "snapshot" / "flow-rules.json"))
    graph = flow_paths._PathGraph(links)
    functions = {entry["symbol"] for entry in links["entries"]}
    return {"entries": said["entry_count"], "functions": len(functions), "stores": said["store_count"],
            "write_sites": len({edge["site"] for edge in links["edges"] if edge["type"] == "scrive"}),
            "functions_reaching_a_write": sum(graph.owner[symbol] in graph.proven for symbol in functions),
            "routes": said["routes"], "gaps": said["gap_count"],
            "rules": sum("shape" not in rule for rule in rules), "unmet_rules": said["unmet_rule_count"]}


if __name__ == "__main__":
    shutil.copytree(WORK / RECEIPTS, shared_cache_dir() / RECEIPTS, dirs_exist_ok=True)
    for model in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["models"]:
        recorded = model["rules"]["rules"]
        print(json.dumps({"model": model["model"], "recorded": replay(recorded),
                          "one_callee_each": replay(one_callee_each(recorded))}, indent=1))
