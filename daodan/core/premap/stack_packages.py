"""Re-use the inventory's stack scan. Mercury keeps file candidates, declarations and lock evidence distinct."""

from pathlib import PurePosixPath
import posixpath
import tomllib

from daodan.core.analysis_services import FactContext, FactResult
NAME, VERSION, RANK = "stack-analyser", "daodan/premap/v2", "scanner"


def declarations(stack: dict) -> list:
    return _facts(stack).get("packages", [])


def _facts(stack: dict) -> dict:
    from daodan.core import stack_analyser
    if stack.get("package_source") != stack_analyser.VERSION or NAME not in (stack.get("ran") or ()):
        return {}
    return {key: stack[key] for key in ("packages", "toolchains", "node_lockfiles") if stack.get(key)}


def stack_inputs(stack: dict) -> list:
    return [stack.get("package_source"), _facts(stack)]


def _cargo_sites(rows, inventory):
    """Join only explicit workspace inheritance, including renamed crates and non-ancestor workspaces."""
    shared, uses = {}, {}
    for item in rows:
        if item["ecosystem"] != "crates":
            continue
        path = item["declared_in"].partition("#")[0]
        if item.get("group") == "workspace.dependencies":
            shared.setdefault(path, {})[item.get("alias", item["name"])] = item
        elif item.get("inherited"):
            uses.setdefault(path, []).append(item)
    if not shared or not uses:
        return rows
    owners = {}
    for path in uses:
        folder = PurePosixPath(path).parent
        for parent in (folder, *folder.parents):
            rel = (parent / "Cargo.toml").as_posix()
            if rel not in inventory.headers:
                continue
            if rel not in owners:
                try:
                    doc = tomllib.loads(inventory.text(rel))
                except (ValueError, RecursionError, OSError):
                    doc = {}
                pkg = doc.get("package")
                owner = pkg.get("workspace") if isinstance(pkg, dict) else None
                owners[rel] = ("." if "workspace" in doc else owner if isinstance(owner, str) else None)
            owner = owners[rel]
            if owner is None:
                continue
            table = shared.get(posixpath.normpath((parent / owner / "Cargo.toml").as_posix()), {})
            for use in uses[path]:
                entry = table.get(use.get("alias", use["name"]))
                if entry and entry["name"] == use["name"]:
                    entry.setdefault("used_in", []).append(use["declared_in"])
            break
    return rows


def run(context: FactContext) -> FactResult | None:
    from daodan.core import mercury
    if facts := _facts(context.stack):
        if rows := facts.get("packages"):
            facts["packages"] = _cargo_sites([dict(row) for row in rows], context.inventory)
        if locks := facts.get("node_lockfiles"):
            facts["node_lockfiles"] = [mercury.selection_graph(lock) for lock in locks]
        return {"version": context.stack["package_source"], "facts": facts}
