"""Read aggregate client telemetry for the first four groups of the December 10 verification."""
import json
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def modal(*args):
    return subprocess.check_output(["modal", *args], text=True, timeout=90)


catalog = {json.loads(p.read_text())["commit"] for p in Path("examples").glob("*/source.json")}
start = datetime(2026, 12, 10, 15, 22, tzinfo=timezone.utc)
end = start.replace(minute=29)
clients = []
for app in json.loads(modal("app", "list", "--json")):
    app = {k.lower().replace(" ", "_"): v for k, v in app.items()}
    if app["description"] == "daodan-module-corpus":
        created = datetime.fromisoformat(app["created_at"].replace("Z", "+00:00"))
        if start <= created < end:
            clients.append(app["app_id"])
if not 0 < len(clients) <= 4:
    raise SystemExit(f"Found {len(clients)} matching benchmark apps")

counts = Counter()
revisions = set()
for app_id in clients:
    if not re.fullmatch(r"ap-[a-zA-Z0-9]+", app_id):
        raise SystemExit("Unexpected app identifier")
    logs = modal("app", "logs", app_id, "--since", start.isoformat(), "--search", "KIRI_LLM_REQUEST")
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
print("KIRI_CLIENT_TOTALS " + json.dumps({"apps": len(clients), "revisions": len(revisions), **counts}))
