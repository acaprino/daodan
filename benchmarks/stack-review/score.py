"""Score the stack review offline: arm A from the frozen records, arms B and C from their logged runs, all against the
labels read from the pinned sources. The decision rule is the spec's (docs/specs/proposed/stack-review.md).

    python benchmarks/stack-review/score.py benchmarks/stack-review/results/*.log

A label is one module (its root), one technology or component (`ids`), whether the module uses it and in which scope.
A label whose module root is no physical module of the frozen record is unscored, and so is a proposal no label names;
both are counted.
"""
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]

from corpus import ARMS, CASES, GUIDANCE_TOKENS, PROFILE, REPEATS  # noqa: E402
from daodan.core import ecosystems  # noqa: E402


def _source(text: str) -> bool:
    """An `ecosystem:name` identity, with an ecosystem of Daodan's registry; anything else is a registry id."""
    eco, sep, name = text.partition(":")
    return bool(sep and name) and ecosystems.canonical(eco) in ecosystems.REGISTRY


def _ident(text: str) -> str:
    """One spelling per identity: an `ecosystem:name` by Daodan's ecosystem registry (`cargo` is `crates`, a PyPI name
    is normalised), a registry id as written."""
    if not _source(text):
        return text.casefold()
    eco, _, name = text.partition(":")
    eco = ecosystems.canonical(eco)
    return f"{eco}:{ecosystems.key(eco, name)}".casefold()


def _aliases(case: dict) -> dict[str, str]:
    """The registry id the frozen records give each declared `ecosystem:name` anywhere in the case, where they give only
    one: the review asks such a package under that id in every module (`stack_review.build`, `known`)."""
    found: dict[str, set[str]] = {}
    for module in case["modules"].values():
        for ident, ecosystem, name in module.get("libraries") or ():
            if ident:
                found.setdefault(_ident(f"{ecosystem}:{name}"), set()).add(_ident(ident))
    return {name: next(iter(ids)) for name, ids in found.items() if len(ids) == 1}


def _what(module: dict, aliases: dict, text: str) -> set[str]:
    """An identity and what Daodan's records say it is: the registry id a package has in the module's declaration, or
    anywhere in the case (`_aliases`)."""
    wanted = _ident(text)
    found = {wanted, *([aliases[wanted]] if wanted in aliases else [])}
    for ident, ecosystem, name in module.get("libraries") or ():
        if ident and _ident(f"{ecosystem}:{name}") == wanted:
            found.add(_ident(ident))
    return found


def _level(label: dict, module: dict, candidate: str, aliases: dict) -> int | None:
    """How directly a candidate names a label, the smaller the closer: 0 by its own identity, 1 by what the candidate
    is, 2 by what a package of a present label is; None if not at all. An absent package is only itself: no package of
    a technology does not say that no other brings it."""
    ids = {_ident(i) for i in label["ids"]}
    if _ident(candidate) in ids:
        return 0
    what = _what(module, aliases, candidate)
    if what & ids:
        return 1
    if label["present"] and any(what & _what(module, aliases, i) for i in label["ids"]):
        return 2
    return None


def _row(rows, labels: list[dict], module: dict, candidate: str, aliases: dict) -> dict | None:
    """The labelled row a candidate answers: the one it names most closely, the first label among equals; one per
    candidate, as the review keeps one answer per question."""
    ranked = [(level, row["label"], row) for row in rows
              if (level := _level(labels[row["label"]], module, candidate, aliases)) is not None]
    return min(ranked, key=lambda item: item[:2])[2] if ranked else None


def _assigned(label: dict, module: dict, aliases: dict) -> bool:
    """Whether A assigns the label's candidate to the module: it is among the module's technologies, as the review
    reads an assignment (`stack_review._questions`). A declared package with no registry entry is no assignment: the
    review asks it as an omission, and a `suggest` flags the catalogue gap."""
    return any(_level(label, module, tech, aliases) is not None for tech in module["technologies"])


def _component(label: dict, aliases: dict) -> bool:
    """A label with only `ecosystem:name` ids that the catalogue maps to no id: a package it has no entry for."""
    return all(_source(i) and _ident(i) not in aliases for i in label["ids"])


