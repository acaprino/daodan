"""What the synthesis of step 8 adds to the map the code builds, and how much of it is false.

    python benchmarks/map-synthesis/measure.py room <handoffs>
    python benchmarks/map-synthesis/measure.py ask <handoffs>
    python benchmarks/map-synthesis/measure.py wide <handoffs>
    python benchmarks/map-synthesis/measure.py repaired <handoffs>
    python benchmarks/map-synthesis/measure.py repaired-wide <handoffs>
    python benchmarks/map-synthesis/measure.py score
    pytest --noconftest benchmarks/map-synthesis/measure.py

`<handoffs>` holds one unpacked folder for each project (`analysis/`, `prepared-run/`, `prepared.json`), prepared in Kiri
by `benchmarks/blind-discovery/`. Each command copies one over `/work`, the path its records name, and deletes what was
there. `room` counts what the code leaves to add and calls no model. `ask` runs the three functions of step 8 through
Mukade (`DAODAN_MUKADE`), one call at a time, and keeps each call and the records left. `wide` asks the links and the
map again with a larger output limit, `repaired` with the profile's limit and the corrected answer schema,
`repaired-wide` the map alone with both. `score` reads those files and `judgements.json`. The rule is in the README.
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
FUNCTIONS = {"ask": ("links", "system_map", "cards"), "wide": ("links", "system_map"), "repaired": ("links", "system_map"),
             "repaired-wide": ("system_map",)}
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

    def run(self, task: dict, *more) -> dict:
        self.usage, started = None, time.perf_counter()
        outcome = self.engine.run(task, *more)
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
    from daodan.core import flows
    from score_blind import score_system
    import llm_gateway

    RESULTS.mkdir(exist_ok=True)
    done = [one for one in rows(RESULTS / "runs.jsonl") if one["arm"] == arm]
    tried = Counter((one["case"], one["repeat"]) for one in done)
    kept = {(one["case"], one["repeat"]) for one in done if not one["discarded"]}
    with tempfile.TemporaryDirectory() as folder:
        engine = llm_gateway.remote_engine(PROFILE, seconds=SECONDS, data_dir=Path(folder))
        if arm != "ask":
            ask_only_what_can_be_proved()
        if arm.endswith("wide"):
            profiles = read(Path(folder) / "endpoints.json")
            profiles["endpoints"][PROFILE]["max_output"] = WIDE_OUTPUT
            (Path(folder) / "endpoints.json").write_text(json.dumps(profiles), encoding="utf-8")
        for repeat in range(1, REPEATS + 1):
            for case in CASES:
                while (case, repeat) not in kept and tried[case, repeat] < 2:
                    up(engine)
                    tried[case, repeat] += 1
                    print(case, repeat, flush=True)
                    recorder, manifest = Kept(engine), opened(handoffs, case)
                    if arm == "repaired-wide":  # the map starts from the rules that arm left in the same repetition
                        rules, = (run["rules"] for run in rows(RESULTS / "runs.jsonl")
                                  if (run["arm"], run["case"], run["repeat"]) == ("repaired", case, repeat))
                        manifest.with_name("flow-rules.json").write_text(json.dumps(
                            {"schema": flows.RULES_SCHEMA, "rules": rules, "project_rules": True}), encoding="utf-8")
                    one = {"arm": arm, "case": case, "repeat": repeat, "attempt": tried[case, repeat],
                           "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                           **synthesis(manifest, recorder, FUNCTIONS[arm])}
                    if one["map"]:
                        one["score"] = score_system(one["map"], expected(case), files_of(manifest))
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
                add(run, "path", name=flow["name"], arrows=[[one["from"], one["to"], one["asserts"], one["data"]]
                                                              for one in flow["arrows"]])
            for arrow in () if flow.get("trace") else flow["arrows"]:
                if arrow["status"] == "declared":
                    add(run, "arrow", flow=flow["name"], does=arrow.get("kind"),
                        **{key: arrow.get(key) for key in ("from", "to", "data", "cite")})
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


def facts(run: dict, calls: list[dict], found: dict[str, int]) -> dict[str, dict]:
    """What one repetition says of each function. `found` counts the verdicts of its items, as `kind verdict`."""
    last = {call["function"]: call["state"] == "done" for call in calls}  # the last call of each kind decides
    asked = [call for call in calls if call["function"] == "flow_review"]
    score = run.get("score") or {"nodes": {"found": 0}, "precision": {"share": 0}, "flows": {"proved_store_writes": []}}
    flows = (run["map"] or {}).get("flows") or ()
    said = {
        "links": {"read": last.get("flow_rules", False), "added": len(run["added"]), "lost": len(run["lost"]),
                  "of a link rule": sum("shape" not in edge for edge in run["added"]),
                  "confirmed": found["edge confirmed"], "false": found["edge false"]},
        "event paths": {"read": not asked or any(call["state"] == "done" for call in asked),
                        "accepted": sum(bool(flow.get("trace")) for flow in flows), "false": found["path false"]},
        "system map": {"read": last["system_map"], "nodes": score["nodes"]["found"],
                       "precision": score["precision"]["share"], "writes": len(score["flows"]["proved_store_writes"]), "false": found["arrow false"]},
        "cards": {"read": last.get("flow_cards", False) or last.get("meta_cards", False),
                      "false": found["flow card false"] + found["symbol card false"],
                      "judged": sum(n for kind, n in found.items() if "card" in kind),
                      "flow": len(run["flow_cards"]), "symbol": len(run["symbol_cards"])},
    }
    asked_for = {name.replace("_", " ") for name in FUNCTIONS[run["arm"]]}
    return {name: one for name, one in said.items()
            if name in asked_for or name == "event paths"}  # the system map asks for them


def decide(name: str, runs: list[dict], room: dict, nodes: int, asked: int = 0) -> str:
    """The rule of the README for one function on one project, from its three repetitions."""
    def twice(holds) -> bool:
        return sum(map(bool, map(holds, runs))) >= 2

    if twice(lambda one: not one["read"]):
        return "suspended"
    if name == "links":
        wrong = any(one["false"] or one["lost"] for one in runs)
        return "yes" if twice(lambda one: one["confirmed"]) and not wrong else "no"
    if name == "event paths":
        reach = room["entries_reaching_a_write"]
        if not reach:
            return "no room"
        return "yes" if twice(lambda one: one["accepted"] * 2 >= reach) and not any(one["false"] for one in runs) else "no"
    if name == "system map":
        good = twice(lambda one: one["nodes"] * 2 >= nodes and one["nodes"] > room["nodes"]["found"]
                     and one["precision"] * 3 >= 2 and one["writes"])
        return "yes" if good and not any(one["false"] for one in runs) else "no"
    written = twice(lambda one: (one["flow"] + one["symbol"]) * 2 >= asked)
    return "yes" if written and sum(one["false"] for one in runs) * 20 <= sum(one["judged"] for one in runs) else "no"


def score() -> None:
    from daodan.core.graph_consolidation import MAX_FLOW_CARDS, MAX_SYMBOL_CARDS

    before, verdicts = read(HERE / "room.json"), read(HERE / "judgements.json")
    runs = [one for one in rows(RESULTS / "runs.jsonl") if not one["discarded"]]
    calls = defaultdict(list)
    for call in rows(RESULTS / "calls.jsonl"):
        calls[call["arm"], call["case"], call["repeat"], call["attempt"]].append(call)
    for arm in FUNCTIONS:
        for case in CASES:
            mine = [one for one in runs if (one["arm"], one["case"]) == (arm, case)]
            if not mine:
                continue
            items, seen = judged(mine), []
            pending = [ident for ident in items if ident not in verdicts]
            print(f"\n{arm} {case}: {len(items)} items, {len(pending)} not judged {pending[:5]}")
            print("  verdicts", dict(Counter(f"{item['kind']} {verdicts[ident]['verdict']}"
                                              for ident, item in items.items() if ident in verdicts)))
            for run in mine:
                asked = calls[arm, case, run["repeat"], run["attempt"]]
                found = Counter(f"{item['kind']} {verdicts[ident]['verdict']}" for ident, item in items.items()
                                if run["repeat"] in item["repeats"] and ident in verdicts)
                seen.append(facts(run, asked, found))
                print(f"  {run['repeat']}", json.dumps(seen[-1]))
                print("    calls", dict(Counter(call["function"] for call in asked)), "cut",
                      dict(Counter(call["function"] for call in asked if call["state"] != "done")),
                      "tokens", [sum((call["usage"] or {}).get(key, 0) for call in asked)
                                 for key in ("input_tokens", "output_tokens", "reasoning_tokens")],
                      "seconds", round(sum(call["ms"] for call in asked) / 1000))
            asked_cards = min(MAX_FLOW_CARDS, before[case]["entries_with_a_flow"]) + MAX_SYMBOL_CARDS
            for name in seen[0]:
                print(f"  {name}:", decide(name, [one[name] for one in seen], before[case],
                                           before[case]["nodes"]["of"], asked_cards))
            edges = [{edge_key(edge) for edge in run["added"]} for run in mine]
            kinds = [{(rule["reader"], rule["shape"]): rule["entry"] for rule in run["rules"] if "shape" in rule}
                     for run in mine]
            print("  edges in every repetition", len(set.intersection(*edges)), "of", len(set.union(*edges)),
                  "| shapes answered alike", sum(len({one.get(key) for one in kinds}) == 1 for key in set().union(*kinds)),
                  "of", len(set().union(*kinds)))


def test_the_rule_on_the_shop():
    room = {"entries_reaching_a_write": 2, "nodes": {"found": 3}}
    good = {"links": {"confirmed": 1, "false": 0, "lost": 0}, "event paths": {"accepted": 1, "false": 0},
            "system map": {"nodes": 5, "precision": 0.67, "writes": 1, "false": 0},
            "cards": {"flow": 4, "symbol": 6, "judged": 20, "false": 1}}
    bad = {"links": {"lost": 1}, "event paths": {"false": 1}, "system map": {"false": 1}, "cards": {"false": 5}}
    for name, one in good.items():
        one["read"] = True
        poor = {**one, **dict.fromkeys(one, 0), "read": True}
        assert decide(name, [one, one, poor], room, 10, 20) == "yes"  # two repetitions of three are enough
        assert decide(name, [one, poor, poor], room, 10, 20) == "no"
        assert decide(name, [one, one, {**one, **bad[name]}], room, 10, 20) == "no"
        assert decide(name, [one, {**one, "read": False}, {**one, "read": False}], room, 10, 20) == "suspended"
    assert decide("event paths", [good["event paths"]] * 3, {**room, "entries_reaching_a_write": 0}, 10) == "no room"


def test_an_item_is_judged_once_for_all_repetitions():
    edges = [{"from": "shop::pay", "to": f"shop::{n}", "type": "attiva", "site": "shop.js:1", "rule": True, "shape": "on"}
             for n in range(12)]
    run = {"case": "shop", "added": edges, "map": None, "repeat": 2}
    items = judged([run, {**run, "repeat": 3}])
    assert len(items) == EDGES_FOR_RULE and all(item["repeats"] == [2, 3] for item in items.values())


def main() -> None:
    command, *given = sys.argv[1:] or [""]
    if command in ("room", *FUNCTIONS) and len(given) == 1:
        for name in list(os.environ):  # only the engine given here may ask a model
            if name.startswith("DAODAN_") and name != "DAODAN_MUKADE":
                del os.environ[name]
        handoffs = Path(given[0]).resolve()
        accept_older_evidence(handoffs)
        room(handoffs) if command == "room" else ask(handoffs, command)
    elif command == "score":
        score()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
