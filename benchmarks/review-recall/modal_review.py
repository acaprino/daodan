"""One blind Senior Review of a case's repository, by Claude Code without a person, in a Modal VM with Kiri.

    modal run benchmarks/review-recall/modal_review.py --case CASE.json --configuration B --model MODEL --out RUN_DIR

Only the case's `source` (repository and commit) enters the VM: its defects stay on the machine that starts the run.
Every run costs (the VM and the model's tokens): ask the owner before starting one. A tree with changes under
`daodan/`, `plugins/` or this folder is refused, so `run.json` always names the code that ran.

In the VM, as root: the checkout (its remote removed, so no later commit can be fetched), the run, Daodan's static
pipeline (`run_commands="none"`) and Secretlint. Then, as the unprivileged user `runner` in the project's folder,
two `claude -p` sessions with the two plugins of this repository: the map skill on that run, then the review skill.
A session loads only the user's settings, so the hooks of the case's own `.claude/` never run outside Kiri; a case
with a root `.mcp.json` is refused for the same reason. RUN_DIR receives `run.json` (what `score.py` reads), the
two sessions' event streams, and `final-report.json` with its HTML and Markdown reports when the review wrote them. The
map covers the whole repository; the review covers the case's `target` (`.` unless the case names a folder).

Secrets: `--llm-secret NAME` (default `claude-code`) gives ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN, which Claude
Code reads itself; `--git-secret NAME` names one that gives CASE_GIT_TOKEN, for a private repository. The token
serves the checkout alone and never reaches a session.
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DRIVER = "/repo/benchmarks/review-recall/modal_review.py"
MARKER = "DAODAN_REVIEW_RECALL_VM"
CLAUDE_CODE = "2.1.302"  # pinned: from this version `claude -p` denies what no rule allows unless a mode is passed
CLAUDE = "/home/runner/.local/bin/claude"
RUN_ID = "review"
SESSION_LIMIT = 3 * 3600
LIMIT = 2 * SESSION_LIMIT + 2 * 3600  # the driver's: checkout, pipeline and both sessions
WORK = Path("/work")
ASKED = (" Nobody can answer a question during this session: where the skill would ask, take the option it"
         " recommends and say which one you took.")
MAP = (f"/codebase-map:map . --resume-from --run-name {RUN_ID} The run `{RUN_ID}` already holds the snapshot and"
       " the static analysis of the whole project: complete its map, link rules included." + ASKED)
REVIEW = ("/senior-review:review-method {target} {flags} Review the whole current content of `{target}` (`full` basis),"
          " not a change. Save the final-report record as final-report.json and render the HTML report." + ASKED)
# C and D enter when the product can run them (README, `## Method`).
FLAGS = {"A": "--no-context", "B": ""}
# A reviewer that searches the web could meet the case's defects: the review reads the checkout and the map only.
NO_WEB = ("WebSearch", "WebFetch")
PLUGINS = ("codebase-map", "senior-review")
TOKENS = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")


def checkout(project: Path, source: dict) -> None:
    """The commit alone, fetched by URL: no remote is left to fetch the commits after it."""
    token = os.environ.pop("CASE_GIT_TOKEN", None)
    header = (["-c", "http.extraHeader=Authorization: Basic "
               + base64.b64encode(f"x-access-token:{token}".encode()).decode()] if token else [])
    project.mkdir(parents=True)
    for command in (["git", "init", "-q"], ["git", "config", "core.autocrlf", "false"],
                    ["git", *header, "fetch", "-q", "--depth", "1", source["repo"], source["commit"]],
                    ["git", "checkout", "-q", "FETCH_HEAD"]):
        subprocess.run(command, cwd=project, check=True)
    (project / ".git" / "FETCH_HEAD").unlink(missing_ok=True)


def parse(stream: Path) -> dict:
    """What a session's stream says: the plugins and servers it loaded, the tools it called, the hooks that ran, and
    its result."""
    init, result, tools, hooks, turns = {}, {}, Counter(), Counter(), 0
    with stream.open(encoding="utf-8", errors="replace") as lines:
        for line in lines:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            if event.get("type") == "system" and event.get("subtype") == "init" and not init:
                init = event
            elif event.get("type") == "result":
                # A session that waits on background subagents ends one turn per wake-up, each with its own
                # `num_turns`; cost and `modelUsage` are cumulative, so the last result carries them.
                result, turns = event, turns + int(event.get("num_turns") or 0)
            elif event.get("type") == "system" and str(event.get("subtype") or "").startswith("hook"):
                # A guard's refusal is a response whose outcome is `error`: kept apart from the allowed calls.
                hooks[":".join(str(part) for part in (event.get("subtype"), event.get("hook_name") or "?",
                                                       event.get("outcome")) if part)] += 1
            elif event.get("type") == "assistant":
                for part in (event.get("message") or {}).get("content") or ():
                    if isinstance(part, dict) and part.get("type") == "tool_use":
                        tools[str(part.get("name"))] += 1
    plugins = sorted({str(p.get("name") if isinstance(p, dict) else p) for p in init.get("plugins") or ()})
    servers = {str(s.get("name")): s.get("status") for s in init.get("mcp_servers") or () if isinstance(s, dict)}
    usage = result.get("modelUsage") if isinstance(result.get("modelUsage"), dict) else None
    return {
        "plugins": plugins, "plugin_errors": init.get("plugin_errors") or [], "mcp_servers": servers,
        "loaded": all(name in plugins for name in PLUGINS)
        and any("codebase-map" in name and status == "connected" for name, status in servers.items()),
        "subtype": result.get("subtype"), "is_error": result.get("is_error"), "turns": turns,
        "cost_usd": result.get("total_cost_usd"),
        # `usage` counts the main loop alone; `modelUsage` counts every subagent too.
        "tokens": sum(int(row.get(key) or 0) for row in usage.values() if isinstance(row, dict) for key in TOKENS)
        if usage else None,
        "tools": dict(tools.most_common()), "hooks": dict(hooks.most_common()),
        "answer": str(result.get("result") or "")[-2000:],
    }


def session(project: Path, label: str, prompt: str, model: str, limit: int, max_usd: float) -> dict:
    """One `claude -p` session as `runner`, its stream in WORK. `timeout` ends claude through runuser; whatever of
    runner's is left (a server, a hook's refresh) is ended before the next session starts."""
    started = time.monotonic()
    stream, errors = WORK / f"{label}.jsonl", WORK / f"{label}.stderr"
    command = ["timeout", "-k", "60", str(limit), "runuser", "-u", "runner", "--",
               "env", "-u", "CASE_GIT_TOKEN", "HOME=/home/runner", "DISABLE_AUTOUPDATER=1",
               # The fork subagent is on by default only in `-p`: off, as in an interactive session.
               "CLAUDE_CODE_FORK_SUBAGENT=0",
               # `-p` stops background subagents after 10 idle minutes: a review wave can be quieter than that.
               f"CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS={limit * 1000}",
               # Hook events show whether the review guard ran: a hook that allows leaves no other trace.
               CLAUDE, "-p", prompt, "--output-format", "stream-json", "--verbose", "--include-hook-events",
               "--model", model,
               "--max-budget-usd", f"{max_usd:.2f}", "--setting-sources", "user",
               "--plugin-dir", "/repo/plugins/codebase-map", "--plugin-dir", "/repo/plugins/senior-review",
               "--dangerously-skip-permissions", "--disallowedTools", *NO_WEB]
    with stream.open("wb") as out, errors.open("wb") as err:
        code = subprocess.run(command, cwd=project, stdin=subprocess.DEVNULL, stdout=out, stderr=err).returncode
    subprocess.run(["pkill", "-KILL", "-u", "runner"], check=False)
    return {"label": label, "exit": code, "timed_out": code in (124, 137), "limit": limit,
            "seconds": round(time.monotonic() - started, 1), **parse(stream),
            "stderr": errors.read_text(encoding="utf-8", errors="replace")[-2000:]}


def written_after(project: Path, name: str, since: float) -> Path | None:
    found = [path for path in project.rglob(name) if path.stat().st_mtime >= since]
    return max(found, key=lambda path: path.stat().st_mtime) if found else None


def measure(source: dict, configuration: str, model: str, max_usd: float, target: str) -> dict:
    deadline = time.monotonic() + LIMIT - 900  # room to collect and print before the exec's limit
    os.environ["DAODAN_SHARED_DIR"] = "/cache/daodan"
    from daodan.core import mcp_service, pipeline, secret_mask
    from daodan.core.container import Gap

    project = WORK / "project"
    checkout(project, source)
    if (project / ".mcp.json").exists():
        return {"state": "refused", "cause": "the case has a root .mcp.json: Claude Code would start its servers"
                " on the VM, outside Kiri"}
    Path("/cache/daodan").mkdir(parents=True, exist_ok=True)
    mcp_service.MapService(project).create_run(".", RUN_ID, engine=False)
    manifest = project / f".daodan/map/runs/{RUN_ID}/snapshot/manifest.sqlite"
    events: list[dict] = []
    # Every public host is answered «once», for this analysis alone (AGENTS.md, «Approvazioni di rete nei test Kiri»).
    steps = pipeline.run(manifest, [events.append], run_commands="none", allow_all_hosts=True)
    data = [event.get("data") if isinstance(event.get("data"), dict) else {} for event in events]
    static = {"failed": {name: step for name, step in steps.items() if isinstance(step, dict) and step.get("failed")},
              "gaps": [one["gap"] for one in data if one.get("gap")][:200],
              "network": [answer for one in data for answer in one.get("answers") or ()]}
    try:
        secret_mask.executable()  # the map's answers and the review's reads go through it: fetched before paying
    except Gap as gap:
        return {"state": "blocked", "cause": f"Secretlint: {gap}", "static": static}
    subprocess.run(["chown", "-R", "runner:runner", str(project), "/cache/daodan"], check=True)
    started = time.time()
    sessions = []
    for label, prompt in (("map", MAP), ("review", REVIEW.format(target=target, flags=FLAGS[configuration]))):
        limit = int(min(SESSION_LIMIT, deadline - time.monotonic()))
        if limit < 600:
            break
        sessions.append(session(project, label, prompt, model, limit, max_usd))
        if sessions[-1]["exit"] != 0 or sessions[-1]["is_error"]:
            break  # a review on a map left incomplete measures nothing and still costs
    final = written_after(project, "final-report.json", started)
    report = final.read_text(encoding="utf-8", errors="replace") if final else None
    # The skill names the page REPORT.html; a review has also written report.html.
    shown = [str(path) for path in sorted(final.parent.iterdir())
             if path.is_file() and path.name.lower() in ("report.html", "report.md")] if final else []
    try:
        record = json.loads(report) if report else {}
    except ValueError:
        record = {}
    record = record if isinstance(record, dict) else {}
    retained = record.get("retained_findings") if isinstance(record.get("retained_findings"), list) else []
    findings = [{**finding, "id": str(finding.get("id") or f"F{number}")} if isinstance(finding, dict)
                else {"id": f"F{number}", "text": finding} for number, finding in enumerate(retained, 1)]
    loaded = all(one["loaded"] for one in sessions)
    failed = next((one for one in sessions if one["exit"] != 0 or one["is_error"]), None)
    known = lambda key: all(one[key] is not None for one in sessions)  # noqa: E731
    return {"configuration": configuration, "model": model, "claude_code": CLAUDE_CODE,
            "state": "invalid" if not loaded else f"{failed['label']}_failed" if failed
            else "reported" if report and len(sessions) == 2 else "no_report",
            "cause": failed and (failed["answer"] or failed["subtype"] or f"exit {failed['exit']}"),
            "findings": findings,
            "tokens": sum(one["tokens"] for one in sessions) if sessions and known("tokens") else None,
            "cost_usd": round(sum(one["cost_usd"] for one in sessions), 4) if sessions and known("cost_usd") else None,
            "seconds": round(sum(one["seconds"] for one in sessions)), "max_usd_per_session": max_usd,
            "sessions": sessions, "static": static,
            "final_report": str(final) if final else None, "report_status": record.get("status"),
            "target": target, "reports": shown}


if __name__ == "__main__":
    if os.environ.get(MARKER) != "1" or Path(__file__).resolve() != Path(DRIVER):
        raise SystemExit("use modal run benchmarks/review-recall/modal_review.py")
    row = measure(json.loads(sys.argv[1]), sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5])
    text = json.dumps(row, default=str)  # ASCII: no line separator can split the RESULT line
    (WORK / "result.json").write_text(text, encoding="utf-8")
    print("RESULT " + text, flush=True)
else:
    import modal

    image = (modal.Image.debian_slim(python_version="3.13")
             .apt_install("ca-certificates", "coreutils", "curl", "findutils", "iproute2", "nftables", "procps",
                          "kmod", "util-linux", "xz-utils", "git")
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
             .run_commands(
                 "useradd -m runner",
                 # The pipe's status is bash's: the test fails the build when the download did.
                 f"runuser -u runner -- sh -c 'curl -fsSL https://claude.ai/install.sh | bash -s {CLAUDE_CODE}'"
                 f" && test -x {CLAUDE}",
                 # The plugins' hooks, skills and MCP server call `daodan`; -P keeps the project's own modules,
                 # in the folder they start in, off the path.
                 "printf '#!/bin/sh\\nexec env PYTHONPATH=/repo python -B -P -m daodan \"$@\"\\n'"
                 " > /usr/local/bin/daodan && chmod 755 /usr/local/bin/daodan")
             .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True, ignore=["**/__pycache__/**"])
             .add_local_dir(REPO / "plugins", "/repo/plugins", copy=True)
             .add_local_file(Path(__file__), DRIVER, copy=True))
    app = modal.App("daodan-review-recall", image=image)

    def _git(*words: str) -> str:
        return subprocess.check_output(["git", "-C", str(REPO), *words], text=True).strip()

    @app.local_entrypoint()
    def main(case: str, configuration: str, model: str, out: str, max_usd: float = 30.0,
             llm_secret: str = "claude-code", git_secret: str = ""):
        if configuration not in FLAGS:
            raise SystemExit(f"configuration must be one of {', '.join(FLAGS)}")
        if _git("status", "--porcelain", "--", "daodan", "plugins", "benchmarks/review-recall"):
            raise SystemExit("commit the changes under daodan/, plugins/ and benchmarks/review-recall/ first")
        daodan = _git("rev-parse", "HEAD")
        bound = json.loads(Path(case).read_text(encoding="utf-8"))
        source, where = bound["source"], bound.get("target", ".")
        if Path(where).is_absolute() or ".." in Path(where).parts:
            raise SystemExit("the case's target is a folder of the repository, relative to its root")
        target = Path(out)
        target.mkdir(parents=True, exist_ok=True)
        boxes = modal.App.lookup("daodan-review-recall-vms", create_if_missing=True)
        secrets = [modal.Secret.from_name(name) for name in (llm_secret, git_secret) if name]
        box = modal.Sandbox.create(app=boxes, image=image, runtime="vm", cpu=4, memory=16384, timeout=LIMIT + 900,
                                   secrets=secrets)
        print("sandbox", box.object_id, flush=True)
        try:
            process = box.exec("env", "PYTHONPATH=/repo", f"{MARKER}=1", "python", "-B", DRIVER,
                               json.dumps(source), configuration, model, str(max_usd), where, workdir="/repo",
                               timeout=LIMIT)
            code = process.wait()  # first: a read held open for hours fails on a short network outage
            try:
                row = json.loads(box.filesystem.read_text(str(WORK / "result.json")))
            except Exception:  # no result file: the driver stopped before it wrote one
                row = None
            for label in ("map", "review"):
                try:
                    box.filesystem.copy_to_local(str(WORK / f"{label}.jsonl"), target / f"{label}.jsonl")
                except Exception:  # a session that never started has no stream
                    pass
            if row is None:
                raise SystemExit(f"exit {code}: {process.stderr.read()[-2000:]}")
            for path in filter(None, [row.get("final_report"), *(row.get("reports") or ())]):
                box.filesystem.copy_to_local(path, target / Path(path).name)
        finally:
            box.terminate()
        row["daodan"] = daodan
        (target / "run.json").write_text(json.dumps(row, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({key: row.get(key) for key in ("state", "cause", "tokens", "cost_usd", "seconds")}
                         | {"findings": len(row.get("findings") or ())}))
