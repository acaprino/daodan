"""Daodan's register of file formats, read from `data/file-formats.json`: the one place that says which files the
snapshot records, with which language, and which names it never descends into or opens.

The register is data, kept by hand: what Daodan accepts is Daodan's choice. What Linguist calls each accepted
extension and file name is beside it, in `data/linguist-catalog.json`, written by `catalog.py` from Linguist's
`languages.yml`; `languages[*].linguist` joins the two.

Standard library only: zero dependencies outside `daodan.formats`.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
PATH = DATA_DIR / "file-formats.json"
SCHEMA = "daodan/file-formats/v1"

_register = json.loads(PATH.read_text(encoding="utf-8"))
if _register.get("schema") != SCHEMA:
    raise ValueError(f"{PATH.name}: schema is not {SCHEMA}")

# Read with symbols: extension to Daodan's language, and that language's names in Linguist.
SOURCES: dict[str, str] = {extension: language for language, entry in _register["languages"].items()
                           for extension in entry["extensions"]}
LINGUIST_NAMES: dict[str, tuple[str, ...]] = {language: tuple(entry["linguist"])
                                              for language, entry in _register["languages"].items()}
# Recorded as file-level entries, with no symbols.
DOCUMENTS = frozenset(_register["documents"])
PRESENTATION = frozenset(_register["presentation"])
STACK_SOURCES: dict[str, str] = {extension: language for language, extensions in _register["stack_sources"].items()
                                 for extension in extensions}
MANIFESTS = frozenset(_register["manifests"])
MAKEFILES = re.compile(_register["makefiles"])  # a file name has no grammar: a pattern is what names a dialect
BUILD_FOLDERS = frozenset(_register["build_folders"])
# Never descended into, never opened.
DEPENDENCY_DIRECTORIES = frozenset(_register["dependency_directories"])
# The dot directories the walk enters: the ones whose files stack-analyser reads (its `IGNORED_DIVE_PATHS` keeps
# `.github` "to detect github actions"; its `githubActions` and `maestro` readers open `.github/workflows/*.yml` and
# `.maestro/**/*.yml`), `.config`, the project configuration folder tools read (mise's `.config/mise/config.toml`,
# `premap.task_commands`), and `.just`, where justfiles keep the files they `import` (ev-node, hop, factorio-prints:
# the listing flattens them, `task_commands.Source._declaring` cites them). Every other dot directory (`.git`, caches,
# environments, tools' output) stays out.
READ_DOT_DIRECTORIES = frozenset(_register["read_dot_directories"])
FORBIDDEN = tuple(_register["forbidden"])
SECRET_NAMES = tuple(_register["secret_names"])
