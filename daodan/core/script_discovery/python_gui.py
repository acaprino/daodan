"""Propose a script start from stack-analyser's GUI import and Python's call sites in the same file.

Packaging metadata describes installed entry points only. A source-based start stays a proposal. The stack
owns toolkit identities, the registry owns surfaces, and the Python adapter supplies import aliases and calls.
"""
from __future__ import annotations

import ast
from collections import defaultdict
from pathlib import PurePosixPath

from daodan.core.graph_algorithms import reachable
from daodan.core.languages.semantic import python_semantics


def _imports(stack):
    """GUI imports reported by stack-analyser, grouped by source file."""
    from daodan.core import service_registry

    signs = [(entry["id"], sign) for entry in stack.get("found", ()) for sign in entry.get("signs", ())
             if sign.get("sign") == "source" and sign.get("source") == "stack-analyser"
             and PurePosixPath(sign.get("path") or "").suffix in (".py", ".pyw")]
    if not signs:
        return {}
    desktop = {entry["id"] for entry in service_registry.load()["entries"] if entry.get("surface") == "desktop"}
    found = defaultdict(set)
    for ident, sign in signs:
        if ident in desktop:
            found[sign["path"]].add(sign["value"])
    return {path: sorted(names) for path, names in found.items()}


def _launch_line(facts, modules):
    """A call on an imported toolkit or its subclass, through unambiguous local functions. Never import the script."""
    bindings = defaultdict(list)
    for entry in facts["imports"]:
        name = entry["module"]
        if entry["mode"] == "named":
            name += "." + entry["imported"]
        toolkit = any(name == module or name.startswith(module + ".") for module in modules)
        bindings[entry["scope"], entry["local"]].append(("toolkit" if toolkit else "import", name))
    for decl in facts["declarations"]:
        bindings[decl["scope"], decl["name"]].append((decl["kind"], decl["id"]))

    parents = {scope["id"]: scope["parent"] for scope in facts["scopes"]}

    def binding(scope, name):
        while scope is not None:
            targets = bindings.get((scope, name))
            if targets:
                return targets[0] if len(targets) == 1 else (None, None)
            scope = parents[scope]
        return None, None

    gui_classes = {decl["id"] for decl in facts["declarations"] if decl["kind"] == "class"
                   and not decl["dynamic_class"] and any(binding(decl["scope"], base.split(".")[0])[0] == "toolkit"
                                                         for base in decl["bases"])}
    calls, gui = defaultdict(set), []
    for ref in facts["references"]:
        if ref["kind"] != "call" or not ref["parts"]:
            continue
        head, *rest = ref["parts"]
        kind, target = binding(ref["scope"], head)
        if kind == "toolkit" or (kind == "class" and target in gui_classes and not rest):
            gui.append((ref["caller"], ref["span"][0]))
        elif kind == "function" and not rest:
            calls[ref["caller"]].add(target)
    invoked = reachable([None], lambda caller: calls.get(caller, ()))
    return next((line for caller, line in gui if caller in invoked), None)


def inputs(manifest, record):
    """Add source-backed desktop starts and return the Python files the command task can inspect.

    A GUI import identifies evidence for the configured tool. A direct script invocation also
    needs a toolkit call reachable from module scope. Package entry points need their package context.
    """
    from daodan.core import premap, stack_recognition
    from daodan.core.commands import GRADES
    from daodan.core.module_inventory import _Inventory
    from daodan.core.snapshot_store import inventory_digest, open_snapshot

    stack = stack_recognition.recorded(manifest)
    digest = stack.get("inventory_digest")
    binding = record.get("binding")
    if not digest or binding and binding.get("inventory_digest") != digest:
        return record, ()
    candidates = _imports(stack)
    if not candidates or binding and not premap.binding_matches(manifest, binding):
        return record, ()

    starts = []
    gaps = []
    declared = {start.get("root") or "." for start in record.get("starts", ())
                if start.get("surface") == "desktop" or start.get("by") == "user"}
    with open_snapshot(manifest) as store:
        if not binding and inventory_digest(store) != digest:
            return record, ()
        inventory = None
        for path, modules in sorted(candidates.items()):
            script = PurePosixPath(path)
            root = script.parent.as_posix()
            if script.name in ("__init__.py", "__main__.py") or root in declared:
                continue
            try:
                entry = store.get_file(path) or {}
                facts = entry.get("semantic") if entry.get("status") == "parsed" else None
                if facts is None:  # an inventory-only snapshot still has the hash for a verified source read
                    if inventory is None:
                        inventory = _Inventory(store)
                    facts = python_semantics(ast.parse(inventory.text(path)))
                if any(entry["module"].startswith(".") for entry in facts["imports"]):
                    continue  # a direct file invocation cannot resolve a package-relative import
                line = _launch_line(facts, modules)
            except (ValueError, SyntaxError, RecursionError) as error:
                gaps.append({"kind": "script_unread", "path": path, "detail": str(error)})
                continue
            if line is not None:
                argument = f"./{script.name}" if script.name.startswith("-") else script.name
                starts.append({"root": root, "mode": "run", "runner": "python", "argv": ["python", argument],
                               "surface": "desktop", "declared_in": f"{path}#L{line}", "port": None,
                               "needs_build": False, "grade": GRADES["assistant"], "proposed_by": "script_discovery"})
    result = dict(record)
    if starts:
        result["starts"] = [*record.get("starts", ()), *starts]
    if gaps:
        result["gaps"] = [*record.get("gaps", ()), *gaps]
    return result, candidates.keys()
