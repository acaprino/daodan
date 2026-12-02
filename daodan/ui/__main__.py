"""CLI entry point: `python -m daodan.ui check` or `python -m daodan.ui detect <stack.json>`."""
from __future__ import annotations

from . import main

if __name__ == "__main__":
    raise SystemExit(main())
