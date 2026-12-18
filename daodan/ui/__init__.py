"""Standalone UI detection and start-command resolution module (`daodan.ui`).

Takes the technology list recognized by `stack-analyser` (`stack.json`'s `found` list, a raw `stack-analyser`
component tree, or technology entries) and optionally a pre-Step-7 `ContextPacket` (module graph, edges, key
paths, and trimmed manifest/config snippets) to identify which UI targets exist, what kind and surface each has,
and the command required to start each one.

Standard library only: zero dependencies on `daodan.core`.
Until the dedicated small LLM is trained and wired in, `detect` runs as a deterministic black-box stub
returning `state="stub"`, no targets, and an explicit `ui_model_unavailable` gap.

CLI:
    daodan ui check
    daodan ui detect <stack-or-context.json | -> [--root DIR]
"""
from __future__ import annotations

import argparse
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
import json
from pathlib import Path
import sys
from typing import Protocol, TextIO

from .context import (
    CONTEXT_SCHEMA,
    MAX_SNIPPET_CHARS,
    ContextPacket,
    FileSnippet,
    ModuleEdge,
    ModuleNode,
    nonempty_str,
    relative_folder,
)
from .remote_model import (
    ENV_URL,
    MODEL_ERROR_GAP_KIND,
    MODEL_MALFORMED_GAP_KIND,
    RemoteModel,
    response_schema,
)
from .packet import (
    PROMPT_FILE_CHARS,
    PROMPT_MAX_CHARS,
    compact_prompt,
    prompt_command_grounded,
)
from .server import (
    ENV_GGUF_PATH,
    ENV_GGUF_SHA256,
    ENV_GGUF_URL,
    ENV_LLAMA_BIN,
    ENV_LLAMA_SHA256,
    ENV_LLAMA_URL,
    RUNTIME_ERROR_GAP_KIND,
    ManagedLlamaServer,
    download_verified,
    file_sha256,
    unpack_archive_safe,
    validate_sha256,
    verify_sha256,
)
from .validate import COMMAND_REJECTED_GAP_KIND, check_command

SCHEMA = "daodan/ui/v1"
SURFACES = ("web", "webview", "desktop", "tui", "android", "ios", "windows")
UI_KINDS = ("app", "docs", "workbench")
STATES = ("ran", "stub")
STUB_GAP_KIND = "ui_model_unavailable"
MAX_INPUT_BYTES = 32 * 1024 * 1024
RESPONSE_SCHEMA = response_schema(UI_KINDS, SURFACES)
_SIGN_OF = {"image": "package", "action": "package", "terraform": "package"}

__all__ = [
    "COMMAND_REJECTED_GAP_KIND",
    "CONTEXT_SCHEMA",
    "ContextPacket",
    "Detection",
    "ENV_GGUF_PATH",
    "ENV_GGUF_SHA256",
    "ENV_GGUF_URL",
    "ENV_LLAMA_BIN",
    "ENV_LLAMA_SHA256",
    "ENV_LLAMA_URL",
    "ENV_URL",
    "FileSnippet",
    "Gap",
    "RemoteModel",
    "MAX_INPUT_BYTES",
    "MAX_SNIPPET_CHARS",
    "MODEL_ERROR_GAP_KIND",
    "MODEL_MALFORMED_GAP_KIND",
    "ManagedLlamaServer",
    "Model",
    "ModuleEdge",
    "ModuleNode",
    "PROMPT_FILE_CHARS",
    "PROMPT_MAX_CHARS",
    "RESPONSE_SCHEMA",
    "RUNTIME_ERROR_GAP_KIND",
    "SCHEMA",
    "STATES",
    "STUB_GAP_KIND",
    "SURFACES",
    "StackEntry",
    "StackSign",
    "StartCommand",
    "UI_KINDS",
    "UITarget",
    "check",
    "compact_prompt",
    "detect",
    "download_verified",
    "file_sha256",
    "main",
    "normalize_context",
    "normalize_stack",
    "prompt_command_grounded",
    "unpack_archive_safe",
    "validate_command",
    "validate_sha256",
    "validate_targets",
    "verify_sha256",
]


