"""Shared checkout and evidence reporting for the Modal build-tool benchmark."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess


def checkout(project: Path, repository: str, commit: str) -> None:
    project.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=project, check=True, timeout=30)
    subprocess.run(["git", "fetch", "-q", "--depth=1", f"https://github.com/{repository}.git", commit],
                   cwd=project, check=True, timeout=120)
    subprocess.run(["git", "checkout", "-q", "--detach", commit], cwd=project, check=True, timeout=30)


def report(tool: str, repository: str, commit: str, phase: str, argv: list[str], *, cwd: str = ".",
           returncode: int | None = None, evidence: str = "", gap: str = "", verified: bool = True) -> None:
    status = "blocked" if returncode is None else "passed" if returncode == 0 and verified else "failed"
    print("\nBUILD_TOOL_RESULT " + json.dumps({
        "tool": tool, "repository": repository, "commit": commit, "phase": phase, "cwd": cwd,
        "argv": argv, "returncode": returncode, "status": status, "evidence": evidence, "gap": gap,
    }), flush=True)
