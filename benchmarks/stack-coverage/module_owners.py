"""D03.2b. Preserve the actual file owners in Step 4 alongside the D03.2a scanner observations."""
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
NATIVE = ("geolibre", "atuin", "ctfd", "linkding")


def project_pins():
    baseline = json.loads((HERE / "module-after.json").read_bytes())["projects"]
    return {case: {k: baseline[case][k] for k in ("commit", "repo")} for case in NATIVE}


def ownership(folder, sites):
    """Keep the original file attribution even when a technology is not recognized or a root is virtual."""
    from daodan.core import modules, technologies

    graph = json.loads((folder / "modules.json").read_bytes())
    facts = json.loads((folder / "premap.json").read_bytes())
    physical = [m for m in graph["modules"] if m["provenance"] in modules.PHYSICAL]
    requirements = technologies.requirements_of(facts)
    roots = {item["root"] for item in sites}
    files = {site.rsplit(":", 1)[0] for item in sites for site in item["sites"]}
    owners = []
    for module in graph["modules"]:
        if module.get("location") == "external":
            continue
        owned = technologies.owned_files(module, physical, requirements) & files
        if owned or roots.intersection(module["paths"]):
            owners.append({**{k: module[k] for k in ("id", "kind", "provenance", "paths")},
                           "files": sorted(owned), "ecosystems": sorted(module.get("ecosystems") or [])})
    return {"owners": owners, "source_gaps": dict(Counter(g["kind"] for g in facts.get("gaps", []))),
            "units": [{k: u.get(k) for k in ("root", "kind", "manifest")} for u in facts["units"]
                      if u["root"] in roots]}


def full(source):
    """Called only by the Kiri VM. Use the existing discovery driver and the same site labels."""
    sys.path[:0] = [str(HERE), str(HERE.parent / "module-discovery")]
    import discovery
    import module_scan

    case, = [name for name, pin in project_pins().items() if pin == source]
    labels = module_scan.read(HERE / "module-cases.json")[case]
    project = Path("/work") / f"{case}-{source['commit'][:8]}"
    out = Path("/work/out")
    project.parent.mkdir(parents=True, exist_ok=True)
    discovery.checkout(project, source)
    if module_scan.git(project, "rev-parse", "HEAD") != source["commit"]:
        raise ValueError("unexpected checkout revision")
    result = discovery.measure(project, out, fast_scan=False)
    row = {k: result[k] for k in ("state", "seconds", "network")}
    if result["state"] != "ran":
        return {**row, "failed_steps": sorted(result.get("failed") or {})}
    observations = module_scan.record(out / "manifest.sqlite", labels)
    return {**row, **observations, **ownership(out, labels)}


if __name__ == "__main__":
    print("RESULT " + json.dumps(full(json.loads(sys.argv[1])), ensure_ascii=False), flush=True)
