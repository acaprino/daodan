"""The command nodes of a project's command files (`daodan.core.premap.command_nodes`): one fixture a format, read
from its text. Nothing is run: a Makefile's `$(shell …)` and a justfile's backtick leave no mark.

    python -B -m pytest -q -p no:cacheprovider tests/test_command_nodes.py
"""
from __future__ import annotations

import json

from daodan.core.premap import command_nodes

MAKEFILE = """\
DOCKER ?= docker
ifdef SERVICE
service := $(SERVICE)
endif
STAMP = $(shell touch mark)
include tools.mk
.PHONY: start build
start build: prepare | tools
\t@$(DOCKER) compose up $(service) \\
\t  --detach
\t-rm -f $(STAMP)
start:: late
\techo started
%.o: %.c
\tcc $<
"""
JUSTFILE = """\
adb := "adb"
now := `touch mark`
export target := adb + "-x"
import "other.just"
mod sub

[private]
run bin="app" *args: build (check "fast")
    cargo run --bin {{bin}} -- {{ args }}
    @echo {{now}}

build:
    cargo build
"""
PACKAGE = """\
{
  "name": "web",
  "scripts": {
    "dev": "vite --port 3000",
    "test": "vitest run",
    "broken": 1
  },
  "config": {"scripts": {"no": "node"}}
}
"""
PYPROJECT = """\
[project]
name = "tool"

[project.scripts]
tool = "tool.cli:main"
"tool-admin" = "tool.admin:main"

[tool.other.scripts]
no = "x:y"
"""
MISE = """\
[tools]
node = "22"

[tasks]
lint = "ruff check"

[tasks."lint:fix"]
depends = ["lint"]
dir = "api"
run = ["ruff check --fix", "ruff format"]
"""
TASKFILE = """\
version: "3"
tasks:
  build:
    dir: web
    deps: [gen, {task: lint}]
    cmds:
      - go build ./...
      - cmd: echo {{.NAME}}
      - task: gen
  gen: go generate ./...
  lint:
    - golangci-lint run
"""
TOX = """\
[tox]
envlist = py312

[testenv]
deps = pytest
commands =
    pytest {posargs}
    python -m doctest README.rst

[testenv:docs]
commands = sphinx-build docs out

[testenv:deps-only]
deps = x
"""
COMPOSE = """\
x-node: &node
  image: node:22
  environment:
    LOG: debug
services:
  api:
    <<: *node
    build:
      context: ./api
      dockerfile: ${API_DOCKERFILE}
    command: ["npm", "start"]
    ports:
      - "8080:80"
    environment:
      - PORT=80
      - KEY
    depends_on:
      db:
        condition: service_healthy
  db:
    image: postgres:16
    profiles: [data]
    entrypoint: docker-entrypoint.sh postgres
    env_file:
      - .env
      - path: extra.env
        required: false
"""


def by_name(rel: str, text: str, **options) -> dict:
    nodes, _, _ = command_nodes.read(rel, text, **options)
    assert [node["id"] for node in nodes] == [f"{rel}:{node['name']}" for node in nodes]
    assert all(node["by"] == "static" and node["file"] == rel for node in nodes)
    return {node["name"]: node for node in nodes}


def test_a_makefile_gives_its_targets_variables_and_what_it_includes():
    nodes, variables, gaps = command_nodes.read("Makefile", MAKEFILE)
    assert [node["name"] for node in nodes] == ["start", "build"]  # no special target, no pattern rule
    assert nodes[0] == {
        "id": "Makefile:start", "by": "static", "file": "Makefile", "line": 8, "name": "start", "params": [],
        "root": ".", "call": ["make", "start"],
        "runs": [[9, "@$(DOCKER) compose up $(service) --detach"], [11, "-rm -f $(STAMP)"], [13, "echo started"]],
        "needs": ["prepare", "tools", "late"],  # the second rule of the target adds to it
        "open": ["DOCKER", "service", "STAMP"]}
    assert nodes[1]["runs"] == nodes[0]["runs"][:2] and nodes[1]["needs"] == ["prepare", "tools"]
    assert variables == {"DOCKER": [(1, "DOCKER ?= docker", [])],  # as written, the operator too
                         "service": [(3, "service := $(SERVICE)", ["SERVICE"])],  # inside a conditional
                         "STAMP": [(5, "STAMP = $(shell touch mark)", [])]}
    assert gaps == ["line 6: `include tools.mk` is not read"]


