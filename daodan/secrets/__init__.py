"""Daodan's single module for identifying secret files and environment configuration files (`daodan.secrets`).

Zero dependencies on `daodan.core`: standard library plus the Linguist catalogue in `daodan.formats`. Used by both
`daodan.core` (snapshot inventory, container copy/masking, dynamic runners, Compose pre-map, review guard, boxes) and
`daodan.ui` (`ContextPacket` filtering) so one rule governs the entire codebase.

Does not walk project trees, parse `.gitignore`, or duplicate `stack-analyser` / `file_inventory` / `secret_mask`:
callers pass already-discovered names or paths and receive a typed `Classification`.

Two complementary layers:
1. Name, path & catalogue (instant, never opens forbidden files on the host):
   - Environment files (`env_secret` vs `env_example`): built from Linguist's `Dotenv` catalogue (`daodan.formats`)
     and `data/secret-files.json` -> `ENV_PATTERNS` (`.env`, `.env.*`, `*.env`). Measured on 46 fetched projects
     (`benchmarks/box-context/README.md` «File d'ambiente»): names find every tracked file Compose declares, whereas
     parsing arbitrary files as `KEY=VALUE` produced 10 false positives out of 13.
   - Credential, key, vault, and state files (`secret_file`): `data/secret-files.json` (`secret_files` by name,
     `secret_paths` by path suffix such as `.aws/credentials`, `.kube/config`, `.docker/config.json`, `.gem/credentials`),
     including binary keystores that text scanners cannot inspect.
2. Local content verification (read-only, never follows symlinks, never sent to any AI/LLM):
   - Suspect names (`*secret*`, `*credential*`): checked by Shannon entropy when a regular file `path` is given so
     code like `secretCipher.js` stays readable while generated keys/tokens are blocked (`secret_content`).
   - Optional `content_scanner` callback (wired to Secretlint 14.0.1 in `daodan.core.review_guard` / `secret_mask`):
     detects secrets inside arbitrary config/text files locally without importing `daodan.core`. Fails closed on
     unreadable regular files and never swallows scanner errors.

Evaluated ready-made libraries/tools:
- Secretlint 14.0.1 (MIT, already pinned in Daodan): content scanner used via `secret_mask` / `content_scanner`;
  does not classify environment-file names, published examples, or binary keystores.
- Gitleaks (MIT), Yelp detect-secrets (Apache-2.0), TruffleHog (AGPL-3.0, live verification), Whispers (archived):
  all open and scan file contents rather than classifying `env_secret` vs `env_example` and binary keystores by name;
  Gitleaks remains a candidate content scanner if a benchmark shows Secretlint misses config-file secrets.
- python-dotenv (BSD-3-Clause): parses variables from a file rather than deciding which files are environment files.

CLI:
    daodan secrets check
    daodan secrets classify <path> [<path> ...]
"""
from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
import fnmatch
import functools
import json
import math
from pathlib import Path, PurePosixPath
import re
import shlex
from stat import S_ISREG
import sys
from typing import TextIO

from daodan.formats import detection

DATA_DIR = Path(__file__).resolve().parent / "data"
PATH = DATA_DIR / "secret-files.json"
SCHEMA = "daodan/secret-files/v1"
DOTTED_ENV = ".env."  # head of `.env.*` names whose last segment decides whether the file is an example
KINDS = ("env_secret", "env_example", "secret_file", "secret_content", "suspect_name", "none")

# Entropy check for `*secret*` / `*credential*` names: a run of >= 20 token chars with >= 4.5 bits/char (3.0 hex).
# A token run inside arbitrary text has no grammar: regex matches contiguous candidate token runs.
_RUN = re.compile(r"[A-Za-z0-9+/_.!@#$%^&*~?|-]{20,}")
_HEX = re.compile(r"[0-9a-fA-F]+")
MAX_SCAN_BYTES = 2 * 1024 * 1024

ContentScanner = Callable[[str, str], Sequence[str]]


def _load_catalog(path: Path | None = None) -> dict:
    target = PATH if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA:
        raise ValueError(f"{target.name}: schema is not {SCHEMA}")
    return data


