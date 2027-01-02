"""Dev Container configurations: inventory, pre-map starts, command nodes, ports and the host they never touch."""
from __future__ import annotations

import ast
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from daodan.core import (dynamic, ecosystems, engine_pass, languages, module_derive, modules, premap, preparation,
                         snapshot)
from daodan.core.delegated_tasks import commands as commands_task, module_commands
from daodan.core.dynamic import app, python as python_observer, runner as dynamic_runner
from daodan.core.paths import is_dev_container_config
from daodan.core.premap import command_nodes, compose, devcontainer, dockerfile
from daodan.core.snapshot_store import open_snapshot
from daodan.formats import catalog as format_catalog, register as file_formats
from daodan.security.coverage import coverage_gaps

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ".devcontainer/devcontainer.json"
PYPROJECT = '[project]\nname = "shop"\nversion = "0.1.0"\n'
# The form the format's documentation shows: comments and trailing commas (containers.dev), Symfony's commands.
DOCUMENTED = """{
    // PHP and the Symfony CLI
    "features": {
        "ghcr.io/shyim/devcontainers-features/symfony-cli:0": {},
        /* the version
           the project tests */
        "ghcr.io/devcontainers/features/php:1": {"version": "8.4"},
    },

    "postCreateCommand": ["composer", "install"],

    // the site
    "postStartCommand": "symfony server:start",
    "containerEnv": {"TRUSTED_PROXIES": "127.0.0.1",},
}
"""
# symfony/demo at f42980c6, the commit of `examples/symfony-demo` (MIT)
SYMFONY_DEMO = """{
  "image": "mcr.microsoft.com/devcontainers/base:ubuntu",
  "features": {
    "ghcr.io/shyim/devcontainers-features/symfony-cli:0": {},
    "ghcr.io/shyim/devcontainers-features/php:0": {
      "version": "8.4"
    }
  },
  "updateContentCommand": {
    "composer install": ["composer", "install"]
  },
  "postAttachCommand": {
    "server": "symfony server:start",
    "sass build": ["symfony", "console", "sass:build", "-w"]
  },
  "containerEnv": {
    "SYMFONY_TRUSTED_PROXIES": "127.0.0.1",
    "SYMFONY_TRUSTED_HEADERS": "x-forwarded-for,x-forwarded-host,x-forwarded-proto,x-forwarded-port"
  }
}
"""


def _write(root: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    return root


def _git(project: Path, *argv: str) -> None:
    subprocess.run(["git", "-C", str(project), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                    "-c", "commit.gpgsign=false", *argv], check=True)


def _record(tmp_path: Path, files: dict[str, str]) -> dict:
    project = _write(tmp_path / "project", files)
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest)


def _own(record: dict, facet: str) -> list[dict]:
    return [row for row in record.get(facet, ()) if any(source.startswith("devcontainer@") for source in row["sources"])]


def _starts(tmp_path: Path, config: dict | str, files: dict[str, str] | None = None) -> list[tuple]:
    text = config if isinstance(config, str) else json.dumps(config, indent=1)
    record = _record(tmp_path, {"pyproject.toml": PYPROJECT, CONFIG: text, **(files or {})})
    return [(start["runner"], start["argv"], start["port"]) for start in _own(record, "starts")]


# ------------------------------------------------------------------ inventory

@pytest.mark.parametrize("with_git", [False, True], ids=["without-git", "with-git"])
def test_the_three_places_of_the_specification_are_in_the_snapshot_with_and_without_git(tmp_path, with_git):
    assert format_catalog.check(supported=languages.SUPPORTED_LANGUAGES) == []
    assert ".devcontainer" in file_formats.READ_DOT_DIRECTORIES
    served = '{"postStartCommand": "uvicorn app:app"}\n'
    expected = {CONFIG, ".devcontainer/api/devcontainer.json", "site/.devcontainer.json"}
    project = _write(tmp_path / "project", {
        "pyproject.toml": PYPROJECT, "app.py": "app = None\n",
        **{rel: served for rel in expected},
        ".devcontainer/api/settings.json": served,
        "node_modules/pkg/.devcontainer/devcontainer.json": served,
        "vendor/lib/.devcontainer/devcontainer.json": served,
        "{{cookiecutter.slug}}/.devcontainer/devcontainer.json": served,
        **({".gitignore": "ignored/\n"} if with_git else {})})
    if with_git:
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        _git(project, "add", "-f", ".")
        _git(project, "commit", "-q", "-m", "init")
        _write(project, {"ignored/.devcontainer/devcontainer.json": served})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)
    record = premap.write(manifest)

    with open_snapshot(manifest) as store:
        inventory = dict(store.iter_inventory())
    assert expected <= set(inventory)
    assert "ignored/.devcontainer/devcontainer.json" not in inventory
    # only the three places are configurations; a template, a vendored project and another JSON file are none
    assert {start["declared_in"] for start in _own(record, "starts")} == {f"{rel}:1" for rel in expected}
    assert {start["root"] for start in _own(record, "starts")} == {".", "site"}

    import sqlite3
    with sqlite3.connect(manifest) as connection:
        assert not {"JSON", "JSON with Comments"} & set(engine_pass.no_analyzer(connection))
    evidence = {rel for files in commands_task.given(manifest)["evidence"].values() for rel in files}
    assert expected <= evidence


@pytest.mark.parametrize(("rel", "folder"), [
    (".devcontainer.json", "."), (CONFIG, "."), (".devcontainer/api/devcontainer.json", "."),
    ("web/.devcontainer/devcontainer.json", "web"), ("web/.devcontainer.json", "web"),
    ("devcontainer.json", None), (".devcontainer/a/b/devcontainer.json", None), (".devcontainer/settings.json", None),
    (".devcontainer/.devcontainer.json", None)])
def test_a_configuration_is_for_the_folder_that_holds_it(rel, folder):
    assert is_dev_container_config(rel) is (folder is not None)
    assert (command_nodes.reader(rel) is not None) is (folder is not None)
    if folder is not None:
        assert devcontainer.base(rel) == command_nodes.folder(rel) == folder


# ------------------------------------------------------------------ Symfony Demo