def test_a_makefile_variable_is_read_with_no_space_before_its_operator_and_indented_in_a_conditional():
    text = "NAME?=one\nMORE+=$(NAME)\nifeq ($(OS),x)\n\tSEP := a\nelse\n\tSEP := b\nendif\n" \
           "run:\n\techo $(NAME)\nifdef CI\n\tFLAG=1 ./ci\nendif\n"
    nodes, variables, gaps = command_nodes.read("Makefile", text)
    assert variables == {"NAME": [(1, "NAME?=one", [])], "MORE": [(2, "MORE+=$(NAME)", ["NAME"])],
                         "SEP": [(4, "SEP := a", []), (6, "SEP := b", [])]}  # every branch; no `NAME?`, no `FLAG`
    assert nodes[0]["runs"] == [[9, "echo $(NAME)"], [11, "FLAG=1 ./ci"]] and not gaps  # inside a rule: its recipe


def test_a_makefile_variable_the_shell_or_a_define_sets_has_its_definition_and_is_no_literal_of_a_recipe():
    """`!=` and `define … endef` define what a recipe leaves open; the grammar keeps a define's body as raw text, which
    names nothing. A value the shell gives is no literal: neither is one it gives after a literal one."""
    text = ("DOCKER != command -v $(PODMAN) || echo docker\ndefine RUN\ndocker run --rm $(IMAGE)\nendef\n"
            "override define OV+=\nx\nendef\nTAG = one\nTAG != git describe\nup:\n\t$(DOCKER) compose up\n"
            "\t$(RUN) $(OV) $(TAG)\n")
    [node], variables, gaps = command_nodes.read("Makefile", text)
    assert node["open"] == ["DOCKER", "RUN", "OV", "TAG"] and not gaps
    assert variables == {"DOCKER": [(1, "DOCKER != command -v $(PODMAN) || echo docker", ["PODMAN"])],
                         "RUN": [(2, "define RUN docker run --rm $(IMAGE) endef", [])],
                         "OV": [(5, "define OV+= x endef", [])],  # no `OV+`
                         "TAG": [(8, "TAG = one", []), (9, "TAG != git describe", [])]}
    recipes = {}
    command_nodes._make("Makefile", text, "", recipes=recipes)
    assert recipes[12] == "${MAKE_EXPRESSION} ${MAKE_EXPRESSION} ${MAKE_EXPRESSION}"


def test_a_makefile_the_grammar_does_not_read_whole_says_the_line_and_keeps_the_other_rules():
    nodes, _, gaps = command_nodes.read("Makefile", "ok:\n\techo ok\n\nV := $(shell node -e \"f(g('x').y)\")\n")
    assert [node["name"] for node in nodes] == ["ok"]
    assert gaps == ["syntax error: line 4"]


def test_a_justfile_gives_its_recipes_with_parameters_and_dependencies():
    nodes, variables, gaps = command_nodes.read("tools/justfile", JUSTFILE)
    assert nodes == [
        {"id": "tools/justfile:run", "by": "static", "file": "tools/justfile", "line": 8, "name": "run",
         "params": ['bin="app"', "*args"], "root": "tools", "call": ["just", "run"],
         "runs": [[9, "cargo run --bin {{bin}} -- {{ args }}"], [10, "@echo {{now}}"]],
         "needs": ["build", "check"], "open": ["bin", "args", "now"]},
        {"id": "tools/justfile:build", "by": "static", "file": "tools/justfile", "line": 12, "name": "build",
         "params": [], "root": "tools", "call": ["just", "build"], "runs": [[13, "cargo build"]], "needs": [],
         "open": []}]
    assert variables == {"adb": [(1, 'adb := "adb"', [])], "now": [(2, "now := `touch mark`", [])],
                         "target": [(3, 'target := adb + "-x"', ["adb"])]}
    assert gaps == ['line 4: `import "other.just"` is not read', "line 5: `mod sub` is not read"]


