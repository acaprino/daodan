"""One blind Senior Review of a case's repository, by Claude Code without a person, in a Modal VM with Kiri.

    modal run benchmarks/review-recall/modal_review.py --case CASE.json --configuration B --model MODEL --out RUN_DIR

Only the case's `source` (repository and commit) enters the VM: its defects stay on the machine that starts the run.
Every run costs (the VM and the model's tokens): ask the owner before starting one.

In the VM, as root: the checkout, the run and Daodan's static pipeline (`run_commands="none"`). Then, as the
unprivileged user `runner` in the project's folder, two `claude -p` sessions with the two plugins of this
repository: the map skill, then the review skill. RUN_DIR receives `run.json` (what `score.py` reads),
`final-report.json` and `report.md`.

Secrets: `--llm-secret NAME` (default `anthropic`) gives ANTHROPIC_API_KEY; `--git-secret NAME` names one that gives CASE_GIT_TOKEN, for a
private repository.
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DRIVER = "/repo/benchmarks/review-recall/modal_review.py"
MARKER = "DAODAN_REVIEW_RECALL_VM"
CLAUDE_CODE = "2.1.302"  # pinned: from this version `claude -p` denies what no rule allows unless a mode is passed
CLAUDE = "/home/runner/.local/bin/claude"
RUN_ID = "review"
SESSION_LIMIT = 3 * 3600
ASKED = (" Nobody can answer a question during this session: where the skill would ask, take the option it"
         " recommends and say which one you took.")
MAP = ("/codebase-map:map . The run `" + RUN_ID + "` already holds the snapshot and the static analysis of the whole"
       " project: complete its map, link rules included." + ASKED)
REVIEW = ("/senior-review:review-method . {flags} Review the whole current content of this repository (`full` basis),"
          " not a change. Save the final-report record as final-report.json and render the HTML report." + ASKED)
# C and D enter when the product can run them (README, `## Method`).
FLAGS = {"A": "--no-context", "B": ""}
# A reviewer that searches the web could meet the case's defects: the review reads the checkout and the map only.
NO_WEB = ("WebSearch", "WebFetch")


def checkout(project: Path, source: dict) -> None:
    token = os.environ.get("CASE_GIT_TOKEN")
    header = (["-c", "http.extraHeader=Authorization: Basic "
               + base64.b64encode(f"x-access-token:{token}".encode()).decode()] if token else [])
    project.mkdir(parents=True)
    for command in (["git", "init", "-q"], ["git", "config", "core.autocrlf", "false"],
                    ["git", "remote", "add", "origin", source["repo"]],
                    ["git", *header, "fetch", "-q", "--depth", "1", "origin", source["commit"]],
                    ["git", "checkout", "-q", "FETCH_HEAD"]):
        subprocess.run(command, cwd=project, check=True)


def session(project: Path, prompt: str, model: str) -> dict:
    """One `claude -p` session as `runner`: its JSON result, or the end of what it printed when it gave none."""
    started = time.monotonic()
    command = ["runuser", "-u", "runner", "--", "env", "HOME=/home/runner", "DISABLE_AUTOUPDATER=1",
               CLAUDE, "-p", prompt, "--output-format", "json", "--model", model,
               "--plugin-dir", "/repo/plugins/codebase-map", "--plugin-dir", "/repo/plugins/senior-review",
               "--dangerously-skip-permissions", "--disallowedTools", *NO_WEB]
    try:
        done = subprocess.run(command, cwd=project, capture_output=True, text=True, timeout=SESSION_LIMIT)
        code, out, err = done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired as late:
        seen = late.stdout or ""
        code, out, err = None, seen if isinstance(seen, str) else seen.decode("utf-8", "replace"), "no answer in time"
    try:
        result = json.loads(out)
    except ValueError:
        result = {}
    usage = result.get("usage") if isinstance(result, dict) else None
    return {"exit": code, "seconds": round(time.monotonic() - started, 1),
            "cost_usd": result.get("total_cost_usd"), "usage": usage,
            "tokens": sum(v for v in usage.values() if isinstance(v, int)) if isinstance(usage, dict) else None,
            "answer": str(result.get("result") or out)[-2000:], "stderr": err[-2000:]}


def newest(project: Path, name: str) -> str | None:
    found = sorted(project.rglob(name), key=lambda path: path.stat().st_mtime)
    return found[-1].read_text(encoding="utf-8", errors="replace") if found else None


def measure(source: dict, configuration: str, model: str) -> dict:
    os.environ["DAODAN_SHARED_DIR"] = "/cache/daodan"
    from daodan.core import mcp_service, pipeline

    project = Path("/work/project")
    checkout(project, source)
    Path("/cache/daodan").mkdir(parents=True, exist_ok=True)
    mcp_service.MapService(project).create_run(".", RUN_ID, engine=False)
    manifest = project / f".daodan/map/runs/{RUN_ID}/snapshot/manifest.sqlite"
    # Every public host is answered «once», for this analysis alone (AGENTS.md, «Approvazioni di rete nei test Kiri»).
    pipeline.run(manifest, run_commands="none", allow_all_hosts=True)
    subprocess.run(["chown", "-R", "runner:runner", str(project), "/cache/daodan"], check=True)
    sessions = [session(project, MAP, model),
                session(project, REVIEW.format(flags=FLAGS[configuration]), model)]
    report = newest(project, "final-report.json")
    try:
        retained = json.loads(report)["retained_findings"] if report else []
    except (ValueError, KeyError, TypeError):
        retained = []
    findings = [{**finding, "id": str(finding.get("id") or f"F{number}")} if isinstance(finding, dict)
                else {"id": f"F{number}", "text": finding} for number, finding in enumerate(retained, 1)]
    whole = all(one["tokens"] is not None for one in sessions)
    return {"configuration": configuration, "model": model, "claude_code": CLAUDE_CODE,
            "state": "reported" if report else "no_report", "findings": findings,
            "tokens": sum(one["tokens"] for one in sessions) if whole else None,
            "cost_usd": sum(one["cost_usd"] or 0 for one in sessions),
            "seconds": round(sum(one["seconds"] for one in sessions)), "sessions": sessions,
            "final_report": report, "report_md": newest(project, "report.md")}


if __name__ == "__main__":
    if os.environ.get(MARKER) != "1" or Path(__file__).resolve() != Path(DRIVER):
        raise SystemExit("use modal run benchmarks/review-recall/modal_review.py")
    print("RESULT " + json.dumps(measure(json.loads(sys.argv[1]), sys.argv[2], sys.argv[3]), ensure_ascii=False),
          flush=True)
else:
    import modal

    image = (modal.Image.debian_slim(python_version="3.13")
             .apt_install("ca-certificates", "coreutils", "curl", "findutils", "iproute2", "nftables", "procps",
                          "kmod", "util-linux", "xz-utils", "git")
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
             .run_commands(
                 "useradd -m runner",
                 f"runuser -u runner -- sh -c 'curl -fsSL https://claude.ai/install.sh | bash -s {CLAUDE_CODE}'",
                 # The plugins' hook, skills and MCP server call `daodan`: the checkout of this repository answers.
                 "printf '#!/bin/sh\\nexec env PYTHONPATH=/repo python -B -m daodan \"$@\"\\n' > /usr/local/bin/daodan"
                 " && chmod 755 /usr/local/bin/daodan")
             .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True, ignore=["**/__pycache__/**"])
             .add_local_dir(REPO / "plugins", "/repo/plugins", copy=True)
             .add_local_file(Path(__file__), DRIVER, copy=True))
    app = modal.App("daodan-review-recall", image=image)

    @app.local_entrypoint()
    def main(case: str, configuration: str, model: str, out: str, llm_secret: str = "anthropic",
             git_secret: str = ""):
        if configuration not in FLAGS:
            raise SystemExit(f"configuration must be one of {', '.join(FLAGS)}")
        source = json.loads(Path(case).read_text(encoding="utf-8"))["source"]
        boxes = modal.App.lookup("daodan-review-recall-vms", create_if_missing=True)
        secrets = [modal.Secret.from_name(name) for name in (llm_secret, git_secret) if name]
        box = modal.Sandbox.create(app=boxes, image=image, runtime="vm", cpu=4, memory=16384,
                                   timeout=2 * SESSION_LIMIT + 3600, secrets=secrets)
        try:
            process = box.exec("env", "PYTHONPATH=/repo", f"{MARKER}=1", "python", "-B", DRIVER,
                               json.dumps(source), configuration, model, workdir="/repo",
                               timeout=2 * SESSION_LIMIT + 3000)
            output = process.stdout.read()
            code = process.wait()
            row = next((json.loads(line.removeprefix("RESULT ")) for line in reversed(output.splitlines())
                        if line.startswith("RESULT ")), None)
            if row is None:
                raise SystemExit(f"exit {code}: {process.stderr.read()[-2000:]}")
        finally:
            box.terminate()
        target = Path(out)
        target.mkdir(parents=True, exist_ok=True)
        for name, text in (("final-report.json", row.pop("final_report")), ("report.md", row.pop("report_md"))):
            if text:
                (target / name).write_text(text, encoding="utf-8")
        row["daodan"] = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
        (target / "run.json").write_text(json.dumps(row, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({key: row[key] for key in ("state", "tokens", "cost_usd", "seconds")}
                         | {"findings": len(row["findings"])}))