_CATALOG = _load_catalog()
ENV_LINGUIST: str = str(_CATALOG["env_linguist"])
ENV_EXAMPLES: tuple[str, ...] = tuple(str(word).lower() for word in _CATALOG["env_examples"])
SECRET_FILE_PATTERNS: tuple[str, ...] = tuple(str(glob).lower() for glob in _CATALOG["secret_files"])
SECRET_PATH_PATTERNS: tuple[str, ...] = tuple(
    str(rel).replace("\\", "/").strip("/").lower() for rel in _CATALOG["secret_paths"]
)
SUSPECT_PATTERNS: tuple[str, ...] = tuple(str(glob).lower() for glob in _CATALOG["suspect_names"])
_BASE_ENV_PATTERNS: tuple[str, ...] = tuple(str(glob).lower() for glob in _CATALOG["env_patterns"])


def _env_patterns() -> tuple[str, ...]:
    """Base env globs from the catalogue, plus any Linguist `Dotenv` names not matched by them, plus its extensions."""
    names, extensions = detection.linguist_files(ENV_LINGUIST)
    lowered_names = [name.lower() for name in names]
    listed = [name for name in lowered_names if not any(fnmatch.fnmatchcase(name, glob) for glob in _BASE_ENV_PATTERNS)]
    ext_globs = [f"*{suffix.lower()}" for suffix in extensions]
    return tuple(dict.fromkeys([*_BASE_ENV_PATTERNS, *listed, *ext_globs]))


ENV_PATTERNS: tuple[str, ...] = _env_patterns()
FORBIDDEN_PATTERNS: tuple[str, ...] = tuple(dict.fromkeys([*ENV_PATTERNS, *SECRET_FILE_PATTERNS]))


