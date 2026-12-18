"""Python desktop candidates from Step 5. SCIP resolves symbols, tree-sitter supplies the argument boundaries."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from daodan.core import edge_view, stack_recognition
from daodan.core.script_discovery import launchers

if TYPE_CHECKING:
    from daodan.core import flows


def signs(manifest: Path, digest: str) -> list[dict]:
    imports = stack_recognition.imports(manifest, digest, "desktop")
    return list({(sign["tech"], sign["import"]): sign for group in imports.values() for sign in group}.values())


def toolkit(ref: dict, signs: list[dict]) -> str | None:
    symbols = ref.get("external_symbols") or ()
    if len(symbols) != 1 or not (ref.get("resolver") or "").startswith("scip-python@") or edge_view.uncertainty(ref):
        return None
    module = launchers._module(symbols[0], imported=False)
    hits = {sign["tech"] for sign in launchers._toolkit(signs, {module: None})} if module else set()
    return next(iter(hits)) if len(hits) == 1 else None


def target(facts: flows.Facts, file: str, node) -> str | None:
    """SCIP's read of the entire argument, including a method's receiver; a lambda written there is the argument
    itself, by its own declaration: the handler no name reaches, whose calls the graph already holds."""
    from daodan.core import entries
    if node.type == "lambda":
        written = facts.written_function(file, *entries._at(node))
        return written["id"] if written else None
    span = [*entries._at(node), node.end_point[0] + 1, node.end_point[1]]
    for read in facts.reads.get((file, *span[:2]), ()):
        if read["span"] != span or read.get("confidence") != "confirmed" or edge_view.uncertainty(read):
            continue
        if not any(origin.startswith("scip-python@") for origin in read["provenance"]):
            continue
        declaration = facts.declarations.get(read["target_id"])
        if declaration and declaration["kind"] in ("function", "method") and declaration["name"] != "(lambda)":
            return read["target_id"]
    return None
