"""The simple commands of a shell text, read from its syntax tree (tree-sitter bash), never run.

One reader for every shell text the pre-map reads: the scripts of a `package.json`, a GitHub step's `run`, a GitLab
job's lines, a Makefile's recipe, the shell scripts they run and the command line of a systemd service, whose quotes
are a shell's. No official tool gives a shell text's commands without running it, and `shlex` splits words, not
commands: it knows no `if`, `$(...)`, comment or redirection.

`commands(script)` gives each simple command, in the order it is written, as `(assigned, words)`: the variables it
sets for its program (`NAME=value` before it) and its words from the program on, each as the shell gives it once its
quotes are removed; an expansion (`$X`, `${X}`, `$(...)`, `` `...` ``) stays as written, never evaluated. A command
inside a substitution is a command too. `written(script)` gives the same with the line each command is written on
and whether the grammar read it whole (no open quote, no missing word). Both are None where the bash grammar is not
available. `run_lines(script)` gives the lines of a shell script file: each line a command starts on outside a
function's body, which runs only where the script calls it.
"""
from __future__ import annotations

import functools
import posixpath
import re

from daodan.core.languages import _treesitter

# GitHub replaces `${{ … }}` in a step's text before a shell reads it, so no shell grammar has it. A `}}` inside one of
# its strings ('…') does not close it. Evaluated: `@actions/expressions` (`workflow_linux.mjs`), which parses what the
# braces hold and not where they stand in a text, and runs in Node. Outside a string it holds no other `${{`, so a
# text full of open ones is read in one pass.
EXPRESSION = re.compile(r"\$\{\{(?:[^'$}]|\$(?!\{\{)|'[^']*'|\}(?!\}))*\}\}")
# Debconf's own variable: how it asks, never what a command installs.
ASKS = b"DEBIAN_FRONTEND"
QUOTED = '$`"\\\n'  # what a backslash escapes in double quotes; in a bare word, any character


def _unescape(text: str, only: str | None = None) -> str:
    out, i = [], 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text) and (only is None or text[i + 1] in only):
            out.append("" if text[i + 1] == "\n" else text[i + 1])
            i += 2
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def _word(node, source: bytes) -> str:
    """A word as the shell gives it to the program: its quotes removed, its expansions as written."""
    text = _treesitter.node_text(node, source)
    if node.type == "word":
        return _unescape(text)
    if node.type == "raw_string":
        return text[1:-1] if len(text) >= 2 and text[0] == text[-1] else text.removeprefix("'")
    if node.type == "string":
        body = text[1:-1] if len(text) >= 2 and text[0] == text[-1] else text.removeprefix('"')
        return _unescape(body, QUOTED)
    if node.type in ("concatenation", "command_name"):
        return "".join(_word(child, source) for child in node.children)
    return text  # an expansion, a substitution, a number, an ANSI-C string


def _words(node, source: bytes) -> list[str]:
    return [_word(node.child_by_field_name("name"), source),
            *(_word(argument, source) for argument in node.children_by_field_name("argument"))]


def written(script: str, *, strict: bool = False, single: bool = False) -> list[tuple[dict, list[str], str, bool]] | None:
    """Each simple command of `script` as `(assigned, words, line, whole)`: `line` the lines it is written on, its
    continuations joined (a `\\` and a newline are a space), as a gap names it; `whole` false where the tree has an
    error or a missing node in it. A single argument vector must occupy the entire input."""
    sites = command_sites(script, strict=strict, single=single)
    return None if sites is None else [(dict(assigned), list(words), line, whole)
                                        for _node, (assigned, words, line, whole) in sites]


@functools.lru_cache(maxsize=512)
def _command_sites_cached(script: str, strict: bool, single: bool, _parser_id: int) -> tuple:
    loaded = _treesitter.get_parser("bash")
    source = script.encode("utf-8")
    root = loaded[0].parse(source).root_node
    if strict and (error := _treesitter.check_syntax_errors(root)):
        raise ValueError(error)
    rows = script.split("\n")
    found = []
    for node in _treesitter.nodes_of_types("bash", root, ("command",)):
        if single and (node.start_byte != 0 or node.end_byte != len(source)):
            raise ValueError("Expected a single command without shell operators or nested commands.")
        name = node.child_by_field_name("name")
        if name is None:
            continue
        assigned = {}
        for child in node.children:
            if child.type == "variable_assignment":
                value = child.child_by_field_name("value")
                assigned[_treesitter.node_text(child.child_by_field_name("name"), source)] = (
                    "" if value is None else _word(value, source))
        words = _words(node, source)
        line = "\n".join(rows[node.start_point[0]:node.end_point[0] + 1]).replace("\\\n", " ").strip()
        found.append((node, (assigned, words, line, not node.has_error)))
    return tuple(found)


