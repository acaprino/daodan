"""Surface the pilot's counters in GitHub check annotations, including a separate baseline run."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

repo = os.environ["GITHUB_REPOSITORY"]


def notice(run, message):
    escaped = message.replace("%", "%25").replace("\n", "%0A").replace("\r", "%0D")
    print(f"::notice title=UI {run}::{escaped}")


def api(path):
    return subprocess.check_output(["gh", "api", f"repos/{repo}/actions/{path}"], text=True)


def report(run):
    if not run.isdecimal():
        raise ValueError("use workflow run IDs")
    meta = json.loads(api(f"runs/{run}"))
    if meta["name"] != "Modal" or meta["head_branch"] not in ("develop", "ui-probe"):
        raise ValueError("expected a UI benchmark run")
    if meta["head_branch"] == "develop":
        with TemporaryDirectory() as folder:
            subprocess.run(["gh", "run", "download", run, "-n", "ui-flows-auth-measure", "-D", folder], check=True)
            data = json.loads((Path(folder) / "measure.json").read_text())
            row = data["projects"]["convertx"]
            notice(run, json.dumps({"sha": data["daodan"], "gaps": [g["kind"] for g in row.get("gaps", [])],
                                    **{k: row.get(k) for k in ("commit", "apps", "seconds", "error", "asked")}}))
        return
    job = next(j for j in json.loads(api(f"runs/{run}/jobs"))["jobs"] if j["name"] == "modal")
    log = api(f"jobs/{job['id']}/logs")
    summarize(run, log, job["status"])


def summarize(run, log, status):
    lines = []
    for line in log.splitlines():
        # Terminal colour codes and GitHub's timestamp prefix in text logs.
        line = re.sub(r"\x1b\[[0-9;]*m", "", line)
        if line.startswith("20"):
            line = line.partition(" ")[2]
        if line.startswith(("PROBE {", "NO_SCHEMA {", "UI {")):
            lines.append(line)
    if not lines or "Traceback" in log:
        lines.extend(line[:230] for line in log.splitlines()[-32:] if "│" in line or "Error" in line or "failed" in line)
    notice(run, "\n".join(lines)[:30000] or status)


if os.environ["ONLY"] in ("control", "convertx", "rounds"):
    summarize(os.environ["GITHUB_RUN_ID"], sys.stdin.read(), "no measurements")
else:
    for selected in os.environ["ONLY"].split(","):
        try:
            report(selected)
        except Exception as error:
            notice(selected if selected.isdecimal() else "invalid", str(error)[:250])
            raise