def test_nothing_of_a_command_file_runs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for rel, text in (("Makefile", MAKEFILE), ("justfile", JUSTFILE)):
        (tmp_path / rel).write_text(text, encoding="utf-8")
        assert command_nodes.read(rel, text)[0]
    assert not (tmp_path / "mark").exists()


def test_a_package_json_gives_its_top_level_scripts_run_by_the_manager_given():
    nodes = by_name("web/package.json", PACKAGE, npm="pnpm")
    assert list(nodes) == ["dev", "test"]  # a script is a string; `config.scripts` is not the package's scripts
    assert nodes["dev"]["line"] == 4 and nodes["dev"]["root"] == "web"
    assert nodes["dev"]["call"] == ["pnpm", "run", "dev"] and nodes["dev"]["runs"] == [[4, "vite --port 3000"]]
    assert by_name("package.json", PACKAGE)["test"]["call"] == ["npm", "run", "test"]


def test_a_pyproject_gives_its_project_scripts():
    nodes = by_name("pyproject.toml", PYPROJECT)
    assert {name: (node["line"], node["call"], node["runs"]) for name, node in nodes.items()} == {
        "tool": (5, ["tool"], [[5, "tool.cli:main"]]),
        "tool-admin": (6, ["tool-admin"], [[6, "tool.admin:main"]])}  # the key unquoted by tomllib
    # an inline table and a dotted key have their lines too: a node's place is never without one
    for text in ('[project]\nname = "x"\nscripts = { tool = "tool.cli:main" }\n',
                 '[project]\nname = "x"\nscripts.tool = "tool.cli:main"\n'):
        assert by_name("pyproject.toml", text)["tool"]["runs"] == [[3, "tool.cli:main"]]


def test_a_mise_file_gives_its_tasks_in_both_forms():
    nodes = by_name("mise.toml", MISE)
    assert list(nodes) == ["lint", "lint:fix"]
    assert nodes["lint"]["line"] == 5 and nodes["lint"]["runs"] == [[5, "ruff check"]]
    fix = nodes["lint:fix"]
    assert fix["id"] == "mise.toml:lint:fix" and fix["call"] == ["mise", "run", "lint:fix"] and fix["line"] == 7
    assert fix["runs"] == [[10, "ruff check --fix"], [10, "ruff format"]]
    assert fix["needs"] == ["lint"] and fix["dir"] == "api" and "dir" not in nodes["lint"]
    dotted = by_name("mise.toml", '[tasks]\nbuild.run = "cargo build"\nlint = { run = "ruff" }\n')
    assert {name: (node["line"], node["runs"]) for name, node in dotted.items()} == {
        "build": (2, [[2, "cargo build"]]), "lint": (3, [[3, "ruff"]])}


def test_a_taskfile_gives_its_tasks_in_every_form():
    nodes = by_name("Taskfile.yml", TASKFILE)
    assert list(nodes) == ["build", "gen", "lint"]
    build = nodes["build"]
    assert build["line"] == 3 and build["call"] == ["task", "build"] and build["dir"] == "web"
    assert build["runs"] == [[7, "go build ./..."], [8, "echo {{.NAME}}"], [9, "task: gen"]]
    assert build["needs"] == ["gen", "lint"] and build["open"] == ["{{…}}"]
    assert nodes["gen"]["runs"] == [[10, "go generate ./..."]] and nodes["lint"]["runs"] == [[12, "golangci-lint run"]]


def test_a_tox_file_gives_the_environments_that_have_commands():
    nodes = by_name("tox.ini", TOX)
    assert list(nodes) == ["testenv", "docs"]
    assert nodes["testenv"]["call"] == ["tox"] and nodes["testenv"]["line"] == 4
    assert nodes["testenv"]["runs"] == [[4, "pytest {posargs}"], [4, "python -m doctest README.rst"]]
    assert nodes["testenv"]["open"] == ["{…}"]
    assert nodes["docs"]["call"] == ["tox", "-e", "docs"] and nodes["docs"]["line"] == 10
    assert nodes["docs"]["runs"] == [[10, "sphinx-build docs out"]] and nodes["docs"]["open"] == []