def _optional_rel_path(value: object, field: str) -> str | None:
    if value is None:
        return None
    raw = nonempty_str(value, field).strip().removeprefix("/")
    return "." if not raw else relative_folder(raw, field)


def _positive_int(value: object, field: str, *, maximum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{field} must be a positive integer: {value!r}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{field} must be at most {maximum}: {value!r}")
    return value


@dataclass(frozen=True, slots=True)
class StackSign:
    """One piece of evidence reported for a recognized technology."""

    sign: str
    value: str
    path: str | None = None
    line: int | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "sign", nonempty_str(self.sign, "sign"))
        object.__setattr__(self, "value", nonempty_str(self.value, "value"))
        object.__setattr__(self, "path", _optional_rel_path(self.path, "path"))
        if self.line is not None:
            object.__setattr__(self, "line", _positive_int(self.line, "line"))

    def to_dict(self) -> dict[str, object]:
        out: dict[str, object] = {"sign": self.sign, "value": self.value}
        if self.path is not None:
            out["path"] = self.path
        if self.line is not None:
            out["line"] = self.line
        return out


@dataclass(frozen=True, slots=True)
class StackEntry:
    """One recognized technology passed to `daodan.ui` from `stack-analyser`."""

    id: str
    signs: tuple[StackSign, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "id", nonempty_str(self.id, "id"))
        if isinstance(self.signs, (str, bytes)) or not isinstance(self.signs, Sequence):
            raise ValueError("signs must be a sequence of StackSign")
        items = tuple(s if isinstance(s, StackSign) else _sign_from_mapping(s) for s in self.signs)
        object.__setattr__(self, "signs", items)

    def to_dict(self) -> dict[str, object]:
        return {"id": self.id, "signs": [sign.to_dict() for sign in self.signs]}


@dataclass(frozen=True, slots=True)
class StartCommand:
    """The command identified by `daodan.ui` to launch one UI target."""

    argv: tuple[str, ...]
    cwd: str = "."
    port: int | None = None

    def __post_init__(self) -> None:
        if isinstance(self.argv, (str, bytes)) or not isinstance(self.argv, Sequence) or not self.argv:
            raise ValueError("argv must be a non-empty sequence of command words")
        words = tuple(nonempty_str(word, "argv item") for word in self.argv)
        object.__setattr__(self, "argv", words)
        object.__setattr__(self, "cwd", relative_folder(self.cwd, "cwd"))
        if self.port is not None:
            object.__setattr__(self, "port", _positive_int(self.port, "port", maximum=65535))

    def to_dict(self) -> dict[str, object]:
        out: dict[str, object] = {"argv": list(self.argv), "cwd": self.cwd}
        if self.port is not None:
            out["port"] = self.port
        return out


@dataclass(frozen=True, slots=True)
class UITarget:
    """A UI identified by `daodan.ui`, with its surface and start command."""

    technology: str
    kind: str
    surface: str
    root: str = "."
    command: StartCommand | None = None
    name: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "technology", nonempty_str(self.technology, "technology"))
        if self.kind not in UI_KINDS:
            raise ValueError(f"kind must be one of {', '.join(UI_KINDS)}: {self.kind!r}")
        if self.surface not in SURFACES:
            raise ValueError(f"surface must be one of {', '.join(SURFACES)}: {self.surface!r}")
        object.__setattr__(self, "root", relative_folder(self.root, "root"))
        if self.command is not None and not isinstance(self.command, StartCommand):
            raise ValueError("command must be a StartCommand or None")
        if self.name is not None:
            object.__setattr__(self, "name", nonempty_str(self.name, "name"))

    def to_dict(self) -> dict[str, object]:
        out: dict[str, object] = {
            **({"name": self.name} if self.name is not None else {}),
            "technology": self.technology,
            "kind": self.kind,
            "surface": self.surface,
            "root": self.root,
            "command": None if self.command is None else self.command.to_dict(),
        }
        return out


