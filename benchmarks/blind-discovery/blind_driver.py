"""Runs INSIDE the Modal VM Sandbox of `modal_blind.py`, where a real Docker daemon answers.

Executes a genuinely blind system-map discovery run using `@google/gemini-cli` against Daodan's MCP server:
1. Clones ONLY `/work/real/source.json` at its pinned commit into `/work/project` (zero reference files present).
2. Runs Daodan's snapshot + full real-Docker pipeline (`pipeline.run(..., run_commands="preselected")`) once.
3. For each requested Gemini model, restores a clean pre-LLM copy of the run and executes two isolated headless
   `gemini` sessions as unprivileged user `runner` from an empty session folder (only Daodan's MCP server enabled):
   - Session 1: link rules (`llm_orchestrator.LINKS`, when `service.flows` answers `needs_rules`).
   - Session 2: whole-system map (`system-mapper.md` + `llm_orchestrator.MAP`).
4. Writes full structured results (including `files`, recorded `rules`, recorded `map`, and session stats) to
   `/work/blind-output.json` so the host launcher scores the output locally against `examples/<case>/system.json`.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Any

sys.path[:0] = ["/daodan"]
os.environ["PYTHONPATH"] = "/daodan" + (":" + os.environ["PYTHONPATH"] if os.environ.get("PYTHONPATH") else "")
os.environ["PATH"] = "/opt/docker:/usr/local/bin:" + os.environ["PATH"]
os.environ.pop("DAODAN_CONTAINER", None)
os.environ["DAODAN_SHARED_DIR"] = "/cache/daodan"

from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import engines  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import llm_orchestrator  # noqa: E402
from daodan.core import mcp_service  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import secret_mask  # noqa: E402
from daodan.core import system_map  # noqa: E402
from daodan.core.dynamic import APP  # noqa: E402

RUN_ID = "sysmap"
HOME = Path("/home/runner")
SESSION_DIR = HOME / "session"
SHARED_DIR = Path("/cache/daodan")
OUTPUT_FILE = Path("/work/blind-output.json")
ROLE_FILE = Path("/daodan/plugins/codebase-map/roles/system-mapper.md")
AS_RUNNER = ["runuser", "-u", "runner", "--"]

EXCLUDED_BUILTIN_TOOLS = [
    "run_shell_command",
    "read_file",
    "write_file",
    "replace",
    "list_directory",
    "glob",
    "search_file_content",
    "grep_search",
    "read_many_files",
    "web_fetch",
    "google_web_search",
    "save_memory",
    "write_todos",
    "invoke_agent",
    "activate_skill",
    "enter_plan_mode",
    "list_background_processes",
    "read_background_output",
    "update_topic",
]

TOOLCHAIN_HOSTS = (
    "github.com",
    "api.github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
    "codeload.github.com",
    "raw.githubusercontent.com",
    "nodejs.org",
    "mise.jdx.dev",
    "mise-versions.jdx.dev",
    "registry.npmjs.org",
    "registry.yarnpkg.com",
    "cdn.playwright.dev",
    "storage.googleapis.com",
    "pypi.org",
    "files.pythonhosted.org",
    "repo.maven.apache.org",
    "repo1.maven.org",
    "services.gradle.org",
    "plugins.gradle.org",
    "dl.google.com",
    "deb.debian.org",
    "security.debian.org",
    "archive.ubuntu.com",
    "security.ubuntu.com",
)


def _is_toolchain_host(host: str) -> bool:
    clean = host.lower().strip(".")
    return any(clean == allowed or clean.endswith("." + allowed) for allowed in TOOLCHAIN_HOSTS)


def _clone_project(project: Path, commit_override: str = "") -> dict[str, Any]:
    source_file = Path("/work/real/source.json")
    source = json.loads(source_file.read_text(encoding="utf-8"))
    if commit_override:
        source = {**source, "commit": commit_override}
    project.mkdir(parents=True, exist_ok=True)
    commands = (
        ["git", "init", "-q"],
        ["git", "config", "core.autocrlf", "false"],
        ["git", "remote", "add", "origin", source["repo"]],
        ["git", "fetch", "-q", "--depth", "1", "origin", source["commit"]],
        ["git", "checkout", "-q", "FETCH_HEAD"],
    )
    for cmd in commands:
        subprocess.run(cmd, cwd=project, check=True)
    return source


def _run_pipeline(project: Path, run_commands: str) -> dict[str, Any]:
    """Create the canonical run and run Daodan's full real-Docker pipeline."""
    started = time.monotonic()
    SHARED_DIR.mkdir(parents=True, exist_ok=True)
    service = mcp_service.MapService(project)
    service.create_run(".", RUN_ID, engine=False)
    manifest = project / f".daodan/map/runs/{RUN_ID}/snapshot/manifest.sqlite"

    engine = container.find_engine()
    print(f"PREP engine={engine.name} run_commands={run_commands}", flush=True)

    project_key = str(project.resolve())
    os.environ[egress.ANSWERS] = "app"
    egress_log: list[dict[str, Any]] = []
    stop_event = threading.Event()

    def responder() -> None:
        while not stop_event.is_set():
            try:
                rows = egress.pending(project_key)
                if rows:
                    allow, deny = [], []
                    for row in rows:
                        host = row["host"]
                        tool = row.get("tool") or ""
                        decision = "once" if (tool != APP or _is_toolchain_host(host)) else "no"
                        (allow if decision == "once" else deny).append(host)
                        entry = {"host": host, "port": row.get("port"), "tool": tool, "decision": decision}
                        egress_log.append(entry)
                        print("EGRESS", json.dumps(entry), flush=True)
                    if allow:
                        egress.reply(project_key, list(dict.fromkeys(allow)), "once")
                    if deny:
                        egress.reply(project_key, list(dict.fromkeys(deny)), "no")
            except (OSError, ValueError, KeyError) as err:
                print("EGRESS_ERR", repr(err), flush=True)
            stop_event.wait(0.3)

    thread = threading.Thread(target=responder, daemon=True)
    thread.start()
    events: list[dict[str, Any]] = []
    try:
        pipe_results = pipeline.run(manifest, listeners=[events.append], run_commands=run_commands)
    finally:
        stop_event.set()
        thread.join(timeout=2)

    secretlint_ready = False
    try:
        secret_mask._engine()
        secretlint_ready = True
    except (OSError, ValueError, container.Gap) as err:
        print("SECRETLINT_WARN", repr(err), flush=True)

    files = sorted(system_map._headers(manifest))
    gaps = [
        {"step": ev.get("step"), "analyzer": ev.get("analyzer"), **ev["data"]["gap"]}
        for ev in events
        if ev.get("kind") == "gap" and isinstance(ev.get("data"), dict) and ev["data"].get("gap")
    ]
    errors = [
        {"step": ev.get("step"), "kind": ev.get("kind"), "message": ev.get("message")}
        for ev in events
        if ev.get("level") == "error" or ev.get("kind") == "step.failed"
    ]
    return {
        "manifest": str(manifest),
        "seconds": round(time.monotonic() - started, 1),
        "secretlint_ready": secretlint_ready,
        "files_count": len(files),
        "files": files,
        "pipeline": pipe_results,
        "gaps": gaps,
        "errors": errors,
        "egress": egress_log,
    }


