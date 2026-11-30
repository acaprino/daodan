"""Strategy, Adapter, and Template contracts for Step 6 (`link_calls`) SCIP and stylesheet analyzers.

Unifies the implicit module-attribute conventions across `daodan/core/indexers/*.py` behind explicit frozen
descriptors (`ContainerPolicy`, `AnalyzerDescriptor`, `TraversalHooks`) and a `CodeGraphStrategy` Protocol.
`ModuleIndexerAdapter` wraps any indexer module without breaking existing call sites while ensuring `reads_languages`
(including `SNAPSHOT_LANGUAGES`) is always the single source of truth for both planning and cache-key invalidation.
Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

import functools
import hashlib
import importlib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from daodan.core.router import Router


@dataclass(frozen=True)
class ContainerPolicy:
    """Isolation contract for an analyzer stage."""

    required: bool = True
    cap_drop_all: bool = True
    unprivileged: bool = False
    entrypoint: str | None = None


@dataclass(frozen=True)
class AnalyzerDescriptor:
    """Declarative metadata for one code-graph analyzer."""

    name: str
    indexer: str
    emits_languages: tuple[str, ...]
    reads_languages: tuple[str, ...]
    unit_kinds: frozenset[str]
    policy: ContainerPolicy
    min_free: int


@dataclass(frozen=True)
class TraversalHooks:
    """Optional SCIP traversal extension points supplied by a language adapter."""

    prepare: Callable | None = None
    hops: Callable | None = None
    same_range: Callable | None = None
    classify: Callable | None = None
    unanswered: Callable | None = None
    static: Callable | None = None
    refine: Callable | None = None
    missing: Callable | None = None
    tasks: Callable | None = None
    answers: Callable | None = None

    @classmethod
    def from_module(cls, module: Any) -> TraversalHooks:
        """Extract optional traversal hooks from an indexer module or test stub."""
        return cls(
            prepare=getattr(module, "prepare", None),
            hops=getattr(module, "hops", None),
            same_range=getattr(module, "same_range", None),
            classify=getattr(module, "classify", None),
            unanswered=getattr(module, "unanswered", None),
            static=getattr(module, "static", None),
            refine=getattr(module, "refine", None),
            missing=getattr(module, "missing", None),
            tasks=getattr(module, "tasks", None),
            answers=getattr(module, "answers", None),
        )


@runtime_checkable
class CodeGraphStrategy(Protocol):
    """Strategy contract implemented by every Step 6 code-graph analyzer."""

    @property
    def descriptor(self) -> AnalyzerDescriptor: ...

    def version(self) -> str: ...

    def structure(self, premap_record: dict) -> dict: ...

    def index(self, project_dir: Path, work_dir: Path, **options: Any) -> dict: ...

    def hooks(self) -> TraversalHooks: ...


class ModuleIndexerAdapter:
    """Adapter turning a declarative `indexers.<name>` module into a `CodeGraphStrategy`."""

    def __init__(self, indexer_name: str, module: Any | None = None):
        self._indexer_name = indexer_name
        self._module = module if module is not None else importlib.import_module(f"daodan.core.indexers.{indexer_name}")
        emits = tuple(self._module.LANGUAGES)
        snapshot_langs = tuple(getattr(self._module, "SNAPSHOT_LANGUAGES", ()))
        reads = tuple(dict.fromkeys((*emits, *snapshot_langs)))
        self._descriptor = AnalyzerDescriptor(
            name=self._module.NAME,
            indexer=indexer_name,
            emits_languages=emits,
            reads_languages=reads,
            unit_kinds=frozenset(self._module.UNIT_KINDS),
            policy=ContainerPolicy(required=bool(self._module.NEEDS_CONTAINER)),
            min_free=int(self._module.MIN_FREE),
        )

    @property
    def module(self) -> Any:
        return self._module

    @property
    def descriptor(self) -> AnalyzerDescriptor:
        return self._descriptor

    def version(self) -> str | None:
        from daodan.core import engine_tools
        if self._indexer_name in ("java", "kotlin"):
            from daodan.core.indexers import jvm
            return str(jvm.VERSION)
        if self._indexer_name == "rust":
            return str(engine_tools.RUST_ANALYZER_RELEASE)
        if self._indexer_name == "csharp":
            return str(self._module.BUILD)
        raw = getattr(self._module, "VERSION", None)
        return str(raw) if raw is not None else None

    def expected_version(self, indexer_record: dict | None = None) -> str | None:
        """The exact expected version pin for an edge-store entry (`engine_pass.from_source`)."""
        if self._indexer_name == "css":
            versions = (indexer_record or {}).get("versions")
            if not isinstance(versions, str) or not versions:
                return None
            return hashlib.sha256(versions.encode()).hexdigest()[:12]
        return self.version()

    def structure(self, premap_record: dict) -> dict:
        fn = getattr(self._module, "structure", None)
        return fn(premap_record) if callable(fn) else {}

    def index(self, project_dir: Path, work_dir: Path, **options: Any) -> dict:
        return self._module.index(project_dir, work_dir, **options)

    def hooks(self) -> TraversalHooks:
        return TraversalHooks.from_module(self._module)


@functools.cache
def adapter_for(indexer_name: str) -> ModuleIndexerAdapter:
    """Cached `ModuleIndexerAdapter` for `indexer_name`."""
    return ModuleIndexerAdapter(indexer_name)


def build_analyzer_router() -> Router[str, CodeGraphStrategy]:
    """Build a `Router` mapping each emitted language to its owning `CodeGraphStrategy`."""
    from daodan.core import indexers
    router: Router[str, CodeGraphStrategy] = Router("analyzers")
    for module in indexers.analyzers():
        indexer_name = module.__name__.rsplit(".", 1)[-1]
        adapter = adapter_for(indexer_name)
        for language in adapter.descriptor.emits_languages:
            if language not in router:
                router.register(language, adapter)
    return router
