"""Daodan's command: `daodan app`, `daodan mcp`, or any tool of the core by its file's name.

    daodan app [--work DIR] [--port N]        the standalone app (`--desktop`: as Daodan's window starts it)
    daodan mcp --project DIR | --hook         the MCP server a harness starts, and its refresh hook
    daodan formats check | build [--gem FILE] | scanner [--check]   the file formats Daodan records
    daodan security update | serve | sync | status | verify | scan MANIFEST | ecosystems   dependency security
    daodan security backup --out FILE | restore --from FILE | public-key   catalog maintenance
    daodan secrets check | build [--catalogue FILE ...] | classify PATH...   environment files and the secret rules
    daodan ui check | detect <stack.json>     the standalone UI detection and start-command module
    daodan delegate commands MANIFEST|INPUT.json   run a delegated task with the configured tool
    daodan analysis [STEP]                    show the input and output contracts as JSON Schema
    daodan analysis --components [STEP]       list installed analysis services
    daodan snapshot write PROJECT --out DIR   `core/snapshot.py`, as every other tool of `core/`

The tools stay the files they are: this runs one as a module of `daodan.core`. A harness starts this in the
analysed project's folder; an installed command does not import from the folder it is started in, so no file of
the project is read as code.
"""
from __future__ import annotations

import re
import runpy
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parent / "core"
NAMES = {"mcp": "mcp_server"}
NAME = re.compile(r"[a-z][a-z0-9_]*")


def main(argv: list[str] | None = None) -> None:
    words = sys.argv[1:] if argv is None else argv
    name = NAMES.get(words[0], words[0].replace("-", "_")) if words else ""
    if name == "formats":
        from daodan.core import languages  # binds Daodan's sha256-pinned tree-sitter loader on header.PARSER
        from daodan.formats import catalog

        def rules() -> dict:
            """The catalogue of the Stack Analyzer release Daodan ships, for `daodan formats scanner`."""
            from daodan.core import container, stack_analyser
            try:
                return stack_analyser.inventory_catalogue()
            except container.Gap as gap:
                raise ValueError(f"{gap.cause}: {gap.remedy}") from gap

        raise SystemExit(catalog.main(words[1:], supported=languages.SUPPORTED_LANGUAGES, prog="daodan formats",
                                      rules=rules))
    if name == "security":
        from daodan.security.cli import main as security
        raise SystemExit(security(words[1:]))
    if name == "secrets":
        from daodan import secrets
        raise SystemExit(secrets.main(words[1:], prog="daodan secrets"))
    if name == "ui":
        from daodan import ui
        from daodan.core import llm_orchestrator  # the secret check of every prompt to a model, which `ui` cannot import
        raise SystemExit(ui.main(words[1:], prog="daodan ui", mask=llm_orchestrator.mask_prompt))
    if name == "delegate":
        from daodan.core import delegated_tasks
        raise SystemExit(delegated_tasks.main(words[1:], prog="daodan delegate"))
    script = CORE / f"{name}.py"
    if not NAME.fullmatch(name) or not script.is_file():
        print(__doc__, file=sys.stderr)
        raise SystemExit(0 if words and words[0] in ("-h", "--help") else 2)
    sys.argv = [str(script), *words[1:]]
    runpy.run_module(f"daodan.core.{name}", run_name="__main__")


if __name__ == "__main__":
    main()