def _configure_gemini(project: Path) -> None:
    """Configure runner's ~/.gemini with Daodan MCP only and all built-in tools excluded."""
    gdir = HOME / ".gemini"
    if gdir.exists():
        shutil.rmtree(gdir)
    gdir.mkdir(parents=True, exist_ok=True)
    if SESSION_DIR.exists():
        shutil.rmtree(SESSION_DIR)
    SESSION_DIR.mkdir(parents=True, exist_ok=True)

    settings = {
        "security": {"auth": {"selectedType": "gemini-api-key"}},
        "tools": {"exclude": EXCLUDED_BUILTIN_TOOLS},
        "mcpServers": {
            "daodan": {
                "command": "/usr/local/bin/daodan",
                "args": ["mcp", "--project", str(project)],
                "env": {"DAODAN_SHARED_DIR": str(SHARED_DIR)},
                "trust": True,
            }
        },
    }
    (gdir / "settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    subprocess.run(["chown", "-R", "runner:runner", str(HOME), str(project / ".daodan"), str(SHARED_DIR)], check=True)
    subprocess.run(["chmod", "-R", "a+rX", str(project)], check=True)


def _strip_frontmatter(text: str) -> str:
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[2].strip()
    return text.strip()


def _parse_stream(raw_text: str) -> dict[str, Any]:
    """Extract stats, tool call counts, errors, and refused arrows from Gemini CLI stream-json output."""
    events: list[dict[str, Any]] = []
    for line in raw_text.splitlines():
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict):
            events.append(obj)

    tool_counts: Counter[str] = Counter()
    errors: list[str] = []
    result_event: dict[str, Any] = {}
    last_map_report: dict[str, Any] | None = None
    assistant_chunks: list[str] = []

    for ev in events:
        etype = ev.get("type")
        if etype == "tool_use":
            tool_counts[str(ev.get("tool_name") or "unknown")] += 1
        elif etype == "tool_result":
            output = ev.get("output")
            if isinstance(output, str):
                try:
                    parsed = json.loads(output)
                except ValueError:
                    parsed = None
                if isinstance(parsed, dict) and "coverage" in parsed and "flows" in parsed:
                    last_map_report = parsed
        elif etype == "message" and ev.get("role") == "assistant":
            assistant_chunks.append(str(ev.get("content") or ""))
        elif etype == "error":
            errors.append(str(ev.get("message") or ev))
        elif etype == "result":
            result_event = ev

    refused_arrows = (
        sum(1 for f in last_map_report.get("flows", ()) for a in f.get("arrows", ()) if a.get("status") == "refused")
        if last_map_report is not None
        else None
    )
    return {
        "events_count": len(events),
        "status": result_event.get("status"),
        "stats": result_event.get("stats") or {},
        "tool_counts": dict(tool_counts),
        "refused_arrows": refused_arrows,
        "errors": errors[-10:],
        "final_text": "".join(assistant_chunks)[-2000:],
    }


