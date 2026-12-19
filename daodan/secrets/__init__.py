"""Daodan's single module for environment configuration files and for the secret rules (`daodan.secrets`).

Zero dependencies on `daodan.core`: standard library plus `daodan.formats` (the Linguist catalogue, and the pinned
download `catalog._download` that fetches the rule catalogues for `patterns.build`); `engine`, which runs the catalogues'
rules, also needs `google-re2` and `pyahocorasick`. Used by
`daodan.core` (the container's copy and its masking, the dynamic runners, the Compose pre-map) so one rule names an
environment file everywhere. Callers pass already-discovered names or paths and receive a typed `Classification`.

The owner's rule of 10 December 2026: what is in the project is in the project. No file is left out of the snapshot,
the map, a model's context or the container's copy for its name: not one that speaks of secrets (`secrets.rs`,
`credentials.ts`, a test's `*.pem`, an `.npmrc` are what the project builds from), not an environment file. A secret
in a text is masked where the text leaves for a model (`daodan.core.secret_mask`). Rules cover token formats and
long, single-line literals at named credential settings under specific file paths. A short chosen value such as
`POSTGRES_PASSWORD=changethis` still goes as the project wrote it. The catalogue of secret file names, the entropy
check on `*secret*` names, the content scanner and the `forbidden` mark that stood here are gone with that rule. The runtime
loads one Daodan catalog (`catalog`). The development adapters (`patterns`) read pinned upstream data and
Daodan's own patterns. The engine executes only the approved variants.

What stays is which files are environment files (`env_secret` vs `env_example`), for what the container does with
their values (a placeholder in the copy, a mask in what the run keeps, `daodan.core.container`): built from Linguist's
`Dotenv` catalogue (`daodan.formats`) and `data/secret-files.json` -> `ENV_PATTERNS` (`.env`, `.env.*`, `*.env`).
Measured on 46 fetched projects (`benchmarks/box-context/environment-files.md`, «Result»): names find every tracked file
Compose declares, whereas parsing arbitrary files as `KEY=VALUE` produced 10 false positives out of 13.

Evaluated ready-made libraries/tools:
- Secretlint 14.1.0 (MIT): its rules are read from its source and run by the engine; it does not classify
  environment-file names or published examples.
- python-dotenv (BSD-3-Clause): parses variables from a file rather than deciding which files are environment files.

CLI:
    daodan secrets check
    daodan secrets build [--catalogue FILE ...] [--report FILE]
    daodan secrets classify <path> [<path> ...]
"""
from __future__ import annotations

import argparse
from collections.abc import Iterable
from dataclasses import dataclass
import fnmatch
import http.client
import json
from pathlib import Path, PurePosixPath
import shlex
import sys
from typing import TextIO

from daodan.formats import detection

DATA_DIR = Path(__file__).resolve().parent / "data"
PATH = DATA_DIR / "secret-files.json"
SCHEMA = "daodan/secret-files/v1"
DOTTED_ENV = ".env."  # head of `.env.*` names whose last segment decides whether the file is an example
KINDS = ("env_secret", "env_example", "none")

def _load_catalog(path: Path | None = None) -> dict:
    target = PATH if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA:
        raise ValueError(f"{target.name}: schema is not {SCHEMA}")
    return data


_CATALOG = _load_catalog()
ENV_LINGUIST: str = str(_CATALOG["env_linguist"])
ENV_EXAMPLES: tuple[str, ...] = tuple(str(word).lower() for word in _CATALOG["env_examples"])
_BASE_ENV_PATTERNS: tuple[str, ...] = tuple(str(glob).lower() for glob in _CATALOG["env_patterns"])