def test_the_documented_form_separates_the_installation_from_the_server(tmp_path):
    record = _record(tmp_path, {"composer.json": '{"name": "symfony/demo"}\n', CONFIG: DOCUMENTED})
    [start] = _own(record, "starts")
    assert {key: start[key] for key in ("root", "mode", "runner", "argv", "declared_in", "port", "needs_build")} == {
        "root": ".", "mode": "dev", "runner": "symfony", "argv": ["symfony", "server:start"],
        "declared_in": f"{CONFIG}:13", "port": None, "needs_build": False}
    assert not _own(record, "prepares") and not _own(record, "tests")
    assert not [gap for gap in record["gaps"] if gap.get("path") == CONFIG]

    nodes, variables, gaps = command_nodes.read(CONFIG, DOCUMENTED)
    assert variables == {} and gaps == []
    held = {node["name"]: node for node in nodes}
    assert list(held) == ["devcontainer", "postCreateCommand", "postStartCommand"]
    assert (held["postCreateCommand"]["line"], held["postCreateCommand"]["call"]) == (10, ["composer", "install"])
    assert (held["postStartCommand"]["line"], held["postStartCommand"]["call"]) == (13, ["symfony", "server:start"])
    assert held["postStartCommand"]["needs"] == ["postCreateCommand"]
    assert {node["root"] for node in nodes} == {"."}
    # the container: each Feature on its line, an environment by its names alone
    runs = dict(map(tuple, held["devcontainer"]["runs"]))
    assert runs[7] == 'features: ghcr.io/devcontainers/features/php:1 {"version": "8.4"}'
    assert runs[14] == "containerEnv: TRUSTED_PROXIES" and "127.0.0.1" not in json.dumps(nodes)


def test_symfony_demo_starts_its_server_and_leaves_the_asset_watcher_a_node(tmp_path):
    record = _record(tmp_path, {"composer.json": '{"name": "symfony/demo"}\n', "pyproject.toml": PYPROJECT,
                                CONFIG: SYMFONY_DEMO})
    [start] = _own(record, "starts")
    assert (start["argv"], start["declared_in"], start["port"]) == (["symfony", "server:start"], f"{CONFIG}:13", None)
    assert dynamic_runner.family(start, record) is None  # a Python project beside it does not make it Python's
    assert [gap["runner"] for gap in app.plan(record)["gaps"] if gap["kind"] == "start_runner_not_supported"] == ["symfony"]

    nodes, _, gaps = command_nodes.read(CONFIG, SYMFONY_DEMO)
    assert gaps == [] and [(node["name"], node["line"], node["needs"]) for node in nodes[1:]] == [
        ("updateContentCommand.composer install", 10, []),
        ("postAttachCommand.server", 13, ["updateContentCommand.composer install"]),
        ("postAttachCommand.sass build", 14, ["updateContentCommand.composer install"])]
    assert nodes[2]["id"] == f"{CONFIG}:postAttachCommand.server"

    packages = {(row["ecosystem"], row["name"], row.get("version"), row["declared_in"]) for row in _own(record, "packages")}
    assert packages == {
        ("docker", "mcr.microsoft.com/devcontainers/base", None, f"{CONFIG}#L2"),
        ("devcontainer-feature", "ghcr.io/shyim/devcontainers-features/symfony-cli", "0", f"{CONFIG}#L4"),
        ("devcontainer-feature", "ghcr.io/shyim/devcontainers-features/php", "0", f"{CONFIG}#L5")}


def test_the_commands_reach_the_module_s_unit(tmp_path):
    project = _write(tmp_path / "project", {"pyproject.toml": PYPROJECT, "app.py": "app = None\n", CONFIG: json.dumps(
        {"postCreateCommand": "pip install -e .", "postStartCommand": "uvicorn app:app --port 8001"}, indent=1)})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)
    graph = modules.load_graph(modules.graph_name(manifest))
    record = premap.write(manifest)
    with module_commands.prepared(manifest, graph=graph, premap_record=record, include_system=True) as (given, _):
        unit = next(iter(given["modules"].values()))
        assert {f"{CONFIG}:postCreateCommand", f"{CONFIG}:postStartCommand"} <= set(unit["nodes"])
        assert [(fact["declared_in"], fact["port"]) for fact in unit["found"].values() if fact["kind"] == "starts"] == [
            (f"{CONFIG}:3", 8001)]


# ------------------------------------------------------------------ lifecycle

def test_the_setup_properties_run_in_the_specification_s_order_and_start_nothing(tmp_path):
    config = {"initializeCommand": "npm run dev",
              "postCreateCommand": {"db": "python manage.py migrate", "js": ["npm", "ci"]},
              "onCreateCommand": "uvicorn app:app", "updateContentCommand": ["flask", "run"],
              "postStartCommand": "git fetch", "forwardPorts": [3000]}
    assert _starts(tmp_path, config) == []
    nodes, _, gaps = command_nodes.read(CONFIG, json.dumps(config, indent=1))
    held = {node["name"]: node for node in nodes}
    assert gaps == [] and {name: node["needs"] for name, node in held.items() if name != "devcontainer"} == {
        "initializeCommand": [], "onCreateCommand": [], "updateContentCommand": ["onCreateCommand"],
        "postCreateCommand.db": ["updateContentCommand"], "postCreateCommand.js": ["updateContentCommand"],
        "postStartCommand": ["postCreateCommand.db", "postCreateCommand.js"]}
    assert held["initializeCommand"]["description"] == devcontainer.ON_HOST
    assert not any("description" in node for name, node in held.items() if name != "initializeCommand")


@pytest.mark.parametrize("command", [
    "echo ready", "git config --global --add safe.directory .", "mkdir -p tmp && chmod 777 tmp", "composer install",
    "npm ci", "npm install", "yarn", "pnpm install", "python manage.py migrate", "php artisan migrate", "pytest -q",
    "npm test", "eslint .", "tsc --watch", "vite build --watch", "webpack --watch", "tailwindcss -i a.css -o b.css --watch",
    "symfony console sass:build -w", "flask --help", "uvicorn --version", "next build", "docker compose up -d db",
    "bash .devcontainer/start.sh", "node server.js", "python app.py", "python -c 'import app'", "sleep infinity"])
def test_a_command_that_does_not_serve_is_no_start(tmp_path, command):
    assert _starts(tmp_path, {"postStartCommand": command}) == []