def command_sites(script: str, *, strict: bool = False, single: bool = False):
    """The same command vectors, retaining their AST nodes for statement scope and source locations."""
    loaded = _treesitter.get_parser("bash")
    if loaded is None:
        return None
    return _command_sites_cached(script, strict, single, id(loaded[0]))


def run_lines(script: str) -> list[tuple[int, str]] | None:
    """The lines of `script` that run when it starts, as `(number, text)`: each line a command starts on, once, with
    the lines the command is written on joined as `written` joins them. A command of a function's body is left out
    (it runs only where the script calls the function), and so is one inside another's substitution, whose line the
    outer command already gives. None where the bash grammar is not available."""
    loaded = _treesitter.get_parser("bash")
    if loaded is None:
        return None
    rows, found = script.split("\n"), {}
    # depth-first, pre-order walk (`_treesitter.descendants`), pruned at a function and at a command
    for node in _treesitter.descendants(loaded[0].parse(script.encode("utf-8")).root_node,
                                        descend=lambda node: node.type not in ("function_definition", "command")):
        if node.type == "command" and node.child_by_field_name("name") is not None:
            first, last = node.start_point[0], node.end_point[0]
            found.setdefault(first + 1, "\n".join(rows[first:last + 1]).replace("\\\n", " ").strip())
    return sorted(found.items())


def commands(script: str, *, strict: bool = False) -> list[tuple[dict, list[str]]] | None:
    """Each simple command of `script` as `(assigned, words)` (the module's docstring)."""
    said = written(script, strict=strict)
    return None if said is None else [(assigned, words) for assigned, words, _, _ in said]


def argv(text: str) -> list[str]:
    """Decode a single command's argument vector, preserving quoted arguments."""
    parsed = written(text.strip(), strict=True, single=True)
    if parsed is None:
        raise ValueError("The Bash grammar is unavailable.")
    if len(parsed) != 1 or parsed[0][0]:
        raise ValueError("Expected one program and its arguments.")
    return parsed[0][1]


def package_script(text: str, path: str, gaps: list[dict]) -> list[tuple[dict, list[str]]] | None:
    """Only whole scripts identify a runner. A recovered prefix may omit a command or its options."""
    try:
        parsed = commands(text, strict=True)
    except ValueError as error:
        gaps.append({"kind": "manifest_unreadable", "path": path,
                     "detail": f"Bash {error} in the package script. Check its quoting and shell syntax."})
        return None
    if parsed is None:
        gaps.append({"kind": "shell_grammar_unavailable", "path": path,
                     "detail": "Cannot read the package script. Restore the bundled Bash grammar and scan again."})
    return parsed


def masked(script: str) -> str:
    """`script` with each GitHub expression as one plain word of the same length in bytes, so every offset stands."""
    return EXPRESSION.sub(lambda found: "_" * len(found[0].encode("utf-8")), script)


def exports(script: str, stop=None) -> list[tuple[str, str | None, bool]]:
    """What the `export` and `unset` statements of `script` change for what runs after them in its shell, in order, as
    `(name, value, certain)`: `value` as written, None where the variable goes (`unset NAME`, `export -n NAME`);
    `certain` false where the shell decides the value (an expansion, a `+=`, an array, a `~` that starts it or follows
    a `:`) or whether the statement runs (it neither is a statement of the script nor begins a list of commands). With
    `stop`, those before the first command whose words it accepts. A word that names no variable until it runs (`export $(cat .env)`) is its own
    name, never certain.
    shortcut: `NAME=value` and a later `export NAME` are not joined; read them when a case has them."""
    loaded = _treesitter.get_parser("bash")
    if loaded is None:
        return []
    source, found = script.encode("utf-8"), []
    for node in _treesitter.nodes_of_types("bash", loaded[0].parse(source).root_node,
                                           ("declaration_command", "unset_command", *(("command",) if stop else ()))):
        if node.type == "command":
            if node.child_by_field_name("name") is not None and stop(_words(node, source)):
                break
            continue
        if node.children[0].type not in ("export", "unset"):
            continue
        parent = node.parent
        while parent.type == "list" and parent.start_byte == node.start_byte:
            parent = parent.parent
        runs = parent.type == "program"
        options, option_bytes = [], set()
        for part in node.named_children:
            if part.type == "comment":
                continue
            if part.type == "word":
                word = _word(part, source)
                if word == "--":
                    option_bytes.add(part.start_byte)
                    break
                if word.startswith("-"):
                    options.append(word[1:])
                    option_bytes.add(part.start_byte)
                    continue
            break
        flags = "".join(options)
        if "f" in flags:  # a function's name, no variable's
            continue
        for part in node.named_children:
            if part.type == "comment" or part.start_byte in option_bytes:
                continue
            written = part.child_by_field_name("value") if part.type == "variable_assignment" else None
            word = _word(part, source)
            target, given, text = word.partition("=")
            name = target.removesuffix("+")
            if not (name.isascii() and name.isidentifier()):
                found.append((word, word, False))
            elif node.children[0].type == "unset" or "n" in flags:
                found.append((name, None, runs))
            elif given:
                text = text if part.type != "variable_assignment" else "" if written is None else _word(written, source)
                raw = "" if written is None else _treesitter.node_text(written, source)
                # in quotes the shell leaves a `~` as it is, and there no operator or array is written
                shaped = written is not None and (written.type == "array" or (
                    written.type not in ("string", "raw_string") and (raw.startswith("~") or ":~" in raw)))
                found.append((name, text, runs and name == target and not shaped and "$" not in text and "`" not in text))
    return found


