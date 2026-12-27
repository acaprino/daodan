"""What the synthesis of step 8 adds to the map the code builds, and how much of it is false.

    python benchmarks/map-synthesis/measure.py room <handoffs>
    python benchmarks/map-synthesis/measure.py ask <handoffs>
    python benchmarks/map-synthesis/measure.py wide <handoffs>
    python benchmarks/map-synthesis/measure.py score
    pytest --noconftest benchmarks/map-synthesis/measure.py

`<handoffs>` holds one unpacked folder for each project (`analysis/`, `prepared-run/`, `prepared.json`), prepared in Kiri
by `benchmarks/blind-discovery/`. Each command copies one over `/work`, the path its records name, and deletes what was
there. `room` counts what the code leaves to add and calls no model. `ask` runs the three functions of step 8 through
Mukade (`DAODAN_MUKADE`), one call at a time, and keeps each call and the records left. `wide` asks the links and the
map again with a larger output limit. `score` reads those files and `judgements.json`. The rule is in the README.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(REPO / "tests"), str(HERE.parent / "blind-discovery")]

CASES, REPEATS, PROFILE, SECONDS = ("bank-of-anthos", "linkding"), 3, "janura-bench", 900
WORK, RESULTS = Path("/work"), HERE / "results"
CONFIRMED, FALSE, NOT_SHOWN = "confirmed", "false", "not shown"
EDGES_FOR_RULE, SYMBOL_CARDS = 10, 10
FUNCTIONS = {"ask": ("links", "system_map", "cards"), "wide": ("links", "system_map")}
WIDE_OUTPUT = 49_152  # tokens; the profile has 16,384
CARD_LISTS = ("preconditions", "postconditions", "side_effects", "failure_modes")


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.is_file() else []


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def accept_older_evidence(handoffs: Path) -> None:
    """The runs were made by an earlier Daodan: read their records as they are, where the product asks to analyze again."""
    from daodan.core import engine_pass, premap, semantic_index, snapshot
    from daodan.core.snapshot_store import open_snapshot

    recorded = set()
    for case in CASES:
        with open_snapshot(handoffs / case / "prepared-run" / "snapshot" / "manifest.sqlite") as store:
            recorded.add(store.get("parser_fingerprint"))
    parser, = recorded  # both runs come from one Daodan
    snapshot.parser_fingerprint = semantic_index.parser_fingerprint = lambda: parser
    engine_pass.from_source = lambda *_: True
    engine_pass.configured_languages = lambda _manifest, configured: configured
    premap.current = lambda manifest, *_, **__: premap.load_record(manifest)


def opened(handoffs: Path, case: str) -> Path:
    """The manifest of a fresh copy of the prepared run."""
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(handoffs / case, WORK, symlinks=True)
    run = WORK / "analysis" / ".daodan" / "map" / "runs" / "sysmap"
    shutil.rmtree(run)
    shutil.copytree(WORK / "prepared-run", run, symlinks=True)
    return run / "snapshot" / "manifest.sqlite"


def expected(case: str) -> dict:
    return read(REPO / "examples" / case / "system.json")


def by_code(manifest: Path, links: dict) -> dict:
    """Arm A as a map: one node for each module with files, one for each store."""
    from daodan.core import modules

    modules.ensure_graph(manifest)
    graph = read(manifest.with_name("modules.json"))
    return {"nodes": [{"name": one["name"], "type": "modulo", "members": one["files"]}
                      for one in graph["modules"] if one.get("files")]
            + [{"name": key, "type": "archivio", "members": [key if key.startswith("store:") else f"store:{key}"]}
               for key in links["stores"]], "flows": []}


def edge_key(edge: dict) -> tuple:
    return edge["from"], edge["to"], edge["type"], edge.get("site")


def files_of(manifest: Path) -> list[str]:
    from daodan.core.snapshot_store import open_snapshot

    with open_snapshot(manifest) as store:
        return sorted(path for path, _ in store.iter_file_headers_only())


def room(handoffs: Path) -> None:
    from daodan.core import flow_paths, flows
    from score_blind import score_system

    found = {}
    for case in CASES:
        manifest = opened(handoffs, case)
        links = flows.cached_links(manifest, [])
        graph, index = flow_paths._PathGraph(links), flows.trace_index(links)
        score = score_system(by_code(manifest, links), expected(case), files_of(manifest))
        starts = list(dict.fromkeys(one["symbol"] for one in links["entries"] if "::" in one["symbol"]))
        found[case] = {
            "edges": dict(sorted(Counter(edge["type"] for edge in links["edges"]).items())),
            "routes": links["routes"], "stores": len(links["stores"]), "entries": len(links["entries"]),
            "link_gaps": len(links.get("gaps") or ()),
            "entries_reaching_a_write": sum(graph.owner[one["symbol"]] in graph.proven for one in links["entries"]),
            "entries_with_a_flow": sum(bool(flows.trace(links, one, "from", index=index)["edges"]) for one in starts),
            "nodes": {key: score["nodes"][key] for key in ("found", "of", "missing")}, "precision": score["precision"],
            "reference_flows": len(expected(case)["flows"]),
        }
        print(case, json.dumps({k: v for k, v in found[case].items()}, ensure_ascii=False), flush=True)
    (HERE / "room.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


class Kept:
    """The engine the product would use, keeping each call. `usage` is what Mukade reports and Daodan drops."""
    DECODES = True

    def __init__(self, engine):
        from daodan.core import engines

        self.engine, self.calls, self.usage = engine, [], None
        outcome = engines._ask_outcome

        def seen(state, code, payload, *more):
            self.usage = (payload or {}).get("usage")
            return outcome(state, code, payload, *more)

        engines._ask_outcome = seen

    def __getattr__(self, name):
        return getattr(self.engine, name)

    def run(self, task: dict, **more) -> dict:
        self.usage, started = None, time.perf_counter()
        outcome = self.engine.run(task, **more)
        self.calls.append({"function": task.get("schema_name"), "prompt": digest(task["prompt"]),
                           "prompt_chars": len(task["prompt"]), "state": outcome.get("state"),
                           "cause": outcome.get("cause"), "truncated": bool(outcome.get("truncated")),
                           "unreachable": bool(outcome.get("unreachable")),
                           "ms": round((time.perf_counter() - started) * 1000), "usage": self.usage,
                           "text": outcome.get("text") or ""})
        print("  ", *(self.calls[-1][key] for key in ("function", "state", "cause", "truncated", "ms", "usage")), flush=True)
        return outcome


def up(engine) -> None:
    outcome = engine.run({"prompt": "Reply with OK"})
    if outcome.get("state") != "done":
        raise SystemExit(f"the model does not answer: {outcome.get('cause')}")


def ask_only_what_can_be_proved() -> None:
    """Offer the review of event paths only the entries that reach a write, where the product goes in list order."""
    from daodan.core import flow_paths, flows

    offered = flow_paths.next_question

    def reaching(manifest, rules, aside=()):
        graph, aside = flow_paths._PathGraph(flows.cached_links(manifest, rules)), list(aside)
        while (card := (found := offered(manifest, rules, aside)).get("question")) and card.get("card_id"):
            if graph.owner[card["handler"]] in graph.proven:
                return found
            aside.append(card["card_id"])
        return {}

    flow_paths.next_question = reaching


def symbol_cards(manifest: Path) -> list[dict]:
    from daodan.core import card_store, semantic_store
    from daodan.core.snapshot_store import open_snapshot

    with open_snapshot(manifest) as store:
        found = semantic_store.query_meta_code(store, cards_path=card_store.default_cards_path(manifest),
                                               freshness="fresh", include_history=False, limit=300)
    return found["symbols"]


def synthesis(manifest: Path, engine: Kept, names: tuple[str, ...]) -> dict:
    """Step 8 with the model, and what it leaves on disk."""
    from daodan.core import flows, graph_consolidation, system_map

    before = {edge_key(one) for one in flows.cached_links(manifest, [])["edges"]}
    reports = {name: getattr(graph_consolidation, f"consolidate_{name}")(manifest, engine=engine)
               for name in names}
    rules = graph_consolidation._read_flow_rules(manifest)[2]
    links = flows.cached_links(manifest, rules)
    after = {edge_key(one): one for one in links["edges"]}
    cards = manifest.with_name("flow-cards.json")
    return {"reports": reports, "rules": rules, "routes": links["routes"],
            "added": [one for key, one in sorted(after.items(), key=lambda pair: digest(pair[0])) if key not in before],
            "lost": sorted(before - after.keys(), key=digest), "map": system_map.load(manifest, rules),
            "flow_cards": read(cards)["cards"] if cards.is_file() else {}, "symbol_cards": symbol_cards(manifest)}


def ask(handoffs: Path, arm: str) -> None:
    """The repetitions not kept yet. One with a call lost in transport is written as discarded, and done once more."""
    import llm_gateway

    RESULTS.mkdir(exist_ok=True)
    done = [one for one in rows(RESULTS / "runs.jsonl") if one["arm"] == arm]
    tried = Counter((one["case"], one["repeat"]) for one in done)
    kept = {(one["case"], one["repeat"]) for one in done if not one["discarded"]}
    with tempfile.TemporaryDirectory() as folder:
        engine = llm_gateway.remote_engine(PROFILE, seconds=SECONDS, data_dir=Path(folder))
        if arm == "wide":
            ask_only_what_can_be_proved()
            profiles = read(Path(folder) / "endpoints.json")
            profiles["endpoints"][PROFILE]["max_output"] = WIDE_OUTPUT
            (Path(folder) / "endpoints.json").write_text(json.dumps(profiles), encoding="utf-8")
        for repeat in range(1, REPEATS + 1):
            for case in CASES:
                while (case, repeat) not in kept and tried[case, repeat] < 2:
                    up(engine)
                    tried[case, repeat] += 1
                    print(case, repeat, flush=True)
                    recorder = Kept(engine)
                    one = {"arm": arm, "case": case, "repeat": repeat, "attempt": tried[case, repeat],
                           "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                           **synthesis(opened(handoffs, case), recorder, FUNCTIONS[arm])}
                    one["discarded"] = any(call["unreachable"] for call in recorder.calls)
                    if one["discarded"]:
                        up(engine)
                    for name, written in (("calls", [{"arm": arm, "case": case, "repeat": repeat, "attempt": one["attempt"],
                                                      "call": n, **call} for n, call in enumerate(recorder.calls, 1)]),
                                          ("runs", [one])):
                        with (RESULTS / f"{name}.jsonl").open("a", encoding="utf-8") as stream:
                            stream.writelines(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in written)
                    if not one["discarded"]:
                        kept.add((case, repeat))


def judged(runs: list[dict]) -> dict[str, dict]:
    """What a person has to judge in the kept runs, once each, by a digest of what it says. The README has the choice."""
    items = {}

    def add(run: dict, kind: str, **said) -> str:
        ident = digest([run["case"], kind, said])[:16]
        one = items.setdefault(ident, {"case": run["case"], "kind": kind, **said, "repeats": []})
        if run["repeat"] not in one["repeats"]:
            one["repeats"].append(run["repeat"])
        return ident

    for run in runs:
        of_rule = Counter()
        for edge in run["added"]:  # already in the order of the digest of the edge
            rule = digest([edge.get("rule"), edge.get("shape")])
            of_rule[rule] += 1
            if of_rule[rule] <= EDGES_FOR_RULE:
                add(run, "edge", **{key: edge.get(key) for key in ("from", "to", "type", "site")})
        for flow in (run["map"] or {}).get("flows") or ():
            if flow.get("trace"):
                add(run, "path", name=flow["name"], arrows=[[one["from"], one["to"], one["kind"], one["data"]]
                                                              for one in flow["arrows"]])
            for arrow in () if flow.get("trace") else flow["arrows"]:
                if arrow["status"] == "declared":
                    add(run, "arrow", **{key: arrow.get(key) for key in ("from", "to", "kind", "data", "cite")})
        if run["repeat"] == 1:
            for start, card in sorted(run["flow_cards"].items()):
                for line in filter(str.strip, card["text"].splitlines()):
                    add(run, "flow card", start=start, says=line.strip())
            for row in sorted(run["symbol_cards"], key=lambda one: digest(one["symbol_id"]))[:SYMBOL_CARDS]:
                add(run, "symbol card", symbol=row["symbol_id"], part="purpose", says=row["card"]["purpose"])
                for part in CARD_LISTS:
                    for line in row["card"][part]:
                        add(run, "symbol card", symbol=row["symbol_id"], part=part, says=line)
    return items


def main() -> None:
    command, *given = sys.argv[1:] or [""]
    if command in ("room", *FUNCTIONS) and len(given) == 1:
        for name in list(os.environ):  # only the engine given here may ask a model
            if name.startswith("DAODAN_") and name != "DAODAN_MUKADE":
                del os.environ[name]
        handoffs = Path(given[0]).resolve()
        accept_older_evidence(handoffs)
        room(handoffs) if command == "room" else ask(handoffs, command)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
