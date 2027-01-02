"""Tests for `Procfile` and `Procfile.dev` inventory, pre-map starts, and command nodes (Lotto 5)."""
from __future__ import annotations

from pathlib import Path
import subprocess

import pytest

from daodan.core import dynamic, engine_pass, languages, modules, premap, snapshot
from daodan.core.delegated_tasks import commands as commands_task, module_commands
from daodan.core.dynamic import runner as dynamic_runner
from daodan.core.premap import command_nodes, procfile
from daodan.core.snapshot_store import open_snapshot
from daodan.formats import catalog as format_catalog, register as file_formats
from daodan.security.coverage import coverage_gaps


def _write_tree(root: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    return root


@pytest.mark.parametrize("with_git", [False, True], ids=["without-git", "with-git"])
def test_formats_catalog_inventories_procfiles_with_and_without_git_and_emits_zero_no_analyzer_gap(
    tmp_path: Path, with_git: bool
) -> None:
    assert format_catalog.check(supported=languages.SUPPORTED_LANGUAGES) == []
    assert all(Path(name) in file_formats.COLLECTED for name in ("Procfile", "Procfile.dev"))

    project = tmp_path / ("repo-git" if with_git else "repo-nogit")
    tracked = {
        "pyproject.toml": '[project]\nname = "shop"\nversion = "0.1.0"\n',
        "app.py": "def serve() -> int:\n    return 0\n",
        "Procfile": "web: gunicorn app:serve\n",
        "Procfile.dev": "web: python app.py\n",
        "services/api/Procfile": "web: uvicorn api:app --port 8001\n",
        "services/api/Procfile.dev": "web: uvicorn api:app --reload --port 8002\n",
        "node_modules/pkg/Procfile": "web: node index.js\n",
        "vendor/bundle/Procfile.dev": "web: bundle exec puma\n",
        **({".gitignore": "ignored/\n"} if with_git else {}),
    }
    _write_tree(project, tracked)
    if with_git:
        git = [
            "git", "-C", str(project),
            "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
        ]
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        subprocess.run([*git, "add", "."], check=True)
        subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)
        _write_tree(project, {"ignored/Procfile": "web: python ignored.py\n"})

    manifest = tmp_path / f"out-{with_git}" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)
    record = premap.write(manifest)

    with open_snapshot(manifest) as store:
        inventory = dict(store.iter_inventory())
        headers = dict(store.iter_file_headers_only())

    expected = {"Procfile", "Procfile.dev", "services/api/Procfile", "services/api/Procfile.dev"}
    assert expected <= set(inventory)
    assert expected <= set(headers)
    for rel in expected:
        assert headers[rel]["language"] is None
    assert not ({"node_modules/pkg/Procfile", "ignored/Procfile"} & set(inventory))
    procfile_starts = {
        entry["declared_in"].split(":")[0]
        for entry in record.get("starts", ())
        if any(src.startswith("procfile@") for src in entry["sources"])
    }
    assert procfile_starts == expected

    no_analyzer_langs = {
        gap.get("language") for gap in record.get("gaps", ()) if gap.get("kind") == "no_analyzer"
    }
    assert "Procfile" not in no_analyzer_langs
    import sqlite3
    with sqlite3.connect(manifest) as conn:
        assert "Procfile" not in engine_pass.no_analyzer(conn)

    given = commands_task.given(manifest)
    evidence_files = {rel for files in given["evidence"].values() for rel in files}
    assert expected <= evidence_files


def test_bakerydemo_procfile_keeps_release_out_of_starts_and_exposes_both_command_nodes(tmp_path: Path) -> None:
    bakery_procfile = (
        'release: yes "yes" | python manage.py migrate\n'
        "web: uwsgi ./etc/uwsgi.ini\n"
    )
    project = _write_tree(tmp_path / "bakerydemo", {
        "pyproject.toml": '[project]\nname = "bakerydemo"\nversion = "0.1.0"\n',
        "manage.py": "def main() -> None:\n    pass\n",
        "Procfile": bakery_procfile,
    })
    manifest = tmp_path / "out-bakery" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest)

    starts = [s for s in record.get("starts", ()) if any(src.startswith("procfile@") for src in s["sources"])]
    assert len(starts) == 1
    web = starts[0]
    assert (web["root"], web["mode"], web["runner"], web["declared_in"], web["port"], web["needs_build"]) == (
        ".", "start", "uwsgi", "Procfile:2", None, False,
    )
    assert web["argv"] == ["uwsgi", "./etc/uwsgi.ini"]
    assert dynamic_runner.family(web, record) == "python"

    raw_nodes, variables, gaps = command_nodes.read("Procfile", bakery_procfile)
    assert variables == {} and gaps == []
    nodes = {node["id"]: node for node in raw_nodes}
    assert list(nodes) == ["Procfile:release", "Procfile:web"]
    assert nodes["Procfile:release"]["line"] == 1
    assert nodes["Procfile:release"]["runs"] == [[1, 'yes "yes" | python manage.py migrate']]
    assert nodes["Procfile:release"]["call"] == ["sh", "-c", 'yes "yes" | python manage.py migrate']
    assert nodes["Procfile:web"]["line"] == 2
    assert nodes["Procfile:web"]["runs"] == [[2, "uwsgi ./etc/uwsgi.ini"]]
    assert nodes["Procfile:web"]["call"] == ["uwsgi", "./etc/uwsgi.ini"]


