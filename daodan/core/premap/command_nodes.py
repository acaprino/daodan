"""Command nodes: what a project's command files let one run.

`read(rel, text)` gives `(nodes, variables, gaps)` for a file `READERS` knows, by its name. A node is
`{id, by, file, line, name, params, root, call, runs, needs, open}`, plus `dir` where mise or Taskfile sets one:
`id` `<file>:<name>`; `by` `static` (a tool's node, `tool`, replaces the one with its id); `root` the file's folder
and `call` the argv that runs the node there (a shell script's: the project's folder and its path from it); `script`
true where the node is the file itself, a launch file, which declares no command of a tool; `runs` its lines
`[line, text]` as written (for Compose, `key: value`);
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
- pyproject / poe / hatch / pdm / taskipy / pipenv: `[project.scripts]` and `[tool.poetry.scripts]` are declared data
  (the packaging specification); Poe the Poet's `[tool.poe.tasks]` and standalone `poe_tasks.{toml,yaml,json}`
  (`premap/poe.py`), Hatch's `[tool.hatch.envs.*.scripts]` and `hatch.toml`, PDM's `[tool.pdm.scripts]`, Taskipy's
  `[tool.taskipy.tasks]` and Pipenv's `Pipfile` `[scripts]` (`premap/python_scripts.py`) are read statically too;
  `tomllib`, PyYAML nodes and `json` read values, and the `toml` and `json` grammars supply lines.
- Composer: `composer.json`'s user-callable `"scripts"` (`premap/composer_scripts.py`), read statically with `json` and
  the `json` grammar, keeping installer and lifecycle event hooks out of project command listings.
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
- Procfile (`Procfile`, `Procfile.dev`): process declarations for Foreman, Honcho, Overmind and Heroku
  (`premap/procfile.py`). `foreman check` and `honcho check` print only process names without commands or lines. Here:
  each `<process_type>: <command>` entry is a node with its command read from the `bash` grammar (`shell`).
- Dev Container (`premap/devcontainer.py`): `devcontainer read-configuration` needs Docker and downloads the Features;
  it gives no lines. Here: each lifecycle command is a node, a named parallel one `<property>.<name>`, and the
  container itself is the node of `devcontainer up`; grammars `javascript` (JSON with comments) and `bash`.
- Shell script (`SCRIPTS`): a launch file, a source of commands by the owner's rule of 18 December 2026
  (`docs/adr/2026-12-18-take-programmatic-commands-from-four-sources.md`). No tool lists what a script runs
  without running it. Here: grammar `bash` (`shell.run_lines`), one node for the file, `bash <path>` with the words
  its caller adds (`args`), and the lines that run when it starts.
- Python: a file Python runs as a program, the same rule's exception for a file with a `main`. `python -m <package>`
  for a `__main__.py` (docs.python.org/3/library/__main__.html) and `python <file>` for a file with a top-level
  `if __name__ == "__main__":`, whose lines are the node's. No tool lists them: packaging metadata declares only the
  scripts a project installs (`premap/python_build.py`). Here: grammar `python`.

Not read, each with its cause: a Windows launch file (`.bat`, `.cmd`, `.ps1`), which Daodan's Ubuntu does not run (50
reference commands of 13 projects are declared in one, `examples/`: the model reads the file where it asks); a script
with no suffix, which only its first line tells from any other file; a JavaScript file, which has no mark of a
program of its own (`scripts` and `bin` of its `package.json` declare it).
"""
from __future__ import annotations

import configparser
from functools import partial
import html
import json
import posixpath
import tomllib

from daodan.core.build_units import parse_error
from daodan.core.languages import _treesitter
from daodan.core.manifest_syntax import tree
from daodan.core.paths import is_dev_container_config
from daodan.core.premap import compose, devcontainer, make, npm_wrappers, poe, procfile, python_scripts, shell
from daodan.core.premap.module_graph import is_image

COMPOSE_KEYS = ("build", "command", "entrypoint", "image", "ports", "environment", "env_file",
                "profiles")  # a service's `runs`
JUSTFILES = ("justfile", "Justfile", ".justfile")
# The shared project configurations mise reads in a folder (mise.jdx.dev/configuration.html, "Config file
# locations"): a path from the folder, whose tasks run in that folder (`folder`). `mise config ls` was evaluated: it
# lists the files in use for its working folder and the folders above, never a project's subfolders, so it cannot
# find them. Left out: the personal `*.local.toml` (kept out of version control), the `conf.d/*.toml` fragments and
# the `mise.<env>.toml` of an environment Daodan does not select. The snapshot enters `.config` and `.mise` for them
# (`PROJECT_FILES`).
MISEFILES = ("mise.toml", ".mise.toml", "mise/config.toml", ".mise/config.toml", ".config/mise.toml",
             ".config/mise/mise.toml", ".config/mise/config.toml")