def _run_gemini_session(model: str, prompt: str, label: str, timeout_s: int) -> dict[str, Any]:
    """Run one isolated headless `@google/gemini-cli` session as `runner`."""
    started = time.monotonic()
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing in environment")

    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("GOOGLE_API_KEY", "GOOGLE_GENAI_USE_VERTEXAI")
    }
    env.update({
        "HOME": str(HOME),
        "USER": "runner",
        "NO_BROWSER": "true",
        "GEMINI_API_KEY": api_key,
        "DAODAN_SHARED_DIR": str(SHARED_DIR),
    })

    cmd = [
        *AS_RUNNER,
        "gemini",
        "--skip-trust",
        "-m",
        model,
        "-o",
        "stream-json",
        "--approval-mode",
        "yolo",
        "--allowed-mcp-server-names",
        "daodan",
        "-p",
        "Follow the instructions provided on standard input. Use only the MCP tools provided by server daodan.",
    ]
    print(f"SESSION start label={label} model={model} timeout={timeout_s}s", flush=True)
    timed_out = False
    proc = subprocess.Popen(
        cmd,
        cwd=SESSION_DIR,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        stdout, stderr = proc.communicate(prompt, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        timed_out = True
        proc.kill()
        stdout, stderr = proc.communicate()

    parsed = _parse_stream(stdout or "")
    elapsed = round(time.monotonic() - started, 1)
    print(
        f"SESSION end label={label} rc={proc.returncode} timed_out={timed_out} "
        f"seconds={elapsed} tools={parsed['tool_counts']} status={parsed['status']}",
        flush=True,
    )
    return {
        "label": label,
        "model": model,
        "returncode": proc.returncode,
        "timed_out": timed_out,
        "seconds": elapsed,
        "stderr_tail": (stderr or "")[-2000:],
        **parsed,
    }


def _build_rules_prompt(needs: dict[str, Any]) -> tuple[str, str]:
    """The link-rules session's system prompt and prompt, as the App sends them (`daodan/core/app.py`)."""
    technologies = needs.get("technologies") or needs.get("technologies_unavailable")
    if "technologies_remaining" in needs:
        technologies = {
            "units": needs["technologies"],
            "remaining": needs["technologies_remaining"],
            "lookup": needs["technologies_lookup"],
        }
    body = llm_orchestrator.LINKS.format(
        run=RUN_ID,
        rounds=llm_orchestrator.ROUNDS,
        format=needs["format"],
        technologies=json.dumps(technologies, ensure_ascii=False),
        shapes=json.dumps(needs.get("shapes", {}), ensure_ascii=False),
    )
    return llm_orchestrator.SYSTEM, body


def _build_mapper_prompt(has_rules: bool) -> tuple[str, str]:
    """The mapping session's system prompt (the role file) and prompt."""
    role = _strip_frontmatter(ROLE_FILE.read_text(encoding="utf-8")) if ROLE_FILE.is_file() else ""
    rules_note = "has its link rules recorded" if has_rules else "has no link rules yet"
    task = llm_orchestrator.MAP.format(run=RUN_ID)
    return role, (
        f"Run `{RUN_ID}` is bound and {rules_note}.\n"
        f"{task}\n"
        "Use ONLY the MCP tools from server `daodan` (`codebase_map_flows`, `codebase_map_search`, "
        "`codebase_map_read`, `codebase_map_modules`). Never stop to ask questions; complete «Sequence» "
        "and record the whole-system map with `codebase_map_flows`."
    )


BLIND_MCP_TOOLS = (
    "codebase_map_flows",
    "codebase_map_search",
    "codebase_map_read",
    "codebase_map_modules",
    "codebase_map_stack",
    "codebase_map_graph",
)


def _pasted(system: str, prompt: str) -> str:
    """One text for `@google/gemini-cli`, which Mukade does not run: the system prompt ahead of the prompt."""
    return f"{system}\n\n{prompt}"


def _run_remote_session(
    project: Path,
    endpoint: str,
    model: str,
    system: str,
    prompt: str,
    label: str,
    timeout_s: int,
) -> dict[str, Any]:
    """Run one isolated stateless session via `MukadeRemote` against the portable `.mukade/endpoints.json`, with the
    system prompt in Mukade's own (`task["system"]`, `--system-file`)."""
    started = time.monotonic()
    tool_counts: Counter[str] = Counter()

    def say(kind: str, **data: Any) -> None:
        if kind == "tool" and isinstance(data.get("name"), str):
            tool_counts[data["name"]] += 1

    mukade_data = Path(os.environ.get("MUKADE_DATA_DIR") or "/tmp/daodan-mukade-data")
    mukade_data.mkdir(parents=True, exist_ok=True)
    source_endpoints = Path("/daodan/.mukade/endpoints.json")
    if source_endpoints.is_file():
        (mukade_data / "endpoints.json").write_bytes(source_endpoints.read_bytes())
    env = {
        **os.environ,
        "DAODAN_SHARED_DIR": str(SHARED_DIR),
        "MUKADE_DATA_DIR": str(mukade_data),
    }
    engine = engines.MukadeRemote(endpoint=endpoint, model=model, seconds=timeout_s, environment=env)
    task = {
        "system": system,
        "prompt": prompt,
        "mcp": {
            "command": "/usr/local/bin/daodan",
            "args": ["mcp", "--project", str(project)],
            "env": {"DAODAN_SHARED_DIR": str(SHARED_DIR)},
        },
        "tools": [{"name": name} for name in BLIND_MCP_TOOLS],
    }
    print(f"SESSION start label={label} endpoint={endpoint} model={model or '<profile>'} timeout={timeout_s}s", flush=True)
    outcome = engine.run(task, say=say)
    elapsed = round(time.monotonic() - started, 1)
    status = "success" if outcome["state"] == "done" else outcome["state"]
    print(f"SESSION end label={label} status={status} seconds={elapsed} tools={dict(tool_counts)}", flush=True)
    return {
        "label": label,
        "endpoint": endpoint,
        "model": model or endpoint,
        "returncode": 0 if outcome["state"] == "done" else 1,
        "timed_out": "timed out" in str(outcome.get("cause") or ""),
        "seconds": elapsed,
        "stderr_tail": str(outcome.get("cause") or "")[-2000:],
        "events_count": sum(tool_counts.values()),
        "status": status,
        "stats": {},
        "tool_counts": dict(tool_counts),
        "refused_arrows": None,
        "errors": [outcome["cause"]] if outcome.get("cause") else [],
        "final_text": str(outcome.get("text") or "")[-2000:],
    }


def _run_model(
    project: Path,
    prepared_run: Path,
    model: str,
    session_timeout: int,
    *,
    engine_kind: str = "remote",
    endpoint: str = "janura-bench",
) -> dict[str, Any]:
    run_dir = project / f".daodan/map/runs/{RUN_ID}"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    shutil.copytree(prepared_run, run_dir)
    manifest = run_dir / "snapshot/manifest.sqlite"

    if engine_kind == "gemini":
        _configure_gemini(project)
        subprocess.run([*AS_RUNNER, "/usr/local/bin/daodan", "mcp", "--help"], cwd=SESSION_DIR, check=True)
    else:
        subprocess.run(["/usr/local/bin/daodan", "mcp", "--help"], check=True)

    service = mcp_service.MapService(project)
    needs = service.flows(RUN_ID)
    sessions: dict[str, Any] = {}
    if needs.get("status") == "needs_rules":
        rules_system, rules_prompt = _build_rules_prompt(needs)
        sessions["rules"] = (
            _run_gemini_session(model, _pasted(rules_system, rules_prompt), f"{model}:rules", session_timeout)
            if engine_kind == "gemini"
            else _run_remote_session(project, endpoint, model, rules_system, rules_prompt, f"{endpoint}:rules",
                                     session_timeout)
        )

    recorded_rules_file = manifest.with_name("flow-rules.json")
    has_rules = recorded_rules_file.is_file()
    recorded_rules = json.loads(recorded_rules_file.read_text(encoding="utf-8")) if has_rules else None
    if has_rules:
        # Pre-compute cached links so the mapper session's first brief call answers immediately.
        flows.cached_links(manifest, flows.load_rules(recorded_rules_file))
        if engine_kind == "gemini":
            subprocess.run(["chown", "-R", "runner:runner", str(project / ".daodan")], check=True)

    # Start a completely fresh session directory for Session 2 (mapper)
    if engine_kind == "gemini":
        _configure_gemini(project)
    mapper_system, mapper_prompt = _build_mapper_prompt(has_rules)
    sessions["mapper"] = (
        _run_gemini_session(model, _pasted(mapper_system, mapper_prompt), f"{model}:mapper", session_timeout)
        if engine_kind == "gemini"
        else _run_remote_session(project, endpoint, model, mapper_system, mapper_prompt, f"{endpoint}:mapper",
                                 session_timeout)
    )

    loaded_rules = flows.load_rules(recorded_rules_file) if has_rules else []
    recorded_map = system_map.load(manifest, loaded_rules) or {"nodes": [], "flows": []}
    if sessions["mapper"].get("refused_arrows") is not None:
        recorded_map["refused_arrows"] = sessions["mapper"]["refused_arrows"]

    label = model or endpoint
    print(
        f"MODEL_DONE model={label} rules_recorded={has_rules} "
        f"nodes={len(recorded_map.get('nodes', []))} flows={len(recorded_map.get('flows', []))}",
        flush=True,
    )
    return {
        "model": label,
        "rules_recorded": has_rules,
        "rules_count": len(loaded_rules),
        "rules": recorded_rules,
        "sessions": sessions,
        "map": recorded_map,
    }


def main() -> int:
    started = time.monotonic()
    payload = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    engine_kind = str(payload.get("engine") or "remote")
    endpoint = str(payload.get("endpoint") or "janura-bench")
    models = payload.get("models") or ([""] if engine_kind == "remote" else ["gemini-4-hydrogen"])
    run_commands = payload.get("run_commands") or "preselected"
    session_timeout = int(payload.get("session_timeout") or 1200)
    commit_override = str(payload.get("commit") or "")

    project = Path("/work/project")
    source = _clone_project(project, commit_override=commit_override)
    prep = _run_pipeline(project, run_commands=run_commands)

    prepared_run = Path("/work/prepared-run")
    if prepared_run.exists():
        shutil.rmtree(prepared_run)
    shutil.copytree(project / f".daodan/map/runs/{RUN_ID}", prepared_run)

    model_runs = [
        _run_model(
            project,
            prepared_run,
            model,
            session_timeout=session_timeout,
            engine_kind=engine_kind,
            endpoint=endpoint,
        )
        for model in models
    ]

    output = {
        "source": source,
        "run_commands": run_commands,
        "prep": {k: v for k, v in prep.items() if k != "files"},
        "files": prep["files"],
        "models": model_runs,
        "total_seconds": round(time.monotonic() - started, 1),
    }
    OUTPUT_FILE.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE output={OUTPUT_FILE} bytes={OUTPUT_FILE.stat().st_size} total_seconds={output['total_seconds']}", flush=True)
    return 0


def test_the_system_prompts_go_through_mukade_and_only_gemini_has_them_pasted(tmp_path, monkeypatch):
    seen = []

    class Remote:
        def __init__(self, **_):
            pass

        def run(self, task, say):
            seen.append(task)
            return {"state": "done", "text": "", "cause": None}

    monkeypatch.setenv("MUKADE_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(engines, "MukadeRemote", Remote)
    system, prompt = _build_rules_prompt({"format": "f", "technologies": {}})
    _run_remote_session(tmp_path, "janura-bench", "", system, prompt, "rules", 1)
    assert seen[0]["system"] == llm_orchestrator.SYSTEM and llm_orchestrator.SYSTEM not in seen[0]["prompt"]
    assert _pasted(system, prompt) == f"{llm_orchestrator.SYSTEM}\n\n{prompt}"  # gemini's text, as it was


if __name__ == "__main__":
    raise SystemExit(main())