def _modules_of(root: str, modules: dict) -> list[str]:
    return sorted(ident for ident, module in modules.items() if root in module["paths"])


def baseline(case: dict, labels: list[dict]) -> dict:
    """Arm A: each scored label an error of the records (an omission, a wrong assignment) or a control."""
    rows, unscored, aliases = [], 0, _aliases(case)
    for index, label in enumerate(labels):
        idents = _modules_of(label["module"], case["modules"])
        if not idents:
            unscored += 1
            continue
        for ident in idents:
            module = case["modules"][ident]
            assigned = _assigned(label, module, aliases)
            error = ("omission" if label["present"] and not assigned else
                     "wrong" if assigned and not label["present"] else None)
            rows.append({"label": index, "module": ident, "assigned": assigned, "error": error})
    # A gets credit for an error its own gaps name: a structured gap with the candidate's id (none is free text).
    named = {_ident(str(g.get(field))) for g in case.get("gaps") or () for field in ("id", "technology") if g.get(field)}
    credit = sum(1 for row in rows if row["error"] and {_ident(i) for i in labels[row["label"]]["ids"]} & named)
    return {"rows": rows, "unscored_labels": unscored, "credit": credit}


def answered(case: dict, labels: list[dict], rows: list[dict], questions=None) -> list[tuple[str, dict]]:
    """Each question of the review with the labelled row it answers (`_row`): (issue, row). `questions`, (module,
    candidate, issue), default the ones sent (`given`)."""
    if questions is None:
        questions = [(call["module"], q["candidate"], q["issue"]) for call in case["given"]["calls"]
                     for q in call["questions"]]
    by_module, aliases = {}, _aliases(case)
    for row in rows:
        by_module.setdefault(row["module"], []).append(row)
    found = ((issue, _row(by_module.get(module, ()), labels, case["modules"][module], candidate, aliases))
             for module, candidate, issue in set(questions) if module in case["modules"])
    return [(issue, row) for issue, row in found if row]


def corrects(issue: str, row: dict) -> bool:
    """Whether a question's decisions can correct the error it answers: an omission only a `suggest` corrects, a wrong
    assignment only a `challenge` of an assigned candidate."""
    return bool(row["error"]) and (issue == "omission") == (row["error"] == "omission")


def asked(case: dict, labels: list[dict], rows: list[dict], questions=None) -> int:
    """The labelled errors a question of the review answers with a decision it allows: what any arm can at most
    correct. `questions` as `answered` takes them."""
    return len({(row["module"], row["label"]) for issue, row in answered(case, labels, rows, questions)
                if corrects(issue, row)})


def run_score(case: dict, labels: list[dict], base: dict, run: dict) -> dict:
    """One run of an arm: the errors it corrects, its false additions and challenges, its scopes."""
    by_module, aliases = {}, _aliases(case)
    for row in base["rows"]:
        by_module.setdefault(row["module"], []).append(row)
    # Corrections are rows (a label in one module), as A's errors and credit are; true moves count per proposal for
    # precision, the rows they reach for recall.
    recovered, challenged, counts, unlabelled = set(), set(), dict.fromkeys(
        ("suggest", "suggest_true", "challenge", "challenge_true", "false_addition", "false_challenge",
         "support_of_error", "scoped", "scope_right"), 0), 0
    for proposal in (run.get("output") or {}).get("proposals") or ():
        module = case["modules"].get(proposal["module"])
        row = module and _row(by_module.get(proposal["module"], ()), labels, module, proposal["candidate"], aliases)
        if not row:
            unlabelled += 1
            continue
        label = labels[row["label"]]
        decision = proposal["decision"]
        if decision == "suggest":
            counts["suggest"] += 1
            if row["error"] == "omission":
                counts["suggest_true"] += 1
                recovered.add((row["module"], row["label"]))
            elif not label["present"]:
                counts["false_addition"] += 1
        elif decision == "challenge":
            counts["challenge"] += 1
            if row["error"] == "wrong":
                counts["challenge_true"] += 1
                challenged.add((row["module"], row["label"]))
            elif label["present"]:
                counts["false_challenge"] += 1
        elif decision == "support" and row["error"] == "wrong":
            counts["support_of_error"] += 1
        if proposal["scope"] != "unknown" and label.get("scope"):
            counts["scoped"] += 1
            counts["scope_right"] += proposal["scope"] == label["scope"]
    calls, corrected = run.get("calls") or [], recovered | challenged
    return {**counts, "corrected": len(corrected), "suggest_rows": len(recovered), "challenge_rows": len(challenged),
            "unlabelled_proposals": unlabelled,
            "components_corrected": sum(_component(labels[index], aliases) for _, index in corrected),
            "tokens_in": sum(c.get("input_tokens", 0) for c in calls),
            "tokens_out": sum(c.get("output_tokens", 0) for c in calls),
            "cost_usd": round(sum(c.get("cost_usd", 0) for c in calls), 6), "ms": run.get("ms"),
            "failed": run.get("state") != "ran", "failed_calls": sum("failure" in c for c in calls)}


