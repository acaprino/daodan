"""Check which APT declarations from BuildKit reach the list of selectable preparations."""
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))

from real_build_tools import checkout_source  # noqa: E402
from daodan.core import container_runner, egress, premap, snapshot  # noqa: E402
from daodan.core.delegated_tasks import commands  # noqa: E402
from daodan.core.premap import shell  # noqa: E402
from daodan.core.preparation import system_packages  # noqa: E402

CASES = ("ctfd", "linkding", "paperless-ngx", "healthchecks", "atuin")


def measure(name, directory):
    pin = json.loads((ROOT / "examples" / name / "source.json").read_bytes())
    project, manifest = directory / "project", directory / "manifest.sqlite"
    checkout_source(project, pin)
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        record = premap.write(manifest, sources=(premap.module_graph, premap.dockerfile),
                              runner=container_runner.runner(manifest))
        answers = egress.answered(str(project))
    sites = {}
    for build in record.get("docker_builds", []):
        for stage in build["stages"]:
            for item in stage["commands"]:
                if item["kind"] != "RUN" or not item.get("cmd"):
                    continue
                args = item["cmd"]
                candidates = (shell.commands(args[0]) or []) if item.get("shell") else [({}, args)]
                for _, words in candidates:
                    if packages := system_packages.requested(words):
                        site = f"{build['dockerfile']}#L{item['line']}"
                        sites.setdefault(site, set()).update(packages)
    return {"case": name, "commit": pin["commit"], "network": answers,
            "builds": len(record.get("docker_builds", [])), "sites": {k: sorted(v) for k, v in sites.items()},
            "prepares": [r for r in commands.declared(record).get("prepares", []) if r["argv"][:2] == ["apt-get", "install"]]}


if __name__ == "__main__":
    for case in sys.argv[1:] or CASES:
        with tempfile.TemporaryDirectory() as work:
            print("APT_RESULT", json.dumps(measure(case, Path(work)), sort_keys=True), flush=True)
