"""Re-use the inventory's stack scan. Only the fork's explicit, sited declarations are manifest facts."""
NAME, VERSION, RANK = "stack-analyser", "daodan/premap/v1", "scanner"


def declarations(stack: dict) -> list:
    from daodan.core import stack_analyser
    if stack.get("package_source") != stack_analyser.VERSION or NAME not in (stack.get("ran") or ()):
        return []
    return stack.get("packages") or []


def run(context):
    from daodan.core.premap.renovate import COMPOSER_PLATFORM
    if packages := declarations(context.stack):
        return {"version": context.stack["package_source"],
                "facts": {"packages": [p for p in packages if p["ecosystem"] != "composer"
                                       or not COMPOSER_PLATFORM.match(p["name"])]}}