@dataclass(frozen=True, slots=True)
class Gap:
    """Explicit gap emitted when `daodan.ui` cannot classify or start a UI."""

    kind: str
    detail: str
    remedy: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "kind", nonempty_str(self.kind, "kind"))
        object.__setattr__(self, "detail", nonempty_str(self.detail, "detail"))
        if self.remedy is not None:
            object.__setattr__(self, "remedy", nonempty_str(self.remedy, "remedy"))

    def to_dict(self) -> dict[str, object]:
        out: dict[str, object] = {"kind": self.kind, "detail": self.detail}
        if self.remedy is not None:
            out["remedy"] = self.remedy
        return out


@dataclass(frozen=True, slots=True)
class Detection:
    """Complete immutable output of `daodan.ui.detect`."""

    state: str
    stack: tuple[StackEntry, ...]
    targets: tuple[UITarget, ...] = ()
    gaps: tuple[Gap, ...] = ()

    def __post_init__(self) -> None:
        if self.state not in STATES:
            raise ValueError(f"state must be one of {', '.join(STATES)}: {self.state!r}")
        object.__setattr__(self, "stack", tuple(self.stack))
        object.__setattr__(self, "targets", tuple(self.targets))
        object.__setattr__(self, "gaps", tuple(self.gaps))
        if not all(isinstance(e, StackEntry) for e in self.stack):
            raise ValueError("stack must contain StackEntry items")
        if not all(isinstance(t, UITarget) for t in self.targets):
            raise ValueError("targets must contain UITarget items")
        if not all(isinstance(g, Gap) for g in self.gaps):
            raise ValueError("gaps must contain Gap items")

    def to_dict(self) -> dict[str, object]:
        return {
            "schema": SCHEMA,
            "state": self.state,
            "stack": [entry.to_dict() for entry in self.stack],
            "targets": [target.to_dict() for target in self.targets],
            "gaps": [gap.to_dict() for gap in self.gaps],
        }


class Model(Protocol):
    """Callable boundary for the small LLM backing `daodan.ui`."""

    def __call__(
        self,
        stack: tuple[StackEntry, ...],
        *,
        context: ContextPacket | None = None,
        root: Path | None = None,
    ) -> tuple[Sequence[UITarget], Sequence[Gap]]: ...


def _sign_from_mapping(item: object) -> StackSign:
    if not isinstance(item, Mapping):
        raise ValueError("sign must be a mapping or StackSign")
    raw_kind = item.get("sign") or item.get("kind")
    sign = _SIGN_OF.get(str(raw_kind), raw_kind)
    line = item.get("line")
    return StackSign(
        sign=sign,  # type: ignore[arg-type]
        value=item.get("value"),  # type: ignore[arg-type]
        path=item.get("path"),  # type: ignore[arg-type]
        line=None if line == 0 else line,  # type: ignore[arg-type]
    )


def _signs_from_component_tree(payload: Mapping[str, object]) -> tuple[StackEntry, ...]:
    grouped: dict[str, dict[tuple[str, str, str | None, int | None], StackSign]] = {}
    pending: list[object] = [payload]
    while pending:
        node = pending.pop()
        if not isinstance(node, Mapping):
            raise ValueError("stack-analyser component must be an object")
        children = node.get("childs") or ()
        evidence = node.get("evidence") or ()
        if isinstance(children, (str, bytes)) or not isinstance(children, Sequence):
            raise ValueError("component childs must be a list")
        if isinstance(evidence, (str, bytes)) or not isinstance(evidence, Sequence):
            raise ValueError("component evidence must be a list")
        pending.extend(children)
        for raw in evidence:
            if not isinstance(raw, Mapping):
                raise ValueError("evidence item must be an object")
            tech = raw.get("tech")
            kind = raw.get("kind")
            if not tech or kind in ("extension", "host", "env"):
                continue
            sign = _sign_from_mapping(raw)
            key = (sign.sign, sign.value, sign.path, sign.line)
            grouped.setdefault(nonempty_str(tech, "tech"), {})[key] = sign
    return tuple(
        StackEntry(
            id=ident,
            signs=tuple(sorted(signs.values(), key=lambda s: (s.sign, s.path or "", s.line or 0, s.value))),
        )
        for ident, signs in sorted(grouped.items())
    )


