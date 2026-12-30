"""The project files each module of Daodan says it needs, for the register of step 1 (`daodan formats criteria`).

A module that chooses project files by name, suffix, folder or path declares them beside the code that reads them:

    PROJECT_FILES = {"rust": ("Cargo.toml", "Cargo.lock", "rust-toolchain")}

The key is a technology of `service-registry.json`, or `None` where no single one applies. A criterion is written as
`daodan.formats.register.Criteria` reads it. A development tool: step 1 reads the register alone.
"""
from __future__ import annotations

import importlib
from pathlib import Path

from daodan.core import service_registry

PACKAGE = Path(__file__).resolve().parents[1]
DECLARES = "\nPROJECT_FILES"  # the line that declares them: a module without it is not loaded


def declared() -> dict[str, dict[str | None, tuple[str, ...]]]:
    """`PROJECT_FILES` of every module that has it, by the module's path inside `daodan/`."""
    found = {}
    for path in sorted(PACKAGE.rglob("*.py")):
        if DECLARES in path.read_text(encoding="utf-8"):
            relative = path.relative_to(PACKAGE)
            name = ".".join((PACKAGE.name, *relative.with_suffix("").parts)).removesuffix(".__init__")
            found[relative.as_posix()] = importlib.import_module(name).PROJECT_FILES
    return found


def technologies() -> set[str]:
    """The ids a module can name."""
    return {entry["id"] for entry in service_registry.load()["entries"]}
