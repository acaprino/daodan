"""DR-D8. Read the stylesheet adapter's inputs from pinned D03.2b snapshots, without running a project."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from daodan.core import analyzer_strategy, code_graph  # noqa: E402
from daodan.core.indexers import css  # noqa: E402


def measure(manifest, pin):
    with code_graph.Snapshot(manifest) as snapshot:
        info = snapshot.store["git"]
        if not info.get("commit") or not pin.startswith(info["commit"]) or info["dirty"] is not False:
            raise ValueError(f"{manifest}: expected a clean checkout of {pin}")
        files = set(snapshot.checkout.values())
        offered = set(analyzer_strategy.adapter_for("css").snapshot_options(snapshot)["files"])
        eligible = {f for f in files if Path(f).suffix.lower() in css.READS}
        groups = {"scripts": css.css_typescript.SUFFIXES, "markup": css.MARKUP, "sheets": css.STYLESHEETS}
        missing = eligible - offered
        return {"commit": pin, "eligible": len(eligible), "offered": len(offered),
                "missing": sorted(missing), "extra": sorted(offered - eligible),
                "missing_by_kind": {k: sum(f.lower().endswith(suffixes) for f in missing)
                                    for k, suffixes in groups.items()}}


if __name__ == "__main__":
    pins = json.loads((HERE.parent / "stack-coverage/module-comparison.json").read_bytes())["projects"]
    for name, project in sorted(pins.items()):
        if project.get("repo"):
            result = measure(Path(sys.argv[1]) / name / "run-1/manifest.sqlite", project["commit"])
            print(json.dumps({"project": name, **result}), flush=True)
