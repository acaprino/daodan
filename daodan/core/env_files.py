"""The environment files of a project: found among the files Git tracks and recognised by their names. None is opened.

A file is one where Linguist calls its name `Dotenv` (`detection.linguist_name`: `.env`, the names it lists, any
`*.env`) or where the register forbids it as an `.env` file (`container.dotenv`: `.env.*`, which holds the names
Linguist does not list, `.env.docker`). It is an example the project publishes, whose values are no secret (D-291),
where `container.example` says so of an `.env.*` name (its last part) or where a part of a `*.env` name before the
suffix is one of the same words (`template.env`, `TEMPLATE.config.env`).

Measured on 46 fetched projects (`benchmarks/box-context/measure_env_files.py`, README «File d'ambiente»): the two
names find every tracked file a Compose `env_file:` or an `--env-file` declares, so a declaration is no sign here.
Evaluated: python-dotenv, which reads a file's variables and so opens it; this module only names the files, and what
a true one holds is read in Daodan's container alone (`container.dotenv_values`).
"""
from __future__ import annotations

import posixpath
from pathlib import Path, PurePosixPath

from daodan.core import container, source_files
from daodan.formats import detection

LINGUIST = "Dotenv"  # Linguist's name of the language


def recognised(name: str) -> bool:
    """Whether a file of this name is an environment file."""
    return container.dotenv(name) or LINGUIST in detection.linguist_name(PurePosixPath(name))


def example(name: str) -> bool:
    """Whether an environment file of this name is an example the project publishes."""
    if container.dotenv(name):
        return container.example(name)
    return recognised(name) and any(part in container.EXAMPLES for part in name.lower().split(".")[:-1])


def find(root: Path) -> tuple[list[tuple[str, bool]], str | None]:
    """The environment files Git tracks below `root`, each with whether it is an example, in the order of their
    paths, and why Git did not say which files it tracks, if it did not."""
    tracked, why = source_files.git_tracked(root)
    names = ((rel, posixpath.basename(rel)) for rel in sorted(tracked))
    return [(rel, example(name)) for rel, name in names if recognised(name)], why
