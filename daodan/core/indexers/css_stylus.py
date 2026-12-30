"""Stylus's own parser over Stylus sheets, for the stylesheet graph (`css_stylus.js`).

`stylus` is the reference implementation (0.64.0, maintained at a slow pace; the only Stylus parser there is). Its
tree gives selectors with their `{x}` interpolations, properties, variables (no sigil: a word in a value is a
reference only where a variable of that name exists), mixins and functions with parameters, mixin calls written as
calls or as properties, `@extend`, `@import`/`@require`, `for` loops, `if`/`unless`, `@media` and `@keyframes`,
without evaluating anything. Pinned in `css_engines/`.
"""
from __future__ import annotations

from pathlib import Path

from daodan.core.analysis_services import ParserRunner
from .css_contracts import ItemIndex

from . import css_sass

SUFFIXES = (".styl", ".stylus")
PROJECT_FILES = {"stylus": tuple(f"*{suffix}" for suffix in SUFFIXES)}
SCRIPT = Path(__file__).resolve().with_suffix(".js")


def index(runner: ParserRunner, items: list[dict]) -> ItemIndex:
    """items: [{"key", "path" | "text"}] -> {"indexer", "sheets": {key: {tree} | {error}}}."""
    return css_sass.engine_index(runner, SCRIPT, "stylus", items, "sheets")