def _env_patterns() -> tuple[str, ...]:
    """Base env globs from the catalogue, plus any Linguist `Dotenv` names not matched by them, plus its extensions."""
    names, extensions = detection.linguist_files(ENV_LINGUIST)
    lowered_names = [name.lower() for name in names]
    listed = [name for name in lowered_names if not any(fnmatch.fnmatchcase(name, glob) for glob in _BASE_ENV_PATTERNS)]
    ext_globs = [f"*{suffix.lower()}" for suffix in extensions]
    return tuple(dict.fromkeys([*_BASE_ENV_PATTERNS, *listed, *ext_globs]))


ENV_PATTERNS: tuple[str, ...] = _env_patterns()


@dataclass(frozen=True)
class Classification:
    """Typed classification of one file name/path by `daodan.secrets`."""

    kind: str
    pattern: str | None = None
    env: bool = False
    example: bool = False

    def to_dict(self) -> dict[str, object]:
        return {
            "kind": self.kind,
            "pattern": self.pattern,
            "env": self.env,
            "example": self.example,
        }


_NONE = Classification(kind="none")


def _strip_drive(raw: str) -> str:
    norm = raw.replace("\\", "/")
    if len(norm) >= 2 and norm[0].isascii() and norm[0].isalpha() and norm[1] == ":":
        return norm[2:]
    return norm


def bare_name(name_or_rel: str) -> str:
    """Return the bare filename of a POSIX, Windows, or drive-relative path string."""
    return PurePosixPath(_strip_drive(name_or_rel)).name


def _match(lowered: str, patterns: tuple[str, ...]) -> str | None:
    for glob in patterns:
        if fnmatch.fnmatchcase(lowered, glob):
            return glob
    return None


def _is_env_example_lower(lowered: str) -> bool:
    if lowered.startswith(DOTTED_ENV) or lowered.startswith(".flaskenv."):
        return lowered.rsplit(".", 1)[-1] in ENV_EXAMPLES
    if lowered.startswith((".env-", ".env_")):
        tail = lowered[5:].replace("-", ".").replace("_", ".")
        return tail.rsplit(".", 1)[-1] in ENV_EXAMPLES
    parts = lowered.split(".")
    return any(part in ENV_EXAMPLES for part in parts[:-1])


def classify(name: str) -> Classification:
    """Classify a file by its name: an environment file, a published example of one, or neither. Never opens it."""
    lowered = bare_name(name).lower()
    env_glob = _match(lowered, ENV_PATTERNS) if lowered else None
    if env_glob is None:
        return _NONE
    is_example = _is_env_example_lower(lowered)
    return Classification(kind="env_example" if is_example else "env_secret", pattern=env_glob, env=True,
                          example=is_example)


def is_env_file(name: str) -> bool:
    """Whether `name` (or relative path) is an environment file (`.env`, `.env.*`, `*.env`)."""
    lowered = bare_name(name).lower()
    return bool(lowered) and _match(lowered, ENV_PATTERNS) is not None


def is_env_example(name: str) -> bool:
    """Whether `name` (or relative path) is an environment file example published by the project."""
    lowered = bare_name(name).lower()
    return bool(lowered) and _match(lowered, ENV_PATTERNS) is not None and _is_env_example_lower(lowered)


def filter_env_paths(paths: Iterable[str]) -> list[tuple[str, bool]]:
    """Filter already-discovered relative paths into `[(rel, is_example), ...]` in sorted order."""
    out: list[tuple[str, bool]] = []
    for rel in sorted(paths):
        bare = bare_name(rel)
        lowered = bare.lower()
        if lowered and _match(lowered, ENV_PATTERNS) is not None:
            out.append((rel, _is_env_example_lower(lowered)))
    return out


def find_env_shell(root: str) -> str:
    """The POSIX `find` command that lists environment files under `root`, for a container's shell."""
    names = " -o ".join(f"-iname {shlex.quote(pattern)}" for pattern in ENV_PATTERNS)
    return f"find {shlex.quote(root)} -type f \\( {names} \\)"


