"""Read aggregate client telemetry for the groups of one GitHub Actions benchmark."""
import json
import os
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median

from modal import FunctionCall
from modal.exception import OutputExpiredError


def modal(*args):
    return subprocess.check_output(["modal", *args], text=True, timeout=90)


run = os.environ["CORPUS_RUN"]
if not re.fullmatch(r"[1-9][0-9]*", run):
    raise SystemExit("Supply the corpus run ID")
jobs = json.loads(subprocess.check_output(
    ["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{run}/jobs?per_page=100"],
    text=True, timeout=30,
))["jobs"]
starts = [datetime.fromisoformat(step["started_at"].replace("Z", "+00:00"))
          for job in jobs if re.fullmatch(r"corpus \([0-9]+\)", job["name"])
          for step in job["steps"] if step["name"] == "Run the shard in Modal" and step["started_at"]]
if not starts:
    raise SystemExit("No group has started the Modal step")
catalog = {json.loads(p.read_text())["commit"]: p.parent.name for p in Path("examples").glob("*/source.json")}
clients = []
for app in json.loads(modal("app", "list", "--json")):
    app = {k.lower().replace(" ", "_"): v for k, v in app.items()}
    if app["description"] == "daodan-module-corpus":
        created = datetime.fromisoformat(app["created_at"].replace("Z", "+00:00"))
        if any(start <= created < start + timedelta(minutes=6) for start in starts):
            clients.append(app["app_id"])
if len(clients) != len(starts):
    # The recent-app list can omit finished groups during a long run. Its initializer also
    # records the same app ID in the GitHub job that launched that exact group.
    for job in jobs:
        if job["status"] != "completed" or not re.fullmatch(r"corpus \([0-9]+\)", job["name"]):
            continue
        log = subprocess.check_output(
            ["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/jobs/{job['id']}/logs"],
            text=True, timeout=40,
        )
        found = set(re.findall(r"https://modal\.com/apps/[^\s]+?/(ap-[a-zA-Z0-9]+)\b", log))
        if len(found) != 1:
            raise SystemExit(f"Cannot identify a single Modal app for {job['name']}")
        clients.extend(found)
    clients = list(dict.fromkeys(clients))
if len(clients) != len(starts):
    raise SystemExit(f"Found {len(clients)} matching benchmark apps for {len(starts)} started groups")

counts = Counter()
by_project = defaultdict(Counter)
revisions = set()
incomplete = set()
sources = {}
for app_id in clients:
    if not re.fullmatch(r"ap-[a-zA-Z0-9]+", app_id):
        raise SystemExit("Unexpected app identifier")
    logs = modal("app", "logs", app_id, "--since", min(starts).isoformat(),
                 "--show-function-call-id", "--search", "KIRI_LLM_REQUEST")
    for line in logs.splitlines():
        prefix, marker, payload = line.partition("KIRI_LLM_REQUEST ")
        if not marker:
            continue
        try:
            item, _ = json.JSONDecoder().raw_decode(payload)
        except ValueError:
            continue
        if item.get("profile") != "janura-bench" or item.get("project_commit") not in catalog:
            continue
        event = item.get("event")
        if event not in {"start", "end", "retry"}:
            continue
        counts[event] += 1
        per_project = by_project[catalog[item["project_commit"]]]
        per_project[event] += 1
        revisions.add(item["project_commit"])
        if event == "end" and item.get("answered") is True:
            counts["answered"] += 1
            counts["answered_after_retry"] += int(item.get("attempts", 1) > 1)
            per_project["answered"] += 1
            per_project["answered_after_retry"] += int(item.get("attempts", 1) > 1)
        if event == "end" and item.get("answered") is False:
            call_id = re.search(r"\bfc-[a-zA-Z0-9]+\b", prefix)
            if call_id:
                incomplete.add(call_id.group())
                sources.setdefault(call_id.group(), []).append(
                    [catalog[item["project_commit"]], int(item["call"]), round(float(item["seconds"]), 1),
                     int(item.get("attempts", 1))])
            if item.get("seconds", 0) >= 300:
                counts["no_usable_answer_after_300s"] += 1
            else:
                counts["no_usable_answer_under_300s"] += 1