@pytest.mark.parametrize(("command", "runner", "argv", "port"), [
    ("symfony serve", "symfony", ["symfony", "serve"], None),
    ("npm run dev", "npm", ["npm", "run", "dev"], None),
    ("python manage.py runserver 0.0.0.0:8000", "python", ["python", "manage.py", "runserver", "0.0.0.0:8000"], 8000),
    ("python -m http.server 9000", "python", ["python", "-m", "http.server", "9000"], 9000),
    ("flask --app shop run --port=5001", "flask", ["flask", "--app", "shop", "run", "--port=5001"], 5001),
    ("bundle exec rails s -p 3000", "bundle", ["bundle", "exec", "rails", "s", "-p", "3000"], 3000),
    ("php -S localhost:8080 -t public", "php", ["php", "-S", "localhost:8080", "-t", "public"], 8080),
    ("php artisan serve --port 8081", "php", ["php", "artisan", "serve", "--port", "8081"], 8081),
    ("npx vite --port 5173", "npx", ["npx", "vite", "--port", "5173"], 5173),
    ("PORT=4000 next dev", "next", ["env", "PORT=4000", "next", "dev"], 4000),
    (["uvicorn", "app:app", "--port", "8002"], "uvicorn", ["uvicorn", "app:app", "--port", "8002"], 8002),
    # the server is the first command that serves, wherever it stands, and runs in the foreground
    ("npm ci && uvicorn app:app --port 8003; echo ready", "uvicorn",
     ["sh", "-c", "npm ci && uvicorn app:app --port 8003; echo ready"], 8003),
    ("nohup uvicorn app:app --port 8004 > /tmp/log 2>&1 &", "uvicorn",
     ["sh", "-c", "nohup uvicorn app:app --port 8004 > /tmp/log 2>&1 & wait"], 8004),
    ('bash -c "npm ci && flask run -p 8005"', "flask", ["sh", "-c", 'bash -c "npm ci && flask run -p 8005"'], 8005),
    ("uvicorn app:app --port 8006 & echo started", "uvicorn",
     ["sh", "-c", "uvicorn app:app --port 8006 & echo started\nwait"], 8006),
    ("npm ci\nuvicorn app:app --port 8007", "uvicorn", ["sh", "-c", "npm ci\nuvicorn app:app --port 8007"], 8007),
    (["bash", "-c", "npm ci\nflask run -p 8008"], "flask", ["bash", "-c", "npm ci\nflask run -p 8008"], 8008),
    ("hugo serve -D", "hugo", ["hugo", "serve", "-D"], None),
    ("yarn vite --port 5174", "yarn", ["yarn", "vite", "--port", "5174"], 5174),
    ("uv run --env-file .env fastapi dev --port 8009", "uv",
     ["uv", "run", "--env-file", ".env", "fastapi", "dev", "--port", "8009"], 8009),
    ("python -m http.server --directory site 8010", "python",
     ["python", "-m", "http.server", "--directory", "site", "8010"], 8010),
    ("streamlit run app.py --server.port 8502", "streamlit", ["streamlit", "run", "app.py", "--server.port", "8502"], 8502),
    ("mkdocs serve -a 0.0.0.0:8011", "mkdocs", ["mkdocs", "serve", "-a", "0.0.0.0:8011"], 8011),
    ("npx serve -l 8012", "npx", ["npx", "serve", "-l", "8012"], 8012),
    ("yarn run vite --port 5176", "yarn", ["yarn", "run", "vite", "--port", "5176"], 5176),
    ("bun dev", "bun", ["bun", "dev"], None),
    ("uvicorn app:app --port 8014 & wait", "uvicorn", ["sh", "-c", "uvicorn app:app --port 8014 & wait"], 8014),
    ("bash -c 'npm run dev & wait'", "npm", ["sh", "-c", "bash -c 'npm run dev & wait'"], None),
    (["bash", "-c", "flask run -p 8015 & uvicorn app:app --port 8016"], "uvicorn",
     ["bash", "-c", "flask run -p 8015 & uvicorn app:app --port 8016"], 8016),
    ("bundle exec puma -b tcp://0.0.0.0:8013", "bundle", ["bundle", "exec", "puma", "-b", "tcp://0.0.0.0:8013"], 8013)])
def test_a_command_that_serves_is_a_start_with_the_port_it_states(tmp_path, command, runner, argv, port):
    assert _starts(tmp_path, {"postStartCommand": command}) == [(runner, argv, port)]


@pytest.mark.parametrize("command", ["nohup bash -c 'npm run dev &'", "(npm run dev &)", ["bash", "-c", "npm run dev &"],
                                     "symfony server:start -d", "gunicorn app:app --daemon", "bin/rails server -d"])
def test_a_server_a_nested_shell_leaves_in_the_background_is_a_gap(tmp_path, command):
    """That shell ends at once and the server with it, so the start would look like an application that exits."""
    record = _record(tmp_path, {CONFIG: json.dumps({"postStartCommand": command})})
    assert _own(record, "starts") == []
    [gap] = [gap for gap in record["gaps"] if gap.get("path") == CONFIG]
    assert gap["kind"] == "manifest_partial" and "background" in gap["detail"]


def test_a_list_is_the_program_s_arguments_as_they_are():
    said = ["git", "config", "core.pager", "", "a && b"]
    nodes, _, gaps = command_nodes.read(CONFIG, json.dumps({"postCreateCommand": said, "postStartCommand": "npm ci\nnpm test"}))
    assert gaps == [] and nodes[0]["call"] == said
    assert [text for _, text in nodes[1]["runs"]] == ["npm ci", "npm test"]


@pytest.mark.parametrize(("command", "said"), [
    ("API_KEY=s3cr3t npm run dev", 'API_KEY="$API_KEY" npm run dev'),
    ("cd web && env API_KEY=s3cr3t npm run dev", 'cd web && env API_KEY="$API_KEY" npm run dev'),
    (["env", "API_KEY=s3cr3t", "npm", "run", "dev"], 'env API_KEY="$API_KEY" npm run dev'),
    (["bash", "-c", "API_KEY=s3cr3t npm run dev"], "bash -c 'API_KEY=\"$API_KEY\" npm run dev'"),
    ({"web": "API_KEY=s3cr3t npm run dev"}, 'API_KEY="$API_KEY" npm run dev'),
    ("API_KEY=${localEnv:API_KEY:s3cr3t} npm run dev", 'API_KEY="$API_KEY" npm run dev')])  # the default is a value
def test_the_value_of_a_credential_is_left_to_the_person(tmp_path, command, said):
    """As in a Procfile (`procfile._private`). A list becomes a shell's text: nothing else gives the variable its value."""
    config = {"forwardPorts": [3000], "postCreateCommand": command, "postStartCommand": command}
    assert _starts(tmp_path, config) == [("npm", ["sh", "-c", said], 3000)]
    nodes, _, gaps = command_nodes.read(CONFIG, json.dumps(config))
    assert gaps == [] and "s3cr3t" not in json.dumps(nodes)
    assert [(node["call"], node["open"]) for node in nodes[1:]] == [(["sh", "-c", said], ["API_KEY"])] * 2


