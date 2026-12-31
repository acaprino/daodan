"""Daodan's standalone file-format register, Linguist base catalogue, and content language detection (`daodan.formats`).

Owns:
- `data/file-criteria.json` (`register`, `criteria`): the files step 1 collects, who needs each and for which technology.
- `data/file-formats.json` (`register`): what a collected file is: its language, a build file, a template.
- `data/linguist-catalog.json` (`catalog`): static base extracted from `github-linguist` YAML (`languages.yml`,
  `vendor.yml`, `documentation.yml`); no Linguist code or grammar is installed or executed.
- `data/language-rules.toml` + `rules/` (`detection`): content disambiguation for shared extensions (`.ts`, `.sql`, `.h`).

CLI:
    daodan formats check
    daodan formats build [--gem FILE]
    daodan formats criteria [--catalogue FILE] [--check]
"""
from __future__ import annotations

from . import register
from .register import (
    BUILD_FILES,
    COLLECTED,
    CRITERIA,
    DATA_DIR,
    LINGUIST_NAMES,
    PATH,
    PRESENTATION,
    READ_DOT_DIRECTORIES,
    SCHEMA,
    SOURCES,
    STACK_SOURCES,
)

_DETECTION_EXPORTS = frozenset({
    "CATALOGUE_PATH",
    "RULES_PATH",
    "Detection",
    "detect",
    "detect_language",
    "linguist_name",
    "linguist_type",
    "unambiguous_formats",
})

__all__ = [
    "BUILD_FILES",
    "CATALOGUE_PATH",
    "COLLECTED",
    "CRITERIA",
    "DATA_DIR",
    "Detection",
    "LINGUIST_NAMES",
    "PATH",
    "PRESENTATION",
    "READ_DOT_DIRECTORIES",
    "RULES_PATH",
    "SCHEMA",
    "SOURCES",
    "STACK_SOURCES",
    "detect",
    "detect_language",
    "linguist_name",
    "linguist_type",
    "register",
    "unambiguous_formats",
]


def __getattr__(name: str):
    if name in _DETECTION_EXPORTS:
        from . import detection
        return getattr(detection, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
