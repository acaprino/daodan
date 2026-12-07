import json
import socket
import subprocess
from dataclasses import dataclass

import pytest

from discovery import discover
from model import Module


@dataclass
class Memory:
    content: dict[str, str]

    def files(self):
        return self.content

    def read_text(self, path):
        return self.content[path]


def inspect(content, modules=()):
    return json.loads(discover(Memory(content), modules))


def package(**data):
    return json.dumps(data, indent=2)


def command(data, *argv, cwd="."):
    return next(row for row in data["commands"] if row["argv"] == list(argv) and row["cwd"] == cwd)


def test_manifest_scripts_are_classified_by_content_and_cite_real_lines():
    data = inspect({
        "package.json": package(scripts={"start": "echo node server.js", "banana": "node server.js --port 3030",
                                         "quality": "node --test"}),
        "server.js": "console.log('program')",
    })
    candidate = command(data, "npm", "run", "banana")
    assert candidate["kind"] == "start"
    assert candidate["port"] == 3030
    assert candidate["provenance"][0] == {"file": "package.json", "line": 4, "source": "declared"}
    assert command(data, "npm", "run", "quality")["kind"] == "test"
    assert len(data["commands"]) == 2


def test_workspaces_and_globs_attribute_one_root_command_to_two_modules():
    content = {
        "package.json": package(packageManager="yarn@4.0", workspaces=["apps/*"], scripts={
            "everything": "yarn npm-run-all --parallel 'go:*'",
            "go:api": "yarn workspace @demo/api run serve",
            "go:ui": "yarn workspace @demo/ui serve",
            "go:sub:wrong": "node decoy.js",
        }),
        "apps/api/package.json": package(name="@demo/api", scripts={"serve": "node server.js"}),
        "apps/ui/package.json": package(name="@demo/ui", scripts={"serve": "./bin/run"}),
        "apps/ui/bin/run": "#!/bin/sh\nnode ui.js",
        "apps/api/server.js": "",
        "apps/ui/ui.js": "",
        "decoy.js": "",
    }
    modules = (Module("apps/api", runnable=True), Module("apps/ui", runnable=True))
    data = inspect(content, modules)
    root = command(data, "yarn", "everything")
    assert root["modules"] == ["apps/api", "apps/ui"]
    assert {p["file"] for p in root["provenance"]} >= {
        "package.json", "apps/api/package.json", "apps/ui/package.json", "apps/ui/bin/run",
    }
    assert not [gap for gap in data["gaps"] if gap["code"] == "no_start"]
    assert discover(Memory(content), modules) == discover(Memory(dict(reversed(content.items()))), reversed(modules))


def test_npm_workspace_option_after_script_selects_the_workspace():
    data = inspect({
        "package.json": package(workspaces=["apps/*"], scripts={
            "forward": "npm run dev --workspace ui", "dev": "node root.js",
        }),
        "root.js": "",
        "apps/ui/package.json": package(name="ui", scripts={"dev": "node main.js"}),
        "apps/ui/main.js": "",
    })
    assert command(data, "npm", "run", "forward")["modules"] == ["apps/ui"]


def test_shell_launcher_is_standalone_and_does_not_run_analyzed_code(tmp_path, monkeypatch):
    marker = tmp_path / "ran"
    source = f"open({str(marker)!r}, 'w').close()"
    view = {"app/go.sh": f"#!/bin/sh\nPORT=5454 python marker.py\n", "app/marker.py": source}

    def denied(*args, **kwargs):
        pytest.fail("Discovery attempted a process or network operation")

    monkeypatch.setattr(subprocess, "Popen", denied)
    monkeypatch.setattr(socket.socket, "connect", denied)
    data = inspect(view, (Module("app", runnable=True),))
    candidate = command(data, "/bin/sh", "go.sh", cwd="app")
    assert candidate["provenance"][0] == {"file": "app/go.sh", "line": 1, "source": "launcher"}
    assert candidate["modules"] == ["app"]
    assert candidate["port"] == 5454
    assert not marker.exists()