@pytest.mark.parametrize(("command", "argv"), [
    ("NODE_ENV=development npm run dev", ["env", "NODE_ENV=development", "npm", "run", "dev"]),
    (["env", "TOKEN_TTL=3600", "npm", "run", "dev"], ["env", "TOKEN_TTL=3600", "npm", "run", "dev"])])
def test_a_variable_that_is_no_credential_keeps_its_value(tmp_path, command, argv):
    assert _starts(tmp_path, {"postStartCommand": command}) == [("npm", argv, None)]


@pytest.mark.parametrize("command", ["API_KEY=${localEnv:SHOP_KEY} npm run seed",
                                     ["env", "API_KEY=${localEnv:SHOP_KEY}", "npm", "run", "seed"]])
def test_a_credential_taken_from_a_variable_stays_as_written(command):
    nodes, _, gaps = command_nodes.read(CONFIG, json.dumps({"postCreateCommand": command}))
    assert gaps == [] and [(node["call"], node["open"]) for node in nodes] == [
        (command if isinstance(command, list) else ["sh", "-c", command], ["${localEnv:SHOP_KEY}"])]


def test_parallel_commands_are_apart_and_only_the_server_starts(tmp_path):
    config = {"postStartCommand": {"web": "vite --port 5173", "types": "tsc --watch"}}
    assert _starts(tmp_path, config) == [("vite", ["vite", "--port", "5173"], 5173)]
    nodes, _, _ = command_nodes.read(CONFIG, json.dumps(config, indent=1))
    assert [(node["name"], node["line"]) for node in nodes] == [("postStartCommand.web", 3), ("postStartCommand.types", 4)]


def test_two_servers_on_one_line_are_one_start_and_a_gap(tmp_path):
    record = _record(tmp_path, {CONFIG: '{"postStartCommand": {"web": "vite", "api": "flask run"}, "forwardPorts": [5000]}'})
    # the port may be the second server's
    assert [(start["argv"], start["port"]) for start in _own(record, "starts")] == [(["vite"], None)]
    [gap] = [gap for gap in record["gaps"] if gap.get("path") == CONFIG]
    assert gap["kind"] == "manifest_partial" and "postStartCommand.api" in gap["detail"]


def test_a_package_script_is_followed_to_what_it_runs(tmp_path):
    package = json.dumps({"name": "shop", "scripts": {
        "dev": "nodemon server.js", "start": "tailwindcss --watch", "site": "vite --port 5174", "watch": "webpack --watch",
        "all": 'concurrently "npm:watch" "npm:site"'}})
    config = {"postStartCommand": {name: f"npm run {name}" for name in ("dev", "start", "site", "watch", "all", "gone")}}
    assert _starts(tmp_path, config, {"package.json": package}) == [
        ("npm", ["npm", "run", "dev"], None), ("npm", ["npm", "run", "site"], 5174), ("npm", ["npm", "run", "all"], 5174)]


def test_a_script_is_read_in_the_folder_the_command_enters_and_composer_s_too(tmp_path):
    config = {"postStartCommand": {"web": "cd web && npm run dev", "api": "composer run dev", "lint": "composer run lint"}}
    assert _starts(tmp_path, config, {
        "web/package.json": '{"name": "web", "scripts": {"dev": "vite --port 5175"}}',
        "composer.json": '{"name": "a/b", "scripts": {"dev": "@php artisan serve", "lint": "phpstan"}}'}) == [
        ("npm", ["sh", "-c", "cd web && npm run dev"], 5175), ("composer", ["composer", "run", "dev"], None)]


@pytest.mark.parametrize(("command", "port"), [
    ("npm ci && cd web && npm run dev", 5175), ("bash -c 'cd web && npm run dev'", 5175), ("(cd web); npm run dev", 4000),
    ("cd web && npm ci & npm run dev", 4000), ("npm run web", 5175), ("npm start", 5175), ("bun dev", 4000),
    ("cd $APP && npm run dev", None),  # the folder is computed: the script's name alone says that it starts
    ("npm run dev --workspace=web", None), ("npm run dev -w web", None), ("pnpm --filter web dev", None),
    ("yarn workspace web dev", None), ("npm run dev -- --port 5180", 5180)])
def test_the_script_is_the_one_of_the_folder_and_the_package_the_command_names(tmp_path, command, port):
    [start] = _starts(tmp_path, {"postStartCommand": command}, {
        "package.json": json.dumps({"name": "shop", "scripts": {
            "dev": "next dev -p 4000", "web": "cd web && npm run dev", "start": "cd web && npm start"}}),
        "web/package.json": '{"name": "web", "scripts": {"dev": "vite --port 5175", "start": "vite --port 5175"}}'})
    assert start[2] == port


@pytest.mark.parametrize("scripts", ["build", True, [None], None])
def test_scripts_of_another_type_lose_no_other_fact(tmp_path, scripts):
    record = _record(tmp_path, {"package.json": json.dumps({"name": "shop", "scripts": scripts}), CONFIG: json.dumps(
        {"image": "python:3.13", "postStartCommand": {"web": "npm start", "api": "flask run"}}, indent=1)})
    assert [start["runner"] for start in _own(record, "starts")] == ["flask"] and _own(record, "packages")


# ------------------------------------------------------------------ ports, variables, folder

@pytest.mark.parametrize(("stated", "port"), [
    ({}, None),
    ({"forwardPorts": [8000]}, 8000),
    ({"forwardPorts": ["localhost:8000"], "appPort": "8080:8000"}, 8000),
    ({"forwardPorts": [8000, "db:5432"]}, 8000),
    ({"portsAttributes": {"8000": {"label": "Site"}}}, 8000),
    ({"forwardPorts": [8000, 5432]}, None),  # the file does not say which is the server's
    ({"forwardPorts": [8000], "appPort": 5432}, None),
    ({"forwardPorts": ["db:5432"]}, None),
    ({"forwardPorts": [0, 70000, True, "x"]}, None),
    ({"portsAttributes": {"8000": {}, "5432": {}}}, None),
    ({"portsAttributes": {"8000-8010": {}}}, None),
    ({"dockerComposeFile": "compose.yml", "service": "app", "forwardPorts": [5432]}, None)])  # maybe the database's
def test_the_one_port_the_file_declares_is_the_server_s(tmp_path, stated, port):
    assert _starts(tmp_path, {"postStartCommand": "symfony serve", **stated}) == [("symfony", ["symfony", "serve"], port)]