def normalize_stack(stack: object) -> tuple[StackEntry, ...]:
    """Normalize `stack.json`, a `stack-analyser` payload, or an entry list into sorted `StackEntry` items."""
    if isinstance(stack, ContextPacket):
        return normalize_stack(stack.stack)
    if isinstance(stack, Mapping):
        if "found" in stack:
            stack = stack["found"]
        elif "evidence" in stack or "childs" in stack:
            return _signs_from_component_tree(stack)
        elif "stack" in stack:
            stack = stack["stack"]
        else:
            raise ValueError("stack mapping must hold 'found', 'stack', or stack-analyser 'evidence'/'childs'")
    if isinstance(stack, (str, bytes)) or not isinstance(stack, Sequence):
        raise ValueError("stack must be a sequence of technologies or a stack record")
    merged: dict[str, dict[tuple[str, str, str | None, int | None], StackSign]] = {}
    for item in stack:
        if isinstance(item, StackEntry):
            entry = item
        elif isinstance(item, str):
            entry = StackEntry(id=item)
        elif isinstance(item, Mapping):
            ident = item.get("id") if "id" in item else item.get("tech")
            raw_signs = item.get("signs") or ()
            if isinstance(raw_signs, (str, bytes)) or not isinstance(raw_signs, Sequence):
                raise ValueError("entry signs must be a sequence")
            signs = tuple(_sign_from_mapping(s) for s in raw_signs
                          if not isinstance(s, Mapping) or s.get("strength") != "mentioned")
            if raw_signs and not signs:
                continue
            entry = StackEntry(id=ident, signs=signs)  # type: ignore[arg-type]
        else:
            raise ValueError("each stack item must be a StackEntry, technology id string, or mapping")
        if not entry.signs:
            merged.setdefault(entry.id, {})
        for sign in entry.signs:
            if sign.sign not in ("host", "env"):
                merged.setdefault(entry.id, {})[(sign.sign, sign.value, sign.path, sign.line)] = sign
    return tuple(
        StackEntry(
            id=ident,
            signs=tuple(sorted(signs.values(), key=lambda s: (s.sign, s.path or "", s.line or 0, s.value))),
        )
        for ident, signs in sorted(merged.items())
    )


def normalize_context(raw: object) -> ContextPacket:
    """Validate and normalize a `ContextPacket` or serialized `daodan/ui-context/v1` mapping."""
    if isinstance(raw, ContextPacket):
        return ContextPacket(
            stack=normalize_stack(raw.stack),
            modules=raw.modules,
            edges=raw.edges,
            paths=raw.paths,
            files=raw.files,
        )
    if not isinstance(raw, Mapping):
        raise ValueError("context must be a ContextPacket or mapping")
    schema = raw.get("schema")
    if schema is not None and schema != CONTEXT_SCHEMA:
        raise ValueError(f"context schema must be {CONTEXT_SCHEMA}: {schema!r}")
    raw_modules = raw.get("modules") or ()
    raw_edges = raw.get("edges") or ()
    raw_paths = raw.get("paths") or ()
    raw_files = raw.get("files") or ()
    for field_name, seq in (("modules", raw_modules), ("edges", raw_edges), ("paths", raw_paths), ("files", raw_files)):
        if isinstance(seq, (str, bytes)) or not isinstance(seq, Sequence):
            raise ValueError(f"context {field_name} must be a sequence")
    return ContextPacket(
        stack=normalize_stack(raw.get("stack") or ()),
        modules=tuple(m if isinstance(m, ModuleNode) else ModuleNode.from_dict(m) for m in raw_modules),
        edges=tuple(e if isinstance(e, ModuleEdge) else ModuleEdge.from_dict(e) for e in raw_edges),
        paths=tuple(raw_paths),  # type: ignore[arg-type]
        files=tuple(f if isinstance(f, FileSnippet) else FileSnippet.from_dict(f) for f in raw_files),
    )


