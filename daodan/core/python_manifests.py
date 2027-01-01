"""Python declarations shared by build units and the pre-map. Nothing in setup.py is run."""
from __future__ import annotations

import ast
from collections import Counter
import configparser
from pathlib import PurePosixPath
import tomllib

from packaging.requirements import InvalidRequirement, Requirement

PROJECT_FILES = {"python": "pyproject.toml", "uv": "uv.lock"}
# The files `is_requirements` takes, for a module that looks for them.
REQUIREMENTS = ("*requirements*.txt", "*requirements*.in", r"/(?:^|/)requirements/[^/]+\.(?:txt|in)$/")


def is_requirements(rel: str) -> bool:
    path = PurePosixPath(rel)
    return path.suffix in (".txt", ".in") and ("requirements" in path.name or path.parent.name == "requirements")


def requirements_home(rel: str) -> str:
    """The folder a requirements file speaks for: its own, or the one above a `requirements/` folder."""
    folder = PurePosixPath(rel).parent
    return str(folder.parent if folder.name == "requirements" else folder)


def uv_projects(files, headers) -> list[str]:
    """Return manifest folders with a sibling lock, also usable on the files of an individual module."""
    return [str(PurePosixPath(rel).parent) for rel in files
            if rel.rsplit("/", 1)[-1] == "pyproject.toml" and str(PurePosixPath(rel).with_name("uv.lock")) in headers]


def uv_roots(inventory) -> list[str]:
    """The directories in which the pre-map can ask uv for a frozen model."""
    return uv_projects(inventory.files, inventory.headers)


def document(inventory, rel: str, text: str):
    """Share one read-only parse of a verified Python manifest among readers of this inventory."""
    parse = {
        "pyproject.toml": tomllib.loads,
        "hatch.toml": tomllib.loads,
        "Pipfile": tomllib.loads,
        "setup.cfg": setup_cfg,
        "setup.py": _setup_call,
    }[PurePosixPath(rel).name]
    if inventory is None:
        return parse(text)
    if not hasattr(inventory, "_python_documents"):
        inventory._python_documents = {}
    if rel not in inventory._python_documents:
        inventory._python_documents[rel] = parse(text)
    return inventory._python_documents[rel]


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
            data = document(inventory, rel, inventory.text(rel))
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
        yield f"tool.hatch.envs.{name}.extra-dependencies", table(env).get("extra-dependencies")
    yield "build-system.requires", table(data.get("build-system")).get("requires")


def hatch_toml_lists(data: dict):
    """PEP 508 dependency lists declared in standalone `hatch.toml` `[envs.*]` tables."""
    for name, env in table(data.get("envs")).items():
        yield f"envs.{name}.dependencies", table(env).get("dependencies")
        yield f"envs.{name}.extra-dependencies", table(env).get("extra-dependencies")


def poetry_tables(data: dict):
    """Poetry maps dependency names to constraints, local paths and source tables."""
    poetry = table(table(data.get("tool")).get("poetry"))
    for name in ("dependencies", "dev-dependencies"):
        yield f"tool.poetry.{name}", table(poetry.get(name))
    for name, group in table(poetry.get("group")).items():
        yield f"tool.poetry.group.{name}.dependencies", table(table(group).get("dependencies"))


def sources(data: dict):
    """Source tables, including each alternative of a conditional uv or Poetry dependency."""
    uv = table(table(data.get("tool")).get("uv"))
    for where, group in [("tool.uv.sources", table(uv.get("sources"))), *poetry_tables(data)]:
        for name, value in group.items():
            for entry in value if isinstance(value, list) else [value]:
                if isinstance(entry, dict):
                    yield where, name, entry


def setup_lines(value):
    """A literal setup() requirement value as logical lines, keeping computed or invalid items for gaps."""
    from pip_requirements_parser import TextLine, preprocess

    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (tuple, list)):
        return value
    lines = []
    for item in value:
        if isinstance(item, str):
            # Only pip's line handling here. The consumers validate each requirement with packaging.
            lines.extend(row.line for row in preprocess(item) if isinstance(row, TextLine))
        else:
            lines.append(item)
    return lines


def setup_groups(values: dict):
    """Split literal setup() requirements into logical lines (`setup_lines`)."""
    if "install_requires" in values:
        yield "setup.install_requires", setup_lines(values["install_requires"])
    extras = values.get("extras_require", {})
    if isinstance(extras, dict):
        for name, items in extras.items():
            yield f"setup.extras_require.{name}", setup_lines(items)
    else:
        yield "setup.extras_require", None


def setup_cfg(text: str):
    """Parse setup.cfg. A URL fragment is part of the requirement."""
    parser = configparser.ConfigParser(interpolation=None, inline_comment_prefixes=("#",))
    parser.read_string(text)
    options = [("options.install_requires", parser.get("options", "install_requires", fallback=""))]
    if parser.has_section("options.extras_require"):
        options += [(f"options.extras_require.{name}", value)
                    for name, value in parser.items("options.extras_require")]
    return parser, [(where, [line.strip() for line in value.splitlines() if line.strip()])
                    for where, value in options]


def setup_keywords(text: str) -> dict:
    """Requirement readers need only the keywords, including when there is no declaration."""
    return _setup_call(text) or {}


_PACKAGING_MODULES = ("setuptools", "distutils", "skbuild", "cx_Freeze", "numpy.distutils")


def _is_packaging_module(name: str) -> bool:
    return any(name == mod or name.startswith(mod + ".") for mod in _PACKAGING_MODULES)


