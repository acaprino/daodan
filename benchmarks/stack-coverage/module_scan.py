"""D03.2a–b. Record the fast scan by site and owner. No native model commands."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(HERE.parent / "module-discovery")]

import discovery  # noqa: E402
from daodan.core import pipeline, premap, snapshot, source_files, stack_analyser, tree_scope  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402


def git(root, *args):
    return subprocess.check_output(["git", *tree_scope.GIT_OPTIONS, "-C", str(root), *args], text=True, timeout=60).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def project(work, case, pins):
    control = HERE / "controls" / case
    if control.is_dir():
        # A subdirectory of Daodan would inherit its repository root.
        target = work / case
        shutil.copytree(control, target)
        return target, {"fixture": {p.name: digest(p) for p in sorted(target.iterdir())}}
    pin = {key: pins[case][key] for key in ("repo", "commit")}
    target = work / "checkouts" / f"{case}-{pin['commit'][:8]}"
    if not target.exists():
        target.parent.mkdir(exist_ok=True)
        discovery.checkout(target, pin)
    info = source_files.git_info(target) or {}
    if info.get("dirty") is not False or git(target, "rev-parse", "HEAD") != pin["commit"]:
        raise ValueError(f"{target}: use a clean checkout at the pinned commit")
    return target, pin


def record(manifest, cases):
    folder = manifest.parent
    stack, facts, tech = [read(folder / f"{name}.json") for name in ("stack", "premap", "technologies")]
    with open_snapshot(manifest) as store:
        inventory = {path for path, _ in store.iter_listed()}
        excluded = store["excluded"]
    tools = stack["tools"]
    sources = {s["source"].split("@")[0]: s for s in facts["sources"]}
    selected = {name: {k: sources[name][k] for k in ("source", "state", "commands") if k in sources[name]}
                for name in ("uv", "compose", "modules.py", "python-build", "requirements", "npm", "cargo")
                if name in sources}
    rows = []
    for case in cases:
        paths = {site.rsplit(":", 1)[0] for site in case["sites"]}
        modules = [m for m in tech["modules"] if case["root"] in m["paths"]]
        for expected, key in ((True, "present"), (False, "absent")):
            for ident in case.get(key, ()):
                signs = [s for item in stack["found"] if item["id"] == ident for s in item["signs"]
                         if s["strength"] == "declared" and s["path"] in paths]
                recipients = [m["id"] for m in modules if ident in m["technologies"]]
                if tools is None or not paths.intersection(inventory):
                    status = "pending"
                else:
                    status = "confirmed" if bool(signs) == expected else "contradicted"
                rows.append({"root": case["root"], "technology": ident, "sites": case["sites"],
                             "expected": expected, "signs": signs, "scanner": status,
                             "recipients": recipients,
                             "assignment": ("pending" if tools is None or not modules else
                                            "confirmed" if bool(recipients) == expected else "contradicted")})
    scope = {row["technology"] for row in rows}
    roots = {case["root"] for case in cases}
    owners = [{"id": m["id"], "paths": m["paths"], "provenance": m["provenance"],
               "evidence": {k: v for k, v in m["technology_evidence"].items() if k in scope}}
              for m in tech["modules"] if roots.intersection(m["paths"]) or scope.intersection(m["technologies"])]
    # Count duplicates with the pre-map's identity keys. Keep no command text or environment values.
    counts = {}
    for facet in ("configured_services", "services", "starts", "builds", "compose"):
        items = facts.get(facet, [])
        keys = premap.IDENTITY[facet][0]
        counts[facet] = {"total": len(items), "distinct": len({tuple(row.get(k) for k in keys) for row in items})}
    files = sorted({site.rsplit(":", 1)[0] for case in cases for site in case["sites"]})
    omitted = {p: e["why"] for p in files for e in excluded
               if p == e["path"].rstrip("/") or p.startswith(e["path"].rstrip("/") + "/")}
    return {"checkers": stack["checkers"], "inventory": {p: p in inventory for p in files},
            "excluded": omitted, "tools": tools,
            "gaps": dict(Counter(gap["kind"] for gap in stack["gaps"])), "sources": selected,
            "services": [[s["declared_in"], s["name"]] for s in facts.get("configured_services", [])
                         if s["declared_in"].split("#")[0] in files],
            "counts": counts, "modules": owners, "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True, help="directory outside Git for checkouts and snapshots")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cases", type=Path, default=HERE / "module-cases.json")
    args = parser.parse_args()
    work = args.work.resolve()
    if work.is_relative_to(REPO):
        parser.error("--work must be outside Daodan")
    work.mkdir(parents=True, exist_ok=True)
    cases = read(args.cases)
    pins = read(HERE / "matrix.json")["projects"]
    if digest(stack_analyser.ARCHIVE) != stack_analyser.SHA256 or git(REPO, "status", "--porcelain", "--", "daodan"):
        parser.error("commit the scanner and its verified pins before measuring")
    report = {"daodan": git(REPO, "rev-parse", "HEAD"), "version": stack_analyser.VERSION,
              "archive": stack_analyser.SHA256, "cases": digest(args.cases), "projects": {}}
    for case, expectations in cases.items():
        with tempfile.TemporaryDirectory(dir=work) as temporary:
            control = (HERE / "controls" / case).is_dir()
            root, pin = project(Path(temporary) if control else work, case, pins)
            out = Path(temporary) if control else work / "snapshots" / case / "run-1"
            out.mkdir(exist_ok=True, parents=True)
            manifest = out / "manifest.sqlite"
            if not manifest.exists():
                snapshot.read_project(root, manifest)
            with open_snapshot(manifest) as store:
                if not control and (store["git"] or {}).get("commit") != pin["commit"][:12]:
                    raise ValueError(f"{case}: wrong snapshot revision")
                if Path(store["root"]).resolve() != root:
                    raise ValueError(f"{case}: wrong snapshot root")
            steps = pipeline.run(manifest, stop="find_modules", fast_scan=True)
            if any("failed" in step for step in steps.values() if isinstance(step, dict)):
                raise RuntimeError(f"{case}: discovery failed, inspect the pipeline journal")
            result = record(manifest, expectations)
            report["projects"][case] = {**pin, **result}
            print(case, result["tools"], flush=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