def _is_context_mapping(value: object) -> bool:
    return isinstance(value, Mapping) and (
        value.get("schema") == CONTEXT_SCHEMA or ("modules" in value and "found" not in value)
    )


def _resolve_root(root: Path | str | None) -> Path | None:
    if root is None:
        return None
    text = str(root)
    if not text.strip() or "\x00" in text:
        raise ValueError("root must be a valid directory path")
    return Path(root).resolve()


def validate_command(
    command: StartCommand,
    *,
    context: ContextPacket | None = None,
    root: Path | str | None = None,
) -> str | None:
    """Validate one `StartCommand` for shell safety and project grounding; returns None if valid else reason."""
    if not isinstance(command, StartCommand):
        raise ValueError("command must be a StartCommand")
    resolved_root = _resolve_root(root)
    return check_command(command.argv, command.cwd, context=context, root=resolved_root)


def validate_targets(
    targets: Sequence[UITarget],
    *,
    context: ContextPacket | None = None,
    root: Path | str | None = None,
) -> tuple[tuple[UITarget, ...], tuple[Gap, ...]]:
    """Verify every target's `StartCommand`; strip rejected commands to None and emit `ui_command_rejected` gaps."""
    resolved_root = _resolve_root(root)
    kept: list[UITarget] = []
    gaps: list[Gap] = []
    for target in targets:
        if not isinstance(target, UITarget):
            raise ValueError("targets must contain UITarget items")
        if target.command is None:
            kept.append(target)
            continue
        reason = check_command(target.command.argv, target.command.cwd, context=context, root=resolved_root)
        if reason is None:
            kept.append(target)
            continue
        kept.append(
            UITarget(
                technology=target.technology,
                kind=target.kind,
                surface=target.surface,
                root=target.root,
                command=None,
                name=target.name,
            )
        )
        gaps.append(
            Gap(
                kind=COMMAND_REJECTED_GAP_KIND,
                detail=f"{target.root}: rejected start command {list(target.command.argv)!r}: {reason}",
                remedy="verify or enter the start command manually in the App",
            )
        )
    return tuple(kept), tuple(gaps)


def detect(
    stack: object,
    *,
    context: ContextPacket | Mapping[str, object] | None = None,
    root: Path | str | None = None,
    model: Model | None = None,
) -> Detection:
    """Identify UIs and their start commands from `stack` and optional pre-Step-7 `context`.

    When `model` is omitted, acts as a black-box stub until the dedicated small LLM is wired.
    """
    packet: ContextPacket | None = None
    if isinstance(stack, ContextPacket) or _is_context_mapping(stack):
        packet = normalize_context(stack)
        entries = normalize_stack(packet.stack)
    else:
        entries = normalize_stack(stack)
        if context is not None:
            packet = normalize_context(context)
    resolved_root = _resolve_root(root)
    if model is None:
        # shortcut: black-box stub returning no targets and ui_model_unavailable, upgrade when the trained small UI model is wired
        gap = Gap(
            kind=STUB_GAP_KIND,
            detail="daodan.ui runs as a black-box stub until the small UI model is trained and wired",
            remedy="set start commands in the project's commands list until the UI model is available",
        )
        return Detection(state="stub", stack=entries, targets=(), gaps=(gap,))
    if packet is not None:
        raw_targets, raw_gaps = model(entries, context=packet, root=resolved_root)
    else:
        raw_targets, raw_gaps = model(entries, root=resolved_root)
    validated_targets, cmd_gaps = validate_targets(raw_targets, context=packet, root=resolved_root)
    all_gaps = (*raw_gaps, *cmd_gaps)
    errored_without_targets = (
        not validated_targets
        and any(isinstance(g, Gap) and g.kind in (MODEL_ERROR_GAP_KIND, MODEL_MALFORMED_GAP_KIND) for g in all_gaps)
    )
    final_state = "stub" if errored_without_targets else "ran"
    return Detection(state=final_state, stack=entries, targets=validated_targets, gaps=all_gaps)


