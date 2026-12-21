"""Strategy, Adapter, and Template contracts for Step 5 (`link_calls`) SCIP and stylesheet analyzers.

One strategy serves planning, cache identity, native indexing and graph construction.
Module-specific declarations stay in the installed adapters. Only the stage owns the
container, cache and edge store.
"""
from __future__ import annotations

import functools
import importlib
from collections.abc import Callable
from dataclasses import dataclass, fields
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

if TYPE_CHECKING:
    from daodan.core.code_graph import Snapshot

from daodan.core.analysis_services import IndexResult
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
    snapshot_languages: tuple[str, ...] = ()
    models: tuple[str, ...] = ()
    suffixes: tuple[str, ...] = ()
    configs: tuple[str, ...] = ()
    helpers: tuple[str, ...] = ()
    parser: str = "tree_sitter"
    install: str | None = None
    release: str | None = None
    parsers: tuple[str, ...] = ()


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
    nothing_failed: Callable | None = None

    @classmethod
    def from_module(cls, module: Any) -> TraversalHooks:
        """Extract optional traversal hooks from an indexer module or test stub."""
        return cls(**{field.name: getattr(module, field.name, None) for field in fields(cls)})


@dataclass(frozen=True)
class GraphBatch:
    """One validated native result, converted to the two inputs of code_graph.write_store."""

    built: dict
    rows: dict
    quiet: frozenset[str] = frozenset()

    def check_languages(self, languages: tuple[str, ...]) -> None:
        """A stage must never publish another analyzer's graph or two versions of the same language."""
        if (self.built.keys() & self.rows.keys() or not (self.built.keys() | self.rows.keys()) <= set(languages)
                or not self.quiet.issubset(self.built)):
            raise ValueError("graph batch conflicts with the selected languages")


@runtime_checkable
class CodeGraphStrategy(Protocol):
    """Strategy contract implemented by every Step 5 code-graph analyzer."""

    @property
    def descriptor(self) -> AnalyzerDescriptor: ...

    def version(self) -> str | None: ...

    def expected_version(self, indexer_record: dict | None = None) -> str | None: ...

    def snapshot_options(self, snapshot: Snapshot) -> dict: ...

    def build(self, result: IndexResult, snapshot: Snapshot, resolver: str, *, languages: tuple[str, ...]) -> GraphBatch: ...

    def structure(self, premap_record: dict) -> dict: ...

    def index(self, project_dir: Path, work_dir: Path, **options: Any) -> IndexResult: ...

    def hooks(self) -> TraversalHooks: ...


