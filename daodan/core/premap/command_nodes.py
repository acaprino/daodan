"""Command nodes: what a project's command files let one run.

`read(rel, text)` gives `(nodes, variables, gaps)` for a file `READERS` knows, by its name. A node is
`{id, by, file, line, name, params, root, call, runs, needs, open}`, plus `dir` where mise or Taskfile sets one:
`id` `<file>:<name>`; `by` `static` (a tool's node, `tool`, replaces the one with its id); `root` the file's folder
and `call` the argv that runs the node there; `runs` its lines `[line, text]` as written (for Compose, `key: value`);
`owner_file` is the resolved Dockerfile of a Compose service where it identifies the owning module;
`build_site` on a native Compose service lists the file and line of its `build` key across the selected files;
`needs` the format's own dependencies; `open` what the text leaves unresolved (make's variable names, just's
interpolated identifiers, a `${…}`, `{…}` or `{{…}}` marker elsewhere). `variables` is
`{name: [(line, text as written, names it refers to)]}` for make and just. `gaps` says what was not read: the line
of a grammar error, each file the file includes (its nodes are not read), a file that does not parse (a YAML value
an alias repeats a list or a mapping in is one), a node whose line no parser gave.

These readers are the static fallback and supply source lines the native listings omit. A reader here resolves nothing.

- make: `make -pn` (`premap/make.py` runs it in the container). It evaluates `$(shell …)`, `!=` and the included
  files. Here: grammar `make`.
- just: `just --dump --dump-format json`, just's own parse; just is no tool of the host. Here: grammar `just`.
- npm: `npm query ":root, .workspace"` gives the scripts of each local package, without lines. Here: grammar `json`.
- pyproject: `[project.scripts]` is declared data (the packaging specification); `tomllib` is its reader, the `toml`
  grammar gives the lines `tomllib` does not keep.
- mise: `mise tasks ls --json`, to try in the container first; it loads the configuration's plugins, templates and
  file tasks. Here: `tomllib` and the `toml` grammar, the tasks of the file alone.
- Taskfile: `task --list-all --json`, to try in the container first; it resolves `includes` and dynamic variables
  (`sh:`). Here: PyYAML nodes.
- tox: `tox list` and `tox config`, to try in the container first; they load the project's plugins (`toxfile.py`).
  Here: `configparser`, as `premap/python_tests.py`; the `ini` grammar errs inside a multi-line value, so it gives the
  section's line only.
- Compose: `docker compose config` (`premap/compose.py` runs it in the container). It merges files, profiles and
  `.env`. Here: PyYAML nodes (`compose.mapping`), each file alone.
- Ant: Ant's own `ProjectHelper` (`premap/ant.py` runs it in the container). It runs the top-level tasks and resolves
  `<import>` and `<include>`. Here: grammar `xml`, the `<target>` and `<extension-point>` elements of the file alone,
  each task of a target a line of its body.
- Turborepo: `turbo run <tasks> --dry=json` (`premap/turbo.py` runs it in the container). It resolves task graphs,
  workspace filters and `extends`. Here: grammar `json`, the `tasks` (v2) or `pipeline` (v1) keys of the file alone.
"""
from __future__ import annotations

import configparser
from functools import partial
import html
import json
import posixpath
import tomllib

from daodan.core.languages import _treesitter
from daodan.core.manifest_syntax import tree
from daodan.core.premap import compose, make

COMPOSE_KEYS = ("build", "command", "entrypoint", "image", "ports", "environment", "env_file",
                "profiles")  # a service's `runs`
JUSTFILES = ("justfile", "Justfile", ".justfile")
# The shared project configurations mise reads in a folder (mise.jdx.dev/configuration.html, "Config file
# locations"): a path from the folder, whose tasks run in that folder (`folder`). `mise config ls` was evaluated: it
# lists the files in use for its working folder and the folders above, never a project's subfolders, so it cannot
# find them. Left out: the personal `*.local.toml` (kept out of version control), the `conf.d/*.toml` fragments and
# the `mise.<env>.toml` of an environment Daodan does not select. `.config` and `.mise` are folders the snapshot reads
# (`file-formats.json`).
MISEFILES = ("mise.toml", ".mise.toml", "mise/config.toml", ".mise/config.toml", ".config/mise.toml",
             ".config/mise/mise.toml", ".config/mise/config.toml")
