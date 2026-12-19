"""What the recorders of the pre-map's answers share: they run the tools, so they run in a container only."""
from __future__ import annotations

import os
from pathlib import Path


def require_container(what: str) -> None:
    """Stop unless this runs in a container: on Modal, or in tests/modal_pytest.py's image locally."""
    if not (os.environ.get("MODAL_TASK_ID") or Path("/.dockerenv").is_file()):
        raise SystemExit(f"Record {what} in a container only (Modal, or tests/modal_pytest.py's image).")
