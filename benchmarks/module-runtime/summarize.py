"""Combine Kiri corpus shards and check coverage against the commits pinned in the catalogue (`plan.catalogue`)."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pilot_evidence import module_inputs  # noqa: E402
from plan import catalogue  # noqa: E402

PLANNER_BUDGET = 135_000  # Decision rule M, per module and round


def _planner_peak(name: str, model: dict) -> int:
    """Count the initial request, any further reading and retries together, even for an unanswered module."""
    calls = (model.get("gateway") or {}).get("calls")
    if calls is None and model.get("state") == "ran":
        raise ValueError(f"{name}: no planner call measurements")
    totals = module_inputs(calls or (), default_round=1)  # earlier single-round reports omitted the number
    if totals is None:
        raise ValueError(f"{name}: invalid planner call measurements")
    for (module, turn), total in totals.items():
        if total > PLANNER_BUDGET:
            raise ValueError(f"{name}: module {module!r}, round {turn}: {total} characters exceed {PLANNER_BUDGET}")
    return max(totals.values(), default=0)


def _native_failed(run: dict) -> bool:
    """Whether a run of native code, whose `tests` hold both counts, has a failed test that did not then pass at normal
    speed: a command that ends well can hold one (`cargo test || true`)."""
    counts = run.get("tests")
    if not isinstance(counts, dict):  # another language's run says its failures by itself
        return False
    again = [test["state"] for program in run.get("normal_speed") or () for test in program["again"]]
    return (counts.get("failed") or 0) > again.count("passed")


def _cell(value: str | None) -> str:
    value = value or ""
    return "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value


def write_network_report(rows: dict, output: Path) -> None:
    with (output / "kiri-host.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["progetto", "fase", "strumento", "host", "porta", "esito", "moduli_pronti"])
        for name, row in sorted(rows.items()):
            ready = sum(app["state"] == "ready" for app in row.get("apps", ()))
            events = {(one["phase"], one.get("tool") or "", one["host"], str(one["port"]),
                       "approvato" if one["decision"] == "once" else "isolamento")
                      for one in row.get("network_decisions", ())}
            groups = [("premappa", row.get("premap_gaps", ())), ("verifica_moduli", row.get("gaps", ()))]
            groups.extend(("test", suite.get("gaps", ())) for suite in row.get("test_only", ()))
            groups.append(("test_immagine", (row.get("stages") or {}).get("gaps", ())))
            for phase, gaps in groups:
                for gap in gaps:
                    if gap.get("kind") == "approval_required":
                        requests = gap.get("requests") or [{"host": host} for host in gap.get("hosts", ())]
                        events.update((phase, req.get("tool") or "", req["host"], str(req.get("port") or ""),
                                       "approvazione_richiesta") for req in requests)
                    elif gap.get("kind") == "host_denied" and gap.get("host"):
                        events.add((phase, gap.get("tool") or "", gap["host"], str(gap.get("port") or ""),
                                    "connessione_rifiutata"))
            for fields in sorted(events):
                writer.writerow([name, *(_cell(value) for value in fields), ready])


def corrected(row: dict) -> list:
    """The correction's columns of a project: the rounds that followed the model's plan, the modules ready when that
    plan first ran (round 0 of `rounds`, the arm with no correction of the same run) and why no further round ran
    (`correction.correct`); empty where the run corrected nothing."""
    rounds = row.get("rounds")
    if not rounds:
        return ["", "", ""]
    return [len(rounds) - 1, sum(app["state"] == "ready" for app in rounds[0].get("apps") or ()), row.get("correction")]


def summary(root: Path, inputs: Path, output: Path, only: str = "", *, partial: bool = False,
            supplement: Path | None = None) -> dict:
    folders = catalogue(root)
    sources = {name: json.loads((folder / "source.json").read_text(encoding="utf-8")) for name, folder in folders.items()}
    expected = set(only.split(",")) if only else set(sources)
    if extra := expected - sources.keys():
        raise ValueError(f"unknown cases: {', '.join(sorted(extra))}")
    rows, revisions, policies, memories = {}, set(), set(), set()
    modes, plans, planners, endpoints = set(), set(), set(), set()
    peak = 0
    overlaps = []
    for folder in (inputs, supplement):
        if folder is None:
            continue
        seen = set()
        for path in sorted(folder.glob("kiri-corpus-*.json")):
            shard = json.loads(path.read_text(encoding="utf-8"))
            revisions.add(shard["daodan"])
            policies.add(shard.get("automatic_approvals"))
            memories.add(shard.get("memory_gb"))
            plans.add((shard.get("correct") or 0, shard.get("skills") or "off"))
            planner = shard.get("planner", False)
            if not isinstance(planner, bool):
                raise ValueError(f"{path.name}: invalid planner mode")
            planners.add(planner)
            if planner:
                endpoints.add(shard.get("endpoint", "janura-bench"))
            if "discovery" in shard:
                modes.add(shard["discovery"])
            else:
                modes.update(bool(row.get("discovery")) for row in shard["projects"].values() if row["state"] == "ran")
            for name, row in shard["projects"].items():
                if name in seen or name not in expected or row["commit"] != sources[name]["commit"]:
                    raise ValueError(f"{path.name}: duplicate, unexpected, or mismatched case {name}")
                seen.add(name)
                if planner:
                    model = row.get("discovery") or {}
                    if row["state"] == "ran" and not model:
                        raise ValueError(f"{name}: no planner result")
                    if profile := (model.get("gateway") or {}).get("profile"):
                        endpoints.add(profile)
                    peak = max(peak, _planner_peak(name, model))
                    for turn in row.get("rounds") or ():
                        if not turn.get("round"):
                            continue
                        gateway = turn.get("gateway") or {}
                        if turn.get("calls", 0) != len(gateway.get("calls") or ()):
                            raise ValueError(f"{name}: missing correction call measurements")
                        if gateway.get("profile"):
                            endpoints.add(gateway["profile"])
                        peak = max(peak, _planner_peak(f"{name} correction {turn['round']}", turn))
                if name in rows:
                    overlaps.append(name)
                else:
                    rows[name] = row
    if len(revisions) > 1:
        raise ValueError("the shards used different Daodan commits")
    if len(modes) > 1:
        raise ValueError("the shards used different command discovery modes")
    if len(plans) > 1:
        raise ValueError("the shards ran different plans: correction rounds or skills")
    if len(planners) > 1:
        raise ValueError("the shards used different planner modes")
    if len(endpoints) > 1:
        raise ValueError("the shards used different planner endpoints")
    if True in planners and False in modes:
        raise ValueError("the planner requires command discovery")
    if len(policies) > 1:
        raise ValueError("the shards used different network approval policies")
    if len(memories) > 1:
        raise ValueError("the shards gave the projects' containers different memory")

    states, discovery, discovery_errors = Counter(), Counter(), Counter()
    missing_start_gaps, unready_gaps = Counter(), Counter()
    output.mkdir(parents=True, exist_ok=True)
    write_network_report(rows, output)
    with (output / "kiri-corpus.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["progetto", "commit", "esito", "moduli", "avvii_rilevati", "avvii_tentati", "pronti",
                         "comandi_test", "test_passati", "toolchain", "lacune", "causa", "secondi",
                         "stato_llm", "avvii_llm", "proposte_avvio_selezionate", "lacune_premappa",
                         "completezza_llm", "errori_llm", "chiamate_llm", "risposte_llm",
                         "retry_llm", "risposte_dopo_retry", "comandi_llm", "citazioni_scartate",
                         "gateway_irraggiungibile", "giri_correzione", "pronti_senza_correzione",
                         "fine_correzione", "avviati_non_verificati"])
        for name in sorted(expected):
            source, row = sources[name], rows.get(name)
            if row is None:
                pending = "in_attesa" if partial else "senza_esito"
                states[pending] += 1
                writer.writerow([name, source["commit"], pending] + [""] * 27)
                continue
            apps, starts = row.get("apps", ()), row.get("starts", ())
            ready = sum(app["state"] == "ready" for app in apps)
            unverified = sum(app["state"] == "not_verified" for app in apps)  # started, a test not passed or not run
            catalog = json.loads((folders[name] / "commands.json").read_text(encoding="utf-8"))
            has_catalog_start = any(entry["kind"] == "starts" for entry in catalog["commands"])
            roots = {item["root"] or "." for item in starts}
            model = row.get("discovery") or {}
            fallback = row.get("planner_fallback")
            model_out = {} if fallback else model.get("output") or {}
            if isinstance(model_out.get("modules"), dict):
                plan_items = [one for mod in model_out["modules"].values() for one in mod.get("plan") or ()]
                model_starts = [one for one in plan_items if one.get("type") == "start"]
                kept = len(plan_items)
            else:
                model_starts = [one for one in model_out.get("commands", []) if one["kind"] == "starts"]
                kept = len(model_out.get("commands") or ()) if model else ""
            approved = [] if fallback else row.get("selected_proposals") or []
            roots.update(one["root"] or "." for one in approved)
            failures = [g for g in model.get("gaps", ()) if g.get("kind") in
                        ("box_engine_failed", "inference_failed", "inference_budget_exhausted",
                         "box_answer_malformed", "box_prompt_withheld")]
            coverage = model.get("state", "non_eseguito")
            calls = (model.get("gateway") or {}).get("calls")
            unreachable = (model.get("gateway") or {}).get("unreachable") or ""
            # the check's own words for a citation the cited line does not hold (`commands._Grounds.command`)
            uncited = sum(any(phrase in (gap.get("detail") or "") for phrase in (" does not hold ", " does not write "))
                          for gap in model.get("gaps", ())
                          if gap.get("kind") == "box_commands_dropped") if model else ""
            answers = ""
            if calls is not None:
                answers = sum(c["answered"] for c in calls)
                discovery["progetti_con_chiamate_misurate"] += 1
                discovery["chiamate_llm"] += len(calls)
                discovery["risposte_llm"] += answers
            retries, recovered = "", ""
            if calls is not None and all("attempts" in c for c in calls):
                retries = sum(c["attempts"] - 1 for c in calls)
                recovered = sum(c["answered"] and c["attempts"] > 1 for c in calls)
                discovery["chiamate_con_tentativi_misurati"] += len(calls)
                discovery["retry_llm"] += retries
                discovery["risposte_dopo_retry"] += recovered
            if coverage == "ran" and failures:
                coverage = "parziale"
                discovery["progetti_con_risposte_parziali"] += 1
            elif coverage == "ran" and calls == []:
                coverage = "nessuna_chiamata"
                discovery["progetti_senza_chiamate"] += 1
            if fallback:
                reason = {"failed": "errore", "empty": "piano_vuoto", "stale": "revisione_diversa"}[fallback]
                coverage = f"solo_base_{reason}"
                discovery[coverage] += 1
            errors = sorted({str(g.get("detail") or g["kind"]) if g["kind"] in ("box_engine_failed", "inference_failed")
                             else g["kind"] for g in failures})
            discovery_errors.update(errors)
            if unreachable:
                discovery["progetti_gateway_irraggiungibile"] += 1
            if model:
                discovery[model["state"]] += 1
                discovery["comandi_llm"] += kept
                discovery["citazioni_scartate"] += uncited
                if not starts and model_starts:
                    discovery["progetti_con_avvio_solo_llm"] += 1
                if approved:
                    discovery["progetti_con_proposta_selezionata"] += 1
                if any(app["state"] == "ready" and app["declared_in"] == one["declared_in"]
                       for app in apps for one in approved):
                    discovery["progetti_con_proposta_avviata"] += 1
            status = (
                "bloccato" if row["state"] != "ran" else "pronti" if ready and ready == len(roots)
                else "pronto_in_parte" if ready else "avviato_non_verificato" if unverified
                else "non_avviato" if apps else "avvio_non_supportato" if starts
                else "avvio_proposto" if model_starts else "rilevamento_llm_incompleto" if model.get("state") == "failed"
                else "avvio_non_rilevato" if has_catalog_start else "senza_avvio"
            )
            tests = [test for app in apps for test in app.get("tests") or ()]
            tests += [test for suite in row.get("test_only", ()) for test in suite.get("runs") or ()]
            tests += (row.get("stages") or {}).get("runs") or []
            passed = sum(test.get("state") == "passed" or (test.get("state") == "ran"
                         and test.get("exit_code") == 0 and not (test.get("failures") or test.get("errors"))
                         and not _native_failed(test)) for test in tests)
            versions = sorted({f"{key} {value}" for app in apps for key, value in (app.get("versions") or {}).items()})
            gaps = sorted({gap["kind"] for gap in row.get("gaps", ())})
            premap_gaps = sorted({gap["kind"] for gap in row.get("premap_gaps", ())})
            if row["state"] == "ran" and has_catalog_start and not starts:
                missing_start_gaps.update(premap_gaps)
            if apps and not ready:
                unready_gaps.update(gaps)
            cause = row.get("cause") or next((gap.get("detail") for gap in row.get("gaps", ())
                                             if gap["kind"] in ("app_not_started", "app_port_in_use", "not_ready",
                                                                "module_test_failed", "module_environment_failed",
                                                                "port_not_declared", "build_failed")), None)
            states[status] += 1
            writer.writerow([name, source["commit"], status, len(row.get("modules", ())), len(starts), len(apps), ready,
                             len(tests), passed, _cell(", ".join(versions)), _cell(", ".join(gaps)), _cell(cause),
                             row.get("seconds"), model.get("state", "non_eseguito"), len(model_starts) if model else "",
                             len(approved) if model else "", _cell(", ".join(premap_gaps)), coverage,
                             _cell(" / ".join(errors)), len(calls) if calls is not None else "",
                             answers, retries, recovered, kept, uncited, _cell(unreachable),
                             *corrected(row), unverified])
    rounds, guidance = next(iter(plans), (0, "off"))
    return {"daodan": next(iter(revisions), None), "attesi": len(expected), "misurati": len(rows),
            "correct": rounds, "skills": guidance,
            "planner": True in planners,
            **({"endpoint": next(iter(endpoints)), "max_caratteri_per_modulo_e_giro": peak} if endpoints else {}),
            **({"memoria_gb": memory} if (memory := next(iter(memories), None)) else {}),
            **({"presenti_in_entrambe_le_corse": sorted(overlaps)} if supplement is not None else {}),
            "esiti": dict(sorted(states.items())), **({"rilevamento_llm": dict(discovery)} if discovery else {}),
            **({"progetti_per_errore_llm": dict(discovery_errors.most_common())} if discovery_errors else {}),
            "lacune_premappa_senza_avvio_nativo": dict(missing_start_gaps.most_common()),
            "lacune_con_avvio_selezionato_e_nessun_pronto": dict(unready_gaps.most_common()),
            "mancanti": sorted(expected - rows.keys())}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", default="")
    parser.add_argument("--partial", action="store_true", help="publish an interim report while shards are running")
    parser.add_argument("--run-id")
    parser.add_argument("--supplement", type=Path)
    parser.add_argument("--supplement-run-id")
    args = parser.parse_args()
    result = summary(Path(__file__).resolve().parents[2], args.inputs, args.out, args.only, partial=args.partial,
                     supplement=args.supplement)
    if args.partial:
        result.update(generato_utc=datetime.now(timezone.utc).isoformat(), in_attesa=len(result["mancanti"]))
    if args.run_id:
        result["github_run_id"] = args.run_id
    if args.supplement_run_id:
        result["supplement_run_id"] = args.supplement_run_id
    text = json.dumps(result, indent=2, ensure_ascii=False)
    (args.out / "kiri-summary.json").write_text(text + "\n", encoding="utf-8")
    print(text)
    if result["mancanti"] and not args.partial:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
