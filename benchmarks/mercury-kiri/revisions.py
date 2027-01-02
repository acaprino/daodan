"""The revisions the pairs compare, and the proof that a checkout is one of them.

`HISTORICAL` is the published comparison, `.35` against `.37`. A candidate is compared with the same reference, and is
the revision in the committed `candidate.json`.
"""

from __future__ import annotations

import ast
import hashlib
import json
import subprocess
from pathlib import Path

SCHEMA = "daodan/mercury-pair/v1"
REFERENCE = {
    "commit": "22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb",
    "version": "1.27.6-daodan.35",
    "sha256": "740880d1b1d45d85a492b798fa4b7fedfa4689fd6ee612449fc2b738c80e9883",
    "archive": "daodan/data/stack-analyzer.tgz",
}
HISTORICAL = {"a": REFERENCE["commit"], "b": "c13de38e55565b183f27598d615e9c4711e316aa"}
CANDIDATE, ARCHIVE = Path(__file__).resolve().with_name("candidate.json"), "daodan/data/mercury.tgz"


class Refused(RuntimeError):
    """A revision that is not the reviewed one: nothing is measured with it."""


def pins(path=CANDIDATE):
    """The two revisions of every pair. An abbreviated or malformed identifier is refused before anything is fetched."""
    chosen = json.loads(path.read_bytes())
    if not isinstance(chosen, dict) or chosen.keys() != {"commit", "version", "sha256"}:
        raise Refused(f"{path.name} must hold commit, version and sha256")
    for name, size in (("commit", 40), ("sha256", 64)):
        value = chosen[name]
        if not isinstance(value, str) or len(value) != size or not set(value) <= set("0123456789abcdef"):
            raise Refused(f"{path.name}: {name} is not {size} lowercase hexadecimal digits")
    if chosen["commit"] == REFERENCE["commit"]:
        raise Refused(f"{path.name} names the reference itself")
    return {"a": REFERENCE, "b": {**chosen, "archive": ARCHIVE}}


def verify(folder, pin):
    """What the checkout is: its commit, what its recogniser declares (read as syntax) and the archive it carries."""
    tree = ast.parse((folder / "daodan/core/stack_analyser.py").read_bytes())
    declared = {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) in ("VERSION", "SHA256")
    }
    found = {
        "commit": git(folder, "rev-parse", "HEAD"),
        "version": declared.get("VERSION"),
        "sha256": declared.get("SHA256"),
        "archive_sha256": hashlib.sha256((folder / pin["archive"]).read_bytes()).hexdigest(),
    }
    expected = {**{k: pin[k] for k in ("commit", "version", "sha256")}, "archive_sha256": pin["sha256"]}
    if wrong := [f"{k} {found[k]}" for k in expected if found[k] != expected[k]]:
        raise Refused(f"the checkout of {pin['version']} is not the pinned one: {', '.join(wrong)}")
    return found


def git(folder, *words):
    return subprocess.check_output(["git", *words], cwd=folder, text=True, timeout=60).strip()