# The files Task reads in a folder, in its order (taskfile.dev/docs/guide#supported-file-names).
TASKFILES = ("Taskfile.yml", "taskfile.yml", "Taskfile.yaml", "taskfile.yaml", "Taskfile.dist.yml", "taskfile.dist.yml",
             "Taskfile.dist.yaml", "taskfile.dist.yaml")
TURBOFILES = ("turbo.json", "turbo.jsonc")


_tree = partial(tree, strict=False)


def _line(node) -> int:
    return node.start_point[0] + 1


def _flat(text: str) -> str:
    return " ".join(text.split())


def named(names, rel: str) -> str | None:
    """The longest of `names` (each a path from its folder) that `rel` is, None for none: `svc/.config/mise.toml`
    is `.config/mise.toml` from `svc`, not `mise.toml` from `svc/.config`."""
    return max((name for name in names if rel == name or rel.endswith("/" + name)), key=len, default=None)


def folder(file: str) -> str:
    """The folder a command file's commands run in: its own, or for a configuration mise reads from a subfolder of
    it (`MISEFILES`), that folder's parent."""
    name = named(MISEFILES, file)
    return (file[:-len(name)].rstrip("/") if name else posixpath.dirname(file)) or "."


def _node(file: str, line, name: str, call: list[str], runs, *, needs=(), opens=(), params=(), **more) -> dict:
    return {"id": f"{file}:{name}", "by": "static", "file": file, "line": line, "name": name, "params": list(params),
            "root": folder(file), "call": call,
            "runs": [[at, _flat(said)] for at, said in runs if said.strip()],
            "needs": list(dict.fromkeys(needs)), "open": list(dict.fromkeys(opens)), **more}


def tool_node(entry: str, file: str, line: int | None, name: str, call: list[str], *,
              declared: dict | None = None, needs: list[str] | None = None) -> dict:
    """Keep the invocation's file and folder distinct from the source cited for an included command."""
    node = declared or _node(file, line, name, call, [])
    return {**node, "id": f"{entry}:{name}", "by": "tool", "file": file, "line": line, "name": name,
            "root": folder(entry), "call": call,
            "needs": node["needs"] if needs is None else list(dict.fromkeys(needs))}


def entry_file(node: dict) -> str:
    """The file whose tool invocation owns this node, even when it comes from an include."""
    return node["id"].removesuffix(f":{node['name']}")


def ownership_file(node: dict) -> str:
    """A Compose service belongs to the module that owns the resolved Dockerfile."""
    return node.get("owner_file") or entry_file(node)


def declaration(node: dict) -> str:
    """The source file and the line, where the reader can establish one."""
    return f"{node['file']}:{node['line']}" if node["line"] else node["file"]


def bound(record: dict, binding: tuple | None) -> dict:
    """Keep old unbound records and require a bound record to match the snapshot."""
    origin = record.get("binding")
    return record if not origin or (origin.get("inventory_digest"), origin.get("root")) == binding else {}


def listings(record: dict, text) -> dict:
    """Native listings whose invocation file and declaration are still readable in the snapshot."""
    valid = {}
    for item in record.get("command_files") or ():
        if text(item["path"]) is None:
            continue
        nodes = [node for node in item["nodes"] if text(node["file"]) is not None
                 and (not node.get("owner_file") or text(node["owner_file"]) is not None)]
        starts = {(*node["call"][:-2], "up", node["call"][-1]): node["owner_file"] for node in nodes
                  if node.get("owner_file") and node["call"][-2:-1] == ["build"]}
        nodes = [{**node, "owner_file": owner} if (owner := starts.get(tuple(node["call"]))) else node
                 for node in nodes]
        valid[item["path"]] = {**item, "nodes": nodes, "lost": len(nodes) != len(item["nodes"])}
    return valid


def _errors(root) -> list[str]:
    error = _treesitter.check_syntax_errors(root)
    return [error] if error else []


