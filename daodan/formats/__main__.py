"""CLI entry point: `python -m daodan.formats check`, `build [--gem FILE]` or `criteria --catalogue FILE [--check]`."""
from __future__ import annotations

from .catalog import main

if __name__ == "__main__":
    raise SystemExit(main())