def _ratio(part: int, whole: int):
    return round(part / whole, 3) if whole else None


def unread(runs: list[dict], name: str) -> dict:
    """What the input counts say about the system message, which only they show: B and C send the same calls and C's
    system message is longer by the guidance, `GUIDANCE_TOKENS` in `PROFILE`'s model. `guidance_unread` counts the C
    calls not above the B call of their repetition; `input_unproven` the counted calls whose differences from the same
    call's counts in the other arm are not all the guidance. A route may add text of its own to a count, the same shift
    wherever it adds it: the shifts are the differences between counts of one call, so a difference is the guidance
    with or without a shift, never a shift alone or nothing, and one that could be either proves nothing.
    `input_varies`, reported only, the calls of an arm whose count changes between repetitions of the same text,
    another provider's (benchmarks README, steps 3 and 4)."""
    count = lambda call: call.get("input_tokens") if type(call.get("input_tokens")) is int else None
    counted = [(run, call.get("call", index), count(call)) for run in runs if run["case"] == name
               for index, call in enumerate(run.get("calls") or []) if count(call) is not None]
    by_repeat = {(run["arm"], run["repeat"], call): n for run, call, n in counted}
    by_call: dict[tuple[str, int], set[int]] = {}
    for run, call, n in counted:
        by_call.setdefault((run["arm"], call), set()).add(n)
    shifts = {abs(a - b) for values in by_call.values() for a in values for b in values if a != b}
    unread_gap = {0, *shifts, *(-s for s in shifts)}
    read_gap = {GUIDANCE_TOKENS + d for d in unread_gap} - unread_gap

    def proven(arm: str, call: int, n: int) -> bool:
        others = by_call.get(("C" if arm == "B" else "B", call), set())
        return bool(others) and all((n - m if arm == "C" else m - n) in read_gap for m in others)

    return {"guidance_unread": sum(1 for (arm, repeat, call), n in by_repeat.items()
                                   if arm == "C" and by_repeat.get(("B", repeat, call), -1) >= n),
            "input_unproven": sum(1 for run, call, n in counted
                                  if run.get("profile") != PROFILE or not proven(run["arm"], call, n)),
            "input_varies": sum(len(values) - 1 for values in by_call.values())}


