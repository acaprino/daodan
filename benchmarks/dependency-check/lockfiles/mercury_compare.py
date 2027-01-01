"""Compare the shipped inventory with OSV on the pinned data, with no pre-recorded reader answers."""
import json
from pathlib import Path
import sys
import tempfile

from compare import DIGEST, LOCKS, MODEL, SAMPLES, catalog_and_inputs, git_catalog, osv, verify
from daodan.core import mercury, premap, stack_analyser, stack_recognition
from daodan.core.premap import npm_lock, stack_packages
from daodan.security import scan
from test_security_sources import record


def compare(binary, tmp, db, case, root, lock, *, sample):
    files = {lock: (root / lock).read_text(encoding="utf-8")}
    if not sample:
        files.update({p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in root.rglob("*")
                      if p.name in ("package.json", "pnpm-workspace.yaml", ".yarnrc.yml")})
    elif case == "memos":
        verify(root / "package.json", "82a10efb55d197b1ce9ece9720d575aa9845a543fa9372ea205d859c2f8047bb")
        files["package.json"] = (root / "package.json").read_text(encoding="utf-8")
    manifest, _ = record(tmp / case, files, ())
    stack = stack_recognition.ensure(manifest)
    if "stack-analyser" not in stack["ran"]:
        raise RuntimeError(stack["gaps"])
    facts = premap.write(manifest, sources=(npm_lock, stack_packages))
    report = scan.report(db, {"modules": []}, facts)
    ours = {(r["name"], r["version"]): r for r in report["components"]
            if r["ecosystem"] == "npm" and any(e["kind"] == "locked" for e in r["evidence"])}
    rows = osv(binary, tmp, tmp / case / "project" / lock)
    other = {(p["name"], p["version"]): r for r in rows if (p := r["package"])["ecosystem"] == "npm"}
    dev = {key for key, r in other.items() if "dev" in r.get("dependency_groups", [])}
    if lock == "pnpm-lock.yaml":
        own_dev = {key for key, r in ours.items() if any(e.get("dev_only") for e in r["evidence"])}
    else:
        own_dev = {key for key, row in ours.items() if row.get("scope") == ["dev"]}
    return {"case": case, "locked": len(ours), "osv_npm": len(other), "osv_non_npm": len(rows) - len(other),
            "only_osv_npm": sorted(other.keys() - ours), "only_mercury": sorted(ours.keys() - other),
            "checked_locked": sum(r["state"] == "checked" for r in ours.values()),
            "reader_gaps": [g["kind"] for g in stack["gaps"] if g["kind"] in {"model_partial", "evidence_malformed"}],
            **({"direct_edges": len(facts["node_lockfiles"][0]["roots"]), "dev_only": len(own_dev),
                "osv_dev": len(dev), "dev_symmetric_difference": len(dev ^ own_dev)} if lock in mercury.LOCKS else {})}


def main():
    binary, samples = (Path(arg).resolve() for arg in sys.argv[1:])
    verify(binary, DIGEST)
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        db, _ = catalog_and_inputs(tmp)
        git_catalog(tmp)
        rows = [compare(binary, tmp, db, case, MODEL / "fixtures" / case, lock, sample=False)
                for case, lock in LOCKS.items()]
        for case, (lock, digest) in SAMPLES.items():
            verify(samples / case / lock, digest)
            rows.append(compare(binary, tmp, db, case, samples / case, lock, sample=True))
    print(json.dumps({"mercury": stack_analyser.VERSION, "sha256": stack_analyser.SHA256,
                      "osv": "2.8.1", "cases": rows}, indent=2))


if __name__ == "__main__":
    main()
