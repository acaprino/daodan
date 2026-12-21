"""Generic data-driven Router / Registry pattern for Daodan's engines, extractors, and link strategies.

Replaces scattered hardcoded dispatch dicts and `if/elif` chains with a small, type-safe registry backed by
`daodan/data/` catalogs. Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from typing import Generic, TypeVar

K = TypeVar("K")
T = TypeVar("T")


class Router(Generic[K, T]):
    """Ordered registry routing keys (languages, build tools, frameworks, link kinds) to strategies or adapters."""

    def __init__(self, name: str, entries: Iterable[tuple[K, T]] = ()):
        self.name = name
        self._by_key: dict[K, T] = {}
        for key, target in entries:
            self.register(key, target)

    def register(self, key: K, target: T) -> T:
        self._by_key[key] = target
        return target

    def get(self, key: K, default: T | None = None) -> T | None:
        return self._by_key.get(key, default)

    def require(self, key: K) -> T:
        if key not in self._by_key:
            raise KeyError(f"{self.name}: unknown route {key!r} (registered: {', '.join(map(str, self._by_key))})")
        return self._by_key[key]

    def keys(self) -> tuple[K, ...]:
        return tuple(self._by_key)

    def values(self) -> tuple[T, ...]:
        """Unique registered targets in registration order."""
        seen: set[int] = set()
        ordered: list[T] = []
        for target in self._by_key.values():
            ident = id(target)
            if ident not in seen:
                seen.add(ident)
                ordered.append(target)
        return tuple(ordered)

    def __contains__(self, key: object) -> bool:
        return key in self._by_key

    def __len__(self) -> int:
        return len(self._by_key)


class CatalogRouter(Generic[T]):
    """Routes a catalog mapping (e.g. `daodan/data/build-tools.json` or `READERS`) to ordered sources.

    When `detected` is None (the upstream recognizer did not run), every candidate source runs; when `detected` is a
    sequence of recognized IDs, any source claimed by the catalog runs only if at least one of its owning IDs is in
    `detected`, while unmapped universal sources (e.g. Noir, Renovate) always pass through in original order.
    """

    def __init__(self, name: str, catalog: Mapping[str, Iterable[str]], key_of: Callable[[T], str]):
        self.name = name
        self._key_of = key_of
        self._owners: dict[str, set[str]] = {}
        for ident, names in catalog.items():
            for source in names:
                self._owners.setdefault(source, set()).add(ident)

    def plan(self, sources: Iterable[T], detected: Iterable[str] | None, *,
             declarations: Mapping[str, set[str]] | None = None) -> tuple[tuple[T, ...], dict]:
        """Keep source order and record why a source was selected or left out."""
        tools = set(detected or ())
        selected, decisions = [], {}
        for source in sources:
            name = self._key_of(source)
            owners = self._owners.get(name)
            if not owners:
                reason = {"via": "universal"}
            elif detected is None:
                reason = {"via": "fallback"}
            elif matched := owners & tools:
                reason = {"via": "tool", "ids": sorted(matched)}
            elif declarations and name in declarations:
                reason = {"via": "declaration", "ecosystems": sorted(declarations[name])}
            else:
                reason = {"via": "skipped", "requires": sorted(owners)}
            decisions[name] = reason
            if reason["via"] != "skipped":
                selected.append(source)
        return tuple(selected), decisions

    def select(self, sources: Iterable[T], detected: Iterable[str] | None) -> tuple[T, ...]:
        return self.plan(sources, detected)[0]