def test_a_compose_file_gives_its_services_with_the_file_named_unless_compose_finds_it():
    nodes = by_name("deploy/compose.dev.yaml", COMPOSE)
    api, db = nodes["api"], nodes["db"]
    assert api["line"] == 6 and api["root"] == "deploy"
    assert api["call"] == ["docker", "compose", "-f", "compose.dev.yaml", "up", "api"]
    assert api["runs"] == [[8, 'build: {"context":"./api","dockerfile":"${API_DOCKERFILE}"}'],
                           [11, 'command: ["npm","start"]'],
                           [2, "image: node:22"],  # merged from the anchor: the line it is written on
                           [12, 'ports: ["8080:80"]'],
                           [14, "environment: PORT KEY"]]  # the names only, the service's own list
    assert api["needs"] == ["db"] and api["open"] == ["${…}"]
    assert db["runs"] == [[23, "entrypoint: docker-entrypoint.sh postgres"], [21, "image: postgres:16"],
                          [24, 'env_file: [".env",{"path":"extra.env","required":"false"}]'],  # the files it reads
                          [22, 'profiles: ["data"]']] and db["open"] == []
    assert by_name("compose.yaml", COMPOSE)["db"]["call"] == ["docker", "compose", "up", "db"]


def test_a_mise_configuration_in_a_subfolder_runs_its_tasks_in_the_folder_mise_reads_it_from():
    """mise reads `.config/mise/config.toml` and `mise/config.toml` of a folder as its own (mise.jdx.dev's
    configuration): their tasks run there, and another `config.toml` is no mise file."""
    text = '[tasks.serve]\nrun = "python3 -m http.server"\n'
    for rel, root in ((".config/mise/config.toml", "."), ("svc/mise/config.toml", "svc"),
                      ("svc/.config/mise.toml", "svc"), ("svc/mise.toml", "svc"), ("svc/.mise/config.toml", "svc"),
                      ("svc/.config/mise/mise.toml", "svc")):
        [node] = command_nodes.read(rel, text)[0]
        assert (node["id"], node["root"], node["call"], node["line"]) == (
            f"{rel}:serve", root, ["mise", "run", "serve"], 1), rel
        assert command_nodes.folder(rel) == root
    assert command_nodes.reader("conf/config.toml") is None and command_nodes.reader("mise/other.toml") is None
    assert command_nodes.reader("mise.local.toml") is None
    assert command_nodes.folder("svc/Makefile") == "svc" and command_nodes.folder("justfile") == "."


def test_a_justfile_s_imports_are_the_files_it_names_from_its_folder():
    text = "import 'extra.just'\nimport? \"../shared/ci.just\"\nimport '~/global.just'\nmod widget\nmain:\n    echo\n"
    assert command_nodes.just_imports("app/justfile", text) == ["app/extra.just", "shared/ci.just"]


def test_every_file_name_task_reads_is_a_taskfile_listed_by_task():
    """Task's supported names (lower case, `.dist`) give the same tasks and a `task --list-all` in their folder."""
    from types import SimpleNamespace
    from daodan.core.premap import task_commands
    for name in command_nodes.TASKFILES:
        assert list(by_name(name, TASKFILE)) == ["build", "gen", "lint"], name
    files = ["api/taskfile.dist.yaml", "Taskfile.yml", "docs/notes.yml"]
    context = SimpleNamespace(inventory=SimpleNamespace(files=files, headers=dict.fromkeys(files, {})))
    assert [(one["cwd"], one["argv"][:3]) for one in task_commands.task.commands(context)] == [
        (".", ["task", "--taskfile", "Taskfile.yml"]), ("api", ["task", "--taskfile", "taskfile.dist.yaml"])]


