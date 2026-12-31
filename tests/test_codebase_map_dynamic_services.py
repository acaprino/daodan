"""The services a project's CI starts beside its tests: read into the pre-map, planned by the dynamic step, started
by the container in the network namespace the tests run in.

    python -B -m pytest -q tests/test_codebase_map_dynamic_services.py

The engine is the fake Docker-compatible command line of the container's tests (`FAKE_CLI`), with the verbs a
service needs before it (`SERVICES`); the observers are fakes. The last test runs only on Modal (`MODAL_TASK_ID`):
a PostgreSQL service declared as chrisvel/tududi's CI declares it starts beside a network-blocked execution of the
benchmark driver (`tests/fixtures/benchmarks/project-model/modal_pipeline.py`) and answers the tests at localhost.
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import uuid
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "daodan/core"

from daodan import secrets  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import dynamic  # noqa: E402
from daodan.core import premap  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import container_runner  # noqa: E402
from daodan.core.dynamic import app, runner  # noqa: E402
from daodan.core.premap import compose, mercury_readers, renovate  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from test_codebase_map_container import FAKE_CLI  # noqa: E402
from test_codebase_map_dynamic import BOX_LIB, gaps, static_store, step, write_project  # noqa: E402

# chrisvel/tududi at 71da9d7b34dfd1600657e9c5ddf40420206fd263, .github/workflows/ci.yml as Mercury’s YAML library
# prints it: the job that runs the backend's tests and the PostgreSQL its tests reach at localhost
CI = {"name": "CI", "on": {"pull_request": {"branches": ["main"]}, "push": {"branches": ["main"]}},
      "permissions": {"contents": "read"},
      "jobs": {"test": {
          "runs-on": "ubuntu-latest",
          "services": {"postgres": {
              "image": "postgres:16-alpine",
              "env": {"POSTGRES_USER": "tududi", "POSTGRES_PASSWORD": "tududi", "POSTGRES_DB": "tududi_test"},
              "ports": ["5432:5432"],
              "options": '--health-cmd "pg_isready -U tududi" --health-interval 5s --health-timeout 5s '
                         "--health-retries 10"}},
          "env": {"DATABASE_URL": "postgres://tududi:tududi@localhost:5432/tududi_test"},
          "steps": [{"name": "Checkout code", "uses": "actions/checkout@v5"},
                    {"name": "Setup Node.js", "uses": "actions/setup-node@v5",
                     "with": {"node-version": "22", "cache": "npm"}},
                    {"name": "Install dependencies", "run": "npm install"},
                    {"name": "Run linting", "run": "npm run lint"},
                    {"name": "Bootstrap an empty database and run pending migrations", "working-directory": "backend",
                     "run": "node scripts/db-prepare.js\nnpx sequelize-cli db:migrate --config config/database.js\n"
                            "node scripts/db-prepare.js\n", "env": {"NODE_ENV": "production"}},
                    {"name": "Run backend tests", "run": "npm run backend:test"},
                    {"name": "Build frontend", "run": "npm run build"}]}}}
# its package.json's scripts that the CI's steps name
TUDUDI_SCRIPTS = {"test": "npm run backend:test", "backend:test": "cd backend && cross-env NODE_ENV=test jest --maxWorkers=4",
                  "frontend:test": "jest", "lint": "npm run frontend:lint && npm run backend:lint",
                  "frontend:lint": "eslint 'frontend/**/*.{js,jsx,ts,tsx}'", "backend:lint": "cd backend && eslint .",
                  "build": "webpack --mode production"}
TUDUDI = {"name": "postgres", "image": "postgres:16-alpine", "declared_in": ".github/workflows/ci.yml#jobs.test.services.postgres",
          "host": "localhost",
          "env": {"POSTGRES_USER": "tududi", "POSTGRES_PASSWORD": "tududi", "POSTGRES_DB": "tududi_test"},
          "ports": ["5432:5432"],
          "options": '--health-cmd "pg_isready -U tududi" --health-interval 5s --health-timeout 5s --health-retries 10',
          "job_env": {"DATABASE_URL": "postgres://tududi:tududi@localhost:5432/tududi_test"}}
SPEC = {"name": "postgres", "image": "postgres:16-alpine", "host": "localhost",
        "env": {"POSTGRES_USER": "tududi", "POSTGRES_PASSWORD": "tududi", "POSTGRES_DB": "tududi_test"},
        "args": ["--health-cmd", "pg_isready -U tududi", "--health-interval", "5s", "--health-timeout", "5s",
                 "--health-retries", "10"], "command": []}
DATABASE_URL = "postgres://tududi:tududi@localhost:5432/tududi_test"


# ------------------------------------------------------------------ the pre-map

@contextlib.contextmanager
def context_of(tmp_path, files: dict):
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        yield premap.Context(manifest, store)


WORKFLOW = "jobs:\n  test:\n    services:\n      postgres:\n        image: postgres:16-alpine\n"


def test_declared_workflows_use_mercurys_yaml_library(tmp_path):
    """The workflow path selects the container's YAML reader even for reusable workflows without shell steps."""
    with context_of(tmp_path / "a", {"package.json": "{}\n", ".github/workflows/ci.yml": WORKFLOW}) as context:
        extract, workflows = renovate.commands(context)
    assert extract["argv"][0] == "renovate" and workflows["phase"] == "execute" and workflows["cwd"] == "."
    assert workflows["tool"] == "renovate" and mercury_readers.YAML in workflows["argv"][-1]
    assert workflows["env"] == mercury_readers.ENV
    assert mercury_readers.YAML == '"$DAODAN_MERCURY/node_modules/yaml/bin.mjs"'
    with context_of(tmp_path / "b", {"package.json": "{}\n", ".github/workflows/ci.txt": "on: push\n"}) as context:
        only_link = context.root / ".github/workflows/linked.yaml"
        only_link.symlink_to(context.root / "package.json")
        assert [command["argv"][0] for command in renovate.commands(context)] == ["renovate"]
    reusable = "on: push\njobs:\n  build:\n    uses: org/repo/.github/workflows/build.yml@v1\n"
    with context_of(tmp_path / "c", {"package.json": "{}\n", ".github/workflows/ci.yaml": reusable}) as context:
        with mock.patch.object(Path, "read_text", side_effect=AssertionError("workflow bytes read on host")):
            assert [command["argv"][0] for command in renovate.commands(context)] == ["renovate", "sh"]
    steps = "jobs:\n  t:\n    runs-on: ubuntu-latest\n    steps:\n      - run: npm test\n"  # its steps, its tests
    with context_of(tmp_path / "d", {"package.json": "{}\n", ".github/workflows/ci.yml": steps}) as context:
        assert [command["argv"][0] for command in renovate.commands(context)] == ["renovate", "sh"]


def read_services(tmp_path, documents: str, stderr: str = "") -> dict:
    with context_of(tmp_path, {"package.json": "{}\n", ".github/workflows/ci.yml": WORKFLOW}) as context:
        commands = renovate.commands(context)
        report = {"repositories": {"local": {"packageFiles": {}}}}
        return renovate.read(context, commands, [{"returncode": 0, "stdout": json.dumps(report), "stderr": ""},
                                                  {"returncode": 0, "stdout": documents, "stderr": stderr}])


def test_each_service_a_workflow_job_declares_is_a_fact_as_its_file_writes_it(tmp_path):
    """tududi's job runs on the runner: its service answers at localhost on the ports it maps, and the variables
    the job gives its steps go with it. A job in a container reaches its services by their names; a service
    written as its image alone has that image; one whose image is empty does not start (GitHub's rule)."""
    other = {"env": {"LEVEL": "debug", "PORT": 1}, "jobs": {
        # null, as the Actions evaluator annotates a job in a container: unresolved is not absent (C01.1)
        "unit": {"container": "node:22", "daodanUbuntu": None, "env": {"PORT": 2}, "services": {
            "redis": "redis:7", "off": {"image": ""},
            "db": {"image": "mysql:8", "command": "--sql-mode=", "entrypoint": "docker-entrypoint.sh",
                   "volumes": ["/data:/var/lib/mysql"]}}},
        "lint": {"steps": [{"run": "npm run lint"}]}}}
    out = read_services(tmp_path, f".github/workflows/ci.yml\n{json.dumps(CI)}\n"
                                  f".github/workflows/unit.yaml\n{json.dumps(other)}\n")
    assert out["facts"]["services"] == [TUDUDI, {
        "name": "redis", "image": "redis:7", "declared_in": ".github/workflows/unit.yaml#jobs.unit.services.redis",
        "host": "redis", "job_env": {"LEVEL": "debug", "PORT": 2}}, {
        "name": "db", "image": "mysql:8", "declared_in": ".github/workflows/unit.yaml#jobs.unit.services.db",
        "host": "db", "command": "--sql-mode=", "entrypoint": "docker-entrypoint.sh",
        "volumes": ["/data:/var/lib/mysql"], "job_env": {"LEVEL": "debug", "PORT": 2}}]
    assert not out.get("gaps")


def test_a_workflow_the_yaml_library_cannot_read_is_a_gap_with_its_message(tmp_path):
    said = ("file:///usr/local/lib/node_modules/renovate/node_modules/yaml/bin.mjs:10", "  } else if (error) throw error",
            "YAMLParseError: Nested mappings are not allowed in compact mappings at line 3, column 9:", "",
            "    at Composer.onError (/usr/local/lib/node_modules/renovate/node_modules/yaml/dist/compose/composer.js:70)",
            "Node.js v24.22.3")  # as the library prints it, each line after the file's name (`EACH`)
    out = read_services(tmp_path, ".github/workflows/ci.yml\nnull\n",
                        "".join(f".github/workflows/ci.yml: {line}\n" for line in said))
    assert "services" not in out["facts"]
    [gap] = out["gaps"]
    assert gap["kind"] == "model_failed" and gap["path"] == ".github/workflows/ci.yml"
    assert gap["detail"].endswith(": YAMLParseError: Nested mappings are not allowed in compact mappings at line 3, "
                                  "column 9:")


# A GitLab pipeline as Mercury’s YAML library prints it: a job extends a hidden one, others take `default:`'s
# services or none, one inherits a single global variable; its variables reference each other and GitLab's own.
GITLAB = {
    "include": [{"template": "Security/SAST.gitlab-ci.yml"}, "ci/extra.yml"],
    "stages": ["test"],
    "variables": {"POSTGRES_DB": "app", "POSTGRES_USER": "runner", "POSTGRES_HOST_AUTH_METHOD": "trust",
                  "DATABASE_URL": "postgres://$POSTGRES_USER@postgres:5432/${POSTGRES_DB}",
                  "CACHE_DIR": "$CI_PROJECT_DIR/.cache", "PRICE": "5$$",
                  "LEVEL": {"value": "debug", "description": "the log level"}, "RAW": {"value": "$HOME", "expand": False}},
    "default": {"services": ["redis:7"]},
    ".db": {"services": [{"name": "postgres:16-alpine", "alias": "db, pg"}], "variables": {"NODE_ENV": "test"}},
    "test": {"extends": ".db", "image": "node:22", "variables": {"NODE_ENV": "ci"}, "script": ["npm test"]},
    "e2e": {"services": [{"name": "registry.example.com:5000/team/mailer:2", "entrypoint": ["/bin/mailer", "--fast"],
                          "command": ["serve"], "variables": {"MAIL_PORT": 1025}}],
            "inherit": {"variables": ["POSTGRES_DB"]}, "script": ["npm run e2e"]},
    "lint": {"inherit": {"default": False}, "script": ["npm run lint"]},
    "unit": {"script": ["npm run unit"]}}
GLOBAL = {"POSTGRES_DB": "app", "POSTGRES_USER": "runner", "POSTGRES_HOST_AUTH_METHOD": "trust",
          "DATABASE_URL": "postgres://runner@postgres:5432/app", "CACHE_DIR": "$CI_PROJECT_DIR/.cache", "PRICE": "5$",
          "LEVEL": "debug", "RAW": "$HOME"}
GITLAB_DB = {"name": "db", "image": "postgres:16-alpine", "declared_in": ".gitlab-ci.yml#test.services.0", "host": "db",
             "aliases": ["pg", "postgres"], "env": {**GLOBAL, "NODE_ENV": "ci"}, "job_env": {**GLOBAL, "NODE_ENV": "ci"},
             "computed": ["CACHE_DIR"], "wait": "ports"}
GITLAB_MAILER = {"name": "registry.example.com__team__mailer", "image": "registry.example.com:5000/team/mailer:2",
                 "declared_in": ".gitlab-ci.yml#e2e.services.0", "host": "registry.example.com__team__mailer",
                 "aliases": ["registry.example.com-team-mailer"], "env": {"POSTGRES_DB": "app", "MAIL_PORT": 1025},
                 "entrypoint": ["/bin/mailer", "--fast"], "command": ["serve"], "job_env": {"POSTGRES_DB": "app"},
                 "wait": "ports"}


def test_renovate_selects_the_gitlab_pipeline_by_filename(tmp_path):
    """The container's YAML library decides which keys exist, including keys in flow mappings."""
    for case, text in (("a", "test:\n  services: [postgres]\n"), ("b", "include: ci/x.yml\n"),
                       ("c", "test: {script: [make]}\n"), ("d", "stages: [test]\n")):
        with context_of(tmp_path / case, {"package.json": "{}\n", ".gitlab-ci.yml": text}) as context, \
                mock.patch.object(Path, "read_text", side_effect=AssertionError("pipeline bytes read on host")):
            commands = renovate.commands(context)
        assert [command["argv"][0] for command in commands] == ["renovate", "sh"], case
        assert renovate.GITLAB in commands[1]["argv"][-1]


def test_unresolved_gitlab_runner_syntax_and_multiline_actions_expressions_stay_opaque():
    variables, computed, _ = renovate._variables({"A": "${VALUE:-fallback}", "B": "$1", "C": "$$price"}, {})
    assert variables == {"A": "${VALUE:-fallback}", "B": "$1", "C": "$price"}
    assert computed == ["A", "B"]
    step = renovate._step_fact("ci", {"daodanUbuntu": True, "run": "echo ${{\n secrets.KEY\n }}"}, ".", {}, None)
    assert "CI expression" in step["cause"] and "KEY" not in step["cause"] and "run" not in step
    missing = renovate._step_fact("ci", {"run": "echo missing"}, ".", {}, None)
    assert missing["cause"] == renovate.UNRESOLVED and "run" not in missing


def test_a_malformed_service_registry_is_a_gap():
    doc = {"test": {"script": ["true"], "services": ["[registry/team/cache:1"]}}
    services, gaps = renovate._gitlab(renovate.GITLAB, doc)
    assert not services
    [gap] = gaps
    assert gap["kind"] == "model_partial" and "registry" in gap["detail"] and gap["remedy"]


def test_a_service_image_the_ci_computes_is_a_gap_and_no_service():
    doc = {"test": {"script": ["true"], "services": ["$CI_REGISTRY_IMAGE/db:1"]}}
    services, gaps = renovate._gitlab(renovate.GITLAB, doc)
    assert not services
    [gap] = gaps
    assert gap["kind"] == "model_partial" and "$CI_REGISTRY_IMAGE" in gap["detail"] and gap["remedy"]


def test_each_service_a_gitlab_job_runs_with_is_a_fact_with_the_names_and_variables_its_runner_gives_it(tmp_path):
    """GitLab's rules (docs.gitlab.com/ci/services, /ci/yaml): a job's services are its own, its templates'
    (`extends`) or `default:`'s unless it inherits none; the runner names a service by its aliases and by its
    image without tag and registry port (`/` as `__`, then as `-`), passes it the job's variables and its own,
    and awaits the ports its image exposes. Variables expand one another once (the runner's `ExpandValue`, `$$`
    a dollar); one that references a variable the file does not define is the CI's (`computed`). An included file
    is not read: a gap names it."""
    out = read_services(tmp_path, f".gitlab-ci.yml\n{json.dumps(GITLAB)}\n")
    assert out["facts"]["services"] == [GITLAB_DB, GITLAB_MAILER, {
        "name": "redis", "image": "redis:7", "declared_in": ".gitlab-ci.yml#unit.services.0", "host": "redis",
        "env": GLOBAL, "job_env": GLOBAL, "computed": ["CACHE_DIR"], "wait": "ports"}]
    assert [(gap["kind"], gap["path"], gap["include"]) for gap in out["gaps"]] == [
        ("include_not_read", ".gitlab-ci.yml", {"template": "Security/SAST.gitlab-ci.yml"}),
        ("include_not_read", ".gitlab-ci.yml", "ci/extra.yml")]


def mark(*path):
    """A `!reference [path]` as the reader's visitor of Mercury’s YAML library prints it (`mercury_readers.REFERENCE`)."""
    return {"!reference": list(path)}


REFERENCED = {  # a pipeline that reuses its templates' sections with `!reference`
    ".setup": {"script": ["npm ci"], "services": ["postgres:16"], "variables": {"DB": "app"}},
    ".snippets": {"one": ["node scripts/migrate.js"], "two": [mark(".snippets", "one"), "node scripts/seed.js"],
                  "three": [mark(".snippets", "two")]},
    "test": {"services": mark(".setup", "services"), "variables": mark(".setup", "variables"),
             "script": [mark(".setup", "script"), mark(".snippets", "three"), "npm test"]},
    "lint": {"services": [mark(".setup", "services")], "script": ["npm run lint"]},
    "e2e": {"services": mark(".from_an_include", "services"), "script": ["npm run frontend:test"]}}


def test_a_gitlab_reference_is_the_section_it_names_and_one_not_in_the_file_is_a_gap(tmp_path):
    """GitLab resolves `!reference [<job>, <key>, ...]` when it loads the pipeline, before `extends`: the value at
    that path, its own references resolved too (ten levels at most), a list in a script's lines flattened
    (docs.gitlab.com/ci/yaml/yaml_optimization). Mercury’s YAML library does not know the tag and would print
    its path as the value (`[".setup", "services"]`, a service named `.setup`): the reader's visitor marks it, and
    the reader resolves it. A list built from references is only a script's, so a `services:` one gives none, as
    GitLab rejects it; a path the file does not hold (in a file it includes, which Daodan does not read) is a gap
    naming the job, and nothing of that job is stated."""
    assert "--visit" in renovate.EACH and "!reference" in mercury_readers.REFERENCE
    tests = [{"root": ".", "runner": "jest", "declared_in": "package.json#scripts.test"},
             {"root": "frontend", "runner": "jest", "declared_in": "package.json#scripts.frontend:test"}]
    files = {"package.json": json.dumps({"scripts": {"test": "jest", "frontend:test": "cd frontend && jest",
                                                     "lint": "eslint ."}})}
    out = read_steps(tmp_path, files, tests, {".gitlab-ci.yml": {"include": "ci/e2e.yml", **REFERENCED}})
    assert [(service["name"], service["image"], service["declared_in"], service["env"])
            for service in out["facts"]["services"]] == [
        ("postgres", "postgres:16", ".gitlab-ci.yml#test.services.0", {"DB": "app"})]
    assert out["facts"]["ci_steps"] == [
        {"declared_in": ".gitlab-ci.yml#test.script.0", "tests": "package.json#scripts.test", "name": "test",
         "cwd": ".", "run": "npm ci\nnode scripts/migrate.js\nnode scripts/seed.js", "env": {"DB": "app"}},
        {"declared_in": ".gitlab-ci.yml#test.script.2", "tests": "package.json#scripts.test", "name": "test",
         "test": True, "env": {"DB": "app"}}]
    [gap] = [gap for gap in out["gaps"] if gap["kind"] == "reference_not_found"]
    assert (gap["path"], gap["reference"]) == (".gitlab-ci.yml#e2e", [".from_an_include", "services"])
    assert gap["detail"] == (".gitlab-ci.yml#e2e references [.from_an_include, services], which .gitlab-ci.yml does "
                             "not hold: it may be in a file it includes, which Daodan does not read; Daodan reads "
                             "nothing of the job")
    loop = {".a": {"script": [mark(".b", "script")]}, ".b": {"script": [mark(".a", "script")]},
            "t": {"script": [mark(".a", "script"), "npm test"]}}
    out = read_steps(tmp_path / "loop", files, tests, {".gitlab-ci.yml": loop})
    assert "ci_steps" not in out["facts"] and [gap["detail"] for gap in out["gaps"]
                                               if gap["kind"] == "reference_not_found"] == [
        ".gitlab-ci.yml#t references [.a, script], which nests more than ten references: GitLab does not resolve "
        "it; Daodan reads nothing of the job"]


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="runs in the Modal test container")
def test_on_modal_mercury_s_yaml_library_with_the_reader_s_visitor_marks_each_gitlab_reference():
    """yaml 2.9.1, the library Mercury pins, run as `EACH` runs it on a pipeline with `!reference`: its
    JSON holds the marks the reader resolves, and its warning stays on stderr."""
    import modal
    pipeline = ("include: ci/e2e.yml\n.setup:\n  script: [npm ci]\n  services: ['postgres:16']\n"
                "test:\n  services: !reference [.setup, services]\n  script:\n    - !reference [.setup, script]\n"
                "    - npm test\n")
    app = modal.App.lookup("daodan-pipeline-sandboxes", create_if_missing=True)
    box = modal.Sandbox.create(image=modal.Image.from_registry("node:22-bookworm-slim"), app=app, timeout=600)
    try:
        each = renovate.EACH.replace(mercury_readers.YAML, "/tmp/node_modules/yaml/bin.mjs")
        script = (f"cd /tmp && npm install --silent yaml@2.9.1 >/dev/null 2>&1 && mkdir -p /p && cd /p && "
                  f"cat > {renovate.GITLAB} <<'EOF'\n{pipeline}EOF\n{each}")
        run = box.exec("sh", "-c", script)
        stdout, stderr = run.stdout.read(), run.stderr.read()
        run.wait()
    finally:
        box.terminate()
    print(stdout, stderr[:400], flush=True)
    assert run.returncode == 0 and stdout.splitlines()[0] == renovate.GITLAB, stderr
    doc = json.loads(stdout.splitlines()[1])
    assert doc["test"] == {"services": mark(".setup", "services"), "script": [mark(".setup", "script"), "npm test"]}
    found, gaps = renovate._gitlab(renovate.GITLAB, renovate._referenced(doc, doc))
    assert [service["image"] for service in found] == ["postgres:16"]


def test_a_service_is_one_fact_per_declaration():
    part = {"source": "renovate", "rank": "reader", "facts": {"services": [TUDUDI, {**TUDUDI, "image": "postgres:17"}]}}
    assert premap.join([part])["services"] == [{**TUDUDI, "sources": ["renovate"]}, {
        **TUDUDI, "image": "postgres:17", "sources": ["renovate"]}]


# ------------------------------------------------------------------ a compose file a CI step starts

# fastapi/full-stack-fastapi-template at aabb90126964a164e02aff39e7c385bb0598236d: its backend's job starts two
# services of its compose files, and its tests read the project's `.env`
BACKEND = {"name": "Test Backend", "jobs": {"test-backend": {"runs-on": "ubuntu-latest", "steps": [
    {"name": "Checkout", "uses": "actions/checkout@v7"}, {"name": "Set up Python", "uses": "actions/setup-python@v7"},
    {"name": "Install uv", "uses": "astral-sh/setup-uv@v10"}, {"run": "docker compose down -v --remove-orphans"},
    {"run": "docker compose up -d --wait db mailpit"},
    {"name": "Migrate DB", "run": "uv run bash scripts/prestart.sh", "working-directory": "backend"},
    {"name": "Run tests", "run": 'uv run bash scripts/tests-start.sh "Coverage for ${{ github.sha }}"',
     "working-directory": "backend"},
    {"run": "docker compose down -v --remove-orphans"}]}}}
STEP = ".github/workflows/test-backend.yml#jobs.test-backend.steps.4"
UP = {"declared_in": STEP, "cwd": ".", "argv": ["docker", "compose", "up", "-d", "--wait", "db", "mailpit"]}
COMPOSE_YML = """---
services:
  db:
    image: postgres:18
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d app"]
      interval: 10s
      retries: 5
      start_period: 30s
      timeout: 10s
    volumes:
      - app-db-data:/var/lib/postgresql
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro
    environment:
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD:?Variable not set}
      - POSTGRES_DB=app
  backend:
    build: ./backend
    depends_on:
      db:
        condition: service_healthy
volumes:
  app-db-data:
"""  # the template's, with a bind mount
OVERRIDE_YML = ('services:\n  db:\n    ports:\n      - "5432:5432"\n  mailpit:\n    image: axllent/mailpit\n'
                '    ports:\n      - "8025:8025"\n      - "1025:1025"\n')
DOTENV = "POSTGRES_PASSWORD=changethis\nDATABASE_URL=postgresql://postgres:${POSTGRES_PASSWORD}@localhost:5432/app\n"
# `docker-compose config --format json db mailpit` (Compose 5.6.1) on those files, the project at /work
CONFIG = {"name": "work", "networks": {"default": {"name": "work_default", "ipam": {}}}, "services": {
    "db": {"command": None, "entrypoint": None, "environment": {"POSTGRES_DB": "app", "POSTGRES_PASSWORD": "changethis"},
           "image": "postgres:18", "networks": {"default": None},
           "volumes": [{"type": "volume", "source": "app-db-data", "target": "/var/lib/postgresql", "volume": {}},
                       {"type": "bind", "source": "/work/init.sql", "target": "/docker-entrypoint-initdb.d/init.sql",
                        "read_only": True, "bind": {}}],
           "healthcheck": {"test": ["CMD-SHELL", "pg_isready -U postgres -d app"], "timeout": "10s", "interval": "10s",
                           "retries": 5, "start_period": "30s"},
           "ports": [{"mode": "ingress", "target": 5432, "published": "5432", "protocol": "tcp"}]},
    "mailpit": {"command": None, "entrypoint": None, "image": "axllent/mailpit", "networks": {"default": None},
                "ports": [{"mode": "ingress", "target": 8025, "published": "8025", "protocol": "tcp"},
                          {"mode": "ingress", "target": 1025, "published": "1025", "protocol": "tcp"}]}},
    "volumes": {"app-db-data": {"name": "work_app-db-data"}}}
COMPOSE_DB = {"name": "db", "image": "postgres:18", "declared_in": STEP + ".services.db", "host": "localhost",
              "env": {"POSTGRES_DB": "app", "POSTGRES_PASSWORD": "changethis"}, "ports": ["5432:5432"],
              "healthcheck": CONFIG["services"]["db"]["healthcheck"],
              "binds": ["init.sql:/docker-entrypoint-initdb.d/init.sql:ro"]}
COMPOSE_MAILPIT = {"name": "mailpit", "image": "axllent/mailpit", "declared_in": STEP + ".services.mailpit",
                   "host": "localhost", "ports": ["8025:8025", "1025:1025"]}


def test_the_shell_words_of_a_step_say_which_docker_compose_up_it_runs():
    assert compose.invocations("docker compose down -v --remove-orphans\ndocker compose up -d --wait db mailpit\n") == (
        [["docker", "compose", "up", "-d", "--wait", "db", "mailpit"]], [])
    assert compose.invocations("sudo docker-compose -f a.yml -f b.yml up -d && npm test") == (
        [["docker-compose", "-f", "a.yml", "-f", "b.yml", "up", "-d"]], [])
    assert compose.invocations("if true; then COMPOSE_PROFILES=ci docker compose --profile x \\\n  up -d redis; fi") == (
        [["COMPOSE_PROFILES=ci", "docker", "compose", "--profile", "x", "up", "-d", "redis"]], [])
    assert compose.invocations("echo 'docker compose up' # docker compose up\ndocker compose run --rm test") == ([], [])
    assert compose.invocations('docker compose -f "$FILE" up -d\ndocker compose -f $(pwd)/a.yml up') == (
        [], ['docker compose -f "$FILE" up -d', "docker compose -f $(pwd)/a.yml up"])
    assert compose.options(["CI=1", "docker", "compose", "-f", "a.yml", "--profile", "up", "--dry-run", "up", "-d",
                            "--wait", "--scale", "db=2", "-t", "5", "--no-deps", "db"]) == (
        ["-f", "a.yml", "--profile", "up", "--dry-run"], ["db"], True, {"CI": "1"})


@pytest.mark.parametrize("line", ["sudo -E docker compose up -d", "env CI=1 docker compose up -d",
                                  "docker --context ci compose up -d", "sudo -u root docker compose up -d"])
def test_a_compose_up_behind_options_daodan_does_not_read_is_a_line_not_read(line):
    """A wrapper's options, `env`'s variables and Docker's global options hide Compose's own: the line is a gap."""
    other = "pip install docker-compose\ndocker --context ci compose ps\nsudo -E docker compose --profile up ps"
    assert compose.invocations(f"{line}\n{other}") == ([], [line])
    assert compose.mentions(line)
    assert not any(map(compose.mentions, ("pip install docker-compose", "sudo apt-get install -y docker-compose",
                                          "command -v docker-compose", "sudo command -v docker-compose",
                                          "command -pV docker-compose")))


