"""CLI entry point: `python -m daodan.secrets check`, `build [--catalogue FILE ...]` or `classify <path...>`."""
from __future__ import annotations

import sys

from . import main

if __name__ == "__main__":
    raise SystemExit(main())
