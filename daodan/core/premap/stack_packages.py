"""Re-use the inventory's stack scan. Only Stack Analyzer's explicit, sited declarations are manifest facts, and the
releases that its readers find in the lockfiles are what these files say, never an installation."""
from collections import defaultdict
import posixpath

from daodan.core import ecosystems
from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.premap import origins
NAME, VERSION, RANK = "stack-analyser", "daodan/premap/v1", "scanner"
SILENT = ("yarn.lock", "pnpm-lock.yaml", "bun.lock", "pdm.lock")  # their packages can have no address: the settings say it


def _facts(stack: dict, key: str) -> list:
    from daodan.core import stack_analyser
    if stack.get("package_source") != stack_analyser.VERSION or NAME not in (stack.get("ran") or ()):
        return []
    return stack.get(key) or []


def declarations(stack: dict) -> list:
    return _facts(stack, "packages")


def lockfiles(stack: dict) -> list:
    return _facts(stack, "lockfiles")


def stack_inputs(stack: dict) -> list:
    return [stack.get("package_source"), declarations(stack), lockfiles(stack)]


def _origins(locks: list) -> list:
    """Where the packages of each folder's lockfiles come from, by ecosystem."""
    pairs = defaultdict(list)
    for lock in locks:
        eco, given = lock.get("ecosystem"), lock.get("origins") or {}
        folder, file = posixpath.split(lock["path"])
        named = [(ecosystems.key(eco, name), url) for url, names in given.items() for name in names]
        pairs[eco, folder or "."] += origins.whole(eco, named)
        if file in SILENT:  # another lockfile of the folder must not say it for them
            held = {ecosystems.key(eco, name) for name, *_ in lock.get("packages", ())}
            pairs[eco, folder or "."] += [(name, origins.UNSAID) for name in held - {name for name, url in named if url}]
    return [row for (eco, folder), named in pairs.items() for row in origins.stated(eco, folder, named)]


def run(context: FactContext) -> FactResult | None:
    # Stack Analyzer declares no Composer platform package
    locks = lockfiles(context.stack)
    facts = {"packages": declarations(context.stack), "package_origins": _origins(locks),
             "lockfiles": [{key: value for key, value in lock.items() if key != "origins"} for lock in locks]}
    if facts := {key: rows for key, rows in facts.items() if rows}:
        return {"version": context.stack["package_source"], "facts": facts}