def test_a_step_that_starts_docker_compose_is_a_fact_with_where_it_runs_and_its_variables(tmp_path):
    """GitHub runs a step in its `working-directory`, else the job's or the workflow's default; Compose reads the
    variables the step gets that the workflow writes (an expression is the CI's); the tests' are the job's."""
    other = {"env": {"MODE": "ci"}, "defaults": {"run": {"working-directory": "deploy"}}, "jobs": {"e2e": {
        "env": {"TOKEN": "${{ secrets.T }}"}, "steps": [
            {"run": "docker compose -f stack.yml up -d api", "env": {"TAG": 1}},
            {"run": 'docker compose -f "$STACK" up -d', "working-directory": "."}]}}}
    out = read_services(tmp_path, f".github/workflows/test-backend.yml\n{json.dumps(ubuntu_fixture(BACKEND))}\n"
                                  f".github/workflows/e2e.yml\n{json.dumps(ubuntu_fixture(other))}\n")
    assert out["facts"]["compose"] == [UP, {
        "declared_in": ".github/workflows/e2e.yml#jobs.e2e.steps.0", "cwd": "deploy",
        "argv": ["docker", "compose", "-f", "stack.yml", "up", "-d", "api"], "env": {"MODE": "ci", "TAG": "1"},
        "job_env": {"MODE": "ci", "TOKEN": "${{ secrets.T }}"}}]
    [gap] = [row for row in out["gaps"] if row["kind"] == "compose_not_read"]
    assert (gap["kind"], gap["path"]) == ("compose_not_read", ".github/workflows/e2e.yml#jobs.e2e.steps.1")
    [computed] = [row for row in out["gaps"] if row is not gap]
    assert (computed["kind"], computed["path"]) == (
        "model_partial", ".github/workflows/test-backend.yml#jobs.test-backend.steps.6")
    assert 'docker compose -f "$STACK" up -d' in gap["detail"]
    with context_of(tmp_path / "b", {"package.json": "{}\n", ".github/workflows/t.yml": "run: docker compose up\n"}) \
            as context:
        assert [command["argv"][0] for command in renovate.commands(context)] == ["renovate", "sh"]


MAKEFILE = """\
DOCKER_COMPOSE_CMD ?= docker compose
DOCKER_COMPOSE_FILES=-f compose.yaml
FILES := $(DOCKER_COMPOSE_FILES) \\
\t-f compose.tests.yaml
.PHONY: lint start run-telemetry-tests e2e
lint:
\tnpm run lint
start:
ifneq ($(strip $(service)),)
\t$(DOCKER_COMPOSE_CMD) $(FILES) up -d $(service)
else
\t@$(DOCKER_COMPOSE_CMD) $(FILES) up --detach
endif
run-telemetry-tests: start
\tdocker build -t telemetry-tests ./test/telemetry
e2e:
\t$(MAKE) -C deploy up
"""


def test_a_makefile_target_that_starts_docker_compose_is_a_gap_naming_the_target_and_its_file(tmp_path):
    """otel-demo's telemetry job runs `make run-telemetry-tests`, whose prerequisite `start` runs Compose through a
    make variable: read from the Makefile's text (GNU make's file names, `-C`, `-f`, variables, prerequisites, a
    recipe's `$(MAKE)`; nothing run), each such target is a `compose_not_read` gap; one that reaches no Compose,
    and a Makefile that is not there, are not."""
    files = {"package.json": "{}\n", "Makefile": MAKEFILE, "deploy/Makefile": "up:\n\tdocker-compose up -d\n"}
    steps = [{"run": "make lint"}, {"run": "make run-telemetry-tests"}, {"run": "make -f Makefile SERVICE=x e2e"},
             {"run": "make"}, {"run": "make -C nowhere start"}]
    out = read_steps(tmp_path, files, [], {".github/workflows/t.yml": {"jobs": {"t": {"steps": steps}}}})
    said = [(gap["path"], gap["detail"]) for gap in out["gaps"] if gap["kind"] == "compose_not_read"]
    assert said == [
        ("Makefile#start", ".github/workflows/t.yml#jobs.t.steps.1 runs `make run-telemetry-tests`, whose target "
                           "run-telemetry-tests reaches start in Makefile, which runs Docker Compose through make "
                           "(Makefile:10 `$(DOCKER_COMPOSE_CMD) $(FILES) up -d $(service)`): Daodan does not read it, "
                           "and the services it starts do not start beside the tests"),
        ("deploy/Makefile#up", ".github/workflows/t.yml#jobs.t.steps.2 runs `make -f Makefile SERVICE=x e2e`, whose "
                               "target e2e reaches up in deploy/Makefile, which runs Docker Compose through make "
                               "(deploy/Makefile:2 `docker-compose up -d`): Daodan does not read it, and the services "
                               "it starts do not start beside the tests")]
    assert "compose" not in out["facts"]


def test_an_npm_test_script_that_starts_docker_compose_is_a_fact_too(tmp_path):
    """npm runs a script's `pre` script first, in the package's folder: the one the `tests` entry names starts the
    services there."""
    package = json.dumps({"scripts": {"pretest": "docker compose up -d --wait db", "test": "jest",
                                      "pree2e": "docker compose -f $STACK up -d", "e2e": "playwright test"}})
    with context_of(tmp_path, {"web/package.json": package, ".github/workflows/ci.yml": WORKFLOW}) as context:
        context.stated = {"tests": [{"root": "web", "runner": "jest", "declared_in": "web/package.json#scripts.test"},
                                    {"root": "web", "runner": "npm", "declared_in": "web/package.json#scripts.e2e"}]}
        commands = renovate.commands(context)
        report = {"repositories": {"local": {"packageFiles": {}}}}
        out = renovate.read(context, commands, [{"returncode": 0, "stdout": json.dumps(report), "stderr": ""},
                                                {"returncode": 0, "stdout": "", "stderr": ""}])
    assert out["facts"]["compose"] == [{"declared_in": "web/package.json#scripts.pretest", "cwd": "web",
                                        "argv": ["docker", "compose", "up", "-d", "--wait", "db"]}]
    [gap] = out["gaps"]
    assert (gap["kind"], gap["path"]) == ("compose_not_read", "web/package.json#scripts.pree2e")


def test_compose_reads_each_step_s_files_with_its_own_config_where_the_step_runs():
    e2e = {"declared_in": ".github/workflows/e2e.yml#jobs.e2e.steps.0", "cwd": "deploy",
           "argv": ["CI=1", "docker", "compose", "-f", "stack.yml", "up", "-d", "api"], "env": {"MODE": "ci"}}
    assert compose.commands(SimpleNamespace(stated={"compose": [UP, e2e]})) == [
        {"tool": "compose", "argv": ["docker-compose", "config", "--format", "json", "db", "mailpit"], "cwd": ".",
         "env": {}, "phase": "execute"},
        {"tool": "compose", "argv": ["docker-compose", "-f", "stack.yml", "config", "--format", "json", "api"],
         "cwd": "deploy", "env": {"MODE": "ci", "CI": "1"}, "phase": "execute"}]
    assert compose.commands(SimpleNamespace(stated={})) is None
    assert "compose" in container_runner.TOOLS and compose.DOWNLOAD[0].endswith("/v5.6.1/docker-compose-linux-x86_64")


def test_each_service_compose_starts_for_a_step_is_a_fact_as_compose_gives_it():
    """What `up` starts: the services the step names and those they depend on, as Compose's own `config` gives
    them; a bind mount relative to the project; a failure, and a variable Compose does not find, are gaps naming
    the step."""
    context = SimpleNamespace(stated={"compose": [UP, {**UP, "declared_in": STEP + "x"}, {**UP, "declared_in": "y"}]})
    warned = 'time="2026-11-16" level=warning msg="The \\"TAG\\" variable is not set. Defaulting to a blank string."'
    out = compose.read(context, compose.commands(context), [
        {"returncode": 0, "stdout": json.dumps(CONFIG), "stderr": "", "root": "/work"},
        {"returncode": 1, "stdout": "", "root": "/work",
         "stderr": "error while interpolating services.db.environment.[]: required variable POSTGRES_PASSWORD is "
                   "missing a value: Variable not set\n"},
        {"returncode": 0, "stdout": json.dumps({"services": {}}), "stderr": warned + "\n", "root": "/work"}])
    assert out["facts"]["services"] == [COMPOSE_DB, COMPOSE_MAILPIT]
    failed, partial = out["gaps"]
    assert (failed["kind"], failed["path"]) == ("model_failed", STEP + "x") and "POSTGRES_PASSWORD" in failed["detail"]
    assert (partial["kind"], partial["path"]) == ("model_partial", "y") and "TAG" in partial["detail"]


def test_the_services_a_step_starts_are_units_of_the_file_compose_reads_for_it():
    """The step's first Compose file, in each form Compose takes it (`--file=`, `-f<file>`, `COMPOSE_FILE` in the
    step's environment or on its command), is the manifest of the units, not the primary file beside the step."""
    files = {"compose.yaml": "services:\n  web:\n    image: web:1\n",
             "ci/compose.ci.yml": "services:\n  db:\n    image: postgres:16\n"}
    up = ["docker", "compose", "up", "-d", "db"]
    steps = [{**UP, "argv": ["docker", "compose", "--file=ci/compose.ci.yml", *up[2:]]},
             {**UP, "argv": ["docker", "compose", "-fci/compose.ci.yml", *up[2:]]},
             {**UP, "argv": up, "env": {"COMPOSE_FILE": "ci/compose.ci.yml:ci/other.yml"}},
             {**UP, "argv": ["COMPOSE_FILE=ci/compose.ci.yml", *up]}]
    model = {"returncode": 0, "stdout": json.dumps({"services": {"db": {"image": "postgres:16"}}}), "stderr": "",
             "root": "/work"}
    for step in steps:
        context = SimpleNamespace(inventory=SimpleNamespace(files=sorted(files), text=files.get),
                                  stated={"compose": [step]})
        out = compose.read(context, compose.commands(context)[:1], [model])
        assert [(unit["manifest"], unit["name"]) for unit in out["facts"]["units"]] == [("ci/compose.ci.yml", "db")]


def test_a_value_of_a_step_that_the_secret_check_hides_in_the_workflow_is_its_name_in_the_unit():
    """Compose writes the values of the step's environment where the file has their names, and the unit goes to a model:
    without its name nothing says that the value is a secret. The other values stay."""
    plain, dollar = "0123456789abcdef" * 2, "0123456789$abcdef" * 2
    env = {"DB_PASSWORD": plain, "JWT_SECRET": dollar, "REGISTRY": "registry.example"}
    model = {"api": {"image": f"registry.example/{plain}/api:1", "build": {"context": f"https://{plain}@git.example/shop.git"},
                     "entrypoint": ["serve"], "command": ["--key", dollar.replace("$", "$$"), f"--db={plain}"]}}
    files = {"compose.yaml": "services:\n  api:\n    build: api\n"}
    context = SimpleNamespace(inventory=SimpleNamespace(files=sorted(files), text=files.get),
                              stated={"compose": [{**UP, "env": env}]})
    [unit] = compose.read(context, compose.commands(context)[:1], [{
        "returncode": 0, "stdout": json.dumps({"services": model}), "stderr": "", "root": "/work"}])["facts"]["units"]
    assert unit["image"] == "registry.example/${DB_PASSWORD}/api:1" and "${DB_PASSWORD}@git.example" in unit["build"]["context"]
    assert (unit["entrypoint"], unit["command"]) == (["serve"], ["--key", "${JWT_SECRET}", "--db=${DB_PASSWORD}"])


def test_a_tracked_env_value_in_compose_s_words_for_a_step_is_its_name():
    """Compose's error and its warnings for a step name a tracked .env's value by its placeholder: the gap says
    `${NAME}`, as it does for a project's file."""
    context = SimpleNamespace(stated={"compose": [UP, {**UP, "declared_in": "y"}]})
    port = placed(".env", "PORT")
    warned = f'level=warning msg="The \\"TAG\\" variable is not set. Defaulting to a blank string. ({port})"'
    out = compose.read(context, compose.commands(context), [
        {"returncode": 1, "stdout": "", "stderr": f"invalid proto: {port}\n", "root": "/work"},
        {"returncode": 0, "stdout": json.dumps({"services": {}}), "stderr": warned, "root": "/work"}])
    first, warning = (gap["detail"] for gap in out["gaps"])
    assert first.endswith("invalid proto: ${PORT}") and warning.endswith('Defaulting to a blank string. (${PORT})"')
    assert port not in json.dumps(out)


def test_compose_s_start_order_and_its_bind_mounts_are_facts_as_compose_gives_them():
    """`depends_on` is `after`, each service with the condition `up` waits for; a bind mount inside the project
    is relative to it, one outside as Compose gives it."""
    config = {"services": {"api": {
        "image": "example/api:1", "depends_on": {
            "db": {"condition": "service_healthy", "required": True, "restart": True},
            "migrate": {"condition": "service_completed_successfully", "required": True}},
        "volumes": [{"type": "bind", "source": "/var/run/docker.sock", "target": "/var/run/docker.sock",
                     "bind": {"create_host_path": True}},
                    {"type": "bind", "source": "/work/api/conf", "target": "/etc/api", "read_only": True, "bind": {}},
                    {"type": "tmpfs", "target": "/tmp"}]}}}
    context = SimpleNamespace(stated={"compose": [UP]})
    out = compose.read(context, compose.commands(context),
                       [{"returncode": 0, "stdout": json.dumps(config), "stderr": "", "root": "/work"}])
    [api] = out["facts"]["services"]
    assert api["after"] == {"db": "service_healthy", "migrate": "service_completed_successfully"}
    assert api["binds"] == ["/var/run/docker.sock:/var/run/docker.sock", "api/conf:/etc/api:ro"]
    assert "ignored" not in api


def test_a_shell_script_a_step_or_a_test_script_runs_is_read_for_docker_compose_as_its_caller_is(tmp_path):
    """A word that names a shell script of the checkout (`.sh`, or a shell's `#!`) is followed, three levels
    deep: its `docker compose up` runs where its caller runs, with its caller's variables; one that changes
    folder first is a gap."""
    workflow = {"jobs": {"test": {"env": {"CI": "1"}, "steps": [
        {"run": "uv run bash scripts/ci.sh", "working-directory": "backend"}, {"run": "./tools/moved"}]}}}
    package = json.dumps({"scripts": {"test": "bash scripts/test.sh && jest"}})
    files = {"backend/scripts/ci.sh": ("#!/usr/bin/env bash\nset -e\ndocker compose up -d --wait db\n"
                                       "sh scripts/stack.sh cache\npytest\n"),
             "backend/scripts/stack.sh": "docker compose up -d --wait \"$1\"\n",
             "tools/moved": "#!/bin/sh\ncd deploy\ndocker compose up -d\n",
             "web/package.json": package, "web/scripts/test.sh": "docker compose -f test.yml up -d\n",
             ".github/workflows/ci.yml": WORKFLOW}
    with context_of(tmp_path, files) as context:
        context.stated = {"tests": [{"root": "web", "runner": "jest", "declared_in": "web/package.json#scripts.test"}]}
        commands = renovate.commands(context)
        report = {"repositories": {"local": {"packageFiles": {}}}}
        out = renovate.read(context, commands, [{"returncode": 0, "stdout": json.dumps(report), "stderr": ""}, {
            "returncode": 0, "stdout": f".github/workflows/ci.yml\n{json.dumps(workflow)}\n", "stderr": ""}])
    assert out["facts"]["compose"] == [
        {"declared_in": "backend/scripts/ci.sh", "cwd": "backend", "argv": ["docker", "compose", "up", "-d", "--wait",
                                                                            "db"],
         "env": {"CI": "1"}, "job_env": {"CI": "1"}},
        {"declared_in": "web/scripts/test.sh", "cwd": "web", "argv": ["docker", "compose", "-f", "test.yml", "up", "-d"]}]
    said = {gap["path"]: gap["detail"] for gap in out["gaps"]}
    assert set(said) == {"backend/scripts/stack.sh", "tools/moved"}
    assert '"$1"' in said["backend/scripts/stack.sh"]  # its words hold its caller's argument
    assert "changes folder" in said["tools/moved"]


# ------------------------------------------------------------------ the steps of the CI's job before its tests

TUDUDI_STEPS = [
    {"declared_in": ".github/workflows/ci.yml#jobs.test.steps.2", "tests": "package.json#scripts.test",
     "name": "Install dependencies", "cwd": ".", "run": "npm install", "env": {"DATABASE_URL": DATABASE_URL}},
    {"declared_in": ".github/workflows/ci.yml#jobs.test.steps.3", "tests": "package.json#scripts.test",
     "name": "Run linting", "cwd": ".", "run": "npm run lint", "env": {"DATABASE_URL": DATABASE_URL}},
    {"declared_in": ".github/workflows/ci.yml#jobs.test.steps.4", "tests": "package.json#scripts.test",
     "name": "Bootstrap an empty database and run pending migrations", "cwd": "backend",
     "run": CI["jobs"]["test"]["steps"][4]["run"], "env": {"DATABASE_URL": DATABASE_URL, "NODE_ENV": "production"}}]
FASTAPI_SCRIPTS = {  # fastapi/full-stack-fastapi-template's, at the commit of BACKEND
    "backend/scripts/prestart.sh": "#! /usr/bin/env bash\n\nset -e\nset -x\n\n# Run migrations\nalembic upgrade head\n\n"
                                   "# Create initial data in DB\npython app/initial_data.py\n",
    "backend/scripts/tests-start.sh": '#! /usr/bin/env bash\nset -e\nset -x\n\nbash scripts/test.sh "$@"\n',
    "backend/scripts/test.sh": "#!/usr/bin/env bash\n\nset -e\nset -x\n\nFASTAPI_ENV=development coverage run -m pytest "
                               'tests/\ncoverage report\ncoverage html --title "${@-coverage}"\n'}


def ubuntu_fixture(doc):
    """Supply the Actions verdicts assumed by these Ubuntu fixtures. Conditional steps remain unresolved."""
    jobs = {key: {**job, "daodanUbuntu": True, "steps": [
        {**step, "daodanUbuntu": None if "if" in step else True} for step in job["steps"]]}
        for key, job in doc["jobs"].items()}
    return {**doc, "jobs": jobs}


def read_steps(tmp_path, files: dict, tests: list[dict], workflows: dict) -> dict:
    """What the workflow reader states of `workflows` (`{path: document}`, as Mercury’s YAML library prints them)
    for a project of `files` whose `tests` entries the readers before it state."""
    with context_of(tmp_path, {**files, ".github/workflows/ci.yml": WORKFLOW}) as context:
        context.stated = {"tests": tests}
        commands = renovate.commands(context)
        report = {"repositories": {"local": {"packageFiles": {}}}}
        printed = "".join(f"{path}\n{json.dumps(ubuntu_fixture(doc) if 'jobs' in doc else doc)}\n"
                          for path, doc in workflows.items())
        return renovate.read(context, commands, [{"returncode": 0, "stdout": json.dumps(report), "stderr": ""},
                                                 {"returncode": 0, "stdout": printed, "stderr": ""}])


def test_the_steps_a_job_runs_before_its_tests_are_facts_with_where_and_how_github_runs_them(tmp_path):
    """The job's test step is its first that runs a `tests` entry: an npm script that starts what the entry's
    starts (tududi's `npm run backend:test`, its `test`'s), or the entry's runner, in the shell scripts it runs
    too (FastAPI's `uv run bash scripts/tests-start.sh`, whose `scripts/test.sh` runs pytest). Each `run:` step
    before it is a fact: its folder, its text, the variables the workflow, the job and the step give it. The
    checkout, the setup of a tool Daodan prepares and Docker Compose's `up` and `down` (its services are the `compose`
    facet's) are not; nothing after the tests is. The test step is a fact with `test` and the variables it gives
    the tests: the workflow's, the job's, the step's and those set on the command that starts the runner, in the
    scripts it runs too (FastAPI's `FASTAPI_ENV=development coverage run -m pytest tests/`)."""
    tests = [{"root": ".", "runner": "jest", "declared_in": "package.json#scripts.test"},
             {"root": ".", "runner": "jest", "declared_in": "package.json#scripts.frontend:test"},
             {"root": "backend", "runner": "pytest", "declared_in": "backend/pyproject.toml"}]
    files = {"package.json": json.dumps({"scripts": TUDUDI_SCRIPTS}), **FASTAPI_SCRIPTS}
    # The real workflow appends a computed argument. It cannot authorize the script until resolved.
    path = ".github/workflows/test-backend.yml"
    original = read_steps(tmp_path / "computed", files, tests, {path: BACKEND})
    assert not any(step.get("test") for step in original["facts"].get("ci_steps", ()))
    assert original.get("gaps"), original
    backend = ubuntu_fixture(BACKEND)
    backend["jobs"]["test-backend"]["steps"][6]["run"] = 'uv run bash scripts/tests-start.sh "Coverage for abc"'
    out = read_steps(tmp_path / "resolved", files, tests, {".github/workflows/ci.yml": CI, path: backend})
    assert out["facts"]["ci_steps"] == [*TUDUDI_STEPS, {
        "declared_in": ".github/workflows/ci.yml#jobs.test.steps.5", "tests": "package.json#scripts.test",
        "name": "Run backend tests", "test": True, "env": {"DATABASE_URL": DATABASE_URL}}, {
        "declared_in": ".github/workflows/test-backend.yml#jobs.test-backend.steps.5", "tests": "backend/pyproject.toml",
        "name": "Migrate DB", "cwd": "backend", "run": "uv run bash scripts/prestart.sh"}, {
        "declared_in": ".github/workflows/test-backend.yml#jobs.test-backend.steps.6", "tests": "backend/pyproject.toml",
        "name": "Run tests", "test": True, "env": {"FASTAPI_ENV": "development"}}]
    assert "gaps" not in out, out.get("gaps")


def test_a_step_before_the_tests_that_daodan_does_not_run_is_a_fact_with_its_cause(tmp_path):
    """An action other than the checkout and the setup of a tool Daodan prepares, a condition, an expression of the CI (its
    secrets among them), a shell other than bash and sh, Docker Compose run against its own services: a fact with
    its `cause`. A job whose steps run no `tests` entry states nothing."""
    workflow = {"jobs": {"lint": {"steps": [{"run": "npm run lint"}]}, "unit": {
        "defaults": {"run": {"shell": "bash"}}, "env": {"TOKEN": "x"}, "steps": [
            {"uses": "actions/checkout@v5"}, {"uses": "pnpm/action-setup@v4"},
            {"uses": "actions/cache@v4", "with": {"path": "~/.npm"}},
            {"name": "Seed", "run": "make seed", "if": "github.event_name == 'push'"},
            {"name": "Token", "run": "echo ${{ secrets.NPM_TOKEN }} > .npmrc"},
            {"name": "Windows", "run": "Write-Host hi", "shell": "pwsh"},
            {"name": "Query", "run": "docker compose exec -T db psql -c 'select 1'"},
            {"name": "Build", "run": "npm run build", "env": {"MODE": "ci"}},
            {"run": "docker compose up -d db"},
            {"name": "Tests", "run": "LEVEL=debug SHA=$GITHUB_SHA npm test",
             "env": {"KEY": "${{ secrets.KEY }}"}}]}}}
    tests = [{"root": ".", "runner": "jest", "declared_in": "package.json#scripts.test"}]
    files = {"package.json": json.dumps({"scripts": {"test": "jest", "lint": "eslint .", "build": "tsc"}})}
    out = read_steps(tmp_path, files, tests, {".github/workflows/unit.yml": workflow})
    path = ".github/workflows/unit.yml#jobs.unit.steps."
    facts = {item["declared_in"].removeprefix(path): item for item in out["facts"]["ci_steps"]}
    assert sorted(facts, key=int) == ["2", "3", "4", "5", "6", "7", "9"]
    assert facts["9"] == {"declared_in": path + "9", "tests": "package.json#scripts.test", "name": "Tests", "test": True,
                          "env": {"TOKEN": "x", "KEY": "${{ secrets.KEY }}", "LEVEL": "debug",
                                  "SHA": "$GITHUB_SHA"}, "computed": ["SHA"]}  # a value the shell computes
    assert facts["7"] == {"declared_in": path + "7", "tests": "package.json#scripts.test", "name": "Build", "cwd": ".",
                          "run": "npm run build", "env": {"TOKEN": "x", "MODE": "ci"}, "shell": "bash"}
    for number, said in (("2", "actions/cache@v4"), ("3", renovate.UNRESOLVED),
                         ("4", "CI expression"), ("5", "pwsh"), ("6", "docker compose exec")):
        assert said in facts[number]["cause"] and "run" not in facts[number], (number, facts[number])
    assert facts["3"]["name"] == "Seed"


@pytest.mark.parametrize("uses", [
    "actions/setup-node@v4", "actions/setup-java@v4", "astral-sh/setup-uv@v6", "oven-sh/setup-bun@v2",
    "bazelbuild/setup-bazelisk@v3", "gradle/actions/setup-gradle@v4", "seanmiddleditch/gha-setup-ninja@v6",
    "jwlawson/actions-setup-cmake@v2", "actions-rust-lang/setup-rust-toolchain@v1",
    "android-actions/setup-android@v3", "actions/setup-golang@v1", "carlosperate/setup-arm-none-eabi@v1",
    "Org/Setup_Python@v1", "pnpm/action-setup@v4", "https://code.forgejo.org/actions/setup-node@v4"])
def test_the_setup_of_a_tool_daodan_prepares_is_no_step_of_the_job(uses):
    assert renovate._step_fact("w#s", {"uses": uses}, ".", {}, None) is None


@pytest.mark.parametrize("uses", [
    "rhysd/action-setup-vim@v1", "shivammathur/setup-php@v2", "rui314/setup-mold@v1", "docker/setup-buildx-action@v3",
    "ankane/setup-mariadb@v1", "hashicorp/setup-terraform@v3", "https://github.com/shivammathur/setup-php@v2",
    "azure/setup-helm@v4", "ruby/setup-ruby@v1", "denoland/setup-deno@v2",  # mise has them, no suite's container does
    "example/setup-gopher@v1",  # it holds the letters of a tool, not its name
    "swift-actions/setup-swiftlint@v1", "helm/setup-kind@v1",  # the tool is its owner's, not what it sets up
    "example/action-setup@v1", "example/node-cache@v1", "./.github/actions/setup-node"])
def test_the_setup_of_a_tool_daodan_does_not_prepare_is_a_fact_with_its_cause(uses):
    """Before, any action with `setup` in its name was silent: Neovide's tests failed for the missing `nvim`, and no
    gap named the step that installs it."""
    fact = renovate._step_fact("w#s", {"name": "Install", "uses": uses}, ".", {}, None)
    assert fact["name"] == "Install" and uses in fact["cause"] and "run" not in fact