def check() -> list[str]:
    """Verify `daodan.ui` contract invariants; empty when healthy."""
    sample = detect(())
    problems: list[str] = []
    if sample.state not in STATES:
        problems.append(f"unexpected state: {sample.state!r}")
    if sample.to_dict().get("schema") != SCHEMA:
        problems.append(f"schema is not {SCHEMA}")
    return problems


def _read_input_bytes(source: str, stdin: TextIO) -> bytes:
    if source == "-":
        text = stdin.read(MAX_INPUT_BYTES + 1)
        data = text.encode("utf-8")
        if len(data) > MAX_INPUT_BYTES:
            raise ValueError(f"stdin exceeds {MAX_INPUT_BYTES} bytes")
        return data
    if "\x00" in source:
        raise ValueError("input file path contains NUL byte")
    path = Path(source)
    size = path.stat().st_size
    if size > MAX_INPUT_BYTES:
        raise ValueError(f"{path}: exceeds {MAX_INPUT_BYTES} bytes")
    return path.read_bytes()


def main(
    argv: Sequence[str] | None = None,
    *,
    prog: str = "python -m daodan.ui",
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
    mask: Callable[[str], str] | None = None,
) -> int:
    """CLI entry point for `daodan ui`. `mask` is the secret check every prompt goes through before a model reads it:
    `daodan ui` gives Daodan's, and without one a model receives nothing (`RemoteModel.prompt`)."""
    in_stream = sys.stdin if stdin is None else stdin
    out_stream = sys.stdout if stdout is None else stdout
    err_stream = sys.stderr if stderr is None else stderr

    parser = argparse.ArgumentParser(prog=prog, description="Daodan standalone UI detection module.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("check", help="Check daodan.ui contract invariants and stub readiness.")
    detect_parser = subparsers.add_parser("detect", help="Run UI detection on a stack.json or context packet JSON.")
    detect_parser.add_argument("stack", help="Path to stack.json, context packet JSON, or '-' for stdin.")
    detect_parser.add_argument("--root", default=None, help="Optional project root directory.")
    detect_parser.add_argument(
        "--model-url",
        default=None,
        help=f"Optional local OpenAI-compatible server base URL (defaults to ${ENV_URL} if set, else stub).",
    )
    detect_parser.add_argument(
        "--llama-bin",
        default=None,
        help="Optional prebuilt llama-server binary path (used with --gguf to manage a temporary local server).",
    )
    detect_parser.add_argument(
        "--gguf",
        default=None,
        help="Optional local GGUF model path (used with --llama-bin to manage a temporary local server).",
    )

    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    if args.command == "check":
        problems = check()
        if problems:
            for line in problems:
                err_stream.write(f"{line}\n")
            return 1
        out_stream.write("ok (stub: small UI model not wired)\n")
        return 0

    try:
        payload = json.loads(_read_input_bytes(args.stack, in_stream).decode("utf-8"))
        if bool(args.llama_bin) != bool(args.gguf):
            raise ValueError("--llama-bin and --gguf must be passed together")
        if args.llama_bin and args.gguf:
            with ManagedLlamaServer(Path(args.llama_bin), Path(args.gguf), mask=mask) as managed_model:
                result = detect(payload, root=args.root, model=managed_model)
        else:
            active_model = (RemoteModel(endpoint=args.model_url, mask=mask) if args.model_url
                            else RemoteModel.from_env(mask=mask))
            result = detect(payload, root=args.root, model=active_model)
    except (OSError, RuntimeError, UnicodeDecodeError, ValueError) as error:
        err_stream.write(f"{prog}: {error}\n")
        return 2
    out_stream.write(json.dumps(result.to_dict(), ensure_ascii=False, indent=2) + "\n")
    return 0