def test_docuseal_procfile_and_procfile_dev_coexist_and_keep_webpack_watcher_out_of_starts(tmp_path: Path) -> None:
    procfile_prod = "web: puma -p $PORT -C ./config/puma.rb\n"
    procfile_dev = (
        "web: bundle exec rails s -p 3000\n"
        "webpack: bundle exec ./bin/shakapacker-dev-server\n"
    )
    project = _write_tree(tmp_path / "docuseal", {
        "Gemfile": 'source "https://rubygems.org"\ngem "rails"\n',
        "package.json": '{"name": "docuseal-assets", "private": true}\n',
        "Procfile": procfile_prod,
        "Procfile.dev": procfile_dev,
    })
    manifest = tmp_path / "out-docuseal" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)
    graph = modules.load_graph(modules.graph_name(manifest))
    record = premap.write(manifest)

    starts = {s["declared_in"]: s for s in record.get("starts", ())}
    assert set(starts) == {"Procfile:1", "Procfile.dev:1"}

    prod = starts["Procfile:1"]
    assert (prod["root"], prod["mode"], prod["runner"], prod["port"], prod["needs_build"]) == (
        ".", "start", "puma", None, False,
    )
    assert prod["argv"] == ["sh", "-c", "puma -p $PORT -C ./config/puma.rb"]

    dev = starts["Procfile.dev:1"]
    assert (dev["root"], dev["mode"], dev["runner"], dev["port"], dev["needs_build"]) == (
        ".", "dev", "bundle", 3000, False,
    )
    assert dev["argv"] == ["bundle", "exec", "rails", "s", "-p", "3000"]

    dev_nodes, _, dev_gaps = command_nodes.read("Procfile.dev", procfile_dev)
    assert dev_gaps == []
    assert [(n["id"], n["line"], n["call"]) for n in dev_nodes] == [
        ("Procfile.dev:web", 1, ["bundle", "exec", "rails", "s", "-p", "3000"]),
        ("Procfile.dev:webpack", 2, ["bundle", "exec", "./bin/shakapacker-dev-server"]),
    ]

    prod_nodes, _, prod_gaps = command_nodes.read("Procfile", procfile_prod)
    assert prod_gaps == []
    assert [(n["id"], n["line"], n["open"]) for n in prod_nodes] == [
        ("Procfile:web", 1, ["PORT"]),
    ]

    with module_commands.prepared(manifest, graph=graph, premap_record=record, include_system=True) as (given, _proj):
        docuseal_unit = next(iter(given["modules"].values()))
        assert "Procfile:web" in docuseal_unit["nodes"]
        assert "Procfile.dev:web" in docuseal_unit["nodes"]
        assert "Procfile.dev:webpack" in docuseal_unit["nodes"]
        assert {fact["declared_in"] for fact in docuseal_unit["found"].values() if fact["kind"] == "starts"} == {
            "Procfile:1",
            "Procfile.dev:1",
        }


