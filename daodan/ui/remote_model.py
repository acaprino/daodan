"""Stdlib `Model` client for a local OpenAI-compatible server (`llama-server`, Ollama) via Mukade CLI (`daodan.ui`).

Standard library only: zero dependencies on `daodan.core` or third-party HTTP libraries.
Sends the pre-Step-7 `ContextPacket` (or normalized stack) through `mukade ask remote --json --schema`
to `<endpoint>/v1` (`openai-chat`), parses `UITarget` and `Gap` objects defensively, and restricts
endpoints to loopback addresses by default to prevent SSRF. Only `/health` uses HTTP directly.

The packet holds the project's own text (manifests, configuration snippets), so every prompt goes through the secret
check its caller gives as `mask` before it leaves (`RemoteModel.prompt`), each file under its own path first
(`mask(text, path)`, `masked_prompt`): `daodan ui detect` gives Daodan's
(`daodan.core.llm_orchestrator.mask_prompt`, the check of every prompt to a model), which this package cannot import.
Without one, or when it fails, nothing is sent and the answer is a `ui_model_error` gap.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
import http.client
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

from .context import ContextPacket
from .packet import masked_prompt
from .validate import COMMAND_REJECTED_GAP_KIND, COMMAND_REJECTED_REMEDY

ENV_URL = "DAODAN_UI_MODEL_URL"
ENV_MODEL = "DAODAN_UI_MODEL_NAME"
ENV_API_KEY = "DAODAN_UI_MODEL_API_KEY"
DEFAULT_MODEL_NAME = "daodan-ui"
DEFAULT_TIMEOUT = 30.0
MAX_RESPONSE_BYTES = 1_048_576
MODEL_ERROR_GAP_KIND = "ui_model_error"
MODEL_MALFORMED_GAP_KIND = "ui_model_malformed"
NO_SECRET_CHECK = "no secret check was given for the project text the UI model would read, so none was sent"
SECRET_CHECK_FAILED = "the secret check could not read the project text the UI model would read, so none was sent"
SECRET_CHECK_REMEDY = "run `daodan ui detect`, which checks the packet for secrets before a model reads it"
_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


def _path_program(name: str, environment: Mapping[str, str] | None = None) -> str | None:
    """The absolute path of `name` from absolute PATH entries only, or None: never the bare name.

    Windows process creation searches the working directory before PATH, so a bare `taskkill` or `mukade`
    could run a file of that name planted there. The same rule as `daodan.core.tree_scope.program`, kept
    here because `daodan.ui` imports nothing from `daodan.core`.
    """
    env = os.environ if environment is None else environment
    names = [name + suffix for suffix in (".exe", ".cmd", ".bat")] if os.name == "nt" and "." not in name else [name]
    for entry in (env.get("PATH") or "").split(os.pathsep):
        entry = entry.strip('"')
        if not entry or not os.path.isabs(entry):
            continue
        for candidate_name in names:
            candidate = os.path.join(entry, candidate_name)
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                return candidate
    return None


def _mukade_executable(environment: Mapping[str, str] | None = None) -> str | None:
    """Resolve `mukade` safely from DAODAN_MUKADE, DAODAN_TOOLS_DIR, isolated bundle tools, or absolute PATH entries."""
    env = os.environ if environment is None else environment
    suffixes = (".exe", ".cmd", ".bat") if os.name == "nt" else ("",)
    override = (env.get("DAODAN_MUKADE") or "").strip()
    if override:
        if not Path(override).is_absolute():
            return None
        candidates = (
            [override + suffix for suffix in suffixes]
            if os.name == "nt" and "." not in os.path.basename(override)
            else [override]
        )
        return next((path for path in candidates if os.path.isfile(path) and os.access(path, os.X_OK)), None)
    roots: list[Path] = []
    tools_dir = (env.get("DAODAN_TOOLS_DIR") or "").strip()
    if tools_dir and Path(tools_dir).is_absolute():
        roots.append(Path(tools_dir))
    if sys.flags.isolated:
        roots.append(Path(sys.executable).resolve().parent.parent / "tools")
    for root in roots:
        for suffix in suffixes:
            candidate = root / f"mukade{suffix}"
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return str(candidate)
    return _path_program("mukade", env)


def parse_content(
    content: str,
    *,
    target_cls: type[Any],
    command_cls: type[Any],
    gap_cls: type[Any],
) -> tuple[tuple[Any, ...], tuple[Any, ...]]:
    """Parse the JSON text returned by the UI detection model into validated `(targets, gaps)`. A command that
    cannot be built is refused alone: its target stays, with no command."""
    if not isinstance(content, str) or not content.strip():
        return (), (gap_cls(kind=MODEL_MALFORMED_GAP_KIND, detail="UI model response missing content"),)
    try:
        parsed = json.loads(content)
    except ValueError as error:
        return (), (gap_cls(kind=MODEL_MALFORMED_GAP_KIND, detail=f"invalid JSON from UI model: {error}"),)
    if not isinstance(parsed, Mapping) or not isinstance(parsed.get("targets"), Sequence):
        return (), (gap_cls(kind=MODEL_MALFORMED_GAP_KIND, detail="UI model payload must contain a targets array"),)

    targets: list[Any] = []
    gaps: list[Any] = []
    for idx, item in enumerate(parsed["targets"]):
        if not isinstance(item, Mapping):
            gaps.append(gap_cls(kind=MODEL_MALFORMED_GAP_KIND, detail=f"target[{idx}] is not an object"))
            continue
        raw_cmd = item.get("command")
        cmd = refused = None
        if raw_cmd is not None:
            try:
                if not isinstance(raw_cmd, Mapping):
                    raise ValueError("command must be an object or null")
                cmd = command_cls(
                    argv=raw_cmd.get("argv"),
                    cwd=raw_cmd.get("cwd", "."),
                    port=raw_cmd.get("port"),
                )
            except ValueError as error:
                refused = gap_cls(kind=COMMAND_REJECTED_GAP_KIND, remedy=COMMAND_REJECTED_REMEDY,
                                  detail=f"target[{idx}]: rejected start command: {error}")
        try:
            targets.append(
                target_cls(
                    name=item.get("name"),
                    technology=item.get("technology"),
                    kind=item.get("kind"),
                    surface=item.get("surface"),
                    root=item.get("root", "."),
                    command=cmd,
                )
            )
        except ValueError as error:
            gaps.append(gap_cls(kind=MODEL_MALFORMED_GAP_KIND, detail=f"target[{idx}] rejected: {error}"))
            continue
        if refused is not None:
            gaps.append(refused)

    raw_gaps = parsed.get("gaps") or ()
    if isinstance(raw_gaps, Sequence) and not isinstance(raw_gaps, (str, bytes)):
        for idx, item in enumerate(raw_gaps):
            if not isinstance(item, Mapping):
                continue
            try:
                gaps.append(
                    gap_cls(
                        kind=item.get("kind"),
                        detail=item.get("detail"),
                        remedy=item.get("remedy"),
                    )
                )
            except ValueError as error:
                gaps.append(gap_cls(kind=MODEL_MALFORMED_GAP_KIND, detail=f"gap[{idx}] rejected: {error}"))
    return tuple(targets), tuple(gaps)

SYSTEM_PROMPT = (
    "You classify runnable user interfaces and CLI start commands for software repositories from "
    "a compact Daodan project context. Return only valid JSON matching the schema. "
    "Return empty targets and gaps arrays for pure libraries, CLIs, or headless backends. "
    "For each runnable UI emit name, technology (from STACK or MODULES), kind (app, docs, or "
    "workbench), surface (web, webview, desktop, tui, android, ios, or windows), root, and "
    "command (argv and cwd copied from the context without shell chaining, or null with a "
    "matching no_start_command gap when no CLI start command is declared)."
)


def response_schema(ui_kinds: Sequence[str], surfaces: Sequence[str]) -> dict[str, object]:
    """Build the strict JSON Schema passed in the server's `response_format`."""
    command_schema: dict[str, object] = {
        "anyOf": [
            {"type": "null"},
            {
                "type": "object",
                "additionalProperties": False,
                "required": ["argv", "cwd"],
                "properties": {
                    "argv": {
                        "type": "array",
                        "minItems": 1,
                        "items": {"type": "string", "minLength": 1},
                    },
                    "cwd": {"type": "string", "minLength": 1},
                    "port": {"anyOf": [{"type": "null"}, {"type": "integer", "minimum": 1, "maximum": 65535}]},
                },
            },
        ],
    }
    target_schema: dict[str, object] = {
        "type": "object",
        "additionalProperties": False,
        "required": ["name", "technology", "kind", "surface", "root", "command"],
        "properties": {
            "name": {"type": "string", "minLength": 1},
            "technology": {"type": "string", "minLength": 1},
            "kind": {"type": "string", "enum": list(ui_kinds)},
            "surface": {"type": "string", "enum": list(surfaces)},
            "root": {"type": "string", "minLength": 1},
            "command": command_schema,
        },
    }
    gap_schema: dict[str, object] = {
        "type": "object",
        "additionalProperties": False,
        "required": ["kind", "detail"],
        "properties": {
            "kind": {"type": "string", "minLength": 1},
            "detail": {"type": "string", "minLength": 1},
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["targets", "gaps"],
        "properties": {
            "targets": {"type": "array", "items": target_schema},
            "gaps": {"type": "array", "items": gap_schema},
        },
    }


def _validate_endpoint(endpoint: str, *, allow_remote: bool) -> str:
    if not isinstance(endpoint, str) or not endpoint.strip() or "\x00" in endpoint:
        raise ValueError("endpoint must be a non-empty HTTP(S) URL")
    cleaned = endpoint.strip().rstrip("/")
    parsed = urllib.parse.urlsplit(cleaned)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"endpoint scheme must be http or https: {endpoint!r}")
    if not parsed.hostname:
        raise ValueError(f"endpoint must include a hostname: {endpoint!r}")
    if parsed.username or parsed.password:
        raise ValueError("endpoint URL must not embed credentials; pass api_key instead")
    if parsed.query or parsed.fragment:
        raise ValueError("endpoint URL must not include query parameters or fragments")
    host = parsed.hostname.lower()
    if not allow_remote and host not in _LOOPBACK_HOSTS:
        raise ValueError(
            f"endpoint host {host!r} is not loopback (127.0.0.1/localhost/::1); "
            "set allow_remote=True explicitly to permit remote servers"
        )
    if cleaned.endswith("/v1"):
        cleaned = cleaned[:-3]
    return cleaned


