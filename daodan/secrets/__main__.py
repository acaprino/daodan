"""CLI entry point: `python -m daodan.secrets check` or `python -m daodan.secrets classify <path...>`."""
from __future__ import annotations

import sys

from . import main

if __name__ == "__main__":
    raise SystemExit(main())