def computed_rules(text: str) -> dict[int, int]:
    """The rules of a makefile with a target whose name a variable computes (`$(STATICLIB):`), which `_make` names
    none of: the line of each one's first recipe line (where GNU Make's database places a rule) -> its target's."""
    root, _said, picked = _tree("make", text)
    found = {}
    for rule in picked(root, ["rule"]):
        targets = next((part.named_children for part in rule.named_children if part.type == "targets"), ())
        recipe = next((part for part in rule.named_children if part.type == "recipe"), None)
        lines = picked(recipe, ["recipe_line"]) if recipe is not None else []
        if lines and any(word.type != "word" for word in targets):
            found[_line(lines[0])] = _line(targets[0])
    return found


def _recipe_text(line, said, picked, literals: dict) -> str:
    """A shell fragment for CI, unittest and Make output discovery. Callers supply literal variable values
    by name or automatic variables by spelling. Mask other Make expressions before parsing with Bash."""
    data = said(line).encode()
    result, start = bytearray(), line.start_byte
    for ref in picked(line, ["variable_reference", "substitution_reference", "function_call", "shell_function",
                             "automatic_variable"]):
        if ref.start_byte < start:  # inside an expression already kept opaque
            continue
        result.extend(data[start - line.start_byte:ref.start_byte - line.start_byte])
        word = ref.named_children[0] if ref.named_child_count == 1 else None
        key = (said(word) if ref.type == "variable_reference" and word is not None and word.type == "word"
               and not said(ref).startswith("$$") else None)
        if ref.type == "automatic_variable":
            key = said(ref)
        result.extend(literals.get(key, "${MAKE_EXPRESSION}").encode())
        start = ref.end_byte
    result.extend(data[start - line.start_byte:])
    return result.decode().replace("\\\n", " ").lstrip("@-+ ")


def _make(file: str, text: str, npm: str, *, recipes: dict | None = None):
    root, said, picked = _tree("make", text)
    literals = {"MAKE": "make"}

    def names(under, said=said) -> list[str]:
        return [said(word) for one in picked(under, ["variable_reference"])
                for word in one.named_children[:1] if word.type == "word"]  # a computed name names none
    variables: dict[str, list] = {}

    def define(under, said=said, line=None) -> None:
        for one in picked(under, ["variable_assignment"]):  # anywhere, also in a conditional: every branch is read
            name, operator = one.child_by_field_name("name"), one.child_by_field_name("operator")
            if name is not None:
                # `NAME?=` and `NAME+=`: the grammar leaves the operator's first sign in the name, GNU make does not
                glued = operator is not None and operator.start_byte == name.end_byte and said(operator) == "="
                key = said(name).removesuffix("?").removesuffix("+") if glued else said(name)
                variables.setdefault(key, []).append((line or _line(one), _flat(said(one)), names(one, said)))
                if recipes is not None:
                    value = one.child_by_field_name("value")
                    literals.pop(key, None)
                    if (len(variables[key]) == 1 and one.child_by_field_name("target_or_pattern") is None
                            and value is not None and "$" not in said(value)):
                        literals[key] = said(value).replace("\\\n", " ")
    define(root)
    for one in picked(root, ["recipe_line"]):
        held = one.parent
        while held is not None and held.type != "recipe":
            held = held.parent
        if held is None:  # a tab-indented line of a conditional outside every rule: GNU make reads a makefile line
            inner, inner_said, _ = _tree("make", said(one) + "\n")
            define(inner, inner_said, _line(one))
    nodes: dict[str, dict] = {}
    for rule in picked(root, ["rule"]):
        needs = [said(word) for part in rule.named_children if part.type == "prerequisites"
                 for word in part.named_children]
        recipe = next((part for part in rule.named_children if part.type == "recipe"), None)
        lines = picked(recipe, ["recipe_line"]) if recipe is not None else []
        runs = [(_line(one), said(one).replace("\\\n", " ")) for one in lines]
        if recipes is not None:
            recipes.update({_line(one): _recipe_text(one, said, picked, literals) for one in lines})
        opens = [name for one in lines for name in names(one)]
        for word in next((part.named_children for part in rule.named_children if part.type == "targets"), ()):
            name = said(word)
            if word.type != "word" or name.startswith(".") or "%" in name:  # a special target, a pattern rule
                continue
            new = _node(file, _line(word), name, ["make", name], runs, needs=needs, opens=opens)
            held = nodes.setdefault(name, new)
            if held is not new:  # a second rule of a target adds to it, as GNU make does
                for key in ("runs", "needs", "open"):
                    held[key] += [item for item in new[key] if item not in held[key]]
    gaps = _errors(root) + [f"line {_line(one)}: `{_flat(said(one))}` is not read"
                            for one in picked(root, ["include_directive"])]
    # An empty first target still matters for a CI invocation with no goal.
    return [node for node in nodes.values() if recipes is not None or node["runs"] or node["needs"]], variables, gaps