# The files Task reads in a folder, in its order (taskfile.dev/docs/guide#supported-file-names).
TASKFILES = ("Taskfile.yml", "taskfile.yml", "Taskfile.yaml", "taskfile.yaml", "Taskfile.dist.yml", "taskfile.dist.yml",
             "Taskfile.dist.yaml", "taskfile.dist.yaml")
TURBOFILES = ("turbo.json", "turbo.jsonc")
SCRIPTS = (".sh", ".bash")  # the shell scripts bash runs; a file name has no grammar
PACKAGE, PYPROJECT, COMPOSER, TOX, ANT = "package.json", "pyproject.toml", "composer.json", "tox.ini", "build.xml"
PYTHON = ".py"
PROJECT_FILES = {  # the files of `READERS`
    "make": make.MAKEFILES, "just": JUSTFILES, "npm": PACKAGE, "python": (PYPROJECT, f"*{PYTHON}"),
    "poethepoet": poe.POEFILES, "hatch": python_scripts.HATCHFILES, "pipenv": python_scripts.PIPFILES,
    "phpcomposer": COMPOSER, "mise": MISEFILES, "task": TASKFILES, "tox": TOX,
    "docker-compose": compose.PROJECT_FILES["docker-compose"], "ant": ANT, "turborepo": TURBOFILES,
    "foreman-procfile": procfile.PROCFILES, **devcontainer.PROJECT_FILES,
    "bash": tuple(f"*{suffix}" for suffix in SCRIPTS),
}
MAIN = "__main__"  # the name Python gives the module it runs as a program, and the file a package runs as one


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
    it (`MISEFILES`), that folder's parent; for a Dev Container configuration, the folder it is for."""
    if is_dev_container_config(file):
        return devcontainer.base(file)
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
        # anywhere, also in a conditional: every branch is read; the value of `!=` and of `define … endef` is the
        # shell's or many lines, never a recipe's literal
        # shortcut: the grammar keeps a define's body as raw text, which refers to no name here; read it as a
        # variable's value when a planner needs the definitions a body uses
        for one in picked(under, ["variable_assignment", "shell_assignment", "define_directive"]):
            name, operator = one.child_by_field_name("name"), one.child_by_field_name("operator")
            if name is not None:
                # `NAME?=` and `NAME+=`: the grammar leaves the operator's first sign in the name, GNU make does not
                glued = operator is not None and operator.start_byte == name.end_byte and said(operator) == "="
                key = said(name).removesuffix("?").removesuffix("+") if glued else said(name)
                variables.setdefault(key, []).append((line or _line(one), _flat(said(one)), names(one, said)))
                if recipes is not None:
                    value = one.child_by_field_name("value")
                    literals.pop(key, None)
                    if (one.type == "variable_assignment" and len(variables[key]) == 1
                            and one.child_by_field_name("target_or_pattern") is None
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
        parts = [child for child in one.named_children if child.type != "comment"]
        word = said(parts[-1]).strip() if parts else ""
        quote = next((mark for mark in ("'''", '"""', "'", '"') if len(word) >= 2 * len(mark)
                      and word.startswith(mark) and word.endswith(mark)), "")
        path = word[len(quote):len(word) - len(quote)] if quote else word
        if path and not path.startswith(("/", "~")):
            found.append(posixpath.normpath(posixpath.join(posixpath.dirname(file), path)))
    return found


def _pairs(held, said):
    """`(key, value node, line)` of a JSON/JSONC object's pairs; a key is unquoted by `json` itself."""
    for pair in held.named_children if held is not None and held.type == "object" else ():
        key, value = pair.child_by_field_name("key"), pair.child_by_field_name("value")
        if pair.type == "pair" and key is not None and key.type == "string" and value is not None:
            try:
                yield json.loads(said(key)), value, _line(pair)
            except ValueError:
                continue


def json_strings(node, said) -> list[str]:
    """The JSON string value (or string elements of a JSON array) of a tree-sitter `json`/`javascript` node."""
    if node is None:
        return []
    if node.type == "string":
        try:
            return [json.loads(said(node))]
        except ValueError:
            return []
    if node.type == "array":
        out = []
        for item in node.named_children:
            if item.type == "string":
                try:
                    out.append(json.loads(said(item)))
                except ValueError:
                    continue
        return out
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
    top_fields = {key: value for key, value, _ in pairs(top)}
    declared = {name: (script, line) for name, script, line in pairs(top_fields.get("scripts"))}  # JSON's last value
    script_texts: dict[str, str] = {}
    for name, (script, _line) in declared.items():
        if found := json_strings(script, said):
            script_texts[name] = found[0]

    wireit_specs: dict[str, tuple[tuple[int, str] | None, list[str]]] = {}
    for w_name, w_spec, _w_line in pairs(top_fields.get("wireit")):
        if w_spec.type != "object":
            continue
        w_fields = {key: (val, ln) for key, val, ln in pairs(w_spec)}
        cmd_info: tuple[int, str] | None = None
        if "command" in w_fields and (cmd_found := json_strings(w_fields["command"][0], said)):
            if cmd_found[0].strip():
                cmd_info = (w_fields["command"][1], cmd_found[0])
        w_deps: list[str] = []
        if "dependencies" in w_fields and w_fields["dependencies"][0].type == "array":
            for item in w_fields["dependencies"][0].named_children:
                raw_dep: str | None = None
                if item.type == "string":
                    found = json_strings(item, said)
                    raw_dep = found[0] if len(found) == 1 else None
                elif item.type == "object":
                    dep_fields = {k: v for k, v, _ in pairs(item)}
                    found = json_strings(dep_fields.get("script"), said)
                    raw_dep = found[0] if len(found) == 1 else None
                if raw_dep is not None and (parsed_dep := npm_wrappers.parse_wireit_dependency(raw_dep)) is not None:
                    w_deps.append(parsed_dep[0])
        wireit_specs[w_name] = (cmd_info, w_deps)

    nodes = []
    for name, (script, line) in declared.items():
        if script.type != "string" or name not in script_texts:
            continue
        body = script_texts[name]
        runs: list[tuple[int, str]] = [(line, body)]
        needs: list[str] = []
        invokes_wireit = any(
            npm_wrappers.wireit_invocation(words) is not None
            for _, words in shell.commands(body) or ()
        )
        if invokes_wireit and name in wireit_specs:
            cmd_info, w_deps = wireit_specs[name]
            if cmd_info is not None and cmd_info not in runs:
                runs.append(cmd_info)
                needs.extend(npm_wrappers.wrapper_needs(name, cmd_info[1], script_texts))
            needs.extend(dep for dep in w_deps if dep != name)
        needs.extend(npm_wrappers.wrapper_needs(name, body, script_texts))
        nodes.append(_node(file, line, name, [npm, "run", name], runs, needs=needs))
    return nodes, {}, _errors(root)


def _turbo(file: str, text: str, npm: str):
    """Static reader for `turbo.json` / `turbo.jsonc` (v2 `tasks` or v1 `pipeline`)."""
    if file.endswith(".jsonc"):
        root, said, _ = _tree("javascript", f"({text}\n)")
        stmt = next((part for part in root.named_children if part.type == "expression_statement"), None)
        paren = next((part for part in (stmt.named_children if stmt else ())
                      if part.type == "parenthesized_expression"), None)
        top = next((part for part in (paren.named_children if paren else ()) if part.type == "object"), None)
    else:
        root, said, _ = _tree("json", text)
        top = next((part for part in root.named_children if part.type == "object"), None)
    fields = {key: value for key, value, _ in _pairs(top, said)}
    section = fields.get("tasks") or fields.get("pipeline")
    nodes = []
    for name, spec, line in _pairs(section, said):
        spec_fields = {key: value for key, value, _ in _pairs(spec, said)}
        needs = json_strings(spec_fields.get("dependsOn"), said)
        nodes.append(_node(file, line, name, ["npx", "--no", "turbo", "run", name], [], needs=needs))
    return nodes, {}, _errors(root)


def _toml(text: str) -> tuple[dict, dict, list[str]]:
    """A TOML text as `tomllib` reads it, and the line of each table and pair by its key path, in a table, a dotted
    key or an inline table (the `toml` grammar: `tomllib` keeps no line). A key is unquoted by `tomllib` itself."""
    root, said, picked = _tree("toml", text)

    def path(key) -> tuple:
        held, parts = tomllib.loads(f"{said(key)} = 0"), []
        while isinstance(held, dict):
            (part, held), = held.items()
            parts.append(part)
        return tuple(parts)
    lines: dict[tuple, int] = {}

    paths = {root: ()}
    for one in picked(root, ("table", "table_array_element", "pair", "inline_table")):
        if one.type == "inline_table":
            if one.parent in paths:
                paths[one] = paths[one.parent]
            continue
        if not one.named_children or one.parent not in paths:
            continue
        at = paths[one.parent] + path(one.named_children[0])
        for cut in range(1, len(at) + 1):
            lines.setdefault(at[:cut], _line(one))
        paths[one] = at
    return tomllib.loads(text), lines, _errors(root)


def _texts(value) -> list[str]:
    return [item for item in (value if isinstance(value, list) else [value]) if isinstance(item, str)]


def _table(held, *keys) -> dict:
    for key in keys:
        held = held.get(key) if isinstance(held, dict) else None
    return held if isinstance(held, dict) else {}


def _pyproject(file: str, text: str, npm: str):
    """`[project.scripts]`, Poetry's `[tool.poetry.scripts]` and Python task runners (`poe`, `hatch`, `pdm`, `taskipy`)."""
    data, lines, gaps = _toml(text)
    parsed = (data, lines, [])
    nodes = [_node(file, line, name, [name], [(line, target)])
             for name, target in _table(data, "project", "scripts").items() if isinstance(target, str)
             for line in [lines.get(("project", "scripts", name))]]
    named = {node["name"] for node in nodes}
    nodes += [_node(file, line, name, [name], [(line, said)])
              for name, target in _table(data, "tool", "poetry", "scripts").items() if name not in named
              for said in [target if isinstance(target, str) else target.get("reference")
                           if isinstance(target, dict) else None] if isinstance(said, str)
              for line in [lines.get(("tool", "poetry", "scripts", name))]]
    poe_nodes, poe_gaps = poe.nodes_of(file, text, {node["name"] for node in nodes})
    nodes.extend(poe_nodes)
    gaps.extend(poe_gaps)
    for runner_nodes in (python_scripts.hatch_nodes, python_scripts.pdm_nodes, python_scripts.taskipy_nodes):
        extra_nodes, extra_gaps = runner_nodes(file, text, {node["name"] for node in nodes}, parsed=parsed)
        nodes.extend(extra_nodes)
        gaps.extend(extra_gaps)
    return nodes, {}, gaps


def _poe(file: str, text: str, npm: str):
    nodes, gaps = poe.nodes_of(file, text)
    return nodes, {}, gaps


def _hatch(file: str, text: str, npm: str):
    nodes, gaps = python_scripts.hatch_nodes(file, text)
    return nodes, {}, gaps


def _pipenv(file: str, text: str, npm: str):
    nodes, gaps = python_scripts.pipenv_nodes(file, text)
    return nodes, {}, gaps


def _composer(file: str, text: str, npm: str):
    from daodan.core.premap import composer_scripts

    nodes, gaps = composer_scripts.nodes_of(file, text)
    return nodes, {}, gaps


def _procfile(file: str, text: str, npm: str):
    nodes, gaps = procfile.nodes_of(file, text)
    return nodes, {}, gaps


def _devcontainer(file: str, text: str, npm: str):
    nodes, gaps = devcontainer.nodes_of(file, text)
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
        raise ValueError(parse_error(error) if isinstance(error, yaml.YAMLError) else "invalid YAML") from None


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


def _build(yaml, node):
    """A Compose `build` value with `args` reduced to argument names so values never leak."""
    if not isinstance(node, yaml.MappingNode):
        return _plain(yaml, node, set())
    seen = {id(node)}
    return {key: _names(yaml, value) if key == "args" else _plain(yaml, value, seen)
            for key, (_, value) in compose.mapping(node).items()}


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
                held = (_names(yaml, value) if field == "environment" else
                        _build(yaml, value) if field == "build" else _plain(yaml, value, set()))
                if field == "image" and isinstance(held, str) and not is_image(held):
                    continue  # its text can hold a password: `compose.file_services` gives the gap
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


def is_script(name: str) -> bool:
    return name.endswith(SCRIPTS)


def is_python(name: str) -> bool:
    return name.endswith(PYTHON)


def _script(file: str, text: str, npm: str):
    """A shell script is one node, itself, with the lines that run when it starts (`shell.run_lines`) and the words
    its caller adds (`args`): `bash <its path>` in the project's folder. Of the 174 reference commands that run a
    script of a subfolder (`examples/`, 238 projects), 121 run it from the project's folder, 38 from its own and 15
    from a module's.

    shortcut: a script written for its own folder or a module's fails from the project's, upgrade when the node can
    say which folder its callers (a CI step, a Makefile, a Dockerfile) run it in."""
    runs = shell.run_lines(text)
    if runs is None:
        return [], {}, ["the bash grammar is not available"]
    return [_node(file, 1, posixpath.basename(file), ["bash", file], runs, params=["args"], root=".",
                  script=True)], {}, []


def _main_block(root, said):
    """The block of a top-level `if __name__ == "__main__":` of a Python module, None where it has none."""
    for node in root.children:
        test = node.child_by_field_name("condition") if node.type == "if_statement" else None
        if test is None or test.type != "comparison_operator" or not any(part.type == "==" for part in test.children):
            continue
        sides = sorted("".join(said(piece) for piece in side.named_children if piece.type == "string_content")
                       if side.type == "string" else said(side) for side in test.named_children)
        if sides == [MAIN, "__name__"]:
            return node.child_by_field_name("consequence")
    return None


def _python(file: str, text: str, npm: str):
    """A Python file is one node, itself, where Python runs it as a program (the module's docstring), with the lines
    of its `if __name__ == "__main__":` block and the words its caller adds (`args`): `python <file>` in its own
    folder, or `python -m <package>` in the folder that holds the package for a `__main__.py`.

    shortcut: a package inside another (`a/b/__main__.py`) is named by its own folder (`python -m b` in `a`), which
    fails where it imports its parent relatively, upgrade when a project needs `python -m a.b`."""
    name, package = posixpath.basename(file), posixpath.dirname(file)
    if name != f"{MAIN}.py" and MAIN not in text:
        return [], {}, []  # no parse of a file that cannot hold the block: the tree decides the others
    root, said, _ = _tree("python", text)
    block = _main_block(root, said)
    runs = [(_line(one), said(one)) for one in block.named_children] if block is not None else []
    line = _line(block.parent) if block is not None else 1
    if name == f"{MAIN}.py":
        call = ["python", "-m", posixpath.basename(package)] if package else ["python", "."]
        return [_node(file, line, name, call, runs, params=["args"], root=posixpath.dirname(package) or ".",
                      script=True)], {}, []
    if block is None:
        return [], {}, []
    return [_node(file, line, name, ["python", name], runs, params=["args"], script=True)], {}, []


# whether a file's name is the format's, and its reader
READERS = (
    (make.MAKEFILES.__contains__, _make),
    (JUSTFILES.__contains__, _just),
    ((PACKAGE,).__contains__, _npm),
    ((PYPROJECT,).__contains__, _pyproject),
    (poe.POEFILES.__contains__, _poe),
    (python_scripts.HATCHFILES.__contains__, _hatch),
    (python_scripts.PIPFILES.__contains__, _pipenv),
    ((COMPOSER,).__contains__, _composer),
    (lambda rel: named(MISEFILES, rel) is not None, _mise),
    (TASKFILES.__contains__, _taskfile),
    ((TOX,).__contains__, _tox),
    (compose.is_compose_file, _compose),
    ((ANT,).__contains__, _ant),
    (TURBOFILES.__contains__, _turbo),
    (procfile.PROCFILES.__contains__, _procfile),
    (is_dev_container_config, _devcontainer),
    (is_script, _script),
    (is_python, _python),
)


def reader(rel: str):
    """The reader of the format `rel` is a file of, by its name (mise's and Dev Containers', by its path from its
    folder); None for a file of no format here."""
    name = posixpath.basename(rel)
    return next((one for test, one in READERS if test(rel if one in (_mise, _devcontainer) else name)), None)


def read(rel: str, text: str, *, npm: str = "npm") -> tuple[list[dict], dict, list[str]]:
    """`(nodes, variables, gaps)` of the file `rel` (the module's docstring); `npm` is the manager that runs the
    scripts of a `package.json` (`npm_start.runner`). Nothing is run."""
    one = reader(rel)
    if one is None:
        return [], {}, []
    try:
        nodes, variables, gaps = one(rel, text, npm)
    except (ValueError, LookupError, ImportError, RecursionError, configparser.Error) as error:
        return [], {}, [_flat(f"{type(error).__name__}: {parse_error(error)}")[:200]]  # a text its parser refuses
    # a node is cited by its place: one whose line no parser gave is not kept
    return ([node for node in nodes if node["line"]], variables,
            gaps + [f"`{node['name']}`: its line is not found" for node in nodes if not node["line"]])
