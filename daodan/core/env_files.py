"""Daodan's one rule for the environment files of a project: which files they are, which of them are examples, and
where Git tracks them. None is opened here: what a true one holds is read in Daodan's container alone
(`container.dotenv_values`) and never reaches a model.

The names come from data Daodan already has: what the recogniser's catalogue calls `Dotenv` (`detection.linguist_files`,
Linguist's file names and its extension) and the register's forbidden names that hold those (`file-formats.json`).
`PATTERNS` is `.env`, `.env.*` (which hold every file name Linguist lists, and `.env.docker`, which it does not) and
`*.env`. Matched in any case, on the host
(`recognised`) and by the container's shell (`find_files`) and reader (`container.RESOLVE`) alike. An example the
project publishes, whose values are no secret (D-291), has one of `EXAMPLES` as its last part after `.env.`
(`.env.local.sample`, not `.env.example.local`) or as a part before the suffix of any other name (`template.env`,
`TEMPLATE.config.env`).

Measured on 46 fetched projects (`benchmarks/box-context/measure_env_files.py`, README «File d'ambiente»): the names
find every tracked file a Compose `env_file:` or an `--env-file` declares, and the contents would add three files for
ten wrong ones; stack-analyser's `dotenv` is the npm library, not a file. Evaluated: python-dotenv, which reads a
file's variables and so opens it.
"""
from __future__ import annotations

import fnmatch
import posixpath
import shlex
from pathlib import Path

from daodan.formats import detection, register

LINGUIST = "Dotenv"  # Linguist's name of the language
EXAMPLES = ("example", "sample", "template", "dist")
DOTTED = ".env."  # the head of a name whose last part says whether it is an example


def _patterns() -> tuple[str, ...]:
    """The register's globs that hold a name Linguist gives `Dotenv`, then its names no such glob holds, then its
    extensions as globs."""
    names, extensions = detection.linguist_files(LINGUIST)
    names = [name.lower() for name in names]
    forbidden = [glob for glob in register.FORBIDDEN if any(fnmatch.fnmatchcase(name, glob) for name in names)]
    listed = [name for name in names if not any(fnmatch.fnmatchcase(name, glob) for glob in forbidden)]
    return tuple(dict.fromkeys([*forbidden, *listed, *(f"*{suffix.lower()}" for suffix in extensions)]))


PATTERNS = _patterns()


def recognised(name: str) -> bool:
    """Whether a file of this name is an environment file."""
    return any(fnmatch.fnmatchcase(name.lower(), pattern) for pattern in PATTERNS)


def example(name: str) -> bool:
    """Whether an environment file of this name is an example the project publishes."""
    lowered = name.lower()
    if not recognised(name):
        return False
    parts = lowered.split(".")
    return parts[-1] in EXAMPLES if lowered.startswith(DOTTED) else any(part in EXAMPLES for part in parts[:-1])


def find_files(root: str) -> str:
    """The POSIX `find` that lists the environment files under `root`, for a container's shell."""
    names = " -o ".join(f"-iname {shlex.quote(pattern)}" for pattern in PATTERNS)
    return f"find {shlex.quote(root)} -type f \\( {names} \\)"


def find(root: Path) -> tuple[list[tuple[str, bool]], str | None]:
    """The environment files Git tracks below `root`, each with whether it is an example, in the order of their
    paths, and why Git did not say which files it tracks, if it did not."""
    from daodan.core import source_files

    tracked, why = source_files.git_tracked(root)
    names = ((rel, posixpath.basename(rel)) for rel in sorted(tracked))
    return [(rel, example(name)) for rel, name in names if recognised(name)], why
