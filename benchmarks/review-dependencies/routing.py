"""Replay specialist routing on the two module projections in selection.py."""
from functools import cache

from selection import CASES
from daodan.core import composition, review_roster

CASES_BY_ROLE = {
    "build-release": ".github/workflows/release.yml",
    "deployment-boundary": "k8s/deployment.yaml",
    "memory-safety": "src/codec.c",
    "client-context": "browser/postMessage.ts",
    "http-framing": "server/http_parser.ts",
    "identity-transition": "auth/oauth/callback.ts",
    "local-ipc": "ipc/channel.ts",
    "message-authority": "queues/consumer.ts",
    "agent-harness": "agent-harness/approve.ts",
    "execution-containment": "sandbox/launch.ts",
    "control-parity": "middleware/auth.ts",
    "secure-default": "config/defaults.ts",
    "value-abuse": "checkout/total.ts",
}


@cache
def _catalog():
    return composition.load_catalog(composition.DEFAULT_ROOT)


def members(unit, path, shape):
    path = f"{unit}/{path}"
    diff = f"--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n-old\n+new\n"
    candidate = {"root": "/project", "target": "."}
    stack = {**candidate, "units": [{"paths": [unit], "technologies": ["react"]},
                                   {"paths": ["other"], "technologies": ["tauri"]}]}
    result = review_roster.compute(shape, diff, None, None, False, technologies=stack,
                                   context={"candidate": candidate, "catalog": _catalog()})
    bound = composition.bind(result, {"candidate": candidate, "selection": "automatic",
                                      "knowledge_selection": ""}, composition.DEFAULT_ROOT)
    if shape == "light":
        assert len(bound["jobs"]) == 1
    names = {m for job in bound["jobs"] for m in job["specialist_ids"]}
    assert "senior-review:tauri-ipc-auditor" not in names
    return names


if __name__ == "__main__":
    for shape in ("branch", "light"):
        for unit, *_ in CASES:
            hits = controls = 0
            for name, path in CASES_BY_ROLE.items():
                role = f"senior-review:{name}-auditor"
                hits += role in members(unit, path, shape)
                controls += sum(role in members(unit, p, shape) for p in ("tests/" + path, "src/value.ts"))
            total = len(CASES_BY_ROLE)
            print(shape, unit, hits, "of", total, "controls", controls, "of", 2 * total)
