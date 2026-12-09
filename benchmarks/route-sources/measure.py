"""Measure Express's and Hono's reader, which Daodan has and does not run, against Noir.

    modal run tests/modal_engine_pytest.py --command "python benchmarks/route-sources/measure.py /tmp/routes juice-shop tududi --out report.json" --fetch report.json
    python benchmarks/route-sources/measure.py <work> --sample report.json          (on the same machine as the run: the lines read for a person)

Run in the Modal VM with Daodan's engine (`tests/modal_engine_pytest.py`): Noir runs in Daodan's container. Each application
(`apps.APPS`) is fetched at its commit into `<work>/<name>/checkout` and read by Daodan up to `find_entry_points` (`pipeline.run`, the
container commands on: Noir runs as the step runs it), then the reader (`entry_points/express.py`) reads the snapshot's trees on the
host, as its section says.

The reader's rows and Noir's `http` rows are bound with Daodan's binder (`binder.bind`) on their own `flows.Facts`, as the step binds,
and compared by `counts.compare`. The report has, per application, the counts, the gaps of the source by cause, and how long the run took.

The Python sources (Flask, FastAPI, Django) were measured with this script at commit c2b1c175, in three conditions (`static`,
`resolved`, `dynamic`), and removed by the README's rule: their numbers are in `results/` and the script that made them is that commit's.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE)]

import apps  # noqa: E402
import counts  # noqa: E402


def fetched(name: str, work: Path) -> Path:
    """The project of `name`: the application at its commit (one shallow fetch, no LFS object); fetched once."""
    framework, repository, commit, _, folder = apps.APPS[name]
    checkout = (work / name / "checkout").resolve()
    if not ((checkout / ".git").is_dir() and _git(checkout, "rev-parse", "HEAD").stdout.strip() == commit):
        checkout.mkdir(parents=True, exist_ok=True)
        for words in (("init", "-q"), ("remote", "add", "origin", f"https://github.com/{repository}.git"),
                      ("fetch", "-q", "--depth", "1", "origin", commit), ("checkout", "-q", "FETCH_HEAD")):
            done = _git(checkout, *words)
            if done.returncode and words[0] != "remote":
                raise RuntimeError(f"{name}: git {words[0]} failed: {done.stderr.strip()[:300]}")
    return checkout if folder == "." else checkout / folder


def _git(folder: Path, *words: str):
    return subprocess.run(["git", "-C", str(folder), *words], capture_output=True, text=True, timeout=1200,
                          env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})


def analysed(name: str, work: Path) -> tuple[Path, Path]:
    """The project and the manifest of `name`, read up to `find_entry_points` with the container commands on: read once, then reused."""
    from daodan.core import pipeline, snapshot
    project = fetched(name, work)
    manifest = (work / name / "out" / "manifest.sqlite").resolve()
    if not manifest.is_file():
        manifest.parent.mkdir(parents=True, exist_ok=True)
        snapshot.read_project(project, manifest)
    pipeline.run(manifest, stop="find_entry_points", fast_scan=False)
    return project, manifest


def identify(rows: list[dict], facts) -> None:
    """Each bound row's `function`: the declaration whose own node is the row's symbol (one function, whatever name a route gave it),
    else the symbol (a node several functions share)."""
    own: dict = {}
    for declared in facts.functions.values():
        for function in declared:
            node = facts.own_node(function["id"])
            if node is not None:
                own.setdefault(node, []).append(function["id"])
    for row in rows:
        if not row.get("gap") and row.get("symbol"):
            found = own.get(row["symbol"], ())
            row["function"] = found[0] if len(found) == 1 else row["symbol"]


def bound(manifest: Path, rows: list[dict]) -> list[dict]:
    """`rows` bound by Daodan's binder on new `flows.Facts` of the snapshot, each with its `function`."""
    from daodan.core import binder, flows, semantic_store
    from daodan.core.snapshot_store import open_snapshot
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        facts = flows.Facts(store, db)
        found = binder.bind(rows, facts, facts.resolver)
        identify(found, facts)
    return found


