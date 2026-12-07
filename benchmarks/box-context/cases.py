"""The cases of the benchmark: a corpus project at its pinned commit, read by Daodan up to the static graph.

    python benchmarks/box-context/cases.py <work> [case ...]

Each case of `examples/<case>/source.json` is fetched at its commit into `<work>/<case>/project` (one shallow fetch,
no LFS object) and read through `find_entry_points`, then the module graph's edges. By default `fast_scan` keeps the
container commands off. The records stay in `<work>/<case>/out`, never
in the project. Without names, the cases are `CASES`: every ninth of the corpus of 109 cases in alphabetical order,
chosen before any measure and kept by name since the corpus grew.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
EXAMPLES = ROOT / "examples"
CASES = ("actual", "biff", "czkawka", "fiber-go-template", "healthchecks", "javapoet", "linkding", "mealie", "otel-demo",
         "python-semver", "simplenote-electron", "tududi", "zls")


def fetched(case: str, work: Path) -> Path:
    """The project of `case` at its pinned commit, fetched once."""
    source = json.loads((EXAMPLES / case / "source.json").read_text(encoding="utf-8"))
    project = (work / case / "project").resolve()
    if (project / ".git").is_dir() and _git(project, "rev-parse", "HEAD").stdout.strip() == source["commit"]:
        return project
    project.mkdir(parents=True, exist_ok=True)
    for words in (("init", "-q"), ("remote", "add", "origin", source["repo"]),
                  ("fetch", "-q", "--depth", "1", "origin", source["commit"]), ("checkout", "-q", "FETCH_HEAD")):
        done = _git(project, *words)
        if done.returncode and words[0] != "remote":
            raise RuntimeError(f"{case}: git {words[0]} failed: {done.stderr.strip()[:300]}")
    return project


def _git(folder: Path, *words: str):
    return subprocess.run(["git", "-C", str(folder), *words], capture_output=True, text=True, timeout=1200,
                          env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})


def manifest(case: str, work: Path) -> Path:
    return (work / case / "out" / "manifest.sqlite").resolve()


def analysed(case: str, work: Path, *, fast_scan: bool = True) -> Path:
    """The manifest of `case`, its static records beside it: read once, then reused."""
    from daodan.core import modules, pipeline, snapshot
    out = manifest(case, work)
    if not out.is_file():
        out.parent.mkdir(parents=True, exist_ok=True)
        snapshot.read_project(fetched(case, work), out)
    steps = pipeline.run(out, stop="find_entry_points", fast_scan=fast_scan)
    if not fast_scan and not steps.get("find_modules", {}).get("premap"):
        raise RuntimeError(f"{case}: no pre-map after native discovery: {steps}")
    modules.ensure_graph(out)
    return out


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    for name in sys.argv[2:] or CASES:
        began = time.time()
        try:
            analysed(name, work)
            print(f"{name}: ready in {time.time() - began:.0f} s", flush=True)
        except Exception as error:  # noqa: BLE001 - one case that fails stops no other, and is said
            print(f"{name}: failed: {type(error).__name__}: {error}", flush=True)