class ModuleIndexerAdapter:
    """Adapter turning a declarative `indexers.<name>` module into a `CodeGraphStrategy`."""

    def __init__(self, indexer_name: str, module: Any | None = None):
        self._indexer_name = indexer_name
        self._module = module if module is not None else importlib.import_module(f"daodan.core.indexers.{indexer_name}")
        emits = tuple(self._module.LANGUAGES)
        snapshot_langs = tuple(getattr(self._module, "SNAPSHOT_LANGUAGES", ()))
        reads = tuple(dict.fromkeys((*emits, *snapshot_langs)))
        if not emits or len(set(emits)) != len(emits) or not all(isinstance(s, str) and s for s in emits):
            raise ValueError(f"{indexer_name}: invalid emitted languages")
        if not callable(getattr(self._module, "index", None)):
            raise TypeError(f"{indexer_name}: missing index()")
        self._descriptor = AnalyzerDescriptor(
            name=self._module.NAME,
            indexer=indexer_name,
            emits_languages=emits,
            reads_languages=reads,
            unit_kinds=frozenset(self._module.UNIT_KINDS),
            policy=ContainerPolicy(required=bool(self._module.NEEDS_CONTAINER)),
            min_free=int(self._module.MIN_FREE),
            snapshot_languages=snapshot_langs,
            models=tuple(getattr(self._module, "MODELS", ())),
            suffixes=tuple(getattr(self._module, "READS", ())),
            configs=tuple(getattr(self._module, "CONFIG_FILES", ())),
            helpers=tuple(getattr(self._module, "ADAPTER_FILES", ())),
            parser=getattr(self._module, "IMPORT", "tree_sitter"),
            install=getattr(self._module, "INSTALL", None),
            release=getattr(self._module, "VERSION", None),
            parsers=tuple(getattr(self._module, "PARSERS", ())),
        )

    @property
    def module(self) -> Any:
        return self._module

    @property
    def descriptor(self) -> AnalyzerDescriptor:
        return self._descriptor

    def version(self) -> str | None:
        raw = getattr(self._module, "INDEX_VERSION", getattr(self._module, "VERSION", None))
        return str(raw) if raw is not None else None

    def expected_version(self, indexer_record: dict | None = None) -> str | None:
        pin = getattr(self._module, "expected_version", None)
        return pin(indexer_record or {}) if pin else self.version()

    def snapshot_options(self, snapshot: Snapshot) -> dict:
        select = getattr(self._module, "snapshot_options", None)
        options = select(snapshot.checkout.values()) if select else {}
        suffixes = self.descriptor.suffixes
        if suffixes:
            copied = ()
            if getattr(self._module, "VENDORED_AS_DEPENDENCY", False):  # a library copied in is a package, not its code
                from daodan.core.service_registry import _is_excluded
                copied = tuple(item["path"] for item in snapshot.store.get("excluded") or ()
                               if isinstance(item, dict) and item.get("why") == "vendored" and item.get("path"))
            options["files"] = sorted(p for rel, p in snapshot.checkout.items() if Path(p).suffix.lower() in suffixes
                                      and not (copied and _is_excluded(rel, copied)))
        return options

    def structure(self, premap_record: dict) -> dict:
        fn = getattr(self._module, "structure", None)
        return fn(premap_record) if callable(fn) else {}

    def index(self, project_dir: Path, work_dir: Path, **options: Any) -> IndexResult:
        return self._module.index(project_dir, work_dir, **options)

    def hooks(self) -> TraversalHooks:
        return TraversalHooks.from_module(self._module)

    def build(self, result: IndexResult, snapshot: Snapshot, resolver: str, *, languages: tuple[str, ...]) -> GraphBatch:
        """Translate native output without owning the stage's cache, process or transaction."""
        from daodan.core import code_graph
        indexer = result.get("indexer") or {}
        graph = result.get("graph")
        if graph is not None:
            rows = getattr(self._module, "rows", None)
            if (not isinstance(graph, dict) or graph.get("language") not in languages
                    or not callable(rows) or result.get("indexes")):
                raise ValueError(f"{self.descriptor.name}: unexpected native graph")
            edges, holes, coverage = rows(graph, resolver)
            return GraphBatch({}, {graph["language"]: (edges, holes, coverage, indexer)})

        indexes = result.get("indexes")
        if not isinstance(indexes, (tuple, list)) or not indexes:
            raise ValueError(f"{self.descriptor.name}: missing SCIP index")
        index = code_graph.Index(snapshot.root)
        for item in indexes:
            if (not isinstance(item, (list, tuple)) or len(item) != 2 or not isinstance(item[0], (str, Path))
                    or not isinstance(item[1], str)):
                raise ValueError(f"{self.descriptor.name}: expected an index path and prefix")
            index.load(Path(item[0]), item[1])
        hooks = self.hooks()
        hops, traversal, _ = code_graph.adapter_traversal(hooks, index, snapshot)
        static = hooks.static(index) if hooks.static else None
        extra = (hooks.tasks(result.get("configs")),) if hooks.tasks else ()
        asked = (hooks.answers(result.get("answers")),) if hooks.answers else ()

        def refine(read, graph):
            hooks.refine(read, graph, *extra, *asked)

        built, quiet = {}, set()
        for language in languages:
            rels = sorted(snapshot.checkout[rel] for rel in snapshot.inventory
                          if snapshot.languages.get(rel) == language and rel in snapshot.checkout)
            if not rels:
                continue
            absent = [rel for rel in rels if rel not in index.documents]
            reasons = hooks.missing(index, absent, *extra) if hooks.missing and absent else {}
            built[language] = code_graph.build(index, snapshot, language, hops, indexer, reasons, traversal,
                                               static, refine=refine if hooks.refine else None)
            files = built[language][0]["files"]
            if not files["indexed"] and hooks.nothing_failed and all(
                    hooks.nothing_failed(item["reason"]) for item in files["missing"]):
                quiet.add(language)
        return GraphBatch(built, {}, frozenset(quiet))


@functools.cache
def adapter_for(indexer_name: str) -> CodeGraphStrategy:
    """Installed modules can specialize the standard adapter without changing routing or isolation."""
    module = importlib.import_module(f"daodan.core.indexers.{indexer_name}")
    factory = getattr(module, "STRATEGY", ModuleIndexerAdapter)
    strategy = factory(indexer_name, module)
    if not isinstance(strategy, CodeGraphStrategy):
        raise TypeError(f"{indexer_name}: invalid graph strategy")
    d = strategy.descriptor
    if (d.indexer, d.name, d.emits_languages, d.policy.required, d.min_free) != (
            indexer_name, module.NAME, tuple(module.LANGUAGES), module.NEEDS_CONTAINER, module.MIN_FREE):
        raise ValueError(f"{indexer_name}: strategy conflicts with analyzer declaration")
    return strategy


def strategies() -> tuple[CodeGraphStrategy, ...]:
    """Installed strategies, in the scheduler's memory order."""
    from daodan.core import indexers
    installed = tuple(adapter_for(module.__name__.rsplit(".", 1)[-1]) for module in indexers.analyzers())
    if len({s.descriptor.name for s in installed}) != len(installed):
        raise ValueError("duplicate graph analyzer name")
    return installed


def build_analyzer_router() -> Router[str, CodeGraphStrategy]:
    """Build a `Router` mapping each emitted language to its owning `CodeGraphStrategy`."""
    router: Router[str, CodeGraphStrategy] = Router("analyzers")
    for adapter in strategies():
        for language in adapter.descriptor.emits_languages:
            if language not in router:
                router.register(language, adapter)
    return router