def test_a_recipe_the_just_dump_flattens_is_cited_in_the_file_its_justfile_imports():
    """Just's dump gives an imported recipe the importing module's source: the static reader finds it in the files
    the justfile imports, breadth first, and no `command_origin_missing` is left."""
    from daodan.core.premap import task_commands
    texts = {"justfile": "import 'tools/extra.just'\nmain: help\n    echo main\n",
             "tools/extra.just": "import 'deep.just'\n\nhelp:\n    echo help\n",
             "tools/deep.just": "lint:\n    echo lint\n"}

    class Inventory:
        headers = dict.fromkeys(texts, {})

        @staticmethod
        def text(rel):
            return texts[rel]

    recipe = lambda name, deps=(): {"name": name, "namepath": name, "dependencies": [{"recipe": d} for d in deps],
                                     "parameters": []}
    dump = {"source": "/work/justfile", "module_path": "", "modules": {},
            "recipes": {"main": recipe("main", ["help"]), "help": recipe("help"), "lint": recipe("lint")}}
    nodes, gaps = task_commands.just._nodes(Inventory(), "justfile", json.dumps(dump))
    placed = {node["name"]: (node["id"], node["file"], node["line"], node["call"]) for node in nodes}
    assert placed == {"main": ("justfile:main", "justfile", 2, ["just", "main"]),
                      "help": ("justfile:help", "tools/extra.just", 3, ["just", "help"]),
                      "lint": ("justfile:lint", "tools/deep.just", 1, ["just", "lint"])}
    assert gaps == []


def test_mise_s_one_listing_of_a_folder_is_one_listing_per_configuration_that_declares_tasks():
    """`mise tasks ls` in a folder lists the tasks of all its configurations at once: each configuration is its own
    listing, as the static reader reads it, so no task is listed twice; a file-task stays with the first one."""
    from types import SimpleNamespace

    from daodan.core.premap import task_commands
    texts = {"mise.toml": '[tasks.build]\nrun = "zig build"\n',
             ".config/mise/config.toml": '[tasks.serve]\nrun = "python3 -m http.server"\n',
             "mise-tasks/lint": "#!/bin/sh\necho lint\n"}

    class Inventory:
        files = list(texts)
        headers = dict.fromkeys(texts, {})

        @staticmethod
        def text(rel):
            return texts[rel]

    listed = [{"name": "build", "source": "/work/mise.toml"},
              {"name": "serve", "source": "/work/.config/mise/config.toml"},
              {"name": "lint", "source": "/work/mise-tasks/lint"}]
    [command] = task_commands.mise.commands(SimpleNamespace(inventory=Inventory()))
    read = task_commands.mise.read(SimpleNamespace(inventory=Inventory()), [command],
                                   [{"returncode": 0, "stdout": json.dumps(listed)}])
    assert {one["path"]: [(n["id"], n["file"], n["call"]) for n in one["nodes"]]
            for one in read["facts"]["command_files"]} == {
        "mise.toml": [("mise.toml:build", "mise.toml", ["mise", "run", "build"]),
                      ("mise.toml:lint", "mise-tasks/lint", ["mise", "run", "lint"])],
        ".config/mise/config.toml": [(".config/mise/config.toml:serve", ".config/mise/config.toml",
                                      ["mise", "run", "serve"])]}


RUN_SH = """#!/bin/bash
set -e

cleanup() {
	kill -SIGTERM -$$
}
trap cleanup SIGINT SIGTERM

# Run the database migrations
./manage.py migrate
if [ ! -z $SMTPD_PORT ]; then
	./manage.py smtpd --port $SMTPD_PORT &
fi
gunicorn hc.wsgi:application \\
  --workers $(nproc) &
wait -n
"""


def test_a_shell_script_is_one_node_with_the_lines_that_run_when_it_starts():
    """healthchecks' `docker/run.sh`: the launch file is a command, `bash <path>` in the project's folder, and its
    lines are those outside a function, a command inside another's substitution left to the outer one."""
    [node], variables, gaps = command_nodes.read("docker/run.sh", RUN_SH)
    assert (variables, gaps) == ({}, [])
    assert {key: node[key] for key in ("id", "by", "file", "line", "name", "params", "root", "call", "script")} == {
        "id": "docker/run.sh:run.sh", "by": "static", "file": "docker/run.sh", "line": 1, "name": "run.sh",
        "params": ["args"], "root": ".", "call": ["bash", "docker/run.sh"], "script": True}
    assert node["runs"] == [[2, "set -e"], [7, "trap cleanup SIGINT SIGTERM"], [10, "./manage.py migrate"],
                            [12, "./manage.py smtpd --port $SMTPD_PORT &"],
                            [14, "gunicorn hc.wsgi:application --workers $(nproc) &"], [16, "wait -n"]]
    assert command_nodes.reader("tools/build.bash") and command_nodes.reader("run.sh")
    # not read, each with its cause in the module's docstring: Windows' launch files, a script with no suffix
    assert not any(map(command_nodes.reader, ("start.bat", "run.cmd", "build.ps1", "docker/s6/run", "index.js")))
    assert command_nodes.read("empty.sh", "# nothing\n")[0][0]["runs"] == []


