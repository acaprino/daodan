"""Re-use the inventory's stack scan. Mercury keeps file candidates, declarations and lock evidence distinct."""

from daodan.core.analysis_services import FactContext, FactResult
NAME, VERSION, RANK = "stack-analyser", "daodan/premap/v1", "scanner"


def declarations(stack: dict) -> list:
    return _facts(stack).get("packages", [])


def _facts(stack: dict) -> dict:
    from daodan.core import stack_analyser
    if stack.get("package_source") != stack_analyser.VERSION or NAME not in (stack.get("ran") or ()):
        return {}
    return {key: stack[key] for key in ("packages", "toolchains", "node_lockfiles") if stack.get(key)}


def stack_inputs(stack: dict) -> list:
    return [stack.get("package_source"), _facts(stack)]


def run(context: FactContext) -> FactResult | None:
    from daodan.core import mercury
    if facts := _facts(context.stack):
        if locks := facts.get("node_lockfiles"):
            facts["node_lockfiles"] = [mercury.selection_graph(lock) for lock in locks]
        return {"version": context.stack["package_source"], "facts": facts}