@functools.lru_cache(maxsize=512)
def _direct_commands_cached(script: str, prefix: bool, _parser_id: int) -> tuple:
    loaded = _treesitter.get_parser("bash")
    source = masked(script).encode("utf-8")
    root = loaded[0].parse(source).root_node
    if root.has_error:
        return ()
    expression = EXPRESSION.search(script)
    certain = len(script[:expression.start()].encode("utf-8")) if expression else len(source)
    groups = []
    for node in root.named_children:
        if node.end_byte > certain:
            return tuple(groups)
        if node.type == "comment":
            continue
        if node.type not in ("command", "list") or (node.next_sibling and node.next_sibling.type == "&"):
            if prefix:
                return tuple(groups)
            continue
        group = []
        for part in _treesitter.descendants(node, descend=lambda n: n.type == "list"):
            if part.type in ("list", "&&"):
                continue
            if (part.type != "command"
                    or part.child_by_field_name("name") is None
                    or any(c.type == "variable_assignment" and c.child_by_field_name("name").text != ASKS
                           for c in part.named_children)):
                if prefix:
                    return tuple(groups)
                break
            group.append((part, _words(part, source)))
        else:
            if group:
                groups.append(tuple(group))
    return tuple(groups)


def direct_commands(script: str, *, prefix: bool = False) -> tuple:
    """Top-level commands grouped by &&. A prefix stops at the first unsupported statement. Both stop at one that holds
    a GitHub expression, whose text can change how the shell reads what follows."""
    loaded = _treesitter.get_parser("bash")
    if loaded is None:
        return ()
    return _direct_commands_cached(script, prefix, id(loaded[0]))


def without(script: str, drop) -> str:
    """`script` with `:` in the place of each simple command whose words `drop` accepts. The rest stays as written, what
    follows a `&&` or stands in the same condition too."""
    source, end, parts = script.encode("utf-8"), 0, []
    for node, (_, words, _, _) in command_sites(masked(script)) or ():  # in the order written: one inside another follows
        if node.start_byte >= end and drop(words):
            parts += [source[end:node.start_byte], b":"]
            end = node.end_byte
    return b"".join([*parts, source[end:]]).decode("utf-8")


def nothing(script: str) -> bool:
    """Whether each statement of `script` is `:` alone, which does nothing."""
    groups = direct_commands(script)
    if not groups or any(words != [":"] for group in groups for _, words in group):
        return False
    root = _treesitter.get_parser("bash")[0].parse(script.encode("utf-8")).root_node
    return len(groups) == sum(node.type != "comment" for node in root.named_children)  # none it leaves out


def before_expression(script: str) -> str:
    """The statements of `script` before the one that holds its first GitHub expression, whose text can change how the
    shell reads what follows (`direct_commands`): all of them where it holds none, none where the shell cannot read them
    whole."""
    at = script.find("${{")
    if at < 0:
        return script
    loaded = _treesitter.get_parser("bash")
    root = loaded and loaded[0].parse(masked(script).encode("utf-8")).root_node
    if not root or root.has_error:
        return ""
    certain, end = len(script[:at].encode("utf-8")), 0
    for node in root.named_children:
        if node.end_byte > certain:
            break
        end = node.end_byte
    return script.encode("utf-8")[:end].decode("utf-8")


