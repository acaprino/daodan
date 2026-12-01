"""Stdlib HTTP `Model` client for a local OpenAI-compatible `llama-server` (`daodan.ui`).

Standard library only: zero dependencies on `daodan.core` or third-party HTTP libraries.
Sends the pre-Step-7 `ContextPacket` (or normalized stack) to `/v1/chat/completions` with a
strict JSON Schema (`response_format`), parses `UITarget` and `Gap` objects defensively, and
restricts endpoints to loopback addresses by default to prevent SSRF.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

from .context import ContextPacket

ENV_URL = "DAODAN_UI_MODEL_URL"
ENV_MODEL = "DAODAN_UI_MODEL_NAME"
ENV_API_KEY = "DAODAN_UI_MODEL_API_KEY"
DEFAULT_MODEL_NAME = "daodan-ui"
DEFAULT_TIMEOUT = 30.0
MAX_RESPONSE_BYTES = 1_048_576
MODEL_ERROR_GAP_KIND = "ui_model_error"
MODEL_MALFORMED_GAP_KIND = "ui_model_malformed"
_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})

SYSTEM_PROMPT = (
    "You classify user-facing UI targets and start commands for software repositories from a "
    "daodan/ui-context/v1 packet. Return only valid JSON matching the schema. "
    "Emit targets only for runnable user interfaces (kind: app, docs, or workbench; surface: "
    "web, webview, desktop, tui, android, ios, or windows). Return an empty targets list for "
    "pure libraries, CLIs, or headless backend APIs. Every command argv must be directly grounded "
    "in the provided manifests, orchestration files, or README without shell chaining."
)


def response_schema(ui_kinds: Sequence[str], surfaces: Sequence[str]) -> dict[str, object]:
    """Build the strict JSON Schema passed in `llama-server`'s `response_format`."""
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
        "required": ["technology", "kind", "surface", "root", "command"],
        "properties": {
            "name": {"anyOf": [{"type": "null"}, {"type": "string", "minLength": 1}]},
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
            "remedy": {"anyOf": [{"type": "null"}, {"type": "string", "minLength": 1}]},
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["targets"],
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


@dataclass(frozen=True, slots=True)
class LlamaServerModel:
    """`daodan.ui.Model` implementation backed by a local OpenAI-compatible `llama-server`."""

    endpoint: str
    model_name: str = DEFAULT_MODEL_NAME
    timeout: float = DEFAULT_TIMEOUT
    api_key: str | None = None
    allow_remote: bool = False
    max_tokens: int = 1024

    def __post_init__(self) -> None:
        object.__setattr__(self, "endpoint", _validate_endpoint(self.endpoint, allow_remote=self.allow_remote))
        if not isinstance(self.model_name, str) or not self.model_name.strip():
            raise ValueError("model_name must be a non-empty string")
        if isinstance(self.timeout, bool) or not isinstance(self.timeout, (int, float)) or self.timeout <= 0:
            raise ValueError("timeout must be a positive number of seconds")
        if isinstance(self.max_tokens, bool) or not isinstance(self.max_tokens, int) or self.max_tokens < 64:
            raise ValueError("max_tokens must be an integer >= 64")

    @classmethod
    def from_env(cls) -> LlamaServerModel | None:
        """Build a `LlamaServerModel` from `DAODAN_UI_MODEL_URL`, or return None when unset."""
        raw_url = os.environ.get(ENV_URL, "").strip()
        if not raw_url:
            return None
        model_name = os.environ.get(ENV_MODEL, "").strip() or DEFAULT_MODEL_NAME
        api_key = os.environ.get(ENV_API_KEY, "").strip() or None
        return cls(endpoint=raw_url, model_name=model_name, api_key=api_key)

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def health(self, *, timeout: float = 2.0) -> bool:
        """Return True if `GET <endpoint>/health` answers HTTP 200."""
        request = urllib.request.Request(f"{self.endpoint}/health", method="GET")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as resp:
                return int(getattr(resp, "status", 0)) == 200
        except (urllib.error.URLError, TimeoutError, OSError):
            return False

    def build_payload(
        self,
        stack: Sequence[Any],
        *,
        context: ContextPacket | None = None,
        ui_kinds: Sequence[str],
        surfaces: Sequence[str],
    ) -> dict[str, object]:
        """Construct the deterministic `/v1/chat/completions` JSON request body."""
        user_body: dict[str, object] = (
            context.to_dict() if context is not None else {"stack": [entry.to_dict() for entry in stack]}
        )
        return {
            "model": self.model_name,
            "temperature": 0.0,
            "max_tokens": self.max_tokens,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(user_body, ensure_ascii=False, separators=(",", ":"))},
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

    def parse_response(
        self,
        body: Mapping[str, object],
        *,
        target_cls: type[Any],
        command_cls: type[Any],
        gap_cls: type[Any],
    ) -> tuple[tuple[Any, ...], tuple[Any, ...]]:
        """Parse an OpenAI-compatible chat completion JSON object into `(targets, gaps)`."""
        choices = body.get("choices")
        if not isinstance(choices, Sequence) or not choices or not isinstance(choices[0], Mapping):
            return (), (gap_cls(kind=MODEL_MALFORMED_GAP_KIND, detail="llama-server response missing choices[0]"),)
        message = choices[0].get("message")
        content = message.get("content") if isinstance(message, Mapping) else None
        if not isinstance(content, str) or not content.strip():
            return (), (gap_cls(kind=MODEL_MALFORMED_GAP_KIND, detail="llama-server response missing message.content"),)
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
            try:
                raw_cmd = item.get("command")
                cmd = None
                if raw_cmd is not None:
                    if not isinstance(raw_cmd, Mapping):
                        raise ValueError("command must be an object or null")
                    cmd = command_cls(
                        argv=raw_cmd.get("argv"),
                        cwd=raw_cmd.get("cwd", "."),
                        port=raw_cmd.get("port"),
                    )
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

    def __call__(
        self,
        stack: tuple[Any, ...],
        *,
        context: ContextPacket | None = None,
        root: Path | None = None,
    ) -> tuple[tuple[Any, ...], tuple[Any, ...]]:
        from . import Gap, StartCommand, SURFACES, UI_KINDS, UITarget

        payload = self.build_payload(stack, context=context, ui_kinds=UI_KINDS, surfaces=SURFACES)
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            f"{self.endpoint}/v1/chat/completions",
            data=data,
            headers=self._headers(),
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as resp:
                raw = resp.read(MAX_RESPONSE_BYTES + 1)
        except urllib.error.HTTPError as error:
            return (), (Gap(
                kind=MODEL_ERROR_GAP_KIND,
                detail=f"llama-server HTTP {error.code} at {self.endpoint}",
                remedy="check that llama-server is running and serving the configured UI model",
            ),)
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            return (), (Gap(
                kind=MODEL_ERROR_GAP_KIND,
                detail=f"llama-server unreachable at {self.endpoint}: {type(error).__name__}",
                remedy="start llama-server locally or unset DAODAN_UI_MODEL_URL to use stub mode",
            ),)
        if len(raw) > MAX_RESPONSE_BYTES:
            return (), (Gap(
                kind=MODEL_ERROR_GAP_KIND,
                detail=f"llama-server response exceeded {MAX_RESPONSE_BYTES} bytes",
                remedy="reduce max_tokens or check the model output",
            ),)
        try:
            body = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as error:
            return (), (Gap(
                kind=MODEL_MALFORMED_GAP_KIND,
                detail=f"llama-server returned non-JSON body: {error}",
            ),)
        if not isinstance(body, Mapping):
            return (), (Gap(kind=MODEL_MALFORMED_GAP_KIND, detail="llama-server JSON body must be an object"),)
        return self.parse_response(body, target_cls=UITarget, command_cls=StartCommand, gap_cls=Gap)
