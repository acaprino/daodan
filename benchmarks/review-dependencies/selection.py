"""Print selection for two manifest projections. No checkout, tools, review workers or model calls."""
import json

from daodan.core import review_roster

# Unit, package, old/new request. The second version pair is illustrative.
CASES = (
    ("viewer", "@acaprino/sigrid", "0.0.56", "0.0.58"),
    ("packages/component-library", "react", "18", "19"),
)


def project(unit, package, before, after):
    path = f"{unit}/package.json"
    diff = (f"--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n"
            f'-"{package}": "{before}"\n+"{package}": "{after}"\n')
    candidate = {"root": "/project", "target": "."}
    stack = {**candidate, "units": [{"paths": [unit], "technologies": ["react"]},
                                    {"paths": ["other"], "technologies": ["tauri"]}]}
    result = review_roster.compute("branch", diff, None, None, False,
                                   context={"candidate": candidate}, technologies=stack)
    return {"path": path, "roster": result["roster"],
            "required": [entry["specialist_id"] for entry in result["required_specialists"]]}


if __name__ == "__main__":
    for case in CASES:
        print(json.dumps(project(*case)))