def test_a_declared_port_starts_nothing_and_never_replaces_the_command_s(tmp_path):
    for index, (config, ports) in enumerate([
            ({"forwardPorts": [3000], "appPort": [3000]}, []),
            ({"forwardPorts": [3000], "postStartCommand": "uvicorn app:app --port 8000"}, [8000]),
            ({"forwardPorts": [3000], "postStartCommand": "uvicorn app:app --port $WEB_PORT"}, [None]),
            ({"forwardPorts": [3000], "postStartCommand": "npm run dev -- --port $WEB_PORT"}, [None]),
            ({"forwardPorts": [3000], "postStartCommand": "PORT=$WEB_PORT next dev"}, [None]),
            ({"forwardPorts": [3000], "postStartCommand": "flask run & next dev"}, [None]),
            ({"forwardPorts": [3000], "postStartCommand": {"a": "vite", "b": "flask run"}}, [None, None]),
            ({"forwardPorts": [3000], "postStartCommand": {"a": "vite", "b": "flask run -p ${localEnv:API}"}}, [None])]):
        assert [port for _, _, port in _starts(tmp_path / str(index), config)] == ports


def test_a_literal_port_variable_of_the_container_reaches_the_command_that_names_it(tmp_path):
    served = "uvicorn app:app --port $PORT"
    for index, (config, start) in enumerate([
            ({"containerEnv": {"PORT": "8000", "KEY": "private"}, "postStartCommand": served},
             ("uvicorn", ["env", "PORT=8000", "sh", "-c", served], 8000)),
            ({"containerEnv": {"PORT": "8000"}, "postStartCommand": ["sh", "-c", served]},
             ("uvicorn", ["env", "PORT=8000", "sh", "-c", served], 8000)),
            ({"containerEnv": {"PORT": "9" * 5000}, "postStartCommand": served}, ("uvicorn", ["sh", "-c", served], None)),
            ({"containerEnv": {"PORT": "8000"}, "remoteEnv": {"PORT": "9000"}, "postStartCommand": served},
             ("uvicorn", ["env", "PORT=9000", "sh", "-c", served], 9000)),
            ({"containerEnv": {"PORT": "${localEnv:PORT}"}, "postStartCommand": served},
             ("uvicorn", ["sh", "-c", served], None)),
            ({"containerEnv": {"PORT": "8000"}, "postStartCommand": "symfony serve"},
             ("symfony", ["symfony", "serve"], None))]):
        assert _starts(tmp_path / str(index), config) == [start]


def test_a_variable_only_the_official_tool_replaces_is_open_and_its_server_no_start(tmp_path):
    config = {"containerEnv": {"HOME_DIR": "${localEnv:HOME:private}"},  # the default is a value: its name alone
              "postCreateCommand": "ls ${containerWorkspaceFolder} $CACHE",
              "postStartCommand": {"web": "uvicorn app:app --port ${localEnv:WEB:8000}", "dirs": ["ls", "${containerEnv:DIR}"]}}
    record = _record(tmp_path, {CONFIG: json.dumps(config, indent=1)})
    assert _own(record, "starts") == []
    [gap] = [gap for gap in record["gaps"] if gap.get("path") == CONFIG]
    assert gap["kind"] == "manifest_partial" and "${localEnv:WEB:8000}" in gap["detail"] and gap["remedy"]
    nodes, _, gaps = command_nodes.read(CONFIG, json.dumps(config, indent=1))
    assert gaps == [] and {node["name"]: node["open"] for node in nodes} == {
        "devcontainer": ["${localEnv:HOME}"], "postCreateCommand": ["${containerWorkspaceFolder}", "CACHE"],
        "postStartCommand.web": ["${localEnv:WEB:8000}"], "postStartCommand.dirs": ["${containerEnv:DIR}"]}
    assert nodes[2]["call"] == ["sh", "-c", "uvicorn app:app --port ${localEnv:WEB:8000}"]


@pytest.mark.parametrize(("stated", "root"), [
    ({}, "."), ({"workspaceFolder": "/workspaces/shop"}, "."), ({"workspaceFolder": "/workspaces/shop/api"}, "api"),
    ({"workspaceFolder": "/workspaces/${localWorkspaceFolderBasename}/api"}, "api"),
    ({"workspaceFolder": "/src/api", "workspaceMount": "source=${localWorkspaceFolder},target=/src,type=bind"}, "api"),
    ({"workspaceFolder": "/src/api", "workspaceMount": "source=/elsewhere,target=/src,type=bind"}, "."),
    ({"workspaceFolder": "/src", "workspaceMount": "source=${localWorkspaceFolder}/api,target=/src,type=bind"}, "api"),
    ({"workspaceFolder": "/src", "workspaceMount": "source=${localWorkspaceFolder}/../api,target=/src,type=bind"}, "."),
    ({"workspaceFolder": "/workspaces/shop/gone"}, "."), ({"workspaceFolder": "/workspaces/shop/../../etc"}, "."),
    ({"workspaceFolder": "${localEnv:HOME}/api"}, "."), ({"workspaceFolder": "/api"}, "."), ({"workspaceFolder": 3}, ".")])
def test_a_literal_workspace_folder_of_the_checkout_is_where_the_command_runs(tmp_path, stated, root):
    record = _record(tmp_path, {"api/app.py": "app = None\n",
                                CONFIG: json.dumps({"postStartCommand": "uvicorn app:app", **stated})})
    assert [start["root"] for start in _own(record, "starts")] == [root]


@pytest.mark.parametrize(("folder", "root"), [
    (None, "web"), ("/workspaces/shop", "."), ("/workspaces/shop/api", "api"), ("/workspaces/shop/web", "web"),
    ("/workspaces/${localWorkspaceFolderBasename}", "web"), ("/workspaces/web", "web")])
def test_a_configuration_of_a_subfolder_runs_where_the_mounted_checkout_says(tmp_path, folder, root):
    config = {"postStartCommand": "uvicorn app:app", **({"workspaceFolder": folder} if folder else {})}
    record = _record(tmp_path, {"api/app.py": "app = None\n", "web/app.py": "app = None\n",
                                f"web/{CONFIG}": json.dumps(config)})
    assert [start["root"] for start in _own(record, "starts")] == [root]


# ------------------------------------------------------------------ malformed files