def _just(file: str, text: str, npm: str):
    root, said, picked = _tree("just", text)
    variables: dict[str, list] = {}
    for one in picked(root, ["assignment"]):  # a backtick value stays as written
        named = [said(word) for word in picked(one, ["identifier"])]  # its name, then the names its value refers to
        if named:
            variables.setdefault(named[0], []).append((_line(one), _flat(said(one)), named[1:]))
    nodes = []
    for recipe in picked(root, ["recipe"]):
        header = next((part for part in recipe.named_children if part.type == "recipe_header"), None)
        if header is None or not header.named_children:
            continue
        name = said(header.named_children[0])
        nodes.append(_node(
            file, _line(header), name, ["just", name],
            [(_line(one), said(one)) for one in picked(recipe, ["recipe_line"])],
            params=[_flat(said(one)) for part in header.named_children if part.type == "parameters"
                    for one in part.named_children],
            needs=[said(found[0]) for one in picked(header, ["dependency"]) if (found := picked(one, ["identifier"]))],
            opens=[said(word) for one in picked(recipe, ["interpolation"]) for word in picked(one, ["identifier"])]))
    gaps = _errors(root) + [f"line {_line(one)}: `{_flat(said(one))}` is not read"
                            for one in picked(root, ["import", "module"])]
    return nodes, variables, gaps


def just_imports(file: str, text: str) -> list[str]:
    """The files a justfile's `import` statements name, from the project's root (each relative to the justfile, as
    Just resolves it; one from the home folder or an absolute path is no project file), in their order. The path is
    the import's string as tree-sitter reads it, its quotes taken off: a path holds no escape."""
    root, said, picked = _tree("just", text)
    found = []
    for one in picked(root, ["import"]):
        word = said(one.named_children[-1]).strip() if one.named_children else ""
        quote = next((mark for mark in ("'''", '"""', "'", '"') if len(word) >= 2 * len(mark)
                      and word.startswith(mark) and word.endswith(mark)), "")
        path = word[len(quote):len(word) - len(quote)] if quote else word
        if path and not path.startswith(("/", "~")):
            found.append(posixpath.normpath(posixpath.join(posixpath.dirname(file), path)))
    return found


def _pairs(held, said):
    """`(key, value node, line)` of a JSON object's pairs (the `json` grammar); a key is unquoted by `json` itself."""
    for pair in held.named_children if held is not None and held.type == "object" else ():
        key, value = pair.child_by_field_name("key"), pair.child_by_field_name("value")
        if pair.type == "pair" and key is not None and value is not None:
            yield json.loads(said(key)), value, _line(pair)


def json_strings(node, said) -> list[str]:
    """The JSON string value (or string elements of a JSON array) of a tree-sitter `json` node."""
    if node is None:
        return []
    if node.type == "string":
        return [json.loads(said(node))]
    if node.type == "array":
        return [json.loads(said(item)) for item in node.named_children if item.type == "string"]
    return []


def json_lines(text: str) -> dict[tuple, int]:
    """The line of each pair of a JSON text by its key path (the `json` grammar: `json` itself keeps no line)."""
    root, said, picked = _tree("json", text)
    lines: dict[tuple, int] = {}
    paths = {part.start_byte: () for part in root.named_children if part.type == "object"}
    for held in picked(root, ("object",)):
        if held.start_byte not in paths:
            continue
        head = paths[held.start_byte]
        for key, value, line in _pairs(held, said):
            lines[(*head, key)] = line
            if value.type == "object":
                paths[value.start_byte] = (*head, key)
    return lines


def _npm(file: str, text: str, npm: str):
    root, said, _ = _tree("json", text)
    pairs = partial(_pairs, said=said)
    top = next((part for part in root.named_children if part.type == "object"), None)
    scripts = {key: value for key, value, _ in pairs(top)}.get("scripts")
    declared = {name: (script, line) for name, script, line in pairs(scripts)}  # JSON's last value for a duplicate key
    nodes = [_node(file, line, name, [npm, "run", name], [(line, json.loads(said(script)))])
             for name, (script, line) in declared.items() if script.type == "string"]
    return nodes, {}, _errors(root)