def summary(cases: dict, labels: dict, runs: list[dict]) -> dict:
    out = {}
    for name in cases:
        case, wanted = cases[name], labels.get(name, {}).get("labels", [])
        base, aliases = baseline(case, wanted), _aliases(case)
        errors = [row for row in base["rows"] if row["error"]]
        arms = {}
        for arm in ARMS:
            scored = [run_score(case, wanted, base, run) for run in runs if run["case"] == name and run["arm"] == arm]
            totals = {key: sum(s[key] for s in scored) for key in
                      ("suggest", "suggest_true", "suggest_rows", "challenge", "challenge_true", "challenge_rows",
                       "false_addition", "false_challenge", "scoped", "scope_right")}
            omissions = sum(row["error"] == "omission" for row in errors) * len(scored)
            wrong = sum(row["error"] == "wrong" for row in errors) * len(scored)
            arms[arm] = {"runs": len(scored), "corrected": [s["corrected"] for s in scored],
                         "components_corrected": [s["components_corrected"] for s in scored],
                         "median": median(s["corrected"] for s in scored) if scored else None,
                         "false_additions": totals["false_addition"], "false_challenges": totals["false_challenge"],
                         "false_on_controls": totals["false_addition"] + totals["false_challenge"],
                         "suggest_precision": _ratio(totals["suggest_true"], totals["suggest"]),
                         "suggest_recall": _ratio(totals["suggest_rows"], omissions),
                         "challenge_precision": _ratio(totals["challenge_true"], totals["challenge"]),
                         "challenge_recall": _ratio(totals["challenge_rows"], wrong),
                         "scope_accuracy": _ratio(totals["scope_right"], totals["scoped"]),
                         "unlabelled_proposals": sum(s["unlabelled_proposals"] for s in scored),
                         "failed_runs": sum(s["failed"] for s in scored),
                         "failed_calls": sum(s["failed_calls"] for s in scored),
                         "tokens_in": sum(s["tokens_in"] for s in scored), "tokens_out": sum(s["tokens_out"] for s in scored),
                         "cost_usd": round(sum(s["cost_usd"] for s in scored), 6),
                         "ms": [s["ms"] for s in scored]}
        out[name] = {"labels": len(wanted), "unscored_labels": base["unscored_labels"], "errors": len(errors),
                     "component_errors": sum(_component(wanted[row["label"]], aliases) for row in errors),
                     "omissions": sum(row["error"] == "omission" for row in errors),
                     "wrong": sum(row["error"] == "wrong" for row in errors), "asked_errors": asked(case, wanted, base["rows"]),
                     # with no budget (`open`, discover): the rest are blind spots, errors no question reaches
                     "askable_errors": asked(case, wanted, base["rows"], [(q["module"], q["candidate"], q["issue"])
                                                                           for q in case["open"]]) if "open" in case else None,
                     "A": base["credit"], **unread(runs, name), **arms}
    return out


def advances(per_case: dict, arm: str, than: str) -> str:
    """The spec's rule: `arm`'s median beats `than` in at least two repositories, never falls below it elsewhere, and no
    repetition makes a false addition or challenge on a control. Fewer than two repositories with a labelled error
    cannot meet it: insufficient evidence."""
    if sum(1 for case in per_case.values() if case["errors"]) < 2:
        return "insufficient evidence"
    if any(case[arm]["runs"] != REPEATS or than != "A" and case[than]["runs"] != REPEATS
           for case in per_case.values()):
        return "not measured"  # every repetition of every repository, no fewer and no more
    if any(case.get("guidance_unread") or case.get("input_unproven") for case in per_case.values()):
        return "not measured: a call's input count does not show its system message read"
    level = {name: case[than] if than == "A" else case[than]["median"] for name, case in per_case.items()}
    medians = {name: case[arm]["median"] for name, case in per_case.items()}
    if any(case[arm]["false_on_controls"] for case in per_case.values()):
        return "rejected: a false addition or challenge on a control"
    if any(medians[name] < level[name] for name in per_case):
        return f"rejected: below {than} in a repository"
    beats = sum(1 for name in per_case if medians[name] > level[name])
    return "advances" if beats >= 2 else f"rejected: beats {than} in {beats} repositories"


def read_runs(paths) -> list[dict]:
    """The logged runs; one repetition logged twice (two logs of one case) is refused: say which log counts."""
    runs, seen = [], {}
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.startswith("STACK-REVIEW-RUN "):
                run = json.loads(line.partition(" ")[2])
                key = (run["case"], run["arm"], run["repeat"])
                if key in seen:
                    raise ValueError(f"{key} is in {seen[key]} and {path}: pass one log per case")
                seen[key] = path
                runs.append(run)
    return runs


def main(argv: list[str]) -> int:
    from corpus import frozen, labels
    cases = {name: frozen(name) for name in CASES}
    per_case = summary(cases, {c["case"]: c for c in labels()["cases"]}, read_runs(argv))
    print(json.dumps({"cases": per_case, "B": advances(per_case, "B", "A"), "C": advances(per_case, "C", "A"),
                      "C over B": advances(per_case, "C", "B")}, indent=1, sort_keys=True))
    return 0


def _case(technologies, libraries=(), calls=()):
    return {"modules": {"api": {"paths": ["api"], "technologies": list(technologies), "libraries": list(libraries)}},
            "gaps": [], "given": {"calls": list(calls)}}