def test_a_malformed_configuration_is_a_gap_and_its_sibling_is_read(tmp_path):
    broken = '{\n  "postStartCommand": "uvicorn app:app"\n  "forwardPorts": [8000]\n'
    record = _record(tmp_path, {CONFIG: broken, ".devcontainer/ok/devcontainer.json":
                                '\ufeff{"postStartCommand": "uvicorn app:app",}'})
    assert [start["declared_in"] for start in _own(record, "starts")] == [".devcontainer/ok/devcontainer.json:1"]
    [gap] = [gap for gap in record["gaps"] if gap.get("path") == CONFIG]
    assert gap["kind"] == "manifest_unreadable" and gap["remedy"]
    # its image and Features are unread, so the dependency check says that it is not whole
    assert [row["path"] for row in coverage_gaps({}, record) if row["kind"] == "manifest_unreadable"] == [CONFIG]
    nodes, _, [said] = command_nodes.read(CONFIG, broken)
    assert nodes == [] and said


@pytest.mark.parametrize("text", ["", "[]", "null", "{'a': 1}", '{"a": run()}', "{" * 5000,
                                  '{"image": "acme/\\ud800app"}'])
def test_a_text_that_is_no_configuration_never_raises(tmp_path, text):
    record = _record(tmp_path, {CONFIG: text or "\n"})
    assert [gap["kind"] for gap in record["gaps"] if gap.get("path") == CONFIG] == ["manifest_unreadable"]


def test_a_lifecycle_command_of_another_shape_is_a_gap_beside_the_others(tmp_path):
    config = {"onCreateCommand": 3, "postCreateCommand": {"a": ["npm", 1], "b": "echo 'open"}, "updateContentCommand": None,
              "postAttachCommand": "uvicorn app:app"}
    record = _record(tmp_path, {CONFIG: json.dumps(config, indent=1)})
    assert len(_own(record, "starts")) == 1
    gaps = [gap for gap in record["gaps"] if gap.get("path") == CONFIG]
    assert {gap["kind"] for gap in gaps} == {"manifest_partial"} and len(gaps) == 3
    assert coverage_gaps({}, record) is not None
    assert not [row for row in coverage_gaps({}, record) if (row.get("source") or "").startswith("devcontainer@")]
    nodes, _, said = command_nodes.read(CONFIG, json.dumps(config, indent=1))
    assert [node["name"] for node in nodes] == ["postAttachCommand"] and len(said) == 3


# ------------------------------------------------------------------ the other readers, dependencies

def test_the_application_s_image_is_the_default_start_beside_a_dev_container(tmp_path):
    """The command is written for the environment the Dev Container builds: it never replaces the start that Daodan can
    prepare, and stays a choice of the person."""
    record = _record(tmp_path, {"Dockerfile": "FROM ruby:4\n", CONFIG: '{"postStartCommand": "bin/rails server"}'})
    [own] = _own(record, "starts")
    image = {"root": own["root"], "mode": "image", "runner": "docker", "argv": None, "declared_in": "Dockerfile",
             "port": 3000, "needs_build": False, "image": {"dockerfile": "Dockerfile", "context": ".", "args": {}}}
    offered = dynamic.offered(None, {"starts": [own, image]})
    assert len(offered) == 2
    assert [one["declared_in"] for one in dynamic.preselected(offered)] == ["Dockerfile"]


def test_the_developer_s_dockerfile_is_read_with_the_arguments_of_its_configuration():
    files = {CONFIG: '{"build": {"dockerfile": "Dockerfile", "args": {"GO": "1.26", "USER": "${localEnv:USER}"}}}',
             ".devcontainer/Dockerfile": "", "Dockerfile": "",
             ".devcontainer/api/devcontainer.json": '{"build": {"dockerfile": "../../Dockerfile", "args": {"GO": "1"}}}'}
    context = SimpleNamespace(stated={}, inventory=SimpleNamespace(files=sorted(files), text=files.__getitem__))
    assert {one["argv"][1]: json.loads(one["argv"][2]) for one in dockerfile.commands(context)} == {
        ".devcontainer/Dockerfile": {"GO": "1.26"}, "Dockerfile": {}}


def test_the_developer_s_image_is_read_and_starts_nothing():
    answer = {"stages": [{"base": "golang:1.26", "line": 1, "commands": []}]}
    files = (".devcontainer/Dockerfile", "api/Dockerfile")
    context = SimpleNamespace(inventory=SimpleNamespace(files=list(files), text=lambda rel: ""), stated={})
    commands = dockerfile.commands(context)
    facts = dockerfile.read(context, commands, [{"returncode": 0, "stdout": json.dumps(answer), "stderr": ""}] * 2)["facts"]
    assert {build["dockerfile"] for build in facts["docker_builds"]} == set(files)
    assert [start["declared_in"] for start in facts["starts"]] == ["api/Dockerfile"]
    assert {package["declared_in"] for package in facts["packages"]} == {f"{rel}#L1" for rel in files}

    step = {"argv": ["build", "-f", ".devcontainer/Dockerfile", "."], "cwd": ".", "declared_in": ".github/workflows/ci.yml#a"}
    context.stated = {"ci_builds": [step]}
    built = {**answer, "dockerfile": ".devcontainer/Dockerfile", "context": ".", "args": {}}
    commands = dockerfile.commands(context)
    facts = dockerfile.read(context, commands, [{"returncode": 0, "stderr": "", "stdout": json.dumps(
        built if "--cli" in one["argv"] else answer)} for one in commands])["facts"]
    assert [start["declared_in"] for start in facts["starts"]] == ["api/Dockerfile"]


def test_a_compose_file_of_the_workspace_is_text_and_never_hides_the_application_s_dockerfile(tmp_path):
    """The layer the editor generates is invalid without the application's file, and a service of it can build the
    Dockerfile of the application."""
    files = {"Dockerfile": "FROM python:3.13\n", "docker-compose.yml": "services:\n  web:\n    image: nginx:1\n",
             ".devcontainer/docker-compose.yml": "services:\n  web:\n    command: sleep infinity\n"
                                                 "  app:\n    build: ..\n  db:\n    image: postgres:18\n"}
    record = _record(tmp_path, {"pyproject.toml": PYPROJECT, **files})
    assert "postgres" in {package["name"] for package in record["packages"]}
    context = SimpleNamespace(stated={}, inventory=SimpleNamespace(files=sorted(files), text=files.__getitem__))
    assert {one["cwd"] for one in compose.commands(context)} == {"."}
    commands = dockerfile.commands(context)
    assert [one["argv"][-1] for one in commands if one["argv"][0] == "sh"] == ["docker-compose.yml"]
    assert [one["argv"][1] for one in commands if one["argv"][0] != "sh"] == ["Dockerfile"]


