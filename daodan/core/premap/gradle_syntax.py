"""Literal dependencies and catalog uses in Gradle's Groovy and Kotlin DSLs.

The Kotlin grammar has calls and infix expressions. The Groovy grammar groups a command's units and
its optional argument blocks, and gives a word of control flow as the unit before them. A configuration can also be named
explicitly by `add`. Project paths and build membership belong to Gradle.
"""
from __future__ import annotations

from daodan.core.languages._treesitter import descendants
from daodan.core.manifest_syntax import tree

WRAPPERS = {"platform", "enforcedPlatform", "testFixtures", "variantOf"}
# Any other call by a bare name in a `dependencies` or `constraints` block names a configuration, which plugins and
# builds define (a custom one can also be named by add(name, value)), except DependencyHandler's own methods
# (Gradle's DependencyHandler API) and the script's print.
NO_CONFIGURATION = {"create", "module", "components", "modules", "constraints", "attributesSchema", "artifactTypes",
                    "registerTransform", "getExtensions", "println", "print"}
# DependencyHandler's dependencies that are no package (Gradle's DependencyHandler and Project API), and the root
# of the type-safe project accessors: Gradle's own build membership.
LOCAL = {"project", "files", "fileTree", "gradleApi", "gradleTestKit", "localGroovy"}
PROJECTS = "projects"
# What a script leaves to Gradle: the value of a dependency, whether one that it writes applies, and another script.
UNREAD, CONDITIONAL, APPLIED = "dependency form not read", "conditional dependency", "applied script not read"
# Kotlin: the nodes that hold statements, and the ones that ask, where a coordinate is no dependency.
BODIES = ("statements", "control_structure_body")
QUESTIONS = ("if_expression", "while_statement", "do_while_statement", "when_subject", "when_condition")
# Groovy: the nodes that are statements, and the words that stand before one.
COMMANDS = ("command", "end_command")
CONTROL = {"if", "else", "for", "while", "switch", "try", "catch", "finally", "def", "return"}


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


def _arguments(node):
    """The arguments of a value that is a call, on something too."""
    args = _child(_child(node, "call_suffix"), "value_arguments") or _child(_child(node, "func"), "arg_block")
    return [part.named_children[-1] if part.type == "value_argument" else part for part in _children(args)] if args else []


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


def _is(node, text, said):
    """Whether a node is this word or sign, by its length first: another one can hold the rest of the file."""
    return node.end_byte - node.start_byte == len(text) and said(node) == text


def _name(node, said):
    """The name of what is called, the last one of `commonMain.dependencies`."""
    while node.type in ("unit", "navigation_expression", "navigation_suffix") and (parts := _children(node)):
        node = parts[-1]
    return said(node) if node.type in ("simple_identifier", "identifier") else ""


def _kotlin_call(node, said):
    if node is None or node.type != "call_expression":
        return "", []
    parts = _children(node)
    if len(parts) != 2:
        return "", []
    args = _child(parts[1], "value_arguments")
    # a configuration with no generated accessor is called by its quoted name: `"paidImplementation"("…")`
    name = (_literal(parts[0], said) or "") if parts[0].type == "string_literal" else said(parts[0])
    # a named argument (`group = "…"`) stays whole: no literal or accessor reads it
    return name, [value[0] if len(value) == 1 else arg
                            for arg in (_children(args) if args else []) for value in [_children(arg)]]


def _annotated(node):
    return node.type == "prefix_expression" and node.named_children[0].type == "annotation"


def _kotlin_held(stmt, said):
    own, asked = {stmt.id}, set()

    def found(node):
        if node.id in asked:
            return None
        if node.type in BODIES or _annotated(node):
            own.update(child.id for child in node.named_children)
        if node.type in QUESTIONS:
            asked.update(child.id for child in node.named_children if child.type not in BODIES)
        parts, statement = _children(node), node.id in own
        if node.type == "callable_reference" and [part.type for part in parts] == ["simple_identifier"]:
            return said(parts[0]), [node], True  # `names.forEach(::api)`
        if node.type != "call_expression" or not statement and parts[0].type not in ("simple_identifier", "string_literal"):
            return "", [], False  # also a link of a chain, whose name is the whole chain's
        method, values = _kotlin_call(node, said)
        if method and not values and not _child(parts[1], "annotated_lambda"):
            values = [node]  # `shared()`, a function of the build, can declare anything
        return method, values, statement
    return found


