"""Unit tests for Lotto 3 Node script wrappers: Wireit, npm-run-all / npm-run-all2, and Concurrently."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from daodan.core import premap, snapshot
from daodan.core.delegated_tasks import module_graph
from daodan.core.premap import command_nodes, compose, npm_lock, npm_start, npm_tests, npm_wrappers, mercury_ci


def _premapped(tmp_path: Path, files: dict[str, str], sources=(npm_lock, npm_tests, npm_start)) -> dict:
    project = tmp_path / "project"
    for rel, text in files.items():
        target = project / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=sources)
    assert not [gap for gap in record["gaps"] if gap["kind"] == "source_failed"]
    return record


def _plain(entries: list[dict]) -> list[dict]:
    return [{k: v for k, v in entry.items() if k != "sources"} for entry in entries]


def _make_reader(files: dict[str, str]):
    def read(rel: str) -> str | None:
        return files.get(rel)

    read.scripts = lambda rel: (json.loads(files[rel]).get("scripts") or {}) if rel in files else {}
    return read


def test_versions_and_host_confinement_never_execute_project_scripts(tmp_path: Path) -> None:
    assert npm_tests.VERSION == "daodan/premap/v10"
    assert npm_start.VERSION == "daodan/premap/v9"

    import shlex

    marker = tmp_path / "host-executed"
    trap = f"python -c \"open({str(marker)!r}, 'w').write('ran')\""
    pkg = json.dumps(
        {
            "name": "trap-pkg",
            "scripts": {
                "build": "wireit",
                "test": "run-s test:trap",
                "test:trap": f"{trap} && vitest run",
                "start": f"concurrently {shlex.quote(trap)} \"vite --port 3000\"",
            },
            "wireit": {
                "build": {"command": f"{trap} && tsc -b"},
            },
        },
        indent=2,
    )
    nodes, _, gaps = command_nodes.read("package.json", pkg)
    assert gaps == [] and len(nodes) == 4
    record = _premapped(tmp_path, {"package.json": pkg})
    assert _plain(record["tests"]) == [
        {"root": ".", "runner": "vitest", "declared_in": "package.json#scripts.test", "args": []}
    ]
    assert _plain(record["starts"])[0]["port"] == 3000
    assert not marker.exists()


def test_wireit_resolves_commands_dependencies_lines_starts_tests_and_cycles(tmp_path: Path) -> None:
    pkg_text = """\
{
  "name": "shop-web",
  "scripts": {
    "codegen": "wireit",
    "build": "wireit",
    "test": "wireit",
    "start": "wireit"
  },
  "wireit": {
    "codegen": {
      "command": "openapi-typescript schema.yaml -o src/schema.d.ts"
    },
    "build": {
      "command": "next build",
      "dependencies": [
        "codegen",
        ":lint:types",
        "../shared:build",
        { "script": "./sub:compile:esm", "cascade": false }
      ]
    },
    "test": {
      "command": "vitest run",
      "dependencies": ["codegen", "../shared:test"]
    },
    "start": {
      "command": "next start -p 4020",
      "dependencies": ["build"]
    }
  }
}
"""
    raw_nodes, _, node_gaps = command_nodes.read("package.json", pkg_text, npm="pnpm")
    assert node_gaps == []
    by_name = {node["name"]: node for node in raw_nodes}

    assert by_name["build"]["line"] == 5
    assert by_name["build"]["runs"] == [[5, "wireit"], [14, "next build"]]
    assert by_name["build"]["needs"] == ["codegen", "lint:types", "../shared:build", "./sub:compile:esm"]

    assert by_name["test"]["line"] == 6
    assert by_name["test"]["runs"] == [[6, "wireit"], [23, "vitest run"]]
    assert by_name["test"]["needs"] == ["codegen", "../shared:test"]

    record = _premapped(tmp_path / "full", {"package.json": pkg_text, "pnpm-lock.yaml": ""})
    assert _plain(record["tests"]) == [
        {"root": ".", "runner": "vitest", "declared_in": "package.json#scripts.test", "args": []}
    ]
    assert _plain(record["starts"]) == [
        {
            "root": ".",
            "mode": "start",
            "runner": "pnpm",
            "argv": ["pnpm", "run", "start"],
            "declared_in": "package.json#scripts.start",
            "port": 4020,
            "needs_build": True,
        }
    ]
    assert not [g for g in record["gaps"] if g["kind"] in ("build_command_missing", "no_start_command")]

    # Without a `build` script, `next start` inside `wireit.start.command` still triggers `build_command_missing`.
    no_build_pkg = json.dumps(
        {
            "name": "no-build",
            "scripts": {"start": "wireit"},
            "wireit": {"start": {"command": "next start"}},
        }
    )
    no_build_rec = _premapped(tmp_path / "nobuild", {"package.json": no_build_pkg})
    assert _plain(no_build_rec["starts"])[0]["needs_build"] is True
    assert [g["kind"] for g in no_build_rec["gaps"] if g["kind"] == "build_command_missing"] == [
        "build_command_missing"
    ]

    # Service dependency in Wireit counts as a live started service; non-service prerequisite build does not mask a
    # pure test runner in `dev`.
    service_pkg = json.dumps(
        {
            "name": "wireit-services",
            "scripts": {"server": "wireit", "dev": "wireit", "start": "wireit", "build": "wireit"},
            "wireit": {
                "build": {"command": "vite build"},
                "server": {"command": "vite --port 5179", "service": {"readyWhen": {"lineMatches": "ready"}}},
                "dev": {"command": "tsc --watch", "dependencies": ["server"]},
                "start": {"command": "vitest", "dependencies": ["build"]},
            },
        }
    )
    service_rec = _premapped(tmp_path / "services", {"package.json": service_pkg})
    assert _plain(service_rec["starts"]) == [
        {
            "root": ".",
            "mode": "dev",
            "runner": "npm",
            "argv": ["npm", "run", "dev"],
            "declared_in": "package.json#scripts.dev",
            "port": 5179,
            "needs_build": False,
        }
    ]
    assert [(g["path"], g["script"]) for g in service_rec["gaps"] if g["kind"] == "no_start_command"] == [
        ("package.json", "start")
    ]

    # Cycle guard across mutual Wireit & run-s dependencies terminates cleanly.
    cyclic_pkg = json.dumps(
        {
            "name": "cyclic",
            "scripts": {"a": "wireit", "b": "run-s a", "test": "wireit", "dev": "wireit"},
            "wireit": {
                "a": {"dependencies": ["b"]},
                "test": {"dependencies": ["a", "test"]},
                "dev": {"dependencies": ["a", "dev"]},
            },
        }
    )
    cyc_nodes, _, cyc_gaps = command_nodes.read("package.json", cyclic_pkg)
    assert cyc_gaps == []
    assert {n["name"]: n["needs"] for n in cyc_nodes}["test"] == ["a"]
    cyc_rec = _premapped(tmp_path / "cyclic", {"package.json": cyclic_pkg})
    assert _plain(cyc_rec["tests"]) == [
        {"root": ".", "runner": "npm", "declared_in": "package.json#scripts.test", "args": []}
    ]
    assert [g["script"] for g in cyc_rec["gaps"] if g["kind"] == "no_start_command"] == ["dev"]


def test_npm_run_all_blueprint_patterns_segment_globs_order_and_watch_forwarding(tmp_path: Path) -> None:
    # Blueprint `packages/core` + `packages/colors` + `packages/icons` patterns:
    # note `test:iso` is intentionally declared BEFORE `test:typeCheck` in `scripts` to verify `run-s` order wins.
    blueprint_pkg = json.dumps(
        {
            "name": "@blueprintjs/sample",
            "packageManager": "pnpm@10.0.0",
            "scripts": {
                "compile": "run-p compile:*",
                "compile:esm": "tsc -p ./src",
                "compile:cjs": "tsc -p ./src/tsconfig.cjs.json",
                "compile:esnext": "tsc -p ./src/tsconfig.esnext.json",
                "compile:css-colors": "generate-css-variables",
                "compile:css": "sass-compile src/",
                "compile:css:min": "css-dist lib/css",
                "dev": 'run-p "compile:esm --watch" "compile:css --watch"',
                "test:iso": "vitest run --config vitest.config.isotest.mts",
                "test:typeCheck": "tsc -p ./test",
                "test:vitest:run": "vitest run",
                "test": "run-s test:typeCheck test:iso test:vitest:run",
            },
        },
        indent=2,
    )
    raw_nodes, _, gaps = command_nodes.read("packages/core/package.json", blueprint_pkg, npm="pnpm")
    assert gaps == []
    by_name = {n["name"]: n for n in raw_nodes}

    # Segment-scoped `*` matches 1 segment after `compile:` in declaration order, omitting `compile:css:min`.
    assert by_name["compile"]["needs"] == [
        "compile:esm",
        "compile:cjs",
        "compile:esnext",
        "compile:css-colors",
        "compile:css",
    ]
    # Quoted arguments `"compile:esm --watch"` resolve the target script name cleanly.
    assert by_name["dev"]["needs"] == ["compile:esm", "compile:css"]
    # `run-s` preserves explicit sequential CLI argument order rather than `package.json` key order.
    assert by_name["test"]["needs"] == ["test:typeCheck", "test:iso", "test:vitest:run"]

    # `**` matches across `:` segments without matching `compile` itself.
    scripts = json.loads(blueprint_pkg)["scripts"]
    assert npm_wrappers.match_npm_run_all("compile:**", scripts) == [
        "compile:esm",
        "compile:cjs",
        "compile:esnext",
        "compile:css-colors",
        "compile:css",
        "compile:css:min",
    ]
    assert npm_wrappers.match_npm_run_all("**:run", scripts) == ["test:vitest:run"]
    assert npm_wrappers.match_npm_run_all("compile:{esm,cjs}", scripts) == ["compile:esm", "compile:cjs"]

    # Mixed serial/parallel groups and valued flags in `npm-run-all`.
    groups = npm_wrappers.parse_npm_run_all(
        [
            "npm-run-all",
            "--silent",
            "--max-parallel",
            "4",
            "test:typeCheck",
            "-p",
            "compile:esm",
            "compile:cjs",
            "-s",
            "test:vitest:run",
        ],
        scripts,
    )
    assert groups == [
        {"parallel": False, "tasks": [("test:typeCheck", [])]},
        {"parallel": True, "tasks": [("compile:esm", []), ("compile:cjs", [])]},
        {"parallel": False, "tasks": [("test:vitest:run", [])]},
    ]

    # Placeholder forwarding (`{1}`, `{@}`), quoted `--watch` forwarding, and Wireit `service: true` in `npm_tests`.
    assert [r[2] for r in npm_tests._starts('run-p "unit --watch"', {"unit": "vitest"})] == [["vitest", "--watch"]]
    assert [r[2] for r in npm_tests._starts('run-s "unit {@}" -- --watch --bail', {"unit": "vitest"})] == [
        ["vitest", "--watch", "--bail"]
    ]
    watch_only_pkg = json.dumps(
        {
            "name": "watch-forwarded",
            "scripts": {
                "inner": "wireit",
                "watch:quoted": 'run-p "inner --watch"',
                "watch:placeholder": 'run-s "inner -- {1}" -- -w',
            },
            "wireit": {
                "inner": {"command": "vitest", "service": True},
            },
        }
    )
    rec = _premapped(
        tmp_path,
        {
            "packages/core/package.json": blueprint_pkg,
            "packages/watch-only/package.json": watch_only_pkg,
        },
    )
    assert _plain(rec["tests"]) == [
        {
            "root": "packages/core",
            "runner": "vitest",
            "declared_in": "packages/core/package.json#scripts.test",
            "args": [],
        }
    ]
    assert [(g["path"], g["runner"], g["scripts"]) for g in rec["gaps"] if g["kind"] == "tests_not_declared"] == [
        ("packages/watch-only/package.json", "vitest", ["inner", "watch:placeholder", "watch:quoted"])
    ]


def test_concurrently_bootzooka_shorthands_wildcards_ports_and_negative_starts(tmp_path: Path) -> None:
    bootzooka_ui = json.dumps(
        {
            "name": "bootzooka-ui",
            "scripts": {
                "start": 'yarn generate:openapi-types && concurrently vite "yarn watch:openapi"',
                "build": "yarn generate:openapi-types && tsc -b && vite build",
                "preview": "vite preview",
                "generate:openapi-types": (
                    "npx openapi-codegen gen apiWeb --source file --relativePath ../backend/target/openapi.yaml"
                ),
                "watch:openapi": "chokidar '../backend/target/openapi.yaml' -c 'yarn generate:openapi-types'",
            },
        },
        indent=2,
    )
    nodes, _, node_gaps = command_nodes.read("ui/package.json", bootzooka_ui, npm="yarn")
    assert node_gaps == []
    by_name = {n["name"]: n for n in nodes}
    assert by_name["start"]["needs"] == ["watch:openapi"]
    linked = module_graph.links(nodes)
    assert linked["ui/package.json:start"][1] == {
        "ui/package.json:generate:openapi-types": "calls",
        "ui/package.json:watch:openapi": "needs",
    }

    # Wildcard shorthands (`npm:server`, `npm:watch:*`, `(!...)` exclusions), flags, port extraction (ignoring `tsc -p`),
    # `needs_build` propagation, and negative checker-only scripts.
    shorthand_pkg = json.dumps(
        {
            "name": "conc-shorthand",
            "scripts": {
                "build": "next build",
                "server": "next start",
                "watch:css": "postcss src/app.css -w",
                "watch:types": "tsc -p 9000 --watch",
                "watch:docs": "typedoc --watch",
                "dev": (
                    'concurrently -k -n "srv,w" -c "bgBlue.bold,green" --max-processes 3 '
                    '--prefix=name --success first --kill-signal SIGINT --handle-input '
                    '"tsc -p 9999 --watch" "vite --port 8081"'
                ),
                "start": 'conc --kill-others-on-fail --raw --timings "npm:server" "npm:watch:*(!watch:docs)"',
                "test:unit": "vitest run",
                "test:int": "jest --runInBand",
                "test": 'concurrently "npm:test:unit" "npm:test:int"',
                "e2e": "playwright test",
            },
        },
        indent=2,
    )
    sh_nodes, _, _ = command_nodes.read("web/package.json", shorthand_pkg)
    assert {n["name"]: n["needs"] for n in sh_nodes}["start"] == ["server", "watch:css", "watch:types"]

    # Also verify `watch-*(!node)` suffix exclusion per Concurrently's `expand-wildcard.ts`.
    assert npm_wrappers.match_concurrently_wildcard(
        "watch-*(!node)",
        ["watch-js", "watch-css", "watch-node", "watch-node-extra"],
    ) == ["watch-js", "watch-css"]

    only_checkers_conc = json.dumps(
        {
            "name": "only-checkers-conc",
            "scripts": {
                "dev": 'concurrently -k "tsc --watch" "eslint ."',
                "start": 'run-s lint typecheck',
                "lint": "eslint src",
                "typecheck": "tsc --noEmit",
            },
        }
    )

    record = _premapped(
        tmp_path,
        {
            "ui/package.json": bootzooka_ui,
            "ui/yarn.lock": "",
            "web/package.json": shorthand_pkg,
            "checkers/package.json": only_checkers_conc,
        },
    )
    starts_by_decl = {entry["declared_in"]: entry for entry in _plain(record["starts"])}
    assert starts_by_decl == {
        "ui/package.json#scripts.start": {
            "root": "ui",
            "mode": "start",
            "runner": "yarn",
            "argv": ["yarn", "run", "start"],
            "declared_in": "ui/package.json#scripts.start",
            "port": None,
            "needs_build": False,
        },
        "web/package.json#scripts.dev": {
            "root": "web",
            "mode": "dev",
            "runner": "npm",
            "argv": ["npm", "run", "dev"],
            "declared_in": "web/package.json#scripts.dev",
            "port": 8081,
            "needs_build": False,
        },
        "web/package.json#scripts.start": {
            "root": "web",
            "mode": "start",
            "runner": "npm",
            "argv": ["npm", "run", "start"],
            "declared_in": "web/package.json#scripts.start",
            "port": None,
            "needs_build": True,
        },
    }
    assert sorted(
        (g["path"], g["script"]) for g in record["gaps"] if g["kind"] == "no_start_command"
    ) == [
        ("checkers/package.json", "dev"),
        ("checkers/package.json", "start"),
    ]
    assert _plain(record["tests"]) == [
        {"root": "web", "runner": "vitest", "declared_in": "web/package.json#scripts.test", "args": []},
        {"root": "web", "runner": "playwright", "declared_in": "web/package.json#scripts.e2e", "args": []},
    ]


def test_ci_workflow_matches_wireit_and_npm_run_all_test_scripts(tmp_path: Path) -> None:
    pkg = json.dumps(
        {
            "name": "ci-wrapped",
            "scripts": {
                "lint": "eslint .",
                "test": "wireit",
                "ci": "run-s lint test",
            },
            "wireit": {
                "test": {"command": "vitest run"},
            },
        }
    )
    scripts = json.loads(pkg)["scripts"]
    wireit = json.loads(pkg)["wireit"]
    assert [r[1] for r in npm_tests._starts("run-s lint test", scripts, wireit=wireit, name="ci")] == ["vitest"]
    assert [r[1] for r in npm_tests._starts("wireit", scripts, wireit=wireit, name="test")] == ["vitest"]

    workflow = {
        "on": "push",
        "jobs": {
            "test": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "steps": [
                    {"name": "Deps", "daodanUbuntu": True, "run": "sudo apt-get install -y libnss3"},
                    {"name": "Checks", "daodanUbuntu": True, "run": "export TZ=UTC\nnpm run ci"},
                ],
            }
        },
    }
    suite = {"runner": "vitest", "root": ".", "declared_in": "package.json#scripts.test"}
    stdout = f".github/workflows/ci.yml\n{json.dumps(workflow)}\n"

    # Both lightweight test readers (`read(rel)` fallback) and `compose.Reader` (`read.wireit`) resolve Wireit in CI.
    facts_fallback, gaps_fallback = mercury_ci._workflows(
        {"returncode": 0, "stdout": stdout, "stderr": ""},
        _make_reader({"package.json": pkg}),
        [suite],
    )
    assert gaps_fallback == []
    assert [p["name"] for p in facts_fallback["packages"] if not p.get("optional")] == ["libnss3"]
    test_step = next(step for step in facts_fallback["ci_steps"] if step.get("test"))
    assert test_step["tests"] == "package.json#scripts.test"
    assert test_step["env"] == {"TZ": "UTC"}

    project = tmp_path / "repo"
    project.mkdir()
    (project / "package.json").write_text(pkg, encoding="utf-8")
    inv = SimpleNamespace(
        files=["package.json"],
        headers={"package.json": {"lines": 1}},
        text=lambda _rel: pkg,
    )
    reader = compose.Reader(SimpleNamespace(root=project, inventory=inv))
    assert reader.wireit("package.json") == wireit
    facts_reader, gaps_reader = mercury_ci._workflows(
        {"returncode": 0, "stdout": stdout, "stderr": ""},
        reader,
        [suite],
    )
    assert gaps_reader == []
    assert [p["name"] for p in facts_reader["packages"] if not p.get("optional")] == ["libnss3"]


@pytest.mark.parametrize(
    ("command", "expected_port", "expected_needs_build"),
    [
        ('PORT=8081 concurrently "tsc --watch" vite', 8081, False),
        ('conc -P "npm:serve -- {1}" -- --port=8082', 8082, False),
        ('npm-run-all2 -j 2 -p "typecheck --watch" "preview -- --port 8083"', 8083, True),
        ('concurrently "PORT=9999 tsc --watch" vite', None, False),
    ],
)
def test_forwarded_ports_and_needs_build_across_wrappers(
    tmp_path: Path,
    command: str,
    expected_port: int | None,
    expected_needs_build: bool,
) -> None:
    pkg = json.dumps(
        {
            "name": "port-forwarding",
            "scripts": {
                "build": "vite build",
                "typecheck": "tsc",
                "serve": "vite",
                "preview": "vite preview",
                "start": command,
            },
        }
    )
    record = _premapped(tmp_path, {"package.json": pkg})
    [entry] = _plain(record["starts"])
    assert entry["port"] == expected_port
    assert entry["needs_build"] is expected_needs_build


def test_workspace_recursive_dispatches_cross_package_wireit_and_default_passthrough_placeholders(
    tmp_path: Path,
) -> None:
    root_pnpm = json.dumps(
        {
            "name": "mono-pnpm",
            "scripts": {
                "dev": "pnpm -r run dev",
                "start": "npm --workspace=apps/web run start",
            },
        }
    )
    root_yarn = json.dumps(
        {
            "name": "mono-yarn",
            "scripts": {
                "dev": "yarn workspace web dev",
                "start": 'conc -P "npm:serve -- --port {1:-5173}"',
                "serve": "vite",
            },
        }
    )
    cross_wireit = json.dumps(
        {
            "name": "mono-wireit",
            "scripts": {"dev": "wireit"},
            "wireit": {"dev": {"dependencies": ["./packages/app:dev"]}},
        }
    )
    record = _premapped(
        tmp_path,
        {
            "pnpm-root/package.json": root_pnpm,
            "pnpm-root/pnpm-lock.yaml": "",
            "yarn-root/package.json": root_yarn,
            "yarn-root/yarn.lock": "",
            "wireit-root/package.json": cross_wireit,
        },
    )
    assert [g for g in record["gaps"] if g["kind"] == "no_start_command"] == []
    by_decl = {entry["declared_in"]: entry for entry in _plain(record["starts"])}
    assert set(by_decl) == {
        "pnpm-root/package.json#scripts.dev",
        "pnpm-root/package.json#scripts.start",
        "yarn-root/package.json#scripts.dev",
        "yarn-root/package.json#scripts.start",
        "wireit-root/package.json#scripts.dev",
    }
    assert by_decl["yarn-root/package.json#scripts.start"]["port"] == 5173

