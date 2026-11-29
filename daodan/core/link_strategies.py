"""Strategy + Router abstractions for cross-boundary links in Step 8 (`assemble_graph` / `flows.py`).

Decouples link resolution by boundary kind (HTTP routes, data stores, UI events, IPC commands) so framework-specific
adapters (e.g. Tauri IPC) live behind a uniform `BoundaryLinkStrategy` Protocol instead of hardcoded branches inside
generic link assembly (`docs/specs/architettura.md:66`). Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from router import Router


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

    def match(self, facts: Any, view: dict, rules: list[dict]) -> tuple[list[LinkMatch], list[dict]]:
        import edge_view
        matches: list[LinkMatch] = []
        gaps: list[dict] = []
        for ref in view.get("references") or ():
            if ref.get("kind") != "call":
                continue
            if not edge_view.into_command_sdk(ref):
                continue
            target = ref.get("target_id")
            if target:
                matches.append(LinkMatch(
                    kind=self.kind,
                    source=ref.get("caller") or ref["file"],
                    target=target,
                    site=f"{ref['file']}:{ref['span'][0]}",
                    confidence=ref.get("confidence") or "confirmed",
                    resolver="ipc-invoke",
                ))
        return matches, gaps


def default_link_router() -> LinkRouter:
    """Default router of registered pluggable boundary link adapters."""
    return LinkRouter((IpcCommandAdapter(),))