def test_a_ci_step_that_starts_a_runner_an_observer_declares_is_a_tests_entry_with_its_steps(tmp_path):
    """`go test -tags e2e ./...` in a step, `cargo test --workspace` in a GitLab line: a runner an observer
    declares (`go.RUNNER`, `rust.RUNNER`) that runs no stated entry is a `tests` entry of the CI, in the step's
    folder, with its words; the steps before it are its `ci_steps`, the step itself its test step. The same runner
    again in that folder is the first one only; a step that runs a stated entry (pytest) declares none."""
    workflow = {"jobs": {"e2e": {"defaults": {"run": {"working-directory": "svc"}}, "steps": [
        {"uses": "actions/checkout@v4"}, {"name": "Migrate", "run": "make migrate"},
        {"run": "go test -tags e2e ./...", "env": {"DB": "x"}}, {"run": "go test ./..."}]},
        "unit": {"steps": [{"run": "pytest -m integration"}]}}}
    tests = [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml#tool.pytest.ini_options"}]
    out = read_steps(tmp_path, {"svc/go.mod": "module svc\n"}, tests, {
        ".github/workflows/e2e.yml": workflow, ".gitlab-ci.yml": {"test": {"script": ["cargo test --workspace"]}}})
    path = ".github/workflows/e2e.yml#jobs.e2e.steps."
    assert out["facts"]["tests"] == [
        {"root": "svc", "runner": "go test", "argv": ["go", "test", "-tags", "e2e", "./..."], "declared_in": path + "2",
         "source": "ci"},
        {"root": ".", "runner": "cargo test", "argv": ["cargo", "test", "--workspace"],
         "declared_in": ".gitlab-ci.yml#test.script.0", "source": "ci"}]
    steps = [item for item in out["facts"]["ci_steps"] if item["tests"] != tests[0]["declared_in"]]
    assert steps == [
        {"declared_in": path + "1", "tests": path + "2", "name": "Migrate", "cwd": "svc", "run": "make migrate"},
        {"declared_in": path + "2", "tests": path + "2", "test": True, "env": {"DB": "x"}},
        {"declared_in": ".gitlab-ci.yml#test.script.0", "tests": ".gitlab-ci.yml#test.script.0", "name": "test",
         "test": True}]


def test_an_observer_s_runs_get_the_steps_before_their_tests_and_a_gap_for_each_that_does_not_run():
    """The steps before the tests an observer runs (`declared_in` of its runs), once each, in the job's order;
    a `ci_step_not_run` gap for one with a `cause`. The variables their test steps give the tests reach them,
    but one the CI or the shell computes, or two test steps give apart, which is a `ci_step_incomplete` gap."""
    def fact(number: int, tests: str, **more) -> dict:
        return {"declared_in": f"ci.yml#jobs.t.steps.{number}", "tests": tests, "cwd": ".", "run": f"echo {number}",
                **more}
    record = {"ci_steps": [fact(10, "a"), fact(2, "a"), fact(2, "b"), fact(3, "c"),
                           {"declared_in": "ci.yml#jobs.t.steps.4", "tests": "b", "name": "Cache",
                            "cause": "it uses actions/cache@v4: Daodan runs no action"},
                           {"declared_in": "ci.yml#jobs.t.steps.11", "tests": "a", "test": True,
                            "env": {"MODE": "test", "KEY": "${{ secrets.KEY }}", "SHA": "$(git rev-parse HEAD)",
                                    "LEVEL": "1", "PORT": 1}, "computed": ["SHA"]},
                           {"declared_in": "ci.yml#jobs.u.steps.3", "tests": "b", "test": True,
                            "env": {"MODE": "test", "LEVEL": "2"}}]}
    planned = dynamic.ci_steps(record, [{"root": ".", "runner": "jest", "declared_in": "a"},
                                        {"root": ".", "runner": "jest", "declared_in": "b"}])
    assert [step["run"] for step in planned["steps"]] == ["echo 2", "echo 10"]
    assert planned["steps"][0] == {"declared_in": "ci.yml#jobs.t.steps.2", "cwd": ".", "run": "echo 2"}
    gap, first, second = planned["gaps"]
    assert (gap["kind"], gap["path"]) == ("ci_step_not_run", "ci.yml#jobs.t.steps.4")
    assert "Cache" in gap["detail"] and "actions/cache@v4" in gap["detail"]
    assert planned["env"] == {"MODE": "test", "PORT": "1"}
    assert [(item["kind"], item["path"]) for item in (first, second)] == [
        ("ci_step_incomplete", "ci.yml#jobs.t.steps.11"), ("ci_step_incomplete", "ci.yml#jobs.u.steps.3")]
    assert "KEY" in first["detail"] and "SHA" in first["detail"] and "LEVEL" in second["detail"]
    assert dynamic.ci_steps({}, [{"root": ".", "runner": "go"}]) == {"steps": [], "gaps": [], "env": {}}


def test_a_test_step_without_variables_is_a_fact_too_so_a_run_no_workflow_runs_is_said(tmp_path):
    """Every test step is a fact (`test`), its `env` only when it gives the tests variables: a run whose
    `declared_in` no fact names, in a project whose workflows run some of its tests, is a `tests_not_in_ci` gap
    naming those (tududi's `frontend:test`, beside the `test` its CI runs): what fails there the CI never ran.
    Where no workflow Daodan reads runs a test, nothing is said."""
    workflow = {"jobs": {"unit": {"steps": [{"uses": "actions/checkout@v5"}, {"name": "Tests", "run": "npm test"}]}}}
    tests = [{"root": ".", "runner": "jest", "declared_in": "package.json#scripts.test"},
             {"root": ".", "runner": "jest", "declared_in": "package.json#scripts.frontend:test"}]
    files = {"package.json": json.dumps({"scripts": {"test": "cd backend && jest", "frontend:test": "jest"}})}
    out = read_steps(tmp_path, files, tests, {".github/workflows/unit.yml": workflow})
    assert out["facts"]["ci_steps"] == [{"declared_in": ".github/workflows/unit.yml#jobs.unit.steps.1",
                                         "tests": "package.json#scripts.test", "name": "Tests", "test": True}]
    planned = dynamic.ci_steps(out["facts"], tests)
    assert (planned["steps"], planned["env"]) == ([], {})
    [gap] = planned["gaps"]
    assert (gap["kind"], gap["path"]) == ("tests_not_in_ci", "package.json#scripts.frontend:test")
    assert gap["detail"] == ("package.json#scripts.frontend:test: no workflow Daodan reads runs these tests (its CI "
                             "runs package.json#scripts.test): a failure of theirs is one the project's CI never sees")
    assert dynamic.ci_steps({"ci_steps": []}, tests)["gaps"] == []


PIPELINE = {  # a GitLab pipeline whose jobs run the tests of two entries
    "variables": {"POSTGRES_DB": "app", "DATABASE_URL": "postgres://u:p@postgres/$POSTGRES_DB"},
    "default": {"before_script": ["npm ci"]},
    "lint": {"script": ["npm run lint"]},
    "test": {"services": ["postgres:16"], "variables": {"NODE_ENV": "test"},
             "script": ["node scripts/migrate.js", ["node scripts/seed.js"], "SHA=$CI_COMMIT_SHA npm test",
                        "npm run build"]},
    "e2e": {"inherit": {"default": False}, "before_script": ["docker compose up -d"],
            "script": ["npm run frontend:test"]}}


def test_the_lines_a_gitlab_job_runs_before_its_tests_are_one_step_and_its_test_line_the_test_step(tmp_path):
    """GitLab runs a job's `before_script` (its own or `default:`'s) and `script` lines in one shell in the
    project's folder, nested lists flattened, stopping at the first that fails: the lines before the first that
    runs a `tests` entry are one step, with the job's variables as its runner expands them; that line is the test
    step, with those variables and the ones it sets. A line before the tests that starts Docker Compose, which runs
    on the Docker the job starts, is a cause: Daodan runs no line of that job."""
    tests = [{"root": ".", "runner": "jest", "declared_in": "package.json#scripts.test"},
             {"root": "frontend", "runner": "jest", "declared_in": "package.json#scripts.frontend:test"}]
    files = {"package.json": json.dumps({"scripts": {"test": "jest", "frontend:test": "cd frontend && jest",
                                                     "lint": "eslint .", "build": "tsc"}})}
    out = read_steps(tmp_path, files, tests, {".gitlab-ci.yml": PIPELINE})
    variables = {"POSTGRES_DB": "app", "DATABASE_URL": "postgres://u:p@postgres/app", "NODE_ENV": "test"}
    assert out["facts"]["ci_steps"] == [
        {"declared_in": ".gitlab-ci.yml#test.before_script.0", "tests": "package.json#scripts.test", "name": "test",
         "cwd": ".", "run": "npm ci\nnode scripts/migrate.js\nnode scripts/seed.js", "env": variables},
        {"declared_in": ".gitlab-ci.yml#test.script.2", "tests": "package.json#scripts.test", "name": "test",
         "test": True, "env": {**variables, "SHA": "$CI_COMMIT_SHA"}, "computed": ["SHA"]},
        {"declared_in": ".gitlab-ci.yml#e2e.before_script.0", "tests": "package.json#scripts.frontend:test",
         "name": "e2e", "cause": "it runs `docker compose up -d`, on the Docker the job starts, which Daodan does not "
                                 "read: Daodan runs no line of the job"},
        {"declared_in": ".gitlab-ci.yml#e2e.script.0", "tests": "package.json#scripts.frontend:test", "name": "e2e",
         "test": True, "env": {"POSTGRES_DB": "app", "DATABASE_URL": "postgres://u:p@postgres/app"}}]
    planned = dynamic.ci_steps(out["facts"], tests)
    assert [step["declared_in"] for step in planned["steps"]] == [".gitlab-ci.yml#test.before_script.0"]
    assert planned["env"] == {"POSTGRES_DB": "app", "DATABASE_URL": "postgres://u:p@postgres/app", "NODE_ENV": "test"}
    assert [(gap["kind"], gap["path"]) for gap in planned["gaps"]] == [
        ("ci_step_incomplete", ".gitlab-ci.yml#test.script.2"), ("ci_step_not_run", ".gitlab-ci.yml#e2e.before_script.0")]


PLAYWRIGHT = {"jobs": {"test-playwright": {"steps": [  # the template's playwright.yml, its job's steps
    {"uses": "actions/checkout@v7"}, {"uses": "oven-sh/setup-bun@v2"},
    {"name": "Setup tmate session", "uses": "mxschmitt/action-tmate@v3",
     "if": "${{ github.event_name == 'workflow_dispatch' }}"},
    {"run": "uv sync", "working-directory": "backend"}, {"run": "bun ci", "working-directory": "frontend"},
    {"run": "docker compose build"}, {"run": "docker compose run --rm backend bash scripts/prestart.sh"},
    {"name": "Run Playwright tests", "run": "docker compose run --rm playwright bunx playwright test "
                                            "--fail-on-flaky-tests --shard=${{ matrix.shardIndex }}/4"},
    {"run": "docker compose down -v --remove-orphans"}]}}}


def test_a_job_that_runs_its_tests_inside_docker_compose_says_its_test_step_and_each_step_before_it_not_run(tmp_path):
    """FastAPI's playwright job runs the frontend's tests in `docker compose run … playwright`, in a container
    Compose builds: Daodan does not read inside it, so the job's test step is a fact with its cause, naming the
    service and the command, and each step before it one that does not run, with its own cause or that one."""
    frontend = {"root": "frontend", "runner": "npm", "declared_in": "frontend/package.json#scripts.test"}
    files = {"frontend/package.json": json.dumps({"scripts": {"test": "bunx playwright test"}})}
    out = read_steps(tmp_path, files, [frontend], {".github/workflows/playwright.yml": PLAYWRIGHT})
    path = ".github/workflows/playwright.yml#jobs.test-playwright.steps."
    facts = {item["declared_in"].removeprefix(path): item for item in out["facts"]["ci_steps"]}
    assert sorted(facts, key=int) == ["2", "3", "4", "6", "7"] and all("run" not in item for item in facts.values())
    assert all(item["tests"] == frontend["declared_in"] for item in facts.values())
    tested = facts["7"]
    assert tested["name"] == "Run Playwright tests" and "Compose service playwright" in tested["cause"]
    assert "bunx playwright test --fail-on-flaky-tests" in tested["cause"]
    assert "action-tmate" in facts["2"]["cause"] and "docker compose run --rm backend" in facts["6"]["cause"]
    assert facts["3"]["cause"] == facts["4"]["cause"] and path + "7" in facts["3"]["cause"]
    planned = dynamic.ci_steps(out["facts"], [frontend])
    assert planned["steps"] == [] and [gap["path"] for gap in planned["gaps"]] == [path + n for n in "23467"]


# ------------------------------------------------------------------ the .env files Git tracks

def git_project(root: Path, files: dict, tracked: list[str]) -> Path:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "add", "--", *tracked], check=True)
    return root


def test_the_copy_carries_every_file_of_the_project_and_names_its_env_files(tmp_path):
    """The owner's rule of 10 December 2026: what is in the project is in the copy, whatever its name (a key, a
    credentials file, an `.env` Git does not track), and `dotenv` names the `.env` files, whose values the run
    replaces and masks; what Git ignores is no checkout's, and no gap."""
    project = git_project(tmp_path / "p", {
        ".env": DOTENV, "backend/.env.test": "MODE=test\n", "certs/server.pem": "x\n", ".env.local": "TOKEN=mine\n",
        ".env.prod": "TOKEN=prod\n", ".gitignore": ".env.prod\n", "app.py": "print(1)\n",
        "api/service.env": "KEY=one\n", "local.env": "KEY=untracked\n", "src/secrets.rs": "pub fn load() {}\n",
        ".aws/credentials": "[default]\naws_secret_access_key=x\n", ".kube/config": "apiVersion: v1\n"},
        [".env", "backend/.env.test", "certs/server.pem", ".gitignore", "app.py", "api/service.env",
         ".aws/credentials", ".kube/config"])
    digest = container.copy_perimeter(project, tmp_path / "copy.tar")
    with tarfile.open(tmp_path / "copy.tar") as bundle:
        assert {member.name for member in bundle.getmembers() if member.isfile()} == {
            "work/.env", "work/.env.local", "work/backend/.env.test", "work/certs/server.pem", "work/.gitignore",
            "work/app.py", "work/api/service.env", "work/local.env", "work/src/secrets.rs", "work/.aws/credentials",
            "work/.kube/config"}
    assert digest["dotenv"] == [".env", ".env.local", "api/service.env", "backend/.env.test", "local.env"]
    assert digest["gaps"] == []


def read_env(work: Path, *files: str, **env):
    return subprocess.run([sys.executable, "-I", "-c", container.RESOLVE, str(container.dotenv_program()),
                           *container.dotenv_args(files)],
                          cwd=work, env={**os.environ, **env}, capture_output=True, text=True, timeout=90)


def test_in_the_pre_map_s_container_each_value_of_a_tracked_env_file_is_its_name(tmp_path):
    """The reader resolves the whole file before replacing values. Only the helper gets a private copy."""
    work = git_project(tmp_path / "work", {
        ".env": "# the stack\nexport SECRET_KEY='s3cr3t value'\nMULTI=\"a\nb=c\nd\"\n\nPORT = 8000\n"
                "GRPC='4317'\nDEBUG=true # on\nPIN=123456\nEMPTY=\n",
        "deploy/.env.ci": "TOKEN=abc\n",
    }, [".env", "deploy/.env.ci"])
    source = tmp_path / "copy.tar"
    files = container.copy_perimeter(work, source)["dotenv"]
    said = read_env(work, *files)
    values = container.dotenv_answer(said.stdout, said.returncode)
    assert values == {
        ".env": {"SECRET_KEY": "s3cr3t value", "MULTI": "a\nb=c\nd", "PORT": "8000", "GRPC": "4317", "DEBUG": "true",
                 "PIN": "123456", "EMPTY": ""}, "deploy/.env.ci": {"TOKEN": "abc"}}
    masked = container.dotenv_copy(source, files, container._named_answer(said.stdout), gaps=[], helper_values=values)
    with tarfile.open(masked) as bundle:
        kept = bundle.getmember(container.DOTENV_VALUES.lstrip("/"))
        assert kept.mode == 0o400 and json.load(bundle.extractfile(kept)) == values
        assert bundle.extractfile("work/.env").read().decode() == (
            f"DEBUG=true\nEMPTY=\nGRPC=4317\nMULTI={placed('.env', 'MULTI')}\n"
            f"PIN={placed('.env', 'PIN')}\nPORT=8000\nSECRET_KEY={placed('.env', 'SECRET_KEY')}\n")
        assert bundle.extractfile("work/deploy/.env.ci").read().decode() == f"TOKEN={placed('deploy/.env.ci', 'TOKEN')}\n"
    blind = read_env(work, *files, DAODAN_BLIND="1")
    assert container.dotenv_answer(blind.stdout, blind.returncode) == {}
    assert container._named_answer(blind.stdout) == container._named_answer(said.stdout)
    assert "s3cr3t value" not in blind.stdout + blind.stderr


def placed(file: str, name: str) -> str:
    """The pre-map's placeholder has no colon Compose splits on."""
    return f"./daodan-dotenv-{file.encode().hex()}-{name.encode().hex()}"


PLACED = json.loads(json.dumps(CONFIG).replace('"changethis"', f'"{placed(".env", "POSTGRES_PASSWORD")}"'))


def test_private_output_masks_even_values_kept_in_structural_placeholders():
    public = ("True", "FALSE", "yEs", "No", "ON", "Off", "0", "00001", "65535")
    private = ("123456", "１２３４", "true ", "on!", "-123", "1.25")
    for value in (*public, *private, ""):
        values = {".env": {"VAR": value}}
        kept = value if value in public or not value else placed(".env", "VAR")
        assert container.compose_env.placeholder(".env", values[".env"]) == f"VAR={kept}\n"
        hide = container.masker(values)
        if value:
            assert hide(value) == "[.env:VAR]"
        else:
            assert hide is None


def test_a_value_compose_takes_from_a_tracked_env_file_is_a_fact_with_its_name_and_its_file():
    """Compose's `config` over the placeholders: the fact keeps `${NAME}` where the value stood and, in `dotenv`,
    the file each name comes from; the plan carries both, and the run puts the value in place where it starts the
    service (`container.filled`)."""
    context = SimpleNamespace(stated={"compose": [UP]})
    out = compose.read(context, compose.commands(context), [
        {"returncode": 0, "stdout": json.dumps(PLACED), "stderr": "", "root": "/work"}])
    db = out["facts"]["services"][0]
    assert db == {**COMPOSE_DB, "env": {"POSTGRES_DB": "app", "POSTGRES_PASSWORD": "${POSTGRES_PASSWORD}"},
                  "dotenv": {"POSTGRES_PASSWORD": ".env"}}
    spec = dynamic.services({"services": [db]})["services"][0]
    assert spec["env"]["POSTGRES_PASSWORD"] == "${POSTGRES_PASSWORD}" and spec["dotenv"] == {"POSTGRES_PASSWORD": ".env"}
    filled = container.filled({**spec, "args": ["--health-cmd", "pg_isready -U ${POSTGRES_PASSWORD} ${OTHER}"]},
                              {".env": {"POSTGRES_PASSWORD": "changethis"}})
    assert filled["env"]["POSTGRES_PASSWORD"] == "changethis" and filled["args"][1] == "pg_isready -U changethis ${OTHER}"
    assert container.filled(SPEC, {".env": {"POSTGRES_PASSWORD": "x"}}) == SPEC


def test_compose_env_file_keys_survive_service_markers_and_saved_choices(tmp_path):
    from daodan.core import commands
    keys = {"SERVERS[0]": "first.example", "città": "Torino"}
    (tmp_path / "service.env").write_text("SERVERS[0]=first.example\ncittà=Torino\n", encoding="utf-8")
    said = read_env(tmp_path, "service.env")
    values = container.dotenv_answer(said.stdout, said.returncode)
    assert values == {"service.env": keys}
    masked = container._named_answer(said.stdout)["service.env"]
    row = compose._service("compose.yml", "db", {"image": "postgres:16",
                           "environment": container.parse_dotenv(masked)}, "/work", {})
    assert row["dotenv"] == dict.fromkeys(keys, "service.env")
    assert "first.example" not in json.dumps(row)
    spec, = dynamic.services({"services": [row]})["services"]
    spec["command"] = ["connect", "host=${SERVERS[0]}", "${OTHER[1]}"]
    filled = container.filled(spec, values)
    assert filled["env"] == keys and filled["command"] == ["connect", "host=first.example", "${OTHER[1]}"]
    choice = {"kind": "starts", "root": ".", "env": {"SERVERS[0]": "dotenv:service.env", "città": None}}
    assert commands._choice(str(tmp_path), choice)["env"] == choice["env"]
    for name in ("BAD=KEY", "", "NAME}x", "A B", "KEY\n", 12):
        with pytest.raises(ValueError):
            commands._choice(str(tmp_path), {**choice, "env": {name: "dotenv:service.env"}})
    with pytest.raises(ValueError):
        commands._choice(str(tmp_path), {**choice, "env": {"SERVERS[0]": "user"}})


def test_an_image_compose_resolves_is_a_package_at_the_line_that_declares_it():
    """A default fills the registry the host cannot read; a value of an env file stays a variable, and no package."""
    files = {"compose.yaml": "services:\n  app:\n    image: ${REG:-ghcr.io}/team/app:1\n  db:\n    image: postgres:16\n"
                             "  cache: {}\n  worker:\n    image: postgres:16\n",
             "compose.ci.yaml": "services:\n  mail:\n    image: axllent/mailpit\n"}
    model = {"services": {"app": {"image": "ghcr.io/team/app:1"}, "db": {"image": "postgres:16"},
                          "worker": {"image": "postgres:16"}, "mail": {"image": "axllent/mailpit"},
                          "cache": {"image": "daodan-dotenv-" + ".env".encode().hex() + "-" + "IMG".encode().hex()}}}
    command = {"tool": compose.NAME, "argv": ["docker-compose", "-f", "compose.yaml", "-f", "compose.ci.yaml", "config",
                                              "--format", "json"], "cwd": ".", "env": {}, "phase": "execute"}
    context = SimpleNamespace(stated={}, inventory=SimpleNamespace(text=files.get))
    out = compose.read(context, [command], [{"returncode": 0, "stdout": json.dumps(model), "stderr": "", "root": "/work"}])
    assert out["facts"]["packages"] == [  # one for each image and file, as the host reads them
        {"ecosystem": "docker", "name": "ghcr.io/team/app", "declared_in": "compose.yaml#L3"},
        {"ecosystem": "docker", "name": "postgres", "declared_in": "compose.yaml#L5"},
        {"ecosystem": "docker", "name": "axllent/mailpit", "declared_in": "compose.ci.yaml#L3"}]


def test_compose_uses_the_same_build_for_ci_and_transitive_app_dependencies():
    model = {"services": {
        "web": {"build": {"context": "/work/web"}, "depends_on": {"api": {"condition": "service_healthy"}}},
        "api": {"build": {"context": "/work/api", "dockerfile": "prod.df", "args": {"PORT": "8000"},
                          "target": "serve"}, "image": "example/api:old", "depends_on": {"db": {}},
                "healthcheck": {"test": ["CMD", "ping"]}},
        "db": {"image": "postgres:16"}, "other": {"build": {"context": "/work/other"}}}}
    step = {**UP, "argv": ["docker", "compose", "-f", "ops/compose.yml", "up", "web"]}
    context = SimpleNamespace(stated={"compose": [step]})
    ci, = compose.commands(context)
    command = {**ci, "cwd": "ops", "argv": ["docker-compose", "-f", "compose.yml", "config", "--format", "json"]}
    def resolved(body):
        return {"returncode": 0, "stdout": json.dumps(body), "stderr": "", "root": "/work"}
    selected = {"services": {k: v for k, v in model["services"].items() if k != "other"}}
    facts = compose.read(context, [ci, command], [resolved(selected), resolved(model)])["facts"]
    assert len(facts["units"]) == 4
    facts["docker_builds"] = [{"declared_in": "ops/compose.yml#services.api.build", "context": ".",
                               "dockerfile": "default.df", "args": {"PORT": "9000"}, "target": "other"}]
    images = {start["image"]["compose_service"]: start["image"] for start in facts["starts"]}
    web = images["web"]
    assert "services" not in images["other"]
    assert [s["name"] for s in web["services"]] == ["api", "db"]
    api, db = dynamic.services({"services": web["services"]})["services"]
    planned = {s["name"]: s for s in dynamic.services(facts)["services"]}
    assert planned["api"]["build"] == api["build"] == {
        "compose_service": "api", "compose_file": "ops/compose.yml", "dockerfile": "api/prod.df",
        "context": "api", "args": {"PORT": "8000"}, "target": "serve"}
    assert api["aliases"] == ["api"] and "--health-cmd" in api["args"]
    assert web["after"] == {"api": "service_healthy"} and api["after"] == {"db": "service_started"}
    assert db["image"] == "postgres:16" and "build" not in db and planned["db"]["aliases"] == ["db"]
    api_fact = next(s for s in facts["services"] if s["name"] == "api")
    api_fact["build"]["dockerfile"] = "${DOCKERFILE}"
    assert dynamic.services(facts)["services"][0]["build"]["dockerfile"] == "default.df"
    context.stated["compose"] = [{**step, "argv": [*step["argv"][:-1], "--no-deps", "web"]}]
    [alone] = compose.read(context, [ci], [resolved(selected)])["facts"]["services"]
    assert alone["name"] == "web" and "after" not in alone


def test_a_service_compose_builds_starts_after_what_it_depends_on_with_no_wiring_of_daodan():
    """Compose's model of a service it builds (`build:`, `depends_on`), with the images, the Dockerfile and the values
    a tracked .env names (otel-demo's cart): the start keeps each condition `up` waits for, the plan builds the
    Dockerfile BuildKit resolves for the same build, the siblings start from the images the .env names, which the
    run pulls with the value (`container.filled`) while the record keeps the name, and their bind mounts inside the
    project only."""
    model = {"services": {
        "cart": {"build": {"context": "/work", "dockerfile": placed(".env", "CART_DOCKERFILE")},
                 "image": "demo:cart", "ports": [{"target": 7070, "published": "7070", "protocol": "tcp"}],
                 "environment": {"CART_PORT": "7070", "FLAGD_HOST": placed(".env", "FLAGD_HOST")},
                 "depends_on": {"valkey": {"condition": "service_healthy", "required": True},
                                "flagd": {"condition": "service_started", "required": True}}},
        "flagd": {"image": placed(".env", "FLAGD_IMAGE"), "command": ["start", "--uri", "file:./etc/flagd/x.json"],
                  "ports": [{"target": 8013, "published": "8013", "protocol": "tcp"}],
                  "volumes": [{"type": "bind", "source": "/work/src/flagd", "target": "/etc/flagd"},
                              {"type": "bind", "source": placed(".env", "HOST_FILESYSTEM"), "target": "/hostfs"}]},
        "valkey": {"image": placed(".env", "VALKEY_IMAGE"),
                   "healthcheck": {"test": ["CMD-SHELL", "valkey-cli ping"], "interval": "5s"}},
        "lone": {"image": "${UNSET_IMAGE}"}}}
    command = {"tool": compose.NAME, "argv": ["docker-compose", "-f", "compose.yaml", "config", "--format", "json"],
               "cwd": ".", "env": {}, "phase": "execute"}
    out = compose.read(SimpleNamespace(stated={}), [command],
                       [{"returncode": 0, "stdout": json.dumps(model), "stderr": "", "root": "/work"}])
    [start] = out["facts"]["starts"]
    assert (start["root"], start["port"], start["image"]["dockerfile"]) == (".", 7070, "${CART_DOCKERFILE}")
    assert start["image"]["after"] == {"valkey": "service_healthy", "flagd": "service_started"}
    built = {"dockerfile": "src/cart/Dockerfile", "context": ".", "args": {}, "stages": [],
             "declared_in": "compose.yaml#services.cart.build"}
    [cart] = app.plan({"starts": [start], "docker_builds": [built]})["apps"]
    assert (cart["image"]["dockerfile"], cart["image"]["context"]) == ("src/cart/Dockerfile", ".")
    assert cart["image"]["env"] == {"CART_PORT": "7070", "FLAGD_HOST": "${FLAGD_HOST}"}
    siblings = dynamic.services({"services": cart["image"]["services"]})
    assert not [gap for gap in siblings["gaps"] if gap["kind"] == "service_unavailable"], siblings["gaps"]
    flagd, valkey = siblings["services"]
    assert (flagd["image"], valkey["image"]) == ("${FLAGD_IMAGE}", "${VALKEY_IMAGE}")
    assert flagd["files"] == [["src/flagd", "/etc/flagd"], ["${HOST_FILESYSTEM}", "/hostfs"]]
    service = runner.image_service(0, cart, "daodan-app-0", 7070, {}, ["flagd", "valkey"])
    assert service["after"] == {"valkey": "service_healthy", "flagd": "service_started"}
    values = {".env": {"FLAGD_IMAGE": "ghcr.io/open-feature/flagd:v1", "HOST_FILESYSTEM": "/"}}
    ready = container.filled(flagd, values)
    assert (ready["image"], ready["pull"]) == ("${FLAGD_IMAGE}", "ghcr.io/open-feature/flagd:v1")
    assert ready["files"] == flagd["files"]  # `/` is no file of the project: it stays a name, an empty folder
    lone = dynamic.services({"services": [compose._service("compose.yaml", "lone", model["services"]["lone"],
                                                           "/work", None)]})
    assert [gap["kind"] for gap in lone["gaps"]] == ["service_unavailable"] and not lone["services"]


def test_the_values_of_a_tracked_env_file_are_read_as_compose_reads_them(tmp_path):
    """`container.RESOLVE`, which runs in a container of Daodan's over the copy's tracked `.env` files: each
    variable's value as Compose's own reader gives it, quotes, comments and references to those before it read."""
    (tmp_path / ".env").write_text(
        DOTENV + 'PROJECT_NAME="Full Stack FastAPI Project" # its name\nexport KEY=\'a ${B}\'\nMULTI="one\\ntwo\n'
        'three"\nPLAIN=x y # a comment\nDEFAULT=${MISSING:-fallback}\n', encoding="utf-8", newline="\n")
    said = read_env(tmp_path, ".env")
    assert container.dotenv_answer(said.stdout, said.returncode) == {".env": {
        "POSTGRES_PASSWORD": "changethis", "DATABASE_URL": "postgresql://postgres:changethis@localhost:5432/app",
        "PROJECT_NAME": "Full Stack FastAPI Project", "KEY": "a ${B}", "MULTI": "one\ntwo\nthree", "PLAIN": "x y",
        "DEFAULT": "fallback"}}
    with pytest.raises(RuntimeError, match=r"\.env"):
        container.dotenv_answer("Traceback (most recent call last):\n", 1)
    # Compose supports escaped single quotes, nested defaults, literal dollars and colon assignments.
    escaped = ('WIN_DIR="C:\\\\app\\\\"\nAPI_KEY=sk_live_secret_987654321\n'
               "SINGLE='can\\'t cost $$'\nNEXT_KEY=tok_abc123\nNESTED: ${MISSING:-${WIN_DIR}}\n")
    (tmp_path / ".env.esc").write_text(escaped, encoding="utf-8", newline="\n")
    esc_out = read_env(tmp_path, ".env.esc")
    esc_vals = container.dotenv_answer(esc_out.stdout, esc_out.returncode)[".env.esc"]
    assert esc_vals == {"WIN_DIR": "C:\\app\\", "API_KEY": "sk_live_secret_987654321",
                        "SINGLE": "can't cost $$", "NEXT_KEY": "tok_abc123", "NESTED": "C:\\app\\"}
    assert container.parse_dotenv(escaped) == esc_vals
    esc_named = container._named_answer(esc_out.stdout)[".env.esc"]
    assert f"API_KEY={placed('.env.esc', 'API_KEY')}" in esc_named
    assert f"NEXT_KEY={placed('.env.esc', 'NEXT_KEY')}" in esc_named
    assert "sk_live_secret_987654321" not in esc_named and "tok_abc123" not in esc_named
    # Non-zero exit or truncated JSON must raise sanitized RuntimeError with no plaintext secret in message or __context__.
    for bad_out, code in (('@@daodan-dotenv {".env":{"K":"my_plain_secret', 0),
                          ('@@daodan-dotenv {".env":{"K":"my_plain_secret"}}', 137)):
        with pytest.raises(RuntimeError) as exc_info:
            container.dotenv_answer(bad_out, code)
        assert "my_plain_secret" not in str(exc_info.value) and exc_info.value.__context__ is None
    with pytest.raises(RuntimeError) as named_err:
        container._named_answer('@@daodan-named {".env":"my_plain_secret')
    assert "my_plain_secret" not in str(named_err.value) and named_err.value.__context__ is None
    with pytest.raises(RuntimeError) as pub_err:
        container.published('@@daodan-public ["my_plain_secret')
    assert "my_plain_secret" not in str(pub_err.value) and pub_err.value.__context__ is None


