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


class ParserRegistry:
    """Group file inputs once per parser, even when it owns several extensions."""

    def __init__(self, sheets: dict[str, ItemParser], components: tuple[ItemParser, ...]):
        self.sheets = sheets
        self.components = components
        self.items = (*sheets.values(), *components)
        self.by_suffix = {}
        scripts = set()
        for parser in self.items:
            if not isinstance(parser, ItemParser) or not callable(parser.index) or not parser.SUFFIXES:
                raise TypeError("expected an item parser with file extensions")
            if parser.SCRIPT in scripts:
                raise ValueError(f"duplicate parser {parser.SCRIPT}")
            scripts.add(parser.SCRIPT)
            for suffix in parser.SUFFIXES:
                if (not isinstance(suffix, str) or not suffix.startswith(".") or len(suffix) < 2
                        or "." in suffix[1:] or suffix != suffix.lower() or suffix in self.by_suffix):
                    raise ValueError(f"duplicate or invalid parser extension {suffix}")
                self.by_suffix[suffix] = parser
        self.dialects = {suffix[1:]: dialect for dialect, parser in sheets.items() for suffix in parser.SUFFIXES}
        self.stylesheets = tuple("." + name for name in self.dialects)
        self.component_files = {suffix: parser for parser in components for suffix in parser.SUFFIXES}

    def group(self, files: list[str]) -> dict[Path, list[str]]:
        groups = {parser.SCRIPT: [] for parser in self.items}
        for rel in files:
            _, dot, suffix = rel.rpartition(".")
            if dot and (parser := self.by_suffix.get("." + suffix.lower())):
                groups[parser.SCRIPT].append(rel)
        return groups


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
