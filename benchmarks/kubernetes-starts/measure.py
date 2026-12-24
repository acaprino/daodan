"""What each start of the reference projects with Kubernetes manifests takes from them, and what links to nothing.

    uv run --with 'modal[api-proxy-support]' modal run tests/modal_engine_pytest.py \
        --command "python benchmarks/kubernetes-starts/measure.py" \
        --fetch benchmarks/kubernetes-starts/results/links.json

On the VM worker with Daodan's own Kiri: Skaffold, Kustomize, Helm, Compose and BuildKit read the project there with no
network, as in step 4. No start runs and no model is asked. The project is fetched at the commit of its reference. The
output holds names and ports, never a value.
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[1] / "tests")]

CASES = ("anything-llm", "apache-answer", "atuin", "bank-of-anthos", "beszel", "bootzooka", "gin-vue-admin", "kuvasz",
         "opengist", "opengym", "pocket-id", "quarkus-super-heroes", "robot-shop", "spring-petclinic",
         "tilt-example-microservices", "voting-app")


def measured(case: str) -> dict:
    from daodan.core import container_runner, premap, snapshot
    from daodan.core.dynamic import deployment, variables_of
    from daodan.core.premap import compose, dockerfile, profiles, renovate
    from real_build_tools import checkout_source

    examples = HERE.parents[1] / "examples" / case
    pin = json.loads((examples / "source.json").read_text(encoding="utf-8"))
    secret = {one["name"] for one in json.loads((examples / "commands.json").read_text(encoding="utf-8"))["environment"]
              if one.get("secret")}
    with tempfile.TemporaryDirectory() as folder:
        project, manifest = Path(folder) / "project", Path(folder) / "map" / "manifest.sqlite"
        checkout_source(project, pin)
        snapshot.read_project(project, manifest)
        record = premap.write(manifest, runner=container_runner.runner(manifest),
                              sources=(profiles.FILES_READER, renovate, compose, profiles, dockerfile))
    starts, linked = [], []
    for start in record.get("starts") or ():
        held = deployment.containers(record, start)
        linked += held
        named = {name for name, _ in deployment.options(record, start)}
        left = deployment.manual(record, start)
        found = deployment.port(record, start)
        starts.append({
            "root": start["root"], "declared_in": start["declared_in"], "mode": start.get("mode"),
            "port": start.get("port"), "deployed": found and {"port": found[0], "declared_in": found[1]},
            "linked": sorted({f"{one['declared_in']} ({one['profile']}) {one['workload']}/{one['container']}" for one in held}),
            "ports": sorted({port for one in held for port in one["ports"]}),
            "values": sorted(named), "disagree": sorted(item["name"] for item in variables_of(
                record, None, "starts", start["root"], choice=None)["items"] if len(item["options"]) > 1),
            "marked_secret": sorted(named & secret), "manual": left["variables"], "files": left["files"],
            "unread": left["unread"]})
    containers = record.get("workload_containers") or []
    return {"commit": pin["commit"], "starts": starts, "image_builds": record.get("image_builds") or [],
            "unlinked": sorted({one["image"] for one in containers if one not in linked}),
            "containers": len(containers),
            "gaps": sorted({f"{gap['kind']}: {gap.get('path')}" for gap in record.get("gaps") or ()})}


def main(cases: list[str]) -> int:
    results = {}
    for case in cases or CASES:
        began = time.monotonic()
        try:
            results[case] = measured(case)
        except Exception as error:  # noqa: BLE001 - a case that fails is said and leaves the others
            results[case] = {"failed": f"{type(error).__name__}: {error}"[:600]}
        results[case]["seconds"] = round(time.monotonic() - began)
        print("CASE", case, json.dumps(results[case])[:1500], flush=True)
        out = HERE / "results" / "links.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return int(any("failed" in one for one in results.values()))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