def check() -> list[str]:
    """Validate the catalogue and core classification invariants; returns problem lines (empty when healthy)."""
    problems: list[str] = []
    try:
        data = _load_catalog()
    except (OSError, ValueError) as error:
        return [f"{PATH.name}: {error}"]
    for key in ("env_patterns", "env_examples"):
        val = data.get(key)
        if not isinstance(val, list) or not val or not all(isinstance(x, str) and x for x in val):
            problems.append(f"{PATH.name}: `{key}` must be a non-empty list of strings")
    expected_env = (".env", ".env.*", ".env-*", ".env_*", ".flaskenv", ".flaskenv.*", "*.env")
    if ENV_PATTERNS != expected_env:
        problems.append(f"ENV_PATTERNS expected {expected_env!r}, got {ENV_PATTERNS!r}")
    samples = (
        (".env", "env_secret"),
        (".env.example", "env_example"),
        (".env.example.local", "env_secret"),
        (".env-prod", "env_secret"),
        (".env-example", "env_example"),
        (".env_local", "env_secret"),
        (".env_example", "env_example"),
        (".flaskenv", "env_secret"),
        (".flaskenv.example", "env_example"),
        ("C:.env.local", "env_secret"),
        ("service.env", "env_secret"),
        ("template.env", "env_example"),
        (".envrc", "none"),
        ("prod.tfvars", "none"),
        ("server.pem", "none"),
        (".npmrc", "none"),
        (".aws/credentials", "none"),
        ("credentials.json", "none"),
        ("secrets.rs", "none"),
        ("config.json", "none"),
        ("app.py", "none"),
    )
    for sample, expected in samples:
        got = classify(sample).kind
        if got != expected:
            problems.append(f"sample {sample!r}: expected {expected!r}, got {got!r}")
    return problems


def main(
    argv: list[str] | None = None,
    *,
    prog: str = "python -m daodan.secrets",
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    parser = argparse.ArgumentParser(prog=prog, description="Daodan's environment files and secret rules.")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("check", help="validate secret-files.json, classification invariants and the secret rules")
    build = sub.add_parser("build", help="write data/secret-patterns.json from secret-rules.json and its sources")
    build.add_argument("--catalogue", type=Path, action="append", default=[], metavar="FILE",
                       help="a catalogue file already fetched (verified by sha256); repeatable")
    build.add_argument("--report", type=Path, help="write the intake decisions for review")
    cls = sub.add_parser("classify", help="classify one or more file paths as JSON")
    cls.add_argument("paths", nargs="+", help="file names or paths to classify")
    args = parser.parse_args(argv)

    from . import patterns
    if args.command == "build":
        try:
            patterns.build(args.catalogue, report=args.report)
        except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as error:  # what the download raises after its retries
            print(f"daodan secrets build: {error}", file=err)
            return 1
    if args.command in ("check", "build"):
        problems = check() + patterns.check()
        if problems:
            for line in problems:
                print(line, file=err)
            return 1
        written = json.loads(patterns.RULES.read_text(encoding="utf-8"))
        print(f"daodan.secrets: ok ({len(ENV_PATTERNS)} env patterns, "
              f"{len(written['rules'])} secret identities)", file=out)
        if args.command == "check":  # what it cannot read offline, and where that is read
            print(f"daodan.secrets: the variants of the pinned catalogues are compared by `{prog} build` in "
                  f"{patterns.WORKFLOW}, on each pull request into develop", file=out)
        return 0
    if args.command == "classify":
        print(json.dumps({raw: classify(raw).to_dict() for raw in args.paths}, indent=2), file=out)
        return 0
    parser.print_help(err)
    return 2


__all__ = [
    "Classification",
    "DATA_DIR",
    "DOTTED_ENV",
    "ENV_EXAMPLES",
    "ENV_LINGUIST",
    "ENV_PATTERNS",
    "KINDS",
    "PATH",
    "SCHEMA",
    "bare_name",
    "check",
    "classify",
    "filter_env_paths",
    "find_env_shell",
    "is_env_example",
    "is_env_file",
    "main",
]
