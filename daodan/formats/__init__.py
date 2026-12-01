"""Daodan's standalone file-format register, Linguist base catalogue, and content language detection (`daodan.formats`).

Owns:
- `data/file-formats.json` (`register`): accepted languages, extensions, manifests, excluded directories, forbidden names.
- `data/linguist-catalog.json` (`catalog`): static base extracted from `github-linguist` YAML (`languages.yml`,
  `vendor.yml`, `documentation.yml`); no Linguist code or grammar is installed or executed.
- `data/language-rules.toml` + `rules/` (`detection`): content disambiguation for shared extensions (`.ts`, `.sql`, `.h`).

CLI:
    daodan formats check
    daodan formats build [--gem FILE]
"""
from __future__ import annotations

from . import register
from .register import (
    BUILD_FOLDERS,
    DATA_DIR,
    DEPENDENCY_DIRECTORIES,
    DOCUMENTS,
    FORBIDDEN,
    LINGUIST_NAMES,
    MAKEFILES,
    MANIFESTS,
    PATH,
    PRESENTATION,
    READ_DOT_DIRECTORIES,
    SCHEMA,
    SECRET_NAMES,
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
})

__all__ = [
    "BUILD_FOLDERS",
    "CATALOGUE_PATH",
    "DATA_DIR",
    "DEPENDENCY_DIRECTORIES",
    "DOCUMENTS",
    "Detection",
    "FORBIDDEN",
    "LINGUIST_NAMES",
    "MAKEFILES",
    "MANIFESTS",
    "PATH",
    "PRESENTATION",
    "READ_DOT_DIRECTORIES",
    "RULES_PATH",
    "SCHEMA",
    "SECRET_NAMES",
    "SOURCES",
    "STACK_SOURCES",
    "detect",
    "detect_language",
    "linguist_name",
    "linguist_type",
    "register",
]


def __getattr__(name: str):
    if name in _DETECTION_EXPORTS:
        from . import detection
        return getattr(detection, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