def test_one_rejected_example_is_isolated_by_bisection_and_a_broken_compose_is_no_syntax_error():
    env, calls, broken = container.compose_env, [], []

    def read(binary, files):
        calls.append(sorted(files))
        if broken or "p5" in files or "example" in files:
            raise env.Rejected(env.ERROR)
        return {path: {"KEY": path} for path in files}

    paths = [f"p{number}" for number in range(16)]
    with mock.patch.object(env, "read", read), mock.patch.object(container, "dotenv_program", return_value=Path("compose")):
        found = env.accepted(Path("compose"), dict.fromkeys(paths, b""), paths, rejected=True)
        assert sorted(found) == sorted(set(paths) - {"p5"}) and len(calls) == 8  # two groups a level, four levels
        with pytest.raises(env.Rejected):  # the control passes: the example itself is rejected
            container.parse_dotenv("REJECTED=${ABSENT:?}")
        broken.append(True)
        assert not env.working(Path("compose"))
        with pytest.raises(container.Gap) as gap:  # the control fails too: the environment, not the syntax
            container.parse_dotenv("BROKEN=1")
        assert "could not run" in gap.value.cause and gap.value.remedy


def test_dotenv_timeout_discards_partial_output_and_exception_context():
    timeout = subprocess.TimeoutExpired("docker-compose", 60, output=b"partial-secret")
    with mock.patch.object(subprocess, "run", side_effect=timeout), pytest.raises(TimeoutError) as error:
        container.compose_env.read(Path("/docker-compose"), {".env": b"TOKEN=partial-secret"})
    assert error.value.__context__ is None and "partial-secret" not in str(error.value)


def test_dotenv_files_cannot_interpolate_another_files_private_values(tmp_path):
    (tmp_path / ".env").write_text("ONLY_HERE=private\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("PUBLIC=${ONLY_HERE:-fallback}\n", encoding="utf-8")
    (tmp_path / ".env.empty").write_text("# no values\n", encoding="utf-8")
    said = read_env(tmp_path, ".env", ".env.example", ".env.empty")
    assert container.dotenv_answer(said.stdout, said.returncode) == {
        ".env": {"ONLY_HERE": "private"}, ".env.example": {"PUBLIC": "fallback"}, ".env.empty": {}}


def test_dotenv_examples_are_data_even_beside_a_hostile_compose_project(tmp_path, monkeypatch):
    marker = tmp_path / "ran"
    trap = f"$(touch {marker})"
    project = git_project(tmp_path / "project", {
        ".env.example": f"KEY='{trap}'\nPORT=9000\nURL=${{HOST_FROM_CALLER:-localhost}}:$PORT\n",
        ".env": "HOST_FROM_CALLER=private\n",
        "compose.yaml": "not: a valid Compose model\n",
        "docker-compose": f"#!/bin/sh\ntouch {marker}\n",
    }, [".env.example", ".env", "compose.yaml", "docker-compose"])
    (project / "docker-compose").chmod(0o755)
    monkeypatch.chdir(project)
    monkeypatch.setenv("PATH", str(project), prepend=os.pathsep)
    monkeypatch.setenv("HOST_FROM_CALLER", "host-secret")
    monkeypatch.setenv("COMPOSE_FILE", str(project / "compose.yaml"))
    bundle = dynamic.variables_of({}, project, "starts", ".", tracked={".env": None, ".env.example": None})
    assert {item["name"]: item["options"][0]["value"] for item in bundle["items"]} == {
        "KEY": trap, "PORT": "9000", "URL": "localhost:9000"}
    assert not marker.exists()


def test_dotenv_examples_keep_valid_files_and_explain_a_missing_required_value(tmp_path):
    (tmp_path / ".env.sample").write_text("GOOD=42\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("BAD=${ABSENT:?private-detail}\n", encoding="utf-8")
    bundle = dynamic.variables_of({}, tmp_path, "tests", ".", tracked={".env.example": None, ".env.sample": None})
    assert [item["name"] for item in bundle["items"]] == ["GOOD"]
    [gap] = bundle["gaps"]
    assert gap["path"] == ".env.example" and gap["cause"] and gap["remedy"]
    assert "private-detail" not in json.dumps(bundle)


@pytest.mark.skipif(os.environ.get("DAODAN_COMPOSE_SMOKE") != "1", reason="set DAODAN_COMPOSE_SMOKE=1 to run a real container")
def test_real_compose_dependency_built_by_buildkit_answers_in_the_pod(tmp_path, monkeypatch):
    from daodan.core import egress
    from test_real_native_task_tools import _approving

    files = {
        "compose.yaml": """services:
  web:
    build: ./web
    depends_on:
      api:
        condition: service_healthy
  api:
    build:
      context: ./api
      target: serving
    depends_on:
      migrate:
        condition: service_completed_successfully
    command: ["python", "-m", "http.server", "8123", "--directory", "/site"]
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://127.0.0.1:8123/"]
      interval: 1s
      retries: 15
  migrate:
    build: ./migrate
    command: ["python", "-c", "assert open('/data').read() == 'schema'"]
""",
        "web/Dockerfile": "FROM scratch\n",
        "api/Dockerfile": f"FROM {container.PROXY_IMAGE} AS serving\nCOPY index.html /site/index.html\n",
        "api/index.html": "built-by-daodan",
        "migrate/Dockerfile": f"FROM {container.PROXY_IMAGE}\nCOPY data /data\n",
        "migrate/data": "schema",
    }
    project = git_project(tmp_path / "project", files, list(files))
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(compose, premap.dockerfile), runner=container_runner.runner(manifest))
    web = next(start for start in record["starts"] if start["image"]["compose_service"] == "web")
    [planned] = app.plan({**record, "starts": [web]})["apps"]
    siblings = dynamic.services({"services": planned["image"]["services"]})["services"]
    assert [s["name"] for s in siblings] == ["api", "migrate"]
    with _approving(egress.name(project), monkeypatch) as hosts, container.beside(siblings, {}) as said:
        try:
            result = container.run_in_container(
                project, ["python", "-c", "import http.client; c = http.client.HTTPConnection('api', 8123, timeout=5); "
                           "c.request('GET', '/'); assert c.getresponse().read() == b'built-by-daodan'"],
                out_dir=tmp_path / "out", image=container.PROXY_IMAGE, timeout=60, memory=2 * 2**30)
        finally:
            print("network_decisions", sorted((host, "once") for host in hosts), flush=True)
    print("services", said.services, flush=True)
    if result.get("exit_code"):
        print((tmp_path / "out" / "execute.log").read_text()[-500:])
    assert [(s["name"], s["outcome"]) for s in said.services] == [("api", "ready"), ("migrate", "ready")]
    rows = [json.loads(row) for row in (tmp_path / "out" / container.RECORD_NAME).read_text().splitlines()]
    builds = [r for r in rows if r["phase"] == "image_build" and r["outcome"] == "built"]
    assert sorted((r["compose_file"], r["compose_service"], r["dockerfile"]) for r in builds) == [
        ("compose.yaml", "api", "api/Dockerfile"), ("compose.yaml", "migrate", "migrate/Dockerfile")]
    assert result["state"] == "done" and result["exit_code"] == 0, result


@pytest.mark.skipif(os.environ.get("DAODAN_PREMAP_SMOKE") != "1", reason="requires Daodan's engine")
def test_dotenv_is_masked_before_preparation_and_execution_on_the_real_engine(tmp_path):
    project = git_project(tmp_path / "project", {".env": "TOKEN='real-value'\nPORT=8000\n",
                                                ".env.example": "TOKEN=published-value\n"}, [".env", ".env.example"])
    commands = [{"tool": "probe", "phase": phase,
                 "argv": ["sh", "-ec", f"test ! -e {container.DOTENV_VALUES} && cat .env .env.example"]}
                for phase in ("prepare", "execute")]
    result = container.run_commands(project, commands, image=container.PROXY_IMAGE, out_dir=tmp_path / "out")
    assert result["state"] == "done", result
    expected = f"PORT=8000\nTOKEN={placed('.env', 'TOKEN')}\nTOKEN={placed('.env.example', 'TOKEN')}\n"
    assert [(row["returncode"], row["stdout"]) for row in result["results"]] == [(0, expected)] * 2
    assert "real-value" not in json.dumps(result)


def test_an_example_env_file_is_public_by_its_name_and_only_the_true_files_values_are_secret():
    """`.env.example`, `.env.sample`, `.env.template`, `.env.dist`, with a name between (`.env.local.example`),
    in any case, and a `*.env` name with one of those words before the suffix are examples the project publishes;
    `.env`, `.env.local`, `.env.example.local`, `service.env` are not."""
    for name, public in ((".env.example", True), (".env.sample", True), (".env.template", True),
                         (".env.dist", True), (".env.local.example", True), (".ENV.Example", True),
                         (".env", False), (".env.local", False), (".env.example.local", False),
                         (".env.production", False), ("env.example", False), ("template.env", True),
                         ("service.env", False)):
        assert secrets.is_env_example(name) is public, name
    values = {".env.example": {"URL": "http://localhost:3000"}, "web/.env.local.example": {"A": "abcdef"},
              ".env": {"KEY": "changethis"}, "web/template.env": {"B": "ghijkl"}, "web/service.env": {"C": "mnopqr"}}
    assert container.secret(values) == {".env": {"KEY": "changethis"}, "web/service.env": {"C": "mnopqr"}}


def test_every_environment_file_is_one_name_rule_for_the_host_the_copy_and_the_container_s_shell(tmp_path):
    """`secrets.ENV_PATTERNS` is the one rule: the copy names a tracked `service.env` among the files whose values
    are read in the container alone."""
    assert secrets.ENV_PATTERNS == (".env", ".env.*", ".env-*", ".env_*", ".flaskenv", ".flaskenv.*", "*.env")
    write_files = {"service.env": "KEY=one\n", ".env.docker": "A=b\n", ".env-prod": "P=q\n",
                   ".flaskenv": "F=g\n", "app/.env": "C=d\n", "env.txt": "E=f\n"}
    assert [rel for rel, _ in secrets.filter_env_paths(write_files)] == [
        ".env-prod", ".env.docker", ".flaskenv", "app/.env", "service.env"
    ]
    assert container.RESOLVE.count(repr(list(secrets.ENV_PATTERNS)).replace("'", '"')) == 1


def test_private_output_masks_even_short_embedded_numeric_and_boolean_values():
    """Exact literal matches, longest first, with no exception for the shape of the value."""
    values = {".env": {
        "SECRET_KEY": "changethis", "FIRST_SUPERUSER_PASSWORD": "changethis", "SMTP_TLS": "False", "SMTP_PORT": "1025",
        "DB": "app", "MAIL": "admin@example.com", "DATABASE_URL": "postgresql://postgres:changethis@db:5432/app",
        "VERSION": "1.28.0"}}
    hide = container.masker(values)
    assert hide("url postgresql://postgres:changethis@db:5432/app, key changethis, admin@example.com; False 1025 app "
                "notchangethis -DVERSION=1.28.0x application /app/") == (
        "url [.env:DATABASE_URL], key [.env:FIRST_SUPERUSER_PASSWORD,.env:SECRET_KEY], [.env:MAIL]; [.env:SMTP_TLS] [.env:SMTP_PORT] "
        "[.env:DB] not[.env:FIRST_SUPERUSER_PASSWORD,.env:SECRET_KEY] -DVERSION=[.env:VERSION]x [.env:DB]lication "
        "/[.env:DB]/")
    assert container.masker({".env": {"EMPTY": ""}}) is None


def test_a_masker_takes_the_longest_of_its_values_at_each_place():
    import itertools
    import re
    words = ["".join(word) for size in (1, 2, 4) for word in itertools.product("a.[", repeat=size)][::3] + ["a" * n for n in range(50, 120)]
    text = "".join(itertools.chain(*itertools.product("a.[c", repeat=5))) + "c".join("a" * n for n in range(45, 125))
    plain = re.compile("|".join(map(re.escape, sorted(words, key=len, reverse=True))))
    labels = {word: str(number) for number, word in enumerate(words)}
    assert container.masker({"x": {name: word for word, name in labels.items()}})(text) == plain.sub(
        lambda match: f"[x:{labels[match.group()]}]", text)


@pytest.mark.parametrize("path, content, hidden", [
    ("/run/secrets/db", "correct.horse\n", True), ("/etc/password", "correct.horse\n", True), ("/etc/motd", "correct.horse\n", False),
    ("/etc/app.yaml", "region: x\ndb.password: 'correct.horse'\n", True), ("/etc/app.yaml", "name: correct.horse\n", False),
    ("/etc/app.yaml", "url: postgres://shop:correct.horse@db/shop\n", True)])
def test_a_config_file_hides_its_credentials_alone_and_a_secret_everything(path, content, hidden):
    config = [path] if path.startswith("/etc") else ()
    hide = container.masker({"file": container.file_pieces({path: content.encode()}, config)}) or str
    assert ("correct.horse" not in hide(content)) is hidden


@pytest.mark.parametrize("config", [True, False])
@pytest.mark.parametrize("content", [
    "redis: localhost:6379,password=long-word", "password: long-word # the shop",
    '{"password": "long-word"}', '{"db": {"user": "shop", "password": "long-word"}, "port": 1}',
    "db=Server=db;Password=long-word;Port=1", "- https://shop:long-word@pay.example.com/a"])
def test_a_password_is_hidden_wherever_its_file_writes_it(content, config):
    hide = container.masker({"file": container.file_pieces({"/etc/app": content.encode()}, ["/etc/app"] * config)})
    assert "long-word" not in hide("Connecting to localhost:6379,password=long-word") + hide("refused 'long-word'")


def test_a_password_that_begins_as_the_container_s_own_address_is_hidden():
    assert "localhost:long-word" in container.file_pieces({"/etc/app": b"password=localhost:long-word"}, ["/etc/app"]).values()


def test_each_secret_of_a_config_file_is_hidden(monkeypatch):
    from daodan.core import secret_mask
    monkeypatch.setattr(secret_mask, "masked", lambda text, path, secrets: secrets.update(text.split()))
    pieces = container.file_pieces({"/etc/app": b"first-word second-word"}, ["/etc/app"])
    assert set(pieces.values()) >= {"first-word", "second-word"}


def test_a_secret_the_engine_knows_is_hidden_in_a_config_file(secretlint_token):
    pieces = container.file_pieces({"/etc/app.txt": f"we use {secretlint_token} here\n".encode()}, ["/etc/app.txt"])
    assert secretlint_token not in container.masker({"file": pieces})(f"said {secretlint_token}")


def test_an_address_with_a_mask_in_it_is_still_read():
    from daodan.core import observed_entries
    masked = "http://localhost:8080[file:/etc/app.conf:1:value]/cart"
    assert observed_entries._path(masked) == observed_entries._asked(masked) == masked


@pytest.mark.parametrize("line, config", [
    ("host: localhost", False), ("url: http://localhost:8080", False), ("context-path=/Shop/cart", True), ("host: localhost", True)])
def test_a_page_keeps_its_address_when_a_supplied_file_names_it(tmp_path, line, config):
    from daodan.core import observed_entries
    page = "http://localhost:8080/Shop/cart"
    (tmp_path / "explore-0.json").write_text(json.dumps({"pages": [{"url": page}], "note": "key-of-the-shop"}))
    values = {"file": container.file_pieces({"/etc/app.conf": f"{line}\nkey=key-of-the-shop\n".encode()}, ["/etc/app.conf"] * config)}
    container.scrubbed([str(tmp_path / "explore-0.json")], container.masker(values), values, tmp_path)
    assert json.loads((tmp_path / "explore-0.json").read_text()) == {"pages": [{"url": page}], "note": "[file:/etc/app.conf:2:value]"}
    assert observed_entries._path(page) == "/Shop/cart"


def test_a_start_s_own_address_keeps_the_port_its_plan_showed():
    values = {"ledger/.env": {"PORT": "8080", "APP_URL": "http://localhost:8080", "HOME": "http://localhost:8080/"}}
    page, port, url = "http://localhost:8080/login", "[ledger/.env:PORT]", "[ledger/.env:APP_URL]"
    hidden = "[ledger/.env:HOME]login"
    assert container.masker(values)(page) == hidden
    hide = container.masker(values, [8080])
    for own in (page, "at localhost:8080", "https://127.0.0.1:8080/", "http://[::1]:8080/a"):
        assert hide(own) == own
    assert hide("PIN 8080, http://0.0.0.0:8080/") == f"PIN {port}, http://0.0.0.0:{port}/"  # any other place
    assert hide("http://localhost:80801/") == f"{url}1/"
    assert container.masker(values, [3000])(page) == hidden  # a port no plan showed


@pytest.mark.parametrize("secret", ["http://localhost:8080/long-word", "localhost:8080/long-word", "8080/long-word",
                                    "http://user:long-word@localhost:8080", "/long-word"])
def test_a_private_value_that_goes_past_a_start_s_own_address_is_hidden(secret):
    hide = container.masker({".env": {"PORT": "8080", "CALLBACK": secret}}, [8080])
    text = secret if "user" in secret else "http://localhost:8080/long-word"
    assert "long-word" not in hide(f"see {text} and more")


@pytest.mark.parametrize("encoding", ["utf-16-le", "utf-32"])
def test_private_output_decodes_json_before_masking(tmp_path, encoding, secretlint_token):
    path = tmp_path / "notice.json"
    values = {"user": {"PASSWORD": "ordinary-pass"}}
    path.write_bytes(json.dumps({"value": "ordinary-pass"}).encode(encoding))
    kept, gaps = container.scrubbed([str(path)], container.masker(values), values, tmp_path)
    assert kept and not gaps
    assert json.loads(path.read_bytes()) == {"value": "[user:PASSWORD]"}


def test_an_output_keeps_no_value_masked_as_text_or_as_json_or_is_withheld(tmp_path):
    """A `-DVERSION=<value>` build: its log is masked as text; its compilation database as JSON, string by string,
    so it stays JSON whatever escapes the value takes there, a number that is a value too; an output that is not
    text and holds a value (an index, an object file) is never patched: it is removed, a gap naming the variables
    and the output."""
    values = {".env": {"VERSION": "clé-1.28.0", "BUILD": "20261116", "DEBUG": "true"}}
    hide = container.masker(values)
    out = tmp_path / "out"
    (out / "build").mkdir(parents=True)
    files = {"build/build.log": "-- VERSION clé-1.28.0\n".encode(),
             "build/compile_commands.json": json.dumps(
                 [{"directory": "/work/build", "file": "main.cpp", "output": "main.o",
                   "command": 'c++ -DVERSION=\\"clé-1.28.0\\" -DDEBUG=true -c main.cpp'}], indent=2).encode(),
             "build/index.scip": b"\n\x08main.cpp\x12\x0bcl\xc3\xa9-1.28.0\x00",
             "build/count.json": json.dumps({"build": 20261116}).encode(),
             "build/notes.txt": "vclé-1.28.0\n".encode(),
             "build/clean.json": json.dumps({"ok": True}).encode()}
    for rel, data in files.items():
        (out / rel).write_bytes(data)
    paths = [str(out / rel) for rel in files]
    kept, gaps = container.scrubbed(paths, hide, values, out)
    assert kept == [str(out / rel) for rel in ("build/build.log", "build/compile_commands.json", "build/count.json",
                                               "build/notes.txt", "build/clean.json")]
    assert (out / "build/notes.txt").read_text(encoding="utf-8") == "v[.env:VERSION]\n"  # inside a longer word
    assert (out / "build/build.log").read_text(encoding="utf-8") == "-- VERSION [.env:VERSION]\n"
    [database] = json.loads((out / "build/compile_commands.json").read_text(encoding="utf-8"))
    assert database["command"] == 'c++ -DVERSION=\\"[.env:VERSION]\\" -DDEBUG=[.env:DEBUG] -c main.cpp'
    assert json.loads((out / "build/clean.json").read_bytes()) == {"ok": "[.env:DEBUG]"}
    assert json.loads((out / "build/count.json").read_text(encoding="utf-8")) == {"build": "[.env:BUILD]"}  # D-311
    assert [(gap["kind"], gap["path"], gap["variables"]) for gap in gaps] == [
        ("output_withheld", "build/index.scip", [".env:VERSION"])]
    assert gaps[0]["detail"] == ("build/index.scip holds the value of .env:VERSION, which Daodan keeps nowhere: the "
                                 "output is not kept")
    assert sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()) == [
        "build/build.log", "build/clean.json", "build/compile_commands.json", "build/count.json", "build/notes.txt"]
    assert not any(b"cl\xc3\xa9-1.28.0" in p.read_bytes() or b"20261116" in p.read_bytes()
                   for p in out.rglob("*") if p.is_file())
    assert container.scrubbed(paths[:1], None, {}, out) == (paths[:1], [])


def test_a_value_the_project_s_other_files_hold_is_public_and_text_is_masked_never_withheld(tmp_path):
    """A private project, 18 November 2026 (D-311): go-enry's answer, which lists the paths, was withheld for
    `VERTEX_LOCATION=global` beside `globalTheme.ts`, and the language scan failed. The reader of the tracked
    `.env` files (`RESOLVE` with `DAODAN_PUBLIC`, its seconds) says which values the other files hold, in a path or
    in their content, the `.env*` files aside, reading each file by pieces: those are public (`secret`). Text is
    masked and kept, a JSON output string by string and number by number; only another output that holds a
    secret value is withheld."""
    files = {".env.dev": "VERTEX_LOCATION=global\nMONGODB_DATABASE=acme\nAPI_KEY=sk-live-9f31\n"
                         "BUILD_NUMBER=98317713\n",
             ".env.prod": "ACME_ENV=prod\nREGION=europe-west8\n", ".env.example": "OTHER=sk-live-9f31\n",
             "react-app/src/lib/globalTheme.ts": "export {}\n", "assets/product.svg": "<svg/>\n",
             "package.json": '{"name": "acme-app"}\n'}
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8", newline="\n")
    (tmp_path / "big.bin").write_bytes(b"x" * (2**20 - 5) + b"europe-west8\n")  # across the first piece's end
    dotenv = [".env.dev", ".env.prod", ".env.example"]

    def read(seconds: str | None):
        said = read_env(tmp_path, *dotenv, **({"DAODAN_PUBLIC": seconds} if seconds else {}))
        return container.dotenv_answer(said.stdout, said.returncode), container.published(said.stdout)

    values, public = read(str(container.PUBLIC_SECONDS))
    assert public == {"global", "acme", "prod", "europe-west8"}  # the key stands only in .env files
    assert container.secret(values, public) == {".env.dev": {"API_KEY": "sk-live-9f31", "BUILD_NUMBER": "98317713"}}
    assert read("0")[1] == set() and read(None)[1] == set()  # nothing read in time, or not asked: all stays secret
    assert container.secret(values) == {path: found for path, found in values.items() if path != ".env.example"}
    kept = container.secret(values, public)
    out = tmp_path / "out"
    (out / "results/1").mkdir(parents=True)
    answer = json.dumps([{"path": "react-app/src/lib/globalTheme.ts", "language": "TypeScript"},
                         {"path": "assets/product.svg", "language": "SVG"}]).encode()
    written = {"stdout": answer, "stderr": b"warning: sk-live-9f31\n", "count.json": b'{"build": 98317713}',
               "public.scip": b"\x08global\x00prod\x00", "index.scip": b"\x08sk-live-9f31\x00"}
    for name, data in written.items():
        (out / "results/1" / name).write_bytes(data)
    produced = [str(out / "results/1" / name) for name in written]
    left, gaps = container.scrubbed(produced, container.masker(kept), kept, out)
    assert left == produced[:4]
    assert [(gap["path"], gap["variables"]) for gap in gaps] == [("results/1/index.scip", [".env.dev:API_KEY"])]
    assert (out / "results/1/stdout").read_bytes() == answer  # the public words as they were
    assert (out / "results/1/public.scip").read_bytes() == written["public.scip"]
    assert (out / "results/1/stderr").read_text(encoding="utf-8") == "warning: [.env.dev:API_KEY]\n"
    assert json.loads((out / "results/1/count.json").read_text(encoding="utf-8")) == {
        "build": "[.env.dev:BUILD_NUMBER]"}
    project = git_project(tmp_path / "project", {".env.dev": "A=b\n", "src/acme.md": "x\n", "notes.txt": "y\n"},
                          [".env.dev", "src/acme.md"])
    digest = container.copy_perimeter(project, tmp_path / "copy.tar")
    assert digest["dotenv"] == [".env.dev"] and digest["published"] == ["src/acme.md"]  # what Git tracks alone


def test_a_pre_map_command_never_sees_a_value_and_only_daodan_s_helper_gets_them(tmp_path):
    """D-311: the reader withholds values from pre-map commands. Only the Dockerfile helper gets them."""
    commands = [{"tool": "t", "argv": ["true"], "phase": "prepare"}, {"tool": "t", "argv": ["true"]}]
    with mock.patch.object(container, "run_in_container", return_value={"state": "done"}) as ran:
        container.run_commands(tmp_path / "p", commands, image="i", out_dir=tmp_path / "out")
        container.run_commands(tmp_path / "p", commands, image="i", out_dir=tmp_path / "out", values=True)
    plain, helper = ran.call_args_list
    assert plain.kwargs["blind"] is True and not plain.kwargs["helper_values"]
    assert helper.kwargs["blind"] is False and helper.kwargs["helper_values"]
    assert [tool for tool, spec in container_runner.TOOLS.items() if spec.get("values")] == ["daodan-dockerfile"]
    assert not {"runs_on", "restores"} & set(container_runner.TOOLS["daodan-dockerfile"])  # no project toolchain
    project = tmp_path / "project"
    project.mkdir()
    (project / "Dockerfile").write_text("FROM scratch\n", encoding="utf-8")
    manifest = tmp_path / "snap" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    given = []

    def recorded(project, commands, **options):
        given.append(options.get("values", False))
        return {"state": "done", "root": "/work", "results": [{"returncode": 0, "stdout": "", "stderr": ""}] * len(
            commands)}

    with mock.patch.object(container, "run_commands", recorded), \
            mock.patch.object(container_runner, "fetched", lambda url, sha, name: Path("/host") / name):
        from daodan.core import egress, preparation
        asked, _ = egress.preflight(str(project.resolve()), preparation.toolchains([], required=["rust"])["hosts"])
        for request in asked:
            egress.respond(request["host"], str(project.resolve()), "once")
        for tool in ("daodan-dockerfile", "renovate", "cargo"):
            container_runner.runner(manifest)([{"tool": tool, "argv": [tool], "cwd": ".", "env": {}}])
    assert given == [True, False, False]


def test_the_readers_on_the_host_read_an_environment_file_as_any_file_of_the_project(tmp_path):
    """The owner's rule of 10 December 2026: what is in the project is in the project. The readers have the text of
    an `.env` the snapshot records as of any other file; nothing of it runs."""
    with context_of(tmp_path, {"ci.sh": "#!/bin/sh\n. ./.env\ndocker compose up -d db\n",
                               ".env": "#!/bin/sh\ndocker compose up -d x\n"}) as context:
        read = compose.Reader(context)
        assert "up -d x" in read(".env") and "up -d x" in read("./.env") and "docker compose" in read("ci.sh")
        found, said = compose.started("ci.sh", read("ci.sh"), ".", read)
    assert "db" in [argv[-1] for _, argv in found] and not said


def test_on_the_host_the_readers_start_no_program_and_run_nothing_of_the_project(tmp_path):
    """AGENTS.md's rule: on the host Daodan reads the project's CI, its scripts and its compose files as text, and
    Compose, Renovate and its YAML library run in the container (the runner's commands). Each file here leaves a
    mark if run; with every way to start a program refused, the reading states its facts and no mark appears."""
    mark = tmp_path / "mark"
    leave = f'touch "{mark.as_posix()}"'
    files = {"package.json": json.dumps({"scripts": {"pretest": "bash scripts/ci.sh", "test": "jest"}}),
             "scripts/ci.sh": f"#!/bin/sh\n{leave}\ndocker compose up -d db\n", ".github/workflows/ci.yml": WORKFLOW}
    workflow = ubuntu_fixture({"jobs": {"test": {"steps": [{"run": "bash scripts/ci.sh"}, {"run": "npm test"}]}}})
    config = {"services": {"db": {"image": "postgres:16", "healthcheck": {"test": ["CMD-SHELL", leave]},
                                  "command": ["sh", "-c", leave]}}}
    refused = mock.Mock(side_effect=AssertionError("a program started on the host"))
    with context_of(tmp_path / "p", files) as context, mock.patch.object(subprocess, "run", refused), \
            mock.patch.object(subprocess, "Popen", refused), mock.patch.object(os, "system", refused):
        context.stated = {"tests": [{"root": ".", "runner": "jest", "declared_in": "package.json#scripts.test"}]}
        commands = renovate.commands(context)
        report = {"repositories": {"local": {"packageFiles": {}}}}
        out = renovate.read(context, commands, [{"returncode": 0, "stdout": json.dumps(report), "stderr": ""}, {
            "returncode": 0, "stdout": f".github/workflows/ci.yml\n{json.dumps(workflow)}\n", "stderr": ""}])
        context.stated = {**context.stated, **out["facts"]}
        described = compose.commands(context)
        services = compose.read(context, described, [{"returncode": 0, "stdout": json.dumps(config), "stderr": "",
                                                      "root": "/work"}] * len(described))["facts"]["services"]
        planned = dynamic.services({"services": services}), dynamic.ci_steps(out["facts"], context.stated["tests"])
    assert {item["declared_in"] for item in out["facts"]["compose"]} == {"scripts/ci.sh"}
    assert all(item["phase"] == "execute" for item in [*commands, *described])  # what the container runs
    assert planned[0]["services"][0]["args"][:2] == ["--health-cmd", leave]  # the engine runs it, in the service
    assert [step["run"] for step in planned[1]["steps"]] == ["bash scripts/ci.sh"]
    assert not mark.exists() and refused.call_count == 0