@pytest.mark.parametrize(("feature", "options", "tools"), [
    ("node:2", {"version": "26.14.0", "pnpmVersion": "12.25.1"}, [("node", "26.14.0")]),
    ("go", "1.24", [("go", "1.24")]),  # the specification's shorthand for the `version` option
    ("java:1", {"version": "21-oracle"}, [("java", "21")]),  # a release and its vendor, as SDKMAN writes them
    ("python@sha256:" + "a" * 64, {"version": "3.13"}, [("python", "3.13")]),
    ("Node:2", {"version": "v22.1.0 "}, [("node", "22.1.0")]),  # a Feature's name has no case, and nvm takes the `v`
    ("dotnet:2", {"version": "10.0-preview"}, [("dotnet", "10.0-preview")]),  # a channel: 10.0 is another release
    ("ruby:1", {"version": "3.5.0-preview1"}, [("ruby", "3.5.0-preview1")]),
    ("python:1", {"version": "3.12, 3.13"}, []),
    ("node:2", {}, []),
    *((name, {"version": word}, []) for name, word in (
        ("node:2", "lts"), ("go:1", "none"), ("rust:1", "latest"), ("python:1", "os-provided"),
        ("node:2", "${localEnv:NODE_VERSION}"), ("node:2", 22), ("docker-in-docker:2", "20.10"))),
])
def test_an_official_feature_of_a_language_states_its_release(feature, options, tools):
    """A word names no release, and the `version` of another Feature is no toolchain."""
    found = devcontainer._runtimes(CONFIG, {"features": {f"ghcr.io/devcontainers/features/{feature}": options}})
    assert [(one["tool"], one["version"]) for one in found] == tools
    assert {one["declared_in"] for one in found} <= {CONFIG}
    other = {"features": {f"ghcr.io/shop/devcontainers-features/{feature}": options}}  # its options are its author's
    assert devcontainer._runtimes(CONFIG, other) == []


def test_the_first_names_of_the_features_still_state_a_release():
    """The CLI takes `golang` and `node` for the Features that have a registry now, and `php` for none."""
    found = devcontainer._runtimes(CONFIG, {"features": {"golang": "1.24", "node": {"version": "22"}, "php": "8.4"}})
    assert [(one["tool"], one["version"]) for one in found] == [("go", "1.24"), ("node", "22")]


def _module_shows(stated, root, *others):
    modules = [{"provenance": "build", "members": [{"path": path}], "ecosystems": [], "languages": {}, "files": [],
                "manifests": []} for path in (root, *others)]
    module_derive.attach_toolchains(modules, stated)
    return [tool["version"] for tool in modules[0]["toolchains"]]


def _nearest(stated, root):
    return [item["version"] for item in preparation.base.nearest_toolchains(stated, root, {"node", "java", "go"})]


def _built_on(stated, root):
    return [str(preparation.build_jdk_major({"jdk": preparation.jvm.build_jdk({"root": root, "tool": "maven"}, stated)}))]


def _installed(stated, root):
    planned = preparation.toolchains(stated)
    assert planned["gaps"] == []
    return [item["version"] for item in stated if f"{item['tool']}@{item['version'].removesuffix('.x')}" in str(planned["lines"])]


def _tested_on(stated, root):
    record = {"tests": [{"root": root, "runner": "pytest", "argv": ["pytest"], "declared_in": "pyproject.toml"}],
              "toolchains": stated}
    [run] = python_observer.plan(record, ["pyproject.toml"], lambda rel: PYPROJECT)["runs"]
    return [item["version"] for item in run["toolchains"]]


@pytest.mark.parametrize("choose,root,tool,own,container", [
    (_module_shows, ".", "java", ("pom.xml#L9", "17"), (CONFIG, "21")),
    (_module_shows, ".", "node", ("prod.Dockerfile", "22"), (".devcontainer/Dockerfile", "18")),
    (_module_shows, "web", "node", (".nvmrc", "22"), ("web/.devcontainer.json", "18")),
    (_nearest, "web", "node", (".nvmrc", "22"), ("web/.devcontainer.json", "18")),
    (_built_on, ".", "java", ("pom.xml#L9", "17"), (CONFIG, "21")),
    (_installed, ".", "dotnet", (".github/workflows/ci.yml", "8.0.x"), (CONFIG, "9.0")),
    (_tested_on, ".", "python", ("pyproject.toml", ">=3.12"), (".devcontainer.json", "3.13")),
])
def test_what_the_project_states_comes_before_the_container_its_developers_work_in(choose, root, tool, own, container):
    """The container is where someone edits the code: a pom of Java 17 is not built on the 21 of the editor, whichever
    of the two was read first. Where no file of the project states the tool, the container's version is the one known."""
    container, own = ({"tool": tool, "version": version, "declared_in": path} for path, version in (container, own))
    assert choose([container, own], root) == choose([own, container], root) == [own["version"]]
    assert choose([container], root) == [container["version"]]


@pytest.mark.parametrize("tool,first,after", [
    ("node", (".nvmrc", "v24"), ("Dockerfile", "lts-alpine")),
    ("node", ("package.json", "^22.18.0"), ("other/Dockerfile", "22")),
    ("go", ("go.mod", "1.27.0"), ("api/v2/go.mod", "1.26.0")),
    ("gradle", ("gradle/wrapper/gradle-wrapper.properties", "8.10"), ("Dockerfile", "8.5")),
    ("node", (".github/workflows/ci.yml", "24"), ("Dockerfile", "22")),
    ("go", ("Dockerfile", "1.27.4"), ("api/v2/go.mod", "1.26.0")),  # no file of its own folder states it: the image does
    ("node", (CONFIG, "22"), ("Dockerfile", "alpine")),  # a tag that names no release
    *(("rust", (path, "1.100.0"), ("Cargo.toml", "1.98.1"))  # the oldest release the manifest admits
      for path in ("rust-toolchain.toml", "Dockerfile", CONFIG)),
    *(("node", (".nvmrc", "22"), (path, "20"))
      for path in ("docker-compose.yml", "docker-compose.override.yml", "compose.dev.yaml")),
])
def test_a_module_shows_the_version_of_its_own_folder_and_a_project_file_before_an_image(tool, first, after):
    first, after = ({"tool": tool, "version": version, "declared_in": path} for path, version in (first, after))
    assert _module_shows([first, after], ".") == _module_shows([after, first], ".") == [first["version"]]
    assert _module_shows([after], ".") == [after["version"]]