def _label(ids, present, scope=None, module="api"):
    return {"module": module, "ids": list(ids), "present": present, "scope": scope, "sites": ["api/x:1"]}


def _run(case, arm, *proposals, repeat=1):
    return {"case": case, "arm": arm, "repeat": repeat, "state": "ran", "profile": PROFILE,  # C's is longer by the guidance
            "calls": [{"input_tokens": 10 + GUIDANCE_TOKENS if arm == "C" else 10, "output_tokens": 2}],
            "output": {"proposals": [{"module": "api", "candidate": c, "decision": d, "scope": s} for c, d, s in proposals]}}


def test_errors_corrections_and_false_moves_are_counted_once_each():
    case = _case(["fastapi", "celery"], [["redis", "pypi", "redis"]],
                 [{"module": "api", "questions": [{"candidate": "redis", "issue": "omission"},
                                                  {"candidate": "celery", "issue": "scope"}]}])
    labels = [_label(["redis", "pypi:redis"], True, "test"), _label(["celery"], False), _label(["fastapi"], True, "application"),
              _label(["docker:postgres"], True, "test"), _label(["x"], True, module="elsewhere")]
    base = baseline(case, labels)
    assert [r["error"] for r in base["rows"]] == ["omission", "wrong", None, "omission"]
    assert base["unscored_labels"] == 1 and asked(case, labels, base["rows"]) == 2
    good = run_score(case, labels, base, _run("p", "B", ("redis", "suggest", "test"), ("celery", "challenge", "test"),
                                              ("fastapi", "support", "application"), ("nope", "suggest", "build")))
    assert (good["corrected"], good["suggest_true"], good["challenge_true"], good["unlabelled_proposals"]) == (2, 1, 1, 1)
    assert (good["scoped"], good["scope_right"], good["false_addition"], good["false_challenge"]) == (2, 2, 0, 0)
    bad = run_score(case, labels, base, _run("p", "B", ("fastapi", "challenge", "test"), ("celery", "support", "test")))
    assert (bad["corrected"], bad["false_challenge"], bad["support_of_error"], bad["scope_right"]) == (0, 1, 1, 0)
    cut = run_score(case, labels, base, {**_run("p", "B"), "calls": [{"failure": "http_401"}, {"input_tokens": 1}]})
    assert (good["failed_calls"], cut["failed_calls"], cut["failed"]) == (0, 1, False)


def test_the_decision_rule():
    cases = {name: _case(["celery"]) for name in ("p", "q", "r")}
    labels = {name: {"labels": [_label(["celery"], False)]} for name in cases}
    right = [_run(name, arm, ("celery", "challenge", "test"), repeat=k)
             for name in ("p", "q") for arm in ARMS for k in (1, 2, 3)]
    idle = [_run("r", arm, repeat=k) for arm in ARMS for k in (1, 2, 3)]
    per_case = summary(cases, labels, right + idle)
    assert per_case["p"]["B"]["median"] == 1 and per_case["r"]["B"]["median"] == 0 and per_case["p"]["A"] == 0
    assert per_case["p"]["B"]["challenge_precision"] == 1 and per_case["p"]["B"]["challenge_recall"] == 1
    assert advances(per_case, "B", "A") == "advances"
    assert advances(per_case, "C", "B") == "rejected: beats B in 0 repositories"
    labels["r"]["labels"].append(_label(["fastapi"], True))
    cases["r"]["modules"]["api"]["technologies"].append("fastapi")
    wrong = [*right, *idle[:-1], _run("r", "C", ("fastapi", "challenge", "test"), repeat=3)]
    assert advances(summary(cases, labels, wrong), "C", "A") == "rejected: a false addition or challenge on a control"
    assert advances(summary({"p": cases["p"]}, labels, right), "B", "A") == "insufficient evidence"
    partial = [run for run in right + idle if run["repeat"] == 1]
    assert advances(summary(cases, labels, partial), "B", "A") == "not measured"
    assert advances(summary(cases, labels, [*right, *idle, right[0]]), "B", "A") == "not measured"


