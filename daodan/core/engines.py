"""The engines the app, the delegated tasks (`delegated_tasks`), and Step 4 UI detection give a task of reasoning to:
one contract backed strictly by Vago CLI (local harness discovery) and Mukade CLI (model listing and execution).

    engine.run(task, say, cancelled) -> {"state": "done" | "failed" | "cancelled", "text", "session", "cause"}

`task` is `{"prompt", "system"?, "tools"?, "mcp"?, "cwd"?, "schema"?, "schema_name"?}`. `mcp` is how to start
Daodan's MCP server for the project, `{"command", "args"}`, allowed only the server's tools that `tools` names
(`_allowed`, enforced server-side with `--allow-tools`). `schema` is the JSON Schema the answer's text must
match (`--schema` in `mukade ask remote`). `say(kind, **data)` is told what happens while it happens: `text`,
`tool`, `log`. `cancelled()` is asked between steps; a run it stops is `cancelled` and its process tree is ended
before the call returns.

- `MukadeRemote` (`engine="remote"`): any HTTP LLM API (OpenAI Chat, OpenAI Responses, Anthropic, or local
  OpenAI-compatible servers such as Ollama, vLLM, and `llama-server`) invoked via `mukade ask remote --json`.
  API keys pass only via env vars (`--key-env`).
- `MukadeHarness` (`engine` in `MUKADE_HARNESSES`): local coding-agent harnesses (`claude_code`, `codex`,
  `opencode`, `pi`, `hermes`, `deepseek_harness`, `antigravity`) discovered via `vago list --json` and invoked
  via `mukade ask <harness> --json`. A configured Codex runs read-only even when its model retains tools.
  Other harnesses must report full native tool isolation.

`configured` builds the engine of a setting; `probe` asks it for a random word (`--ephemeral --no-tools`).
`kept` writes a setting for the next start and `recalled` reads it: engine, address and model in the work folder, the
key only in the system's deposit of secrets (`keyring`: the credential manager on Windows, Secret Service or KWallet
on Linux), which encrypts it with the person's account. A folder or a deposit that fails is a cause the setting
carries (`unread`, `unkept`), never a failure of the start.
"""
from __future__ import annotations

import json
import os
import secrets
import signal
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import closing, contextmanager, nullcontext
from pathlib import Path

MUKADE_HARNESSES = ("claude_code", "codex", "opencode", "pi", "hermes", "deepseek_harness", "antigravity")
MUKADE_EXE_FLAGS = {
    "claude_code": "--claude-exe",
    "codex": "--codex-exe",
    "opencode": "--opencode-exe",
    "pi": "--pi-exe",
    "hermes": "--hermes-exe",
    "deepseek_harness": "--dsh-exe",
    "antigravity": "--agy-exe",
}
MUKADE_EPHEMERAL = frozenset({"claude_code", "codex", "opencode", "pi"})
# The Mukade release Daodan is built and tested with: `mukade harnesses --json` says, for each harness, what
# `--no-tools` takes away (`no_tools`, from 0.1.6), Claude Code's `--no-tools` also denies the tools that read files
# (0.1.7), Vago's `vago` comes in the same release (0.1.7), and `--system-file` takes the system prompt to an endpoint's
# system role or to a harness's own, where `mukade harnesses --json` (`system`) says it goes (0.1.14). The same tag is in
# `.github/scripts/bundle-tools.mjs`, `tests/llm_gateway.py` and `tests/modal_live_llm.py`.
MUKADE_VERSION = "0.1.14"
MUKADE_PROTOCOLS = ("openai-chat", "openai-responses", "anthropic")
API_KEY_ENV = "DAODAN_MUKADE_API_KEY"
# Matches Mukade's `profile::valid_name` (`^[a-z0-9][a-z0-9_-]{0,31}$`, never `all`).
_ENDPOINT_HEAD = frozenset("abcdefghijklmnopqrstuvwxyz0123456789")
_ENDPOINT_CHARS = _ENDPOINT_HEAD | {"_", "-"}

ENGINES = ("remote", *MUKADE_HARNESSES)
TURNS = 24  # the model's turns in one task: a loop of tool calls ends there
SECONDS = 900  # one task
SERVER = "daodan"  # the name Daodan's MCP server has for a command-line engine
KEPT = ("engine", "endpoint", "base_url", "model", "protocol", "effort", "harness_exe", "harness_root", "harness_target")
STORE, DEPOSIT, ENTRY = "settings.sqlite", "daodan", "openai-api-key"  # the folder's file; the key's place in the deposit


def _outcome(state: str, text: str = "", session: str | None = None, cause: str | None = None) -> dict:
    return {"state": state, "text": text, "session": session, "cause": cause}


def _program_on_path(command: str, path_value: str) -> str | None:
    if not isinstance(command, str) or not command or command in (".", ".."):
        return None
    if os.path.basename(command) != command or os.path.splitdrive(command)[0]:
        return None
    names = (
        [command + suffix for suffix in (".exe", ".cmd", ".bat")]
        if os.name == "nt" and "." not in command
        else [command]
    )
    for entry in path_value.split(os.pathsep):
        entry = entry.strip('"')
        if not entry or not Path(entry).is_absolute():
            continue
        for candidate_name in names:
            candidate = os.path.join(entry, candidate_name)
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                return candidate
    return None


def _program(command: str) -> str | None:
    """Resolve `command` from an explicit absolute path or absolute PATH entries only (`tree_scope.program`)."""
    if not isinstance(command, str) or not command:
        return None
    if Path(command).is_absolute():
        candidates = (
            [command + suffix for suffix in (".exe", ".cmd", ".bat")]
            if os.name == "nt" and "." not in os.path.basename(command)
            else [command]
        )
        return next((path for path in candidates if os.path.isfile(path) and os.access(path, os.X_OK)), None)
    if command in (".", "..") or os.path.basename(command) != command or os.path.splitdrive(command)[0]:
        return None
    from daodan.core import tree_scope
    return tree_scope.program(command)