MANAGE_PY = """#!/usr/bin/env python
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hc.settings")


if __name__ == "__main__":
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)
"""


def test_a_python_file_is_a_node_where_python_runs_it_as_a_program():
    """healthchecks' `manage.py` and normcap's `normcap/__main__.py`: `python <file>` in its folder for a top-level
    `if __name__ == "__main__":`, `python -m <package>` beside the package for a `__main__.py`."""
    [node], _, gaps = command_nodes.read("src/manage.py", MANAGE_PY)
    assert not gaps and (node["id"], node["root"], node["call"], node["params"], node["line"], node["script"]) == (
        "src/manage.py:manage.py", "src", ["python", "manage.py"], ["args"], 10, True)
    assert node["runs"] == [[11, "from django.core.management import execute_from_command_line"],
                            [13, "execute_from_command_line(sys.argv)"]]
    for text in ("if '__main__' == __name__: main()\n", 'import sys\nif __name__ == "__main__":\n    sys.exit(1)\n'):
        assert command_nodes.read("tool.py", text)[0][0]["call"] == ["python", "tool.py"]
    # no program: the name is not compared, the comparison is not at the top level, or it is another one
    for text in ("x = 1\n", 'NAME = "__main__"\n', 'def f():\n    if __name__ == "__main__":\n        pass\n',
                 'if __name__ != "__main__":\n    pass\n', 'if __name__ == "__mp_main__":\n    pass\n'):
        assert command_nodes.read("lib.py", text) == ([], {}, []), text
    package = {path: command_nodes.read(path, "from .app import run\nrun()\n")[0][0] for path in (
        "normcap/__main__.py", "src/semver/__main__.py", "__main__.py")}
    assert [(node["root"], node["call"], node["line"], node["runs"]) for node in package.values()] == [
        (".", ["python", "-m", "normcap"], 1, []), ("src", ["python", "-m", "semver"], 1, []),
        (".", ["python", "."], 1, [])]


def test_a_file_of_no_format_has_no_reader_and_one_its_parser_refuses_is_a_gap():
    assert command_nodes.reader("docs/README.md") is None and command_nodes.read("README.md", "x") == ([], {}, [])
    assert command_nodes.reader("src/GNUmakefile") and command_nodes.reader(".justfile")
    assert command_nodes.reader("docker-compose.override.yml") and command_nodes.reader(".mise.toml")
    for rel, text in (("pyproject.toml", "[project\n"), ("mise.toml", "= 1\n"), ("compose.yaml", "services: [\n"),
                      ("Taskfile.yaml", "tasks: {\n"), ("tox.ini", "no section\n")):
        nodes, variables, gaps = command_nodes.read(rel, text)
        assert (nodes, variables, len(gaps)) == ([], {}, 1), rel
    # a YAML alias inside its own value, or the same list many times over: not followed, a gap
    wide = "x-a: &a [x, x]\nx-b: &b [*a, *a]\nservices:\n  web:\n    command: [*b, *b]\n"
    for rel, text in (("compose.yaml", "services:\n  web:\n    command: &a [x, *a]\n"), ("compose.yaml", wide),
                      ("Taskfile.yml", "tasks:\n  a:\n    cmds: &c\n      - *c\n")):
        nodes, _, gaps = command_nodes.read(rel, text)
        assert not nodes and len(gaps) == 1 and "alias" in gaps[0], rel
    shared = "x-c: &c [npm, start]\nservices:\n  a:\n    command: *c\n  b:\n    command: *c\n"
    assert [node["runs"] for node in command_nodes.read("compose.yaml", shared)[0]] == [
        [[4, 'command: ["npm","start"]']], [[6, 'command: ["npm","start"]']]]  # an alias once a value is read
    assert command_nodes.read("package.json", '{"scripts": {"a": "b"')[2] == ["syntax error: line 1"]