def test_replay_the_six_saved_projects_before_refreshing_inputs():
    from corpus import frozen, labels
    cases = {name: frozen(name) for name in CASES}
    per_case = summary(cases, {c["case"]: c for c in labels()["cases"]},
                       read_runs((HERE / "results").glob("2026-12-18-*.log")))
    for name, result in per_case.items():
        for arm in ARMS:
            assert result[arm]["corrected"] == [0, 0, 0] and result[arm]["median"] == 0
            assert result[arm]["false_challenges"] == int(name == "normcap" and arm == "B")
            assert result[arm]["false_additions"] == 0
    assert advances(per_case, "B", "A") == "rejected: a false addition or challenge on a control"
    assert advances(per_case, "C", "A") == "rejected: beats A in 0 repositories"


def test_input_counts_that_leave_the_system_message_out_are_flagged():
    def run(arm, repeat, *counts):
        return {**_run("p", arm, repeat=repeat), "calls": [{"input_tokens": n} for n in counts]}

    read = [run("B", 1, 2770, 460), run("C", 1, 2933, 623), run("B", 2, 2770, 460), run("C", 2, 2933, 623)]
    assert unread(read, "p") == {"guidance_unread": 0, "input_unproven": 0, "input_varies": 0}
    seen = [run("B", 1, 2712, 402), run("C", 1, 2712, 402), run("B", 2, 2770, 402), run("C", 2, 2933)]
    seen[-1]["calls"].append({"failure": "failed"})  # the logs of 2026-12-18 on an unpinned route
    assert unread(seen, "p") == {"guidance_unread": 2, "input_unproven": 7, "input_varies": 2}
    # actual-r1 and r2 on qwen4-35b: B's second call counts 161 more in r1, the guidance less that shift from C's 635
    logged = [run("B", 1, 2782, 633), run("C", 1, 635), run("B", 2, 2782, 472), run("C", 2, 2945, 635)]
    logged[1]["calls"].insert(0, {"failure": "answer"})
    assert unread(logged, "p") == {"guidance_unread": 0, "input_unproven": 0, "input_varies": 1}
    # alacritty's first call: B shifted in every repetition, C in one; and C's guidance lost on the shifted route
    shifted = [run("B", k, 801) for k in (1, 2, 3)] + [run("C", 1, 803), run("C", 2, 964), run("C", 3, 803)]
    assert unread(shifted, "p") == {"guidance_unread": 0, "input_unproven": 0, "input_varies": 1}
    lost = [*shifted[:5], run("C", 3, 640 + 161)]
    assert unread(lost, "p")["input_unproven"] == 6 and unread(lost, "p")["guidance_unread"] == 1
    # another provider in both arms of a repetition (a template 4 tokens shorter) is read; a B call left without its
    # system message in every repetition, C's read, is not, though no count varies and C stays above B
    paired = [run("B", 1, 2782, 472), run("C", 1, 2945, 635), run("B", 2, 2778, 468), run("C", 2, 2941, 631)]
    assert unread(paired, "p") == {"guidance_unread": 0, "input_unproven": 0, "input_varies": 4}
    dropped = [run("B", k, 2782, 233) for k in (1, 2, 3)] + [run("C", k, 2945, 635) for k in (1, 2, 3)]
    assert unread(dropped, "p") == {"guidance_unread": 0, "input_unproven": 6, "input_varies": 0}
    retried = [run("B", 1, 2782, 472), run("C", 1, 2945, 635)]  # a retried attempt keeps its call's index
    retried[0]["calls"] = [{"call": 0, "failure": "http_429"}, {"call": 0, "input_tokens": 2782},
                           {"call": 1, "input_tokens": 472}]
    assert unread(retried, "p") == {"guidance_unread": 0, "input_unproven": 0, "input_varies": 0}
    other = [{**one, "profile": "openrouter-qwen-27b"} for one in read]  # the guidance is counted for one model only
    assert unread(other, "p")["input_unproven"] == 8
    cases = {name: _case(["celery"]) for name in ("p", "q")}
    labels = {name: {"labels": [_label(["celery"], False)]} for name in cases}
    right = [_run(name, arm, ("celery", "challenge", "test"), repeat=k) for name in cases for arm in ARMS for k in (1, 2, 3)]
    assert advances(summary(cases, labels, right), "B", "A") == "advances"
    for one in right:  # the third repetition on another provider in both arms: its counts vary and are read
        one["calls"][0]["input_tokens"] -= 4 * (one["repeat"] == 3)
    assert advances(summary(cases, labels, right), "B", "A") == "advances"
    for one in right:  # B's call without its system message, C's read: C stays above B and no count varies
        one["calls"] = [{"input_tokens": 1 if one["arm"] == "B" else 10 + GUIDANCE_TOKENS}]
    assert advances(summary(cases, labels, right), "C", "B").startswith("not measured: a call's input count")
    for one in right:
        one["calls"] = [{"input_tokens": 10}]
    assert advances(summary(cases, labels, right), "B", "A").startswith("not measured: a call's input count")


