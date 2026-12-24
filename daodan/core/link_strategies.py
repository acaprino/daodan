"""Strategy + Router abstractions for cross-boundary links in Step 8 (`assemble_graph` / `flows.py`).

Decouples link resolution by boundary kind (HTTP routes, data stores, UI events, IPC commands) so framework-specific
adapters (e.g. Tauri IPC) live behind a uniform `BoundaryLinkStrategy` Protocol instead of hardcoded branches inside
generic link assembly (`docs/concepts/flows-and-links.md`, «Connection points»). Zero regular expressions
(`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import functools
from typing import Any, Protocol, runtime_checkable

from daodan.core.router import Router


@dataclass(frozen=True)
class LinkMatch:
    """One resolved cross-boundary edge with explicit provenance and confidence."""

    kind: str
    source: str
    target: str
    site: str
    confidence: str = "confirmed"
    resolver: str = ""
    attributes: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class BoundaryLinkStrategy(Protocol):
    """Strategy resolving one boundary link kind (HTTP route, store R/W, UI event, IPC command)."""

    @property
    def kind(self) -> str: ...

    def match_ref(self, ref: dict, facts: Any, caller: str, site: str) -> tuple[LinkMatch | None, dict | None]: ...

    def match(self, facts: Any, view: dict, rules: list[dict]) -> tuple[list[LinkMatch], list[dict]]: ...


class LinkRouter:
    """Router dispatching cross-boundary link strategies in deterministic registration order."""

    def __init__(self, strategies: tuple[BoundaryLinkStrategy, ...] = ()):
        self._router: Router[str, BoundaryLinkStrategy] = Router("boundary_links")
        for strategy in strategies:
            self.register(strategy)

    def register(self, strategy: BoundaryLinkStrategy) -> BoundaryLinkStrategy:
        return self._router.register(strategy.kind, strategy)

    def strategies(self) -> tuple[BoundaryLinkStrategy, ...]:
        return self._router.values()

    def match_ref(self, ref: dict, facts: Any, caller: str, site: str) -> list[tuple[LinkMatch | None, dict | None]]:
        return [strategy.match_ref(ref, facts, caller, site) for strategy in self.strategies()]

    def resolve_all(self, facts: Any, view: dict, rules: list[dict]) -> tuple[list[LinkMatch], list[dict]]:
        matches: list[LinkMatch] = []
        gaps: list[dict] = []
        for strategy in self.strategies():
            found, strategy_gaps = strategy.match(facts, view, rules)
            matches.extend(found)
            gaps.extend(strategy_gaps)
        return matches, gaps


class IpcCommandAdapter:
    """Isolated IPC command link adapter encapsulating Tauri `invoke` / `#[tauri::command]` bindings outside generic code."""

    @property
    def kind(self) -> str:
        return "ipc_command"

    def match_ref(self, ref: dict, facts: Any, caller: str, site: str) -> tuple[LinkMatch | None, dict | None]:
        from daodan.core import edge_view
        if "tauri_command" not in ref:
            return None, None
        command = ref["tauri_command"]
        lexical = ref.get("lexical_target_id")
        declaration = facts.declarations.get(lexical) if facts is not None else None
        if (command and declaration and declaration["file"].endswith(".rs") and not edge_view.uncertainty(ref)
                and (ref.get("target_id") == lexical or edge_view.into_command_sdk(ref))):
            target = facts.node(lexical)
            if target is None:
                return None, {"site": site, "symbol": caller,
                              "reason": "Tauri invoke: target function has no graph node"}
            return LinkMatch(
                kind=self.kind,
                source=caller,
                target=target,
                site=site,
                confidence="dedotto",
                resolver="tauri-invoke",
                attributes={
                    "native": lexical,
                    "target_site": f"{declaration['file']}:{declaration['line']}",
                    "command": command,
                },
            ), None
        reason = ("Tauri invoke: command name is not a string literal" if command is None else
                  f"Tauri invoke: no unique registered destination proved for {command!r}")
        return None, {"site": site, "symbol": caller, "reason": reason}

    def match(self, facts: Any, view: dict, rules: list[dict]) -> tuple[list[LinkMatch], list[dict]]:
        matches: list[LinkMatch] = []
        gaps: list[dict] = []
        for ref in view.get("references") or ():
            if ref.get("kind") != "call":
                continue
            caller = (facts.node(ref["caller"]) if facts is not None and ref.get("caller") else None) or ref["file"]
            site = f"{ref['file']}:{ref['span'][0]}"
            found, gap = self.match_ref(ref, facts, caller, site)
            if found is not None:
                matches.append(found)
            if gap is not None:
                gaps.append(gap)
        return matches, gaps


@functools.cache
def default_link_router() -> LinkRouter:
    """Default router of registered pluggable boundary link adapters."""
    return LinkRouter((IpcCommandAdapter(),))
