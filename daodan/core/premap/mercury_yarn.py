"""Mercury reads local Yarn references and package origins in Kiri.

Mercury reads each `yarn.lock` beside a manifest with Yarn's own parser
(`@yarnpkg/parsers`' `parseSyml`, v1 and Berry, the version Mercury ships) and prints
the descriptors whose range names a folder (`file:`, `link:`, `portal:`): a local dependency a package of the registry
brings is written there only, in no manifest of the copy. One at an absolute path or outside the copy is a
`local_dependency_refused` gap (`preparation.refusal`), which keeps the restore of its folder from running
(`preparation.refusals`).
"""
from __future__ import annotations

import json
import posixpath

from daodan.core import stack_analyser
from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand
from daodan.core.premap import npm_lock
from daodan.core.premap.mercury_readers import ENV, YARN_LOCKS, YARN_NAME

NAME, VERSION, RANK = "mercury-yarn", stack_analyser.VERSION, "reader"
CACHE_KEYS = (stack_analyser.SHA256, "yarn-origins-v5")


def commands(context: FactContext) -> list[NativeCommand] | None:
    locks = _yarn_locks(context)
    if not locks:
        return None
    return [{"tool": "mercury", "argv": ["sh", "-c", YARN_LOCKS, YARN_NAME, *locks], "cwd": ".",
             "env": ENV, "phase": "execute"}]


def _yarn_locks(context) -> list[str]:
    """The inventoried `yarn.lock` beside each package manifest."""
    locks = []
    documents, _ = npm_lock.package_documents(context)
    for folder in documents:
        lock = posixpath.join(folder, "yarn.lock") if folder != "." else "yarn.lock"
        if lock in context.inventory.headers:
            locks.append(lock)
    return locks


def _yarn_refused(result: dict, declared: dict | None = None, expected: list[str] | None = None) -> list[dict]:
    """The `local_dependency_refused` gaps of the descriptors the Yarn command prints (`YARN_LOCKS`): the path of
    `name@protocol:path`, less Berry's `::` parameters, from the lock's folder or from the workspace its `locator`
    parameter names (a query string, Yarn's `structUtils.makeRange`); a failed read is a `model_failed` gap."""
    from urllib.parse import parse_qs
    from daodan.core import preparation
    from daodan.core.premap.origins import LOCAL, origin, registries, stated, whole
    unread = "Yarn could not parse yarn.lock. Check its syntax and retry in the container."
    try:
        replies = None if result["returncode"] else json.loads(result["stdout"])
    except ValueError:
        replies = None
    if not isinstance(replies, dict):
        return [{"kind": "model_failed", "path": lock, "detail": unread} for lock in expected or ["."]]
    gaps = []
    for lock in expected if expected is not None else replies:
        answer = replies.get(lock)
        folder = posixpath.dirname(lock) or "."
        if not isinstance(answer, dict) or not all(isinstance(answer.get(k), list) for k in ("origins", "descriptors")):
            gaps.append({"kind": "model_failed", "path": lock, "detail": unread})
            continue
        if declared is not None:
            pairs = [*((name, origin(url)) for name, url in answer["origins"]),
                     *((folded[:folded.index("@", 1)], LOCAL) for folded in answer["descriptors"])]
            pairs = pairs if answer.get("berry") else whole("npm", pairs)
            if urls := registries(pairs):
                declared.setdefault("node_declarations", []).append({"root": folder, **urls})
            for row in stated("npm", folder, pairs):
                declared.setdefault("package_origins", []).append(row)
        for descriptor in answer["descriptors"]:
            path, _, params = descriptor[descriptor.index("@", 1) + 1:].partition(":")[2].partition("::")
            locator = (parse_qs(params).get("locator") or [""])[0]
            base = posixpath.normpath(posixpath.join(folder, locator.partition("@workspace:")[2] or "."))
            gap = preparation.refusal(lock, descriptor, base, path)
            if gap:
                gaps.append(gap)
    return gaps


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult:
    facts = {}
    gaps = _yarn_refused(results[0], facts, commands[0]["argv"][4:])
    return {"facts": facts, "gaps": gaps}
