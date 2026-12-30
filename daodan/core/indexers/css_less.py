"""Less's own parser over Less sheets, for the stylesheet graph (`css_less.js`).

`less` is the reference implementation; its parser gives variables at every level (`@x`, `@@x`), detached rulesets,
mixin definitions with parameters and guards, mixin calls with and without parentheses and through namespaces,
`:extend`, `@import` with its options and `@plugin`, without evaluating anything (no plugin runs). It is pinned in
`css_engines/`. `index` parses each sheet, a file or a text (a `<style lang="less">` block), into the neutral
tree `css.tree_records` reads.
"""
from __future__ import annotations

from pathlib import Path

from daodan.core.analysis_services import ParserRunner
from .css_contracts import ItemIndex

from . import css_sass

SUFFIXES = (".less",)
PROJECT_FILES = {"less": tuple(f"*{suffix}" for suffix in SUFFIXES)}
SCRIPT = Path(__file__).resolve().with_suffix(".js")


def index(runner: ParserRunner, items: list[dict]) -> ItemIndex:
    """items: [{"key", "path" | "text"}] -> {"indexer", "sheets": {key: {tree} | {error}}}."""
    return css_sass.engine_index(runner, SCRIPT, "less", items, "sheets")