def tool_executable(name: str, env_var: str, environment=None) -> str | None:
    """Resolve a bundled or installed suite CLI (`vago`, `mukade`): explicit absolute env var,
    bundled `DAODAN_TOOLS_DIR` (or `<runtime>/../tools` in an isolated desktop bundle), else
    absolute `PATH` entries only. Never searches `cwd` or relative `PATH` entries."""
    env = os.environ if environment is None else environment
    override = env.get(env_var)
    if override:
        return _program(override) if Path(override).is_absolute() else None
    suffixes = (".exe", ".cmd", ".bat") if os.name == "nt" else ("",)
    roots: list[Path] = []
    tools_dir = env.get("DAODAN_TOOLS_DIR")
    if tools_dir and Path(tools_dir).is_absolute():
        roots.append(Path(tools_dir))
    if sys.flags.isolated:
        roots.append(Path(sys.executable).resolve().parent.parent / "tools")
    for root in roots:
        for suffix in suffixes:
            candidate = root / f"{name}{suffix}"
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return str(candidate)
    if environment is not None:
        return _program_on_path(name, env.get("PATH") or "")
    return _program(name)


def vago_executable(environment=None) -> str | None:
    return tool_executable("vago", "DAODAN_VAGO", environment)


def mukade_executable(environment=None) -> str | None:
    return tool_executable("mukade", "DAODAN_MUKADE", environment)


def _require_text(value, name: str, *, allow_empty: bool = True) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string")
    if "\x00" in value:
        raise ValueError(f"{name} must not contain NUL bytes")
    if not allow_empty and not value:
        raise ValueError(f"{name} must not be empty")
    return value


def _require_option_value(value, name: str, *, allow_empty: bool = True) -> str:
    text = _require_text(value, name, allow_empty=allow_empty)
    if text.startswith("-"):
        raise ValueError(f"{name} must not start with '-'")
    return text


def _check_endpoint(value) -> str:
    name = _require_text(value, "endpoint")
    if name and (
        name == "all"
        or len(name) > 32
        or name[0] not in _ENDPOINT_HEAD
        or not (set(name) <= _ENDPOINT_CHARS)
    ):
        raise ValueError("endpoint must be a Mukade profile name (lowercase letters, digits, '-' or '_', not 'all')")
    return name


def _drain(stream, chunks: list[str]) -> None:
    try:
        chunks.extend(stream)
    except (OSError, ValueError):
        pass


