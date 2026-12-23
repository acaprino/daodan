"""D07.4. Keep the recorder and concrete declaration of each exercised W1 site, or its missing evidence."""
from __future__ import annotations

from collections import Counter
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "module-discovery"), str(HERE.parent / "module-runtime")]

import calls  # noqa: E402
import native  # noqa: E402
from daodan.core import code_graph, dynamic  # noqa: E402


def match(graph, label, adapter, batch, sites):
    """An event must join the unique labelled reference by byte column and resolve to a project declaration."""
    language = label["language"]
    references = [(identity, graph.callee(rel, span, parts))
                  for identity, rel, kind, _, _, span, parts, _ in graph.references(language)
                  if kind == "call" and calls.labelled_site(label, graph.checkout.get(rel, rel), span, parts)]
    if len(references) != 1 or not references[0][1]:
        return {"cause": "site-ambiguous" if len(references) > 1 else "site-unplaced"}
    identity, position = references[0]
    found = [site for site in sites if site["file"] == label["file"] and site["role"] == "call"
             and site["name"] == label["call"] and (site["line"] + 1, site["column"]) == position]
    if not found:
        return None
    edges, _ = dynamic.join(graph, language, found, [], adapter)
    targets, other = set(), set()
    for edge in edges:
        if edge["reference_id"] != identity:
            continue
        if edge["verdict"] == "project-callable":
            row = graph.connection.execute("SELECT file,l0 FROM sem_declarations WHERE id=?", (edge["target_id"],)).fetchone()
            if row:
                path, line = row
                targets.add(f"{graph.checkout.get(path, path)}:{line}")
        else:
            other.add(edge["verdict"])
    return {"batch": batch, "observer": dynamic.resolver(adapter), "line": position[0], "column": position[1],
            "targets": sorted(targets), "other": sorted(other), "events": len(found)}


def summarize(label, findings, suites):
    traces = [event for event in findings if "batch" in event]
    targets = {target for event in traces for target in event["targets"]}
    expected = set(label["admissible_or_examples"].split())
    if targets - expected:
        outcome = "review-target"
    elif targets:
        outcome = "confirmed"
    elif traces:
        outcome = "no-project-target"
    elif findings:
        outcome = findings[0]["cause"]
    elif not any(label["language"] in adapter.LANGUAGES for adapter in dynamic.observers()):
        outcome = "missing-observer"
    elif not suites:
        outcome = "no-suite"
    elif not any(batch.get("sites") for batch in suites):
        outcome = "no-recording"
    else:
        outcome = "site-not-observed"
    return {**{key: label[key] for key in ("language", "scenario", "file", "line", "call")},
            "result": outcome, "traces": traces}


def selected(manifest, labels, adapter, batch, expected, result):
    """Check just one explicitly selected recording. A missing or damaged recording cannot prove a call."""
    sites = []
    if not dynamic.malformed(result) and result["state"] == "ran" and len(result["runs"]) == 1:
        run, = result["runs"]
        same = all(run[k] == expected.get(k) for k in ("root", "runner", "argv", "declared_in") if k in run)
        if same and (run.get("argv") or run.get("declared_in")) and run["state"] in ("ran", "timeout", "killed"):
            sites = result["sites"]
    receipt = {"sites": len(sites), "batch": batch}
    rows = []
    with code_graph.Snapshot(manifest) as graph:
        for label in labels:
            event = match(graph, label, adapter, batch, sites) if sites else None
            rows.append(summarize(label, [event] if event else [], [receipt]))
    return {**receipt, "calls": rows}


def observe(manifest, project, record, labels, out):
    import observer_suites

    evidence = [[] for label in labels]
    counts = {}
    languages = {row["language"] for row in labels}
    with code_graph.Snapshot(manifest) as graph:
        def collect(adapter, batch, result):
            if result["state"] != "ran" or dynamic.malformed(result):
                return
            sites = result["sites"]
            counts[batch] = len(sites)
            for label, findings in zip(labels, evidence, strict=True):
                if label["language"] in adapter.LANGUAGES:
                    if event := match(graph, label, adapter, batch, sites):
                        findings.append(event)

        seconds = int(os.environ.get("KIRI_OBSERVED_TEST_SECONDS", "0"))
        suites = observer_suites.uncovered_tests(project, record, [], out, languages=languages, collect=collect,
                                                 test_seconds=seconds)
    receipts = []
    for suite in suites:
        batch = suite.get("batch")
        runs = [{key: run[key] for key in ("root", "runner", "state", "exit_code") if key in run}
                for run in suite.get("runs") or []]
        receipt = {"observer": suite["runner"], "batch": batch, "state": suite["state"], "runs": runs,
                   "sites": counts.get(batch, 0), "gaps": dict(Counter(g["kind"] for g in suite.get("gaps") or []))}
        if suite["state"] == "blocked":
            receipt["error"] = suite["cause"].partition(":")[0]
        receipts.append(receipt)
    rows = [summarize(label, findings, receipts) for label, findings in zip(labels, evidence, strict=True)]
    return {"state": "ran", "suites": receipts, "calls": rows, **({"test_seconds": seconds} if seconds else {})}


def measure(source):
    import discovery
    from daodan.core import container_runner, egress, modules, node_preparation, pipeline, snapshot, stack_recognition

    item, = (one for one in native.sample().values() if one["commit"] == source["commit"])
    project, out = Path("/work/project"), Path("/work/evidence")
    out.mkdir(parents=True)
    discovery.checkout(project, source)
    manifest = out / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with node_preparation.analysis(), egress.analysis(str(project), allow_all_hosts=True):
        try:
            stack_recognition.ensure(manifest)
            record = pipeline.FindModules.ensure_premap(manifest, runner=container_runner.runner(manifest))
            modules.sync_with_premap(manifest, record)
            result = observe(manifest, project, record, item["calls"], out)
        except Exception as error:
            result = {"state": "blocked", "cause": type(error).__name__}
        finally:
            decisions = egress.answered(str(project))
    return {**result, "network": decisions}


if __name__ == "__main__":
    if HERE != Path("/repo/benchmarks/minimum-product") or sys.argv[2:] != ["full"]:
        raise SystemExit("use modal_gate.py --observed")
    try:
        result = measure(json.loads(sys.argv[1]))
    except Exception as error:
        result = {"state": "blocked", "cause": type(error).__name__}
    print("RESULT " + json.dumps(result), flush=True)