def _terminate_process(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        taskkill = _path_program("taskkill")  # never the name alone: Windows looks in the working directory first
        try:
            if taskkill is None:
                raise OSError("taskkill is in no folder of the PATH")
            subprocess.run(
                [taskkill, "/T", "/F", "/PID", str(process.pid)],
                capture_output=True,
                timeout=5,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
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


@dataclass(frozen=True, slots=True)
class RemoteModel:
    """`daodan.ui.Model` implementation backed by a local OpenAI-compatible server, asked through Mukade."""

    endpoint: str
    model_name: str = DEFAULT_MODEL_NAME
    timeout: float = DEFAULT_TIMEOUT
    api_key: str | None = field(default=None, repr=False)
    allow_remote: bool = False
    max_tokens: int = 1024
    mask: Callable[..., str] | None = field(default=None, compare=False, repr=False)  # the secret check (module doc)

    def __post_init__(self) -> None:
        object.__setattr__(self, "endpoint", _validate_endpoint(self.endpoint, allow_remote=self.allow_remote))
        if (
            not isinstance(self.model_name, str)
            or not self.model_name.strip()
            or "\x00" in self.model_name
            or self.model_name.strip().startswith("-")
        ):
            raise ValueError("model_name must be a non-empty string without NUL bytes or leading '-'")
        if self.api_key is not None and (not isinstance(self.api_key, str) or "\x00" in self.api_key):
            raise ValueError("api_key must be a string without NUL bytes")
        if isinstance(self.timeout, bool) or not isinstance(self.timeout, (int, float)) or self.timeout <= 0:
            raise ValueError("timeout must be a positive number of seconds")
        if isinstance(self.max_tokens, bool) or not isinstance(self.max_tokens, int) or self.max_tokens < 64:
            raise ValueError("max_tokens must be an integer >= 64")

    @classmethod
    def from_env(cls, *, mask: Callable[..., str] | None = None) -> RemoteModel | None:
        """Build a `RemoteModel` from `DAODAN_UI_MODEL_URL`, or return None when unset."""
        raw_url = os.environ.get(ENV_URL, "").strip()
        if not raw_url:
            return None
        model_name = os.environ.get(ENV_MODEL, "").strip() or DEFAULT_MODEL_NAME
        api_key = os.environ.get(ENV_API_KEY, "").strip() or None
        return cls(endpoint=raw_url, model_name=model_name, api_key=api_key, mask=mask)

    def prompt(self, packet: ContextPacket) -> str:
        """The packet as the model reads it: each file through `mask` under its own path, then compacted and through
        `mask` whole (`masked_prompt`). `ValueError` without a mask, or when it fails: its own message could quote the
        text it could not check, so it is not repeated."""
        if self.mask is None:
            raise ValueError(NO_SECRET_CHECK)
        try:
            masked = masked_prompt(packet, self.mask)
        except Exception:  # noqa: BLE001 - any failure of the check keeps the text here
            raise ValueError(SECRET_CHECK_FAILED) from None
        if not isinstance(masked, str):
            raise ValueError(SECRET_CHECK_FAILED)
        return masked

    def health(self, *, timeout: float = 2.0) -> bool:
        """Return True if `GET <endpoint>/health` answers HTTP 200."""
        url = f"{self.endpoint}/health"
        request = urllib.request.Request(url, method="GET")
        host = (urllib.parse.urlparse(url).hostname or "").lower()
        opener = (
            urllib.request.build_opener(urllib.request.ProxyHandler({}))
            if host in _LOOPBACK_HOSTS
            else urllib.request.build_opener()
        )
        try:
            with opener.open(request, timeout=timeout) as resp:
                return int(getattr(resp, "status", 0)) == 200
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError):
            return False

    def build_payload(
        self,
        stack: Sequence[Any],
        *,
        context: ContextPacket | None = None,
        ui_kinds: Sequence[str],
        surfaces: Sequence[str],
    ) -> dict[str, object]:
        """Construct the deterministic `/v1/chat/completions` JSON request body, its prompt through `mask` (`prompt`)."""
        active_packet = context if context is not None else ContextPacket(stack=tuple(stack))
        return {
            "model": self.model_name,
            "temperature": 0.0,
            "max_tokens": self.max_tokens,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": self.prompt(active_packet)},
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "daodan_ui_detection",
                    "strict": True,
                    "schema": response_schema(ui_kinds, surfaces),
                },
            },
        }

    def __call__(
        self,
        stack: tuple[Any, ...],
        *,
        context: ContextPacket | None = None,
        root: Path | None = None,
    ) -> tuple[tuple[Any, ...], tuple[Any, ...]]:
        from . import Gap, StartCommand, SURFACES, UI_KINDS, UITarget

        mukade = _mukade_executable()
        if mukade is None:
            return (), (Gap(
                kind=MODEL_ERROR_GAP_KIND,
                detail="mukade is not installed",
                remedy="install Mukade CLI (or set DAODAN_MUKADE) to query the UI model",
            ),)

        active_packet = context if context is not None else ContextPacket(stack=tuple(stack))
        try:
            prompt = self.prompt(active_packet)
        except ValueError as error:
            return (), (Gap(kind=MODEL_ERROR_GAP_KIND, detail=str(error), remedy=SECRET_CHECK_REMEDY),)
        schema = response_schema(UI_KINDS, SURFACES)
        timeout_secs = max(1, int(round(self.timeout)))
        child_env = dict(os.environ)
        child_env.pop(ENV_API_KEY, None)

        with tempfile.TemporaryDirectory(prefix="daodan-ui-mukade-", ignore_cleanup_errors=True) as work_dir:
            work = Path(work_dir)
            empty_cwd = work / "cwd"
            empty_cwd.mkdir()
            schema_path = work / "schema.json"
            schema_path.write_text(json.dumps(schema, ensure_ascii=False), encoding="utf-8")
            if not child_env.get("MUKADE_DATA_DIR") or not Path(child_env["MUKADE_DATA_DIR"]).is_absolute():
                child_env["MUKADE_DATA_DIR"] = str(work / "data")
            if not child_env.get("MUKADE_INTENT_DIR") or not Path(child_env["MUKADE_INTENT_DIR"]).is_absolute():
                child_env["MUKADE_INTENT_DIR"] = str(work / "intents")
            argv = [
                mukade, "ask", "remote", "-", "--json", "--ephemeral", "--no-tools",
                "--timeout", str(timeout_secs),
                "--base-url", f"{self.endpoint}/v1",
                "--protocol", "openai-chat",
                "--model", self.model_name,
                "--max-tokens", str(self.max_tokens),
                "--schema", str(schema_path),
                "--schema-name", "daodan_ui_detection",
            ]
            if self.api_key:
                child_env[ENV_API_KEY] = self.api_key
                argv.extend(["--key-env", ENV_API_KEY])
            system_path = work / "system.txt"  # Mukade's --system-file: never argv, which caps a command's length
            system_path.write_text(SYSTEM_PROMPT, encoding="utf-8", newline="")
            argv.extend(["--system-file", str(system_path)])
            popen_kwargs: dict[str, Any] = {"start_new_session": True} if os.name != "nt" else {}
            try:
                process = subprocess.Popen(
                    argv,
                    cwd=str(empty_cwd),
                    env=child_env,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    **popen_kwargs,
                )
                try:
                    stdout_text, stderr_text = process.communicate(input=prompt, timeout=timeout_secs + 15)
                except subprocess.TimeoutExpired:
                    _terminate_process(process)
                    try:
                        process.communicate(timeout=2)
                    except (OSError, subprocess.TimeoutExpired):
                        pass
                    return (), (Gap(
                        kind=MODEL_ERROR_GAP_KIND,
                        detail=f"mukade timed out after {timeout_secs}s querying {self.endpoint}",
                        remedy="check that the local UI model server is responsive",
                    ),)
                except BaseException:
                    _terminate_process(process)
                    raise
            except OSError as error:
                return (), (Gap(
                    kind=MODEL_ERROR_GAP_KIND,
                    detail=f"mukade failed to start: {error}",
                    remedy="check that Mukade CLI is installed and executable",
                ),)

        raw_out = stdout_text.strip()
        if len(raw_out.encode("utf-8")) > MAX_RESPONSE_BYTES:
            return (), (Gap(
                kind=MODEL_ERROR_GAP_KIND,
                detail=f"mukade response exceeded {MAX_RESPONSE_BYTES} bytes",
                remedy="reduce max_tokens or check the model output",
            ),)
        payload: object = None
        if raw_out:
            try:
                payload = json.loads(raw_out)
            except ValueError:
                payload = None
        if not isinstance(payload, Mapping) or payload.get("schema") != "mukade.ask/1":
            stderr_tail = stderr_text.strip()[-400:]
            detail = stderr_tail or f"mukade exited with code {process.returncode}"
            return (), (Gap(
                kind=MODEL_ERROR_GAP_KIND,
                detail=f"mukade remote error at {self.endpoint}: {detail}",
                remedy="check that the local server is running and serving the configured UI model",
            ),)
        if not payload.get("ok") or process.returncode != 0:
            err = payload.get("error")
            msg = err.get("message") if isinstance(err, Mapping) else None
            detail = str(msg or stderr_text.strip()[-400:] or f"mukade exited with code {process.returncode}")
            return (), (Gap(
                kind=MODEL_ERROR_GAP_KIND,
                detail=f"mukade remote error at {self.endpoint}: {detail}",
                remedy="check that the local server is running and serving the configured UI model",
            ),)
        if payload.get("truncated"):
            return (), (Gap(
                kind=MODEL_ERROR_GAP_KIND,
                detail=f"mukade says the answer from {self.endpoint} was cut before its end: nothing of it is used",
                remedy="raise max_tokens or use a model with a longer output",
            ),)
        text = payload.get("text")
        if not isinstance(text, str):
            return (), (Gap(kind=MODEL_MALFORMED_GAP_KIND, detail="mukade response missing text"),)
        return parse_content(text, target_cls=UITarget, command_cls=StartCommand, gap_cls=Gap)
