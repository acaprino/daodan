"""The official Sass parser over SCSS and indented Sass, for the stylesheet graph (`css_sass.js`).

`sass-parser` is the Sass team's PostCSS-compatible wrapper of Dart Sass's own parser: the same grammar the compiler
reads, for both syntaxes, with `@use`, `@forward` (prefix, show, hide), variables and their flags, mixins, functions,
`@include` with content blocks, `@extend`, control flow and every expression as a tree. It is pinned in
`css_engines/`. `index` parses each sheet, a file or a text (a `<style lang="scss">` block), into the neutral tree
`css.tree_records` reads.

Every engine adapter runs its script through the `runner` the stage supplies (`css.run`): `runner(script, payload)`
runs `node <script> IN OUT` in the project's root, where its packages are installed, IN being the payload with
`engines` added, the folder of the installed `css_engines/package.json`, and returns `(OUT as data or None,
{"seconds", "peak_mb", "stderr_tail"})`, with `state` and `reason` when there is no data: `unavailable` (a memory
limit, an engine not installed), which only the parsers' first run says, stops the graph; `failed` leaves the files
of that run missing with the reason, and is a gap with its `cause`, else its `reason` (`css._reported`).
Payloads and outputs name files by their path relative to the project's root, with `/`.
"""
from __future__ import annotations

from pathlib import Path

from daodan.core.analysis_services import ParserRunner
from .css_contracts import ItemIndex

SUFFIXES = (".scss", ".sass")
PROJECT_FILES = {"sass": tuple(f"*{suffix}" for suffix in SUFFIXES)}
SCRIPT = Path(__file__).resolve().with_suffix(".js")


def engine_index(runner: ParserRunner, script: Path, package: str, items: list[dict], field: str) -> ItemIndex:
    """A pinned engine over items: {"indexer", field: {key: result | {"error"}}}; every item gets an answer."""
    if not items:
        return {"indexer": None, field: {}}
    data, measured = runner(script, {"items": items})
    indexer = {"name": package, "version": data["version"] if data else None, "seconds": measured.get("seconds"),
               "peak_mb": measured.get("peak_mb")}
    if data is None:
        reason = failure(package, measured)
        return {"indexer": indexer, field: {item["key"]: {"error": reason} for item in items}}
    return {"indexer": indexer, field: data[field]}


def failure(package: str, measured: dict) -> str:
    """Why a run gave no data; an engine that cannot run here raises `Unavailable` with the runner's cause."""
    from .runtime import Unavailable  # runtime imports the pass, which imports every analyzer, this one too
    if measured.get("state") == "unavailable":
        raise Unavailable(f"{package}: {measured.get('reason') or 'not available'}",
                          measured.get("install") or "analyze again once the container can run the stylesheet engines")
    return measured.get("reason") or f"the {package} run failed: {(measured.get('stderr_tail') or '')[-300:]}"


def index(runner: ParserRunner, items: list[dict]) -> ItemIndex:
    """items: [{"key", "path" | "text", "syntax": "scss" | "sass"}] -> {"indexer", "sheets": {key: {tree} | {error}}}."""
    return engine_index(runner, SCRIPT, "sass-parser", items, "sheets")