def test_a_command_source_reads_what_the_sources_before_it_state(tmp_path):
    seen = {}
    first = SimpleNamespace(NAME="steps", VERSION="1", RANK="reader",
                            commands=lambda context: [{"tool": "t", "argv": ["true"], "cwd": ".", "env": {},
                                                       "phase": "execute"}],
                            read=lambda context, commands, results: {"facts": {"compose": [UP]}})
    later = SimpleNamespace(NAME="later", VERSION="1", RANK="model",
                            commands=lambda context: seen.update(context.stated) or None,
                            read=lambda *_: pytest.fail("no command needs a model result"))
    with context_of(tmp_path, {"package.json": "{}\n"}) as context:
        premap.derive(context.manifest, context.store, sources=[first, later],
                      runner=lambda commands: [{"returncode": 0, "stdout": "", "stderr": "", "root": "/work"}])
    assert seen["compose"] == [{**UP, "sources": ["steps@1"]}]


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID") and os.environ.get("DAODAN_PREMAP_SMOKE") != "1",
                    reason="set DAODAN_PREMAP_SMOKE=1 to run the real Compose")
def test_on_modal_compose_s_own_config_gives_the_services_the_fastapi_template_s_step_starts(tmp_path):
    """Compose 5.6.1 itself (`compose.DOWNLOAD`, checked by its sha256), with no engine, on the template's files,
    its tracked `.env` with the names the pre-map writes in place of the values (`dotenv_copy`):
    the facts name each variable a value comes from, as interpolated and as an `env_file` gives it, and hold no
    value of the file."""
    binary = tmp_path / "bin" / "docker-compose"
    binary.parent.mkdir()
    shutil.copy(container_runner.fetched(*compose.DOWNLOAD, "docker-compose"), binary)
    binary.chmod(0o755)
    project = tmp_path / "work"
    for rel, text in {"compose.yml": COMPOSE_YML, "compose.override.yml": OVERRIDE_YML,
                      ".env": DOTENV + "HOST_FILESYSTEM=/\n",
                      "init.sql": "select 1;\n", "files.yml": "services:\n  app:\n    image: app:1\n    env_file: .env\n"
                      "    volumes:\n      - ${HOST_FILESYSTEM}:/hostfs:ro\n"}.items():  # as otel-demo's short syntax
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    said = read_env(project, ".env", DAODAN_BLIND="1")
    (project / ".env").write_text(container._named_answer(said.stdout)[".env"], encoding="utf-8")
    files = {**UP, "declared_in": "files", "argv": ["docker", "compose", "-f", "files.yml", "up", "-d", "app"]}
    context = SimpleNamespace(stated={"compose": [UP, files]})
    commands = compose.commands(context)
    results = []
    for command in commands:
        said = subprocess.run([str(binary), *command["argv"][1:]], cwd=project / command["cwd"], capture_output=True,
                              text=True, timeout=120, env={"PATH": "/usr/bin:/bin", **command["env"]})
        print(said.stdout, said.stderr, flush=True)
        results.append({"returncode": said.returncode, "stdout": said.stdout, "stderr": said.stderr,
                        "root": str(project)})
    out = compose.read(context, commands, results)
    print(json.dumps(out, indent=1), flush=True)
    db, mailpit, app = out["facts"]["services"]
    assert [db, mailpit] == [{**COMPOSE_DB, "env": {"POSTGRES_DB": "app", "POSTGRES_PASSWORD": "${POSTGRES_PASSWORD}"},
                              "dotenv": {"POSTGRES_PASSWORD": ".env"}}, COMPOSE_MAILPIT] and not out.get("gaps")
    assert app["env"] == {"POSTGRES_PASSWORD": "${POSTGRES_PASSWORD}", "DATABASE_URL": "${DATABASE_URL}",
                          "HOST_FILESYSTEM": "${HOST_FILESYSTEM}"}
    assert app["dotenv"] == {"POSTGRES_PASSWORD": ".env", "DATABASE_URL": ".env", "HOST_FILESYSTEM": ".env"}
    assert app["binds"] == ["${HOST_FILESYSTEM}:/hostfs:ro"] and "changethis" not in str(results)


# ------------------------------------------------------------------ the plan

def test_the_plan_starts_what_the_ci_declares_and_gives_the_tests_the_job_s_variables():
    planned = dynamic.services({"services": [{**TUDUDI, "sources": ["renovate@44.239.1"]}]})
    assert planned == {"services": [SPEC], "env": {"DATABASE_URL": DATABASE_URL}, "gaps": []}
    assert dynamic.services({}) == {"services": [], "env": {}, "gaps": []}


def test_what_cannot_run_as_declared_is_a_gap_naming_the_service_and_its_image():
    path = ".github/workflows/ci.yml#jobs.{}.services.{}"
    entries = [
        {"name": "matrix", "image": "postgres:${{ matrix.pg }}", "declared_in": path.format("a", "matrix"),
         "host": "localhost"},
        {"name": "db", "image": "mysql:8", "declared_in": path.format("a", "db"), "host": "db",
         "env": {"MYSQL_ROOT_PASSWORD": "${{ secrets.ROOT }}", "MYSQL_DATABASE": "app", "MYSQL_PORT": 3306},
         "ports": ["3307:3306/tcp", "8080"], "volumes": ["/data:/var/lib/mysql"], "entrypoint": "mysqld-start",
         "command": "--sql-mode= --skip-log-bin",
         "options": "--health-cmd='mysqladmin ping' --tmpfs /var/lib/mysql -e A=1 --no-healthcheck",
         "job_env": {"DB_PORT": "${{ job.services.db.ports['3306'] }}", "TOKEN": "${{ secrets.TOKEN }}",
                     "SHARED": "one", "FLAG": True}},
        {"name": "db", "image": "mysql:9", "declared_in": path.format("b", "db"), "host": "localhost",
         "job_env": {"SHARED": "two", "OTHER": "${{ job.services.db.ports[3306] }}"}}]
    planned = dynamic.services({"services": entries})
    assert planned["services"] == [{
        "name": "db", "image": "mysql:8", "host": "db", "env": {"MYSQL_DATABASE": "app", "MYSQL_PORT": "3306"},
        "args": ["--health-cmd", "mysqladmin ping", "--no-healthcheck", "--entrypoint", "mysqld-start"],
        "command": ["--sql-mode=", "--skip-log-bin"]}]
    assert planned["env"] == {"DB_PORT": "3306", "FLAG": "true", "OTHER": "3306"}
    said = {(gap["kind"], gap["name"], gap["image"], gap["path"]): gap["detail"] for gap in planned["gaps"]}
    assert "the CI computes its image" in said[("service_unavailable", "matrix", "postgres:${{ matrix.pg }}",
                                                path.format("a", "matrix"))]
    incomplete = said[("service_incomplete", "db", "mysql:8", path.format("a", "db"))]
    for part in ("MYSQL_ROOT_PASSWORD", "3307 to its port 3306", "/data:/var/lib/mysql", "--tmpfs /var/lib/mysql -e A=1",
                 "TOKEN"):
        assert part in incomplete
    assert "MYSQL_DATABASE" not in incomplete
    again = said[("service_unavailable", "db", "mysql:9", path.format("b", "db"))]
    assert path.format("a", "db") in again  # the first declaration of the name starts
    [shared] = [gap["detail"] for gap in planned["gaps"] if "SHARED" in gap["detail"]]
    assert "one" in shared and "two" in shared


def test_a_compose_service_keeps_health_checks_and_an_unresolved_legacy_build_is_a_gap():
    built = {"name": "backend", "image": "", "declared_in": STEP + ".services.backend", "host": "localhost",
             "build": "backend"}
    odd = {**COMPOSE_MAILPIT, "name": "zz", "declared_in": STEP + ".services.zz", "ignored": ["privileged", "user"],
           "after": {"db": "service_healthy"}, "binds": ["/var/run/docker.sock:/var/run/docker.sock", "../x:/x"]}
    planned = dynamic.services({"services": [COMPOSE_DB, COMPOSE_MAILPIT, built, odd]})
    assert planned["services"][0] == {
        "name": "db", "image": "postgres:18", "host": "localhost", "aliases": ["db"],
        "env": {"POSTGRES_DB": "app", "POSTGRES_PASSWORD": "changethis"},
        "args": ["--health-cmd", "pg_isready -U postgres -d app", "--health-interval", "10s", "--health-timeout", "10s",
                 "--health-retries", "5", "--health-start-period", "30s"], "command": [],
        "files": [["init.sql", "/docker-entrypoint-initdb.d/init.sql"]]}  # the project's file, in it before it starts
    assert [spec["name"] for spec in planned["services"]] == ["db", "mailpit", "zz"]
    assert planned["services"][2]["after"] == {"db": "service_healthy"} and "files" not in planned["services"][2]
    said = {(gap["kind"], gap["name"]): gap["detail"] for gap in planned["gaps"]}
    assert "Compose builds its image from backend" in said[("service_unavailable", "backend")]
    assert ("service_incomplete", "db") not in said
    assert "privileged, user" in said[("service_incomplete", "zz")]
    assert "/var/run/docker.sock:/var/run/docker.sock, ../x:/x" in said[("service_incomplete", "zz")]
    assert dynamic._healthcheck({"test": ["CMD", "redis-cli", "ping"], "interval": "1s"}) == [
        "--health-cmd", "redis-cli ping", "--health-interval", "1s"]
    assert dynamic._healthcheck({"disable": True}) == dynamic._healthcheck({"test": ["NONE"]}) == ["--no-healthcheck"]


def test_a_gitlab_service_starts_with_its_names_and_its_runner_s_wait_and_without_what_the_ci_computes():
    planned = dynamic.services({"services": [GITLAB_DB, GITLAB_MAILER, {**GITLAB_DB, "declared_in": ".gitlab-ci.yml#"
                                             "x.services.0", "image": "postgres:$PG", "name": "pg2", "host": "pg2"}]})
    known = {key: value for key, value in GLOBAL.items() if key != "CACHE_DIR"}
    assert planned["services"] == [  # by declaration: `e2e` before `test`
        {"name": "registry.example.com__team__mailer", "image": "registry.example.com:5000/team/mailer:2",
         "host": "registry.example.com__team__mailer", "aliases": ["registry.example.com-team-mailer"],
         "env": {"POSTGRES_DB": "app", "MAIL_PORT": "1025"}, "args": ["--entrypoint", "/bin/mailer"],
         "command": ["--fast", "serve"], "wait": "ports"},
        {"name": "db", "image": "postgres:16-alpine", "host": "db", "aliases": ["pg", "postgres"],
         "env": {**known, "NODE_ENV": "ci"}, "args": [], "command": [], "wait": "ports"}]
    assert planned["env"] == {**known, "NODE_ENV": "ci"}
    said = {(gap["kind"], gap["name"]): gap["detail"] for gap in planned["gaps"]}
    assert "the CI computes its image" in said[("service_unavailable", "pg2")]
    assert "it does not get CACHE_DIR, which the CI computes ($CI_PROJECT_DIR/.cache)" in said[("service_incomplete", "db")]
    assert "the tests do not get CACHE_DIR" in said[("service_incomplete", "db")]


# ------------------------------------------------------------------ the container

# Before the container's fake: the service verbs. `registry.json` maps a reference to its RepoDigests (absent: the
# pull fails); `states.json` maps an image to the states `inspect` answers in turn, the last one repeated.
SERVICES = r'''
import json as _json, sys as _sys
from pathlib import Path as _Path
_state, _args = _Path(_sys.argv[1]), _sys.argv[2:]
if _args[:1] == ["create"] and "--env-file" in _args:  # logged as the variables it gives, after those of `-e`
    _at = _args.index("--env-file")
    assert _args[_at + 1].startswith("/run/daodan-env-")
    _args[_at:_at + 2] = [_word for _line in _sys.stdin.read().splitlines() for _word in ("-e", _line)]
    _sys.argv[2:] = _args


def _log():
    with (_state / "calls.jsonl").open("a", encoding="utf-8") as _f:
        _f.write(_json.dumps(_args) + "\n")


def _read(_name, _default):
    _path = _state / _name
    return _json.loads(_path.read_text()) if _path.is_file() else _default


_box = _args[_args.index("--name") + 1] if "--name" in _args else (_args[-1] if _args else "")
_mine = _box.startswith(("daodan-pod-", "daodan-svc-"))
if _args[:1] == ["pull"]:
    _log()
    if _args[1] not in _read("registry.json", {}):
        _sys.exit("Error response from daemon: pull access denied for " + _args[1])
    _sys.exit(0)
if _args[:2] == ["image", "inspect"]:
    _log()
    _asked = "ports.json" if "{{json .Config.ExposedPorts}}" in _args else "registry.json"
    print(_json.dumps(_read(_asked, {}).get(_args[-1])))
    _sys.exit(0)
if _args[:1] == ["run"] and "--rm" in _args:  # a check of a service's ports: `reach.json`, its codes in turn
    _log()
    _key = " ".join(_args[_args.index("-c") + 2:])
    _turns = _state / ("reach-" + _key.replace(" ", "-"))
    _turn = int(_turns.read_text()) if _turns.is_file() else 0
    _turns.write_text(str(_turn + 1))
    _codes = _read("reach.json", {}).get(_key, [0])
    _sys.exit(_codes[min(_turn, len(_codes) - 1)])
if _args[:2] == ["network", "disconnect"] and (_state / "no-disconnect").exists():  # as Kiri 0.2.0 answers
    _log()
    _sys.exit("Error response from daemon: Kiri cannot disconnect a container from its first network (" + _args[2] + ")")
if _args[:2] == ["start", "-a"]:
    _command = _state / "containers" / _args[-1] / "command.json"
    _command = _json.loads(_command.read_text()) if _command.is_file() else []
    if _command[:1] in (["sh"], ["python3"]):  # a shell or Python script, run for real in the container's /work
        import os as _os
        import subprocess as _subprocess
        _log()
        print("started", _args[-1], flush=True)
        if _command[:1] == ["python3"] and (_state / "no-dotenv").exists():  # the reader of .env files fails
            _sys.exit("Traceback (most recent call last):")
        _created = [_json.loads(_line) for _line in (_state / "calls.jsonl").read_text().splitlines()]
        _created = next(_c for _c in _created if _c[:1] == ["create"] and _c[_c.index("--name") + 1] == _args[-1])
        _given = dict(_created[_n + 1].split("=", 1) for _n, _a in enumerate(_created) if _a == "-e")
        _program = [_sys.executable, *_command[1:]] if _command[:1] == ["python3"] else _command
        _sys.exit(_subprocess.run(_program, cwd=_state / "containers" / _args[-1] / "fs" / "work",
                                  env={**_os.environ, **_given}).returncode)
if _args[:1] == ["create"] and _mine:
    _log()
    (_state / "containers" / _box).mkdir(parents=True)
    (_state / "containers" / _box / "image").write_text(next(_a for _a in _args if "@sha256:" in _a or _a.startswith("daodan-app-")))
    print(_box)
    _sys.exit(0)
if _args[:1] == ["start"] and _mine:
    _log()
    _sys.exit(0)
if _args[:1] == ["inspect"] and _mine and "{{.State.ExitCode}}" in _args:  # `codes.json`, else 0
    _log()
    print(_read("codes.json", {}).get((_state / "containers" / _box / "image").read_text(), 0))
    _sys.exit(0)
if _args[:1] == ["inspect"] and _mine:
    _log()
    _image = (_state / "containers" / _box / "image").read_text()
    _turns = _state / "containers" / _box / "turns"
    _turn = int(_turns.read_text()) if _turns.is_file() else 0
    _turns.write_text(str(_turn + 1))
    _seq = _read("states.json", {}).get(_image, ["running "])
    print(_seq[min(_turn, len(_seq) - 1)])
    _sys.exit(0)
if _args[:1] == ["logs"] and _mine:
    _log()
    print(_read("logs.json", {}).get((_state / "containers" / _box / "image").read_text(), ""))
    _sys.exit(0)
'''
PINNED = "postgres@sha256:" + "a" * 64


