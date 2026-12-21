"""The selection of the box `runnable`, asked of a real model on the static records of the thirteen cases.

    python benchmarks/box-context/selection.py given <work> --out results/runnable-given-static.json   # on Modal
    python benchmarks/box-context/selection.py ask results/runnable-given-static.json [--endpoint janura-bench] [--model <id>] --runs 2 --out <file>
    python benchmarks/box-context/selection.py gate <before.json> <after.json>

`given` reads each case of `cases.CASES` up to the static graph (`cases.analysed`, `fast_scan`: no container) and keeps
the box's input (`runnable.given`), so every version is asked on the same rows. `ask` runs the box of the checkout it
runs in (its version is in the record) on that input, `--runs` times, with the benchmark's engine (`ask.engine_of`), and
scores the units that pass against the labels (`score.selection`); it also counts how many types match the corpus'
references (`examples/<case>/graph.json`, a module by its folder and name). `gate` is the rule written before the
measure (`runnable-taxonomy.md`, «Decision rule»): over the runs pooled, the later version keeps at least 90% of the
relevant units and no fewer than the earlier one, with every call answered.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases  # noqa: E402
import score  # noqa: E402


def given(work: Path) -> dict:
    from daodan.core.delegated_tasks import commands, runnable
    found = {}
    for case in cases.CASES:
        manifest = cases.analysed(case, work)
        found[case] = runnable.given(manifest, graph=commands._graph(manifest), premap_record=commands._premap(manifest))
        print(f"{case}: {len(found[case]['modules'])} modules", flush=True)
    return found


def _classification(record: dict) -> tuple[str | None, str | None, tuple[str, ...]] | None:
    from daodan.core.module_taxonomy import from_legacy_type
    if "category" in record and "kind" in record:
        cat, kind = record.get("category"), record.get("kind")
        if cat is None and kind is None:
            return None
        return (cat, kind, tuple(sorted(record.get("surfaces") or ())))
    legacy = from_legacy_type(record.get("type"))
    if legacy is None:
        return None
    return (legacy["category"], legacy["kind"], tuple(sorted(legacy["surfaces"])))


def _types(case: str, said: list[dict], rows: list[dict]) -> tuple[int, int]:
    """Of the answers on modules the reference has (matched by canonical `unit_key` or `(root, name)`), how many match its (category, kind, surfaces)."""
    from daodan.core.module_taxonomy import norm_root, unit_key
    ref_mods = json.loads((cases.EXAMPLES / case / "graph.json").read_text(encoding="utf-8"))["modules"]
    by_ukey = {
        unit_key(one.get("name"), one.get("root"), one.get("tool"), all_units=ref_mods): _classification(one)
        for one in ref_mods
    }
    by_pair = {(norm_root(one.get("root")), one.get("name") or norm_root(one.get("root"))): _classification(one)
               for one in ref_mods}
    roots = {row["unit"]: norm_root(row.get("root")) for row in rows}
    pairs = []
    for one in said:
        u = one["unit"]
        wanted = by_ukey.get(u)
        if wanted is None:
            norm_u = u.replace(" @", "@")
            base = (norm_u[0] + norm_u[1:].split("@", 1)[0]).strip() if len(norm_u) > 1 and "@" in norm_u[1:] else norm_u
            wanted = by_ukey.get(norm_u) or by_pair.get((roots.get(u), base)) or by_pair.get((roots.get(u), norm_u))
        pairs.append((wanted, _classification(one)))
    known = [(wanted, got) for wanted, got in pairs if wanted is not None]
    return len(known), sum(wanted == got for wanted, got in known)


def ask(inputs: dict, model: str, runs: int, *, engine_name: str = "remote", endpoint: str = "janura-bench") -> dict:
    from daodan.core import delegated_tasks
    from daodan.core.delegated_tasks import runnable
    import ask as asking
    label = asking.model_label(model, engine=engine_name, endpoint=endpoint)
    rows, totals = [], {"relevant": 0, "relevant_passed": 0, "irrelevant": 0, "irrelevant_passed": 0,
                        "typed": 0, "typed_right": 0, "calls": 0, "not_ran": 0}
    for run in range(runs):
        for case in [case for case in cases.CASES if case in inputs]:
            modules, engine = inputs[case], asking.engine_of(model, engine=engine_name, endpoint=endpoint)
            record = delegated_tasks.run(runnable.TASK, modules, engine)
            passed = runnable.units(modules, record)
            truth = json.loads((score.NEEDED / f"{case}.json").read_text(encoding="utf-8"))
            roots = {row["unit"]: row["root"] for row in modules["modules"]}
            row = {"run": run, "case": case, "state": record["state"], "calls": engine.calls,
                   **score.selection(truth, roots, passed)}
            row["typed"], row["typed_right"] = _types(case, (record.get("output") or {}).get("modules") or [],
                                                      modules["modules"])
            row["dropped"] = sorted(set(roots) - set(passed))
            rows.append(row)
            for key in totals:
                totals[key] += row.get(key, 0) if key != "not_ran" else row["state"] != "ran"
            print(json.dumps(row), flush=True)
    return {"version": runnable.VERSION, "model": label, "runs": runs, "all": totals, "cases": rows}


def gate(before: dict, after: dict) -> dict:
    if before["model"] != after["model"] or before["runs"] != after["runs"]:
        raise ValueError("the gate compares two versions for the same model and the same runs")
    wanted, kept = after["all"]["relevant"], after["all"]["relevant_passed"]
    retained = wanted > 0 and 10 * kept >= 9 * wanted
    no_loss = kept >= before["all"]["relevant_passed"]
    complete = not before["all"]["not_ran"] and not after["all"]["not_ran"]
    return {"model": after["model"], "passed": retained and no_loss and complete, "relevant_retained": retained,
            "no_fewer_than_before": no_loss, "runs_complete": complete,
            "relevant_passed": [before["all"]["relevant_passed"], kept], "relevant": wanted,
            "irrelevant_passed": [before["all"]["irrelevant_passed"], after["all"]["irrelevant_passed"]],
            "types_right": [f"{one['all']['typed_right']}/{one['all']['typed']}" for one in (before, after)]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("given", "ask", "gate"))
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--engine", default="remote", help="Mukade engine: remote (default) or a local harness (e.g. claude_code)")
    parser.add_argument("--endpoint", default="janura-bench", help="Portable Mukade endpoint profile from .mukade/endpoints.json")
    parser.add_argument("--model", default="", help="Optional model id override (defaults to the endpoint profile's model)")
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--out", type=Path)
    said = parser.parse_args()
    if said.step == "given":
        result = given(said.paths[0].resolve())
    elif said.step == "ask":
        chosen_model = said.model or ("" if said.engine == "remote" else "sonnet")
        with tempfile.TemporaryDirectory(prefix="selection-") as scratch:  # the engine's empty folder, as `ask.py` keeps it
            previous_tempdir = tempfile.tempdir
            tempfile.tempdir = scratch
            try:
                result = ask(
                    json.loads(said.paths[0].read_text(encoding="utf-8")),
                    chosen_model,
                    said.runs,
                    engine_name=said.engine,
                    endpoint=said.endpoint,
                )
            finally:
                tempfile.tempdir = previous_tempdir
    else:
        result = gate(*(json.loads(path.read_text(encoding="utf-8")) for path in said.paths))
    text = json.dumps(result, ensure_ascii=False, indent=1) + "\n"
    if said.out:
        said.out.parent.mkdir(parents=True, exist_ok=True)
        said.out.write_text(text, encoding="utf-8")
    else:
        print(text)
