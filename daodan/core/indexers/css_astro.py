"""Astro's own compiler over `.astro` files, for the stylesheet graph (`css_astro.js`).

`@astrojs/compiler` gives the elements, their attributes (`class`, `class:list`, `id`, with expressions as text, read
with acorn) and the style blocks: scoped by default, `is:global` and `is:inline` global, `define:vars` keys declared
as custom properties. Pinned in `css_engines/`.
"""
from __future__ import annotations

from pathlib import Path

from daodan.core.analysis_services import ParserRunner
from .css_contracts import ItemIndex

from . import css_sass

SUFFIXES = (".astro",)
PROJECT_FILES = {"astro": tuple(f"*{suffix}" for suffix in SUFFIXES)}
SCRIPT = Path(__file__).resolve().with_suffix(".js")


def index(runner: ParserRunner, items: list[dict]) -> ItemIndex:
    """items: [{"key", "path"}] -> {"indexer", "components": {key: {blocks, classes, ...} | {error}}}."""
    return css_sass.engine_index(runner, SCRIPT, "@astrojs/compiler", items, "components")