def _turbo(file: str, text: str, npm: str):
    """Static reader for `turbo.json` / `turbo.jsonc` (v2 `tasks` or v1 `pipeline`) via tree-sitter `json`."""
    root, said, _ = _tree("json", text)
    top = next((part for part in root.named_children if part.type == "object"), None)
    fields = {key: value for key, value, _ in _pairs(top, said)}
    section = fields.get("tasks") or fields.get("pipeline")
    nodes = []
    for name, spec, line in _pairs(section, said):
        spec_fields = {key: value for key, value, _ in _pairs(spec, said)}
        needs = json_strings(spec_fields.get("dependsOn"), said)
        nodes.append(_node(file, line, name, ["npx", "--no", "turbo", "run", name], [], needs=needs))
    gaps = [] if file.endswith(".jsonc") and nodes else _errors(root)
    return nodes, {}, gaps


def _toml(text: str) -> tuple[dict, dict, list[str]]:
    """A TOML text as `tomllib` reads it, and the line of each table and pair by its key path, in a table, a dotted
    key or an inline table (the `toml` grammar: `tomllib` keeps no line). A key is unquoted by `tomllib` itself."""
    root, said, _ = _tree("toml", text)

    def path(key) -> tuple:
        held, parts = tomllib.loads(f"{said(key)} = 0"), []
        while isinstance(held, dict):
            (part, held), = held.items()
            parts.append(part)
        return tuple(parts)
    lines: dict[tuple, int] = {}

    def walk(held, head: tuple) -> None:
        for one in held.named_children:
            if one.type in ("table", "pair") and one.named_children:
                at = (head if one.type == "pair" else ()) + path(one.named_children[0])
                for cut in range(1, len(at) + 1):  # a dotted key is also the first line of each table on its way
                    lines.setdefault(at[:cut], _line(one))
                walk(one, at)
            elif one.type == "inline_table":
                walk(one, head)
    walk(root, ())
    return tomllib.loads(text), lines, _errors(root)


def _texts(value) -> list[str]:
    return [item for item in (value if isinstance(value, list) else [value]) if isinstance(item, str)]


def _table(held, *keys) -> dict:
    for key in keys:
        held = held.get(key) if isinstance(held, dict) else None
    return held if isinstance(held, dict) else {}


def _pyproject(file: str, text: str, npm: str):
    """`[project.scripts]`, and Poetry's `[tool.poetry.scripts]` (a reference, or a table naming one) beside it."""
    data, lines, gaps = _toml(text)
    nodes = [_node(file, line, name, [name], [(line, target)])
             for name, target in _table(data, "project", "scripts").items() if isinstance(target, str)
             for line in [lines.get(("project", "scripts", name))]]
    named = {node["name"] for node in nodes}
    nodes += [_node(file, line, name, [name], [(line, said)])
              for name, target in _table(data, "tool", "poetry", "scripts").items() if name not in named
              for said in [target if isinstance(target, str) else target.get("reference")
                           if isinstance(target, dict) else None] if isinstance(said, str)
              for line in [lines.get(("tool", "poetry", "scripts", name))]]
    return nodes, {}, gaps


def _mise(file: str, text: str, npm: str):
    data, lines, gaps = _toml(text)
    nodes = []
    for name, task in _table(data, "tasks").items():
        line = lines.get(("tasks", name))
        held = task if isinstance(task, dict) else {"run": task}  # `[tasks] name = "…"` is its `run`
        nodes.append(_node(file, line, name, ["mise", "run", name],
                           [(lines.get(("tasks", name, "run"), line), said) for said in _texts(held.get("run"))],
                           needs=_texts(held.get("depends")),
                           **({"dir": held["dir"]} if isinstance(held.get("dir"), str) else {})))
    return nodes, {}, gaps


