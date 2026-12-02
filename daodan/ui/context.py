"""Structured pre-Step-7 context packet for `daodan.ui` (module graph, stack, and relevant manifest snippets).

Standard library only: zero dependencies on `daodan.core`.
Excludes post-analysis reference nodes (`applicazione`, `schermata`, `dispositivo`, `flows`, and resolved `start`)
so training packets and runtime inference packets share the exact same schema without label leakage.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import posixpath

CONTEXT_SCHEMA = "daodan/ui-context/v1"
MAX_SNIPPET_CHARS = 32_000


def nonempty_str(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise ValueError(f"{field} must be a non-empty string without NUL bytes")
    return value


def relative_folder(value: object, field: str) -> str:
    text = nonempty_str(value, field).strip()
    has_drive = len(text) >= 2 and text[0].isascii() and text[0].isalpha() and text[1] == ":"
    if has_drive or text.startswith(("/", "\\")):
        raise ValueError(f"{field} must be a relative path inside the project: {value!r}")
    normalized = posixpath.normpath(text.replace("\\", "/"))
    if normalized == ".." or normalized.startswith("../"):
        raise ValueError(f"{field} escapes the project root: {value!r}")
    return normalized


def _string_tuple(values: object, field: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise ValueError(f"{field} must be a sequence of strings")
    return tuple(nonempty_str(v, f"{field} item") for v in values)


@dataclass(frozen=True, slots=True)
class ModuleNode:
    """One physical/build module from Daodan's pre-Step-7 module graph."""

    name: str
    root: str = "."
    tool: str | None = None
    manifest: str | None = None
    languages: tuple[str, ...] = ()
    technologies: tuple[str, ...] = ()
    libraries: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", nonempty_str(self.name, "module name"))
        object.__setattr__(self, "root", relative_folder(self.root, "module root"))
        if self.tool is not None:
            object.__setattr__(self, "tool", nonempty_str(self.tool, "module tool"))
        if self.manifest is not None:
            object.__setattr__(self, "manifest", relative_folder(self.manifest, "module manifest"))
        object.__setattr__(self, "languages", _string_tuple(self.languages, "languages"))
        object.__setattr__(self, "technologies", _string_tuple(self.technologies, "technologies"))
        object.__setattr__(self, "libraries", _string_tuple(self.libraries, "libraries"))

    def to_dict(self) -> dict[str, object]:
        out: dict[str, object] = {"name": self.name, "root": self.root}
        if self.tool is not None:
            out["tool"] = self.tool
        if self.manifest is not None:
            out["manifest"] = self.manifest
        if self.languages:
            out["languages"] = list(self.languages)
        if self.technologies:
            out["technologies"] = list(self.technologies)
        if self.libraries:
            out["libraries"] = list(self.libraries)
        return out

    @classmethod
    def from_dict(cls, raw: Mapping[str, object]) -> ModuleNode:
        if not isinstance(raw, Mapping):
            raise ValueError("module entry must be a mapping")
        return cls(
            name=raw.get("name"),  # type: ignore[arg-type]
            root=raw.get("root", "."),  # type: ignore[arg-type]
            tool=raw.get("tool"),  # type: ignore[arg-type]
            manifest=raw.get("manifest"),  # type: ignore[arg-type]
            languages=raw.get("languages") or (),  # type: ignore[arg-type]
            technologies=raw.get("technologies") or (),  # type: ignore[arg-type]
            libraries=raw.get("libraries") or (),  # type: ignore[arg-type]
        )


@dataclass(frozen=True, slots=True)
class ModuleEdge:
    """One dependency edge between two modules in the project graph."""

    source: str
    target: str
    kind: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "source", nonempty_str(self.source, "edge source"))
        object.__setattr__(self, "target", nonempty_str(self.target, "edge target"))
        object.__setattr__(self, "kind", nonempty_str(self.kind, "edge kind"))

    def to_dict(self) -> dict[str, str]:
        return {"source": self.source, "target": self.target, "kind": self.kind}

    @classmethod
    def from_dict(cls, raw: Mapping[str, object]) -> ModuleEdge:
        if not isinstance(raw, Mapping):
            raise ValueError("edge entry must be a mapping")
        return cls(
            source=raw.get("source"),  # type: ignore[arg-type]
            target=raw.get("target"),  # type: ignore[arg-type]
            kind=raw.get("kind"),  # type: ignore[arg-type]
        )


@dataclass(frozen=True, slots=True)
class FileSnippet:
    """Trimmed text of one relevant manifest, orchestration, or UI config file."""

    path: str
    content: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "path", relative_folder(self.path, "snippet path"))
        if not isinstance(self.content, str) or "\x00" in self.content:
            raise ValueError("snippet content must be a string without NUL bytes")
        if len(self.content) > MAX_SNIPPET_CHARS:
            raise ValueError(f"{self.path}: snippet content exceeds {MAX_SNIPPET_CHARS} characters")

    def to_dict(self) -> dict[str, str]:
        return {"path": self.path, "content": self.content}

    @classmethod
    def from_dict(cls, raw: Mapping[str, object]) -> FileSnippet:
        if not isinstance(raw, Mapping):
            raise ValueError("file snippet entry must be a mapping")
        return cls(path=raw.get("path"), content=raw.get("content"))  # type: ignore[arg-type]


@dataclass(frozen=True, slots=True)
class ContextPacket:
    """Complete pre-Step-7 input packet passed to the small UI model."""

    stack: tuple[object, ...] = ()
    modules: tuple[ModuleNode, ...] = ()
    edges: tuple[ModuleEdge, ...] = ()
    paths: tuple[str, ...] = ()
    files: tuple[FileSnippet, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "stack", tuple(self.stack))
        object.__setattr__(self, "modules", tuple(self.modules))
        object.__setattr__(self, "edges", tuple(self.edges))
        object.__setattr__(self, "paths", tuple(relative_folder(p, "context path") for p in self.paths))
        object.__setattr__(self, "files", tuple(self.files))
        if not all(isinstance(m, ModuleNode) for m in self.modules):
            raise ValueError("modules must contain ModuleNode items")
        if not all(isinstance(e, ModuleEdge) for e in self.edges):
            raise ValueError("edges must contain ModuleEdge items")
        if not all(isinstance(f, FileSnippet) for f in self.files):
            raise ValueError("files must contain FileSnippet items")

    def to_dict(self) -> dict[str, object]:
        return {
            "schema": CONTEXT_SCHEMA,
            "stack": [entry.to_dict() for entry in self.stack],  # type: ignore[attr-defined]
            "modules": [module.to_dict() for module in self.modules],
            "edges": [edge.to_dict() for edge in self.edges],
            "paths": list(self.paths),
            "files": [snippet.to_dict() for snippet in self.files],
        }
