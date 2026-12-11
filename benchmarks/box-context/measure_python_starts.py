"""Recheck the six skipped Python manifests with the pinned analyser on Modal."""
import json
import sys
from pathlib import Path

import cases
from daodan.core import file_inventory, pipeline, premap, stack_recognition
from daodan.core.delegated_tasks import runnable


def measure(case: str, work: Path) -> dict:
    project = cases.fetched(case, work)
    manifest = cases.manifest(case, work)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    file_inventory.write(project, manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    stack = stack_recognition.recorded(manifest)
    if "stack-analyser" not in stack.get("ran", ()):
        raise RuntimeError(f"{case}: stack-analyser unavailable: {stack.get('gaps')}")
    record = json.loads(premap.path(manifest).read_text(encoding="utf-8"))
    proof = next((entry["signs"] for entry in stack["found"] if entry["id"] == "python"), [])
    reader = next((s["state"] for s in record["sources"] if s["source"] == premap.label(premap.python_build)), None)
    scripts = {s["declared_in"]: s["argv"] for s in record.get("starts", ()) if "#project.scripts." in s["declared_in"]}
    return {"case": case, "python_file": proof[0]["path"] if proof else None, "python_build": reader,
            "scripts": scripts, "shown_starts": {m["unit"]: m["starts"] for m in runnable.given(manifest)["modules"]
                                                 if m["starts"]}}


if __name__ == "__main__":
    for case in sys.argv[2:] or ("czkawka", "python-semver", "atuin", "elia", "frogmouth", "rich"):
        print(json.dumps(measure(case, Path(sys.argv[1]))), flush=True)
