"""Freeze, per project, Step 4's assignments and the stack review's input in inputs/<case>.json. No model is asked.

    modal run tests/modal_engine_pytest.py --command "python benchmarks/stack-review/discover.py atuin" \
        --fetch benchmarks/stack-review/inputs/atuin.json

On the VM worker with Daodan's own Kiri: the workspace members of a monorepo come from the build tools' own models
(`npm`, `cargo`, `gradle`), which run only in Daodan's container; without it a monorepo is one virtual module and the
labels on its members go unscored. One case per invocation keeps within the VM's hour. The project is fetched at its
pin and analysed up to `find_modules`; nothing of the project runs outside that container. The arms then read only the
frozen file: the same snapshots, questions and evidence for B and C and every repetition.
"""
import json
import sys
import tempfile
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]), str(HERE.parents[1] / "tests")]

from corpus import CASES, source  # noqa: E402


def frozen(case: str) -> dict:
    from daodan.core import container, modules, pipeline, snapshot
    from daodan.core.delegated_tasks import stack_review
    from real_build_tools import checkout_source

    pin = source(case)
    engine = container.find_engine().name  # a Gap here: without Daodan's container the inputs would miss the members
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder) / "project"
        checkout_source(project, pin)
        manifest = Path(folder) / "snapshot" / "manifest.sqlite"
        snapshot.read_project(project, manifest)
        pipeline.run(manifest, stop="find_modules")
        record, facts, graph = stack_review._verified(manifest)
        physical = {m["id"]: m["paths"] for m in graph["modules"] if m.get("provenance") in modules.PHYSICAL}
        units = {unit["id"]: {
            "paths": physical[unit["id"]], "technologies": sorted(unit.get("technologies") or ()),
            "libraries": sorted({(lib.get("id") or "", lib["ecosystem"], lib["name"]) for lib in unit.get("libraries") or ()}),
        } for unit in record.get("units") or () if unit["id"] in physical}
        if not any(s["source"].partition("@")[0] == "stack-analyser" and s["state"] == "ran"
                   for s in facts.get("sources") or ()):
            raise RuntimeError(f"{case}: the scanner did not run")
        return {"case": case, "repo": pin["repo"], "commit": pin["commit"], "made": date.today().isoformat(),
                "container": engine,
                "sources": {s["source"].partition("@")[0]: s["state"] for s in facts.get("sources") or ()},
                "checkers": record.get("checkers") or [], "gaps": record.get("gaps") or [],
                "modules": units, "given": stack_review.build(record, facts, graph)}


def main(argv: list[str]) -> int:
    for case in argv or CASES:
        if case not in CASES:
            raise SystemExit(f"unknown case {case}: {', '.join(CASES)}")
        data = frozen(case)
        (HERE / "inputs").mkdir(exist_ok=True)
        (HERE / "inputs" / f"{case}.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(f"{case}: {len(data['modules'])} modules, {len(data['given']['calls'])} calls, "
              f"{sum(len(c['questions']) for c in data['given']['calls'])} questions", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
