"""Literal dependencies and catalog uses in Gradle's Groovy and Kotlin DSLs.

The Kotlin grammar has calls and infix expressions. The Groovy grammar groups a command's units and
its optional argument blocks. A configuration can also be named explicitly by `add`. Project paths and build membership belong to Gradle.
"""
from __future__ import annotations

from daodan.core.manifest_syntax import tree

# DependencyHandler entry points and the configurations of Gradle's JVM plugins. Source sets prefix the
# configuration with their name, e.g. testImplementation. A custom configuration can use add(name, value).
CONFIGURATIONS = ("implementation", "api", "compileOnly", "compileOnlyApi", "runtimeOnly", "annotationProcessor",
                  "classpath", "compile", "runtime", "kapt", "ksp")
SUFFIXES = tuple(key[0].upper() + key[1:] for key in CONFIGURATIONS)
WRAPPERS = {"platform", "enforcedPlatform", "testFixtures", "variantOf"}


def _children(node):
    return [child for child in node.named_children if not child.is_extra]


def _literal(node, said):
    if node.type not in ("string_literal", "string"):
        return None
    value = said(node)
    if "\\" in value:
        return None
    quotes = 3 if value.startswith('"""') else 1
    return value[quotes:-quotes]


def _plugin(method, value, version):
    if value and "$" not in value:
        if method == "kotlin":
            return f"org.jetbrains.kotlin.{value}", version
        if method == "id" and "." in value:
            return value, version
    return None


def _coordinate(value):
    """The literal argument's Maven coordinate (group:name[:version[:classifier]][@extension])."""
    if not value:
        return None
    fields = value.partition("@")[0].split(":")
    if len(fields) not in (2, 3, 4) or any(not part or not all(c.isalnum() or c in "_-." for c in part)
                                          for part in fields[:2]):
        return None
    return ":".join(fields[:2]), fields[2] if len(fields) > 2 and fields[2] and "$" not in fields[2] else None


def _child(node, kind):
    return next((child for child in node.named_children if child.type == kind), None) if node else None


def _kotlin_call(node, said):
    if node is None or node.type != "call_expression":
        return "", []
    parts = _children(node)
    if len(parts) != 2:
        return "", []
    args = _child(parts[1], "value_arguments")
    values = [_children(arg) for arg in _children(args)] if args else []
    return said(parts[0]), [value[0] for value in values if len(value) == 1]


def _kotlin(block, said):
    suffix = _child(block, "call_suffix")
    body = _child(_child(_child(suffix, "annotated_lambda"), "lambda_literal"), "statements")
    for stmt in _children(body) if body else ():
        # The left operand of `apply false` can itself be `id("…") version "…"`.
        call, version = stmt, None
        if call.type == "infix_expression":
            parts = _children(call)
            if len(parts) == 3 and said(parts[1]) == "apply":
                call = parts[0]
        if call.type == "infix_expression":
            parts = _children(call)
            if len(parts) == 3 and said(parts[1]) == "version":
                call, version = parts[0], _literal(parts[2], said)
        method, values = _kotlin_call(call, said)
        yield stmt, method, values, version


def _groovy_call(node, said):
    parts = _children(node)
    if node.type != "unit" or len(parts) != 1:
        return "", []
    head = parts[0]
    if head.type == "func":
        call = _children(head)
        if len(call) == 2:
            return said(call[0]), _children(call[1])
    return said(head), []


def _groovy(block, said):
    for statement in _children(block):
        if statement.type not in ("command", "end_command"):
            continue
        parts = _children(statement)
        # A trailing configuration closure belongs to this call. Its body declares no dependencies.
        if parts and parts[0].type == "block":
            parts = _children(parts[0])[:1]
        if not parts:
            continue
        method, values = _groovy_call(parts[0], said)
        if values:
            tail = parts[1:]
        else:
            values, tail = parts[1:2], parts[2:]
        version = _literal(tail[1], said) if len(tail) >= 2 and said(tail[0]) == "version" else None
        yield statement, method, values, version


def packages(rel, text, accessors):
    """Literal packages and the longest catalog aliases used in either DSL, with the line of use."""
    kotlin = rel.endswith(".kts")
    root, said, picked = tree("kotlin" if kotlin else "groovy", text + "\n")
    read, call = (_kotlin, _kotlin_call) if kotlin else (_groovy, _groovy_call)
    for block in picked(root, ("call_expression" if kotlin else "block",)):
        parts = _children(block)
        scope = said(parts[0]) if parts else ""
        if scope not in ("plugins", "dependencies", "constraints"):
            continue
        for stmt, method, values, version in read(block, said):
            if not values:
                continue
            if scope == "plugins":
                if plugin := _plugin(method, _literal(values[0], said), version):
                    yield *plugin, stmt.start_point[0] + 1, None
                if method != "alias":
                    continue
            elif method == "add":
                values = values[1:]
            elif method not in CONFIGURATIONS and not method.endswith(SUFFIXES):
                continue
            for value in values:
                wrapper, wrapped = call(value, said)
                if wrapper in WRAPPERS and wrapped:
                    value = wrapped[0]
                line = value.start_point[0] + 1
                if scope != "plugins" and (coord := _coordinate(_literal(value, said))):
                    yield *coord, line, None
                if not accessors or value.type not in ("navigation_expression", "unit", "call_expression"):
                    continue
                path = [said(part) for part in picked(value, ("simple_identifier" if kotlin else "identifier",))]
                if path[:1] != ["libs"]:
                    continue
                while len(path) > 1:
                    key = ".".join(path[1:])
                    if key in accessors:
                        for name, pinned in accessors[key]:
                            yield name, pinned, line, key
                        break
                    path.pop()
