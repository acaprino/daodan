"""Structural interfaces shared by the installed analysis components.

A parser consumes text. A reader consumes snapshot facts. A native source only
constructs commands and interprets replies. The runner owns their execution.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Literal, NotRequired, Protocol, TypedDict, runtime_checkable


class Gap(Exception):
    """No engine can run here: what is missing and what makes it possible."""

    def __init__(self, cause: str, remedy: str, gaps: list[dict] = ()):
        super().__init__(cause)
        self.cause, self.remedy, self.gaps = cause, remedy, list(gaps)  # `gaps`: the declared gaps that say it


class FactContext:
    """What a source reads: the snapshot (`store`, `inventory`, hash-verified text) and its build modules
    (`module_derive.build_graph`, in memory: no `modules.json`); for a model command's source, `stated`, the facts
    the sources that ran before it state, joined (`compose` reads the steps `mercury_ci` reads)."""

    def __init__(self, manifest: Path, store, inventory=None):
        from daodan.core import modules
        self.manifest, self.store = Path(manifest), store
        self.root = Path(store["root"])
        self.inventory = inventory or modules._Inventory(store)
        self._graph = None
        self.stated: dict = {}
        self.stack: dict = {}

    @property
    def graph(self) -> dict:
        if self._graph is None:
            from daodan.core import module_derive
            self._graph = module_derive.build_graph(self.inventory)
        return self._graph


class FactResult(TypedDict, total=False):
    facts: dict[str, list[dict]]
    covers: dict
    gaps: list[dict]
    version: str


class NativeCommand(TypedDict):
    tool: str
    argv: list[str]
    cwd: NotRequired[str]
    phase: NotRequired[str]
    env: NotRequired[dict[str, str]]
    inputs: NotRequired[dict[str, str]]


class CommandResult(TypedDict):
    stdout: NotRequired[str]
    stderr: NotRequired[str]
    returncode: int | None
    root: NotRequired[str]
    memory: NotRequired[int]
    gaps: NotRequired[list[dict]]
    packages: NotRequired[list[str]]  # the Ubuntu packages its folder's configure lacked, installed before it ran


def memory_gb(result: CommandResult, least: int) -> str:
    """The GB of memory the run of `result` had (`memory`, `container.run_commands`), `least` (the tool's own, in GB)
    where it does not say."""
    return f"{(result.get('memory') or least * 2**30) / 2**30:g}"


def check_commands(commands: list[NativeCommand] | None) -> None:
    if commands is None:
        return
    if not isinstance(commands, (list, tuple)):
        raise TypeError("expected an ordered batch of native commands")
    for item in commands:
        if (not isinstance(item, dict) or not isinstance(item.get("tool"), str) or not item["tool"]
                or not isinstance(item.get("argv"), (list, tuple)) or not item["argv"]
                or not all(isinstance(word, str) for word in item["argv"])):
            raise ValueError("expected a native tool and its argument vector")


def quoted(text: str | None) -> str:
    """What a command printed (or a file holds), stripped, as a source quotes it in a gap: checked whole for secrets
    before the source cuts it. A run with no private value brings its streams back as printed, for the readers that
    parse them (`container.RunOutput`), and a token a cut leaves in part is of no shape a rule reads, so the check of the
    gap where the record keeps it (`premap._said`) would miss it. What the check cannot read is withheld."""
    from daodan.core import secret_mask  # it imports the container module, whose runner imports the sources
    try:
        return secret_mask.masked((text or "").strip(), "tool-output.txt")["text"]
    except Exception:  # noqa: BLE001 - a diagnostic can quote its input
        return secret_mask.UNAVAILABLE


def check_results(results: list[CommandResult], count: int) -> None:
    if not isinstance(results, (tuple, list)) or len(results) != count:
        raise ValueError(f"the runner must answer all {count} commands in order")
    for result in results:
        if (not isinstance(result, dict) or "returncode" not in result
                or (result["returncode"] is not None and type(result["returncode"]) is not int)
                or any(not isinstance(result.get(key, ""), str) for key in ("stdout", "stderr", "root"))):
            raise TypeError("invalid native command result")


class CommandRunner(Protocol):
    def __call__(self, commands: list[NativeCommand], toolchains: Sequence[dict] = (),
                 refused: Sequence[dict] = ()) -> list[CommandResult]: ...


class FactSource(Protocol):
    NAME: str
    VERSION: str
    RANK: str


@runtime_checkable
class StaticSource(FactSource, Protocol):
    def run(self, context: FactContext, /) -> FactResult | None: ...


@runtime_checkable
class NativeSource(FactSource, Protocol):
    def commands(self, context: FactContext, /) -> list[NativeCommand] | None: ...

    def read(self, context: FactContext, commands: list[NativeCommand], results: list[CommandResult],
             /) -> FactResult | None: ...


def fact_sources(*sources: StaticSource | NativeSource) -> tuple[StaticSource | NativeSource, ...]:
    """Validate the installed services once while keeping the original objects and join precedence."""
    names = set()
    for source in sources:
        name = getattr(source, "NAME", None)
        native = isinstance(source, NativeSource)
        if (not name or native == isinstance(source, StaticSource) or not source.VERSION
                or source.RANK not in ("reader", "scanner", "model")
                or not all(callable(fn) for fn in ((source.commands, source.read) if native else (source.run,)))):
            raise TypeError(f"invalid fact source {name!r}")
        if name in names:
            raise ValueError(f"duplicate fact source {name}")
        names.add(name)
    return sources


def describe_sources(sources) -> list[dict]:
    return [{"name": source.NAME, "version": source.VERSION, "rank": source.RANK,
             "kind": "native" if isinstance(source, NativeSource) else "static",
             **({"entry_kind": source.ENTRY_KIND} if hasattr(source, "ENTRY_KIND") else {})}
            for source in sources]


def source_inputs(sources, stack=None) -> list:
    """Bind the selected source order, implementation revisions and any stack inputs into the cache key."""
    result = []
    for source in sources:
        inputs = getattr(source, "stack_inputs", None)
        result.append([source.NAME, source.VERSION, source.RANK, isinstance(source, NativeSource),
                       getattr(source, "CACHE_KEYS", ()), inputs(stack or {}) if inputs else None])
    return result


def check_facts(result: FactResult | None, facets: dict) -> None:
    """Reject the entire source before a malformed row can affect another source or the join."""
    if result is None:
        return
    if not isinstance(result, dict):
        raise TypeError("expected a fact report")
    facts, covers = result.get("facts", {}), result.get("covers", {})
    if not isinstance(facts, dict) or not isinstance(covers, dict):
        raise TypeError("expected fact and coverage mappings")
    unknown = facts.keys() - facets.keys()
    if unknown:
        raise ValueError(f"no facet {', '.join(sorted(unknown))} in the record")
    for name, rows in facts.items():
        if not isinstance(rows, (list, tuple)) or not all(isinstance(row, dict) for row in rows):
            raise TypeError(f"invalid {name} rows")
        for row in rows:
            if "sources" in row or "_from" in row or "conflicts" in row:
                raise ValueError(f"{name}: reserved join field")
            if "config" in row and not isinstance(row["config"], dict):
                raise TypeError(f"{name}: invalid config")
    for paths in covers.values():
        if not isinstance(paths, (tuple, list, set)) or not all(isinstance(path, str) for path in paths):
            raise TypeError("invalid covered paths")
    if not isinstance(result.get("gaps", []), (list, tuple)):
        raise TypeError("expected a sequence of gaps")
    for gap in result.get("gaps", []):
        if not isinstance(gap, dict) or not isinstance(gap.get("kind"), str) or not gap["kind"]:
            raise TypeError("expected a gap with a kind")


ParserCall = tuple[Path, dict]
ParserReply = tuple[dict | None, dict]


class ParserRunner(Protocol):
    """Run an installed parser with a JSON payload. Return its data and the execution report."""
    def __call__(self, script: Path, payload: dict, /) -> ParserReply: ...


@runtime_checkable
class BatchParserRunner(ParserRunner, Protocol):
    def ask(self, calls: list[ParserCall], /) -> list[ParserReply]: ...


class IndexResult(TypedDict, total=False):
    """The native tool returns SCIP files, a native graph or an explicit failure."""
    indexer: dict
    indexes: list
    graph: dict
    runs: list[dict]
    gaps: list[dict]
    state: str
    reason: str
    install: str
    no_unit: bool
    errors: int
    configs: dict | list
    answers: str | None
    restores: dict
    tsconfig_extends: list


class ObservationPlan(TypedDict):
    runs: list[dict]
    gaps: list[dict]


def _check_rows(report: dict, group: str, *keys: str) -> None:
    rows = report.get(group)
    if not isinstance(rows, list) or not all(
            isinstance(row, dict) and all(isinstance(row.get(key), str) for key in keys) for row in rows):
        raise ValueError(f"invalid observation {group}")


def checked_plan(planned: ObservationPlan) -> ObservationPlan:
    """Check a recorder's plan before selection, cache lookup or execution."""
    if not isinstance(planned, dict):
        raise TypeError("expected an observation plan")
    _check_rows(planned, "runs", "root", "runner")
    _check_rows(planned, "gaps", "kind", "detail")
    return planned


class Observation(ObservationPlan):
    state: Literal["ran"]
    sites: list[dict]


class ObservationFailure(TypedDict):
    state: Literal["gap", "failed"]
    cause: str
    remedy: str
    gaps: NotRequired[list[dict]]


class StageResult(TypedDict):
    runs: list[dict]
    gaps: list[dict]


class AppResult(TypedDict):
    state: str
    apps: list[dict]
    gaps: list[dict]
    kept: int
    sites: NotRequired[list[dict]]
    reused: NotRequired[bool]
    cause: NotRequired[str]
    remedy: NotRequired[str]


def check_stages(report: StageResult, count: int) -> None:
    if not isinstance(report, dict):
        raise TypeError("expected stage results")
    _check_rows(report, "runs", "state")
    _check_rows(report, "gaps", "kind", "detail")
    if len(report["runs"]) != count or any(
            row["state"] not in ("passed", "failed", "not_started") for row in report["runs"]):
        raise ValueError("expected one outcome per selected stage")


def check_apps(report: AppResult) -> None:
    if (not isinstance(report, dict) or report.get("state") not in ("ran", "failed", "gap")
            or type(report.get("kept")) is not int or report["kept"] < 0
            or (report["state"] != "ran" and not (report.get("cause") and report.get("remedy")))):
        raise ValueError("invalid exploration result")
    _check_rows(report, "apps", "state")
    _check_rows(report, "gaps", "kind", "detail")


@runtime_checkable
class Observer(Protocol):
    NAME: str
    VERSION: str
    LANGUAGES: tuple[str, ...]

    def plan(self, record: dict, files: list[str], read: Callable[[str], str], /) -> ObservationPlan: ...

    def observe(self, project: Path, planned: ObservationPlan, out_dir: Path, engine,
                /) -> Observation | ObservationFailure: ...

    def external(self, callee: dict, /) -> dict: ...


@runtime_checkable
class ControlObserver(Observer, Protocol):
    """An observer that can decode server calls recorded while a UI control was pressed."""
    CONTROL_FAMILY: str

    def control_sites(self, control: dict, /) -> list[dict]: ...


def control_observers(observers: Sequence[Observer]) -> dict[str, ControlObserver]:
    result = {}
    for observer in observers:
        if not hasattr(observer, "CONTROL_FAMILY"):
            continue
        if not isinstance(observer, ControlObserver) or not observer.CONTROL_FAMILY or not callable(observer.control_sites):
            raise TypeError(f"{observer.NAME}: missing control recorder")
        if observer.CONTROL_FAMILY in result:
            raise ValueError(f"duplicate control recorder for {observer.CONTROL_FAMILY}")
        result[observer.CONTROL_FAMILY] = observer
    return result


def observer_registry(observers: Sequence[Observer]) -> dict[str, Observer]:
    """Plan and execute the same observers in declaration order. Distinct recorders may share languages."""
    registry = {}
    for observer in observers:
        if (not isinstance(observer, Observer) or not observer.NAME or not observer.VERSION or not observer.LANGUAGES
                or not all(callable(fn) for fn in (observer.plan, observer.observe, observer.external))):
            raise TypeError(f"invalid observer {getattr(observer, 'NAME', '?')}")
        if observer.NAME in registry:
            raise ValueError(f"duplicate observer {observer.NAME}")
        registry[observer.NAME] = observer
    return registry