def test_a_repetition_logged_twice_is_refused(tmp_path):
    line = "STACK-REVIEW-RUN " + json.dumps(_run("p", "B"))
    (tmp_path / "a.log").write_text(line + "\n", encoding="utf-8")
    (tmp_path / "b.log").write_text(line + "\n", encoding="utf-8")
    assert len(read_runs([tmp_path / "a.log"])) == 1
    try:
        read_runs([tmp_path / "a.log", tmp_path / "b.log"])
    except ValueError as error:
        assert "pass one log per case" in str(error)
    else:
        raise AssertionError("a repetition logged twice was counted")


def test_identities_are_spelled_as_daodan_spells_them():
    # Only a technology is an assignment, as the review reads one: a declared package is not, with or without an id.
    case = _case(["serde"], [["serde", "crates", "serde"], ["", "pypi", "Django_Redis"], ["", "npm", "@svgr/cli"],
                             ["vitest", "npm", "vitest"]])
    labels = [_label(["serde", "cargo:serde"], True, "application"), _label(["pypi:django-redis"], False),
              _label(["npm:@svgr/cli"], True, "build"), _label(["crates.io:tokio"], True, "application"),
              _label(["vitest", "npm:vitest"], True, "test")]
    base = baseline(case, labels)
    assert [r["error"] for r in base["rows"]] == [None, None, "omission", "omission", "omission"]
    run = run_score(case, labels, base, _run("p", "B", ("pypi:Django-Redis", "suggest", "test"),
                                             ("crates:tokio", "suggest", "application"), ("npm:@svgr/cli", "suggest", "build")))
    assert (run["corrected"], run["components_corrected"], run["false_addition"]) == (2, 2, 1)
    assert (run["unlabelled_proposals"], run["scoped"], run["scope_right"]) == (0, 2, 2)


def test_a_package_the_catalogue_maps_is_its_id_across_the_case():
    """The worker declares mysqlclient with the id mysql; the API's copy has none, so the review asks `mysql` there."""
    case = _case(["django", "postgresql"], [["", "pypi", "mysqlclient"], ["", "pypi", "markdown"]],
                 [{"module": "api", "questions": [{"candidate": "mysql", "issue": "omission"}]}])
    case["modules"]["worker"] = {"paths": ["worker"], "technologies": ["mysql"],
                                 "libraries": [["mysql", "pypi", "mysqlclient"], ["postgresql", "pypi", "psycopg"]]}
    labels = [_label(["pypi:mysqlclient"], True, "application"), _label(["pypi:markdown"], True, "application"),
              _label(["pypi:psycopg"], False), _label(["pypi:mysqlclient"], True, "application", module="worker")]
    base = baseline(case, labels)
    assert [r["error"] for r in base["rows"]] == ["omission", "omission", None, None]
    assert asked(case, labels, base["rows"]) == 1
    run = run_score(case, labels, base, _run("p", "B", ("mysql", "suggest", "application")))
    assert (run["corrected"], run["components_corrected"], run["unlabelled_proposals"]) == (1, 0, 0)
    per_case = summary({"p": case}, {"p": {"labels": labels}}, [])
    assert (per_case["p"]["errors"], per_case["p"]["component_errors"]) == (2, 1)