def _kotlin(block, said):
    suffix = _child(block, "call_suffix")
    body = _child(_child(_child(suffix, "annotated_lambda"), "lambda_literal"), "statements")
    for stmt in _children(body) if body else ():
        if _annotated(stmt):
            stmt = stmt.named_children[-1]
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
    if node.type != "unit" or len(parts) != 1:  # a call on something (`components.all`) keeps the first name
        return f"{said(parts[0])}." if node.type == "unit" and parts and parts[0].type == "identifier" else "", []
    head = parts[0]
    if head.type == "func":
        call = _children(head)
        if len(call) == 2:  # the commas and colons between arguments are nodes of their own
            return said(call[0]), [arg for arg in _children(call[1]) if arg.type != "arg_spliter"]
    return said(head), []


def _beside(node, side):
    """The next sibling of a node, or the one before (`prev`)."""
    while (node := getattr(node, f"{side}_named_sibling")) and node.is_extra:
        pass
    return node


def _groovy_parts(command, said):
    """The parts of a command. The grammar ends one at its line, after a comma too: the next has the rest of its arguments."""
    def goes_on(node):
        parts = _children(node) if node and node.type in COMMANDS else ()
        return bool(parts) and _is(parts[-1], ",", said)

    if goes_on(_beside(command, "prev")):
        return []
    parts = _children(command)
    while goes_on(command) and (command := _beside(command, "next")):
        parts += _children(command)
    return parts


def _groovy_statement(parts, said):
    """The method and the values of a command from its parts: what follows a closure's parameters or a `case`."""
    starts = [at for at, part in enumerate(parts, 1) if _is(part, "->", said)
              or _is(part, ":", said) and _name(parts[0], said) in ("case", "default")]
    parts = parts[max(starts, default=0):]
    closure = parts and parts[0].type == "block"
    head = next(iter(_children(parts[0])), None) if closure else next(iter(parts), None)
    method, values = _groovy_call(head, said) if head else ("", [])
    if method in CONTROL or any(_is(part, "=", said) for part in parts):  # a word before a statement, or a value
        return "", [], True
    # the first node of each argument: `'g:a:' + version` starts with its coordinate
    values = values or [part for before, part in zip(parts, parts[1:]) if part.type != "arg_spliter"
                        and (before is parts[0] or _is(before, ",", said))]
    if not values and method.isidentifier() and not closure and _children(head)[0].type == "func":
        values = [head]  # `shared()`, a function of the build, can declare anything
    return method, values, True


def _groovy_held(stmt, said):
    after = {}  # a word before a statement -> the rest of its command

    def found(node):
        if node.type in COMMANDS:
            parts = _groovy_parts(node, said)
            after.update((part.id, parts[at:]) for at, part in enumerate(parts, 1) if _groovy_call(part, said)[0] in CONTROL)
            return _groovy_statement(parts, said)
        if node.type == "list":
            return "list", [part for part in _children(node) if part.type != "arg_spliter"], False
        method, values = _groovy_call(node, said)
        if method not in CONTROL:
            return method, values, False
        if after.get(node.id) == []:
            return method, [node], True  # its statement is on the next line
        # `if (old) api 'g:a:v'`; the head of a block only asks
        call = _groovy_statement(after.get(node.id, []), said)
        return call if call[1] else None
    return found


def _groovy(block, said):
    for statement in _children(block):
        if statement.type not in COMMANDS:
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


def _held(stmt, found):
    """The calls by a bare name of a statement in a `dependencies` block: itself, or those in the body of a condition, a
    loop or a function and in a value (`listOf("g:a:v")`). Each has its method, its values and whether it is a statement,
    as `found` gives them for a node, or None for one that holds none. A name that takes only a closure gives it an object
    of its own, as a plugin's extension does (`intellijPlatform { plugin("id:version") }`): a call there is a method of that
    object and names no configuration, so it has none."""
    calls, end = [], 0  # where the last of those closures ends: the nodes come in document order

    def look_inside(node):
        nonlocal end
        call = found(node)
        if call is None or call[0].partition(".")[0] in NO_CONFIGURATION:
            return False
        method, values, statement = call
        if not method.isidentifier():
            return True
        if values:  # the closure of a dependency (`exclude`, `because`) declares none
            calls.append((node, method if node.start_byte >= end else "", values, statement))
            return False
        end = max(end, node.end_byte)
        return True

    for _ in descendants(stmt, named=True, descend=look_inside):
        pass
    return calls


