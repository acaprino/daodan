"""The correction rounds of the corpus run (F2.2 of `docs/plans/avvio-guidato-dal-modello.md`): after Kiri ran the
model's plan, each module left failed is told to the model with Kiri's report (`module_commands.report`), the model
answers a revision (`module_commands.revised`, `joined`), and Kiri runs that module alone again. One batch of at
most `ROUNDS`, confirmed by the flag `KIRI_CORRECT` and recorded `by: flag`: the flag stands for the person's
approval of the plan and renews no batch.

No Daodan and no Modal here: the driver gives `ask` (the model, in its own Modal function) and `run` (Kiri, in the
project's VM), so the loop is tested as it is (`tests/test_corpus_correction.py`)."""
from __future__ import annotations

import os
import posixpath
from collections.abc import Callable

ROUNDS = 3  # a batch, as `module_commands.ROUNDS`: the owner's rule of 13 December 2026


def rounds(environment=os.environ) -> int:
    """The correction rounds after the model's plan (`KIRI_CORRECT`): 0, none, by default; a batch at most."""
    raw = environment.get("KIRI_CORRECT") or "0"
    if not raw.isdecimal() or int(raw) > ROUNDS:
        raise ValueError(f"KIRI_CORRECT is a number of rounds from 0 to {ROUNDS}")
    return int(raw)


def folder(root: str | None) -> str:
    return posixpath.normpath(root or ".")


def _places(apps) -> set[str]:
    """Where the gaps of `apps` are: each start's place and each of its tests'."""
    found = {app.get("declared_in") for app in apps} | {test.get("path") for app in apps for test in app.get("tests") or ()}
    return found - {None}


def laid(before: dict, after: dict, roots: set[str]) -> dict:
    """`before`, a run's result, with the apps of the folders `roots` and the gaps at their places replaced by those
    of `after`, the run of those folders alone. Of `after`'s gaps only those at its apps' places and those of the
    run as a whole (no place) are taken: what it says of a start it was not asked to run is not a result."""
    old = [app for app in before.get("apps") or () if folder(app["root"]) in roots]
    new = list(after.get("apps") or ())
    gone, came = _places(old), _places(new)
    return {**before,
            "apps": [app for app in before.get("apps") or () if folder(app["root"]) not in roots] + new,
            "gaps": [gap for gap in before.get("gaps") or () if gap.get("path") not in gone]
                    + [gap for gap in after.get("gaps") or () if gap.get("path") is None or gap["path"] in came],
            "network_decisions": [*(before.get("network_decisions") or ()), *(after.get("network_decisions") or ())],
            "logs": {**(before.get("logs") or {}), **(after.get("logs") or {})},
            "reports": after.get("reports") or {}}


def row(number: int, result: dict) -> dict:
    """What a round left: each app it ran, by folder, with its state and its voices, and Kiri's seconds."""
    return {"round": number, "seconds": result.get("seconds"),
            "apps": [{"root": folder(app["root"]), "state": app["state"],
                      **({"voices": app["voices"]} if app.get("voices") else {})} for app in result.get("apps") or ()]}


def _revision(record: dict) -> str | None:
    return (record.get("output") or {}).get("revision")


def correct(result: dict, model: dict, ask: Callable[[dict, dict[str, str]], dict],
            run: Callable[[dict, list[str]], dict], limit: int) -> tuple[dict, dict, list[dict], str]:
    """At most `limit` rounds on `result`, the run of the plan `model`: `(result, model, history, ended)`.

    A round sends `ask(model, reports)` the reports of the folders that failed (`result["reports"]`: `{text, failed}`
    by folder), but not of a folder that failed the same way as when it was last sent (`failed`): asking again would
    change nothing. The revision it answers is run on those folders alone (`run(revision, folders)`) and laid over
    the result (`laid`). `history` has round 0, the plan as first run, then a row per round with its folders, its
    model calls and what was sent. `ended` says why no further round ran: `corrected` (nothing left failed that a
    round may be told), `same_failure`, `plan_unchanged` (the model answered the same plans), `inference_<state>` (it
    did not answer), `run_<state>` (Kiri did not run the revision: the result stays that of the round before) or
    `rounds` (the batch is over)."""
    history, sent = [row(0, result)], {}
    for number in range(1, limit + 1):
        failed = result.get("reports") or {}
        reports = {root: said for root, said in failed.items() if sent.get(root) != said["failed"]}
        if not reports:
            return result, model, history, "same_failure" if failed else "corrected"
        told = {"round": number, "roots": sorted(reports),
                "reports": {root: said["text"] for root, said in sorted(reports.items())}}
        revision = ask(model, told["reports"])
        # Meter even an unchanged plan or a failed attempt. The last revision alone loses those calls.
        told["gateway"] = revision.get("gateway") or {}
        told["calls"] = len(told["gateway"].get("calls") or ())
        asked = (revision.get("round") or {}).get("state") or revision.get("state")
        if asked != "ran" or _revision(revision) == _revision(model):
            history.append(told)
            return result, model, history, "plan_unchanged" if asked == "ran" else f"inference_{asked}"
        again = run(revision, sorted(reports))
        history.append({**told, **row(number, again)})
        if again.get("state") != "ran":  # the plan that gave `result` is still `model`
            return result, model, history, f"run_{again.get('state')}"
        model, result = revision, laid(result, again, set(reports))
        sent.update((root, said["failed"]) for root, said in reports.items())
    return result, model, history, "rounds" if result.get("reports") else "corrected"