def test_cycles_and_opaque_currents_produce_a_gap():
    data = inspect({
        "app/package.json": package(scripts={"one": "npm run two", "two": "npm run one",
                                             "opaque": 'cd "$TARGET" && node entry.js'}),
        "app/entry.js": "",
        "platform/run.ps1": "Write-Host 1",
    }, (Module("app", runnable=True), Module("platform", runnable=True)))
    assert not data["commands"]
    assert {gap["code"] for gap in data["gaps"]} >= {"script_cycle", "shell_context_required", "platform_required"}
    assert {gap["module"] for gap in data["gaps"] if gap["code"] == "no_start"} == {"app", "platform"}


def test_python_manifest_uses_pep_621_entries_and_positions():
    data = inspect({"app/pyproject.toml": '[project]\nname = "app"\n[project.scripts]\n"say-hi" = "code:main"\n'
                                         '[project.gui-scripts]\nwindow = "window:main"\n'})
    console = command(data, "say-hi", cwd="app")
    assert console["surface"] == "cli"
    assert console["provenance"][0]["line"] == 4
    assert command(data, "window", cwd="app")["surface"] == "desktop"


def test_compose_explicit_and_implicit_service_selection_and_ports():
    data = inspect({
        "compose.yaml": """services:
  api:
    build: ./api
    depends_on: [worker]
    ports:
      - target: 9000
        published: 8084
  worker:
    build:
      context: ./worker
    ports: ["[::1]:9090:9000", "4444:44/udp"]
  tools:
    image: third-party:stable
    profiles: [extras]
""",
        "api/Dockerfile": "FROM scratch\nCMD [\"/api\"]\n",
        "worker/runner.py": "",
        "root.sh": "docker compose up -d",
    })
    service = command(data, "docker", "compose", "-f", "compose.yaml", "up", "api")
    assert service["modules"] == ["api", "worker"]
    assert "port" not in service  # the two started services publish different ports
    assert command(data, "docker", "compose", "-f", "compose.yaml", "up", "worker")["port"] == 9090
    assert service["provenance"][0]["line"] == 2
    assert command(data, "sh", "root.sh")["modules"] == ["api", "worker"]
    assert command(data, "docker", "compose", "-f", "compose.yaml", "up", "tools")["modules"] == []
    assert any(gap["code"] == "image_required" and gap["line"] == 2 for gap in data["gaps"])


def test_taskfile_procfile_and_make_keep_their_declaration_commands():
    data = inspect({
        "Taskfile.yml": "version: '3'\ntasks:\n  dance:\n    cmds:\n      - node app.js\n",
        "Procfile": "anything: node app.js\n",
        "Makefile": "deliver:\n\tnode app.js\n",
        "app.js": "",
    }, (Module(".", runnable=True),))
    assert command(data, "task", "--taskfile", "Taskfile.yml", "dance")["provenance"][0]["line"] == 5
    assert command(data, "sh", "-c", "node app.js")["provenance"][0]["file"] == "Procfile"
    assert command(data, "make", "-f", "Makefile", "deliver")["provenance"][0]["line"] == 2


def test_workflow_and_launch_keep_working_directory_and_declaration():
    data = inspect({
        ".github/workflows/check.yml": "jobs:\n  check:\n    runs-on: ubuntu-latest\n    defaults:\n      run:\n"
                                       "        working-directory: app\n    steps:\n      - run: node --test\n",
        "app/.vscode/launch.json": '{"configurations":[{"type":"node","request":"launch",'
                                  '"program":"${workspaceFolder}/index.js"},{"request":"attach"}]}',
        "app/index.js": "",
    }, (Module("app", runnable=True),))
    assert command(data, "bash", "-c", "node --test", cwd="app")["kind"] == "test"
    assert command(data, "node", "index.js", cwd="app")["modules"] == ["app"]
    assert len(data["commands"]) == 2


def test_framework_command_matches_tokens_and_ignores_builds_and_comments():
    data = inspect({"package.json": package(scripts={"cream": "cross-env PORT=4321 vite",
                                                   "start": "vite build",
                                                   "comment": "# vite\n echo vite"})})
    assert command(data, "npm", "run", "cream")["port"] == 4321
    assert len(data["commands"]) == 1
