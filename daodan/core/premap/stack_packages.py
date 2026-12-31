"""Re-use the inventory's stack scan. Only Stack Analyzer's explicit, sited declarations are manifest facts, and the
releases that OSV-SCALIBR's readers find in the lockfiles are what these files say, never an installation."""

from daodan.core.analysis_services import FactContext, FactResult
NAME, VERSION, RANK = "stack-analyser", "daodan/premap/v1", "scanner"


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


def run(context: FactContext) -> FactResult | None:
    # Stack Analyzer declares no Composer platform package
    facts = {key: rows for key, rows in (("packages", declarations(context.stack)),
                                         ("lockfiles", lockfiles(context.stack))) if rows}
    if facts:
        return {"version": context.stack["package_source"], "facts": facts}
