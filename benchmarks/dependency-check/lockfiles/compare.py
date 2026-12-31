"""Reproduce the offline comparison. Only copied manifests, lockfiles and synthetic advisories are inputs."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from daodan.core import preparation, versions
from daodan.core.premap import npm_lock
from daodan.security import catalog, scan
from test_security import _feeds, _record, _update, _zip
from test_security_sources import record

ROOT = Path(__file__).resolve().parents[3]
MODEL = ROOT / "tests/fixtures/benchmarks/project-model"
DIGEST = "57f5f728d1d2e5fe74c38e9e900d3ce707316b206360cfc3a798eb997d183b1f"
LOCKS = {"js-npm-single": "package-lock.json", "js-npm-workspaces": "package-lock.json",
         "js-pnpm-workspace": "pnpm-lock.yaml", "js-yarn-berry": "yarn.lock", "js-bun": "bun.lock"}
SAMPLES = {
    "memos": ("pnpm-lock.yaml", "ec74b4ac7ad9e7553f25db26a6da637707ce64c2b816c12a931c59457d8e9536"),
    "hoppscotch": ("pnpm-lock.yaml", "284269e698bf574c6b04021d91c089b8c35931778cb4f855f3b8aaaa70b715a9"),
    "full-stack-fastapi": ("bun.lock", "43a457e83fbee11d28f6da4c68d128aec6bd0ba2d17ca1e468209491d55d3d10"),
}


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected digest for {path.name}")


def osv(binary, cache, source):
    result = subprocess.run([binary, "scan", "source", "--offline", "--all-packages", "--format", "json",
                             "--lockfile", source], env={"HOME": str(cache),
                             "OSV_SCANNER_LOCAL_DB_CACHE_DIRECTORY": str(cache)},
                            cwd=cache, capture_output=True, text=True, timeout=60)
    if result.returncode not in (0, 1) or "Loaded npm local db" not in result.stderr:
        raise RuntimeError(result.stderr[:1200])
    rows = [row for group in json.loads(result.stdout)["results"] for row in group["packages"]]
    if not rows:
        raise RuntimeError("Missing package inventory")
    return rows


def recorded(case, lock_path=None):
    data = json.loads(gzip.decompress((MODEL / f"results/premap-runs/{case}.json.gz").read_bytes()))
    run, = [r for r in data["runs"] if r["command"]["argv"][0] == "renovate"]
    assert run["result"]["returncode"] == 0
    managers = json.loads(run["result"]["stdout"])["repositories"]["local"]["packageFiles"]
    return [(f["packageFile"], d) for tool in ("npm", "bun") for f in managers.get(tool, ())
            if Path(f["packageFile"]).name == "package.json" and (not lock_path or lock_path in f.get("lockFiles", []))
            for d in f["deps"]
            if d.get("depType") in npm_lock.DECLARED
            and not str(d.get("currentValue")).startswith(("workspace:", "file:", "link:"))]


def compare_reader(binary, tmp, db, case, lock):
    root = MODEL / "fixtures" / case
    files = {f.relative_to(root).as_posix(): f.read_text(encoding="utf-8") for f in root.rglob("*")
             if f.name in ("package.json", lock, "pnpm-workspace.yaml", ".yarnrc.yml")}
    report = static_node(tmp / case, files, db)
    local = {json.loads(v).get("name") for k, v in files.items() if Path(k).name == "package.json"}
    rows = osv(binary, tmp, tmp / case / "project" / lock)
    google = {r["package"]["name"] + "@" + r["package"]["version"] for r in rows
              if r["package"]["name"] not in local}
    ours = {r["name"] + "@" + r["version"] for r in report["components"]
            if r["state"] == "checked" and r["ecosystem"] == "npm"}
    hints = {d["depName"] + "@" + d["lockedVersion"] for _, d in recorded(case) if d.get("lockedVersion")}
    return {"case": case, "locked_daodan": sorted(ours), "locked_osv_external": sorted(google),
            "osv_workspace_purls": sorted(r["package"]["purl"] for r in rows if r["package"]["name"] in local),
            "osv_dev": sorted(r["package"]["name"] for r in rows if "dev" in r.get("dependency_groups", [])),
            "declared_daodan": sorted({r["name"] for r in report["components"] if "requirement" in r}),
            "renovate_locked": sorted(hints), "additional": sorted(google - ours),
            "without_renovate_hint": sorted(google - ours - hints)}


def static_node(folder, files, db):
    _, facts = record(folder, files, (npm_lock,))
    if facts.get("gaps"):
        raise ValueError(f"{folder.name}: {facts['gaps']}")
    return scan.report(db, {"modules": []}, facts)


def direct_versions(source, manifest_sites, base, npm):
    """Run the existing framework helper on direct requests, without an install."""
    doc = preparation.lock_document(source.read_text(encoding="utf-8"), source.name)
    found = set()
    for path, dep in manifest_sites:
        importer = Path(path).parent.relative_to(base).as_posix()
        name = dep["depName"]
        version = preparation.locked_direct(name, doc, source.name, importer)
        try:
            versions.release_key("npm", version)
        except ValueError:
            continue
        found.add((name, version))
    return {"direct_helper_pairs": len(found), "direct_helper_in_osv": len(found & npm),
            "osv_npm_outside_helper": len(npm - found)}


def sample(binary, tmp, db, folder, case):
    lock, digest = SAMPLES[case]
    source = folder / case / lock
    verify(source, digest)
    rows = osv(binary, tmp, source)
    root = Path("web") if case == "memos" else Path(".")
    sites = recorded(case, (root / lock).as_posix())
    hints = {(d["depName"], d["lockedVersion"]) for _, d in sites if d.get("lockedVersion")}
    npm = {(r["package"]["name"], r["package"]["version"]) for r in rows if r["package"]["ecosystem"] == "npm"}
    dev = {(r["package"]["name"], r["package"]["version"]) for r in rows if "dev" in r.get("dependency_groups", [])}
    data = {"case": case, "sha256": digest, "manifest_sites": len(sites),
            "pinned_sites": sum(bool(d.get("lockedVersion")) for _, d in sites), "distinct_pins": len(hints),
            "pins_in_osv": len(hints & npm), "osv_total": len(rows), "osv_npm_pairs": len(npm),
            "osv_workspace_versions": sorted(v for n, v in npm if v.startswith("workspace:")),
            "osv_dev": len(dev), "osv_dev_outside_pins": len(dev - hints)}
    if lock == "pnpm-lock.yaml":
        data.update(direct_versions(source, sites, root, npm))
    if case == "memos":
        manifest = source.with_name("package.json")
        verify(manifest, "82a10efb55d197b1ce9ece9720d575aa9845a543fa9372ea205d859c2f8047bb")
        files = {f.name: f.read_text(encoding="utf-8") for f in (manifest, source)}
        report = static_node(tmp / case, files, db)
        data["static_declared"] = len({c["name"] for c in report["components"] if "requirement" in c})
        data["static_checked"] = report["coverage"]["checked"]
        data["osv_outside_pins"] = len(npm - hints)
        data["static_direct_in_osv"] = len({c["name"] for c in report["components"]} & {n for n, _ in npm})
    return data


def catalog_and_inputs(tmp):
    feeds, coordinates = _feeds(), []
    for eco, label in catalog.ECOSYSTEMS.items():
        records = []

        def add(name, selections, **kwargs):
            records.append(_record(eco, "GHSA-" + name, name, **kwargs))
            coordinates.extend((eco, name, v) for v in selections)

        add("range", ["0.9.9", "1.0.0", "1.1.9", "1.2.0"], events=[{"introduced": "1.0.0"}, {"fixed": "1.2.0"}])
        add("inclusive", ["1.0.0", "1.0.1"], events=[{"introduced": "0"}, {"last_affected": "1.0.0"}])
        add("listed", ["2.0.0", "2.0.1"], versions=["2.0.0"])
        if eco == "pypi":
            add("zero", ["1.9.0"], versions=["1.9"])
        if eco == "npm":
            add("upper", ["2.0.0"], events=[{"introduced": "0"}, {"limit": "2.0.0"}])
        feeds[eco] = _zip(*records)
        folder = tmp / "osv-scalibr" / label
        folder.mkdir(parents=True)
        (folder / "all.zip").write_bytes(feeds[eco])
    db = tmp / "catalog.sqlite"
    status = _update(db, feeds)
    assert all(f["state"] == "ready" for f in status.values())
    return db, coordinates


def compare_matching(binary, tmp, db, coordinates):
    source = tmp / "osv-scanner.json"
    packages = [{"package": {"ecosystem": catalog.ECOSYSTEMS[e], "name": n, "version": v}}
                for e, n, v in coordinates]
    source.write_text(json.dumps({"results": [{"packages": packages}]}), encoding="utf-8")
    rows = osv(binary, tmp, "osv-scanner:" + str(source))
    by_key = {(r["package"]["ecosystem"], r["package"]["name"], r["package"]["version"]):
              sorted(v["id"] for v in r.get("vulnerabilities", [])) for r in rows}
    assert len(by_key) == len(coordinates), by_key
    comparisons = []
    for eco, name, version in coordinates:
        selected = {"ecosystem": eco, "name": name, "version": version, "path": "input", "direct": True}
        result = scan.report(db, {"modules": [{"id": "test", "resolved_libraries": [selected]}]}, {})
        assert result["coverage"]["checked"] == 1, result
        ids = sorted(key for hit in result["findings"] for key in hit["sources"])
        other = by_key[catalog.ECOSYSTEMS[eco], name, version]
        comparisons.append({"ecosystem": eco, "case": name, "version": version, "daodan": ids, "osv": other})
    return comparisons


def git_catalog(tmp):
    git = tmp / "osv-scalibr/GIT"
    git.mkdir()
    (git / "all.zip").write_bytes(_zip({"id": "OSV-test", "modified": "2026-01-02T00:00:00Z",
                                        "affected": [{"package": {"ecosystem": "GIT", "name": "example"},
                                                      "versions": ["1.0.0"]}]}))


def main():
    binary = Path(sys.argv[1]).resolve()
    verify(binary, DIGEST)
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        db, coordinates = catalog_and_inputs(tmp)
        findings = compare_matching(binary, tmp, db, coordinates)
        results = [compare_reader(binary, tmp, db, case, lock) for case, lock in LOCKS.items()]
        captures = {}
        for case in ("hoppscotch", "memos", "full-stack-fastapi"):
            entries = recorded(case)
            captures[case] = {"sites": len(entries), "locked": sum(bool(d.get("lockedVersion")) for _, d in entries)}
        output = {"scanner": "v2.8.1", "fixtures": results, "recordings": captures, "matching": findings}
        if len(sys.argv) > 2:
            git_catalog(tmp)
            output["samples"] = [sample(binary, tmp, db, Path(sys.argv[2]).resolve(), case) for case in SAMPLES]
        print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
