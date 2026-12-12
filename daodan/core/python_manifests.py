"""Python declarations shared by build units and the pre-map. Nothing in setup.py is run."""
from __future__ import annotations

import ast
import configparser
from pathlib import PurePosixPath
import tomllib

from packaging.requirements import InvalidRequirement, Requirement


def uv_roots(inventory) -> list[str]:
    """The directories in which the pre-map can ask uv for a frozen model."""
    return [str(PurePosixPath(rel).parent) for rel in inventory.files
            if PurePosixPath(rel).name == "pyproject.toml" and (inventory.root / rel).with_name("uv.lock").is_file()]


def uv_manifests(inventory) -> set[str]:
    """Scope for the uv model. Globs select manifests to defer, only uv can establish membership."""
    if inventory is None:
        return set()
    if hasattr(inventory, "_uv_manifests"):
        return inventory._uv_manifests
    files = set()
    for folder in uv_roots(inventory):
        rel = str(PurePosixPath(folder) / "pyproject.toml")
        files.add(rel)
        try:
            data = tomllib.loads(inventory.text(rel))
        except tomllib.TOMLDecodeError:
            continue  # the declaration reader reports the syntax error
        workspace = table(table(table(data.get("tool")).get("uv")).get("workspace"))

        def selected(key):
            patterns = workspace.get(key)
            return {str(PurePosixPath(path) / "pyproject.toml")
                    for pattern in patterns if isinstance(pattern, str)
                    for path in inventory.glob_directories(folder, pattern)} if isinstance(patterns, list) else set()
        files.update((selected("members") - selected("exclude")) & inventory.headers.keys())
    inventory._uv_manifests = files
    return files


def requirement(value) -> Requirement | None:
    """Parse one complete PEP 508 requirement. A rejected value has no trustworthy name, version or URL."""
    if isinstance(value, str):
        try:
            return Requirement(value)
        except InvalidRequirement:
            pass
    return None


def table(value) -> dict:
    return value if isinstance(value, dict) else {}


def lists(data: dict):
    """Where each PEP 508 list is declared. PEP 735 include records reference other groups, already listed."""
    project, tool = table(data.get("project")), table(data.get("tool"))
    yield "project.dependencies", project.get("dependencies")
    for name, items in table(project.get("optional-dependencies")).items():
        yield f"project.optional-dependencies.{name}", items
    for name, items in table(data.get("dependency-groups")).items():
        yield f"dependency-groups.{name}", items
    yield "tool.uv.dev-dependencies", table(tool.get("uv")).get("dev-dependencies")
    for name, items in table(table(tool.get("pdm")).get("dev-dependencies")).items():
        yield f"tool.pdm.dev-dependencies.{name}", items
    for name, env in table(table(tool.get("hatch")).get("envs")).items():
        yield f"tool.hatch.envs.{name}.dependencies", table(env).get("dependencies")
    yield "build-system.requires", table(data.get("build-system")).get("requires")


def poetry_tables(data: dict):
    """Poetry maps dependency names to constraints, local paths and source tables."""
    poetry = table(table(data.get("tool")).get("poetry"))
    for name in ("dependencies", "dev-dependencies"):
        yield f"tool.poetry.{name}", table(poetry.get(name))
    for name, group in table(poetry.get("group")).items():
        yield f"tool.poetry.group.{name}.dependencies", table(table(group).get("dependencies"))


def setup_cfg(text: str):
    """Read setup.cfg once per consumer. A URL fragment is part of the requirement."""
    parser = configparser.ConfigParser(interpolation=None, inline_comment_prefixes=("#",))
    parser.read_string(text)
    options = [("options.install_requires", parser.get("options", "install_requires", fallback=""))]
    if parser.has_section("options.extras_require"):
        options += [(f"options.extras_require.{name}", value)
                    for name, value in parser.items("options.extras_require")]
    return parser, [(where, [line.strip() for line in value.splitlines() if line.strip()])
                    for where, value in options]


def setup_keywords(text: str) -> dict:
    """Literal setup() arguments, including references to module-level literal constants.

    Select calls and assignments by Python syntax. Decode each value with Python's literal parser.
    A present keyword with a computed value maps to None. Several calls cannot identify one distribution.
    """
    from daodan.core.manifest_syntax import tree
    root, said, picked = tree("python", text)

    def literal(node):
        try:
            return ast.literal_eval(said(node))
        except (ValueError, SyntaxError, TypeError):
            return None

    def at_module_scope(node):
        # Parent access can return distinct wrappers for the same module node.
        parent = node.parent
        if parent.type == "expression_statement":
            parent = parent.parent
        return parent.type == "module"

    constants = {}
    calls = []
    for node in picked(root, ["assignment", "call"]):
        if node.type == "assignment":
            if not at_module_scope(node):
                continue
            left, right = node.child_by_field_name("left"), node.child_by_field_name("right")
            if left and left.type == "identifier" and right:
                constants[said(left)] = literal(right)
            continue
        function = node.child_by_field_name("function")
        if function.type == "attribute":
            function = function.child_by_field_name("attribute")
        if function.type != "identifier" or said(function) != "setup":
            continue
        values = {}
        for arg in node.child_by_field_name("arguments").named_children:
            if arg.type != "keyword_argument":
                continue
            value = arg.child_by_field_name("value")
            values[said(arg.child_by_field_name("name"))] = (
                constants.get(said(value)) if value.type == "identifier" and at_module_scope(node) else literal(value))
        calls.append(values)
    return calls[0] if len(calls) == 1 else {}