def _tox(file: str, text: str, npm: str):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.read_string(text)
    root, said, picked = _tree("ini", text)
    lines: dict[str, int] = {}
    for one in picked(root, ["section_name"]):
        for name in one.named_children:
            lines.setdefault(said(name).strip(), _line(one))
    nodes = []
    for section in parser.sections():
        head, _, env = section.partition(":")  # tox's own section name, `testenv[:<env>]`
        commands = parser[section].get("commands", "")
        if head == "testenv" and commands.strip():
            nodes.append(_node(file, lines.get(section), env or head, ["tox", "-e", env] if env else ["tox"],
                               [(lines.get(section), said) for said in commands.splitlines()],
                               opens=["{…}"] if "{" in commands else []))  # tox's substitution: no grammar reads it
    return nodes, {}, []


def _ant(file: str, text: str, npm: str):
    root, said, _ = _tree("xml", text)

    def head(element):
        """An element's tag (`STag`, `EmptyElemTag`), its name and its attributes, unescaped as XML does."""
        tag = next((part for part in element.named_children if part.type in ("STag", "EmptyElemTag")), None)
        found = {}
        for one in tag.named_children if tag is not None else ():
            if one.type == "Attribute" and len(one.named_children) == 2:  # `Name`, `AttValue` with its quotes
                found.setdefault(said(one.named_children[0]), html.unescape(said(one.named_children[1])[1:-1]))
        named = next((said(part) for part in (tag.named_children if tag is not None else ()) if part.type == "Name"), "")
        return tag, named, found

    def elements(element):
        content = next((part for part in element.named_children if part.type == "content"), None)
        return [one for one in (content.named_children if content is not None else ()) if one.type == "element"]
    project = next((one for one in root.named_children if one.type == "element"), None)
    if project is None or head(project)[1] != "project":
        return [], {}, _errors(root) + ["no `<project>` element"]
    nodes, gaps = [], _errors(root)
    for element in elements(project):
        tag, kind, attributes = head(element)
        name = attributes.get("name") or ""
        if kind in ("import", "include"):  # Ant resolves them; their targets are the model's
            gaps.append(f"line {_line(element)}: `{_flat(said(tag))}` is not read")
        elif kind in ("target", "extension-point") and name and not name.startswith("-"):  # `-x`: no CLI name
            tasks = [(_line(one), said(head(one)[0])) for one in elements(element)]
            nodes.append(_node(file, _line(element), name, ["ant", name], tasks,
                               needs=[part.strip() for part in attributes.get("depends", "").split(",") if part.strip()],
                               opens=["${…}"] if any("${" in task for _, task in tasks) else []))
    return nodes, {}, gaps


