"""
Language adapter dispatch for the codebase mapping.

Maps file extensions to language adapters that implement the LanguageAdapter
base class. Each adapter provides structural extraction (classes, functions,
imports, external calls) and comment syntax info.

Readers are loaded lazily from the installed registry. The checkout supplies data only.
"""

from __future__ import annotations

from functools import cache
from importlib import import_module

from daodan.formats import SOURCES, detect_language, register
from daodan.formats.rules import header as _header_rule

from .base import (
    ClassInfo,
    ExternalCallInfo,
    FunctionInfo,
    ImportInfo,
    LanguageAdapter,
    NestedDefinition,
    ParameterInfo,
    ParseResult,
)
from .comments import CommentToken


def _core_parser(language: str):
    from . import _treesitter
    return _treesitter.get_parser(language)


_header_rule.PARSER = _core_parser

__all__ = [
    "LanguageAdapter",
    "ParameterInfo",
    "FunctionInfo",
    "ClassInfo",
    "ImportInfo",
    "ExternalCallInfo",
    "NestedDefinition",
    "ParseResult",
    "CommentToken",
    "Language",
    "detect_language",
    "get_adapter",
    "SUPPORTED_EXTENSIONS",
    "SUPPORTED_LANGUAGES",
]


# Canonical language identifiers used internally.
class Language:
    PYTHON = "python"
    JAVA = "java"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    SQL = "sql"
    PLSQL = "plsql"
    RUST = "rust"
    GO = "go"
    CSS = "css"
    KOTLIN = "kotlin"
    CSHARP = "csharp"
    VUE = "vue"
    SVELTE = "svelte"
    ASTRO = "astro"
    MARKUP = "markup"
    C = "c"
    CPP = "cpp"


# Canonical language -> installed reader module and its adapter. Shared readers
# expose a different instance for each grammar. Never derive an import path from project data.
READERS = {
    Language.PYTHON: ("python", "adapter"),
    Language.JAVA: ("java", "adapter"),
    Language.JAVASCRIPT: ("javascript", "adapter"),
    Language.TYPESCRIPT: ("typescript", "adapter"),
    Language.SQL: ("sql", "adapter"),
    Language.PLSQL: ("plsql", "adapter"),
    Language.RUST: ("rust", "adapter"),
    Language.GO: ("go", "adapter"),
    Language.CSS: ("stylesheet", "adapter"),
    Language.KOTLIN: ("kotlin", "adapter"),
    Language.CSHARP: ("csharp", "adapter"),
    Language.VUE: ("sfc", "vue_adapter"),
    Language.SVELTE: ("sfc", "svelte_adapter"),
    Language.ASTRO: ("sfc", "astro_adapter"),
    Language.MARKUP: ("markup", "adapter"),
    Language.C: ("cfamily", "c_adapter"),
    Language.CPP: ("cfamily", "cpp_adapter"),
}
SUPPORTED_LANGUAGES = tuple(READERS)
# Every file read with symbols. The keys are the registry's ids, which are not always the names above.
PROJECT_FILES = {
    **{language: register.sources(language) for language in (
        Language.PYTHON, Language.JAVA, Language.JAVASCRIPT, Language.TYPESCRIPT, Language.RUST, Language.CSS,
        Language.KOTLIN, Language.CSHARP, Language.VUE, Language.ASTRO, Language.C)},
    "golang": register.sources(Language.GO), "cplusplus": register.sources(Language.CPP),
    "sveltejs": register.sources(Language.SVELTE),
    None: register.sources(Language.SQL, Language.PLSQL, Language.MARKUP),
}
SUPPORTED_EXTENSIONS: dict[str, str] = SOURCES


def get_adapter(language: str) -> LanguageAdapter:
    """Get the installed structural reader, accepting a case-insensitive language id."""
    return _reader(language.lower())


@cache
def _reader(language: str) -> LanguageAdapter:
    if language not in READERS:
        raise ValueError(f"Unsupported language: {language!r}")
    module, attribute = READERS[language]
    adapter = getattr(import_module(f"{__name__}.{module}"), attribute)
    if not isinstance(adapter, LanguageAdapter) or adapter.language != language:
        raise TypeError(f"{module}.{attribute} is not a reader for {language}")
    return adapter
