"""Propose a script start from stack-analyser's GUI import and Python's call sites in the same main.py.

Packaging metadata describes installed entry points only. A source-based start stays a proposal. The stack
owns toolkit identities, the registry owns surfaces, and the Python adapter supplies import aliases and calls.
"""
from __future__ import annotations

import ast
from collections import defaultdict
from pathlib import PurePosixPath

from daodan.core.graph_algorithms import reachable
from daodan.core.languages.semantic import python_semantics


def imports(manifest, digest):
    """The desktop modules imported by each main.py in this inventory, also the reader's cache input."""
    from daodan.core import service_registry, stack_recognition

    stack = stack_recognition.recorded(manifest)
    if stack.get("inventory_digest") != digest:
        return {}
    signs = [(entry["id"], sign) for entry in stack.get("found", ()) for sign in entry.get("signs", ())
             if sign.get("sign") == "source" and sign.get("source") == "stack-analyser"
             and PurePosixPath(sign.get("path") or "").name == "main.py"]
    if not signs:
        return {}
    desktop = {entry["id"] for entry in service_registry.load()["entries"] if entry.get("surface") == "desktop"}
    found = defaultdict(set)
    for ident, sign in signs:
        if ident in desktop:
            found[sign["path"]].add(sign["value"])
    return {path: sorted(names) for path, names in found.items()}


def launch_line(text, modules):
    """A call on an imported toolkit or its subclass, through unambiguous local functions. Never import the script."""
    facts = python_semantics(ast.parse(text))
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
