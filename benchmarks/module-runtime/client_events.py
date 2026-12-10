"""Read aggregate client telemetry for the groups of one GitHub Actions benchmark."""
import json
import os
import re
import subprocess
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path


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
catalog = {json.loads(p.read_text())["commit"] for p in Path("examples").glob("*/source.json")}
clients = []
for app in json.loads(modal("app", "list", "--json")):
    app = {k.lower().replace(" ", "_"): v for k, v in app.items()}
    if app["description"] == "daodan-module-corpus":
        created = datetime.fromisoformat(app["created_at"].replace("Z", "+00:00"))
        if any(start <= created < start + timedelta(minutes=6) for start in starts):
            clients.append(app["app_id"])
if len(clients) != len(starts):
    raise SystemExit(f"Found {len(clients)} matching benchmark apps for {len(starts)} started groups")

counts = Counter()
revisions = set()
for app_id in clients:
    if not re.fullmatch(r"ap-[a-zA-Z0-9]+", app_id):
        raise SystemExit("Unexpected app identifier")
    logs = modal("app", "logs", app_id, "--since", min(starts).isoformat(), "--search", "KIRI_LLM_REQUEST")
    for line in logs.splitlines():
        _, marker, payload = line.partition("KIRI_LLM_REQUEST ")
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
        revisions.add(item["project_commit"])
        if event == "end" and item.get("answered") is True:
            counts["answered"] += 1
            counts["answered_after_retry"] += int(item.get("attempts", 1) > 1)
        if event == "end" and item.get("answered") is False:
            if item.get("seconds", 0) >= 300:
                counts["no_usable_answer_after_300s"] += 1
            else:
                counts["no_usable_answer_under_300s"] += 1
print("KIRI_CLIENT_TOTALS " + json.dumps({"apps": len(clients), "revisions": len(revisions), **counts}))
