"""Structural interfaces shared by the installed analysis components.

A parser consumes text. A reader consumes snapshot facts. A native source only
constructs commands and interprets replies. The runner owns their execution.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Literal, NotRequired, Protocol, TypedDict, runtime_checkable

if TYPE_CHECKING:
    from daodan.core.premap import Context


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
    stdout: str
    stderr: str
    returncode: int | None
    root: str
    gaps: NotRequired[list[dict]]


class CommandRunner(Protocol):
    def __call__(self, commands: list[NativeCommand], toolchains: Sequence[dict] = (),
                 refused: Sequence[dict] = ()) -> list[CommandResult]: ...


class FactSource(Protocol):
    NAME: str
    VERSION: str
    RANK: str


@runtime_checkable
class StaticSource(FactSource, Protocol):
    def run(self, context: Context, /) -> FactResult | None: ...


@runtime_checkable
class NativeSource(FactSource, Protocol):
    def commands(self, context: Context, /) -> list[NativeCommand] | None: ...

    def read(self, context: Context, commands: list[NativeCommand], results: list[CommandResult],
             /) -> FactResult | None: ...


class ObservationPlan(TypedDict):
    runs: list[dict]
    gaps: list[dict]


class Observation(ObservationPlan):
    state: Literal["ran"]
    sites: list[dict]


class ObservationFailure(TypedDict):
    state: Literal["gap", "failed"]
    cause: str
    remedy: str


@runtime_checkable
class Observer(Protocol):
    NAME: str
    VERSION: str
    LANGUAGES: tuple[str, ...]

    def plan(self, record: dict, files: list[str], read: Callable[[str], str], /) -> ObservationPlan: ...

    def observe(self, project: Path, planned: ObservationPlan, out_dir: Path, engine,
                /) -> Observation | ObservationFailure: ...

    def external(self, callee: dict, /) -> dict: ...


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
