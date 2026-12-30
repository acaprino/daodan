"""Svelte's own compiler over components, for the stylesheet graph (`css_svelte.js`).

`svelte/compiler`'s modern tree gives every `class`, `class={...}`, `class:name` and `id` of the markup; the style
block is scoped by default, `:global` and `<style global>` global, and is read by the sheet reader of its dialect.
Pinned in `css_engines/`.
"""
from __future__ import annotations

from pathlib import Path

from daodan.core.analysis_services import ParserRunner
from .css_contracts import ItemIndex

from . import css_sass

SUFFIXES = (".svelte",)
PROJECT_FILES = {"sveltejs": tuple(f"*{suffix}" for suffix in SUFFIXES)}
SCRIPT = Path(__file__).resolve().with_suffix(".js")


def index(runner: ParserRunner, items: list[dict]) -> ItemIndex:
    """items: [{"key", "path"}] -> {"indexer", "components": {key: {blocks, classes, ...} | {error}}}."""
    return css_sass.engine_index(runner, SCRIPT, "svelte", items, "components")