def test_a_candidate_answers_the_label_it_names_most_closely_whatever_their_order():
    """pytest-qt is pyqt for the catalogue, and pyqt is labelled absent: a challenge of pyqt answers the pyqt label,
    in either order of the labels; a question counts once; an absent package is only itself."""
    for order in (1, -1):
        case = _case(["pyqt"], [["", "pypi", "pytest-qt"]],
                     [{"module": "api", "questions": [{"candidate": "pyqt", "issue": "scope"}]}])
        case["modules"]["worker"] = {"paths": ["worker"], "technologies": [], "libraries": [["pyqt", "pypi", "pytest-qt"]]}
        labels = [_label(["pypi:pytest-qt"], True, "test"), _label(["pyqt", "pypi:pyqt6"], False)][::order]
        base = baseline(case, labels)
        assert sorted(r["error"] or "" for r in base["rows"]) == ["", "wrong"]
        run = run_score(case, labels, base, _run("p", "B", ("pyqt", "challenge", "test")))
        assert (run["challenge_true"], run["false_challenge"], asked(case, labels, base["rows"])) == (1, 0, 1)
    for own in (["postgresql", "pypi", "psycopg2"], ["", "pypi", "psycopg2"]):  # its id in this module or another's
        case = _case(["postgresql"], [["postgresql", "pypi", "psycopg"], own])
        case["modules"]["worker"] = {"paths": ["worker"], "technologies": [],
                                     "libraries": [["postgresql", "pypi", "psycopg2"]]}
        labels = [_label(["pypi:psycopg2"], False), _label(["postgresql", "pypi:psycopg"], True, "application")]
        base = baseline(case, labels)
        assert [r["error"] for r in base["rows"]] == [None, None]
        run = run_score(case, labels, base, _run("p", "B", ("postgresql", "challenge", "application")))
        assert (run["false_challenge"], run["challenge_true"]) == (1, 0)
    case = _case([], [["", "pypi", "mysqlclient"]], [{"module": "api", "questions": [{"candidate": "mysql", "issue": "omission"}]}])
    case["modules"]["worker"] = {"paths": ["worker"], "technologies": [], "libraries": [["mysql", "pypi", "mysqlclient"]]}
    case["open"] = [{"module": "api", "candidate": "mysql", "issue": "omission"},
                    {"module": "api", "candidate": "pypi:markdown", "issue": "omission"}]
    labels = [_label(["pypi:mysqlclient"], True, "application"), _label(["mysql"], True, "application"),
              _label(["pypi:markdown"], True, "build"), _label(["twilio"], True, "application")]
    per_case = summary({"p": case}, {"p": {"labels": labels}}, [])["p"]
    assert (per_case["errors"], per_case["asked_errors"], per_case["askable_errors"]) == (4, 1, 2)


def test_corrections_are_rows_and_a_question_counts_only_what_its_decisions_can_correct():
    """Two modules at one root: a label is an error in each, corrected in each. An omission question can only be
    suggested, so a wrong assignment it reaches is no error asked. Two proposals on one row recall it once."""
    case = _case(["firebase"], [["", "maven", "com.google.gms:google-services"]],
                 [{"module": "api", "questions": [{"candidate": "maven:com.google.gms:google-services",
                                                   "issue": "omission"}]}])
    case["modules"]["web"] = {"paths": ["api"], "technologies": [], "libraries": [["", "pypi", "markdown"]]}
    case["modules"]["api"]["libraries"].append(["", "pypi", "markdown"])
    labels = [_label(["firebase", "maven:com.google.gms:google-services"], False), _label(["pypi:markdown"], True)]
    base = baseline(case, labels)
    assert [(r["module"], labels[r["label"]]["ids"][0], r["error"]) for r in base["rows"]] == [
        ("api", "firebase", "wrong"), ("web", "firebase", None), ("api", "pypi:markdown", "omission"),
        ("web", "pypi:markdown", "omission")]
    assert asked(case, labels, base["rows"]) == 0
    run = _run("p", "B", ("pypi:markdown", "suggest", "build"), ("pypi:Markdown", "suggest", "build"))
    run["output"]["proposals"].append({"module": "web", "candidate": "pypi:markdown", "decision": "suggest",
                                       "scope": "build"})
    scored = run_score(case, labels, base, run)
    assert (scored["corrected"], scored["suggest_true"], scored["suggest_rows"]) == (2, 3, 2)
    per_case = summary({"p": case}, {"p": {"labels": labels}}, [{**run, "repeat": k} for k in (1, 2, 3)])["p"]
    assert per_case["B"]["median"] == 2 and per_case["B"]["suggest_recall"] == 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