def packages(rel, text, accessors, left):
    """Literal packages and the longest catalog aliases used in either DSL, with the line of use. `left` takes the lines of a
    dependency declared in another form (a map, a group or name interpolated, another catalog, a helper such as
    `kotlin("test")`, a method of a plugin) as `UNREAD`, and of one inside another statement as `CONDITIONAL`; an
    interpolated version is read as no version."""
    kotlin = rel.endswith(".kts")
    root, said, picked = tree("kotlin" if kotlin else "groovy", text + "\n")
    read, call, held = (_kotlin, _kotlin_call, _kotlin_held) if kotlin else (_groovy, _groovy_call, _groovy_held)

    def names(value):
        return [said(part) for part in picked(value, ("simple_identifier" if kotlin else "identifier",))]

    for block in picked(root, ("call_expression" if kotlin else "block",)):
        parts = _children(block)
        scope = _name(parts[0], said) if parts else ""
        # `commonMain.dependencies` is a Kotlin source set's
        if scope != "dependencies" and (scope not in ("plugins", "constraints") or not _is(parts[0], scope, said)):
            continue
        for stmt, method, values, version in read(block, said):
            if scope != "plugins":
                calls = _held(stmt, held(stmt, said))
            else:
                calls = [(stmt, method, values, False)] if method == "alias" else []
                if values and (plugin := _plugin(method, _literal(values[0], said), version)):
                    yield *plugin, stmt.start_point[0] + 1, None
            for node, method, values, own in calls:
                for value in values[1:] if method == "add" else values:
                    wrapper, wrapped = call(value, said)
                    if wrapper in WRAPPERS and wrapped:
                        value = wrapped[0]
                        wrapper, wrapped = call(value, said)
                    line = value.start_point[0] + 1
                    found = []
                    if method and scope != "plugins" and (coord := _coordinate(_literal(value, said))):
                        found = [(*coord, line, None)]
                    path, inner = names(value), value
                    while wrapper not in LOCAL and len(wrapped) == 1:  # `pluginModule(implementation(project(":x")))`
                        inner = wrapped[0]
                        wrapper, wrapped = call(inner, said)
                    if not found and (wrapper in LOCAL or names(inner)[:1] == [PROJECTS]):
                        continue
                    while not found and accessors and path[:1] == ["libs"] and len(path) > 1:
                        key = ".".join(path[1:])
                        found = [(name, pinned, line, key) for name, pinned in accessors.get(key, ())]
                        path.pop()
                    yield from found
                    if own and not (found and node == stmt):
                        left[CONDITIONAL if found or method in CONTROL else UNREAD].add(line)


def can_declare(rel, text):
    """Whether a script with an error of syntax can hold a dependency or a plugin, or apply another script: whether it
    names what declares one, out of its comments. The error can leave a text open up to a later quote: a name there counts."""
    kotlin = rel.endswith(".kts")
    try:
        root, said, picked = tree("kotlin" if kotlin else "groovy", text + "\n", strict=False)
    except (ValueError, LookupError):  # no grammar
        return True
    named = [(said(node), node.prev_sibling) for node in picked(
        root, ("simple_identifier", "string_literal") if kotlin else ("identifier", "string"))]
    words = "\n".join(name for name, _ in named)
    return "dependencies" in words or "apply" in words and "from" in words or any(
        "plugins" in name and not (before and before.type == ".") for name, before in named)  # not `project.plugins`


def applied(rel, text):
    """The scripts that one applies (`apply from: 'x.gradle'`, `apply(from = "x.gradle.kts")`): the line of each and its path,
    which is the one text of the value after the folder that an expression gives (`"$rootDir/x.gradle"`,
    `rootProject.file('x.gradle')`), or None."""
    kotlin = rel.endswith(".kts")
    root, said, picked = tree("kotlin" if kotlin else "groovy", text + "\n")
    found = []
    for call in picked(root, ("call_expression",) if kotlin else (*COMMANDS, "func")):
        parts = _children(call)
        if kotlin:
            args = _child(_child(call, "call_suffix"), "value_arguments")
            found += [named for arg in (_children(args) if args else ()) if len(named := _children(arg)) == 2
                      and _is(named[0], "from", said) and _name(parts[0], said) == "apply"]
            continue
        if call.type == "func" and len(parts) == 2:
            parts = [parts[0], *_children(parts[1])]
        for at, (caller, word, sign) in enumerate(zip(parts, parts[1:], parts[2:])):
            if _is(word, "from", said) and _is(sign, ":", said) and _name(caller, said) == "apply":
                end = next((end for end, part in enumerate(parts[at + 3:], at + 3) if _is(part, ",", said)), None)
                found.append([word, *parts[at + 3:end]])
    for word, *value in found:
        texts = [path for node in value for part in (node, *_arguments(node)) if (path := _literal(part, said))]
        path = texts[0] if len(texts) == 1 else ""
        yield word.start_point[0] + 1, (path.rpartition("$")[2].partition("/")[2] if "$" in path else path) or None