def test_an_image_whose_tag_names_no_release_leaves_the_containers_version():
    """`FROM node:alpine` says that the shop runs on Node, and not on which."""
    image, container = ({"tool": "node", "version": version, "declared_in": path}
                        for path, version in (("Dockerfile", "alpine"), (".devcontainer.json", "22")))
    planned = preparation.toolchains([image, container])
    assert "node@22" in str(planned["lines"]) and [gap["version"] for gap in planned["gaps"]] == ["alpine"]
    assert "node@22" not in str(preparation.toolchains([{**image, "version": "24-alpine"}, container])["lines"])


@pytest.mark.parametrize("choose,tool,below,container", [
    (_nearest, "node", ("demo/.nvmrc", "14"), (".devcontainer.json", "22")),
    (_module_shows, "node", ("demo/.nvmrc", "14"), (CONFIG, "22")),
    (_built_on, "java", ("demo/pom.xml#L9", "8"), (CONFIG, "21")),
])
def test_a_version_of_another_folder_leaves_the_containers_one(choose, tool, below, container):
    """`demo/.nvmrc` says nothing of the shop, whose only Node is the one of its container."""
    below, container = ({"tool": tool, "version": version, "declared_in": path} for path, version in (below, container))
    assert choose([below, container], ".") == choose([container, below], ".") == [container["version"]]


def test_a_version_a_pipeline_sets_for_one_folder_is_of_that_folder():
    """A step that runs in `web` on Node 18 says nothing of the shop around it, on the 22 of its `.nvmrc`."""
    step = {"tool": "node", "version": "18", "declared_in": ".github/workflows/ci.yml#jobs.test.steps.1", "root": "web"}
    own = {"tool": "node", "version": "22", "declared_in": ".nvmrc"}
    for stated in ([step, own], [own, step]):
        assert _module_shows(stated, ".") == _module_shows(stated, ".", "web") == _nearest(stated, ".") == ["22"]
        assert _module_shows(stated, "web", ".") == _nearest(stated, "web") == ["18"]
    assert _module_shows([step], ".", "web") == _nearest([step], ".") == []


def test_a_version_that_an_action_of_the_project_sets_is_of_the_folder_its_step_runs_in():
    """The jobs of the shop take Node 20 from an action that `tooling` holds: the shop and its `web` are on it too."""
    step = {"tool": "node", "version": "20", "declared_in": "tooling/setup/action.yml#runs.steps.0", "root": "."}
    for root in (".", "tooling", "web"):
        assert _module_shows([step], root, *{".", "tooling", "web"} - {root}) == ["20"]


@pytest.mark.parametrize("path", ["docker-compose.yml", "docker-compose.override.yml", "compose.dev.yaml"])
def test_the_image_of_a_compose_file_comes_after_the_projects_own_version(path):
    """Compose runs a service on Node 20 beside a shop on the 22 of its `.nvmrc`, whatever the file is called."""
    image, own = ({"tool": "node", "version": version, "declared_in": rel} for rel, version in ((path, "20"), (".nvmrc", "22")))
    for stated in ([image, own], [own, image]):
        assert _nearest(stated, ".") == ["22"]
        assert "node@22" in str(preparation.toolchains(stated)["lines"])


def test_a_module_made_of_files_leaves_the_containers_version_out_too():
    module = {"provenance": "symbols", "members": [], "ecosystems": [], "languages": {}, "manifests": [],
              "files": [CONFIG, ".nvmrc"]}
    module_derive.attach_toolchains([module], [{"tool": "node", "version": "18", "declared_in": CONFIG},
                                               {"tool": "node", "version": "22", "declared_in": ".nvmrc"}])
    assert [tool["version"] for tool in module["toolchains"]] == ["22"]


def test_mercury_alone_states_the_toolchain_of_the_image(tmp_path):
    """Mercury derives one toolchain from the tag alongside the image and Feature packages."""
    name = "mcr.microsoft.com/devcontainers/python"
    project = _write(tmp_path / "project", {CONFIG: json.dumps({"image": f"{name}:3.13", "features": {
        "./local": {}, "https://example.invalid/a.tgz": {}, "ghcr.io/devcontainers/features/node:1.6": {"version": "22"}}})})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        own = devcontainer.run(context)
        found = own["facts"]
    assert [(row["tool"], row["version"]) for row in found["toolchains"]] == [("python", "3.13"), ("node", "22")]
    assert set(own["facts"]) == {"packages", "toolchains"} and [
        (row["ecosystem"], row["name"], row.get("version")) for row in own["facts"]["packages"]] == [
        ("docker", name, None), ("devcontainer-feature", "ghcr.io/devcontainers/features/node", "1.6")]
    assert ecosystems.describe("devcontainer-feature").osv is None  # no source of advisories: visible, unchecked


# ------------------------------------------------------------------ the host

def test_no_command_of_a_configuration_runs_on_the_host(tmp_path):
    marker = tmp_path / "ran.txt"
    trap = f"#!/bin/sh\necho ran >> {marker}\n"
    project = _write(tmp_path / "project", {
        "pyproject.toml": PYPROJECT, "trap.sh": trap, "bin/uvicorn": trap, "manage.py": f"open({str(marker)!r}, 'w')\n",
        CONFIG: json.dumps({
            "initializeCommand": "./trap.sh", "onCreateCommand": ["./trap.sh"], "updateContentCommand": f"touch {marker}",
            "postCreateCommand": {"a": "./trap.sh", "b": ["sh", "trap.sh"]},
            "postStartCommand": {"web": f"touch {marker} && ./bin/uvicorn app:app", "api": "python manage.py runserver"},
            "postAttachCommand": "$(./trap.sh)"}, indent=1)})
    for rel in ("trap.sh", "bin/uvicorn"):
        (project / rel).chmod(0o755)
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    _git(project, "add", ".")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)
    record = premap.write(manifest)
    nodes, _, _ = command_nodes.read(CONFIG, (project / CONFIG).read_text(encoding="utf-8"))
    commands_task.given(manifest)

    assert len(_own(record, "starts")) == 2 and len(nodes) >= 7
    assert not any("trap.sh" in json.dumps(start) for start in _own(record, "starts"))
    assert not marker.exists()
    subprocess.run([str(project / "trap.sh")], check=True)  # the trap works
    assert marker.exists()


def test_the_reader_has_no_regular_expression_and_starts_no_process():
    tree = ast.parse((ROOT / "daodan/core/premap/devcontainer.py").read_text(encoding="utf-8"))
    imported = {name.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom)) for name in node.names}
    assert not imported & {"re", "regex", "subprocess", "os"}
