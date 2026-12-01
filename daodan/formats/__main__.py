"""CLI entry point: `python -m daodan.formats check` or `python -m daodan.formats build [--gem FILE]`."""
from __future__ import annotations

from .catalog import main

if __name__ == "__main__":
    raise SystemExit(main())
