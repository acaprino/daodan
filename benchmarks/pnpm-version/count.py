#!/usr/bin/env python3
"""Which pnpm each project of `examples/` asks for, read from its root manifest and lockfile at the fixed commit.

    python benchmarks/pnpm-version/count.py            # writes results.json beside this file

It reads `package.json` and `pnpm-lock.yaml` from raw.githubusercontent.com as data: nothing of a project runs.
The rule and the result are in the README.
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from daodan.core import preparation  # noqa: E402  (the product's reader of a lockfile's format)

EXAMPLES = HERE.parents[1] / "examples"
RAW = "https://raw.githubusercontent.com/{slug}/{commit}/{path}"
READS = "9"  # the lockfile format the pnpm corepack gives today reads (`ERR_PNPM_BROKEN_LOCKFILE` names it)


def fetched(slug: str, commit: str, path: str) -> str | None:
    """The file's text, None where the commit has none."""
    try:
        with urllib.request.urlopen(RAW.format(slug=slug, commit=commit, path=path), timeout=60) as answer:
            return answer.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def asked(manifest: dict, lock: str | None) -> dict:
    """What one project states, and its case: `named` (corepack reads `packageManager`), `engines` (only
    `engines.pnpm`, which corepack does not read), `old_lockfile` (nothing stated, a lockfile the default pnpm does
    not read), `default` (nothing stated, a lockfile it reads)."""
    named = manifest.get("packageManager")
    engines = (manifest.get("engines") or {}).get("pnpm") if isinstance(manifest.get("engines"), dict) else None
    dev = (manifest.get("devEngines") or {}).get("packageManager") if isinstance(manifest.get("devEngines"), dict) else None
    version = preparation.pnpm_lock_version(lock) if lock else None
    case = ("named" if named else "engines" if engines else
            "old_lockfile" if version and version.partition(".")[0] != READS else "default")
    return {"packageManager": named, "engines_pnpm": engines, "devEngines_packageManager": dev,
            "lockfileVersion": version, "case": case}


def one(folder: Path) -> tuple[str, dict | None]:
    source = json.loads((folder / "source.json").read_text(encoding="utf-8"))
    repo = source["repo"].rstrip("/")
    if not repo.startswith("https://github.com/"):
        raise ValueError(f"{folder.name}: unsupported non-GitHub repo {source['repo']!r}")
    slug = repo.removeprefix("https://github.com/").removesuffix(".git")
    lock = fetched(slug, source["commit"], "pnpm-lock.yaml")
    if lock is None:
        return folder.name, None
    raw_manifest = fetched(slug, source["commit"], "package.json")
    try:
        manifest = json.loads(raw_manifest) if raw_manifest else {}
    except ValueError:
        version = preparation.pnpm_lock_version(lock) if lock else None
        return folder.name, {"packageManager": None, "engines_pnpm": None, "devEngines_packageManager": None,
                             "lockfileVersion": version, "case": "invalid_manifest"}
    return folder.name, asked(manifest if isinstance(manifest, dict) else {}, lock)


def main() -> None:
    folders = sorted(folder for folder in EXAMPLES.iterdir() if (folder / "source.json").is_file())
    with ThreadPoolExecutor(8) as pool:
        rows = {name: row for name, row in pool.map(one, folders) if row}
    cases: dict[str, list[str]] = {}
    for name, row in rows.items():
        cases.setdefault(row["case"], []).append(name)
    out = {"examples": len(folders), "with_root_pnpm_lock": len(rows), "cases": cases, "projects": rows}
    (HERE / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: out[key] for key in ("examples", "with_root_pnpm_lock", "cases")}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
