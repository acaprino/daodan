"""Freeze, per project, Step 4's assignments and the stack review's input in inputs/<case>.json. No model is asked.

    modal run tests/modal_engine_pytest.py --command "python benchmarks/stack-review/discover.py atuin" \
        --fetch benchmarks/stack-review/inputs/atuin.json

On the VM worker with Daodan's own Kiri: the workspace members of a monorepo come from the build tools' own models
(`npm`, `cargo`, `gradle`), which run only in Daodan's container; without it a monorepo is one virtual module and the
labels on its members go unscored. One case per invocation keeps within the VM's hour. The project is fetched at its
pin and analysed up to `find_modules`; nothing of the project runs outside that container. Each host Kiri asks for is
allowed once, for this analysis only, and kept in `network` (AGENTS.md, «Approvazioni di rete nei test Kiri»); one Kiri
marks as the user's own network (a non-public address, localhost) is refused, and its proxy reaches public addresses
only (`egress_proxy.connect_public`). `open` keeps every question the review would ask with no budget, in rank order,
so that the score tells a blind spot from a question the budget left out. The arms then read only the frozen file: the
same snapshots, questions and evidence for B and C and every repetition.
"""
import json
import os
import sys
import tempfile
import threading
from datetime import date
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]), str(HERE.parents[1] / "tests")]

from corpus import CASES, source  # noqa: E402


def _answering(key: str, asked: list, stop: threading.Event) -> None:
    """Kiri's requests of this analysis as the app gets them: «once», «no» for one it marks as the user's network."""
    from daodan.core import egress
    while not stop.is_set():
        try:
            rows = egress.pending(key)
            for said in ("once", "no"):
                hosts = list(dict.fromkeys(row["host"] for row in rows if bool(row.get("network")) == (said == "no")))
                if hosts:
                    egress.reply(key, hosts, said)
                    asked.extend({"host": row["host"], "port": row.get("port"), "tool": row.get("tool") or "",
                                  "reply": said} for row in rows if row["host"] in hosts)
        except (OSError, ValueError) as error:  # a request answered meanwhile: asked again at the next turn
            print("EGRESS", type(error).__name__, error, flush=True)
        stop.wait(0.3)


def frozen(case: str) -> dict:
    from daodan.core import container, egress, modules, pipeline, snapshot
    from daodan.core.delegated_tasks import stack_review
    from real_build_tools import checkout_source

    pin = source(case)
    engine = container.find_engine().name  # a Gap here: without Daodan's container the inputs would miss the members
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder) / "project"
        checkout_source(project, pin)
        manifest = Path(folder) / "snapshot" / "manifest.sqlite"
        snapshot.read_project(project, manifest)
        asked, stop = [], threading.Event()
        answers = threading.Thread(target=_answering, args=(egress.project_of(manifest), asked, stop), daemon=True)
        with mock.patch.dict(os.environ, {egress.ANSWERS: "app"}):  # a run waits for the answer, as in the app
            answers.start()
            try:
                pipeline.run(manifest, stop="find_modules")
            finally:
                stop.set()
                answers.join(timeout=2)
        record, facts, graph = stack_review._verified(manifest)
        physical = {m["id"]: m["paths"] for m in graph["modules"] if m.get("provenance") in modules.PHYSICAL}
        units = {unit["id"]: {
            "paths": physical[unit["id"]], "technologies": sorted(unit.get("technologies") or ()),
            "libraries": sorted({(lib.get("id") or "", lib["ecosystem"], lib["name"]) for lib in unit.get("libraries") or ()}),
        } for unit in record.get("units") or () if unit["id"] in physical}
        if not any(s["source"].partition("@")[0] == "stack-analyser" and s["state"] == "ran"
                   for s in facts.get("sources") or ()):
            raise RuntimeError(f"{case}: the scanner did not run")
        with mock.patch.multiple(stack_review, CALLS=len(physical) + 1, CHARS=sys.maxsize):
            unbounded = stack_review.build(record, facts, graph)
        return {"case": case, "repo": pin["repo"], "commit": pin["commit"], "made": date.today().isoformat(),
                "container": engine, "network": asked,
                "sources": {s["source"].partition("@")[0]: s["state"] for s in facts.get("sources") or ()},
                "checkers": record.get("checkers") or [], "gaps": record.get("gaps") or [],
                "modules": units, "given": stack_review.build(record, facts, graph),
                "open": [{"module": call["module"], "candidate": q["candidate"], "issue": q["issue"],
                          "component": q["component"]} for call in unbounded["calls"] for q in call["questions"]]}


def main(argv: list[str]) -> int:
    for case in argv or CASES:
        if case not in CASES:
            raise SystemExit(f"unknown case {case}: {', '.join(CASES)}")
        data = frozen(case)
        (HERE / "inputs").mkdir(exist_ok=True)
        (HERE / "inputs" / f"{case}.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(f"{case}: {len(data['modules'])} modules, {len(data['given']['calls'])} calls, "
              f"{sum(len(c['questions']) for c in data['given']['calls'])} questions of {len(data['open'])} open, "
              f"{len(data['network'])} hosts answered", flush=True)
    return 0


def test_kiri_s_requests_are_answered_once_and_kept(monkeypatch):
    from daodan.core import egress
    waiting = [{"host": "repo.yarnpkg.com", "port": 443, "tool": "npm", "network": False},
               {"host": "192.168.1.10", "port": 443, "network": True}]
    said, asked, stop = [], [], threading.Event()

    def reply(key, hosts, answer):
        said.append((key, hosts, answer))
        waiting[:] = [row for row in waiting if row["host"] not in hosts]
        if not waiting:
            stop.set()

    monkeypatch.setattr(egress, "pending", lambda key: list(waiting))
    monkeypatch.setattr(egress, "reply", reply)
    _answering("p", asked, stop)
    assert said == [("p", ["repo.yarnpkg.com"], "once"), ("p", ["192.168.1.10"], "no")]
    assert [(row["host"], row["tool"], row["reply"]) for row in asked] == [
        ("repo.yarnpkg.com", "npm", "once"), ("192.168.1.10", "", "no")]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
