"""The engines the app and the black boxes (`boxes`) give a task of reasoning to: one small contract across
OpenAI-compatible, Mukade (local harnesses and remote endpoints), legacy CLI, command and MCP adapters.

    engine.run(task, say, cancelled) -> {"state": "done" | "failed" | "cancelled", "text", "session", "cause"}

`task` is `{"prompt", "system"?, "tools"?, "mcp"?, "cwd"?, "schema"?}`. `tools` are functions of this
process, each `{"name", "description", "parameters" (a JSON Schema), "call"}`, for an engine that is asked over an
API and has none of its own. `mcp` is how to start Daodan's MCP server for the project, `{"command", "args"}`, for an
engine that is a command line and reaches Daodan as any MCP client does, allowed only the server's tools that `tools`
names (`_allowed`). An adapter uses the one it can and never pretends the other. `schema` is the JSON Schema the
answer's text must be (an endpoint decodes to it). `say(kind, **data)` is told what happens while it happens: `text` (a piece
of the answer), `tool` (a tool asked for, its arguments and what it answered), `log`. `cancelled()` is asked between
steps; a run it stops is
`cancelled` and its process is ended before the call returns.

- `OpenAICompatible`: an endpoint that speaks Chat Completions (`<base_url>/chat/completions`), streamed, with
  tool calls; this adapter holds the loop of model, tools and answers. The key travels only in the request header.
- `MukadeHarness`, `MukadeRemote`: local coding-agent harnesses and remote OpenAI-compatible/Anthropic endpoints
  invoked through the suite `mukade` CLI (`mukade ask --json`), with `vago list --json` discovering installations
  and `mukade models --json` listing models. Native host tools stay disabled and API keys pass only via env vars.
- `ClaudeCode`, `Codex`: legacy direct command lines (fallback when `mukade` is absent). Each runs without its
  tools that execute commands or write files: what the analysed project holds is read through Daodan's tools, and
  its code runs nowhere here.
- `Command`: any other local harness, by its words (`ollama run <model>`, `llm -m <model>`, a script around a small
  model): the system and the prompt on its input, its whole output the answer, in an empty folder of its own.
- `McpTool`: a tool of an MCP server (started by its words, reached at its address, or a server object of this
  process) that answers the task. These two serve a black box, whose setting names them (`EVERY`); the app's
  settings offer `ENGINES`.

`configured` builds the engine of a setting; `probe` asks it for a word and, where it has tools, for a tool call.
`kept` writes a setting for the next start and `recalled` reads it: engine, address and model in the work folder, the
key only in the system's deposit of secrets (`keyring`: the credential manager on Windows, Secret Service or KWallet
on Linux), which encrypts it with the person's account. A folder or a deposit that fails is a cause the setting
carries (`unread`, `unkept`), never a failure of the start.
"""
from __future__ import annotations

import asyncio
import concurrent.futures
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
import urllib.error
import urllib.request
from contextlib import closing, nullcontext
from pathlib import Path

_DEFAULT_URLOPEN = urllib.request.urlopen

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
MUKADE_NO_TOOLS = frozenset({"claude_code", "opencode", "pi"})
MUKADE_PROTOCOLS = ("openai-chat", "openai-responses", "anthropic")
HARNESS_ALIASES = {"claude": "claude_code"}
API_KEY_ENV = "DAODAN_MUKADE_API_KEY"

ENGINES = ("openai", "remote", "claude", "codex", "opencode", "pi")
EVERY = tuple(dict.fromkeys((*ENGINES, *MUKADE_HARNESSES, "mukade", "command", "mcp")))  # what `configured` builds: a black box's setting may name these too
TURNS = 24  # the model's turns in one task: a loop of tool calls ends there
SECONDS = 900  # one task
ANSWER = 20_000  # the characters of a tool's answer given back to the model
SERVER = "daodan"  # the name Daodan's MCP server has for a command-line engine
KEPT = ("engine", "base_url", "model", "protocol", "effort", "harness_exe", "harness_root", "harness_target")
STORE, DEPOSIT, ENTRY = "settings.sqlite", "daodan", "openai-api-key"  # the folder's file; the key's place in the deposit


def _outcome(state: str, text: str = "", session: str | None = None, cause: str | None = None) -> dict:
    return {"state": state, "text": text, "session": session, "cause": cause}