def test_linkding_python_and_js_watcher_procfile_dev_routes_web_to_python_and_isolates_watchers(
    tmp_path: Path,
) -> None:
    procfile_dev = (
        "web: python manage.py runserver 0.0.0.0:8000\n"
        "js: npm run watch\n"
        "tasks: python manage.py run_huey\n"
    )
    project = _write_tree(tmp_path / "linkding", {
        "pyproject.toml": '[project]\nname = "linkding"\nversion = "1.0.0"\n',
        "manage.py": "def main() -> None:\n    pass\n",
        "package.json": '{"name": "linkding-ui", "scripts": {"watch": "esbuild app.js --watch"}}\n',
        "Procfile.dev": procfile_dev,
    })
    manifest = tmp_path / "out-linkding" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)
    graph = modules.load_graph(modules.graph_name(manifest))
    record = premap.write(manifest)

    procfile_starts = [s for s in record.get("starts", ()) if any(src.startswith("procfile@") for src in s["sources"])]
    assert len(procfile_starts) == 1
    web = procfile_starts[0]
    assert (web["root"], web["mode"], web["runner"], web["declared_in"], web["port"], web["needs_build"]) == (
        ".", "dev", "python", "Procfile.dev:1", 8000, False,
    )
    assert web["argv"] == ["python", "manage.py", "runserver", "0.0.0.0:8000"]
    assert dynamic_runner.family(web, {}) == "python"
    assert dynamic_runner.family(web, record) == "python"
    planned_app = dynamic.app.plan(record)["apps"][0]
    assert (planned_app["family"], planned_app["port"], planned_app["declared_in"]) == ("python", 8000, "Procfile.dev:1")

    # Verify colocated multi-ecosystem root ownership (Python + Node at `.`) attaches Procfile.dev nodes and starts.
    colocated_graph = {
        "modules": [
            *graph["modules"],
            {
                **graph["modules"][0],
                "id": "npm:.",
                "name": "linkding-ui",
                "kind": "npm-package",
                "manifests": ["package.json"],
                "ecosystems": ["npm"],
            },
        ],
        "edges": [],
    }
    with module_commands.prepared(manifest, graph=colocated_graph, premap_record=record) as (given, _proj):
        assert len(given["modules"]) == 2
        for unit_data in given["modules"].values():
            assert {"Procfile.dev:web", "Procfile.dev:js", "Procfile.dev:tasks"} <= set(unit_data["nodes"])
            assert any(
                fact["kind"] == "starts" and fact["declared_in"] == "Procfile.dev:1" and fact["port"] == 8000
                for fact in unit_data["found"].values()
            )


@pytest.mark.parametrize(
    ("line", "expected_runner", "expected_argv", "expected_port", "expected_opens"),
    [
        (
            "web: exec gunicorn app:app --bind 0.0.0.0:8000",
            "gunicorn",
            ["gunicorn", "app:app", "--bind", "0.0.0.0:8000"],
            8000,
            (),
        ),
        (
            "web: uvicorn app:app --host 0.0.0.0 --port 8080",
            "uvicorn",
            ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"],
            8080,
            (),
        ),
        (
            "web: hypercorn app:app --bind=127.0.0.1:9000",
            "hypercorn",
            ["hypercorn", "app:app", "--bind=127.0.0.1:9000"],
            9000,
            (),
        ),
        (
            "web: uwsgi --http :5000 --wsgi-file app.py",
            "uwsgi",
            ["uwsgi", "--http", ":5000", "--wsgi-file", "app.py"],
            5000,
            (),
        ),
        (
            "web: PORT=4000 node server.js",
            "node",
            ["env", "PORT=4000", "node", "server.js"],
            4000,
            (),
        ),
        (
            "web: flask db upgrade; flask translate compile; gunicorn microblog:app",
            "gunicorn",
            ["sh", "-c", "flask db upgrade; flask translate compile; gunicorn microblog:app"],
            None,
            (),
        ),
        (
            "web: export PORT=4100; unset PORT; bundle exec puma -C config/puma.rb",
            "bundle",
            ["sh", "-c", "export PORT=4100; unset PORT; bundle exec puma -C config/puma.rb"],
            None,
            (),
        ),
        (
            "web: bundle exec rails server -b 0.0.0.0",
            "bundle",
            ["bundle", "exec", "rails", "server", "-b", "0.0.0.0"],
            None,
            (),
        ),
        (
            "web: bundle exec rails server -b ::1",
            "bundle",
            ["bundle", "exec", "rails", "server", "-b", "::1"],
            None,
            (),
        ),
        (
            "web: bundle exec rails server -b [::]:3001",
            "bundle",
            ["bundle", "exec", "rails", "server", "-b", "[::]:3001"],
            3001,
            (),
        ),
        (
            "web: gunicorn app:app --bind 0.0.0.0:$PORT",
            "gunicorn",
            ["sh", "-c", "gunicorn app:app --bind 0.0.0.0:$PORT"],
            None,
            ("PORT",),
        ),
        (
            "web: uvicorn app:app --port ${PORT:-8000}",
            "uvicorn",
            ["sh", "-c", "uvicorn app:app --port ${PORT:-8000}"],
            None,
            ("PORT",),
        ),
        (
            "web: java -jar backend/build/libs/backend.jar -port=$PORT",
            "java",
            ["sh", "-c", "java -jar backend/build/libs/backend.jar -port=$PORT"],
            None,
            ("PORT",),
        ),
        (
            "web: java -jar backend/build/libs/backend.jar -port=8081",
            "java",
            ["java", "-jar", "backend/build/libs/backend.jar", "-port=8081"],
            8081,
            (),
        ),
        (
            "web: gunicorn --workers $(nproc) app:app -b 0.0.0.0:8000",
            "gunicorn",
            ["sh", "-c", "gunicorn --workers $(nproc) app:app -b 0.0.0.0:8000"],
            8000,
            ("$(…)",),
        ),
        (
            'web: sh -c "cd ./ui && npm start -- --port 5173"',
            "npm",
            ["sh", "-c", 'sh -c "cd ./ui && npm start -- --port 5173"'],
            5173,
            (),
        ),
    ],
)
def test_procfile_bash_ast_analyzes_ports_wrappers_substitutions_and_dynamic_port_variables(
    line: str,
    expected_runner: str,
    expected_argv: list[str],
    expected_port: int | None,
    expected_opens: tuple[str, ...],
) -> None:
    entries, errors, unavailable = procfile.parse(line)
    assert not unavailable and errors == []
    assert len(entries) == 1
    entry = entries[0]
    assert entry.runner == expected_runner
    assert entry.argv == expected_argv
    assert entry.port == expected_port
    assert entry.opens == expected_opens


