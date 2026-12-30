"""Offer literal shell scripts from README code blocks for the folder that documents them."""
from __future__ import annotations

from pathlib import PurePosixPath

from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.manifest_syntax import tree
from daodan.core.preparation import system_packages
from . import shell

NAME, VERSION, RANK = "documented-setup", "daodan/premap/v1", "reader"
CACHE_KEYS = ("script-offer-links-v2",)
SCRIPT_SUFFIXES = (".sh", ".bash")
READMES = ("readme.md", "readme.markdown")
PROJECT_FILES = {"bash": tuple(f"*{suffix}" for suffix in SCRIPT_SUFFIXES), None: READMES}


def _scripts(inventory, rel: str):
    root = PurePosixPath(rel).parent
    document, text, nodes = tree("markdown", inventory.text(rel), strict=False)
    for block in nodes(document, ("indented_code_block", "code_fence_content")):
        try:
            words = shell.argv(text(block))
        except ValueError:
            continue
        if len(words) != 2 or words[0] not in ("sh", "bash"):
            continue
        path = PurePosixPath(words[1])
        if (path.is_absolute() or ".." in path.parts or path.suffix not in SCRIPT_SUFFIXES
                or words[1].startswith("-") or any(c in words[1] for c in "$`\\\r\n")):
            continue
        digest = inventory.hash(str(root / path))
        if digest:
            site = f"{rel}:{block.start_point[0] + 1}"
            yield system_packages.script_option(str(root), words, site, digest)


def run(context: FactContext) -> FactResult | None:
    inventory = context.inventory
    if not any(rel.endswith(SCRIPT_SUFFIXES) for rel in inventory.files):
        return None
    offers, gaps = [], []
    for rel in inventory.files:
        if PurePosixPath(rel).name.casefold() not in READMES:
            continue
        try:
            offers.extend(_scripts(inventory, rel))
        except ValueError as error:
            gaps.append({"kind": "manifest_unreadable", "path": rel, "detail": str(error)})
    if offers or gaps:
        steps, prepares = system_packages.installations(offers, [])
        return {"facts": {"ci_steps": steps, "prepares": prepares}, "gaps": gaps}
    return None