class OpenAICompatible:
    NAME = "openai"
    DECODES = True  # a task's schema goes in `response_format` (`_stream`), not in the text the model reads

    def __init__(self, base_url: str, model: str, api_key: str | None = None, seconds: int = SECONDS):
        if not base_url.startswith(("https://", "http://")) or not model:
            raise ValueError("the endpoint needs an http(s) address and a model")
        self.base_url, self.model, self.api_key, self.seconds = base_url.rstrip("/"), model, api_key or None, seconds

    def _stream(self, messages: list[dict], tools: list[dict], say, cancelled, schema: dict | None = None) -> dict:
        """One turn: the assistant's message, its text said as it comes; with `schema`, an answer decoded to it
        (`response_format`, which llama-server, vLLM, Ollama and OpenAI take)."""
        body = {"model": self.model, "messages": messages, "stream": True}
        if schema:
            body["response_format"] = {"type": "json_schema",
                                       "json_schema": {"name": "answer", "strict": True, "schema": schema}}
        if tools:
            body["tools"] = [{"type": "function", "function": {key: tool[key] for key in
                                                               ("name", "description", "parameters")}}
                             for tool in tools]
        headers = {"Content-Type": "application/json", "Accept": "text/event-stream"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        from daodan.core import network_guard
        url = f"{self.base_url}/chat/completions"
        network_guard.validate_url(url, allow_http=True, allow_local=True)
        request = urllib.request.Request(url, json.dumps(body).encode("utf-8"), headers, method="POST")
        text, calls, chunks = [], {}, 0
        opened = (
            urllib.request.urlopen(request, timeout=self.seconds)
            if urllib.request.urlopen is not _DEFAULT_URLOPEN
            else network_guard.safe_opener(allow_http=True, allow_local=True).open(request, timeout=self.seconds)
        )
        with opened as answer:
            for raw in answer:
                if cancelled():
                    raise InterruptedError
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:") or line[5:].strip() == "[DONE]":
                    continue
                choices = json.loads(line[5:]).get("choices") or [{}]
                delta = choices[0].get("delta") or {}
                chunks += 1
                if delta.get("content"):
                    text.append(delta["content"])
                    say("text", text=delta["content"])
                for piece in delta.get("tool_calls") or ():
                    call = calls.setdefault(piece.get("index", 0), {"id": "", "name": "", "arguments": ""})
                    call["id"] = piece.get("id") or call["id"]
                    function = piece.get("function") or {}
                    call["name"] += function.get("name") or ""
                    call["arguments"] += function.get("arguments") or ""
        message = {"role": "assistant", "content": "".join(text) or None}
        if calls:
            message["tool_calls"] = [{"id": call["id"], "type": "function",
                                      "function": {"name": call["name"], "arguments": call["arguments"]}}
                                     for _, call in sorted(calls.items())]
        return {"message": message, "chunks": chunks}

    def run(self, task: dict, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
        tools = {tool["name"]: tool for tool in task.get("tools") or ()}
        messages = [*([{"role": "system", "content": task["system"]}] if task.get("system") else []),
                    {"role": "user", "content": task["prompt"]}]
        try:
            for _turn in range(TURNS):
                message = self._stream(messages, list(tools.values()), say, cancelled, task.get("schema"))["message"]
                messages.append(message)
                if not message.get("tool_calls"):
                    return _outcome("done", message["content"] or "")
                for call in message["tool_calls"]:
                    name = call["function"]["name"]
                    try:
                        arguments = json.loads(call["function"]["arguments"] or "{}")
                        answer = tools[name]["call"](arguments)
                    except KeyError:
                        answer = {"error": f"no tool {name!r}"}
                    except (ValueError, TypeError, OSError) as error:  # the model reads what its call got wrong
                        answer = {"error": str(error)}
                    said = json.dumps(answer, ensure_ascii=False, default=str)[:ANSWER]
                    say("tool", name=name, arguments=call["function"]["arguments"], answer=said[:400])
                    messages.append({"role": "tool", "tool_call_id": call["id"], "content": said})
            return _outcome("failed", cause=f"the model asked for tools {TURNS} turns in a row and gave no answer")
        except InterruptedError:
            return _outcome("cancelled")
        except urllib.error.HTTPError as error:
            detail = error.read(600).decode("utf-8", errors="replace")
            return _outcome("failed", cause=f"the endpoint answered {error.code}: {detail}")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
            return _outcome("failed", cause=f"the endpoint was not reached: {type(error).__name__}: {error}")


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


def _normalize_harness(name: str) -> str:
    return HARNESS_ALIASES.get(name, name)


def _require_text(value, name: str, *, allow_empty: bool = True) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string")
    if "\x00" in value:
        raise ValueError(f"{name} must not contain NUL bytes")
    if not allow_empty and not value:
        raise ValueError(f"{name} must not be empty")
    return value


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
        process.terminate()
        try:
            process.wait(timeout=2)
            return
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except OSError:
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
        if payload.get("ok"):
            for call in payload.get("tool_calls") or ():
                if isinstance(call, dict) and isinstance(call.get("name"), str):
                    status = "error" if call.get("is_error") else f"{call.get('duration_ms', 0)}ms"
                    say("tool", name=call["name"], arguments="", answer=status)
            text = payload.get("text") or ""
            if text:
                say("text", text=text)
            return _outcome("done", text, payload.get("session_id"))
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
        base_url = _require_text(base_url, "base_url")
        protocol = _require_text(protocol, "protocol")
        api_key = _require_text(api_key, "api_key")
        exe = _require_text(exe, "harness executable")
        root = _require_text(root, "harness root")
    except ValueError as error:
        return {"ok": False, "harness": harness if isinstance(harness, str) else "", "source": None,
                "note": None, "models": [], "error": str(error)}
    mukade = mukade_executable(environment)
    if mukade is None:
        return {"ok": False, "harness": harness, "source": None, "note": None, "models": [],
                "error": "mukade is not installed"}
    child_env = dict(os.environ if environment is None else environment)
    child_env.pop(API_KEY_ENV, None)
    if harness in ("openai", "remote"):
        selected_protocol = "openai-chat" if harness == "openai" else (protocol or "openai-chat")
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
        argv = [mukade, "models", "remote", "--json", "--timeout", str(timeout),
                "--base-url", base_url, "--protocol", selected_protocol]
        if api_key:
            child_env[API_KEY_ENV] = api_key
            argv += ["--key-env", API_KEY_ENV]
        target_name = "remote"
    else:
        target_name = _normalize_harness(harness)
        if target_name not in MUKADE_HARNESSES:
            return {"ok": False, "harness": harness, "source": None, "note": None, "models": [],
                    "error": f"unknown harness: {harness}"}
        if exe and not Path(exe).is_absolute():
            return {"ok": False, "harness": target_name, "source": None, "note": None, "models": [],
                    "error": "harness executable must be an absolute path"}
        if root and not Path(root).is_absolute():
            return {"ok": False, "harness": target_name, "source": None, "note": None, "models": [],
                    "error": "harness root must be an absolute path"}
        argv = [mukade, "models", target_name, "--json", "--timeout", str(timeout)]
        if offline:
            argv.append("--offline")
        if root and target_name != "antigravity":
            argv += ["--root", root]
        if exe and target_name in MUKADE_EXE_FLAGS:
            argv += [MUKADE_EXE_FLAGS[target_name], exe]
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


class MukadeHarness:
    """Ask a local coding-agent harness through Mukade CLI (`mukade ask <harness> --json`)."""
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
        model = _require_text(model, "model")
        effort = _require_text(effort, "effort")
        provider = _require_text(provider, "provider")
        exe = _require_text(exe, "harness executable")
        root = _require_text(root, "harness root")
        normalized = _normalize_harness(harness)
        if normalized not in MUKADE_HARNESSES:
            raise ValueError(f"unsupported Mukade harness: {harness!r}")
        if exe and not Path(exe).is_absolute():
            raise ValueError("harness executable must be an absolute path")
        if root and not Path(root).is_absolute():
            raise ValueError("harness root must be an absolute path")
        self.NAME = harness
        self.mukade_harness = normalized
        self.model = model
        self.effort = effort
        self.provider = provider
        self.exe = exe
        self.root = root
        self.seconds = seconds
        self.environment = environment

    def run(self, task: dict, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
        mukade = mukade_executable(self.environment)
        if mukade is None:
            return _outcome("failed", cause="mukade is not installed")
        given_cwd = task.get("cwd")
        with (nullcontext(given_cwd) if given_cwd
              else tempfile.TemporaryDirectory(prefix="daodan-engine-", ignore_cleanup_errors=True)) as raw_folder:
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
            with (tempfile.TemporaryDirectory(prefix="daodan-mcp-", ignore_cleanup_errors=True)
                  if task.get("mcp") and self.mukade_harness == "claude_code"
                  else nullcontext(None)) as mcp_dir:
                if task.get("mcp"):
                    # shortcut: mukade v0.1.0 has no native --mcp flag yet; pass isolated MCP flags via `--`
                    # and fail closed for harnesses whose native tools are not verified disabled with MCP.
                    # Also note: mukade v0.1.0 runs claude with `--output-format json` and does not inspect
                    # `mcp_servers` init status; remove this shortcut once mukade adds native `--mcp` verification.
                    if not isinstance(task["mcp"], dict) or not isinstance(task["mcp"].get("command"), str):
                        return _outcome("failed", cause="local harness MCP requires a stdio server dict with 'command'")
                    if self.mukade_harness == "claude_code":
                        mcp_entry, _, _ = _mcp_entry(task)
                        config = Path(mcp_dir) / f"mcp-{secrets.token_hex(4)}.json"
                        config.write_text(json.dumps({"mcpServers": {SERVER: mcp_entry}}), encoding="utf-8")
                        extra = ["--strict-mcp-config", "--mcp-config", str(config)]
                        if _allowed(task):
                            extra += ["--allowedTools", ",".join(f"mcp__{SERVER}__{name}" for name in _allowed(task))]
                        extra += ["--tools", ""]
                        argv += ["--", *extra]
                    elif self.mukade_harness == "codex":
                        mcp_entry, _, _ = _mcp_entry(task)
                        argv += [
                            "--", "--sandbox", "read-only",
                            "--disable", "shell_tool", "--disable", "unified_exec",
                            "-c", f"mcp_servers.{SERVER}.command={json.dumps(mcp_entry['command'])}",
                            "-c", f"mcp_servers.{SERVER}.args={json.dumps(mcp_entry.get('args') or [])}",
                            "-c", f"mcp_servers.{SERVER}.enabled_tools={json.dumps(_allowed(task))}",
                        ]
                    else:
                        return _outcome("failed", cause=f"{self.mukade_harness} does not support isolated Daodan MCP tools yet")
                elif self.mukade_harness in MUKADE_NO_TOOLS:
                    argv.append("--no-tools")
                elif self.mukade_harness == "codex":
                    argv += ["--", "--sandbox", "read-only", "--disable", "shell_tool", "--disable", "unified_exec"]
                else:
                    return _outcome("failed", cause=f"{self.mukade_harness} does not support disabling native tools yet")
                prompt = (f"{task['system']}\n\n" if task.get("system") else "") + task["prompt"]
                child_env = dict(os.environ if self.environment is None else self.environment)
                try:
                    state, code, payload, stderr = _run_tool_json(
                        argv, stdin_text=prompt, env=child_env, timeout=self.seconds + 15,
                        cancelled=cancelled, mukade_dirs=True,
                    )
                except OSError as error:
                    return _outcome("failed", cause=f"mukade failed to start: {error}")
            return _ask_outcome(state, code, payload, stderr, self.seconds, say)


class MukadeRemote:
    """Ask an OpenAI-compatible or Anthropic API endpoint through Mukade CLI (`mukade ask remote --json`),
    supporting strict `--schema` decoding and `--mcp` tool loops across all three protocols (Mukade >= v0.1.1)."""
    NAME = "remote"
    DECODES = True

    def __init__(
        self,
        base_url: str,
        model: str,
        *,
        protocol: str = "openai-chat",
        api_key: str | None = None,
        effort: str = "",
        seconds: int = SECONDS,
        environment=None,
    ):
        base_url = _require_text(base_url, "base_url", allow_empty=False)
        model = _require_text(model, "model", allow_empty=False)
        selected_protocol = _require_text(protocol or "openai-chat", "protocol", allow_empty=False)
        effort = _require_text(effort, "effort")
        if api_key is not None:
            api_key = _require_text(api_key, "api_key")
        if not base_url.startswith(("https://", "http://")):
            raise ValueError("the endpoint needs an http(s) address and a model")
        if selected_protocol not in MUKADE_PROTOCOLS:
            raise ValueError(f"unsupported protocol: {selected_protocol!r}")
        from daodan.core import network_guard
        network_guard.validate_url(base_url, allow_http=True, allow_local=True)
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.protocol = selected_protocol
        self.api_key = api_key or None
        self.effort = effort
        self.seconds = seconds
        self.environment = environment

    def run(self, task: dict, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
        if task.get("tools") and not task.get("mcp"):
            # shortcut: in-process Python tool callbacks without an MCP server cannot cross the CLI boundary;
            # delegate openai-chat callback-only callers to OpenAICompatible.
            if self.protocol == "openai-chat":
                return OpenAICompatible(self.base_url, self.model, self.api_key, self.seconds).run(task, say, cancelled)
            return _outcome("failed", cause=f"in-process tool callbacks on {self.protocol!r} require an MCP server")
        mukade = mukade_executable(self.environment)
        if mukade is None:
            return _outcome("failed", cause="mukade is not installed")
        has_mcp = bool(task.get("mcp"))
        mcp_payload: dict | str | None = None
        if has_mcp:
            raw_mcp = task["mcp"]
            if isinstance(raw_mcp, str):
                if _allowed(task):
                    return _outcome("failed", cause="cannot enforce task['tools'] allowlist on HTTP MCP URL")
                mcp_payload = raw_mcp
            elif isinstance(raw_mcp, dict):
                entry, is_daodan, has_allow_flag = _mcp_entry(task)
                if is_daodan and not _allowed(task) and not has_allow_flag:
                    # Fail closed: none named, none allowed (matches ClaudeCode/Codex perimeter).
                    has_mcp = False
                elif _allowed(task) and not is_daodan:
                    return _outcome("failed", cause="cannot enforce task['tools'] allowlist on non-Daodan MCP server")
                else:
                    mcp_payload = entry
            else:
                return _outcome("failed", cause="task['mcp'] must be a server dict or http(s) URL")
        has_schema = isinstance(task.get("schema"), dict) and bool(task["schema"])
        argv = [
            mukade, "ask", "remote", "-", "--json", "--ephemeral",
            "--timeout", str(self.seconds), "--base-url", self.base_url,
            "--protocol", self.protocol, "--model", self.model,
        ]
        if not has_mcp:
            argv.append("--no-tools")
        if self.effort:
            argv += ["--effort", self.effort]
        child_env = dict(os.environ if self.environment is None else self.environment)
        child_env.pop(API_KEY_ENV, None)
        if self.api_key:
            child_env[API_KEY_ENV] = self.api_key
            argv += ["--key-env", API_KEY_ENV]
        system = task.get("system") or ""
        prompt = task["prompt"]
        is_batch = os.name == "nt" and mukade.lower().endswith((".cmd", ".bat"))
        if system and len(system) <= 8000 and "\x00" not in system and not system.startswith("--") and not is_batch:
            argv += ["--system", system]
        elif system:
            prompt = f"{system}\n\n{prompt}"
        with (tempfile.TemporaryDirectory(prefix="daodan-remote-", ignore_cleanup_errors=True)
              if (has_mcp or has_schema)
              else nullcontext(None)) as cfg_dir:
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
                argv += ["--schema", str(schema_path), "--schema-name", "answer"]
            try:
                state, code, payload, stderr = _run_tool_json(
                    argv, stdin_text=prompt, env=child_env, timeout=self.seconds + 15,
                    cancelled=cancelled, mukade_dirs=True,
                )
            except OSError as error:
                return _outcome("failed", cause=f"mukade failed to start: {error}")
        return _ask_outcome(state, code, payload, stderr, self.seconds, say)


class _CommandLine:
    """An engine that is a command line: the prompt on its input, one JSON event per line on its output."""
    NAME = COMMAND = ""

    def __init__(self, command: str | None = None, seconds: int = SECONDS):
        self.command, self.seconds = command or self.COMMAND, seconds

    def arguments(self, task: dict, folder: Path) -> list[str]:
        raise NotImplementedError

    def read(self, event: dict, state: dict, say) -> None:
        raise NotImplementedError

    def line(self, line: str, state: dict, say) -> None:
        """One line of the command's output: an event, else the command's own words, left out."""
        try:
            event = json.loads(line)
        except ValueError:
            return
        if isinstance(event, dict):
            self.read(event, state, say)

    def run(self, task: dict, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
        program = _program(self.command)
        if program is None:
            return _outcome("failed", cause=f"{self.command} is not on PATH")
        given_cwd = task.get("cwd")
        with (nullcontext(given_cwd) if given_cwd
              else tempfile.TemporaryDirectory(prefix="daodan-engine-")) as raw_folder:
            folder = Path(raw_folder).resolve()
            state = {"text": [], "session": None, "error": None}
            argv = self.arguments(task, folder)
            ephemeral = [
                Path(argv[i + 1]) for i in range(len(argv) - 1)
                if argv[i] == "--mcp-config"
                and Path(argv[i + 1]).parent == folder
                and Path(argv[i + 1]).name.startswith("mcp-")
                and Path(argv[i + 1]).name.endswith(".json")
            ]
            process = None
            late = None
            errors: list[str] = []
            try:
                process = subprocess.Popen([program, *argv], cwd=folder, stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                                           errors="replace")
                late = threading.Timer(self.seconds, process.kill)
                late.start()
                drain = threading.Thread(target=lambda: errors.extend(process.stderr), daemon=True)
                drain.start()
                process.stdin.write((f"{task['system']}\n\n" if task.get("system") else "") + task["prompt"])
                process.stdin.close()
                for line in process.stdout:
                    if cancelled():
                        process.kill()
                        process.wait()
                        return _outcome("cancelled", "".join(state["text"]), state["session"])
                    self.line(line, state, say)
                code = process.wait()
                drain.join(2)
            finally:
                if late is not None:
                    late.cancel()
                if process is not None and process.poll() is None:
                    process.kill()
                    process.wait()
                for config in ephemeral:
                    config.unlink(missing_ok=True)
            text = "".join(state["text"])
            if code or state["error"]:
                cause = state["error"] or f"{self.command} ended with code {code}: {''.join(errors)[-600:].strip()}"
                return _outcome("failed", text, state["session"], cause)
            return _outcome("done", text, state["session"])


def _allowed(task: dict) -> list[str]:
    """The tools of Daodan's MCP server a command-line engine may call: the names of the task's `tools`, what an
    engine asked over an API is given, and no other (the server also indexes, runs commands, starts and stops runs,
    and the model reads the analysed project's text)."""
    return [tool["name"] for tool in task.get("tools") or ()]


class ClaudeCode(_CommandLine):
    NAME = COMMAND = "claude"

    def arguments(self, task: dict, folder: Path) -> list[str]:
        out = ["-p", "--output-format", "stream-json", "--verbose", "--tools", "", "--strict-mcp-config"]
        if task.get("mcp"):
            config = folder / f"mcp-{secrets.token_hex(4)}.json"
            config.write_text(json.dumps({"mcpServers": {SERVER: task["mcp"]}}), encoding="utf-8")
            out += ["--mcp-config", str(config)]
            if _allowed(task):  # by name, never the whole server: a tool not named here is refused in `-p`
                out += ["--allowedTools", ",".join(f"mcp__{SERVER}__{name}" for name in _allowed(task))]
        return out

    def read(self, event: dict, state: dict, say) -> None:
        state["session"] = event.get("session_id") or state["session"]
        if event.get("type") == "system" and event.get("subtype") == "init":
            unconnected = [f"{server.get('name')} is {server.get('status')}" for server in event.get("mcp_servers") or ()
                           if server.get("name") == SERVER and server.get("status") != "connected"]
            if unconnected:  # an answer given without Daodan's tools would be a guess
                state["error"] = f"Daodan's MCP server did not connect ({unconnected[0]}): the task has no tools"
        elif event.get("type") == "assistant":
            for block in (event.get("message") or {}).get("content") or ():
                if block.get("type") == "text":
                    say("text", text=block["text"])
                elif block.get("type") == "tool_use":
                    say("tool", name=block.get("name"), arguments=json.dumps(block.get("input"))[:400], answer=None)
        elif event.get("type") == "result":
            state["text"] = [event.get("result") or ""]
            if event.get("is_error"):
                state["error"] = f"claude ended in error: {event.get('result') or event.get('subtype')}"


class Codex(_CommandLine):
    NAME = COMMAND = "codex"

    def arguments(self, task: dict, folder: Path) -> list[str]:
        out = ["exec", "--json", "--skip-git-repo-check", "--ephemeral", "--sandbox", "read-only",
               "--disable", "shell_tool", "--disable", "unified_exec", "--cd", str(folder)]
        if task.get("mcp"):  # the values are TOML: JSON strings and arrays are TOML's too
            out += ["-c", f"mcp_servers.{SERVER}.command={json.dumps(task['mcp']['command'])}",
                    "-c", f"mcp_servers.{SERVER}.args={json.dumps(task['mcp']['args'])}",
                    # Codex's allow list of a server's tools (its configuration reference, `enabled_tools`)
                    "-c", f"mcp_servers.{SERVER}.enabled_tools={json.dumps(_allowed(task))}"]
        return [*out, "-"]

    def read(self, event: dict, state: dict, say) -> None:
        if event.get("type") == "thread.started":
            state["session"] = event.get("thread_id")
        elif event.get("type") == "item.completed":
            item = event.get("item") or {}
            if item.get("type") == "agent_message":
                state["text"].append(item.get("text") or "")
                say("text", text=item.get("text") or "")
            elif item.get("type") == "mcp_tool_call":
                say("tool", name=item.get("tool"), arguments=json.dumps(item.get("arguments"))[:400], answer=None)
        elif event.get("type") in ("error", "turn.failed"):
            state["error"] = f"codex: {event.get('message') or (event.get('error') or {}).get('message')}"


class Command(_CommandLine):
    """Any local harness, by its words: the system and the prompt on its input, its whole output the answer. It
    starts in an empty folder of its own, never the project's: of the project it reads what the prompt holds."""
    NAME = "command"

    def __init__(self, argv: list[str], seconds: int = SECONDS):
        if not (isinstance(argv, list) and argv and all(isinstance(word, str) and word for word in argv)):
            raise ValueError("a command engine needs its words: a nonempty list of nonempty strings")
        super().__init__(argv[0], seconds)
        self.argv = list(argv)

    def arguments(self, task: dict, folder: Path) -> list[str]:
        return self.argv[1:]

    def line(self, line: str, state: dict, say) -> None:
        state["text"].append(line)
        say("text", text=line)

    def run(self, task: dict, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
        with tempfile.TemporaryDirectory(prefix="daodan-engine-") as folder:
            return super().run({**task, "cwd": folder}, say, cancelled)


class McpTool:
    """A tool of an MCP server that answers the task. `server` is `{"command", "args"?, "env"?}`, started over stdio
    in an empty folder of its own; `{"url"}`, reached over Streamable HTTP; or a server object of this process. The
    tool gets those of `ASKED` its input schema names, and its answer is its text, else its structured content. A run
    is checked for cancellation before and after the call, which `seconds` bounds."""
    NAME = "mcp"
    ASKED = ("prompt", "system", "schema")

    def __init__(self, server, tool: str, seconds: int = SECONDS):
        if isinstance(server, dict):
            if server.get("url"):
                from daodan.core import network_guard
                network_guard.validate_url(server["url"], allow_http=True, allow_local=True)
            elif not (isinstance(server.get("command"), str) and server["command"]):
                raise ValueError("an MCP server is {\"command\", \"args\"} or {\"url\"}")
        elif server is None:
            raise ValueError("an MCP engine needs its server")
        if not (isinstance(tool, str) and tool):
            raise ValueError("an MCP engine needs the name of its tool")
        self.server, self.tool, self.seconds = server, tool, seconds

    async def _call(self, task: dict):
        server = self.server
        program = None
        if isinstance(server, dict) and not server.get("url"):
            program = _program(server["command"])
            if program is None:
                raise FileNotFoundError(f"{server['command']} is not on PATH")
        from mcp import Client, StdioServerParameters
        with tempfile.TemporaryDirectory(prefix="daodan-engine-") as folder:
            if isinstance(server, dict):
                server = server["url"] if server.get("url") else StdioServerParameters(
                    command=program, args=list(server.get("args") or ()), env=server.get("env"), cwd=folder)
            async with Client(server, read_timeout_seconds=self.seconds) as client:
                listed = (await client.list_tools()).tools
                tool = next((one for one in listed if one.name == self.tool), None)
                if tool is None:
                    raise LookupError(f"the server has no tool {self.tool!r}: {', '.join(one.name for one in listed)}")
                named = set((tool.input_schema or {}).get("properties") or ())
                arguments = {name: task[name] for name in self.ASKED if name in named and task.get(name) is not None}
                if not arguments:
                    raise ValueError(f"the tool {self.tool!r} takes none of {', '.join(self.ASKED)}")
                return await asyncio.wait_for(client.call_tool(self.tool, arguments), self.seconds)

    def run(self, task: dict, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
        if cancelled():
            return _outcome("cancelled")
        try:  # a thread of its own: the caller may be inside an event loop already (the MCP server's)
            with concurrent.futures.ThreadPoolExecutor(1) as pool:
                result = pool.submit(asyncio.run, self._call(task)).result()
        except Exception as error:  # noqa: BLE001 - a transport, a server or the tool fails in its own ways: a cause
            while isinstance(error, BaseExceptionGroup) and error.exceptions:  # the client's task group wraps it
                error = error.exceptions[0]
            said = f"the MCP tool {self.tool!r} did not answer: {type(error).__name__}: {error}"
            return _outcome("failed", cause=said)
        if cancelled():
            return _outcome("cancelled")
        # its text first: a tool that answers structured content also writes it as JSON text (the MCP specification),
        # and the structured content of a tool that answers a text is that text wrapped (`{"result": ...}`)
        text = "".join(getattr(block, "text", "") or "" for block in getattr(result, "content", None) or ())
        structured = getattr(result, "structured_content", None)
        text = text or (json.dumps(structured, ensure_ascii=False) if structured is not None else "")
        say("tool", name=self.tool, arguments=None, answer=text[:400])
        if getattr(result, "is_error", False):
            return _outcome("failed", text, cause=f"the MCP tool {self.tool!r} answered an error: {text[:600]}")
        return _outcome("done", text)


def _asked(environment) -> dict:
    """What Daodan's variables of the environment name, without what they leave out."""
    asked = {"engine": environment.get("DAODAN_ENGINE"), "base_url": environment.get("DAODAN_OPENAI_BASE_URL"),
             "model": environment.get("DAODAN_OPENAI_MODEL"), "api_key": environment.get("DAODAN_OPENAI_API_KEY")}
    return {name: value for name, value in asked.items() if value}


def setting(environment=os.environ, saved: dict | None = None) -> dict:
    """The engine to use, `{engine, base_url, model, protocol, effort, harness_exe, harness_root, harness_target,
    api_key}`, each part from the first that has it: Daodan's variables of the environment, `saved`, the general
    `OPENAI_API_KEY` (`general_key`: for OpenAI's own address alone), the defaults. None of it is written here."""
    given = {
        **{name: value for name, value in (saved or {}).items() if name == "engine" or value is not None},
        **_asked(environment),
    }
    found = {
        "engine": None, "base_url": "https://api.openai.com/v1", "model": "", "protocol": "openai-chat",
        "effort": "", "harness_exe": "", "harness_root": "", "harness_target": "", "api_key": "", **given,
    }
    if "api_key" not in given:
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
    `openai` uses `OpenAICompatible`; `remote` uses `MukadeRemote`; `mukade` and every Vago/Mukade harness
    use `MukadeHarness` (for legacy `claude`/`codex` without Mukade or harness options, falls back to direct CLI)."""
    engine_name = chosen.get("engine")
    if engine_name == "openai":
        return OpenAICompatible(chosen.get("base_url") or "", chosen.get("model") or "", chosen.get("api_key"))
    if engine_name == "remote":
        return MukadeRemote(
            chosen.get("base_url") or "",
            chosen.get("model") or "",
            protocol=chosen.get("protocol") or "openai-chat",
            api_key=chosen.get("api_key"),
            effort=chosen.get("effort") or "",
            environment=environment,
        )
    if engine_name == "mukade":
        target = _require_text(chosen.get("harness") or "", "harness", allow_empty=False)
        if target == "remote":
            return MukadeRemote(
                chosen.get("base_url") or "",
                chosen.get("model") or "",
                protocol=chosen.get("protocol") or "openai-chat",
                api_key=chosen.get("api_key"),
                effort=chosen.get("effort") or "",
                environment=environment,
            )
        return MukadeHarness(
            target,
            model=chosen.get("model") or "",
            effort=chosen.get("effort") or "",
            provider=chosen.get("provider") or "",
            exe=chosen.get("harness_exe") or "",
            root=chosen.get("harness_root") or "",
            environment=environment,
        )
    if engine_name in ("claude", "codex"):
        wants_mukade = bool(
            mukade_executable(environment)
            or chosen.get("harness_exe")
            or chosen.get("harness_root")
        )
        if wants_mukade:
            return MukadeHarness(
                engine_name,
                model=chosen.get("model") or "",
                effort=chosen.get("effort") or "",
                provider=chosen.get("provider") or "",
                exe=chosen.get("harness_exe") or "",
                root=chosen.get("harness_root") or "",
                environment=environment,
            )
        return ClaudeCode() if engine_name == "claude" else Codex()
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
    if engine_name == "command":
        return Command(chosen.get("argv"))
    if engine_name == "mcp":
        return McpTool(chosen.get("server"), chosen.get("tool"))
    raise ValueError(f"no engine is chosen: one of {', '.join(EVERY)}")


def probe(engine, folder: Path, seconds: int = 120) -> dict:
    """Whether `engine` answers, and whether it calls a tool where it takes tools of this process: `{engine,
    reachable, tools, detail}`. `tools` is None for an engine whose tools are an MCP server's or stateless."""
    if isinstance(engine, MukadeRemote) and mukade_executable(engine.environment) is None:
        return {"engine": engine.NAME, "reachable": False, "tools": None, "detail": "mukade is not installed"}
    word, called = secrets.token_hex(4), []
    echo = {"name": "daodan_echo", "description": "Returns the value it is given.",
            "parameters": {"type": "object", "properties": {"value": {"type": "string"}}, "required": ["value"]},
            "call": lambda arguments: called.append(arguments.get("value")) or {"value": arguments.get("value")}}
    own = isinstance(engine, OpenAICompatible)
    previous_seconds = getattr(engine, "seconds", None)
    engine.seconds = seconds
    prompt = (f"Call the tool daodan_echo with the value {word}, then answer with the value it returned and "
              "nothing else." if own else f"Answer with this word and nothing else: {word}")
    try:
        outcome = engine.run({"prompt": prompt, "tools": [echo] if own else [], "cwd": str(folder)})
    finally:
        if previous_seconds is not None:
            engine.seconds = previous_seconds
    reachable = outcome["state"] == "done" and word in outcome["text"]
    tools_ok: bool | None = (word in called) if own else None
    detail = outcome["cause"] or ("" if reachable else f"the answer was not the word: {outcome['text'][:200]}")
    if reachable and isinstance(engine, MukadeHarness) and engine.mukade_harness not in ("claude_code", "codex"):
        tools_ok = False
        detail = f"{engine.mukade_harness} does not support isolated Daodan MCP tools yet"
    return {"engine": engine.NAME, "reachable": reachable, "tools": tools_ok, "detail": detail}
