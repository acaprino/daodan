"""Recreate the eight D11.1 pins or publish the command and navigation counts from a Kiri run."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEB = ("astro-paper", "convertx", "solid-hackernews", "spring-petclinic", "streamlit-llm-examples",
       "sveltekit-realworld")
FLOWS = ("linkding", "robot-shop")
PROFILE = {"verify": False, "explore": True, "automatic_approvals": True, "planner": False,
           "discovery": False, "skills": "off", "correct": 0, "memory_gb": None}


def sources():
    original = json.loads((HERE.parent / "ui-flows-auth/measure.json").read_bytes())["projects"]
    for name in (*WEB, *FLOWS):
        source = json.loads((HERE.parents[1] / "examples" / name / "source.json").read_bytes())
        if name in WEB:
            source.update({key: original[name][key] for key in ("repo", "commit")})
        yield name, source


def project(name, row):
    def only(item, *keys):
        return {key: item[key] for key in keys if key in item}

    apps = []
    for app in row.get("apps", []):
        result = only(app, "root", "declared_in", "state", "seconds", "exit", "port", "exploration_incomplete")
        if "explored" in app:
            result["explored"] = only(app["explored"], "pages", "pressed", "controls", "failed", "skipped")
        apps.append(result)
    return {"case": name, **only(row, "commit", "state", "seconds"), "apps": apps,
            "planned": [only(entry, "root", "declared_in", "runner", "argv") for entry in row.get("starts", [])],
            "gaps": sorted({gap["kind"] for gap in row.get("gaps", [])})}


def evidence(report):
    pins = dict(sources())
    if not PROFILE.items() <= report.items() or not report["projects"].keys() <= pins.keys():
        raise ValueError("unexpected exploration settings or project")
    for name, row in sorted(report["projects"].items()):
        if pins[name]["commit"] != row["commit"]:
            raise ValueError(f"{name}: different revision")
        yield {"daodan": report["daodan"], **project(name, row)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--catalogue", type=Path)
    mode.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.catalogue:
        for name, source in sources():
            folder = args.catalogue / name
            folder.mkdir(parents=True, exist_ok=False)
            (folder / "source.json").write_text(json.dumps(source), encoding="utf-8")
    else:
        for entry in evidence(json.loads(args.report.read_bytes())):
            print(json.dumps(entry, sort_keys=True))