@pytest.mark.parametrize("name,command,kept", [
    ("API_KEY", "API_KEY=b4k3ry gunicorn shop:app", 'API_KEY="$API_KEY" gunicorn shop:app'),
    ("PW", "env PORT=5000 PW='b4k3ry two' node shop.js", 'env PORT=5000 PW="$PW" node shop.js'),
    ("API_KEY", "export API_KEY=b4k3ry && gunicorn shop:app | tee log", 'export API_KEY="$API_KEY" && gunicorn shop:app | tee log'),
    ("DB_URL", 'DB_URL="postgres://shop:b4k3ry@$HOST/shop" gunicorn shop:app', 'DB_URL="$DB_URL" gunicorn shop:app'),
    ("API_KEY", "bash -c 'API_KEY=${API_KEY:-b4k3ry} gunicorn shop:app'", "bash -c 'API_KEY=\"$API_KEY\" gunicorn shop:app'"),
], ids=["before the program", "env", "export", "address", "nested shell"])
def test_a_credential_a_procfile_writes_is_left_to_the_person(tmp_path: Path, name: str, command: str, kept: str) -> None:
    """The command takes the variable the person gives, and neither the map nor the nodes hold the value."""
    project = _write_tree(tmp_path / "project", {
        "Procfile": f"web: {command}\nworker: {command}\n", "requirements.txt": "gunicorn==23.0.0\n"})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)
    record = premap.write(manifest)
    nodes, gaps = procfile.nodes_of("Procfile", (project / "Procfile").read_text(encoding="utf-8"))

    [start] = record["starts"]
    assert start["argv"] == ["sh", "-c", kept]
    assert [(node["call"], node["open"]) for node in nodes] == [(start["argv"], [name])] * 2 and not gaps
    assert "b4k3ry" not in str(record) + str(nodes)


@pytest.mark.parametrize("command,argv", [
    ("bash -lc 'API_KEY=b4k3ry gunicorn shop:app'", ["bash", "-lc", 'API_KEY="$API_KEY" gunicorn shop:app']),
    ('sh -ec "API_KEY=\'b4k3ry two\' gunicorn shop:app"', ["sh", "-ec", 'API_KEY="$API_KEY" gunicorn shop:app']),
    ('env "API_KEY=b4k3ry two" gunicorn shop:app', ["sh", "-c", 'env API_KEY="$API_KEY" gunicorn shop:app']),
    ("bash -c 'API_KEY=b4k3ry gunicorn \"shop:app'",
     ["bash", "-c", 'API_KEY="$API_KEY" gunicorn "shop:app']),
], ids=["login shell", "shell with its options", "quoted assignment", "nested script with an error"])
def test_a_script_in_one_word_keeps_its_command_and_a_value_goes_whole(command: str, argv: list[str]) -> None:
    [entry], errors, _ = procfile.parse(f"web: {command}\n")
    assert entry.argv == argv and not errors


