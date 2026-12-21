"""Project evidence collected by link readers for the map, saved files and tools."""
from __future__ import annotations

from daodan.core import edge_view, passive


def details(item: dict) -> dict:
    """Portable diagnostic fields. A barrier also contains a whole edge, sometimes a browser trace."""
    data = {key: item[key] for key in ("kind", "scope", "source", "origin", "relation", "symbol", "path",
                                      "language", "profile", "resolver", "confidence", "detail")
            if isinstance(item.get(key), str) and item[key]}
    for key in ("key", "candidates", "offered", "generators"):
        values = item.get(key)
        if isinstance(values, (list, tuple)) and all(isinstance(value, str) for value in values):
            data[key] = list(values)
    if type(item.get("count")) is int:
        data["count"] = item["count"]
    return data


def gap(item: dict, scope: str) -> dict:
    """One explanation per missing fact, retaining the producer's cause and recovery advice."""
    result = {"scope": scope, **details(item)}
    for key in ("reason", "cause", "site", "remedy"):
        if isinstance(item.get(key), str) and item[key]:
            result[key] = item[key]
    result.setdefault("reason", result.get("detail") or result.get("cause") or result.get("kind") or "unknown")
    if scope == "link" and result["reason"] in passive.REMEDIES:
        result.update(scope="passive", source="ZAP")
        result.setdefault("remedy", passive.REMEDIES[result["reason"]])
    elif scope == "link":
        if item.get("conflict"):
            result.setdefault("kind", "conflict")
            result.setdefault("remedy", "Compare the destinations at this site on the same snapshot.")
        elif edge_view.uncertainty(item):
            result.setdefault("kind", "unproved_destination")
            result.setdefault("remedy", "Verify the binding to the destination at this site.")
        elif result.get("candidates"):
            result.setdefault("kind", "ambiguous_link")
            result.setdefault("remedy", "Check the candidate handlers against the active deployment profile.")
        result.setdefault("generators", edge_view.generators(item))
    return result


def trace_gaps(flow: dict, *, keep_edges: bool = False) -> list[dict]:
    """Explain a budget stop in every view. MCP also returns the complete conflicting edge."""
    found = [{**(item if keep_edges else {}), **gap(item, "link")} for item in flow["gaps"]]
    if flow.get("stopped") == "budget":
        found.append({"scope": "link", "kind": "limit", "site": flow["stopped_at"].get("site", ""),
                      "reason": "Trace reached the edge limit.",
                      "remedy": "Trace from the first omitted site or narrow the boundary."})
    return found


def summary(steps: list[dict], gaps: list[dict]) -> dict:
    """Count original steps before pagination or grouping. Observations can belong to distinct runs."""
    observed = requests = uncertain = 0
    for step in steps:
        if edge_view.uncertainty(step):
            uncertain += 1
        elif "run" in edge_view.generators(step):
            observed += 1
            if step.get("route"):
                requests += 1
    return {"steps": len(steps), "observed_steps": observed, "observed_requests": requests,
            "uncertain_steps": uncertain, "gap_count": len(gaps)}
