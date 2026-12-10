"""Shared checkout and evidence reporting for the Modal build-tool benchmark."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
import subprocess
from urllib.parse import urlsplit


def checkout(project: Path, repository: str, commit: str) -> None:
    project.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=project, check=True, timeout=30)
    subprocess.run(["git", "fetch", "-q", "--depth=1", f"https://github.com/{repository}.git", commit],
                   cwd=project, check=True, timeout=120)
    subprocess.run(["git", "checkout", "-q", "--detach", commit], cwd=project, check=True, timeout=30)


def checkout_source(project: Path, source: dict) -> None:
    repo, commit = source["repo"], source["commit"]
    url = urlsplit(repo)
    if url.scheme != "https" or url.netloc != "github.com" or not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("the catalog must name a GitHub repository and a full commit")
    project.mkdir()
    env = {**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"}
    for words in (("init", "-q"), ("fetch", "-q", "--depth=1", repo, commit),
                  ("-c", "core.hooksPath=/dev/null", "checkout", "-q", "--detach", "FETCH_HEAD")):
        subprocess.run(["git", *words], cwd=project, env=env, check=True, timeout=180, capture_output=True)


def report(tool: str, repository: str, commit: str, phase: str, argv: list[str], *, cwd: str = ".",
           returncode: int | None = None, evidence: str = "", gap: str = "", verified: bool = True) -> None:
    status = "blocked" if returncode is None else "passed" if returncode == 0 and verified else "failed"
    print("\nBUILD_TOOL_RESULT " + json.dumps({
        "tool": tool, "repository": repository, "commit": commit, "phase": phase, "cwd": cwd,
        "argv": argv, "returncode": returncode, "status": status, "evidence": evidence, "gap": gap,
    }), flush=True)
