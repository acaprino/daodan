"""Vue's own compiler over single-file components, for the stylesheet graph (`css_vue.js`).

`@vue/compiler-sfc` is the compiler Vue builds with: its descriptor gives every style block with `lang`, `scoped` and
`module`, its template tree every `class`, `:class`, `v-bind:class` and `id`, and `compileScript` the script's
bindings. The style blocks are read by the sheet readers of their dialect; the class expressions by
`css_expressions.js`. Pinned in `css_engines/`.
"""
from __future__ import annotations

from pathlib import Path

from daodan.core.analysis_services import ParserRunner
from .css_contracts import ItemIndex

from . import css_sass

SUFFIXES = (".vue",)
PROJECT_FILES = {"vue": tuple(f"*{suffix}" for suffix in SUFFIXES)}
SCRIPT = Path(__file__).resolve().with_suffix(".js")


def index(runner: ParserRunner, items: list[dict]) -> ItemIndex:
    """items: [{"key", "path"}] -> {"indexer", "components": {key: {blocks, classes, ...} | {error}}}."""
    return css_sass.engine_index(runner, SCRIPT, "@vue/compiler-sfc", items, "components")