print("KIRI_CLIENT_TOTALS " + json.dumps({"apps": len(clients), "revisions": len(revisions), **counts}))
groups = Counter()
failed_times = defaultdict(list)
output_limits = []
for call_id in sorted(incomplete):
    try:
        result = FunctionCall.from_id(call_id).get(timeout=0)
    except (TimeoutError, OutputExpiredError):
        groups["result_pending_or_expired"] += 1
        continue
    except Exception:  # A failed reader propagates its own exception on retrieval.
        groups["result_unavailable"] += 1
        continue
    labels = set()
    for gap in result.get("gaps", []):
        kind = gap.get("kind")
        if kind in {"box_answer_malformed", "box_prompt_withheld"}:
            labels.add(kind)
        if kind == "box_engine_failed":
            detail = str(gap.get("detail", "")).lower()
            status = re.search(r"\bhttp(?: status)?\s+([45][0-9][0-9])\b", detail)
            if status:
                labels.add("http_" + status.group(1))
            elif "timeout" in detail or "in time" in detail or "timed out" in detail:
                labels.add("engine_timeout")
            elif "context" in detail or "too many tokens" in detail:
                labels.add("engine_context")
            elif "output limit" in detail or "--max-tokens" in detail:
                labels.add("output_token_limit")
                if "before writing" in detail:
                    labels.add("length_before_any_answer")
                elif "before finishing" in detail:
                    labels.add("length_before_complete_json")
            elif "returned no text" in detail or "returned no answer" in detail:
                labels.add("empty_provider_answer")
            elif "could not be read" in detail:
                labels.add("unreadable_provider_answer")
            elif "missing the required" in detail or "missing required" in detail:
                labels.add("missing_response_field")
            elif "json" in detail or "schema" in detail:
                labels.add("structured_response_error")
            elif any(s in detail for s in ("network", "connection", "transport", "could not be reached")):
                labels.add("transport_error")
            elif "exited with code" in detail:
                labels.add("client_process_exit")
            else:
                labels.add("other_engine_error")
    groups.update(labels or {"other"})
    # Attribute timings only when the entire reader reported a single failure family.
    families = labels - {"length_before_any_answer", "length_before_complete_json"}
    if len(families) == 1:
        family, = families
        for _, _, seconds, attempts in sources[call_id]:
            failed_times[f"{family}/{attempts}"].append(seconds)
    if "output_token_limit" in labels:
        output_limits.extend(sources[call_id])
print("KIRI_INCOMPLETE_READERS " + json.dumps({"readers": len(incomplete), "gap_counts": dict(groups)}))
print("KIRI_OUTPUT_LIMIT_EXAMPLES " + json.dumps(sorted(output_limits)[:12]))
Path("kiri-llm-live.json").write_text(json.dumps({
    "github_run_id": run, "misurato_utc": datetime.now(timezone.utc).isoformat(),
    "gruppi_con_eventi_consultati": len(clients), "revisioni_con_eventi": len(revisions),
    "chiamate_iniziate": counts["start"], "chiamate_concluse": counts["end"],
    "risposte_utilizzabili": counts["answered"], "retry": counts["retry"],
    "risposte_utilizzabili_dopo_retry": counts["answered_after_retry"],
    "lettori_con_risposte_inutilizzabili": len(incomplete), "cause_per_lettore": dict(groups),
    "secondi_chiamate_fallite_per_causa_unica_e_tentativi": {
        cause: {"n": len(values), "min": min(values), "mediana": median(values), "max": max(values)}
        for cause, values in sorted(failed_times.items())},
    "eventi_per_progetto": dict(sorted(by_project.items())),
    "nota": "Le risposte sono conteggiate dopo il controllo JSON. Gli avvii dei moduli sono nel report del corpus.",
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
