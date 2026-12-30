"""Daodan's two registers of files, both data in `data/`.

- `file-criteria.json` says which files step 1 collects, and why. It is the only list step 1 reads. Each criterion is there
  once, with everyone that needs it (a module of Daodan by its path, or Stack Analyzer) and the technologies each needs it
  for. It is written from what the modules and the scanner declare (`criteria.py`), never by hand.
- `file-formats.json` says what Daodan makes of a file it has collected: the language of an extension and that language's
  names in Linguist, the templates and stylesheets without a reader, the build files. It is kept by hand and collects
  nothing.

Standard library only: zero dependencies outside `daodan.formats`.
"""
from __future__ import annotations

from collections.abc import Iterable
from fnmatch import fnmatchcase
import json
import re
from pathlib import Path, PurePath

DATA_DIR = Path(__file__).resolve().parent / "data"
PATH = DATA_DIR / "file-formats.json"
SCHEMA = "daodan/file-formats/v2"
CRITERIA_PATH = DATA_DIR / "file-criteria.json"
CRITERIA_SCHEMA = "daodan/file-criteria/v1"
SCANNER = "stack-analyzer"  # the one consumer that is not a module of Daodan


def is_expression(criterion: str) -> bool:
    return criterion.startswith("/")


def scoped(criterion: str) -> str:
    """`/pattern/flags`, as JavaScript writes it, as one group of a longer expression of `re`. A flag `re` has no word for
    is a `ValueError`."""
    pattern, slash, flags = criterion[1:].rpartition("/")
    if not slash or not pattern:
        raise ValueError(f"{criterion}: an expression is written /pattern/flags")
    if set(flags) - set("ims"):
        raise ValueError(f"{criterion}: `re` has only the flags i, m and s of JavaScript")
    return f"(?{flags}:{pattern})"


class Criteria:
    """Criteria on a file's path, compiled once: `path in criteria`. How a criterion is written says what it compares.

    - `Cargo.lock`: the file name. `gradle/libs.versions.toml`: the end of the path.
    - `*.py`, `.env.*`: the file name, with `*` for any characters.
    - `.meteor/`: any file directly in a folder of this name, whatever the file is called.
    - `/^compose.*\\.ya?ml$/`: an expression, tried on the name and on every trailing part of the path. The tool it comes from
      can test the path from the project's root, which is not known here: the answer can be yes for a file the tool then
      leaves out, never no for one it reads.

    Outside an expression, small letters match either case and capitals only themselves: `makefile` is also `Makefile`,
    while Bazel's `BUILD` is not a script called `build`."""

    def __init__(self, criteria: Iterable[str]):
        endings, globs, folders, expressions = [], [], [], []
        for criterion in criteria:
            if is_expression(criterion):
                expressions.append(scoped(criterion))
            elif criterion.endswith("/"):
                folders.append(f"/{criterion}")
            elif "*" not in criterion:
                endings.append(f"/{criterion}")
            elif criterion.rfind("*") == 0:
                endings.append(criterion[1:])
            else:
                globs.append(criterion)
        self._endings, self._globs, self._folders = tuple(endings), tuple(globs), tuple(folders)
        # `re.ASCII` keeps `\w`, `\d` and `\b` to the characters JavaScript gives them.
        self._expression = re.compile("|".join(expressions), re.ASCII) if expressions else None

    def __contains__(self, path: PurePath) -> bool:
        parts = [part for part in path.parts if part != path.anchor]
        if not parts:
            return False
        spelled = "/" + "/".join(parts)
        if spelled.endswith(self._endings) or spelled.lower().endswith(self._endings):
            return True
        name = parts[-1]
        if spelled[:-len(name)].endswith(self._folders):
            return True
        if any(fnmatchcase(form, glob) for form in (name, name.lower()) for glob in self._globs):
            return True
        return self._expression is not None and any(self._expression.search("/".join(parts[start:]))
                                                    for start in range(len(parts) - 1, -1, -1))


def dot_folders(criteria: Iterable[str]) -> frozenset[str]:
    """The dot folders on the way to what `criteria` name. An expression names none: whoever declares one that needs a dot
    folder declares the folder too."""
    return frozenset(part for criterion in criteria if not is_expression(criterion)
                     for part in criterion.split("/")[:-1] if part.startswith("."))


def _load(path: Path, schema: str) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != schema:
        raise ValueError(f"{path.name}: schema is not {schema}")
    return data


_formats = _load(PATH, SCHEMA)
# Read with symbols: extension to Daodan's language, and that language's names in Linguist.
SOURCES: dict[str, str] = {extension: language for language, entry in _formats["languages"].items()
                           for extension in entry["extensions"]}
LINGUIST_NAMES: dict[str, tuple[str, ...]] = {language: tuple(entry["linguist"])
                                              for language, entry in _formats["languages"].items()}


def sources(*languages: str) -> tuple[str, ...]:
    """The criteria of the files Daodan reads as these languages, for a module that takes them by language."""
    return tuple(f"*{extension}" for extension, language in SOURCES.items() if language in languages)


# Recorded with no symbols: templates and stylesheets, and the sources only the stack is read from.
PRESENTATION = frozenset(_formats["presentation"])
STACK_SOURCES: dict[str, str] = {extension: language for language, extensions in _formats["stack_sources"].items()
                                 for extension in extensions}
# A build file its name alone tells, for the identity of an engine's run and for the planner's list of manifests.
BUILD_FILES: tuple[str, ...] = tuple(_formats["build_files"])

_criteria = _load(CRITERIA_PATH, CRITERIA_SCHEMA)
# Each criterion, then each consumer that needs it, then the technologies it needs it for (`service-registry.json`). A
# technology says why the file is collected. It is no evidence that a project uses it.
CRITERIA: dict[str, dict[str, list[str]]] = _criteria["criteria"]
SCANNER_VERSION: str = _criteria["scanner"]  # the release whose rules and readers the register holds
COLLECTED = Criteria(CRITERIA)
# The dot folders the walk enters. Git's own data and Daodan's work folder stay out whatever a criterion says.
READ_DOT_DIRECTORIES = dot_folders(CRITERIA) - {".git", ".daodan"}
