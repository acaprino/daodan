"""The engines the app and the black boxes (`boxes`) give a task of reasoning to: one small contract, five adapters.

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
- `ClaudeCode`, `Codex`: the command lines with their own login. Each runs without its tools that execute commands
  or write files: what the analysed project holds is read through Daodan's tools, and its code runs nowhere here.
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
import sqlite3
import subprocess
import tempfile
import threading
import urllib.error
import urllib.request
from contextlib import closing, nullcontext
from pathlib import Path

_DEFAULT_URLOPEN = urllib.request.urlopen

ENGINES = ("openai", "claude", "codex")  # what the app's settings offer and keep
EVERY = (*ENGINES, "command", "mcp")  # what `configured` builds: a black box's setting may name the last two too
TURNS = 24  # the model's turns in one task: a loop of tool calls ends there
SECONDS = 900  # one task
ANSWER = 20_000  # the characters of a tool's answer given back to the model
SERVER = "daodan"  # the name Daodan's MCP server has for a command-line engine
KEPT = ("engine", "base_url", "model")  # what of a setting the work folder keeps: never the key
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
    """The engine to use, `{engine, base_url, model, api_key}`, each part from the first that has it: Daodan's
    variables of the environment, `saved`, the general `OPENAI_API_KEY` (`general_key`: for OpenAI's own address
    alone), the defaults. None of it is written here."""
    given = {**(saved or {}), **_asked(environment)}
    found = {"engine": None, "base_url": "https://api.openai.com/v1", "model": "", "api_key": "", **given}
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
                saved = {name: value for name, value in db.execute("SELECT name, value FROM setting") if name in KEPT}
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
            db.executemany("INSERT INTO setting VALUES (?, ?)", [(name, chosen.get(name)) for name in KEPT])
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


def described(chosen: dict) -> dict:
    """A setting as it may be shown: the key is said `set` or `missing`, never itself; `unkept` is why what the
    person saved is not all kept (a file not read, a key that is in this process only), None when it is."""
    return {"engine": chosen.get("engine"), "base_url": chosen.get("base_url"), "model": chosen.get("model"),
            "api_key": "set" if chosen.get("api_key") else "missing",
            "unkept": "; ".join(filter(None, (chosen.get("unread"), chosen.get("unkept")))) or None,
            "engines": list(ENGINES)}


def configured(chosen: dict):
    """The engine of a setting; a setting that names none, or lacks what its engine needs, is refused. `openai` takes
    `base_url`, `model`, `api_key`; `command` its words, `argv`; `mcp` its `server` and `tool` (`McpTool`)."""
    if chosen.get("engine") == "openai":
        return OpenAICompatible(chosen.get("base_url") or "", chosen.get("model") or "", chosen.get("api_key"))
    if chosen.get("engine") == "claude":
        return ClaudeCode()
    if chosen.get("engine") == "codex":
        return Codex()
    if chosen.get("engine") == "command":
        return Command(chosen.get("argv"))
    if chosen.get("engine") == "mcp":
        return McpTool(chosen.get("server"), chosen.get("tool"))
    raise ValueError(f"no engine is chosen: one of {', '.join(EVERY)}")


def probe(engine, folder: Path, seconds: int = 120) -> dict:
    """Whether `engine` answers, and whether it calls a tool where it takes tools of this process: `{engine,
    reachable, tools, detail}`. `tools` is None for an engine whose tools are an MCP server's."""
    word, called = secrets.token_hex(4), []
    echo = {"name": "daodan_echo", "description": "Returns the value it is given.",
            "parameters": {"type": "object", "properties": {"value": {"type": "string"}}, "required": ["value"]},
            "call": lambda arguments: called.append(arguments.get("value")) or {"value": arguments.get("value")}}
    own = isinstance(engine, OpenAICompatible)
    engine.seconds = seconds
    prompt = (f"Call the tool daodan_echo with the value {word}, then answer with the value it returned and "
              "nothing else." if own else f"Answer with this word and nothing else: {word}")
    outcome = engine.run({"prompt": prompt, "tools": [echo] if own else [], "cwd": str(folder)})
    reachable = outcome["state"] == "done" and word in outcome["text"]
    return {"engine": engine.NAME, "reachable": reachable, "tools": (word in called) if own else None,
            "detail": outcome["cause"] or ("" if reachable else f"the answer was not the word: {outcome['text'][:200]}")}
