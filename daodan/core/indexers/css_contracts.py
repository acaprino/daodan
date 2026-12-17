"""Contracts for native parsers used by the stylesheet analyzer, including embedded styles."""
from __future__ import annotations

from pathlib import Path
from typing import NotRequired, Protocol, TypedDict, runtime_checkable

from daodan.core.analysis_services import ParserRunner


class ItemIndex(TypedDict):
    indexer: dict | None
    sheets: NotRequired[dict[str, dict]]
    components: NotRequired[dict[str, dict]]


@runtime_checkable
class ItemParser(Protocol):
    SCRIPT: Path
    SUFFIXES: tuple[str, ...]

    def index(self, runner: ParserRunner, items: list[dict], /) -> ItemIndex: ...


class ProgramIndex(TypedDict):
    indexer: dict
    records: list[dict]
    missing: dict[str, str]
    run: dict


class UtilityIndex(TypedDict):
    indexer: dict
    valid: dict | None
    version: str | None
    error: str | None
    config: NotRequired[str | None]
    tokens: NotRequired[int]