class PodTest(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(tempfile.mkdtemp(prefix="daodan-services-test-"))
        self.addCleanup(shutil.rmtree, self.scratch, ignore_errors=True)
        self.state = self.scratch / "state"
        (self.state / "containers").mkdir(parents=True)
        (self.state / "images").mkdir()
        fake = self.scratch / "fake_docker.py"
        fake.write_text(SERVICES + FAKE_CLI, encoding="utf-8")
        self.engine = container.Engine("fake", (sys.executable, str(fake), str(self.state)))
        self.project = self.scratch / "project"
        (self.project / "src").mkdir(parents=True)
        (self.project / "src" / "app.js").write_text("module.exports = 1;\n", encoding="utf-8")
        self.out = self.scratch / "out"
        self.registry({"docker.io/library/postgres:16-alpine": [PINNED]})
        for patcher in (mock.patch.object(container, "volume_registry", return_value=self.scratch / "volumes"),
                        mock.patch.object(container, "free_memory", return_value=64 * 2**30),
                        mock.patch.object(container.time, "sleep")):
            patcher.start()
            self.addCleanup(patcher.stop)

    def registry(self, served: dict) -> None:
        (self.state / "registry.json").write_text(json.dumps(served), encoding="utf-8")

    def states(self, image: str, *turns: str, logs: str = "") -> None:
        (self.state / "states.json").write_text(json.dumps({image: list(turns)}), encoding="utf-8")
        (self.state / "logs.json").write_text(json.dumps({image: logs}), encoding="utf-8")

    def calls(self) -> list[list[str]]:
        path = self.state / "calls.jsonl"
        return [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines()]

    def created(self, prefix: str) -> list[list[str]]:
        return [call for call in self.calls() if call[0] == "create" and call[call.index("--name") + 1].startswith(prefix)]

    def run_operation(self, services, given: dict | None = None, steps=(), **options) -> dict:
        with container.beside(services, given or {}, steps) as self.said:
            return container.run_in_container(self.project, ["exit", "0"], image="fake/runtime:1", out_dir=self.out,
                                              engine=self.engine, **options)

    def rows(self) -> list[dict]:
        lines = (self.out / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()
        return [row for row in map(json.loads, lines) if row["phase"] == "service"]

    def test_built_service_runs_without_a_port_or_registry_pull_and_is_removed(self):
        spec = {"dockerfile": "api/Dockerfile", "context": "api"}
        tag = "daodan-app-0123456789ab"
        self.states(tag, "running ")
        with mock.patch.object(container, "build_image", return_value={
                "state": "built", "image": tag, "registry_entry": "receipt"}) as build, \
                mock.patch.object(container, "remove_image") as remove:
            planned = dynamic.services({"services": [{"name": "api", "image": "example/api:old", "build": spec,
                                                       "declared_in": "compose.yaml.services.api", "env": {"API": "1"}}]})
            result = self.run_operation(planned["services"], secret_env={"ONLY_FOR_TESTS": "test-only"})
        assert result["services"][0]["outcome"] == "ready"
        assert build.call_args.args == (self.project, spec) and build.call_args.kwargs["keep_engine"]
        [created] = self.created("daodan-svc-")
        assert created[-1] == tag and "API=1" in created and "ONLY_FOR_TESTS=test-only" not in created
        assert not any("example/api:old" in str(call) for call in self.calls())
        remove.assert_called_once_with(self.engine, tag, "receipt")

    def test_after_execute_gets_the_running_pod_once_the_execution_exited(self):
        seen = []
        hook = lambda run: seen.append({**run, "running": [c[-1] for c in self.created("daodan-svc-")]}) or {"x": 1}
        result = self.run_operation([{"name": "daodan-app-0", "local_image": True, "image": "daodan-app-000000000001"}],
                                    after_execute=hook)
        [run] = seen
        assert result["x"] == 1 and run["network"].startswith("container:") and run["egress"] == "http://proxy:3128"
        assert [row["outcome"] for row in run["rows"]] == ["ready"] and run["running"] == ["daodan-app-000000000001"]
        assert len(run["boxes"]) == 1 and run["boxes"][0].startswith("daodan-svc-") and run["out_dir"] == self.out.resolve()
        seen.clear()
        self.run_operation([], after_execute=hook)  # no pod: no visit behind ZAP
        assert not seen

    def test_the_hook_serves_the_project_once_more_in_a_pod_of_its_own_in_a_container_it_names(self):
        seen = []

        def hook(run):
            seen.append({**run["project"]("served-0", {"DAODAN_SERVE": "0"}, self.out, [], 30, "daodan-served-abc"),
                         "paused": run["paused"]})
            return {}
        self.run_operation([], after_execute=hook, in_pod=True)  # no service, and a pod all the same
        [served] = self.created("daodan-served-abc")
        assert "DAODAN_SERVE=0" in served and served[served.index("--network") + 1].startswith("container:")
        assert seen[0]["phase"] == "served-0" and seen[0]["outcome"] == "exited"
        rows = [json.loads(line) for line in (self.out / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()]
        assert any(row["phase"] == "served-0" for row in rows)  # on the run's record, as the execution is
        seen.clear()
        with mock.patch.object(container, "start_pod", return_value=(None, "the engine refused the pod")):
            self.run_operation([], after_execute=lambda run: seen.append(run) or {}, in_pod=True)
        assert seen == [{"out_dir": self.out.resolve(), "cause": "the run's pod did not start: the engine refused the pod"}]

    def test_a_dependency_can_also_be_an_app_under_its_compose_alias(self):
        web, api = "daodan-app-000000000001", "daodan-app-000000000002"
        result = self.run_operation([
            {"name": "web", "local_image": True, "image": web, "after": {"api": "service_healthy"}},
            {"name": "daodan-app-1", "local_image": True, "image": api, "aliases": ["api"]}])
        assert all(s["outcome"] == "ready" for s in result["services"])
        assert [c[-1] for c in self.created("daodan-svc-")] == [api, web]

    def test_the_end_of_what_a_silent_app_printed_is_kept_and_no_other_s(self):
        web, api = "daodan-app-000000000001", "daodan-app-000000000002"
        services = [{"name": name, "local_image": True, "image": image} for name, image in (("web", web), ("api", api))]
        printed = "\n".join([*(f"line {n}" for n in range(12)), "no credentials for my-own-word", "Worker failed to boot."])
        (self.state / "logs.json").write_text(json.dumps({web: printed, api: "a visitor sent this"}), encoding="utf-8")
        result = self.run_operation(services, unanswered=lambda: ["web"], secret_env={"KEY": "my-own-word"})
        assert list(result["service_logs"]) == ["web"] and result["state"] == "done"
        tail = result["service_logs"]["web"].split(" | ")
        assert len(tail) == 8 and tail[-1] == "Worker failed to boot." and "line 5" not in tail
        assert tail[-2].startswith("no credentials for [") and "my-own-word" not in json.dumps(result)
        assert "a visitor sent this" not in json.dumps(result)
        assert "Worker failed" not in (self.out / container.RECORD_NAME).read_text(encoding="utf-8")

    def test_what_an_app_that_did_not_start_named_above_its_last_lines_is_kept_as_names(self):
        """Node ends a throw with its stack frames: the variable is above the five lines of the cause."""
        web = "daodan-app-000000000001"
        frames = [f"    at Module.frame{n} (node:internal/modules/cjs/loader:{n}:1)" for n in range(9)]
        printed = "\n".join(["Error: SHOP_JWT_SECRET is not set (my-own-word, NODE_ENV)", *frames])
        (self.state / "logs.json").write_text(json.dumps({web: printed}), encoding="utf-8")
        (self.state / "states.json").write_text(json.dumps({web: ["exited "]}), encoding="utf-8")
        result = self.run_operation([{"name": "web", "local_image": True, "image": web}], secret_env={"KEY": "my-own-word"})
        [row] = result["services"]
        assert row["outcome"] == "failed" and "SHOP_JWT_SECRET" not in row["cause"]
        assert row["names"] == ["SHOP_JWT_SECRET", "NODE_ENV"] and "my-own-word" not in json.dumps(result)
        assert container.names_in(["A_B c_d", "A_B E2_F " + " ".join(f"N_{n}" for n in range(60))])[:2] == ["N_10", "N_11"]

    def test_the_end_of_a_log_is_what_was_printed_last_whichever_stream_it_went_to(self):
        """The two streams one after the other would end with an old warning, or with the rest of a cut key."""
        script = ("import sys\nfor n in range(9): print('warning', n, file=sys.stderr, flush=True)\n"
                  "print('APPLICATION FAILED TO START', flush=True)")

        def run(*args, timeout, **streams):
            return subprocess.run([sys.executable, "-c", script], capture_output=not streams, timeout=timeout,
                                  **({"stdout": subprocess.PIPE, **streams} if streams else {}))
        assert container.log_end(run, "box", 2) == ("warning 8 | APPLICATION FAILED TO START", [])
        refused = subprocess.CompletedProcess([], 1, b"Error: No such container: box")
        assert container.log_end(lambda *args, **options: refused, "box", 2) == ("", [])
        assert container.log_end(mock.Mock(side_effect=subprocess.TimeoutExpired("logs", 60)), "box", 2) == ("", [])

    def test_a_passive_app_is_judged_after_its_visit(self):
        order = []
        self.run_operation([{"name": "web", "local_image": True, "image": "daodan-app-000000000001"}],
                           after_execute=lambda run: order.append("visit") or {},
                           unanswered=lambda: order.append("asked") or [])
        assert order == ["visit", "asked"]

    def test_failed_build_blocks_dependants_and_preserves_independent_services(self):
        tag = "daodan-app-0123456789ab"
        self.states(tag, "running ")
        optional = compose._service("compose.yaml", "reports", {
            "image": tag, "depends_on": {"db": {"condition": "service_healthy", "required": False}}}, "", None)
        [reports] = dynamic.services({"services": [optional]})["services"]
        with mock.patch.object(container, "build_image", return_value={
                "state": "failed", "cause": "bad target", "gaps": []}):
            result = self.run_operation([
                {"name": "db", "image": "db", "build": {"dockerfile": "db/Dockerfile"}},
                {**reports, "local_image": True},
                *[{"name": name, "image": tag, "local_image": True, **({"after": {dep: "service_started"}} if dep else {})}
                  for name, dep in (("web", "api"), ("api", "db"), ("other", None), ("a", "b"), ("b", "a"))]])
        rows = {row["name"]: row for row in result["services"]}
        assert "bad target" in rows["db"]["cause"] and "db" in rows["api"]["cause"]
        assert "api" in rows["web"]["cause"] and "cycle" in rows["a"]["cause"]
        assert rows["other"]["outcome"] == rows["reports"]["outcome"] == "ready"
        assert len(self.created("daodan-svc-")) == 2

    def test_each_service_runs_in_the_pod_s_network_by_its_pinned_image_and_the_tests_join_it(self):
        """The shape of a Kubernetes pod: one network namespace whose only way out is the run's proxy, the service
        listening in it as on GitHub's runner, the execution at its localhost. The image is pulled before the
        preparation, with the engine's network, and runs by the digest the registry gave."""
        self.states(PINNED, "running starting", "running starting", "running healthy")
        result = self.run_operation([SPEC], prepare=["exit", "0"])
        self.assertEqual(result["state"], "done", result)
        calls = self.calls()
        pulled = calls.index(["pull", "docker.io/library/postgres:16-alpine"])
        [prepare, _execute] = self.phases()
        network = prepare[prepare.index("--network") + 1]
        self.assertTrue(network.startswith("daodan-net-"))
        self.assertLess(pulled, calls.index(prepare))
        [pod] = self.created("daodan-pod-")
        name = pod[pod.index("--name") + 1]
        self.assertEqual(pod[pod.index("--network") + 1], network)  # the run's network: out through the proxy only
        self.assertIn(container.PROXY_IMAGE, pod)
        [service] = self.created("daodan-svc-")
        self.assertEqual(service[service.index("--network") + 1], f"container:{name}")
        self.assertEqual(service[-1], PINNED)  # no command: the image's own
        # as its image says, root, with only what an entrypoint that drops to its user needs (T3.A.6c)
        self.assertEqual(service[3:15], ["--cap-drop", "ALL", "--cap-add", "CHOWN", "--cap-add", "DAC_OVERRIDE",
                                         "--cap-add", "FOWNER", "--cap-add", "SETGID", "--cap-add", "SETUID"])
        self.assertNotIn("--user", service)
        for item in ("POSTGRES_USER=tududi", "POSTGRES_PASSWORD=tududi", "POSTGRES_DB=tududi_test",
                     "pg_isready -U tududi", "--health-retries"):
            self.assertIn(item, service)
        self.assertNotIn("--add-host", " ".join(pod))  # localhost: the job ran on the runner
        execute = [c for c in self.created("daodan-") if c[-2:] == ["exit", "0"]][-1]
        self.assertEqual(execute[execute.index("--network") + 1], f"container:{name}")
        box = service[service.index("--name") + 1]
        self.assertEqual(len([c for c in calls if c[:1] == ["inspect"] and c[-1] == box]), 3)  # healthy at the third
        self.assertLess(calls.index(execute), calls.index(["rm", "-f", box]))
        self.assertLess(calls.index(["rm", "-f", box]), calls.index(["rm", "-f", name]))
        [row] = self.rows()
        self.assertEqual((row["name"], row["image"], row["pinned"], row["outcome"]),
                         ("postgres", "postgres:16-alpine", PINNED, "ready"))
        self.assertEqual(result["services"], [{"name": "postgres", "image": "postgres:16-alpine", "pinned": PINNED,
                                               "outcome": "ready"}])
        self.assertEqual(self.said.services, result["services"])  # what the step reads, wherever the record is

    def test_the_job_s_variables_reach_both_phases_under_the_caller_s_own(self):
        self.states(PINNED, "running healthy")
        self.run_operation([SPEC], {"DATABASE_URL": DATABASE_URL, "PATH": "/nowhere"}, prepare=["exit", "0"],
                           env={"PATH": "/daodan/bin"})
        phases = [c for c in self.created("daodan-") if c[-2:] == ["exit", "0"]]
        self.assertEqual(len(phases), 2)
        for call in phases:
            self.assertIn(f"DATABASE_URL={DATABASE_URL}", call)
            self.assertIn("PATH=/daodan/bin", call)  # Daodan's tools stay first: a job's PATH is the runner's
            self.assertNotIn("PATH=/nowhere", call)
        self.assertIsNone(container.BESIDE.get())  # outside the step's context, nothing beside a run

    def test_each_health_check_runs_in_the_engine_at_the_interval_the_ci_declares(self):
        self.states(PINNED, "running starting", "running healthy")
        self.run_operation([SPEC])
        [service] = self.created("daodan-svc-")
        self.assertEqual(service[service.index("--health-interval") + 1], "5s")
        self.assertEqual([c for c in self.calls() if c[0] == "healthcheck"], [])  # none from here

    def test_a_service_reached_by_name_has_its_name_in_the_pod_s_hosts(self):
        self.run_operation([{**SPEC, "host": "postgres", "args": []}, {**SPEC, "name": "cache", "host": "db",
                                                                         "aliases": ["pg", "postgres"], "args": []}])
        [pod] = self.created("daodan-pod-")
        self.assertEqual([arg for arg in pod if arg.startswith("--add-host")],
                         ["--add-host=db:127.0.0.1", "--add-host=pg:127.0.0.1", "--add-host=postgres:127.0.0.1"])

    def test_a_service_of_gitlab_waits_until_the_ports_its_image_exposes_accept_a_connection(self):
        """GitLab's runner waits for the TCP ports the service's image exposes (docs.gitlab.com/ci/services): a
        check runs in the pod's namespace, from the pod's own image, until they answer."""
        waiting = {**SPEC, "args": [], "wait": "ports"}
        (self.state / "ports.json").write_text(json.dumps({PINNED: {"5432/tcp": {}, "53/udp": {}}}), encoding="utf-8")
        (self.state / "reach.json").write_text(json.dumps({"5432": [1, 1, 0]}), encoding="utf-8")
        result = self.run_operation([waiting])
        self.assertEqual(result["services"][0]["outcome"], "ready", result)
        checks = [c for c in self.calls() if c[:1] == ["run"]]
        self.assertEqual(len(checks), 3)  # the ports answer at the third
        [pod] = self.created("daodan-pod-")
        self.assertEqual(checks[0][checks[0].index("--network") + 1], f"container:{pod[pod.index('--name') + 1]}")
        self.assertIn(container.PROXY_IMAGE, checks[0])
        self.assertEqual(checks[0][2:8], list(container.UNPRIVILEGED))  # no capability, not root (T3.A.6a)
        self.assertEqual(checks[0][-1], "5432")  # TCP only
        with mock.patch.object(container, "SERVICE_WAIT", 0):
            shutil.rmtree(self.out)
            (self.state / "reach.json").write_text(json.dumps({"5432": [1]}), encoding="utf-8")
            (self.state / "logs.json").write_text(json.dumps({PINNED: "no space left on device"}), encoding="utf-8")
            for turns in self.state.glob("reach-*"):
                turns.unlink()
            result = self.run_operation([waiting])
        [service] = result["services"]
        self.assertEqual(service["outcome"], "failed")
        self.assertIn("its ports 5432 accepted no connection in 0 s: no space left on device", service["cause"])
        shutil.rmtree(self.out)
        (self.state / "calls.jsonl").unlink()
        (self.state / "ports.json").write_text(json.dumps({PINNED: None}), encoding="utf-8")
        self.assertEqual(self.run_operation([waiting])["services"][0]["outcome"], "ready")  # nothing exposed
        self.assertEqual([c for c in self.calls() if c[:1] == ["run"]], [])

    def test_a_service_that_cannot_start_is_recorded_with_its_cause_and_the_tests_run_without_it(self):
        cases = {"pull": ({}, (), "pull access denied"),
                 "unhealthy": ({"docker.io/library/postgres:16-alpine": [PINNED]},
                               ("running starting", "running unhealthy"), "its health check failed"),
                 "exited": ({"docker.io/library/postgres:16-alpine": [PINNED]}, ("exited ",), "it exited"),
                 "starting": ({"docker.io/library/postgres:16-alpine": [PINNED]}, ("running starting",), "starting")}
        for case, (served, turns, cause) in cases.items():
            with self.subTest(case=case), mock.patch.object(container, "SERVICE_WAIT", 0 if case == "starting" else 600):
                shutil.rmtree(self.out, ignore_errors=True)
                self.registry(served)
                self.states(PINNED, *turns, logs="FATAL:  role \"tududi\" does not exist")
                result = self.run_operation([SPEC])
                self.assertEqual(result["state"], "done", result)
                [row] = self.rows()
                self.assertEqual(row["outcome"], "failed")
                self.assertIn(cause, row["cause"])
                if case in ("unhealthy", "exited"):
                    self.assertIn('role "tududi" does not exist', row["cause"])
                [service] = result["services"]
                self.assertEqual((service["name"], service["outcome"]), ("postgres", "failed"))

    def test_private_output_service_failure_masks_the_password_before_shortening_the_error(self):
        self.states(PINNED, "exited ", logs="password=ordinary-secret-phrase " + "x" * 390)
        result = self.run_operation([SPEC], secret_env={"PASSWORD": "ordinary-secret-phrase"})
        for rows in (result["services"], self.said.services, self.rows()):
            self.assertNotIn("phrase", rows[0]["cause"])
            self.assertIn("it exited", rows[0]["cause"])

    def order(self, states: dict, codes: dict | None = None, **after) -> dict:
        """Four services `api`, `db`, `migrate`, `web` of images `example/<name>:1`, `after` each one's."""
        pinned = {name: f"example/{name}@sha256:" + letter * 64
                  for name, letter in (("api", "b"), ("db", "c"), ("migrate", "d"), ("web", "e"))}
        self.registry({f"docker.io/example/{name}:1": [image] for name, image in pinned.items()})
        (self.state / "states.json").write_text(json.dumps({pinned[name]: turns for name, turns in states.items()}))
        (self.state / "codes.json").write_text(json.dumps({pinned[name]: code for name, code in (codes or {}).items()}))
        (self.state / "logs.json").write_text(json.dumps({pinned["db"]: "FATAL: role does not exist"}))
        result = self.run_operation([{"name": name, "image": f"example/{name}:1", "host": "localhost", "env": {},
                                      "args": [], "command": [], **({"after": after[name]} if name in after else {})}
                                     for name in sorted(pinned)])
        self.boxes = {call[call.index("--name") + 1]: call[-1].split("@")[0].split("/")[1]
                      for call in self.created("daodan-svc-")}
        return result

    def test_a_service_starts_after_those_it_depends_on_as_compose_s_condition_says(self):
        """Compose's `depends_on`: `api` is created once `db` is healthy and `migrate`, which it waits for to
        complete, has exited with code 0; `web` once `api` has started."""
        result = self.order({"db": ["running starting", "running healthy"], "migrate": ["running ", "exited "]},
                            api={"db": "service_healthy", "migrate": "service_completed_successfully"},
                            web={"api": "service_started"})
        self.assertEqual([s["outcome"] for s in result["services"]], ["ready"] * 4, result["services"])
        self.assertEqual(list(self.boxes.values()), ["db", "migrate", "api", "web"])
        calls, box = self.calls(), {name: box for box, name in self.boxes.items()}
        api = next(n for n, c in enumerate(calls) if c[0] == "create" and box["api"] in c)
        for name in ("db", "migrate"):
            last = max(n for n, c in enumerate(calls) if c[0] == "inspect" and c[-1] == box[name])
            self.assertLess(last, api, name)
        self.assertIn("{{.State.ExitCode}}", calls[last])  # migrate's last: it completed

    def test_a_service_whose_dependency_fails_does_not_start_and_its_cause_names_it(self):
        result = self.order({"db": ["running unhealthy"], "migrate": ["exited "]}, {"migrate": 3},
                            api={"db": "service_healthy"}, web={"migrate": "service_completed_successfully"})
        said = {s["name"]: (s["outcome"], s.get("cause", "")) for s in result["services"]}
        self.assertEqual(said["db"][0], "failed")
        self.assertEqual(said["api"], ("failed", "it waits for db to be healthy, which failed"))
        self.assertIn("exited with code 3", said["migrate"][1])
        self.assertEqual(said["web"], ("failed", "it waits for migrate to complete, which failed"))
        self.assertEqual(sorted(self.boxes.values()), ["db", "migrate"])  # neither of the two is created

    def test_a_service_has_the_project_s_files_its_bind_mounts_name_before_it_starts(self):
        """The service's files from the execution's copy of the project, put in it before it starts: a source the
        copy does not hold is an empty folder, as the engine makes one."""
        self.states(PINNED, "running ")
        result = self.run_operation([{**SPEC, "files": [["src/app.js", "/etc/app/app.js"], ["src", "/srv/src"],
                                                        ["data", "/var/lib/data"]]}])
        self.assertEqual([s["outcome"] for s in result["services"]], ["ready"])
        [service] = self.created("daodan-svc-")
        box = service[service.index("--name") + 1]
        fs = self.state / "containers" / box / "fs"
        self.assertEqual((fs / "etc/app/app.js").read_text(encoding="utf-8"), "module.exports = 1;\n")
        self.assertEqual((fs / "srv/src/app.js").read_text(encoding="utf-8"), "module.exports = 1;\n")
        self.assertTrue((fs / "var/lib/data").is_dir())
        self.assertEqual(list((fs / "var/lib/data").iterdir()), [])
        calls = self.calls()
        copied = calls.index(["cp", "-", f"{box}:/"])
        self.assertLess(calls.index(service), copied)
        self.assertLess(copied, calls.index(["start", box]))

    STEPS = [{"declared_in": "ci.yml#jobs.test.steps.4", "name": "Migrate", "cwd": "backend",
              "run": 'echo "migrated $NODE_ENV $DATABASE_URL CI=$CI in $(basename "$PWD")"',
              "env": {"NODE_ENV": "production"}},
             {"declared_in": "ci.yml#jobs.test.steps.5", "name": "Seed", "cwd": ".", "run": "echo broken >&2\nexit 3"},
             {"declared_in": "ci.yml#jobs.test.steps.6", "cwd": ".", "run": "echo after > after.txt", "shell": "sh"}]

    def phases(self) -> list[list[str]]:
        """The create calls of the preparation and the execution, in order: not the one of the container that never
        starts, which only writes the resolver's file into its volume (`container.name_resolver`)."""
        return [c for c in self.created("daodan-") if re.fullmatch(r"daodan-[0-9a-f]{12}", c[c.index("--name") + 1])
                and not self.writes_the_resolver(c)]

    @staticmethod
    def writes_the_resolver(created: list[str]) -> bool:
        return (created[-1] == "true" and created[created.index("--network") + 1] == "none"
                and any(word.endswith(":/dns") for word in created))

    def stepped(self) -> list[dict]:
        lines = (self.out / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()
        return [row for row in map(json.loads, lines) if row["phase"] == "ci_step"]

    def test_the_ci_s_steps_run_after_the_preparation_beside_the_services_and_the_tests_in_the_same_pod(self):
        """As GitHub's runner runs a job: each step before the tests in order, in its folder, with its job's and its
        own variables and CI=true, the services beside it, the registries through the proxy. A step that fails is
        said and the next one runs. The tests then run in the same pod, on the same network, behind the same proxy
        (`T1.F.3`): no container leaves a network."""
        (self.project / "backend").mkdir()
        (self.project / "backend" / "app.js").write_text("module.exports = 2;\n", encoding="utf-8")
        self.states(PINNED, "running healthy")
        result = self.run_operation([SPEC], {"DATABASE_URL": DATABASE_URL}, self.STEPS, prepare=["true"],
                                    timeout=120)
        self.assertEqual(result["state"], "done", result)
        calls = self.calls()
        [network] = [c[-1] for c in calls if c[:3] == ["network", "create", "--internal"]]
        [pod] = self.created("daodan-pod-")
        name = pod[pod.index("--name") + 1]
        self.assertEqual(pod[pod.index("--network") + 1], network)  # the run's network, for the steps and the tests
        self.assertEqual(pod[3:9], list(container.UNPRIVILEGED))  # Daodan's own container: no capability, not root
        self.assertEqual(self.created("daodan-probe-"), [])
        self.assertFalse([c for c in calls if c[:2] == ["network", "disconnect"]])
        [service] = self.created("daodan-svc-")
        [prepare, execute] = self.phases()
        self.assertEqual(prepare[prepare.index("--network") + 1], f"container:{name}")
        self.assertEqual(execute[execute.index("--network") + 1], f"container:{name}")
        [names] = [c[-1] for c in calls if c[:2] == ["volume", "create"] and c[-1].startswith("daodan-dns-")]
        [writer] = [c for c in self.created("daodan-") if self.writes_the_resolver(c)]
        self.assertIn(f"{names}:/dns", writer)
        for joined in (prepare, execute):  # the proxy is the pod's resolver, and no tool is told of a proxy
            self.assertIn(f"type=volume,src={names},dst=/etc/resolv.conf,volume-subpath=resolv.conf,readonly", joined)
            self.assertFalse([word for word in joined if "_proxy=" in word.lower()])
        self.assertLess(calls.index(["start", service[service.index("--name") + 1]]), calls.index(prepare))
        [proxy] = [c[-1] for c in calls if c[:2] == ["network", "connect"]]
        self.assertLess(calls.index(execute), calls.index(["rm", "-f", proxy]))  # the proxy outlives the tests
        log = (self.out / "prepare.log").read_text(encoding="utf-8")
        printed = f"migrated production {DATABASE_URL} CI=true in backend"
        self.assertIn(container._checked_output([printed], None, [])[0], log)  # checked, as every run's log is
        self.assertNotIn(DATABASE_URL, log)  # the URL's password is masked, though the run holds no private value
        rows = self.stepped()
        self.assertEqual([(r["declared_in"], r["outcome"], r["exit_code"]) for r in rows],
                         [("ci.yml#jobs.test.steps.4", "exited", 0), ("ci.yml#jobs.test.steps.5", "exited", 3),
                          ("ci.yml#jobs.test.steps.6", "exited", 0)])
        self.assertTrue(all(isinstance(r["duration_seconds"], int) for r in rows))
        self.assertEqual(rows[1]["cause"], "it exited with code 3: broken")
        self.assertEqual(self.said.ci_steps, result["ci_steps"])
        self.assertEqual([s["outcome"] for s in result["ci_steps"]], ["exited"] * 3)
        [limits] = [row["limits"] for row in map(json.loads, (self.out / container.RECORD_NAME).read_text(
            encoding="utf-8").splitlines()) if row["phase"] == "prepare"]
        self.assertEqual(limits["seconds"], 1800 + 120)  # the steps within the observer's own time limit

    def test_a_step_that_does_not_end_in_the_time_left_is_stopped_and_the_next_ones_do_not_start(self):
        steps = [{"declared_in": "s.0", "cwd": ".", "run": "sleep 30"}, {"declared_in": "s.1", "cwd": ".", "run": "true"}]
        result = self.run_operation([], None, steps, prepare=["true"], timeout=2)
        self.assertEqual(result["state"], "done", result)
        first, second = result["ci_steps"]
        self.assertEqual((first["outcome"], first["exit_code"]), ("timeout", None))
        self.assertIn("did not end in the 2 s", first["cause"])
        self.assertEqual((second["outcome"], second["duration_seconds"]), ("timeout", 0))
        self.assertLess(first["duration_seconds"], 20)

    def test_a_run_without_a_preparation_runs_no_step_and_says_each(self):
        result = self.run_operation([], None, self.STEPS[2:])
        self.assertEqual(result["state"], "done", result)
        [step] = result["ci_steps"]
        self.assertEqual((step["outcome"], step["declared_in"]), ("not_run", "ci.yml#jobs.test.steps.6"))
        self.assertIn("no preparation", step["cause"])
        self.assertEqual(self.said.ci_steps, result["ci_steps"])

    def test_without_services_the_steps_run_in_the_preparation_s_own_network(self):
        result = self.run_operation([], None, self.STEPS[2:], prepare=["true"])
        self.assertEqual([s["outcome"] for s in result["ci_steps"]], ["exited"])
        calls = self.calls()
        self.assertEqual(self.created("daodan-pod-") + self.created("daodan-probe-"), [])
        self.assertFalse([c for c in calls if c[:2] == ["network", "disconnect"]])
        [prepare, _execute] = self.phases()
        self.assertTrue(prepare[prepare.index("--network") + 1].startswith("daodan-net-"))

    def test_an_engine_that_cannot_take_a_container_off_its_network_runs_the_steps_beside_the_services(self):
        """Kiri 0.2.0 refuses to disconnect a container from its first network (crates/kiri/src/daemon/
        engine.rs:2357). The pod no longer leaves the run's network (`T1.F.3`): the steps run beside the services there
        too, and the tests after them."""
        (self.state / "no-disconnect").write_text("", encoding="utf-8")
        self.states(PINNED, "running healthy")
        result = self.run_operation([SPEC], None, self.STEPS[2:], prepare=["true"])
        self.assertEqual(result["state"], "done", result)
        [step] = result["ci_steps"]
        self.assertEqual(step["outcome"], "exited")
        [pod] = self.created("daodan-pod-")
        self.assertTrue(pod[pod.index("--network") + 1].startswith("daodan-net-"))
        [prepare, execute] = self.phases()
        name = pod[pod.index("--name") + 1]
        self.assertEqual([prepare[prepare.index("--network") + 1], execute[execute.index("--network") + 1]],
                         [f"container:{name}"] * 2)
        self.assertEqual([s["outcome"] for s in result["services"]], ["ready"])

    def dotenv_project(self) -> Path:
        return git_project(self.scratch / "tracked", {".env": "SECRET_KEY=changethis\nPOSTGRES_PASSWORD=changethis\n",
                                                      "app.js": "module.exports = 1;\n"}, [".env", "app.js"])

    def test_a_tracked_env_file_s_values_start_the_service_and_never_reach_what_the_run_keeps(self):
        """The values are read in a container of Daodan's (`RESOLVE` in the proxy's image, with no network); the
        service starts with them in place of its names; the logs, the outputs that are text, the record and the
        result name the variable where the run printed its value."""
        self.states(PINNED, "exited ", logs="FATAL: password changethis rejected")
        spec = {**SPEC, "env": {"POSTGRES_PASSWORD": "${POSTGRES_PASSWORD}"}, "dotenv": {"POSTGRES_PASSWORD": ".env"}}
        script = ("mkdir -p ../daodan/out && echo key $(sed -n 's/^SECRET_KEY=//p' .env) > ../daodan/out/tests-0.log"
                  " && cat .env")
        project = self.dotenv_project()
        (project / ".env").chmod(0o600)  # the user's own: the reader, not root, still reads it (T3.A.6a)
        with container.beside([spec], {}) as said:
            result = container.run_in_container(project, ["sh", "-c", script], image="fake/runtime:1",
                                                out_dir=self.out, engine=self.engine, outputs=["/daodan/out"],
                                                real_env=True)
        reader = [call for call in self.created("daodan-dotenv-")]
        with tarfile.open(self.state / "containers" / reader[0][2] / "copy.tar") as given:
            assert {m.mode & 0o444 for m in given.getmembers() if m.isfile()} == {0o444}
        assert len(reader) == 1 and container.PROXY_IMAGE in reader[0]
        assert reader[0][-6:] == ["-I", "-c", container.RESOLVE, "../docker-compose", "1", ".env"]
        assert "none" == reader[0][reader[0].index("--network") + 1]
        assert reader[0][3:9] == list(container.UNPRIVILEGED)  # no capability, not root (T3.A.6a)
        [service] = self.created("daodan-svc-")
        assert "POSTGRES_PASSWORD=changethis" in service
        kept = "\n".join(path.read_text(encoding="utf-8") for path in self.out.rglob("*") if path.is_file())
        assert "changethis" not in kept and (self.out / "out" / "tests-0.log").is_file()
        assert "[.env:POSTGRES_PASSWORD,.env:SECRET_KEY]" in (self.out / "execute.log").read_text(encoding="utf-8")
        assert "changethis" not in json.dumps(result) and "changethis" not in json.dumps(said)
        assert result["state"] == "done" and "[.env:" in result["services"][0]["cause"]

    def test_selected_file_is_private_to_the_start_and_the_process_keeps_its_own_override(self):
        body = ("# private note\r\nBASE='from file' # private note\r\n"
                'URL="${BASE}/path #1"\r\nEMPTY=\r\nPIN=1234\r\nSERVER=database-only\r\n')
        project = git_project(self.scratch / "selected", {"api/.env": body}, ["api/.env"])
        spec = {**SPEC, "proxied": True, "env": {"PASSWORD": "${SERVER}"}, "dotenv": {"SERVER": "api/.env"}}
        check = 'test -z "${URL+x}${BASE+x}${TOKEN+x}" && ! grep -Eq "from file|database-only|1234" api/.env'
        script = ('test "$URL" = process-only && test "$TOKEN" = start-only && test -z "${BASE+x}${EMPTY+x}${PIN+x}" '
                  '&& test "$(wc -l < api/.env)" -eq 3 && ! grep -q "private note" api/.env '
                  '&& grep -Fq "BASE=\x27from file\x27" api/.env && grep -Fq \x27URL="${BASE}/path #1"\x27 api/.env '
                  '&& grep -q "^EMPTY=" api/.env')
        with container.beside([spec], {}):
            result = container.run_in_container(
                project, ["sh", "-c", script], image="fake/runtime:1", out_dir=self.out, engine=self.engine,
                prepare=["sh", "-c", check], before_start=["sh", "-c", check],
                file_env={"api/.env": ["BASE", "URL", "EMPTY"]}, secret_env={"URL": "process-only", "TOKEN": "start-only"})
        assert result["state"] == "done" and result["exit_code"] == 0, result
        prepared, verified, started = [args for args in self.phases() if "fake/runtime:1" in args]
        service, = self.created("daodan-svc-")
        assert "PASSWORD=database-only" in service and "PASSWORD=database-only" not in started
        for args in (prepared, verified, service):
            assert "URL=process-only" not in args and "TOKEN=start-only" not in args
        assert (project / "api/.env").read_bytes() == body.encode()
        assert all(["rm", "-f", args[args.index("--name") + 1]] in self.calls() for args in self.phases())
        assert not list((self.state / "volumes").iterdir())

    def test_selected_file_fails_closed_for_an_unselected_dependency_or_a_missing_key(self):
        project = git_project(self.scratch / "dependency", {".env": "BASE=quiet-secret\nURL=${BASE}/path\n"}, [".env"])
        for options in ({"file_env": {".env": ["URL"]}}, {"file_env": {".env": ["MISSING"]}},
                        {"file_env": {"absent.env": ["URL"]}}, {"dotenv_env": [("MISSING", ".env")]},
                        {"dotenv_env": [("*", ".env")]}):
            result = container.run_in_container(project, ["exit", "0"], image="fake/runtime:1",
                                                out_dir=self.out, engine=self.engine, **options)
            assert result["state"] == "gap" and ".env" in result["cause"], result
            assert "quiet-secret" not in json.dumps(result)
        assert not self.phases()
        with pytest.raises(container.Gap, match="MISSING"):
            container.filled({**SPEC, "dotenv": {"MISSING": ".env"}}, {})

    def test_selected_file_stays_out_of_the_sibling_and_the_driver_when_the_start_is_an_image(self):
        project = self.dotenv_project()
        services = [{**SPEC, "files": [[".env", "/app/.env"]], "proxied": True, "name": name}
                    for name in ("app", "sibling")]
        with container.beside(services, {}):
            result = container.run_in_container(
                project, ["exit", "0"], image="fake/runtime:1", out_dir=self.out, engine=self.engine,
                file_env={".env": ["SECRET_KEY"]}, app_service="app", secret_env={"MODE": "app-only"})
        assert result["state"] == "done", result
        app, sibling = self.created("daodan-svc-")
        for args in (app, sibling):
            path = self.state / "containers" / args[args.index("--name") + 1] / "fs/app/.env"
            if args == app:
                assert path.read_text() == "SECRET_KEY=changethis\n" and "MODE=app-only" in args
            else:
                assert "changethis" not in path.read_text() and "MODE=app-only" not in args
        assert "MODE=app-only" not in self.phases()[-1]

    def test_a_supplied_file_reaches_the_app_alone_and_is_masked_in_what_it_prints(self):
        key = "-----BEGIN KEY-----\nMFkwEwYHKoZIzj0CAQYI\npassphrase: 'correct horse'\n-----END KEY-----\n"
        project, files = self.dotenv_project(), {"/keys/a/public.pem": key.encode(), "/keys/raw": b"\xff\x00\x01"}
        with container.beside([{**SPEC, "proxied": True, "name": name} for name in ("app", "sibling")], {}):
            result = container.run_in_container(
                project, ["sh", "-c", "echo MFkwEwYHKoZIzj0CAQYI; echo bad correct horse"], image="fake/runtime:1",
                out_dir=self.out, engine=self.engine, app_service="app", secret_files=files)
        assert result["state"] == "done", result
        app, sibling = (self.state / "containers" / args[args.index("--name") + 1] / "fs" for args in self.created("daodan-svc-"))
        assert (app / "keys/a/public.pem").read_text() == key and (app / "keys/raw").read_bytes() == files["/keys/raw"]
        assert not (sibling / "keys").exists()
        assert (self.out / "execute.log").read_text().endswith(
            "\n[file:/keys/a/public.pem:2]\nbad [file:/keys/a/public.pem:3:value]\n")
        kept = "\n".join(path.read_text(encoding="utf-8") for path in self.out.rglob("*") if path.is_file())
        assert "MFkw" not in kept + json.dumps(result) and "correct horse" not in kept

    def test_a_supplied_file_reaches_a_process_after_its_build_and_its_tests(self):
        seen, original = [], container.phase

        def look(engine, name, **kwargs):
            copy = kwargs["copy"]  # the project's tar at a path; the supplied files as what opens theirs, at no path
            with (copy() if callable(copy) else copy.open("rb")) if copy else contextlib.nullcontext() as handle, \
                    tarfile.open(fileobj=handle) if copy else contextlib.nullcontext([]) as bundle:
                seen.append((name, [member.name for member in bundle if "public.pem" in member.name]))
            return original(engine, name, **kwargs)

        options = dict(image="fake/runtime:1", out_dir=self.out, engine=self.engine, secret_files={"/keys/public.pem": b"key"})
        with mock.patch.object(container, "phase", look):
            result = container.run_in_container(self.dotenv_project(), ["exit", "0"], prepare=["exit", "0"],
                                                before_start=["exit", "0"], **options)
        assert result["state"] == "done", result
        assert seen[-1] == ("execute", ["keys/public.pem"]) and len(seen) == 3
        assert not any(found for _, found in seen[:-1])
        with pytest.raises(ValueError, match="preparation"):
            container.run_in_container(self.dotenv_project(), ["exit", "0"], **options)

    def test_selected_file_is_cleaned_up_even_when_the_execution_is_cancelled(self):
        project = self.dotenv_project()
        copies = []
        original = container.phase

        def cancel(engine, phase, **kwargs):
            if phase == "execute":
                copies.append(kwargs["copy"])
                assert copies[-1].is_file()
                raise KeyboardInterrupt
            return original(engine, phase, **kwargs)

        with self.assertRaises(KeyboardInterrupt), mock.patch.object(container, "phase", cancel), \
                container.beside([], {}, file_env={".env": ["SECRET_KEY"]}):
            container.run_in_container(project, ["exit", "0"], image="fake/runtime:1", out_dir=self.out, engine=self.engine)
        assert not copies[0].exists() and container.BESIDE_ENV.get() == ((), {}, {})
        assert container.HELD.get() is None
        assert not list((self.scratch / "volumes").glob("*.json"))

    def test_selected_file_is_not_delivered_after_a_failed_build(self):
        result = container.run_in_container(
            self.dotenv_project(), ["exit", "0"], image="fake/runtime:1", out_dir=self.out, engine=self.engine,
            prepare=["exit", "0"], before_start=["exit", "17"], file_env={".env": ["SECRET_KEY"]})
        assert result["exit_code"] == 17 and len(self.phases()) == 2
        assert not list((self.state / "volumes").iterdir())

    def test_build_args_explicitly_selected_for_both_phases_never_reach_what_the_run_keeps(self):
        """`dotenv_env`: a Dockerfile stage's ARG from the tracked .env is in the environment of every RUN after it,
        as BuildKit gives it: the preparation's (its `${NAME}` words) and the execution's (the stage's RUN the
        analyzer runs), which writes it into a file the test reads back with the variable in place of its value."""
        script = 'mkdir -p ../daodan/out && echo "arg=$SECRET_KEY" > ../daodan/out/arg.txt && echo "$SECRET_KEY"'
        result = container.run_in_container(self.dotenv_project(), ["sh", "-c", script], image="fake/runtime:1",
                                            out_dir=self.out, engine=self.engine, prepare=["exit", "0"],
                                            outputs=["/daodan/out"],
                                            dotenv_env=[("SECRET_KEY", ".env")], prepare_dotenv=[("SECRET_KEY", ".env")])
        [prepared, executed] = [call for call in self.created("daodan-") if "fake/runtime:1" in call]
        assert "SECRET_KEY=changethis" in prepared and "SECRET_KEY=changethis" in executed
        assert not any(word.startswith("MISSING=") for call in (prepared, executed) for word in call)
        assert result["state"] == "done", result
        [arg] = [Path(path) for path in result["outputs"] if path.endswith("arg.txt")]
        masked = "[.env:POSTGRES_PASSWORD,.env:SECRET_KEY]"  # the value both variables hold
        assert arg.read_text(encoding="utf-8") == f"arg={masked}\n"
        assert masked in (self.out / "execute.log").read_text(encoding="utf-8")
        kept = "\n".join(path.read_text(encoding="utf-8") for path in self.out.rglob("*") if path.is_file())
        assert "changethis" not in kept and "changethis" not in json.dumps(result)

    def test_an_output_that_holds_a_value_after_masking_is_withheld_with_a_gap_and_off_the_record(self):
        """The execution's `-DVERSION=$SECRET_KEY` build writes its compilation database, masked as JSON, and an
        index that holds the value, which the run neither keeps, nor lists, nor puts on record: a gap names it."""
        script = ('mkdir -p ../daodan/out && printf \'[{"command": "c++ -DVERSION=%s -c a.cpp"}]\' "$SECRET_KEY" '
                  '> ../daodan/out/compile_commands.json && printf "scip\\000%s\\001" "$SECRET_KEY" '
                  '> ../daodan/out/index.scip')
        result = container.run_in_container(self.dotenv_project(), ["sh", "-c", script], image="fake/runtime:1",
                                            out_dir=self.out, engine=self.engine, outputs=["/daodan/out"],
                                            dotenv_env=[("SECRET_KEY", ".env")])
        assert result["state"] == "done", result
        assert [Path(path).name for path in result["outputs"]] == ["compile_commands.json"]
        [database] = json.loads(Path(result["outputs"][0]).read_text(encoding="utf-8"))
        assert database["command"] == "c++ -DVERSION=[.env:POSTGRES_PASSWORD,.env:SECRET_KEY] -c a.cpp"
        [gap] = [gap for gap in result["gaps"] if gap["kind"] == "output_withheld"]
        assert gap["path"].endswith("index.scip") and gap["variables"] == [".env:POSTGRES_PASSWORD", ".env:SECRET_KEY"]
        rows = [json.loads(line) for line in (self.out / container.RECORD_NAME).read_text().splitlines()]
        assert not any("index.scip" in path for row in rows for path in row.get("outputs") or ())
        assert not any(b"changethis" in path.read_bytes() for path in self.out.rglob("*") if path.is_file())

    def test_an_example_env_file_s_values_are_public_and_an_output_that_holds_them_is_kept(self):
        """hoppscotch's `.env.example` (D-291): a tracked example file's values are public, as its name says, so an
        index that holds one is kept as written and no gap names it; one that holds the value of a true `.env` is
        withheld; a value both hold stays masked, named by the true file's variable only."""
        project = git_project(self.scratch / "example", {
            ".env.example": "VITE_BASE_URL=http://localhost:3000\nSHARED=sharedsecret\n",
            ".env.local.sample": "PROXY_APP_URL=http://localhost:9159\n",
            ".env": "SECRET_KEY=changethis\nSHARED=sharedsecret\n", "app.js": "\n"},
            [".env.example", ".env.local.sample", ".env", "app.js"])
        script = ('mkdir -p ../daodan/out && printf "scip\\000%s %s\\001" "$(sed -n "s/^VITE_BASE_URL=//p" '
                  '.env.example)" "$(sed -n "s/^PROXY_APP_URL=//p" .env.local.sample)" > ../daodan/out/public.scip'
                  ' && printf "scip\\000%s\\001" "$(sed -n "s/^SECRET_KEY=//p" .env)" > ../daodan/out/secret.scip'
                  ' && echo shared $(sed -n "s/^SHARED=//p" .env.example)')
        result = container.run_in_container(project, ["sh", "-c", script], image="fake/runtime:1", out_dir=self.out,
                                            engine=self.engine, outputs=["/daodan/out"], real_env=True)
        assert result["state"] == "done", result
        assert [Path(path).name for path in result["outputs"]] == ["public.scip"]
        assert Path(result["outputs"][0]).read_bytes() == b"scip\x00http://localhost:3000 http://localhost:9159\x01"
        assert [(gap["path"], gap["variables"]) for gap in result["gaps"] if gap["kind"] == "output_withheld"] == [
            ("out/secret.scip", [".env:SECRET_KEY"])]
        assert "shared [.env:SHARED]" in (self.out / "execute.log").read_text(encoding="utf-8")
        assert not any(b"changethis" in path.read_bytes() or b"sharedsecret" in path.read_bytes()
                       for path in self.out.rglob("*") if path.is_file())

    def test_private_output_hides_short_values_even_when_they_match_part_of_a_word(self):
        project = git_project(self.scratch / "short", {".env": "DB=app\nDEBUG=true\nSECRET_KEY=changethis\n",
                                                       "main.js": "\n"}, [".env", "main.js"])  # no path holds `app`
        result = container.run_in_container(project, ["sh", "-c", "cat .env && echo application"],
                                            image="fake/runtime:1", out_dir=self.out, engine=self.engine,
                                            real_env=True)
        assert result["state"] == "done", result
        log = (self.out / "execute.log").read_text(encoding="utf-8")
        assert "DB=[.env:DB]" in log and "[.env:DB]lication" in log and "SECRET_KEY=[.env:SECRET_KEY]" in log
        assert "DEBUG=[.env:DEBUG]" in log
        assert not any(g["kind"] == "mask_partial" for g in result.get("gaps", ()))

    def acme_project(self) -> Path:
        """A private project's words (D-311): its `.env.dev` and `.env.prod` hold values its files' names hold;
        the API key stands in a note Git does not track, which publishes nothing."""
        return git_project(self.scratch / "acme", {
            ".env.dev": "VERTEX_LOCATION=global\nMONGODB_DATABASE=acme\nAPI_KEY=sk-live-9f31\n",
            ".env.prod": "ACME_ENV=prod\n", "react-app/src/lib/globalTheme.ts": "export {}\n",
            "references/acme.md": "# notes\n", "product.svg": "<svg/>\n", "notes.txt": "sk-live-9f31\n"},
            [".env.dev", ".env.prod", "react-app/src/lib/globalTheme.ts", "references/acme.md",
             "product.svg"])

    def test_a_value_the_project_publishes_is_no_secret_and_an_answer_listing_the_paths_is_kept(self):
        """A private project, 18 November 2026: go-enry's answer listed `globalTheme.ts` and was withheld for
        `VERTEX_LOCATION=global`. A value the project's tracked files hold, by name or by content, is its public
        text: the answer, an index and the log keep it as written, and no gap names it."""
        answer = ('[{"path": "react-app/src/lib/globalTheme.ts"}, {"path": "references/acme.md"}, '
                  '{"path": "product.svg"}]')
        script = (f"mkdir -p ../daodan/out && printf '%s' '{answer}' > ../daodan/out/stdout"
                  " && printf 'scip\\000global prod acme\\001' > ../daodan/out/index.scip && echo region global env prod")
        result = container.run_in_container(self.acme_project(), ["sh", "-c", script], image="fake/runtime:1",
                                            out_dir=self.out, engine=self.engine, outputs=["/daodan/out"])
        assert result["state"] == "done", result
        assert sorted(Path(path).name for path in result["outputs"]) == ["index.scip", "stdout"]
        assert (self.out / "out" / "stdout").read_text(encoding="utf-8") == answer
        assert (self.out / "out" / "index.scip").read_bytes() == b"scip\x00global prod acme\x01"
        assert not [gap for gap in result.get("gaps") or () if gap["kind"] in ("output_withheld", "mask_partial")]
        assert "region global env prod" in (self.out / "execute.log").read_text(encoding="utf-8")
        [reader] = self.created("daodan-dotenv-")
        assert f"DAODAN_PUBLIC={container.PUBLIC_SECONDS}" in reader

    def test_a_value_only_the_env_files_hold_is_masked_in_text_and_withholds_an_output_that_is_not(self):
        """The API key stands in no tracked file but `.env.dev`: what the run printed and a JSON answer name the
        variable in its place, and an index that holds it is withheld, the gap naming the variable."""
        script = ("mkdir -p ../daodan/out && key=$(sed -n 's/^API_KEY=//p' .env.dev) && echo \"key $key\""
                  " && printf '{\"key\": \"%s\"}' \"$key\" > ../daodan/out/answer.json"
                  " && printf 'scip\\000%s\\001' \"$key\" > ../daodan/out/index.scip")
        result = container.run_in_container(self.acme_project(), ["sh", "-c", script], image="fake/runtime:1",
                                            out_dir=self.out, engine=self.engine, outputs=["/daodan/out"],
                                            real_env=True)
        assert result["state"] == "done", result
        assert [Path(path).name for path in result["outputs"]] == ["answer.json"]
        assert json.loads((self.out / "out" / "answer.json").read_text(encoding="utf-8")) == {
            "key": "[.env.dev:API_KEY]"}
        assert "key [.env.dev:API_KEY]" in (self.out / "execute.log").read_text(encoding="utf-8")
        [gap] = [gap for gap in result["gaps"] if gap["kind"] == "output_withheld"]
        assert gap["path"] == "out/index.scip" and gap["variables"] == [".env.dev:API_KEY"]
        assert not any(b"sk-live-9f31" in path.read_bytes() for path in self.out.rglob("*") if path.is_file())

    def test_a_command_that_never_saw_a_value_keeps_what_it_wrote_untouched(self):
        """Blind commands get placeholders only. Their outputs stay intact, including binary ones."""
        script = ("mkdir -p ../daodan/out && cat .env > ../daodan/out/stdout"
                  " && printf 'scip\\000%s\\001' \"$(cat .env)\" > ../daodan/out/index.scip && cat .env")
        result = container.run_in_container(self.dotenv_project(), ["sh", "-c", script], image="fake/runtime:1",
                                            out_dir=self.out, engine=self.engine, outputs=["/daodan/out"], blind=True)
        assert result["state"] == "done", result
        [reader] = self.created("daodan-dotenv-")
        assert "DAODAN_BLIND=1" in reader
        printed = (f"POSTGRES_PASSWORD={placed('.env', 'POSTGRES_PASSWORD')}\n"
                   f"SECRET_KEY={placed('.env', 'SECRET_KEY')}\n")
        assert (self.out / "out" / "stdout").read_text(encoding="utf-8") == printed
        assert (self.out / "out" / "index.scip").read_bytes() == b"scip\x00" + printed.rstrip("\n").encode() + b"\x01"
        assert sorted(Path(path).name for path in result["outputs"]) == ["index.scip", "stdout"]
        assert not result.get("gaps") and printed in (self.out / "execute.log").read_text(encoding="utf-8")
        assert not any(b"changethis" in path.read_bytes() for path in self.out.rglob("*") if path.is_file())

    def test_a_tracked_env_file_whose_values_cannot_be_read_stops_the_run_with_its_cause(self):
        (self.state / "no-dotenv").write_text("", encoding="utf-8")
        result = container.run_in_container(self.dotenv_project(), ["exit", "0"], image="fake/runtime:1",
                                            out_dir=self.out, engine=self.engine)
        assert result["state"] == "failed" and ".env" in result["cause"]
        assert not [call for call in self.calls() if call[0] == "create" and "fake/runtime:1" in call]
        assert not [call for call in self.created("daodan-dotenv-") if not [
            other for other in self.calls() if other[:2] == ["rm", "-f"] and other[-1] == call[call.index("--name") + 1]]]

    def test_tracked_env_files_carry_placeholders_by_default_while_examples_stay_and_services_still_get_values(self):
        """By default (`real_env=False`), tracked non-example env files enter `/work` with `./daodan-dotenv-...`
        placeholders instead of secret values, published examples stay untouched, `.envrc`/`*.tfvars` are in
        the copy as the project holds them, and services still receive their interpolated `.env` values."""
        project = git_project(self.scratch / "default-named", {
            ".env": "# cfg\nSECRET_KEY=changethis\nPOSTGRES_PASSWORD=changethis\nPORT=5432\nDEBUG=true\n",
            ".env-prod": "PROD_TOKEN=prodsecret99\n",
            ".flaskenv": "FLASK_SECRET=flasksecret88\n",
            ".env.example": "PUBLIC_URL=http://localhost:3000\n",
            ".envrc": "export DIRENV_SECRET=direnvsecret77\n",
            "prod.tfvars": 'db_pass = "tfvarssecret66"\n',
            "app.js": "module.exports = 1;\n",
        }, [".env", ".env-prod", ".flaskenv", ".env.example", ".envrc", "prod.tfvars", "app.js"])
        spec = {**SPEC, "env": {"POSTGRES_PASSWORD": "${POSTGRES_PASSWORD}"}, "dotenv": {"POSTGRES_PASSWORD": ".env"}}
        script = (
            "mkdir -p ../daodan/out && cp .env ../daodan/out/seen-env.txt "
            "&& cp .env-prod ../daodan/out/seen-prod.txt && cp .flaskenv ../daodan/out/seen-flask.txt "
            "&& cp .env.example ../daodan/out/seen-example.txt "
            "&& test -e .envrc && test -e prod.tfvars"
        )
        with container.beside([spec], {}) as said:
            result = container.run_in_container(project, ["sh", "-c", script], image="fake/runtime:1",
                                                out_dir=self.out, engine=self.engine, outputs=["/daodan/out"])
        assert result["state"] == "done" and result["exit_code"] == 0, result
        seen_env = (self.out / "out" / "seen-env.txt").read_text(encoding="utf-8")
        assert seen_env == (f"DEBUG={placed('.env', 'DEBUG')}\nPORT={placed('.env', 'PORT')}\n"
                            f"POSTGRES_PASSWORD={placed('.env', 'POSTGRES_PASSWORD')}\n"
                            f"SECRET_KEY={placed('.env', 'SECRET_KEY')}\n")
        assert (self.out / "out" / "seen-prod.txt").read_text(encoding="utf-8") == (
            f"PROD_TOKEN={placed('.env-prod', 'PROD_TOKEN')}\n"
        )
        assert (self.out / "out" / "seen-flask.txt").read_text(encoding="utf-8") == (
            f"FLASK_SECRET={placed('.flaskenv', 'FLASK_SECRET')}\n"
        )
        assert (self.out / "out" / "seen-example.txt").read_text(encoding="utf-8") == (
            "PUBLIC_URL=http://localhost:3000\n"
        )
        [service] = self.created("daodan-svc-")
        assert "POSTGRES_PASSWORD=changethis" in service
        kept = "\n".join(path.read_text(encoding="utf-8") for path in self.out.rglob("*") if path.is_file())
        for secret_val in ("changethis", "prodsecret99", "flasksecret88", "direnvsecret77", "tfvarssecret66"):
            assert secret_val not in kept and secret_val not in json.dumps(result) and secret_val not in json.dumps(said)

    def test_missing_placeholders_stop_a_blind_run_before_the_project_starts(self):
        with mock.patch.object(container, "_named_answer", return_value={}):
            result = container.run_in_container(self.dotenv_project(), ["exit", "0"], image="fake/runtime:1",
                                                out_dir=self.out, engine=self.engine, blind=True)
        assert result["state"] == "failed" and ".env" in result["cause"]
        assert not [call for call in self.calls() if call[0] == "create" and "fake/runtime:1" in call]

    def test_rejected_example_does_not_block_other_files_or_expose_values(self):
        files = {".env": "SECRET=private-value\n", ".env.sample": "GOOD=published-value\n",
                 "other/.env.example": "BAD=${ABSENT:?private-detail}\n"}
        project = git_project(self.scratch / "mixed", files, list(files))
        blind_read = read_env(project, *files, DAODAN_BLIND="1")
        assert container.dotenv_answer(blind_read.stdout, blind_read.returncode) == {}
        assert container._named_answer(blind_read.stdout) == {
            ".env": f"SECRET={placed('.env', 'SECRET')}\n", ".env.sample": f"GOOD={placed('.env.sample', 'GOOD')}\n",
            "other/.env.example": None}
        assert "private-detail" not in blind_read.stdout + blind_read.stderr
        for blind in (False, True):
            with self.subTest(blind=blind):
                result = container.run_in_container(
                    project, ["sh", "-ec", 'test "$GOOD" = published-value && cat .env other/.env.example'],
                    image="fake/runtime:1", out_dir=self.out, engine=self.engine, blind=blind,
                    dotenv_env=[("*", ".env.sample")])
                assert result["state"] == "done" and result["exit_code"] == 0, result
                gap, = result["gaps"]
                assert gap["kind"] == "manifest_unreadable" and gap["path"] == "other/.env.example"
                assert gap["cause"] and gap["remedy"] and "private-detail" not in json.dumps(result)
                log = (self.out / "execute.log").read_text(encoding="utf-8")
                assert placed(".env", "SECRET") in log and "private-value" not in log
                assert ("private-detail" in log) == (not blind)

    def test_invalid_dotenv_stops_a_blind_run_without_leaking_compose_diagnostics(self):
        project = self.dotenv_project()
        (project / ".env").write_text("KEY='secret-without-closing-quote\n", encoding="utf-8")
        (project / ".env.example").write_text("PORT=8080\n", encoding="utf-8")
        (project / "outside").symlink_to("../elsewhere")
        subprocess.run(["git", "-C", str(project), "add", ".env.example", "outside"], check=True)
        result = container.run_in_container(project, ["exit", "0"], image="fake/runtime:1",
                                            out_dir=self.out, engine=self.engine, blind=True)
        assert result["state"] == "gap" and "Compose" in result["cause"] and "syntax" in result["remedy"]
        assert any(gap["kind"] == "link_outside" for gap in result["gaps"])
        assert not [call for call in self.calls() if call[0] == "create" and "fake/runtime:1" in call]
        assert "secret-without" not in json.dumps(result)
        assert not any(b"secret-without" in path.read_bytes() for path in self.out.rglob("*") if path.is_file())

    def test_dotenv_handles_multiline_crlf_and_glob_root(self):
        work = self.scratch / "work[1]"
        work.mkdir()
        (work / ".env").write_bytes(
            b'PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\r\n'
            b'kX9mP2vQ8rT4wZ7yB1nC=\r\n'
            b'mN4pQ8rS2tU6vW0xY3zA==\r\n'
            b'# internal-secret-comment\r\n'
            b'-----END PRIVATE KEY-----"\r\n'
            b'FOO="a # b"\r\n'
            b'PORT=8000\r\n'
            b"GRPC='4317'\r\n"
            b'DEBUG=true\r\n'
            b'EMPTY=\r\n'
            b'AFTER=keep_masked_val\r\n'
        )
        said = read_env(work, ".env", DAODAN_BLIND="1")
        rewritten = container._named_answer(said.stdout)[".env"]
        assert rewritten == (f"AFTER={placed('.env', 'AFTER')}\nDEBUG=true\nEMPTY=\n"
                             f"FOO={placed('.env', 'FOO')}\nGRPC=4317\nPORT=8000\n"
                             f"PRIVATE_KEY={placed('.env', 'PRIVATE_KEY')}\n")
        for leaked in ("kX9mP2vQ8rT4wZ7yB1nC", "mN4pQ8rS2tU6vW0xY3zA", "internal-secret-comment", "keep_masked_val"):
            assert leaked not in rewritten

    def test_without_services_nothing_of_a_pod(self):
        self.run_operation(())
        self.assertEqual(self.created("daodan-pod-") + self.created("daodan-svc-"), [])
        self.assertEqual([c for c in self.calls() if c[0] == "pull"], [])
        execute = self.created("daodan-")[-1]
        self.assertTrue(execute[execute.index("--network") + 1].startswith("daodan-net-"))  # behind the proxy

    def test_an_image_name_gets_the_registry_docker_reads_into_it(self):
        self.assertEqual([container.qualified(name) for name in (
            "postgres:16", "bitnami/redis:7", "ghcr.io/acme/db:1", "localhost:5000/db", "registry:5000/a/b",
            "postgres@sha256:" + "b" * 64)], [
            "docker.io/library/postgres:16", "docker.io/bitnami/redis:7", "ghcr.io/acme/db:1", "localhost:5000/db",
            "registry:5000/a/b", "docker.io/library/postgres@sha256:" + "b" * 64])


# ------------------------------------------------------------------ the step

def observer_of(seen: dict, runs: list[list[dict]], state: str = "ran", stepped: list[list[dict]] = (),
                found: list[dict] = ()):
    """A Python observer with a container run per item of `runs`, each starting the services with those outcomes
    and the CI's steps with those of `stepped` (as `container.run_in_container` does within `container.beside`),
    that keeps what it was planned and says the gaps `found`."""
    def observe(project, planned, out_dir, engine):
        services, env, steps, said = container.BESIDE.get()
        seen.update(planned, services=services, env=env, steps=steps)
        for outcomes in runs:
            said.services.extend(outcomes)
        for outcomes in stepped:
            said.ci_steps.extend(outcomes)
        return {"state": state, "sites": [], "gaps": [dict(gap) for gap in found],
                "runs": [{"root": ".", "runner": "pytest", "state": "ran"}]} \
            if state == "ran" else {"state": state, "cause": "no engine", "remedy": "start one"}
    return SimpleNamespace(NAME="dynamic-fake-python", VERSION="1", LANGUAGES=("python",),
                           external=lambda callee: {"manager": "python", "package": "x", "version": None},
                           plan=lambda record, files, read: {"runs": [{"root": ".", "runner": "pytest",
                                                                       "declared_in": "pyproject.toml"}], "gaps": []},
                           observe=observe)


def run_step(tmp_path, entries: list[dict], runs: list[list[dict]], state: str = "ran", ci_steps=(), stepped=(),
             found=()):
    _project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    seen: dict = {}
    record = {"services": entries, "tests": [], "ci_steps": list(ci_steps)}
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(dynamic, "observers", return_value=[observer_of(seen, runs, state, stepped, found)]):
        _result, events, _asked = step(manifest)
    return seen, events


def test_the_step_starts_the_services_beside_every_container_run_and_says_which_did_not_start(tmp_path):
    broken = {**TUDUDI, "name": "cache", "image": "redis:7", "declared_in": "ci.yml#jobs.test.services.cache",
              "ports": ["6380:6379"], "options": "", "env": {}}
    run = [{"name": "postgres", "image": "postgres:16-alpine", "outcome": "ready"},
           {"name": "cache", "image": "redis:7", "outcome": "failed",
            "cause": "pull of docker.io/library/redis:7 failed with code 1: pull access denied"}]
    seen, events = run_step(tmp_path, [TUDUDI, broken], [run, run])  # two builds, as the JVM observer's
    assert seen["services"] == [SPEC, {"name": "cache", "image": "redis:7", "host": "localhost", "env": {},
                                       "args": [], "command": []}]
    assert seen["env"] == {"DATABASE_URL": DATABASE_URL}
    assert container.BESIDE.get() is None  # only the observers' runs start them
    [failed] = gaps(events, "service_unavailable")
    assert (failed["name"], failed["image"], failed["path"]) == ("cache", "redis:7", "ci.yml#jobs.test.services.cache")
    assert "pull access denied" in failed["detail"]
    [partial] = gaps(events, "service_incomplete")
    assert partial["name"] == "cache" and "6380 to its port 6379" in partial["detail"]


def test_an_observer_that_starts_no_service_is_said_and_one_without_a_container_is_not(tmp_path):
    seen, events = run_step(tmp_path / "a", [TUDUDI], [])
    [gap] = gaps(events, "service_unavailable")
    assert gap["name"] == "postgres" and "starts no service" in gap["detail"] and "dynamic-fake-python" in gap["detail"]
    seen, events = run_step(tmp_path / "b", [TUDUDI], [], state="gap")
    assert gaps(events, "service_unavailable") == []


def test_the_app_s_run_gets_the_services_says_its_own_gaps_and_not_again_those_the_observers_said(tmp_path):
    """The exploration's container run in the step starts the CI's services with the variables their job gives, as the
    observers' runs do (`dynamic.app.plan`'s `beside`); a service that did not start in it is the app's own gap, and
    what the CI's declaration leaves out, which the step said with the observers, is not said again."""
    _project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    broken = {**TUDUDI, "name": "cache", "image": "redis:7", "declared_in": "ci.yml#jobs.test.services.cache",
              "ports": ["6380:6379"], "options": "", "env": {}}
    started = [{"name": "postgres", "image": "postgres:16-alpine", "outcome": "ready"},
               {"name": "cache", "image": "redis:7", "outcome": "failed", "cause": "pull access denied"}]
    record = {"services": [TUDUDI, broken], "tests": [], "ci_steps": [], "starts": [
        {"root": ".", "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"], "surface": "web",
         "declared_in": "package.json#scripts.start", "port": 3000, "needs_build": False}]}
    seen, given = {}, {}

    def box(project, command, **options):  # the app's run, as `container.run_in_container` within `container.beside`
        services, env, _steps, said = container.BESIDE.get()
        given.update(services=services, env=env)
        said.services.extend(started)
        return {"state": "done", "exit_code": 0, "outputs": []}
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(dynamic, "observers", return_value=[observer_of(seen, [started])]):
        _result, events, _asked = step(manifest, box)
    assert given == {"services": seen["services"], "env": {"DATABASE_URL": DATABASE_URL}}
    assert [gap["detail"].rpartition("; ")[2] for gap in gaps(events, "service_unavailable")] == [
        "the tests ran without it", "the app ran without it"]
    [partial] = gaps(events, "service_incomplete")  # the declaration's, said once for the step
    assert partial["name"] == "cache"


def test_the_step_runs_the_ci_s_steps_before_each_observer_s_tests_and_says_those_that_did_not(tmp_path):
    """The steps before the tests the observer runs reach its container runs; one that failed in its runs is a
    `ci_step_failed` gap once, one that cannot run a `ci_step_not_run` gap."""
    facts = [{"declared_in": "ci.yml#jobs.test.steps.2", "tests": "pyproject.toml", "name": "Migrate", "cwd": ".",
              "run": "alembic upgrade head"},
             {"declared_in": "ci.yml#jobs.test.steps.3", "tests": "pyproject.toml", "name": "Cache",
              "cause": "it uses actions/cache@v4: Daodan runs no action"},
             {"declared_in": "ci.yml#jobs.web.steps.1", "tests": "web/package.json#scripts.test", "cwd": "web",
              "run": "npm ci"}]
    failed = [{"declared_in": "ci.yml#jobs.test.steps.2", "name": "Migrate", "outcome": "exited", "exit_code": 1,
               "duration_seconds": 3, "cause": "it exited with code 1: FATAL: no such table"}]
    unprepared = [{**failed[0], "outcome": "not_run", "exit_code": None, "duration_seconds": 0,
                   "cause": "the run has no preparation, at whose end Daodan runs the CI's steps"}]
    facts.append({"declared_in": "ci.yml#jobs.test.steps.4", "tests": "pyproject.toml", "name": "Tests", "test": True,
                  "env": {"FASTAPI_ENV": "development", "KEY": "${{ secrets.KEY }}"}})
    seen, events = run_step(tmp_path, [], [], ci_steps=facts, stepped=[failed, unprepared, failed])
    assert seen["steps"] == [{"declared_in": "ci.yml#jobs.test.steps.2", "name": "Migrate", "cwd": ".",
                              "run": "alembic upgrade head"}]
    assert seen["env"] == {"FASTAPI_ENV": "development"}  # the test step's, as the CI gives them its runner
    [unset] = gaps(events, "ci_step_incomplete")
    assert unset["path"] == "ci.yml#jobs.test.steps.4" and "KEY" in unset["detail"]
    [said] = gaps(events, "ci_step_failed")
    assert said["path"] == "ci.yml#jobs.test.steps.2" and "Migrate" in said["detail"] and "no such table" in said["detail"]
    [skipped] = gaps(events, "ci_step_not_run")
    assert skipped["path"] == "ci.yml#jobs.test.steps.3"
    assert container.BESIDE.get() is None


def runs_of_two_steps(tmp_path, entries: list[dict], runs=(), ci_steps=(), stepped=()) -> int:
    """How many times `observer_of`'s observer runs in two analyses of the same snapshot."""
    _project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    calls = []
    module = observer_of({}, list(runs), stepped=list(stepped))
    observe = module.observe
    module.observe = lambda *given: calls.append(given) or observe(*given)
    record = {"services": entries, "tests": [], "ci_steps": list(ci_steps)}
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(dynamic, "observers", return_value=[module]):
        step(manifest)
        step(manifest)
    return len(calls)


MIGRATE = {"declared_in": "ci.yml#jobs.test.steps.2", "tests": "pyproject.toml", "name": "Migrate", "cwd": ".",
           "run": "alembic upgrade head"}


def test_a_run_where_a_service_did_not_start_runs_again_at_the_next_analysis(tmp_path):
    """The owner's decision (28 November 2026, T3.B.36): a finished run without a service of the CI is not reused; one
    where every service started is."""
    ready = [{"name": "postgres", "image": "postgres:16-alpine", "outcome": "ready"}]
    failed = [{**ready[0], "outcome": "failed", "cause": "pull of docker.io/library/postgres:16-alpine failed"}]
    assert runs_of_two_steps(tmp_path / "failed", [TUDUDI], [failed]) == 2
    assert runs_of_two_steps(tmp_path / "ready", [TUDUDI], [ready]) == 1


@pytest.mark.parametrize("outcome", [
    {"outcome": "exited", "exit_code": 1, "cause": "it exited with code 1: FATAL: no such table"},  # ci_step_failed
    {"outcome": "not_run", "exit_code": None,  # ci_step_not_run
     "cause": "the run has no preparation, at whose end Daodan runs the CI's steps"}])
def test_a_run_where_a_step_of_the_ci_failed_or_did_not_run_runs_again_at_the_next_analysis(tmp_path, outcome):
    row = {"declared_in": MIGRATE["declared_in"], "name": "Migrate", "duration_seconds": 1, **outcome}
    assert runs_of_two_steps(tmp_path / "said", [], ci_steps=[MIGRATE], stepped=[[row]]) == 2
    ran = {**row, "outcome": "exited", "exit_code": 0, "cause": None}
    assert runs_of_two_steps(tmp_path / "ran", [], ci_steps=[MIGRATE], stepped=[[ran]]) == 1


def test_a_step_of_the_ci_the_plan_does_not_run_does_not_stop_the_reuse(tmp_path):
    """A step Daodan does not run (an action) is a gap of the plan: the same plan says it again, so the run that
    finished is reused."""
    cache = {"declared_in": "ci.yml#jobs.test.steps.3", "tests": "pyproject.toml", "name": "Cache",
             "cause": "it uses actions/cache@v4: Daodan runs no action"}
    assert runs_of_two_steps(tmp_path, [], ci_steps=[cache]) == 1


REFUSED = {"kind": "services_unreachable", "path": ".",
           "addresses": {"127.0.0.1:80": 11, "api.example.com:443": 2, "localhost:5432": 1, "postgres:6379": 1},
           "detail": "npm run frontend:test in .: 15 lines of its log report a refused connection or an unreachable "
                     "host (127.0.0.1:80 ×11, api.example.com:443 ×2, localhost:5432 ×1): the tests run with no "
                     "network and with only the services the project's CI declares"}


def test_a_refused_local_address_no_declared_service_answers_at_is_said_with_the_ports_they_answer_on(tmp_path):
    """Of the addresses the tests could not reach (`addresses`), the step names the local ones no service the CI
    declares answers at, beside the tests on its container's port: tududi's frontend tests, which its CI does not
    run, reach jsdom's default `http://localhost/` beside postgres on 5432, and no network would change that."""
    run = [{"name": "postgres", "image": "postgres:16-alpine", "outcome": "ready"}]
    _seen, events = run_step(tmp_path, [TUDUDI], [run], found=[REFUSED])
    [said] = gaps(events, "services_unreachable")
    assert said["detail"] == REFUSED["detail"] + (
        "; no service the project's CI declares answers at 127.0.0.1:80, postgres:6379 (postgres on 5432)")
    _seen, events = run_step(tmp_path / "none", [], [], found=[REFUSED])
    [said] = gaps(events, "services_unreachable")
    assert said["detail"].endswith("; no service the project's CI declares answers at 127.0.0.1:80, localhost:5432 "
                                   "(it declares none)")
    unported = {**TUDUDI, "ports": []}  # a port it answers on that the CI does not declare: nothing is said
    _seen, events = run_step(tmp_path / "unported", [unported], [run], found=[REFUSED])
    [said] = gaps(events, "services_unreachable")
    assert said["detail"] == REFUSED["detail"]


# ------------------------------------------------------------------ the JavaScript observer

def test_the_javascript_observer_says_a_refused_connection_without_saying_no_service_starts(tmp_path):
    from test_codebase_map_dynamic_javascript import Played, observe
    played = Played({"tests-0.log": "Error: connect ECONNREFUSED 127.0.0.1:6379\nError: getaddrinfo ENOTFOUND redis\n"
                                    "Error: connect ECONNREFUSED 127.0.0.1:6379\n"},
                    {"execute.log": "DAODAN-DYNAMIC 0 exit 1 3\n"})
    result = observe(tmp_path, played)
    [gap] = [gap for gap in result["gaps"] if gap["kind"] == "services_unreachable"]
    assert "starts no service" not in gap["detail"] and "(127.0.0.1:6379 ×2, redis ×1)" in gap["detail"]
    assert "only the services the project's CI declares" in gap["detail"]
    assert gap["addresses"] == {"127.0.0.1:6379": 2, "redis": 1}


# ------------------------------------------------------------------ on Modal

PROBE = r'''import json, os, socket, struct, urllib.parse
url = urllib.parse.urlsplit(os.environ["DATABASE_URL"])
said = {"host": url.hostname, "port": url.port}
with socket.create_connection((url.hostname, url.port), timeout=10) as s:
    s.sendall(struct.pack("!ii", 8, 80877103))
    said["ssl"] = s.recv(1).decode()
    body = b"user\0" + url.username.encode() + b"\0database\0" + url.path[1:].encode() + b"\0\0"
    s.sendall(struct.pack("!ii", 8 + len(body), 196608) + body)
    kind, size, code = struct.unpack("!cii", s.recv(9))
    said["reply"], said["auth"] = kind.decode(), code
    while code == 0 and said.get("session") is None:  # trusted: the session opens on the job's database, or not
        kind, size = struct.unpack("!ci", s.recv(5))
        data = b""
        while len(data) < size - 4:
            data += s.recv(size - 4 - len(data))
        said["session"] = {b"Z": "ready", b"E": data.decode(errors="replace")}.get(kind)
try:
    socket.create_connection(("1.1.1.1", 443), timeout=5)
    said["outside"] = "reached"
except OSError as error:
    said["outside"] = type(error).__name__
os.makedirs("/daodan/out", exist_ok=True)
with open("/daodan/out/probe.json", "w") as f:
    json.dump(said, f)
'''


SQL = r'''import json, os, socket, struct, sys, urllib.parse
url = urllib.parse.urlsplit(os.environ["DATABASE_URL"])


def read(s):
    kind, size = struct.unpack("!ci", s.recv(5, socket.MSG_WAITALL))
    return kind, s.recv(size - 4, socket.MSG_WAITALL) if size > 4 else b""


rows = []
with socket.create_connection((url.hostname, url.port), timeout=10) as s:  # a trusted session, one simple query
    body = b"user\0" + url.username.encode() + b"\0database\0" + url.path[1:].encode() + b"\0\0"
    s.sendall(struct.pack("!ii", 8 + len(body), 196608) + body)
    for query in (None, sys.argv[1].encode() + b"\0"):
        if query:
            s.sendall(b"Q" + struct.pack("!i", 4 + len(query)) + query)
        kind, data = read(s)
        while kind != b"Z":
            assert kind != b"E", data
            if kind == b"D":
                at, row = 2, []
                for _ in range(struct.unpack("!h", data[:2])[0]):
                    size = struct.unpack("!i", data[at:at + 4])[0]
                    row.append(None if size < 0 else data[at + 4:at + 4 + size].decode())
                    at += 4 + max(size, 0)
                rows.append(row)
            kind, data = read(s)
said = {"rows": rows}
if len(sys.argv) > 2:
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=5)
        said["outside"] = "reached"
    except OSError as error:
        said["outside"] = type(error).__name__
    os.makedirs(os.path.dirname(sys.argv[2]), exist_ok=True)
    with open(sys.argv[2], "w") as f:
        json.dump(said, f)
print(json.dumps(said))
'''


@contextlib.contextmanager
def the_driver():
    """The benchmark driver with a scratch folder of this test's own (`SCRATCH`), so tests that run at once (`-n`)
    share none; its volume's `commit` sends what the test wrote there, and Docker's binaries (the driver's function
    holds the volume at /results, a test does not). The folder is removed afterwards; the binaries stay, as the
    driver keeps them."""
    sys.path.insert(0, str(HERE.parent / "tests/fixtures/benchmarks/project-model"))
    import modal_pipeline
    volume, sent = modal_pipeline.volume, set()
    own = f"{modal_pipeline.SCRATCH}/test-{uuid.uuid4().hex[:12]}"
    bundle = f"{modal_pipeline.BUNDLES.lstrip('/')}/{Path(modal_pipeline.DOCKER[0]).name}"

    def commit():
        root = Path("/results")
        new = [rel for rel in (path.relative_to(root).as_posix() for path in sorted(root.rglob("*")) if path.is_file())
               if rel not in sent and (rel.startswith(own + "/") or rel == bundle)]
        if new:
            with volume.batch_upload(force=True) as batch:
                for rel in new:
                    batch.put_file(str(root / rel), "/" + rel)
            sent.update(new)

    try:
        with mock.patch.object(volume, "commit", commit), mock.patch.object(modal_pipeline, "SCRATCH", own):
            yield modal_pipeline
    finally:
        if any(rel.startswith(own + "/") for rel in sent):
            volume.remove_file("/" + own, recursive=True)


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a real proof on Modal (tests/modal_pytest.py)")
def test_on_modal_the_postgres_tududi_s_ci_declares_answers_the_tests_at_localhost(tmp_path):
    """The driver's Sandboxes as the pipeline runs them: the preparation pulls and pins the image, the execution,
    network blocked, starts it in its own namespace and awaits its health check, then the tests (a probe that
    speaks PostgreSQL's protocol to DATABASE_URL, as the job gives it) reach it at localhost and nothing outside."""
    from daodan.core.indexers import typescript
    planned = dynamic.services({"services": [TUDUDI]})
    assert planned["gaps"] == []
    project = tmp_path / "proj"
    project.mkdir()
    (project / "probe.py").write_text(PROBE, encoding="utf-8")
    with the_driver() as modal_pipeline, container.beside(planned["services"], planned["env"]):
        result = modal_pipeline.sandbox_run(project, ["python3", "/work/probe.py"], image=typescript.IMAGE,
                                            out_dir=tmp_path / "out", prepare=["true"], outputs=["/daodan/out"],
                                            env={"PATH": "/usr/local/bin:/usr/bin:/bin"}, timeout=600,
                                            prepare_timeout=900)
    assert result["state"] != "failed", result.get("cause")  # before the record, which a run that failed early has not
    rows = [json.loads(line) for line in (tmp_path / "out" / container.RECORD_NAME).read_text().splitlines()]
    print(json.dumps(rows, indent=1), flush=True)
    assert result["state"] == "done" and result["exit_code"] == 0, result.get("cause") or result
    [service] = [row for row in rows if row["phase"] == "service"]
    assert service["outcome"] == "ready" and "postgres@sha256:" in service["pinned"], service
    said = json.loads((tmp_path / "out" / "out" / "probe.json").read_text())
    print(said, flush=True)
    assert (said["host"], said["port"], said["ssl"], said["reply"]) == ("localhost", 5432, "N", "R")
    assert said["auth"] in (0, 3, 5, 10) and said.get("session", "ready") == "ready"  # trusted, or a password asked
    assert said["outside"] != "reached"


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a real proof on Modal (tests/modal_pytest.py)")
def test_on_modal_the_ci_s_steps_run_beside_the_services_and_the_tests_find_what_they_wrote(tmp_path):
    """The driver's Sandboxes with a step before the tests, as tududi's CI migrates its database: the service
    starts in the preparation's sandbox, the step writes into it there, the service starts again from what it kept
    in the network-blocked execution, whose tests read what the step wrote, and nothing outside."""
    from daodan.core.indexers import typescript
    entry = {**TUDUDI, "env": {**TUDUDI["env"], "POSTGRES_HOST_AUTH_METHOD": "trust"}}  # SQL speaks no SCRAM
    planned = dynamic.services({"services": [entry]})
    project = tmp_path / "proj"
    project.mkdir()
    (project / "sql.py").write_text(SQL, encoding="utf-8")
    steps = [{"declared_in": "ci.yml#jobs.test.steps.4", "name": "Migrate", "cwd": ".",
              "run": 'python3 sql.py "CREATE TABLE made (id int); INSERT INTO made VALUES (7)"'}]
    with the_driver() as modal_pipeline, container.beside(planned["services"], planned["env"], steps) as said:
        result = modal_pipeline.sandbox_run(project, ["python3", "/work/sql.py", "SELECT id FROM made",
                                                      "/daodan/out/sql.json"], image=typescript.IMAGE,
                                            out_dir=tmp_path / "out", prepare=["true"], outputs=["/daodan/out"],
                                            env={"PATH": "/usr/local/bin:/usr/bin:/bin"}, timeout=600,
                                            prepare_timeout=900)
    assert result["state"] != "failed", result.get("cause")  # before the record, which a run that failed early has not
    rows = [json.loads(line) for line in (tmp_path / "out" / container.RECORD_NAME).read_text().splitlines()]
    print(json.dumps(rows, indent=1), flush=True)
    assert result["state"] == "done" and result["exit_code"] == 0, result.get("cause") or result
    [step] = result["ci_steps"]
    assert (step["outcome"], step["exit_code"]) == ("exited", 0) and said.ci_steps == result["ci_steps"]
    assert [row["outcome"] for row in rows if row["phase"] == "service"] == ["ready", "ready"]  # beside each phase
    found = json.loads((tmp_path / "out" / "out" / "sql.json").read_text())
    print(found, flush=True)
    assert found["rows"] == [["7"]] and found["outside"] != "reached"


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a real proof on Modal (tests/modal_pytest.py)")
def test_on_modal_a_tracked_env_file_s_value_reaches_the_service_and_nothing_the_run_keeps(tmp_path):
    """The driver's Sandboxes over a project whose `.env` Git tracks: the value is read in a Sandbox of the proxy's
    image, the service starts with it (PostgreSQL makes the database it names), the tests find that database, and
    the logs, the text outputs, the record and the result name the variable where the tests printed its value."""
    from daodan.core.indexers import typescript
    secret = "s3cr3t" + uuid.uuid4().hex[:8]
    # `-h localhost`: the image's first server, the one that makes the database, answers on its socket only
    fact = {"name": "db", "image": "postgres:16-alpine", "declared_in": "ci.yml#jobs.t.steps.1.services.db",
            "host": "localhost", "env": {"POSTGRES_DB": "${DB_NAME}", "POSTGRES_HOST_AUTH_METHOD": "trust"},
            "dotenv": {"DB_NAME": ".env"}, "job_env": {"DATABASE_URL": f"postgres://postgres@localhost:5432/{secret}"},
            "healthcheck": {"test": ["CMD-SHELL", "pg_isready -h localhost -U postgres -d ${DB_NAME}"], "interval": "1s",
                            "retries": 60}}
    planned = dynamic.services({"services": [fact]})
    project = git_project(tmp_path / "proj", {".env": f"DB_NAME={secret}\n", "sql.py": SQL}, [".env", "sql.py"])
    with the_driver() as modal_pipeline, container.beside(planned["services"], planned["env"]) as said:
        result = modal_pipeline.sandbox_run(project, ["python3", "/work/sql.py", "SELECT current_database()",
                                                      "/daodan/out/sql.txt"], image=typescript.IMAGE,
                                            out_dir=tmp_path / "out", outputs=["/daodan/out"],
                                            env={"PATH": "/usr/local/bin:/usr/bin:/bin"}, timeout=600)
    kept = {path.name: path.read_text(encoding="utf-8") for path in (tmp_path / "out").rglob("*") if path.is_file()}
    print(json.dumps(kept, indent=1), flush=True)
    assert result["state"] == "done" and result["exit_code"] == 0, result.get("cause") or result
    assert [item["outcome"] for item in said.services] == ["ready"]
    assert json.loads(kept["sql.txt"])["rows"] == [["[.env:DB_NAME]"]]  # the database the value names, masked
    assert secret not in json.dumps([kept, result, said])


BUILD = r'''g++ -DVERSION="\"$VERSION\"" -c main.cpp -o /daodan/out/main.o && echo "built $VERSION" && python3 -c '
import json, os
json.dump([{"directory": "/work", "file": "main.cpp", "output": "main.o",
            "command": "g++ -DVERSION=\"\\\"%s\\\"\" -c main.cpp" % os.environ["VERSION"]}],
          open("/daodan/out/compile_commands.json", "w"))'
'''


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="runs in the Modal test container")
def test_on_modal_a_minus_d_build_keeps_its_database_masked_and_withholds_the_object_that_holds_the_value(tmp_path):
    """A real g++ build with `-DVERSION="<value>"` from the tracked .env, in the driver's Sandboxes: its log and its
    compilation database (JSON, which escapes the value's `é`) keep the variable's name; the object file, which
    holds the value's bytes, is not kept: a gap names it and the variable."""
    from daodan.core.indexers import clang
    secret = "clé-" + uuid.uuid4().hex[:8]
    project = git_project(tmp_path / "proj", {".env": f"VERSION={secret}\n", "main.cpp": (
        "const char *version = VERSION;\nint main() { return version[0]; }\n")}, [".env", "main.cpp"])
    with the_driver() as modal_pipeline:
        result = modal_pipeline.sandbox_run(project, ["sh", "-c", f"mkdir -p /daodan/out && {BUILD}"],
                                            image=clang.IMAGE, out_dir=tmp_path / "out",
                                            outputs=["/daodan/out"], timeout=300, dotenv_env=[("VERSION", ".env")],
                                            env={"PATH": "/usr/local/bin:/usr/bin:/bin"})
    kept = {path.name: path.read_bytes() for path in (tmp_path / "out").rglob("*") if path.is_file()}
    print(json.dumps({"result": result, "kept": sorted(kept)}, indent=1, default=str), flush=True)
    assert result["state"] == "done" and result["exit_code"] == 0, result.get("cause") or result
    [database] = json.loads(kept["compile_commands.json"])
    assert database["command"] == 'g++ -DVERSION="\\"[.env:VERSION]\\"" -c main.cpp'
    assert "main.o" not in kept and [Path(path).name for path in result["outputs"]] == ["compile_commands.json"]
    [gap] = [gap for gap in result["gaps"] if gap["kind"] == "output_withheld"]
    assert gap["path"].endswith("main.o") and gap["variables"] == [".env:VERSION"]
    assert b"built [.env:VERSION]" in b"".join(kept.values())
    assert not any(secret.encode() in data for data in kept.values()) and secret not in json.dumps(result)


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="runs in the Modal test container")
def test_on_modal_a_stage_s_arg_from_the_tracked_env_reaches_both_sandboxes_and_nothing_the_run_keeps(tmp_path):
    """The driver's `dotenv_env`, as `docker_build.run` asks it: the ARG is in the preparation's environment and in
    the execution's, whose RUN writes both into a file the test reads back with the variable in place of its
    value."""
    from daodan.core.indexers import typescript
    secret = "s3cr3t" + uuid.uuid4().hex[:8]
    project = git_project(tmp_path / "proj", {".env": f"VERSION={secret}\n", "app.js": "\n"}, [".env", "app.js"])
    run = 'mkdir -p /daodan/out && echo "prep=$(cat /work/prep) arg=$VERSION" > /daodan/out/arg.txt'
    with the_driver() as modal_pipeline:
        result = modal_pipeline.sandbox_run(project, ["sh", "-c", run], image=typescript.IMAGE,
                                            prepare=["sh", "-c", 'echo "$VERSION" > /work/prep'],
                                            out_dir=tmp_path / "out", outputs=["/daodan/out"], timeout=300,
                                            env={"PATH": "/usr/local/bin:/usr/bin:/bin"},
                                            dotenv_env=[("VERSION", ".env")])
    kept = {path.name: path.read_text(encoding="utf-8") for path in (tmp_path / "out").rglob("*") if path.is_file()}
    assert result["state"] == "done" and result["exit_code"] == 0, result.get("cause") or result
    assert kept["arg.txt"] == "prep=[.env:VERSION] arg=[.env:VERSION]\n"
    assert secret not in json.dumps([kept, result])


POD = r'''import json, sys
from pathlib import Path
sys.path.insert(0, "/repo")
from daodan.core import container
cases, engine = json.loads(sys.argv[1]), container.Engine("docker", (sys.argv[2] + "/docker",))
said = {}
for label, (specs, url) in cases.items():
    out = Path(f"/tmp/out-{label}")
    with container.beside(specs, {"DATABASE_URL": url}):
        result = container.run_in_container(Path("/tmp/project"), ["python3", "/work/probe.py"], engine=engine,
                                            image=container.PROXY_IMAGE, out_dir=out, outputs=["/daodan/out"],
                                            env={"PATH": "/usr/local/bin:/usr/bin:/bin"}, timeout=300)
    probe = out / "out" / "probe.json"
    said[label] = {"result": result, "probe": json.loads(probe.read_text()) if probe.is_file() else None,
                   "rows": [json.loads(line) for line in (out / container.RECORD_NAME).read_text().splitlines()]}
said["left"] = container.cli(engine, "ps", "-a", "--format", "{{.Names}}").stdout.decode().split()
print(json.dumps(said))
'''


@pytest.mark.skip(reason="`run_in_container` admits only Daodan's Kiri 0.3.0 or later (`internal_network`), and "
                         "Daodan's Kiri does not run on Modal yet: the proof moves to it with phase B1")
@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a real proof on Modal (tests/modal_pytest.py)")
def test_on_a_real_docker_the_pod_gives_the_tests_the_service_at_localhost_and_by_name_and_nothing_outside():
    """`container.run_in_container` itself on a real engine: Docker (`modal_pipeline.DOCKER`) in a Modal VM
    Sandbox as the driver starts it. The service of tududi's CI starts in the pod (`--network container:<pod>`) and
    is awaited; the tests, in the pod too, reach it at localhost and, as a job in a container does, by its name
    (the pod's hosts); the pod has no network; no container stays. The same service declared in a GitLab job,
    with no health check, is awaited as GitLab's runner awaits it, until the port its image exposes answers. Compose's
    start in the order `depends_on` gives, the project's files in a service as its bind mounts name them."""
    import base64

    import modal
    gitlab = {"name": "db", "image": "postgres:16-alpine", "declared_in": ".gitlab-ci.yml#test.services.0",
              "host": "db", "aliases": ["postgres"], "env": TUDUDI["env"], "wait": "ports"}
    [planned] = dynamic.services({"services": [gitlab]})["services"]
    # Compose's: the health check as it writes it, the project's init.sql in the service before it starts, a
    # one-shot service that reads what it made once the database is healthy, one that starts once that completes
    migrate = {"name": "migrate", "image": "postgres:18", "declared_in": STEP + ".services.migrate",
               "host": "localhost", "env": {"PGPASSWORD": "changethis"}, "after": {"db": "service_healthy"},
               "command": ["psql", "-h", "localhost", "-U", "postgres", "-d", "app", "-v", "ON_ERROR_STOP=1", "-c",
                           "SELECT count(*) FROM made_by_the_project"]}
    idle = {"name": "idle", "image": "postgres:18", "declared_in": STEP + ".services.idle", "host": "localhost",
            "command": ["sleep", "900"], "after": {"migrate": "service_completed_successfully"}}
    composed = dynamic.services({"services": [COMPOSE_DB, migrate, idle]})["services"]
    cases = {"localhost": ([SPEC], DATABASE_URL),  # on the runner, from a job's container, from a GitLab job
             "postgres": ([{**SPEC, "host": "postgres"}], DATABASE_URL.replace("@localhost:", "@postgres:")),
             "gitlab": ([planned], DATABASE_URL.replace("@localhost:", "@db:")),
             "compose": (composed, "postgres://postgres:changethis@localhost:5432/app")}
    image = (modal.Image.debian_slim(python_version="3.13").apt_install("git")
             .pip_install("jsonpointer==3.0.0")  # `project_file`, which `egress.load` reads the project's lists from
             .add_local_file(SCRIPTS.parent / "__init__.py", "/repo/daodan/__init__.py")
             .add_local_dir(SCRIPTS.parent / "secrets", "/repo/daodan/secrets", ignore=["**/__pycache__"])
             .add_local_dir(SCRIPTS, "/repo/daodan/core", ignore=["**/__pycache__"])
             .add_local_dir(SCRIPTS.parent / "formats", "/repo/daodan/formats", ignore=["**/__pycache__"])
             # `container` and its imports read data registers at import, from `data` beside its folder's parent
             .add_local_dir(SCRIPTS.parent / "data", "/repo/daodan/data", ignore=["marks/**"]))
    with the_driver() as modal_pipeline:
        bundle = modal_pipeline._bundle()
        box = modal.Sandbox.create(image=image, app=modal.App.lookup("daodan-pipeline-sandboxes",
                                                                       create_if_missing=True),
                                   volumes={"/results": modal_pipeline.volume},
                                   experimental_options=modal_pipeline.VM, timeout=1200, cpu=2, memory=6144)
        try:
            modal_pipeline._daemon(box, bundle)
            for path, text in (("/tmp/project/probe.py", PROBE), ("/tmp/pod.py", POD),
                               ("/tmp/project/init.sql", "CREATE TABLE made_by_the_project (id int);\n")):
                assert box.exec("sh", "-c", f"mkdir -p {Path(path).parent.as_posix()} && echo "
                                f"{base64.b64encode(text.encode()).decode()} | base64 -d > {path}").wait() == 0
            process = box.exec("python3", "/tmp/pod.py", json.dumps(cases), modal_pipeline.ENGINE, timeout=900)
            out, err = process.stdout.read(), process.stderr.read()
            assert process.wait() == 0, err[-3000:]
        finally:
            box.terminate()
    said = json.loads(out)
    print(json.dumps(said, indent=1), flush=True)
    for label, (specs, url) in cases.items():
        result, probe, rows = said[label]["result"], said[label]["probe"], said[label]["rows"]
        assert result["state"] == "done" and result["exit_code"] == 0, result.get("cause") or result
        assert [s["outcome"] for s in result["services"]] == ["ready"] * len(specs), result
        *services, execute = rows
        for service in services:
            assert service["pinned"].startswith("postgres@sha256:"), service
            assert service["network"].startswith("container:daodan-pod-"), service
        assert execute["phase"] == "execute" and execute["network"] == services[0]["network"]
        assert (probe["host"], probe["port"], probe["session"]) == (specs[0]["host"], 5432, "ready")
        assert probe["outside"] != "reached"
    assert said["left"] == []


def test_env_wins_over_wildcard_example_dotenv_and_user_secret_env_is_masked_never_in_daodan(tmp_path, monkeypatch):
    """`T3.B.35`: `container.run_in_container` never lets a wildcard `.env.example` clobber `env`, masks `secret_env`
    under `[user:<VAR>]` in logs/outputs, and `commands` keeps user-written values strictly in `shared_cache_dir`,
    never inside the project's `.daodan` SQLite file."""
    from daodan.core import commands, egress, project_file
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / ".env.example").write_text("DATABASE_URL=postgres://placeholder.invalid/wrong\nEXTRA=from-ex\n", encoding="utf-8")
    for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"]):
        subprocess.run(["git", *cmd], cwd=proj, check=True)
    state = tmp_path / "state"
    (state / "containers").mkdir(parents=True)
    (state / "images").mkdir()
    fake = tmp_path / "fake_docker.py"
    fake.write_text(SERVICES + FAKE_CLI, encoding="utf-8")
    engine = container.Engine("fake-docker", (sys.executable, str(fake), str(state)))
    out = tmp_path / "out"
    script = 'echo "db=$DATABASE_URL extra=$EXTRA tok=$USER_TOK"'
    with mock.patch.object(container, "volume_registry", return_value=tmp_path / "volumes"), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30):
        res = container.run_in_container(
            proj, ["sh", "-c", script], image="fake/runtime:1", out_dir=out, engine=engine,
            env={"DATABASE_URL": "postgres://localhost:5432/ci"},
            dotenv_env=[("*", ".env.example")],
            secret_env={"USER_TOK": "my-private-token-77"},
        )
    assert res["state"] == "done", res
    log_text = (out / "execute.log").read_text(encoding="utf-8")
    assert "db=postgres://localhost:5432/ci" in log_text
    assert "extra=from-ex" in log_text
    assert "tok=[user:USER_TOK]" in log_text
    assert "my-private-token-77" not in log_text

    # Verify `.daodan` holds only the source id ("user") while the secret stays in the vault.
    daodan_path = tmp_path / "proj.daodan"
    project_file.ensure(daodan_path)
    proj_key = str(proj.resolve())
    with mock.patch.object(egress, "project_file_of", return_value=daodan_path):
        commands.set_env_values(proj_key, [{"kind": "starts", "root": ".", "runner": None,
                                            "values": {"USER_TOK": "my-private-token-77"}}])
        commands.choose(proj_key, [{"kind": "starts", "root": ".", "runner": None, "source": "project",
                                    "declared_in": "package.json#scripts.dev", "argv": None,
                                    "env_profile": "ci", "env": {"USER_TOK": "user"}}])
        kept_choice = commands.chosen(proj_key)
        kept_values = commands.env_values(proj_key)
    assert kept_choice and kept_choice[0]["env"] == {"USER_TOK": "user"}
    assert b"my-private-token-77" not in daodan_path.read_bytes()
    assert kept_values[commands.env_slot_key("starts", ".")] == {"USER_TOK": "my-private-token-77"}