def _yaml(text: str):
    import yaml

    try:  # nodes, also for the lines, without constructing user-tagged values (`compose.file_services`)
        return yaml, yaml.compose(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    except (yaml.YAMLError, RecursionError) as error:
        mark = getattr(error, "problem_mark", None)
        raise ValueError(f"invalid YAML on line {mark.line + 1}" if mark else "invalid YAML") from None


def _line_of(node) -> int:
    return node.start_mark.line + 1


def _once(yaml, node, seen: set) -> None:
    """A list or a mapping is walked once a value: an alias brings the same node again, inside itself too, and
    following it never ends or grows without bound."""
    if not isinstance(node, yaml.ScalarNode):
        if id(node) in seen:
            raise ValueError(f"line {_line_of(node)}: an alias repeats a list or a mapping inside one value")
        seen.add(id(node))


def _plain(yaml, node, seen: set):
    """A YAML node as plain data, its merges applied (`compose.mapping`), no tag constructed."""
    _once(yaml, node, seen)
    if isinstance(node, yaml.SequenceNode):
        return [_plain(yaml, item, seen) for item in node.value]
    if isinstance(node, yaml.MappingNode):
        return {key: _plain(yaml, value, seen) for key, (_, value) in compose.mapping(node).items()}
    return node.value


def _names(yaml, node) -> list[str]:
    """The names of a Compose list or mapping (`environment`, `depends_on`). An item `NAME=value` has no grammar of
    its own: the name ends at the first `=`."""
    if isinstance(node, yaml.SequenceNode):
        return [item.value.partition("=")[0] for item in node.value if isinstance(item, yaml.ScalarNode)]
    return list(compose.mapping(node))


def _compose(file: str, text: str, npm: str):
    yaml, document = _yaml(text)
    services = compose.mapping(document).get("services")
    base = posixpath.basename(file)
    nodes = []
    for name, (key, service) in (compose.mapping(services[1]).items() if services else ()):
        if not isinstance(service, yaml.MappingNode) or service.tag == "!reset":
            continue
        fields, runs = compose.mapping(service), []
        for field in COMPOSE_KEYS:
            if field in fields:
                at, value = fields[field]
                held = _names(yaml, value) if field == "environment" else _plain(yaml, value, set())
                runs.append((_line_of(at), f"{field}: " + (
                    held if isinstance(held, str) else " ".join(held) if field == "environment"
                    else json.dumps(held, ensure_ascii=False, separators=(",", ":")))))
        nodes.append(_node(
            file, _line_of(key), name,
            ["docker", "compose", *([] if base in compose.COMPOSE_FILES else ["-f", base]), "up", name], runs,
            needs=_names(yaml, fields["depends_on"][1]) if "depends_on" in fields else (),
            # Compose's interpolation inside a YAML scalar: no grammar reads it
            opens=["${…}"] if any("${" in said for _, said in runs) else []))
    return nodes, {}, []


def _taskfile(file: str, text: str, npm: str):
    yaml, document = _yaml(text)
    tasks = compose.mapping(document).get("tasks")

    def lines(node, task: str = "task: ", seen=None) -> list[tuple[int, str]]:
        """A task's commands or dependencies: a text, a list of them, or an item's `cmd` or `task` (another task:
        written `task: <name>` among the commands, its name among the dependencies)."""
        if isinstance(node, yaml.ScalarNode):
            return [(_line_of(node), node.value)]
        seen = set() if seen is None else seen
        _once(yaml, node, seen)
        if isinstance(node, yaml.SequenceNode):
            return [found for item in node.value for found in lines(item, task, seen)]
        return [(at, said if key == "cmd" else task + said) for key, (_, value) in compose.mapping(node).items()
                if key in ("cmd", "task") for at, said in lines(value, seen=seen)]
    nodes = []
    for name, (key, task) in (compose.mapping(tasks[1]).items() if tasks else ()):
        fields = compose.mapping(task)
        runs = lines(fields["cmds"][1]) if "cmds" in fields else [] if fields else lines(task)  # the short forms
        at = fields.get("dir", (None, None))[1]
        nodes.append(_node(file, _line_of(key), name, ["task", name], runs,
                           needs=[said for _, said in lines(fields["deps"][1], "")] if "deps" in fields else (),
                           # Task's template inside a YAML scalar: no grammar reads it
                           opens=["{{…}}"] if any("{{" in said for _, said in runs) else [],
                           **({"dir": at.value} if isinstance(at, yaml.ScalarNode) else {})))
    return nodes, {}, []


# whether a file's name is the format's, and its reader
READERS = (
    (make.MAKEFILES.__contains__, _make),
    (JUSTFILES.__contains__, _just),
    (("package.json",).__contains__, _npm),
    (("pyproject.toml",).__contains__, _pyproject),
    (lambda rel: named(MISEFILES, rel) is not None, _mise),
    (TASKFILES.__contains__, _taskfile),
    (("tox.ini",).__contains__, _tox),
    (compose.is_compose_file, _compose),
    (("build.xml",).__contains__, _ant),
    (TURBOFILES.__contains__, _turbo),
)


def reader(rel: str):
    """The reader of the format `rel` is a file of, by its name (mise's, by its path from its folder); None for a
    file of no format here."""
    name = posixpath.basename(rel)
    return next((one for test, one in READERS if test(rel if one is _mise else name)), None)


def read(rel: str, text: str, *, npm: str = "npm") -> tuple[list[dict], dict, list[str]]:
    """`(nodes, variables, gaps)` of the file `rel` (the module's docstring); `npm` is the manager that runs the
    scripts of a `package.json` (`npm_start.runner`). Nothing is run."""
    one = reader(rel)
    if one is None:
        return [], {}, []
    try:
        nodes, variables, gaps = one(rel, text, npm)
    except (ValueError, LookupError, ImportError, RecursionError, configparser.Error) as error:
        return [], {}, [_flat(f"{type(error).__name__}: {error}")[:200]]  # a text its format's parser refuses
    # a node is cited by its place: one whose line no parser gave is not kept
    return ([node for node in nodes if node["line"]], variables,
            gaps + [f"`{node['name']}`: its line is not found" for node in nodes if not node["line"]])