def chdir(words, cwd):
    if (cwd is None or len(words) != 2 or words[1].startswith(("/", "~", "-"))
            or any(c in words[1] for c in "$`*?[")):
        return None
    target = posixpath.normpath(posixpath.join(cwd, words[1]))
    return None if target == ".." or target.startswith("../") else target


SAFE_LEADING = frozenset({"set", "true", ":"})
FOLDER_CHANGERS = frozenset({"cd", "pushd", "popd"})
OWN_SHELLS = frozenset({"subshell", "command_substitution", "process_substitution", "function_definition"})
SKIPPED_LEADING = frozenset({"comment", "declaration_command", "unset_command", "variable_assignment"})


def _has_chdir(node, source: bytes) -> bool:
    for cmd in _treesitter.descendants(node, descend=lambda n: n.type != "function_definition"):
        if cmd.type == "command" and (name := cmd.child_by_field_name("name")) is not None:
            if _word(name, source) in FOLDER_CHANGERS:
                return True
    return False


def _and_commands(node) -> list | None:
    """Plain commands (and leading env declarations) chained only by `&&`; None on other operators or compounds."""
    chain = []
    for part in _treesitter.descendants(node, descend=lambda n: n.type == "list"):
        if part.type in ("list", "&&") or part.type in SKIPPED_LEADING:
            continue
        if part.type != "command" or part.child_by_field_name("name") is None:
            return None
        chain.append(part)
    return chain


def place(node, source: bytes, cwd: str | None) -> tuple[str | None, str]:
    """Where `node`, a command of `source` started in `cwd`, runs, and how it is left in the background. The folder
    follows each literal `cd` before it in its own shell, and is None where one is computed or conditional. The
    second is "top" for a statement of the script itself followed by `&`, "inner" for one of a group or a subshell,
    and empty where a later `wait` of the same shell keeps it."""
    def named(one) -> str:
        name = one.child_by_field_name("name") if one.type == "command" else None
        return _word(name, source) if name is not None else ""

    def behind(one) -> bool:
        return one.next_sibling is not None and one.next_sibling.type == "&"

    left, above, top = "", [], node
    while top.parent is not None:
        if not left and behind(top) and not any(
                named(one) == "wait" for one in top.parent.children if one.start_byte > top.start_byte):
            left = "top" if top.parent.type == "program" else "inner"
        top = top.parent
        above.append(top)
    for command in _treesitter.nodes_of_types("bash", top, ("command",)):
        if command.start_byte >= node.start_byte or named(command) not in FOLDER_CHANGERS:
            continue
        around, scope = [], command.parent
        while scope not in above:
            around.append(scope)
            scope = scope.parent
        if any(part.type in OWN_SHELLS for part in around) or any(behind(part) for part in (command, *around)):
            continue  # `cd web && npm ci &` runs in a shell of its own too
        plain = all(part.type == "list" for part in around) and not any(
            child.type == "||" for part in (*around, scope) for child in part.children)
        words = _words(command, source)
        cwd = chdir(words, cwd) if plain and words[0] == "cd" else None
    return cwd, left


def folder(script, cwd):
    """The leading literal directory changes in this shell. A computed target or syntax error cannot bind a suite."""
    if cwd is None:
        return None
    loaded = _treesitter.get_parser("bash")
    if loaded is None:
        return None
    source = masked(script).encode("utf-8")
    root = loaded[0].parse(source).root_node
    if root.has_error:
        return None
    expression = EXPRESSION.search(script)
    certain = len(script[:expression.start()].encode("utf-8")) if expression else len(source)
    children = root.named_children
    for index, node in enumerate(children):
        if node.end_byte > certain:
            return None if any(_has_chdir(later, source) for later in children[index:]) else cwd
        if node.type in SKIPPED_LEADING:
            continue
        if node.type in ("command", "list") and not (node.next_sibling and node.next_sibling.type == "&"):
            chain = _and_commands(node)
            if chain is not None:
                for cmd in chain:
                    words = _words(cmd, source)
                    if words[0] == "cd":
                        if any(c.type == "variable_assignment" for c in cmd.named_children):
                            return None
                        cwd = chdir(words, cwd)
                        if cwd is None:
                            return None
                    elif words[0] in ("pushd", "popd"):
                        return None
                    elif words[0] in SAFE_LEADING:
                        continue
                    else:
                        return cwd
                continue
        if _has_chdir(node, source):
            return None
        return cwd
    return cwd
