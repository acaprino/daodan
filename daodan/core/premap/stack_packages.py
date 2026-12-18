"""Re-use the inventory's stack scan. Only Stack Analyzer's explicit, sited declarations are manifest facts."""

from daodan.core.analysis_services import FactContext, FactResult
NAME, VERSION, RANK = "stack-analyser", "daodan/premap/v1", "scanner"


def declarations(stack: dict) -> list:
    from daodan.core import stack_analyser
    if stack.get("package_source") != stack_analyser.VERSION or NAME not in (stack.get("ran") or ()):
        return []
    return stack.get("packages") or []


def stack_inputs(stack: dict) -> list:
    return [stack.get("package_source"), declarations(stack)]


def run(context: FactContext) -> FactResult | None:
    if packages := declarations(context.stack):  # Stack Analyzer declares no Composer platform package
        return {"version": context.stack["package_source"], "facts": {"packages": packages}}
