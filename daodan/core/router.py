"""Generic data-driven Router / Registry pattern for Daodan's engines, extractors, and link strategies.

Replaces scattered hardcoded dispatch dicts and `if/elif` chains with a small, type-safe registry backed by
`daodan/data/` catalogs. Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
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

    def handler(self, *keys: K) -> Callable[[T], T]:
        """Decorator registering one strategy under one or more keys."""
        def bind(target: T) -> T:
            for key in keys:
                self.register(key, target)
            return target
        return bind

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
        self._catalog: dict[str, tuple[str, ...]] = {
            ident: tuple(names) for ident, names in catalog.items()
        }
        self._gated: frozenset[str] = frozenset(item for items in self._catalog.values() for item in items)

    @classmethod
    def from_json(cls, name: str, path: Path, key_of: Callable[[T], str]) -> CatalogRouter[T]:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{name}: catalog {path} must be a JSON object")
        normalized = {k: (v if isinstance(v, list) else [v]) for k, v in data.items()}
        return cls(name, normalized, key_of)

    def select(self, sources: Iterable[T], detected: Iterable[str] | None) -> tuple[T, ...]:
        items = tuple(sources)
        if detected is None:
            return items
        wanted = {name for ident in detected for name in self._catalog.get(ident, ())}
        return tuple(src for src in items if self._key_of(src) not in self._gated or self._key_of(src) in wanted)