@dataclass(frozen=True)
class Classification:
    """Typed classification of one file name/path by `daodan.secrets`."""

    kind: str
    pattern: str | None = None
    forbidden: bool = False
    env: bool = False
    example: bool = False
    secret_for_model: bool = False
    suspect: bool = False
    rules: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        return {
            "kind": self.kind,
            "pattern": self.pattern,
            "forbidden": self.forbidden,
            "env": self.env,
            "example": self.example,
            "secret_for_model": self.secret_for_model,
            "suspect": self.suspect,
            "rules": list(self.rules),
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


def _match_secret_path(name: str, path: Path | None) -> str | None:
    """Match unambiguous credential directory paths such as `.aws/credentials` or `.kube/config`."""
    candidates: list[str] = []
    if "/" in name or "\\" in name:
        candidates.append(_strip_drive(name).strip("/").lower())
    if path is not None:
        candidates.append(_strip_drive(path.as_posix()).strip("/").lower())
    for norm in candidates:
        if not norm:
            continue
        for suffix in SECRET_PATH_PATTERNS:
            if norm == suffix or norm.endswith("/" + suffix):
                return suffix
    return None


def _is_env_example_lower(lowered: str) -> bool:
    if lowered.startswith(DOTTED_ENV) or lowered.startswith(".flaskenv."):
        return lowered.rsplit(".", 1)[-1] in ENV_EXAMPLES
    if lowered.startswith((".env-", ".env_")):
        tail = lowered[5:].replace("-", ".").replace("_", ".")
        return tail.rsplit(".", 1)[-1] in ENV_EXAMPLES
    parts = lowered.split(".")
    return any(part in ENV_EXAMPLES for part in parts[:-1])


def _generated(run: str) -> bool:
    entropy = -sum(n / len(run) * math.log2(n / len(run)) for n in Counter(run).values())
    return not run.isdigit() and entropy >= (3.0 if _HEX.fullmatch(run) else 4.5)


@functools.lru_cache(maxsize=4096)
def _holds_generated_value(path: str, mtime_ns: int, size: int) -> bool:
    try:
        with open(path, "rb") as stream:
            text = stream.read(MAX_SCAN_BYTES).decode("utf-8", "ignore")
    except OSError:
        return True
    return any(_generated(run) for run in _RUN.findall(text))


def _scan_regular_file(path: Path, name: str, scanner: ContentScanner, max_bytes: int) -> tuple[str, ...]:
    """Read up to `max_bytes` of a regular, non-symlink, non-binary file and run `scanner` locally.

    Fails closed (`("unreadable",)`) if an existing regular file cannot be read, and propagates scanner errors.
    """
    try:
        st = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return ()
    except OSError:
        return ("unreadable",)
    if not S_ISREG(st.st_mode) or st.st_size == 0:
        return ()
    try:
        with path.open("rb") as stream:
            data = stream.read(max_bytes)
    except OSError:
        return ("unreadable",)
    if b"\x00" in data[:8192]:
        return ()
    text = data.decode("utf-8", errors="replace")
    return tuple(str(rule) for rule in scanner(text, name))


def _classify_suspect(
    bare: str,
    suspect_glob: str,
    path: Path | None,
    content_scanner: ContentScanner | None,
    max_scan_bytes: int,
) -> Classification:
    if path is None:
        return Classification(kind="suspect_name", pattern=suspect_glob, suspect=True)
    try:
        st = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        st = None
    except OSError:
        return Classification(
            kind="secret_content", pattern=suspect_glob, forbidden=True,
            secret_for_model=True, suspect=True, rules=("unreadable",),
        )
    if st is not None and S_ISREG(st.st_mode) and _holds_generated_value(str(path), st.st_mtime_ns, st.st_size):
        return Classification(
            kind="secret_content", pattern=suspect_glob, forbidden=True,
            secret_for_model=True, suspect=True, rules=("entropy",),
        )
    if content_scanner is not None:
        rules = _scan_regular_file(path, bare, content_scanner, max_scan_bytes)
        if rules:
            return Classification(
                kind="secret_content", pattern=suspect_glob, forbidden=True,
                secret_for_model=True, suspect=True, rules=rules,
            )
    return Classification(kind="none", pattern=suspect_glob, suspect=True)


def classify(
    name: str,
    path: Path | None = None,
    *,
    content_scanner: ContentScanner | None = None,
    max_scan_bytes: int = MAX_SCAN_BYTES,
) -> Classification:
    """Classify a file by its name/path/catalogue, and optionally inspect a regular file locally for secrets.

    Never opens files already forbidden by name/path (`env_secret`, `env_example`, `secret_file`), and never opens
    symlinks or non-regular files such as FIFOs.
    """
    bare = bare_name(name)
    lowered = bare.lower()
    if not lowered:
        return _NONE

    env_glob = _match(lowered, ENV_PATTERNS)
    if env_glob is not None:
        is_example = _is_env_example_lower(lowered)
        return Classification(
            kind="env_example" if is_example else "env_secret",
            pattern=env_glob,
            forbidden=True,
            env=True,
            example=is_example,
            secret_for_model=not is_example,
        )

    secret_glob = _match(lowered, SECRET_FILE_PATTERNS) or _match_secret_path(name, path)
    if secret_glob is not None:
        return Classification(kind="secret_file", pattern=secret_glob, forbidden=True, secret_for_model=True)

    suspect_glob = _match(lowered, SUSPECT_PATTERNS)
    if suspect_glob is not None:
        return _classify_suspect(bare, suspect_glob, path, content_scanner, max_scan_bytes)

    if path is not None and content_scanner is not None:
        rules = _scan_regular_file(path, bare, content_scanner, max_scan_bytes)
        if rules:
            return Classification(
                kind="secret_content", pattern=rules[0], forbidden=True, secret_for_model=True, rules=rules,
            )
    return _NONE


def is_env_file(name: str) -> bool:
    """Whether `name` (or relative path) is an environment file (`.env`, `.env.*`, `*.env`)."""
    lowered = bare_name(name).lower()
    return bool(lowered) and _match(lowered, ENV_PATTERNS) is not None


def is_env_example(name: str) -> bool:
    """Whether `name` (or relative path) is an environment file example published by the project."""
    lowered = bare_name(name).lower()
    return bool(lowered) and _match(lowered, ENV_PATTERNS) is not None and _is_env_example_lower(lowered)


def is_forbidden(
    name: str,
    path: Path | None = None,
    *,
    content_scanner: ContentScanner | None = None,
) -> bool:
    """True for a file Daodan's snapshot/host readers must never ingest. Case-insensitive."""
    return classify(name, path, content_scanner=content_scanner).forbidden


def is_secret_for_model(
    name: str,
    path: Path | None = None,
    *,
    content_scanner: ContentScanner | None = None,
) -> bool:
    """True when the file holds secret/non-example environment material that must never reach an AI/LLM."""
    return classify(name, path, content_scanner=content_scanner).secret_for_model


def is_suspect_name(name: str) -> bool:
    """True when `name` speaks of secrets (`*secret*`, `*credential*`) without matching an unconditional glob."""
    return classify(name).suspect


def should_ignore_by_name(name: str) -> bool:
    """True when an external non-opening tool (e.g. `stack-analyser`) must ignore `name` from its name alone."""
    hit = classify(name)
    return hit.forbidden or hit.suspect


def filter_env_paths(paths: Iterable[str]) -> list[tuple[str, bool]]:
    """Filter already-discovered relative paths into `[(rel, is_example), ...]` in sorted order."""
    out: list[tuple[str, bool]] = []
    for rel in sorted(paths):
        bare = bare_name(rel)
        lowered = bare.lower()
        if lowered and _match(lowered, ENV_PATTERNS) is not None:
            out.append((rel, _is_env_example_lower(lowered)))
    return out


def _safe_under_root(root: Path, rel: str) -> Path | None:
    """Return `root / rel` only when `rel` is strictly relative and stays within `root` without `..` traversal."""
    norm = rel.replace("\\", "/")
    if not norm or norm.startswith("/") or (len(norm) >= 2 and norm[0].isascii() and norm[0].isalpha() and norm[1] == ":"):
        return None
    parts = PurePosixPath(norm).parts
    if any(part in ("..", "") for part in parts):
        return None
    candidate = root.joinpath(*parts)
    try:
        if not candidate.resolve(strict=False).is_relative_to(root.resolve(strict=False)):
            return None
    except OSError:
        return None
    return candidate


def classify_paths(
    paths: Iterable[str],
    *,
    root: Path | None = None,
    content_scanner: ContentScanner | None = None,
) -> list[tuple[str, Classification]]:
    """Classify already-discovered relative paths, returning `(rel, Classification)` for every non-`none` hit.

    When `root` is given, paths escaping `root` (absolute paths, Windows drives, or `..`) are classified by name
    alone and never opened on disk.
    """
    hits: list[tuple[str, Classification]] = []
    for rel in sorted(paths):
        full = _safe_under_root(root, rel) if root is not None else None
        hit = classify(rel, full, content_scanner=content_scanner)
        if hit.kind != "none":
            hits.append((rel, hit))
    return hits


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
    for key in ("env_patterns", "env_examples", "secret_files", "secret_paths", "suspect_names"):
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
        (".envrc", "secret_file"),
        ("prod.tfvars", "secret_file"),
        ("serviceAccountKey.json", "secret_file"),
        ("server.pem", "secret_file"),
        ("id_ecdsa", "secret_file"),
        (".aws/credentials", "secret_file"),
        (".kube/config", "secret_file"),
        (".docker/config.json", "secret_file"),
        ("credentials.json", "secret_file"),
        ("secretCipher.js", "suspect_name"),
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
    parser = argparse.ArgumentParser(prog=prog, description="Daodan secret and environment file classifier.")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("check", help="validate secret-files.json and classification invariants")
    cls = sub.add_parser("classify", help="classify one or more file paths as JSON")
    cls.add_argument("paths", nargs="+", help="file names or paths to classify")
    cls.add_argument("--inspect", action="store_true", help="inspect existing regular suspect files on disk for entropy")
    args = parser.parse_args(argv)

    if args.command == "check":
        problems = check()
        if problems:
            for line in problems:
                print(line, file=err)
            return 1
        print(
            f"daodan.secrets: ok ({len(ENV_PATTERNS)} env patterns, "
            f"{len(SECRET_FILE_PATTERNS)} secret patterns, {len(SECRET_PATH_PATTERNS)} secret paths)",
            file=out,
        )
        return 0
    if args.command == "classify":
        results = {}
        for raw in args.paths:
            candidate = Path(raw) if args.inspect else None
            regular = candidate if (candidate and not candidate.is_symlink() and candidate.is_file()) else None
            results[raw] = classify(raw, regular).to_dict()
        print(json.dumps(results, indent=2), file=out)
        return 0
    parser.print_help(err)
    return 2


__all__ = [
    "Classification",
    "ContentScanner",
    "DATA_DIR",
    "DOTTED_ENV",
    "ENV_EXAMPLES",
    "ENV_LINGUIST",
    "ENV_PATTERNS",
    "FORBIDDEN_PATTERNS",
    "KINDS",
    "MAX_SCAN_BYTES",
    "PATH",
    "SCHEMA",
    "SECRET_FILE_PATTERNS",
    "SECRET_PATH_PATTERNS",
    "SUSPECT_PATTERNS",
    "bare_name",
    "check",
    "classify",
    "classify_paths",
    "filter_env_paths",
    "find_env_shell",
    "is_env_example",
    "is_env_file",
    "is_forbidden",
    "is_secret_for_model",
    "is_suspect_name",
    "main",
    "should_ignore_by_name",
]
