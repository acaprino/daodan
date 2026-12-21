"""Preinstalled grammars plus Daodan's syntax-tree walk and Bash word reader."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from importlib import import_module
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from tree_sitter import Language, Node, Parser

from daodan.core.languages import _treesitter
from model import relative


class SyntaxUnavailable(ValueError):
    """The input requires syntax that this reader cannot prove."""


@cache
def grammar(name: str) -> Language:
    try:
        binding = import_module("tree_sitter_" + name)
    except ImportError as error:
        raise SyntaxUnavailable(f"Missing tree-sitter grammar: {name}") from error
    return Language(binding.language())


def parse(name: str, text: str) -> Node:
    # Wheels supply the grammars. Daodan's optional pack loader may fetch a bundle.
    root = Parser(grammar(name)).parse(text.encode()).root_node
    if root.has_error:
        raise SyntaxUnavailable(f"Invalid {name} syntax")
    return root


def text(node: Node) -> str:
    return node.text.decode()


def line(node: Node) -> int:
    return node.start_point.row + 1


@cache
def shell_reader():
    # Normal import initializes premap (confinement, snapshot, every model).
    # Load this one trusted, AST-only reader from Daodan's own installation.
    path = Path(_treesitter.__file__).parents[1] / "premap" / "shell.py"
    spec = spec_from_file_location("_daodan_start_discovery_shell", path)
    if spec is None or spec.loader is None:
        raise SyntaxUnavailable("Daodan's Bash reader is unavailable")
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    return reader


_DYNAMIC = frozenset({"expansion", "simple_expansion", "command_substitution", "process_substitution",
                      "arithmetic_expansion", "brace_expression", "ansi_c_string", "translated_string"})


def word(node: Node | None, source: bytes) -> str | None:
    if node is None or any(child.type in _DYNAMIC for child in _treesitter.descendants(node, named=True)):
        return None
    # The existing reader decodes shell words from nodes without evaluating them.
    return shell_reader()._word(node, source)


@dataclass(frozen=True)
class Call:
    cwd: str
    words: tuple[str | None, ...]
    env: tuple[tuple[str, str], ...]
    line: int


def shell_calls(body: str, cwd: str) -> tuple[list[Call], list[int]]:
    root = parse("bash", body)
    calls, unresolved = [], []
    # Descend into ordinary command sequences only. Function, substitution,
    # conditional and subshell bodies do not share an unconditional cwd.
    source = body.encode()
    scopes = {"program", "list", "redirected_statement"}
    shallow = {"if_statement", "case_statement", "subshell", "for_statement", "while_statement", "pipeline"}
    def visit(node: Node) -> bool:
        return node.type in scopes and not (node.type == "list" and any(n.type == "||" for n in node.children))

    for node in _treesitter.descendants(root, named=True, descend=visit):
        if node.type != "command":
            if node.type in shallow or (node.type == "list" and not visit(node)):
                unresolved.append(line(node))
            continue
        name_node = node.child_by_field_name("name")
        if name_node is None:
            continue
        name = word(name_node, source)
        argv = tuple(word(arg, source) for arg in node.children_by_field_name("argument"))
        if name == "cd":
            cwd = relative(cwd, argv[0]) if cwd is not None and len(argv) == 1 and argv[0] else None
        elif cwd is not None and name:
            assignments = []
            for child in node.named_children:
                if child.type == "variable_assignment":
                    raw_value = child.child_by_field_name("value")
                    value = "" if raw_value is None else word(raw_value, source)
                    if value is not None:
                        assignments.append((text(child.child_by_field_name("name")), value))
            calls.append(Call(cwd, (name, *argv), tuple(assignments), line(node)))
            continue
        if cwd is None or name is None:
            unresolved.append(line(node))
    return calls, unresolved


def shell_executable(body: str) -> tuple[str, ...] | None:
    root = parse("bash", body)
    first = root.named_children[0] if root.named_children else None
    if first is None or first.type != "comment" or first.start_byte != 0:
        return None
    comment = text(first)
    if not comment.startswith("#!"):
        return None
    calls, unresolved = shell_calls(comment[2:], ".")
    if len(calls) != 1 or unresolved or None in calls[0].words:
        return None
    executable, *args = calls[0].words
    if executable.rsplit("/", 1)[-1] == "env":
        return (executable, *args) if len(args) == 1 and args[0] in {"sh", "bash"} else None
    return (executable, *args) if executable.rsplit("/", 1)[-1] in {"sh", "bash"} else None
