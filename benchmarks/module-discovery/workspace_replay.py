"""W2. Re-read the pinned package data with saved manager membership. No process from a checkout runs."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from daodan.core import premap, snapshot  # noqa: E402
from daodan.core.premap import node_workspaces, npm, npm_lock  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402


def receipt(result):
    # Exclude TypeScript's anonymous config-only contributions from the manager's member list.
    facts = result["premap"]
    return {"case": result["case"], "commit": result["commit"], "daodan": result["daodan"],
            "packages": sorted({u["root"] for u in facts["units"] if u["kind"] == "npm-package" and u.get("manifest")}),
            "failed": sorted({g["path"] for g in facts["gaps"] if g.get("source", "").startswith("npm@")
                              and g["kind"] == "model_failed" and "workspace model unavailable" in g["detail"]})}


def replay(context, saved):
    documents = npm_lock.manifests(context)
    _, groups = node_workspaces.scopes(context.inventory, documents)
    commands, responses = [], []
    for (root, manager), folders in groups.items():
        failed = set(folders).intersection(saved["failed"])
        if failed:
            if failed != set(folders):
                raise ValueError(f"{root}: partial failure receipt")
            response = {"returncode": 1, "stdout": "", "stderr": ""}
        elif manager == "pnpm":
            members = sorted(set(folders).intersection(saved["packages"]))
            if not members:
                continue
            response = {"returncode": 0, "root": "/work", "stderr": "",
                        "stdout": json.dumps([{"path": f"/work/{path}"} for path in members])}
        else:
            continue
        commands.append(node_workspaces.command(root, manager))
        responses.append(response)
    facts = npm.read(context, commands, responses)
    units = facts["facts"]["units"]
    return {"independent": sorted(u["root"] for u in units if u.get("config", {}).get("independent")),
            "links": sorted([u["root"], name] for u in units for name in u.get("depends_on", ())),
            "gaps": sorted(g["path"] for g in facts["gaps"])}


def measure(project, saved):
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip()
    if sha != saved["commit"] or subprocess.check_output(["git", "status", "--porcelain"], cwd=project):
        raise ValueError("use a clean checkout at the receipt's commit")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "inventory.sqlite"
        snapshot.write_inventory(project, path)
        with open_snapshot(path) as store:
            return replay(premap.Context(path, store), saved)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projects", type=Path, help="directory of clean checkouts named after the pinned cases")
    parser.add_argument("receipts", type=Path, help="saved JSON list of cases, packages and failed folders")
    args = parser.parse_args()
    for row in json.loads(args.receipts.read_bytes()):
        print(json.dumps({"case": row["case"], **measure(args.projects / row["case"], row)}, sort_keys=True))