@pytest.mark.parametrize("command", [
    "SECRET_KEY=$(cat key.txt) gunicorn shop:app", "API_TOKEN=$SHOP_TOKEN gunicorn shop:app", "TOKEN_TTL=3600 node shop.js",
    "DATABASE_URL=postgres://$DB_USER:$DB_PASSWORD@db/shop gunicorn shop:app", "API_KEY= gunicorn shop:app"])
def test_a_value_that_only_the_shell_knows_or_that_is_no_credential_stays(command: str) -> None:
    [entry], errors, _ = procfile.parse(f"web: {command}\n")
    assert entry.command_text == command and not errors


def test_a_header_that_names_no_process_type_is_a_gap_without_its_words() -> None:
    assert procfile.parse("API_KEY=b4k3ry: gunicorn\n") == ([], [(1, "invalid process type (expected [A-Za-z0-9_]+)")], False)


def test_procfile_comments_malformed_lines_and_duplicates_report_manifest_partial_without_crashing(
    tmp_path: Path,
) -> None:
    mixed_procfile = (
        "# Foreman / Honcho / Overmind process list\r\n"
        "\r\n"
        "  # Indented comment\n"
        "no_colon_here\n"
        "web-1: npm start\n"
        "empty_cmd:   \n"
        'unclosed: python -c "missing quote\n'
        "worker: celery -A proj worker -l info\n"
        "worker: celery -A proj worker -l warning\n"
        "web: python -m uvicorn app:app --port 8090\n"
    )
    project = _write_tree(tmp_path / "malformed", {
        "pyproject.toml": '[project]\nname = "malformed-demo"\nversion = "0.1.0"\n',
        "Procfile": mixed_procfile,
    })
    manifest = tmp_path / "out-malformed" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest)

    # Valid sibling `web` entry is preserved alongside structured `manifest_partial` gaps.
    starts = [s for s in record.get("starts", ()) if any(src.startswith("procfile@") for src in s["sources"])]
    assert len(starts) == 1
    assert starts[0]["declared_in"] == "Procfile:10"
    assert starts[0]["runner"] == "python"
    assert starts[0]["port"] == 8090
    assert starts[0]["argv"] == ["python", "-m", "uvicorn", "app:app", "--port", "8090"]

    partial = [g for g in record.get("gaps", ()) if g.get("kind") == "manifest_partial" and g.get("path") == "Procfile"]
    assert len(partial) == 5
    details = "\n".join(g["detail"] for g in partial)
    assert "Procfile:4:" in details
    assert "Procfile:5:" in details
    assert "Procfile:6:" in details
    assert "Procfile:7:" in details
    assert "Procfile:9:" in details

    # Malformed Procfile lines never degrade Step 9 dependency security coverage.
    assert [g for g in coverage_gaps({}, record) if (g.get("source") or "").startswith("procfile@")] == []

    nodes, _, node_gaps = command_nodes.read("Procfile", mixed_procfile)
    assert [(n["id"], n["line"]) for n in nodes] == [
        ("Procfile:worker", 9),
        ("Procfile:web", 10),
    ]
    assert len(node_gaps) == 5


def test_procfile_utf8_bom_template_exclusion_and_polyglot_python_ruby_runner_guard(tmp_path: Path) -> None:
    project = _write_tree(tmp_path / "bom-and-template", {
        "pyproject.toml": '[project]\nname = "poly-ruby-py"\nversion = "0.1.0"\n',
        "Gemfile": 'source "https://rubygems.org"\ngem "puma"\n',
        "Procfile": "\ufeffweb: bundle exec puma -p 3000 -C config/puma.rb\n",
        "{{cookiecutter.slug}}/Procfile": "web: gunicorn demo:app --bind 0.0.0.0:9999\n",
    })
    manifest = tmp_path / "out-bom" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest)

    assert [g for g in record.get("gaps", ()) if g.get("kind") == "manifest_partial"] == []
    starts = [s for s in record.get("starts", ()) if any(src.startswith("procfile@") for src in s["sources"])]
    assert len(starts) == 1
    assert (starts[0]["declared_in"], starts[0]["runner"], starts[0]["port"]) == ("Procfile:1", "bundle", 3000)

    # A Ruby `bundle` start inside a folder that also declares `pyproject.toml` must NOT be hijacked into `family="python"`.
    assert dynamic_runner.family(starts[0], record) is None
    planned = dynamic.app.plan(record)
    assert planned["apps"] == []
    assert [(g["kind"], g["runner"]) for g in planned["gaps"]] == [("start_runner_not_supported", "bundle")]