def _setup_call(text: str) -> dict | None:
    """Literal setup() arguments, including references to module-level literal constants.

    None means there is no call. An empty mapping still identifies a declaration.
    Select calls and assignments by Python syntax. Decode each value with Python's literal parser.
    A present keyword with a computed value maps to None. Several calls cannot identify one distribution.
    A constant is a name bound once in the module, at its top level and before the call. A list, a dict
    or a set is a constant only when the file names it nowhere else outside the call, since a method can
    change it. A name a function binds is its own local, unless the function declares it global.
    A star import can bind any name, so the file then has no constants: only running it tells.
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

    scopes = [(scope.start_byte, scope.end_byte)
              for scope in picked(root, ["function_definition", "class_definition", "lambda"])]

    def enclosed(node):
        return any(start < node.start_byte < end for start, end in scopes)

    def dotted(node):
        parts = []
        while node is not None and node.type == "attribute":
            attr = node.child_by_field_name("attribute")
            if attr is None or attr.type != "identifier":
                return None
            parts.append(said(attr))
            node = node.child_by_field_name("object")
        if node is None or node.type != "identifier":
            return None
        parts.append(said(node))
        return ".".join(reversed(parts))

    packaging_aliases: set[str] = set()

    def is_setup(node):
        callee = dotted(node.child_by_field_name("function"))
        if callee is None:
            return False
        if callee == "setup":
            return True
        receiver, sep, attr = callee.rpartition(".")
        if not sep or attr != "setup":
            return False
        return _is_packaging_module(receiver) or receiver.split(".", 1)[0] in packaging_aliases

    def names(target):
        """The names a target binds: itself or what it unpacks, never an attribute or a subscript."""
        if target is None or target.type == "identifier":
            return [target] if target is not None else []
        return [name for name in picked(target, ["identifier"])
                if name.parent.type in ("pattern_list", "tuple_pattern", "list_pattern", "list_splat_pattern",
                                        "as_pattern_target", "dotted_name", "expression_list")
                and (name.parent.type != "dotted_name" or name.parent.start_byte == name.start_byte)]

    def bindings(node):
        if node.type in ("global_statement", "nonlocal_statement", "delete_statement"):
            return [name for part in node.named_children for name in names(part)]
        if enclosed(node):
            return []  # a local of a function or class
        if node.type in ("assignment", "augmented_assignment", "for_statement"):
            return names(node.child_by_field_name("left"))
        if node.type == "named_expression":
            return names(node.child_by_field_name("name"))
        if node.type in ("function_definition", "class_definition"):
            return names(node.child_by_field_name("name"))
        if node.type in ("as_pattern", "aliased_import", "except_clause"):
            return names(node.child_by_field_name("alias"))
        if node.type in ("import_statement", "import_from_statement"):
            return [name for part in node.children_by_field_name("name") if part.type == "dotted_name"
                    for name in names(part)]
        return []

    def read(node):
        parent = node.parent
        field = {"keyword_argument": "name", "attribute": "attribute"}.get(parent.type)
        return not (field and parent.child_by_field_name(field).start_byte == node.start_byte)

    binders = ["assignment", "augmented_assignment", "for_statement", "named_expression", "function_definition",
               "class_definition", "as_pattern", "aliased_import", "except_clause", "import_statement",
               "import_from_statement",
               "delete_statement", "global_statement", "nonlocal_statement"]
    nodes = picked(root, binders + ["call", "identifier", "wildcard_import"])
    for node in nodes:
        if node.type == "import_statement":
            for part in node.children_by_field_name("name"):
                if part.type == "aliased_import":
                    target, alias = part.child_by_field_name("name"), part.child_by_field_name("alias")
                    if target is not None and alias is not None and _is_packaging_module(said(target)):
                        packaging_aliases.add(said(alias))
        elif node.type == "import_from_statement":
            mod = node.child_by_field_name("module_name")
            if mod is None or not _is_packaging_module(said(mod)):
                continue
            for part in node.children_by_field_name("name"):
                if part.type == "aliased_import":
                    alias = part.child_by_field_name("alias")
                    if alias is not None:
                        packaging_aliases.add(said(alias))
                elif part.type == "dotted_name":
                    packaging_aliases.add(said(part))
    setups = [node for node in nodes if node.type == "call" and is_setup(node)]
    if not setups:
        return None
    passed = [(given.start_byte, given.end_byte) for node in setups if (given := node.child_by_field_name("arguments"))]
    bound = [name for node in nodes if node.type in binders for name in bindings(node)]
    targets = {name.start_byte for name in bound}
    bound = Counter(said(name) for name in bound)
    mentions = Counter(said(node) for node in nodes if node.type == "identifier" and node.start_byte not in targets
                       and read(node) and not any(start <= node.start_byte < end for start, end in passed))
    starred = any(node.type == "wildcard_import" for node in nodes)
    constants = {}
    calls = []
    for node in nodes:  # in source order: a name bound after the call is unknown at the call
        if node.type == "assignment" and at_module_scope(node):
            left, right = node.child_by_field_name("left"), node.child_by_field_name("right")
            if left and left.type == "identifier" and right:
                value = literal(right)
                changeable = isinstance(value, (list, dict, set)) and mentions[said(left)] > 0
                constants[said(left)] = None if starred or bound[said(left)] != 1 or changeable else value
        elif node.type == "call" and is_setup(node):
            values = {}
            for arg in node.child_by_field_name("arguments").named_children:
                if arg.type != "keyword_argument":
                    continue
                value = arg.child_by_field_name("value")
                values[said(arg.child_by_field_name("name"))] = (
                    constants.get(said(value)) if value.type == "identifier" and not enclosed(node)
                    else literal(value))
            calls.append(values)
    return calls[0] if len(calls) == 1 else {}
