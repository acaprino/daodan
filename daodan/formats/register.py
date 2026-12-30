"""Daodan's register of file formats, read from `data/file-formats.json`: the one place that says which files the
snapshot records, with which language, and which directories it descends into. Secret and environment file rules live in
`daodan.secrets`.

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
# The dot directories the walk enters: the CI and test configuration folders (`READ_DOT_DIRECTORIES`, including
# `.github`, `.builds`, `.buildkite`, `.circleci`, `.azure-pipelines`, `.azuredevops`, `.forgejo`, `.gitea`,
# `.jenkins`, `.tekton`, `.woodpecker`, `.crow`, `.semaphore`, `.teamcity`, `.pipelines`, `.maestro`), `.config`
# (mise's `.config/mise/config.toml`, `premap.task_commands`), `.mise` (`.mise/config.toml`, `command_nodes.MISEFILES`),
# `.devcontainer` (`premap.devcontainer`), `.mvn`, and `.codesandbox` (Stack Analyzer's rule reads `.codesandbox/ci.json`:
# a dot folder a file-name expression of the release names is read, `tests/test_codebase_map_stack_recognition.py`).
CONFIG_DOT_DIRECTORIES = frozenset(_register["read_dot_directories"])

# What the Stack Analyzer release Daodan ships matches by a file's name alone: `data/stack-analyzer-files.json`, written
# by `daodan formats scanner` from the catalogue the release prints, never by hand. The snapshot records these files
# too (`source_files.is_stack_file`), so that the rule that names a file is handed it.
STACK_PATH = DATA_DIR / "stack-analyzer-files.json"
STACK_SCHEMA = "daodan/stack-analyzer-files/v1"
_JS_FLAGS = {"i": re.IGNORECASE, "m": re.MULTILINE, "s": re.DOTALL}


def stack_pattern(entry: dict) -> re.Pattern:
    """A file-name expression of the release, written for JavaScript, as `re` reads it: `re.ASCII` keeps `\\w`, `\\d`
    and `\\b` to the characters JavaScript gives them. A flag `re` has no word for is a `ValueError`."""
    flags = re.ASCII
    for flag in entry.get("flags", ""):
        if flag not in _JS_FLAGS:
            raise ValueError(f"{entry['pattern']}: the flag {flag} has no equivalent in `re`")
        flags |= _JS_FLAGS[flag]
    return re.compile(entry["pattern"], flags)


_stack = json.loads(STACK_PATH.read_text(encoding="utf-8"))
if _stack.get("schema") != STACK_SCHEMA:
    raise ValueError(f"{STACK_PATH.name}: schema is not {STACK_SCHEMA}")
STACK_FILES = frozenset(_stack["files"])  # a file with this exact name, in any folder
STACK_EXTENSIONS = frozenset(_stack["extensions"])  # a file whose last suffix, or last two, is one of these: case counts
STACK_PATTERNS: tuple[re.Pattern, ...] = tuple(stack_pattern(entry) for entry in _stack["patterns"])
STACK_FOLDERS = frozenset(_stack["folders"])
# A folder rule needs a visible descendant, but doesn't make that folder shared build configuration.
READ_DOT_DIRECTORIES = CONFIG_DOT_DIRECTORIES | frozenset(
    name for name in STACK_FOLDERS if name.startswith(".") and name.casefold() not in {".git", ".daodan"})
