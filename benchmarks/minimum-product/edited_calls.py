"""One W2 native measurement after shifting both caller sites. Run only in the dedicated VM."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "module-discovery")]
import calls
import discovery
import native
from daodan.core import edge_store, pipeline, snapshot
from daodan.core.snapshot_store import open_snapshot


def shifted(rows, offset=1):
    """Update targets as well as callers. Two sites in one file shift by one line each."""
    files = {row["file"] for row in rows}

    def location(label):
        path, line = label.rsplit(":", 1)
        return f"{path}:{int(line) + offset}" if path in files else label

    shifted_rows = []
    for row in rows:
        updated = {**row, "line": str(int(row["line"]) + offset),
                   "admissible_or_examples": " ".join(map(location, row["admissible_or_examples"].split()))}
        # A previous observation also names targets outside the labelled examples.
        if row.get("target"):
            updated["target"] = location(row["target"])
        if "candidates" in row:
            updated["candidates"] = list(map(location, row["candidates"]))
        shifted_rows.append(updated)
    return shifted_rows


def edit(project, commit, rows):
    """Only modify regular caller files in the disposable checkout after verifying the Git blobs."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=project, timeout=30)

    if git("rev-parse", "HEAD").decode().strip() != commit or git("status", "--porcelain"):
        raise ValueError("need a clean pinned checkout")
    changed = {}
    for rel in sorted({row["file"] for row in rows}):
        path = project / rel
        if not path.is_relative_to(project) or path.resolve() != path or not path.is_file():
            raise ValueError("caller must be a regular tracked file")
        source = git("cat-file", "blob", f"{commit}:{rel}")
        if path.read_bytes() != source:
            raise ValueError("unexpected checkout transformation")
        content = b"\n" + source
        path.write_bytes(content)
        changed[rel] = hashlib.sha256(content).hexdigest()
    if set(git("diff", "--name-only", "-z").decode().split("\0")[:-1]) != set(changed):
        raise ValueError("unexpected edit")
    return changed


def partial_copy(manifest, language):
    """Simulate incomplete coverage in a separate store. Keep all observed edges and holes."""
    path = edge_store.default_edge_store(manifest)
    with open_snapshot(manifest) as store:
        edges, binding, reason = edge_store.read_edge_store(path, store)
    if reason or not edges or language not in binding["languages"]:
        return None
    entry = binding["languages"][language]
    entry.update(state="partial", reason="W2 control", coverage={**entry["coverage"], "state": "lower-bound"})
    return edge_store.write_edge_store(manifest.with_name("partial.sqlite"), edges, binding,
                                       edge_store.read_edge_holes(path))


def measure(source):
    item, = (r for r in native.sample().values() if r["commit"] == source["commit"] and r["calls"])
    case, commit = item["case"], item["commit"]
    work = Path("/work")
    project, out = work / "project", work / case
    out.mkdir(parents=True)
    discovery.checkout(project, source)
    changes = edit(project, commit, item["calls"])
    labels = shifted(item["calls"])
    manifest = out / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    steps = pipeline.run(manifest, stop="link_calls", allow_all_hosts=True)
    failed = [name for name, result in steps.items() if isinstance(result, dict) and "failed" in result]
    report = steps.get("link_calls", {})
    data = {"state": "partial" if failed else "ran", "failed_steps": failed, "edits": changes,
            "network": discovery._answers(out),
            "analyzers": {lang: result["state"] for lang, result in report.get("languages", {}).items()},
            "gaps": {engine: dict(Counter(g["kind"] for g in result.get("gaps") or ()))
                     for engine, result in report.get("engines", {}).items()}}
    data["calls"] = list(calls.compare(case, commit, labels, work, edited=True))
    try:
        copy = partial_copy(manifest, labels[0]["language"])
        if copy:
            data["partial_control"] = list(calls.compare(case, commit, labels, work, edited=True, engine_store=copy))
    except Exception as error:
        # Keep the native observations even if the separate sensitivity control fails.
        data["control_error"] = type(error).__name__
    return data


if __name__ == "__main__":
    if HERE != Path("/repo/benchmarks/minimum-product") or sys.argv[2:] != ["full"]:
        raise SystemExit("use the dedicated VM launcher")
    try:
        result = measure(json.loads(sys.argv[1]))
    except Exception as error:
        result = {"state": "blocked", "cause": type(error).__name__}
    print("RESULT " + json.dumps(result), flush=True)