def _stop_process(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        try:
            from daodan.core import engine_pass
            engine_pass._terminate_tree(process.pid)
        except OSError:
            process.kill()
    else:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except OSError:
            process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            pass
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except OSError:
            if process.poll() is None:
                process.kill()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass


def _run_tool_json(
    argv: list[str],
    *,
    stdin_text: str | None = None,
    env: dict[str, str] | None = None,
    timeout: int = 120,
    cancelled=lambda: False,
    mukade_dirs: bool = False,
) -> tuple[str, int | None, dict | None, str]:
    """Run a suite CLI in an empty temporary directory and parse its JSON stdout.
    Returns `(state, returncode, payload, stderr_tail)` where `state` is `done`, `cancelled`, or `timeout`."""
    if cancelled():
        return "cancelled", None, None, ""
    stdout_chunks: list[str] = []
    stderr_chunks: list[str] = []
    child_env = dict(os.environ if env is None else env)
    needs_data = mukade_dirs and (
        not child_env.get("MUKADE_DATA_DIR") or not Path(child_env["MUKADE_DATA_DIR"]).is_absolute()
    )
    needs_intents = mukade_dirs and (
        not child_env.get("MUKADE_INTENT_DIR") or not Path(child_env["MUKADE_INTENT_DIR"]).is_absolute()
    )
    with tempfile.TemporaryDirectory(prefix="daodan-tool-", ignore_cleanup_errors=True) as empty_dir, (
        tempfile.TemporaryDirectory(prefix="daodan-mukade-", ignore_cleanup_errors=True)
        if (needs_data or needs_intents)
        else nullcontext(None)
    ) as mukade_dir:
        if needs_data and mukade_dir:
            child_env["MUKADE_DATA_DIR"] = str(Path(mukade_dir) / "data")
        if needs_intents and mukade_dir:
            child_env["MUKADE_INTENT_DIR"] = str(Path(mukade_dir) / "intents")
        popen_kwargs = {"start_new_session": True} if os.name != "nt" else {}
        process = subprocess.Popen(
            argv,
            cwd=empty_dir,
            env=child_env,
            stdin=subprocess.PIPE if stdin_text is not None else subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            **popen_kwargs,
        )
        out_thread = threading.Thread(target=_drain, args=(process.stdout, stdout_chunks), daemon=True)
        err_thread = threading.Thread(target=_drain, args=(process.stderr, stderr_chunks), daemon=True)
        out_thread.start()
        err_thread.start()
        stdin_thread = None
        if stdin_text is not None and process.stdin is not None:
            def _feed_stdin() -> None:
                try:
                    process.stdin.write(stdin_text)
                except OSError:
                    pass
                finally:
                    try:
                        process.stdin.close()
                    except OSError:
                        pass
            stdin_thread = threading.Thread(target=_feed_stdin, daemon=True)
            stdin_thread.start()
        try:
            deadline = time.monotonic() + timeout
            while process.poll() is None:
                if cancelled():
                    _stop_process(process)
                    out_thread.join(2)
                    err_thread.join(2)
                    if stdin_thread is not None:
                        stdin_thread.join(2)
                    return "cancelled", None, None, "".join(stderr_chunks)[-600:].strip()
                if time.monotonic() >= deadline:
                    _stop_process(process)
                    out_thread.join(2)
                    err_thread.join(2)
                    if stdin_thread is not None:
                        stdin_thread.join(2)
                    return "timeout", None, None, "".join(stderr_chunks)[-600:].strip()
                time.sleep(0.05)
            code = process.wait()
            out_thread.join(2)
            err_thread.join(2)
            if stdin_thread is not None:
                stdin_thread.join(2)
        finally:
            if process.poll() is None:
                _stop_process(process)
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    try:
                        stream.close()
                    except OSError:
                        pass
    raw_out = "".join(stdout_chunks).strip()
    raw_err = "".join(stderr_chunks)[-600:].strip()
    try:
        parsed = json.loads(raw_out) if raw_out else None
    except ValueError:
        parsed = None
    return "done", code, parsed if isinstance(parsed, dict) else None, raw_err


def _ask_outcome(state: str, code: int | None, payload: dict | None, stderr: str, seconds: int, say) -> dict:
    if state == "cancelled":
        return _outcome("cancelled")
    if state == "timeout":
        return _outcome("failed", cause=f"mukade timed out after {seconds}s")
    if payload and payload.get("schema") == "mukade.ask/1":
        if payload.get("ok") and code == 0:
            raw_text = payload.get("text")
            if raw_text is not None and not isinstance(raw_text, str):
                return _outcome("failed", cause="mukade returned non-string text")
            for call in payload.get("tool_calls") or ():
                if isinstance(call, dict) and isinstance(call.get("name"), str):
                    is_error = bool(call.get("is_error"))
                    if is_error:
                        err_detail = call.get("error") or call.get("result") or call.get("output")
                        if isinstance(err_detail, dict):
                            err_detail = json.dumps(err_detail, ensure_ascii=False)
                        status = err_detail if isinstance(err_detail, str) and err_detail else "error"
                    else:
                        status = f"{call.get('duration_ms', 0)}ms"
                    say("tool", name=call["name"], arguments="", answer=status, is_error=is_error)
            text = raw_text or ""
            if text:
                say("text", text=text)
            outcome = _outcome("done", text, payload.get("session_id"))
            # A complete-looking JSON prefix cannot authorize a UI action if Mukade cut the answer.
            if payload.get("truncated"):
                outcome["truncated"] = True
            return outcome
        err = (payload.get("error") or {}).get("message") if isinstance(payload.get("error"), dict) else None
        return _outcome("failed", cause=err or stderr or f"mukade exited with code {code}")
    return _outcome("failed", cause=stderr or f"mukade exited with code {code}")


def _is_daodan_mcp(command, args: list[str]) -> bool:
    if isinstance(command, str) and Path(command).stem.lower() == "daodan" and "mcp" in args:
        return True
    for i, word in enumerate(args):
        if word == "daodan.core.mcp_server":
            return True
        if word == "daodan" and i + 1 < len(args) and args[i + 1] == "mcp":
            return True
    return False


def _has_allow_tools_flag(args: list[str]) -> bool:
    return any(isinstance(word, str) and (word == "--allow-tools" or word.startswith("--allow-tools=")) for word in args)


def _mcp_entry(task: dict) -> tuple[dict, bool, bool]:
    """Build a Mukade-compatible MCP server entry from `task["mcp"]`, appending server-side
    `--allow-tools` when starting Daodan's own MCP server. Returns `(entry, is_daodan, has_allow_flag)`."""
    raw = task["mcp"]
    entry = {
        key: value for key, value in raw.items()
        if key in ("type", "url", "bearer_env", "headers_env", "headers", "command", "args", "env", "cwd")
    }
    allowed = _allowed(task)
    args = list(entry.get("args") or ())
    is_daodan = "command" in entry and _is_daodan_mcp(entry.get("command"), args)
    has_allow_flag = _has_allow_tools_flag(args)
    if allowed and is_daodan and not has_allow_flag:
        entry["args"] = [*args, "--allow-tools", ",".join(allowed)]
        has_allow_flag = True
    elif "args" in entry:
        entry["args"] = args
    return entry, is_daodan, has_allow_flag


def discover_harnesses(environment=None, timeout: int = 60) -> dict:
    """List local coding-agent installations through Vago CLI (`vago list --json`, `vago.installations/1`)."""
    vago = vago_executable(environment)
    if vago is None:
        return {"available": False, "vago": None, "installations": [], "error": "vago is not installed"}
    child_env = dict(os.environ if environment is None else environment)
    try:
        state, code, payload, stderr = _run_tool_json([vago, "list", "--json"], env=child_env, timeout=timeout)
    except OSError as error:
        return {"available": False, "vago": vago, "installations": [], "error": f"vago failed to start: {error}"}
    if state != "done":
        return {"available": True, "vago": vago, "installations": [], "error": f"vago list {state}"}
    if not payload or payload.get("schema") != "vago.installations/1":
        detail = stderr or f"vago exited with code {code}"
        return {"available": True, "vago": vago, "installations": [], "error": detail}
    installations: list[dict] = []
    for rec in payload.get("installations") or ():
        if not isinstance(rec, dict) or not isinstance(rec.get("harness"), str):
            continue
        exe_path = (rec.get("executable") or {}).get("path") if isinstance(rec.get("executable"), dict) else None
        home_path = (rec.get("home") or {}).get("path") if isinstance(rec.get("home"), dict) else None
        kind = rec.get("kind") or "system"
        folder_path = rec.get("folder") if isinstance(rec.get("folder"), str) and rec.get("folder") else None
        root_path = folder_path if kind == "portable" and folder_path else home_path
        harness = rec["harness"]
        bundled = bool(rec.get("bundled"))
        status = rec.get("status") or "unknown"
        installations.append({
            "target": rec.get("target") or "",
            "harness": harness,
            "display": rec.get("display") or harness,
            "name": rec.get("name") or harness,
            "kind": kind,
            "bundled": bundled,
            "status": status,
            "active": bool(rec.get("active")),
            "version": rec.get("version"),
            "executable": exe_path,
            "home": root_path,
            "selectable": (
                not bundled
                and bool(exe_path)
                and status in ("ok", "shadowed", "running")
                and harness in MUKADE_HARNESSES
            ),
        })
    return {"available": True, "vago": vago, "installations": installations, "error": None}


def list_models(
    harness: str,
    *,
    endpoint: str = "",
    base_url: str = "",
    protocol: str = "openai-chat",
    api_key: str = "",
    exe: str = "",
    root: str = "",
    offline: bool = False,
    environment=None,
    timeout: int = 120,
) -> dict:
    """List usable models for a local harness or remote API endpoint via Mukade CLI (`mukade models --json`)."""
    try:
        harness = _require_text(harness, "harness", allow_empty=False)
        endpoint = _check_endpoint(endpoint)
        base_url = _require_text(base_url, "base_url")
        protocol = _require_text(protocol, "protocol")
        api_key = _require_text(api_key, "api_key")
        exe = _require_text(exe, "harness executable")
        root = _require_text(root, "harness root")
    except ValueError as error:
        return {"ok": False, "harness": harness if isinstance(harness, str) else "", "source": None,
                "note": None, "models": [], "error": str(error)}
    child_env = dict(os.environ if environment is None else environment)
    child_env.pop(API_KEY_ENV, None)
    if harness == "remote":
        if endpoint:
            if base_url or api_key:
                return {"ok": False, "harness": "remote", "source": None, "note": None, "models": [],
                        "error": "endpoint profile cannot be combined with base_url or api_key"}
            argv_rest = ["models", "remote", "--json", "--timeout", str(timeout), "--endpoint", endpoint]
        else:
            selected_protocol = protocol or "openai-chat"
            if selected_protocol not in MUKADE_PROTOCOLS:
                return {"ok": False, "harness": "remote", "source": None, "note": None, "models": [],
                        "error": f"unsupported protocol: {selected_protocol}"}
            if not base_url.startswith(("https://", "http://")):
                return {"ok": False, "harness": "remote", "source": None, "note": None, "models": [],
                        "error": "the endpoint needs an http(s) address"}
            from daodan.core import network_guard
            try:
                network_guard.validate_url(base_url, allow_http=True, allow_local=True)
            except ValueError as error:
                return {"ok": False, "harness": "remote", "source": None, "note": None, "models": [],
                        "error": str(error)}
            argv_rest = ["models", "remote", "--json", "--timeout", str(timeout),
                         "--base-url", base_url, "--protocol", selected_protocol]
            if api_key:
                child_env[API_KEY_ENV] = api_key
                argv_rest += ["--key-env", API_KEY_ENV]
        target_name = "remote"
    else:
        if endpoint:
            return {"ok": False, "harness": harness, "source": None, "note": None, "models": [],
                    "error": "endpoint is only valid for remote engines"}
        target_name = harness
        if target_name not in MUKADE_HARNESSES:
            return {"ok": False, "harness": harness, "source": None, "note": None, "models": [],
                    "error": f"unknown harness: {harness}"}
        if exe and not Path(exe).is_absolute():
            return {"ok": False, "harness": target_name, "source": None, "note": None, "models": [],
                    "error": "harness executable must be an absolute path"}
        if root and not Path(root).is_absolute():
            return {"ok": False, "harness": target_name, "source": None, "note": None, "models": [],
                    "error": "harness root must be an absolute path"}
        argv_rest = ["models", target_name, "--json", "--timeout", str(timeout)]
        if offline:
            argv_rest.append("--offline")
        if root and target_name != "antigravity":
            argv_rest += ["--root", root]
        if exe and target_name in MUKADE_EXE_FLAGS:
            argv_rest += [MUKADE_EXE_FLAGS[target_name], exe]
    mukade = mukade_executable(environment)
    if mukade is None:
        return {"ok": False, "harness": target_name, "source": None, "note": None, "models": [],
                "error": "mukade is not installed"}
    argv = [mukade, *argv_rest]
    try:
        state, code, payload, stderr = _run_tool_json(argv, env=child_env, timeout=timeout + 10, mukade_dirs=True)
    except OSError as error:
        return {"ok": False, "harness": target_name, "source": None, "note": None, "models": [],
                "error": f"mukade failed to start: {error}"}
    if state != "done":
        return {"ok": False, "harness": target_name, "source": None, "note": None, "models": [],
                "error": f"mukade models {state}"}
    if not payload or payload.get("schema") != "mukade.models/1":
        return {"ok": False, "harness": target_name, "source": None, "note": None, "models": [],
                "error": stderr or f"mukade models ended with code {code}"}
    entries = payload.get("harnesses") or ()
    entry = entries[0] if entries and isinstance(entries[0], dict) else {}
    if not entry.get("ok"):
        err = (entry.get("error") or {}).get("message") if isinstance(entry.get("error"), dict) else None
        return {"ok": False, "harness": target_name, "source": entry.get("source"), "note": entry.get("note"),
                "models": [], "error": err or stderr or f"mukade models failed (code {code})"}
    models = [
        {
            "spec": item["spec"],
            "id": item.get("id"),
            "provider": item.get("provider"),
            "name": item.get("name"),
            "efforts": list(item.get("efforts") or ()),
            "default_effort": item.get("default_effort"),
            "hidden": bool(item.get("hidden")),
        }
        for item in entry.get("models") or ()
        if isinstance(item, dict) and isinstance(item.get("spec"), str)
    ]
    return {"ok": True, "harness": target_name, "source": entry.get("source"), "note": entry.get("note"),
            "models": models, "error": None}


_NO_TOOLS: dict[tuple[str, str], dict] = {}  # Mukade's `no_tools` of a harness, by (mukade, harness), once read


def no_tools(mukade: str, harness: str, environment=None, cancelled=lambda: False) -> dict | None:
    """What `mukade ask <harness> --no-tools` takes away, in Mukade's words (`mukade harnesses <harness> --json`, its
    `no_tools`: `supported`, then `partial` and `how`, with `remaining` where tools stay, or `reason`), read once for
    each Mukade and harness. None where this Mukade does not say, or does not say where a system prompt goes (`system`,
    from the release that takes `--system-file`): one before `MUKADE_VERSION`; or where it did not answer."""
    key = (mukade, harness)
    if key not in _NO_TOOLS:
        try:
            state, code, payload, _stderr = _run_tool_json([mukade, "harnesses", harness, "--json"], env=environment,
                                                           timeout=30, cancelled=cancelled, mukade_dirs=True)
        except OSError:
            return None
        rows = payload.get("harnesses") if (state == "done" and code == 0 and isinstance(payload, dict)
                                            and payload.get("schema") == "mukade.harnesses/1") else None
        row = next((row for row in rows or () if isinstance(row, dict) and row.get("harness") == harness), {})
        said = row.get("no_tools")
        if not isinstance(said, dict) or not isinstance(row.get("system"), dict):
            return None
        _NO_TOOLS[key] = said
    return _NO_TOOLS[key]


@contextmanager
def _system_file(system: str):
    """Mukade's `--system-file` for a system prompt, in a folder of its own that goes when the call ends: Mukade sends
    it in the endpoint's system role, or with a harness's own switch, or ahead of the prompt where a harness has none
    (`mukade harnesses --json`, `system`); for Hermes and DeepSeek Harness it takes the place of the profile's own
    persona for that run. A file, never argv, which caps a command's length and reads a leading `-` as an option;
    written byte for byte (`newline=""`), so a Windows run sends the same text. Nothing without one."""
    if not system:
        yield []
        return
    with tempfile.TemporaryDirectory(prefix="daodan-system-", ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "system.txt"
        path.write_text(system, encoding="utf-8", newline="")
        yield ["--system-file", str(path)]


class MukadeHarness:
    """Ask the selected local harness through Mukade, with or without Daodan's MCP tools."""
    DECODES = False

    def __init__(
        self,
        harness: str,
        *,
        model: str = "",
        effort: str = "",
        provider: str = "",
        exe: str = "",
        root: str = "",
        seconds: int = SECONDS,
        environment=None,
    ):
        harness = _require_text(harness, "harness", allow_empty=False)
        model = _require_option_value(model, "model")
        effort = _require_option_value(effort, "effort")
        provider = _require_option_value(provider, "provider")
        exe = _require_text(exe, "harness executable")
        root = _require_text(root, "harness root")
        if harness not in MUKADE_HARNESSES:
            raise ValueError(f"unsupported Mukade harness: {harness!r}")
        if exe and not Path(exe).is_absolute():
            raise ValueError("harness executable must be an absolute path")
        if root and not Path(root).is_absolute():
            raise ValueError("harness root must be an absolute path")
        self.NAME = harness
        self.mukade_harness = harness
        self.model = model
        self.effort = effort
        self.provider = provider
        self.exe = exe
        self.root = root
        self.seconds = seconds
        self.environment = environment

    def run(self, task: dict, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
        if task.get("tools") and not task.get("mcp"):
            return _outcome("failed", cause="tools require an MCP server (task['mcp'])")
        mukade = mukade_executable(self.environment)
        if mukade is None:
            return _outcome("failed", cause="mukade is not installed")
        harness = self.mukade_harness
        said = no_tools(mukade, harness, self.environment, cancelled)
        if cancelled():
            return _outcome("cancelled")
        if said is None:
            return _outcome("failed", cause=f"mukade does not say whether {harness} can run with no tool and where a "
                                            f"system prompt goes (`mukade harnesses --json`, `no_tools` and `system`): "
                                            f"Mukade {MUKADE_VERSION} or later is needed")
        if said.get("supported") is not True:
            return _outcome("failed", cause=f"{harness} cannot run without its tools: {said.get('reason')}")
        # Codex keeps model-provided tools in a read-only sandbox. Its selection is explicit.
        partial = said.get("partial")
        if partial is not False and not (harness == "codex" and partial is True):
            return _outcome("failed", cause=f"{harness} cannot confirm full tool isolation ({said.get('remaining')})")
        has_mcp = bool(task.get("mcp"))
        mcp_entry: dict | None = None
        if has_mcp:
            if not isinstance(task["mcp"], dict) or not isinstance(task["mcp"].get("command"), str):
                return _outcome("failed", cause="local harness MCP requires a stdio server dict with 'command'")
            entry, is_daodan, has_allow_flag = _mcp_entry(task)
            if harness == "codex" and not is_daodan:
                return _outcome("failed", cause="Codex MCP requires Daodan's server")
            if is_daodan and not _allowed(task) and not has_allow_flag:
                # Fail closed: none named, none allowed (matches MukadeRemote).
                has_mcp = False
            else:
                mcp_entry = entry
        given_cwd = task.get("cwd")
        with (nullcontext(given_cwd) if given_cwd
              else tempfile.TemporaryDirectory(prefix="daodan-engine-", ignore_cleanup_errors=True)) as raw_folder, \
                _system_file(task.get("system") or "") as system_args:
            folder = Path(raw_folder).resolve()
            argv = [mukade, "ask", self.mukade_harness, "-", "--json",
                    "--timeout", str(self.seconds), "--cwd", str(folder)]
            if self.mukade_harness in MUKADE_EPHEMERAL:
                argv.append("--ephemeral")
            if self.model:
                argv += ["--model", self.model]
            if self.provider:
                argv += ["--provider", self.provider]
            if self.effort:
                argv += ["--effort", self.effort]
            if self.root and self.mukade_harness != "antigravity":
                argv += ["--root", self.root]
            if self.exe and self.mukade_harness in MUKADE_EXE_FLAGS:
                argv += [MUKADE_EXE_FLAGS[self.mukade_harness], self.exe]
            argv += system_args
            with (tempfile.TemporaryDirectory(prefix="daodan-mcp-", ignore_cleanup_errors=True)
                  if has_mcp and self.mukade_harness == "claude_code"
                  else nullcontext(None)) as mcp_dir:
                if has_mcp and mcp_entry is not None:
                    # shortcut: Mukade's --mcp is for remote calls, use the harness flags until it supports local MCP.
                    if self.mukade_harness == "claude_code":
                        config = Path(mcp_dir) / f"mcp-{secrets.token_hex(4)}.json"
                        config.write_text(json.dumps({"mcpServers": {SERVER: mcp_entry}}), encoding="utf-8")
                        extra = ["--strict-mcp-config", "--mcp-config", str(config)]
                        if _allowed(task):
                            extra += ["--allowedTools", ",".join(f"mcp__{SERVER}__{name}" for name in _allowed(task))]
                        extra += ["--tools", ""]
                        argv += ["--", *extra]
                    elif self.mukade_harness == "codex":
                        argv += [
                            "--", "--ignore-user-config", "--sandbox", "read-only",
                            "--disable", "shell_tool", "--disable", "unified_exec",
                            "--disable", "multi_agent", "--disable", "plugins", "--disable", "apps",
                            "-c", 'web_search="disabled"',
                            "-c", f"mcp_servers.{SERVER}.command={json.dumps(mcp_entry['command'])}",
                            "-c", f"mcp_servers.{SERVER}.args={json.dumps(mcp_entry.get('args') or [])}",
                            "-c", f"mcp_servers.{SERVER}.enabled_tools={json.dumps(_allowed(task))}",
                        ]
                    else:
                        return _outcome("failed", cause=f"{self.mukade_harness} does not support isolated Daodan MCP tools yet")
                else:
                    # For Codex this also selects the read-only sandbox and disables configured MCP servers.
                    argv.append("--no-tools")
                prompt = task["prompt"]
                child_env = dict(os.environ if self.environment is None else self.environment)
                try:
                    state, code, payload, stderr = _run_tool_json(
                        argv, stdin_text=prompt, env=child_env, timeout=self.seconds + 15,
                        cancelled=cancelled, mukade_dirs=True,
                    )
                except OSError as error:
                    return _outcome("failed", cause=f"mukade failed to start: {error}")
            return _ask_outcome(state, code, payload, stderr, self.seconds, say)


HTTP_ANSWER = "the provider answered HTTP "  # Mukade's fixed words before the status: a prefix, no grammar


def _remote_retry_cause(state: str, payload: dict | None, transient: bool) -> str | None:
    if state == "timeout":
        return "timeout"
    if state != "done" or not payload or payload.get("schema") != "mukade.ask/1" or payload.get("ok") is not False:
        return None
    error = payload.get("error")
    if not isinstance(error, dict):
        return None
    if error.get("kind") == "timeout":
        return "timeout"
    if transient and error.get("kind") == "failed":
        # Mukade ask/1 encodes HTTP and transport failures in the provider's fixed display strings.
        message = error.get("message")
        if isinstance(message, str):
            status = message.removeprefix(HTTP_ANSWER)
            if status != message and (status in ("408", "409", "429") or (
                    len(status) == 3 and status[0] == "5" and status.isascii() and status.isdigit())):
                return f"http_{status}"
            if message in ("the provider could not be reached (connection failed)",
                           "the provider could not be reached (request failed)"):
                return "transport_error"
    return None


def _wait_for_remote_retry(seconds: float, cancelled) -> bool:
    deadline = time.monotonic() + seconds
    while not cancelled():
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return True
        time.sleep(min(remaining, 0.2))
    return False


class MukadeRemote:
    """Ask any OpenAI-compatible or Anthropic HTTP endpoint (remote or local, including Ollama and `llama-server`)
    through Mukade CLI (`mukade ask remote --json`), either ad-hoc (`base_url` + `model`) or via a named Mukade
    endpoint profile (`endpoint` in `<MUKADE_DATA_DIR>/endpoints.json`), supporting `--schema` and `--mcp`."""
    NAME = "remote"
    DECODES = True

    def __init__(
        self,
        base_url: str = "",
        model: str = "",
        *,
        endpoint: str = "",
        protocol: str = "openai-chat",
        api_key: str | None = None,
        effort: str = "",
        seconds: int = SECONDS,
        environment=None,
    ):
        endpoint = _check_endpoint(endpoint)
        effort = _require_option_value(effort, "effort")
        if api_key is not None:
            api_key = _require_text(api_key, "api_key")
        if endpoint:
            base_url = _require_text(base_url, "base_url")
            model = _require_option_value(model, "model")
            if base_url:
                raise ValueError("endpoint profile cannot be combined with base_url")
            if api_key:
                raise ValueError("endpoint profile reads its key from key_env in endpoints.json; do not pass api_key")
            self.endpoint = endpoint
            self.base_url = ""
            self.model = model
            self.protocol = ""
            self.api_key = None
        else:
            base_url = _require_text(base_url, "base_url", allow_empty=False)
            model = _require_option_value(model, "model", allow_empty=False)
            selected_protocol = _require_text(protocol or "openai-chat", "protocol", allow_empty=False)
            if not base_url.startswith(("https://", "http://")):
                raise ValueError("the endpoint needs an http(s) address and a model")
            if selected_protocol not in MUKADE_PROTOCOLS:
                raise ValueError(f"unsupported protocol: {selected_protocol!r}")
            from daodan.core import network_guard
            network_guard.validate_url(base_url, allow_http=True, allow_local=True)
            self.endpoint = ""
            self.base_url = base_url.rstrip("/")
            self.model = model
            self.protocol = selected_protocol
            self.api_key = api_key or None
        self.effort = effort
        self.seconds = seconds
        self.environment = environment

    def run(self, task: dict, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
        if task.get("tools") and not task.get("mcp"):
            return _outcome("failed", cause="tools require an MCP server (task['mcp'])")
        mukade = mukade_executable(self.environment)
        if mukade is None:
            return _outcome("failed", cause="mukade is not installed")
        has_mcp = bool(task.get("mcp"))
        mcp_payload: dict | str | None = None
        if has_mcp:
            raw_mcp = task["mcp"]
            if isinstance(raw_mcp, str):
                if "\x00" in raw_mcp or not raw_mcp.startswith(("https://", "http://")):
                    return _outcome("failed", cause="string task['mcp'] must be an http(s) URL")
                from daodan.core import network_guard
                try:
                    network_guard.validate_url(raw_mcp, allow_http=True, allow_local=True)
                except ValueError as error:
                    return _outcome("failed", cause=f"invalid MCP URL: {error}")
                if _allowed(task):
                    return _outcome("failed", cause="cannot enforce task['tools'] allowlist on HTTP MCP URL")
                mcp_payload = raw_mcp
            elif isinstance(raw_mcp, dict):
                entry, is_daodan, has_allow_flag = _mcp_entry(task)
                if is_daodan and not _allowed(task) and not has_allow_flag:
                    # Fail closed: none named, none allowed.
                    has_mcp = False
                elif _allowed(task) and not is_daodan:
                    return _outcome("failed", cause="cannot enforce task['tools'] allowlist on non-Daodan MCP server")
                else:
                    mcp_payload = entry
            else:
                return _outcome("failed", cause="task['mcp'] must be a server dict or http(s) URL")
        has_schema = isinstance(task.get("schema"), dict) and bool(task["schema"])
        schema_name = task.get("schema_name") or "answer"
        if has_schema:
            try:
                schema_name = _require_option_value(schema_name, "schema_name", allow_empty=False)
            except ValueError as error:
                return _outcome("failed", cause=str(error))
        argv = [
            mukade, "ask", "remote", "-", "--json", "--ephemeral",
            "--timeout", str(self.seconds),
        ]
        if self.endpoint:
            argv += ["--endpoint", self.endpoint]
            if self.model:
                argv += ["--model", self.model]
        else:
            argv += ["--base-url", self.base_url, "--protocol", self.protocol, "--model", self.model]
        if not has_mcp:
            argv.append("--no-tools")
        if self.effort:
            argv += ["--effort", self.effort]
        child_env = dict(os.environ if self.environment is None else self.environment)
        child_env.pop(API_KEY_ENV, None)
        if self.api_key:
            child_env[API_KEY_ENV] = self.api_key
            argv += ["--key-env", API_KEY_ENV]
        prompt = task["prompt"]
        with (tempfile.TemporaryDirectory(prefix="daodan-remote-", ignore_cleanup_errors=True)
              if (has_mcp or has_schema)
              else nullcontext(None)) as cfg_dir, _system_file(task.get("system") or "") as system_args:
            argv += system_args
            if has_mcp:
                if isinstance(mcp_payload, str):
                    argv += ["--mcp", mcp_payload, "--max-tool-rounds", str(TURNS)]
                elif isinstance(mcp_payload, dict):
                    mcp_path = Path(cfg_dir) / f"mcp-{secrets.token_hex(4)}.json"
                    mcp_path.write_text(json.dumps({"mcpServers": {SERVER: mcp_payload}}, ensure_ascii=False), encoding="utf-8")
                    argv += ["--mcp", str(mcp_path), "--max-tool-rounds", str(TURNS)]
            if has_schema:
                schema_path = Path(cfg_dir) / f"schema-{secrets.token_hex(4)}.json"
                schema_path.write_text(json.dumps(task["schema"], ensure_ascii=False), encoding="utf-8")
                argv += ["--schema", str(schema_path), "--schema-name", schema_name]
            try:
                transient = task.get("retry_on_transient") is True
                attempts = 2 if (transient or task.get("retry_on_timeout") is True) and not task.get("mcp") else 1
                for attempt in range(1, attempts + 1):
                    state, code, payload, stderr = _run_tool_json(
                        argv, stdin_text=prompt, env=child_env, timeout=self.seconds + 15,
                        cancelled=cancelled, mukade_dirs=True,
                    )
                    cause = _remote_retry_cause(state, payload, transient) if attempts > 1 else None
                    if cause is None or attempt == attempts:
                        break
                    if cancelled():
                        return _outcome("cancelled")
                    delay = 2 + secrets.randbelow(4)
                    if not _wait_for_remote_retry(delay, cancelled):
                        return _outcome("cancelled")
                    say("retry", attempt=attempt + 1, cause=cause, wait_seconds=delay)
            except OSError as error:
                return _outcome("failed", cause=f"mukade failed to start: {error}")
        outcome = _ask_outcome(state, code, payload, stderr, self.seconds, say)
        # the retry ended on a cause a retry is for, as the first attempt did: the provider is down, not this call
        return {**outcome, "unreachable": True} if cause is not None else outcome


def _allowed(task: dict) -> list[str]:
    """The tools of Daodan's MCP server an engine may call: only the names of the task's `tools`,
    never the whole server (which also indexes, runs commands, starts and stops runs)."""
    return [tool["name"] for tool in task.get("tools") or ()]


def _asked(environment) -> dict:
    """What Daodan's variables of the environment name, without what they leave out."""
    asked = {
        "engine": environment.get("DAODAN_ENGINE"),
        "endpoint": environment.get("DAODAN_API_ENDPOINT"),
        "base_url": environment.get("DAODAN_API_BASE_URL"),
        "model": environment.get("DAODAN_API_MODEL"),
        "protocol": environment.get("DAODAN_API_PROTOCOL"),
        "api_key": environment.get("DAODAN_API_KEY"),
    }
    return {name: value for name, value in asked.items() if value}


def setting(environment=os.environ, saved: dict | None = None) -> dict:
    """The engine to use, `{engine, endpoint, base_url, model, protocol, effort, harness_exe, harness_root,
    harness_target, api_key}`, each part from the first that has it: Daodan's variables of the environment, `saved`,
    the general `OPENAI_API_KEY` (`general_key`: for OpenAI's own address alone), the defaults. None is written."""
    asked = _asked(environment)
    saved_clean = {name: value for name, value in (saved or {}).items() if name == "engine" or value is not None}
    if "endpoint" in asked and "base_url" not in asked:
        saved_clean["base_url"] = ""
        saved_clean.pop("api_key", None)
    elif "base_url" in asked and "endpoint" not in asked:
        saved_clean["endpoint"] = ""
    given = {**saved_clean, **asked}
    default_base = "" if given.get("endpoint") else "https://api.openai.com/v1"
    found = {
        "engine": None, "endpoint": "", "base_url": default_base, "model": "", "protocol": "openai-chat",
        "effort": "", "harness_exe": "", "harness_root": "", "harness_target": "", "api_key": "", **given,
    }
    if found["endpoint"]:
        found["api_key"] = ""
    elif "api_key" not in given:
        found["api_key"] = general_key(environment, found["base_url"])
    return found


def general_key(environment, base_url) -> str:
    """The general `OPENAI_API_KEY` of the environment where `base_url` is OpenAI's own origin, else none: it is
    the person's key for OpenAI, and an address of anyone else that has no key of its own must not receive it."""
    from daodan.core import network_guard  # here, not above: running an engine needs no guard
    own = isinstance(base_url, str) and network_guard.url_origin(base_url) == ("https", "api.openai.com")
    return (environment.get("OPENAI_API_KEY") or "") if own else ""


def recalled(folder: Path, environment=os.environ) -> dict:
    """The setting of a start: `setting` over what `kept` wrote in `folder` and the key the system's deposit holds.
    `unread` is why the folder's file was not read, `unkept` why the deposit was not, each None when it was."""
    import keyring  # here, not above: running an engine needs no deposit
    saved, unread, unkept = {}, None, None
    if (folder / STORE).is_file():
        try:
            with closing(sqlite3.connect(folder / STORE)) as db:
                saved = {
                    name: value for name, value in db.execute("SELECT name, value FROM setting")
                    if name in KEPT and (name == "engine" or value is not None)
                }
        except sqlite3.Error as error:
            unread = f"the saved engine is not read ({error}): saving one replaces it"
    if saved.get("engine") not in (None, *ENGINES):
        saved["engine"] = None
    try:
        key = keyring.get_password(DEPOSIT, ENTRY)
    except Exception as error:  # noqa: BLE001 a deposit raises its system's own errors, not only keyring's
        key, unkept = None, f"the system's deposit of secrets is not read ({type(error).__name__})"
    return {**setting(environment, {**saved, **({"api_key": key} if key else {})}), "unread": unread, "unkept": unkept}


def kept(chosen: dict, folder: Path, key: str | None = None) -> str | None:
    """Keep `chosen` for the next start: engine, address and model in `folder`, written whole beside the file kept
    and put in its place, so a file that cannot be read is replaced. `key` is the key the person gave, empty to
    forget the one kept, None to leave it: the system's deposit takes it, and the answer is why it did not, else
    None. A folder that cannot be written is an OSError, and nothing is kept."""
    import keyring
    import keyring.errors
    fresh = folder / f"{STORE}.new"
    try:
        fresh.unlink(missing_ok=True)
        with closing(sqlite3.connect(fresh)) as db, db:
            db.execute("CREATE TABLE setting (name TEXT PRIMARY KEY, value TEXT)")
            defaults = {"engine": None, "protocol": "openai-chat"}
            db.executemany(
                "INSERT INTO setting VALUES (?, ?)",
                [(name, chosen.get(name) if name == "engine" else (chosen.get(name) or defaults.get(name, ""))) for name in KEPT],
            )
        os.replace(fresh, folder / STORE)
    except sqlite3.Error as error:
        raise OSError(f"the engine is not kept in {folder}: {error}") from error
    if key is None:
        return None
    try:
        try:  # first, so a key replaced leaves no copy: the Windows deposit keeps the old one under a second name
            keyring.delete_password(DEPOSIT, ENTRY)
        except keyring.errors.PasswordDeleteError:
            pass  # none was kept
        if key:
            keyring.set_password(DEPOSIT, ENTRY, key)
    except Exception as error:  # noqa: BLE001 as in `recalled`
        return f"the system's deposit of secrets did not {'take' if key else 'forget'} the key ({type(error).__name__})"
    return None


def described(chosen: dict, environment=None) -> dict:
    """A setting as it may be shown: the key is said `set` or `missing`, never itself; `unkept` is why what the
    person saved is not all kept (a file not read, a key that is in this process only), None when it is."""
    return {
        "engine": chosen.get("engine"),
        "endpoint": chosen.get("endpoint") or "",
        "base_url": chosen.get("base_url"),
        "model": chosen.get("model"),
        "protocol": chosen.get("protocol") or "openai-chat",
        "effort": chosen.get("effort") or "",
        "harness_exe": chosen.get("harness_exe") or "",
        "harness_root": chosen.get("harness_root") or "",
        "harness_target": chosen.get("harness_target") or "",
        "api_key": "set" if chosen.get("api_key") else "missing",
        "unkept": "; ".join(filter(None, (chosen.get("unread"), chosen.get("unkept")))) or None,
        "engines": list(ENGINES),
        "protocols": list(MUKADE_PROTOCOLS),
        "vago": vago_executable(environment) is not None,
        "mukade": mukade_executable(environment) is not None,
    }


def configured(chosen: dict, environment=None):
    """The engine of a setting; a setting that names none, or lacks what its engine needs, is refused.
    `remote` uses `MukadeRemote` (including local OpenAI-compatible servers such as Ollama and `llama-server`);
    every harness in `MUKADE_HARNESSES` uses `MukadeHarness`."""
    engine_name = chosen.get("engine")
    if engine_name == "remote":
        endpoint = chosen.get("endpoint") or ""
        if endpoint:
            if chosen.get("api_key_env"):
                raise ValueError("endpoint profile reads its key from key_env in endpoints.json; omit api_key_env")
            return MukadeRemote(
                chosen.get("base_url") or "",
                chosen.get("model") or "",
                endpoint=endpoint,
                effort=chosen.get("effort") or "",
                environment=environment,
            )
        return MukadeRemote(
            chosen.get("base_url") or "",
            chosen.get("model") or "",
            protocol=chosen.get("protocol") or "openai-chat",
            api_key=chosen.get("api_key"),
            effort=chosen.get("effort") or "",
            environment=environment,
        )
    if engine_name in MUKADE_HARNESSES:
        return MukadeHarness(
            engine_name,
            model=chosen.get("model") or "",
            effort=chosen.get("effort") or "",
            provider=chosen.get("provider") or "",
            exe=chosen.get("harness_exe") or "",
            root=chosen.get("harness_root") or "",
            environment=environment,
        )
    raise ValueError(f"no engine is chosen: one of {', '.join(ENGINES)}")


def probe(engine, folder: Path, seconds: int = 120) -> dict:
    """Whether `engine` answers through Mukade (`--ephemeral --no-tools`): `{engine, reachable, tools, detail}`."""
    if isinstance(engine, (MukadeRemote, MukadeHarness)) and mukade_executable(engine.environment) is None:
        return {"engine": engine.NAME, "reachable": False, "tools": None, "detail": "mukade is not installed"}
    word = secrets.token_hex(4)
    previous_seconds = getattr(engine, "seconds", None)
    engine.seconds = seconds
    prompt = f"Answer with this word and nothing else: {word}"
    try:
        outcome = engine.run({"prompt": prompt, "tools": [], "cwd": str(folder)})
    finally:
        if previous_seconds is not None:
            engine.seconds = previous_seconds
    reachable = outcome["state"] == "done" and word in outcome["text"]
    tools_ok: bool | None = None
    detail = outcome["cause"] or ("" if reachable else f"the answer was not the word: {outcome['text'][:200]}")
    if reachable and isinstance(engine, MukadeHarness) and engine.mukade_harness not in ("claude_code", "codex"):
        tools_ok = False
        detail = f"{engine.mukade_harness} does not support isolated Daodan MCP tools yet"
    return {"engine": engine.NAME, "reachable": reachable, "tools": tools_ok, "detail": detail}
