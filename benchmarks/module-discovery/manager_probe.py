"""Compare recursive and local pnpm answers on frozen checkouts in a Modal Kiri VM."""
import json
from pathlib import Path
import posixpath
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))

from real_build_tools import checkout_source  # noqa: E402
from daodan.core import container_runner, egress, pipeline, snapshot  # noqa: E402
from daodan.core.premap import node_workspaces  # noqa: E402

CASES = {
    "polar": [".", "sdk/cli-commands", "clients", "clients/adapters/better-auth/example"],
    "hono": [".", "benchmarks/fetch"],
    "clash-verge-rev": ["."],
    "bluesky-social-app": ["."],
    "rn-template-obytes": [".", "cli", "docs"],
    "beekeeper-studio": [".", "apps/ui-kit/examples/html", "apps/ui-kit/examples/react"],
    "graphiql": [".", "examples/graphiql-nextjs"],
    "dokploy": [".", "packages/server/src/emails"],
}


def evidence(directory, answer):
    result = {"exit": answer["returncode"]}
    try:
        table = json.loads(answer["stdout"])
        paths = sorted(posixpath.relpath(row["path"], answer["root"]) for row in table)
    except (ValueError, KeyError, TypeError):
        return {**result, "format": "empty" if not answer["stdout"].strip() else "other"}
    return {**result, "count": len(paths), "here": directory in paths, "root": "." in paths}


def measure(case, folders, work):
    pin = json.loads((ROOT / "examples" / case / "source.json").read_bytes())
    project = work / "project"
    checkout_source(project, pin)
    probes = []
    for folder in folders:
        probe = node_workspaces.command(folder, "pnpm")
        probes.extend([probe, node_workspaces.command(folder, "pnpm", workspace=False)])
    with snapshot.staged_read(project, work / "manifest.sqlite") as context:
        step = pipeline.REGISTRY.steps[0]
        step.checked(step.run(context))
        with egress.analysis(str(project), allow_all_hosts=True):
            answers = container_runner.runner(context.inventory)(probes)
            network = egress.answered(str(project))
    return {"case": case, "commit": pin["commit"], "network": network,
            "folders": {folder: {"recursive": evidence(folder, recursive), "local": evidence(folder, local)}
                        for folder, recursive, local in zip(folders, answers[::2], answers[1::2], strict=True)}}


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x", encoding="utf-8") as output:
        for case, folders in CASES.items():
            with tempfile.TemporaryDirectory() as work:
                row = measure(case, folders, Path(work))
                print(json.dumps(row), file=output, flush=True)
                print(case, row["folders"], flush=True)