def noir_rows(manifest: Path, framework: str) -> list[dict]:
    """Noir's `http` rows of the step's record, bound; for Hono only those of the files that import one of its packages (a monorepo's
    routes of other libraries are not Hono's), as the earlier measure did."""
    from daodan.core import entries, entry_points, semantic_store
    from daodan.core.entry_points import noir
    from daodan.core.snapshot_store import open_snapshot
    rows = [row for row in noir.from_record(entry_points.read_record(manifest))[0] if row.get("shape") == "http"]
    if framework == apps.HONO:
        packages = set(entries.QUERIES["hono"]["packages"])
        with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
            files = {file for file, payload in db.execute("SELECT file, payload FROM sem_bindings WHERE kind='import'")
                     if (semantic_store._unpack(payload) or {}).get("module") in packages}
        rows = [row for row in rows if row["site"].rpartition(":")[0] in files]
    return bound(manifest, rows)


def brief(rows: list[dict]) -> list[dict]:
    """What a person reading a sample needs of a bound row."""
    return [{k: row[k] for k in ("method", "path", "site", "registered", "function", "gap") if row.get(k) is not None} for row in rows]


def tree_source(manifest: Path, framework: str, noir: list[dict]) -> dict:
    from daodan.core import binder, flows, semantic_store
    from daodan.core.entry_points import express
    from daodan.core.snapshot_store import open_snapshot
    began = time.monotonic()
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        facts = flows.Facts(store, db)
        rows = binder.bind(express.rows(facts, (framework,)), facts, facts.resolver)
        identify(rows, facts)
    return {"loaded": True, "seconds": round(time.monotonic() - began, 1), "compare": counts.compare(rows, noir, flows.path_schema),
            "rows": brief(rows)}


def run(name: str, work: Path) -> dict:
    framework, repository, commit, licence, _ = apps.APPS[name]
    began = time.monotonic()
    _, manifest = analysed(name, work)
    return {"framework": framework, "repository": repository, "commit": commit, "licence": licence,
            "analysis_seconds": round(time.monotonic() - began, 1), "tree": tree_source(manifest, framework, noir_rows(manifest, framework))}


def lines(project: Path, site: str, around: int = 2) -> list[str]:
    file, _, line = site.rpartition(":")
    text = (project / file).read_text(encoding="utf-8", errors="replace").split("\n")
    first = int(line)
    return [f"{n}: {text[n - 1].rstrip()[:160]}" for n in range(max(1, first - 1), min(first + around, len(text)) + 1)]


def show(report: dict, work: Path) -> None:
    """The two samples of the README, with the source's lines at the registration and at the handler: for a person, never written."""
    measured = {name: answer.get("tree") or {} for name, answer in report.items()}
    compared = {name: found["compare"] for name, found in measured.items() if found.get("compare")}
    for field in ("only_source", "other_path"):
        print(f"\n## {field}")
        for item in counts.sample(compared, field):
            print(f"\n{item['application']} {item['method'] or 'ANY'} {item['path']} -> {item['function']}")
            rows = measured[item["application"]].get("rows") or ()
            for row in rows:
                if row.get("function") == item["function"] and (row.get("method") or None) == item["method"]:
                    for site in dict.fromkeys(s for s in (row.get("registered"), row.get("site")) if s):
                        print(f"  {site}")
                        print("\n".join(f"     {said}" for said in lines(fetched(item["application"], work), site)))
                    break


def summary(answer: dict) -> dict:
    """One line per application while the run goes: the routes each side binds."""
    if "failed" in answer:
        return {"failed": answer["failed"][:300]}
    compared = answer["tree"]["compare"]
    return {"source": compared["source_bound"], "noir": compared["noir_bound"], "only_source": len(compared["only_source"]),
            "other_path": compared["same_function_other_path"], "gaps": dict(list(compared["source_gaps"].items())[:3])}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("work")
    parser.add_argument("names", nargs="*")
    parser.add_argument("--out", default="report.json")
    parser.add_argument("--sample")
    options = parser.parse_args()
    work = Path(options.work).resolve()
    if options.sample:
        show(json.loads(Path(options.sample).read_text(encoding="utf-8")), work)
        return 0
    out = Path(options.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    report = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {}
    for name in options.names or list(apps.APPS):
        began = time.time()
        try:
            report[name] = run(name, work)
        except Exception as error:  # noqa: BLE001 - one application that fails stops no other, and is said
            report[name] = {"framework": apps.APPS[name][0], "failed": f"{type(error).__name__}: {error}",
                            "trace": traceback.format_exc()[-2000:]}
        print(f"{name}: {time.time() - began:.0f} s {json.dumps(summary(report[name]))}", flush=True)
        out.write_text(json.dumps(report, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    for framework in (apps.EXPRESS, apps.HONO):
        print(json.dumps(counts.verdict(report, framework, tuple(apps.APPS), "tree")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
