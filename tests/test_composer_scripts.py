"""Tests for Composer (`composer.json`) static scripts reading, lifecycle hook separation, CI binding, and Step 7."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

from daodan.core import container, dynamic, pipeline, premap, snapshot, test_runners
from daodan.core.analysis_services import NativeSource, StaticSource
from daodan.core.dynamic import app as dynamic_app
from daodan.core.dynamic import javascript as js_observer
from daodan.core.premap import command_nodes, composer_scripts, renovate


class _FakeInventory:
    def __init__(self, files: dict[str, str]) -> None:
        self._files = dict(files)
        self.files = sorted(files)
        self.headers = {rel: body[:512] for rel, body in files.items()}
        self._cache: dict = {}

    def text(self, rel: str) -> str:
        return self._files[rel]


def _ctx(files: dict[str, str]) -> SimpleNamespace:
    return SimpleNamespace(inventory=_FakeInventory(files), graph={"modules": []})


def _make_reader(files: dict[str, str]):
    def read(rel: str) -> str | None:
        return files.get(rel)

    read.scripts = lambda rel: (json.loads(files[rel]).get("scripts") or {}) if rel in files else {}
    return read


def _workflows(files: dict[str, str], *documents: tuple[str, dict], tests=()) -> tuple[dict, list[dict]]:
    stdout = "".join(f"{rel}\n{json.dumps(doc)}\n" for rel, doc in documents)
    return renovate._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, _make_reader(files), list(tests))


BOOKSTACK_COMPOSER = """\
{
    "name": "bookstackapp/bookstack",
    "type": "project",
    "require": {
        "php": "^8.2",
        "laravel/framework": "^11.0"
    },
    "require-dev": {
        "phpunit/phpunit": "^11.5",
        "phpstan/phpstan": "^2.0",
        "squizlabs/php_codesniffer": "^3.11"
    },
    "scripts": {
        "post-autoload-dump": [
            "Illuminate\\\\Foundation\\\\ComposerScripts::postAutoloadDump",
            "@php artisan package:discover --ansi"
        ],
        "post-root-package-install": [
            "@php -r \\"file_exists('.env') || copy('.env.example', '.env');\\""
        ],
        "post-create-project-cmd": [
            "@php artisan key:generate --ansi"
        ],
        "post-install-cmd": [
            "@php artisan clear-compiled"
        ],
        "post-update-cmd": [
            "Illuminate\\\\Foundation\\\\ComposerScripts::postUpdate"
        ],
        "test": "phpunit",
        "test-parallel": "@php artisan test --recreate-databases",
        "analyse": "phpstan --memory-limit=2g",
        "format": "phpcbf",
        "lint": "phpcs",
        "build-licenses": "@php dev/licensing/gen.php",
        "refresh-test-database": "@php artisan migrate:fresh --database=mysql_testing"
    },
    "scripts-descriptions": {
        "test": "Run the BookStack PHPUnit test suite"
    }
}
"""


def test_composer_scripts_source_contract_and_bookstack_manifest() -> None:
    assert composer_scripts in premap.SOURCES
    assert isinstance(composer_scripts, StaticSource)
    assert not isinstance(composer_scripts, NativeSource)
    assert composer_scripts.RANK == "reader"

    result = composer_scripts.run(_ctx({"composer.json": BOOKSTACK_COMPOSER}))
    assert result == {
        "facts": {
            "tests": [
                {
                    "root": ".",
                    "runner": "phpunit",
                    "argv": ["phpunit"],
                    "declared_in": "composer.json#scripts.test",
                    "args": [],
                }
            ]
        },
        "gaps": [],
    }

    # Fallback: when `"test"` runs no PHP test runner (or is absent), `"test-parallel"` fills `(root=".", runner="phpunit")`.
    without_primary = json.loads(BOOKSTACK_COMPOSER)
    without_primary["scripts"]["test"] = "phpcs"
    fallback = composer_scripts.run(_ctx({"composer.json": json.dumps(without_primary, indent=2)}))
    assert fallback == {
        "facts": {
            "tests": [
                {
                    "root": ".",
                    "runner": "phpunit",
                    "argv": ["php", "artisan", "test", "--recreate-databases"],
                    "declared_in": "composer.json#scripts.test-parallel",
                    "args": [],
                }
            ]
        },
        "gaps": [],
    }

    # `command_nodes.read` exposes callable project scripts with exact 1-based line numbers and descriptions,
    # while keeping all post-install / lifecycle hooks strictly out of project command listings.
    raw_nodes, variables, node_gaps = command_nodes.read("composer.json", BOOKSTACK_COMPOSER)
    assert variables == {}
    assert node_gaps == []
    by_id = {node["id"]: node for node in raw_nodes}
    assert set(by_id) == {
        "composer.json:test",
        "composer.json:test-parallel",
        "composer.json:analyse",
        "composer.json:format",
        "composer.json:lint",
        "composer.json:build-licenses",
        "composer.json:refresh-test-database",
    }
    test_line = next(
        idx for idx, line in enumerate(BOOKSTACK_COMPOSER.splitlines(), start=1) if '"test": "phpunit"' in line
    )
    assert by_id["composer.json:test"]["file"] == "composer.json"
    assert by_id["composer.json:test"]["line"] == test_line
    assert command_nodes.declaration(by_id["composer.json:test"]) == f"composer.json:{test_line}"
    assert by_id["composer.json:test"]["call"] == ["composer", "run-script", "test"]
    assert by_id["composer.json:test"]["runs"] == [[test_line, "phpunit"]]
    assert by_id["composer.json:test"]["description"] == "Run the BookStack PHPUnit test suite"
    parallel_line = next(
        idx for idx, line in enumerate(BOOKSTACK_COMPOSER.splitlines(), start=1) if '"test-parallel":' in line
    )
    assert by_id["composer.json:test-parallel"]["runs"] == [[parallel_line, "@php artisan test --recreate-databases"]]


def test_all_lifecycle_event_hooks_and_plugin_script_maps_are_strictly_excluded() -> None:
    scripts: dict[str, object] = {
        "auto-scripts": {
            "cache:clear": "symfony-cmd",
            "assets:install %PUBLIC_DIR%": "symfony-cmd",
        }
    }
    for idx, event in enumerate(sorted(composer_scripts.LIFECYCLE_EVENTS)):
        if idx % 3 == 0:
            scripts[event] = ["phpunit", "@auto-scripts"]
        elif idx % 3 == 1:
            scripts[event] = "@php artisan test"
        else:
            scripts[event] = "php -S 0.0.0.0:8000 -t public"

    manifest_text = json.dumps({"name": "acme/hooks-only", "scripts": scripts}, indent=2)
    assert composer_scripts.run(_ctx({"composer.json": manifest_text})) is None

    nodes, _, gaps = command_nodes.read("composer.json", manifest_text)
    assert nodes == []
    assert gaps == []

    reader = _make_reader({"composer.json": manifest_text})
    for event in composer_scripts.LIFECYCLE_EVENTS:
        assert composer_scripts.expand(["composer", event], ".", reader) == []
        assert composer_scripts.expand(["composer", "run-script", event], ".", reader) == []


def test_pest_vs_phpunit_detection_variants_and_watch_only_gap() -> None:
    pest_laravel = json.dumps({
        "name": "acme/pest-app",
        "require-dev": {"pestphp/pest": "^3.0"},
        "scripts": {"test": "@php artisan test --compact"},
    })
    assert composer_scripts.run(_ctx({"composer.json": pest_laravel})) == {
        "facts": {
            "tests": [
                {
                    "root": ".",
                    "runner": "pest",
                    "argv": ["php", "artisan", "test", "--compact"],
                    "declared_in": "composer.json#scripts.test",
                    "args": [],
                }
            ]
        },
        "gaps": [],
    }

    multi = json.dumps({
        "name": "acme/multi",
        "scripts": {
            "test:feature": "./vendor/bin/paratest --processes=4 --testsuite=Feature",
            "test:unit": "vendor/bin/phpunit --testsuite=Unit",
            "test:pest": "php vendor/bin/pest",
        },
    })
    multi_res = composer_scripts.run(_ctx({"api/composer.json": multi}))
    assert multi_res == {
        "facts": {
            "tests": [
                {
                    "root": "api",
                    "runner": "pest",
                    "argv": ["php", "vendor/bin/pest"],
                    "declared_in": "api/composer.json#scripts.test:pest",
                    "args": [],
                },
                {
                    "root": "api",
                    "runner": "phpunit",
                    "argv": ["vendor/bin/phpunit", "--testsuite=Unit"],
                    "declared_in": "api/composer.json#scripts.test:unit",
                    "args": [],
                },
            ]
        },
        "gaps": [],
    }

    for cmd, expected_runner, expected_argv in (
        ("simple-phpunit", "phpunit", ["simple-phpunit"]),
        ("bin/phpunit -c phpunit.dist.xml", "phpunit", ["bin/phpunit", "-c", "phpunit.dist.xml"]),
        ("composer exec -- phpunit --colors=never", "phpunit", ["composer", "exec", "--", "phpunit", "--colors=never"]),
        ("./vendor/bin/pest --ci", "pest", ["./vendor/bin/pest", "--ci"]),
    ):
        doc = json.dumps({"scripts": {"test": cmd}})
        res = composer_scripts.run(_ctx({"composer.json": doc}))
        assert res is not None
        [entry] = res["facts"]["tests"]
        assert (entry["runner"], entry["argv"]) == (expected_runner, expected_argv)

    watch_only = json.dumps({"scripts": {"test:watch": "vendor/bin/pest --watch"}})
    watch_res = composer_scripts.run(_ctx({"composer.json": watch_only}))
    assert watch_res is not None
    assert watch_res["facts"] == {}
    assert len(watch_res["gaps"]) == 1
    assert watch_res["gaps"][0]["kind"] == "tests_not_declared"
    assert watch_res["gaps"][0]["runner"] == "pest"
    assert watch_res["gaps"][0]["scripts"] == ["test:watch"]


def test_dev_serve_and_start_scripts_extract_ports_and_reject_callbacks_linters_and_tests() -> None:
    servers = json.dumps({
        "name": "acme/web",
        "scripts": {
            "serve": [
                "Composer\\\\Config::disableProcessTimeout",
                "php -S 0.0.0.0:8080 -t public",
            ],
            "dev": [
                "Composer\\\\Config::disableProcessTimeout",
                "@php artisan serve --port=8090",
            ],
            "start": "symfony server:start --port 8000",
        },
    })
    res = composer_scripts.run(_ctx({"composer.json": servers}))
    assert res == {
        "facts": {
            "starts": [
                {
                    "root": ".",
                    "mode": "dev",
                    "runner": "composer",
                    "argv": ["composer", "run-script", "dev"],
                    "declared_in": "composer.json#scripts.dev",
                    "port": 8090,
                    "needs_build": False,
                },
                {
                    "root": ".",
                    "mode": "start",
                    "runner": "composer",
                    "argv": ["composer", "run-script", "serve"],
                    "declared_in": "composer.json#scripts.serve",
                    "port": 8080,
                    "needs_build": False,
                },
                {
                    "root": ".",
                    "mode": "start",
                    "runner": "composer",
                    "argv": ["composer", "run-script", "start"],
                    "declared_in": "composer.json#scripts.start",
                    "port": 8000,
                    "needs_build": False,
                },
            ]
        },
        "gaps": [],
    }

    # `@putenv PORT=9090` before a server command supplies the port when no CLI flag overrides it.
    env_port = json.dumps({
        "scripts": {
            "serve": ["@putenv PORT=9090", "@php artisan octane:start"],
        }
    })
    env_res = composer_scripts.run(_ctx({"composer.json": env_port}))
    assert env_res is not None
    assert env_res["facts"]["starts"][0]["port"] == 9090

    # Negative: timeout-only, static PHP callbacks, linters, one-shot console commands and test runners are NEVER starts.
    for non_server in (
        {"serve": "Composer\\Config::disableProcessTimeout"},
        {"serve": "App\\Scripts::postInstall"},
        {"dev": "phpstan analyse"},
        {"dev": "pint --test"},
        {"start": "@php artisan cache:clear"},
        {"start": "@php bin/console cache:clear"},
        {"start": "phpunit"},
    ):
        assert composer_scripts.run(_ctx({"composer.json": json.dumps({"scripts": non_server})})) in (
            None,
            {"facts": {"tests": [{"root": ".", "runner": "phpunit", "argv": ["phpunit"], "declared_in": "composer.json#scripts.start", "args": []}]}, "gaps": []},
        )


@pytest.mark.parametrize(
    ("step", "expected"),
    [
        ("Composer\\Config::disableProcessTimeout", True),
        ("Illuminate\\Foundation\\ComposerScripts::postAutoloadDump", True),
        ("\\App\\Support\\Hooks::warmCache()", True),
        ("App\\Scripts::postInstall", True),
        ("php -S 0.0.0.0:8080 -t public", False),
        ("@php artisan test", False),
        ("@test", False),
        ("symfony server:start", False),
        ("bin/console cache:clear", False),
    ],
)
def test_is_php_callback_distinguishes_static_callbacks_from_shell_commands(step: str, expected: bool) -> None:
    assert composer_scripts.is_php_callback(step) is expected


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        (["composer", "test"], (None, "test", [])),
        (["composer", "run", "test"], (None, "test", [])),
        (["composer", "run-script", "--no-interaction", "test", "--", "--filter=Auth"], (None, "test", ["--filter=Auth"])),
        (["php", "composer.phar", "-d", "backend", "test"], ("backend", "test", [])),
        (["@composer", "--working-dir=api", "run", "check"], ("api", "check", [])),
        (["composer", "install", "--no-interaction"], None),
        (["composer", "dump-autoload"], None),
        (["composer", "exec", "phpunit"], None),
        (["composer", "--version"], None),
        (["composer", "-d", "$DYNAMIC", "test"], None),
    ],
)
def test_composer_invocation_parses_script_calls_and_rejects_builtins(words: list[str], expected) -> None:
    assert composer_scripts.invocation(words) == expected


def test_putenv_script_chaining_cycle_guard_php_callbacks_and_malformed_manifest() -> None:
    chained = json.dumps({
        "name": "acme/chained",
        "scripts": {
            "callback-only": "App\\\\Scripts::postInstall",
            "lint": "phpcs",
            "unit": "vendor/bin/phpunit --testsuite=Unit",
            "check": [
                "@putenv APP_ENV=testing",
                "@putenv SCRATCH=1",
                "@putenv SCRATCH",
                "App\\\\Scripts::postInstall",
                "@lint",
                "@unit --stop-on-failure",
            ],
            "ci-shell": "composer lint && composer check",
            "cycle-a": ["@cycle-b"],
            "cycle-b": ["@cycle-a", "vendor/bin/pest"],
        },
    }, indent=2)

    files = {"composer.json": chained}
    reader = _make_reader(files)

    expanded = composer_scripts.expand(["composer", "check"], ".", reader)
    assert expanded == [
        (".", {"APP_ENV": "testing"}, "phpcs"),
        (".", {"APP_ENV": "testing"}, "vendor/bin/phpunit --testsuite=Unit --stop-on-failure"),
    ]

    shell_chained = composer_scripts.expand(["composer", "ci-shell"], ".", reader)
    assert shell_chained == [
        (".", {}, "phpcs"),
        (".", {"APP_ENV": "testing"}, "phpcs"),
        (".", {"APP_ENV": "testing"}, "vendor/bin/phpunit --testsuite=Unit --stop-on-failure"),
    ]

    # Mutual recursion `@cycle-a` <-> `@cycle-b` terminates without infinite recursion and still finds `pest`.
    cycle_expanded = composer_scripts.expand(["composer", "run", "cycle-a"], ".", reader)
    assert cycle_expanded == [(".", {}, "vendor/bin/pest")]

    res = composer_scripts.run(_ctx(files))
    assert res == {
        "facts": {
            "tests": [
                {
                    "root": ".",
                    "runner": "pest",
                    "argv": ["vendor/bin/pest"],
                    "declared_in": "composer.json#scripts.cycle-a",
                    "args": [],
                },
                {
                    "root": ".",
                    "runner": "phpunit",
                    "argv": ["vendor/bin/phpunit", "--testsuite=Unit"],
                    "declared_in": "composer.json#scripts.unit",
                    "args": [],
                },
            ]
        },
        "gaps": [],
    }

    # PHP static callbacks stay in `command_nodes` metadata (`runs`) and `@<script>` links populate `needs`.
    nodes, _, gaps = command_nodes.read("composer.json", chained)
    assert gaps == []
    by_id = {node["id"]: node for node in nodes}
    assert by_id["composer.json:callback-only"]["runs"][0][1] == "App\\Scripts::postInstall"
    assert by_id["composer.json:check"]["needs"] == ["lint", "unit"]

    # Malformed JSON reports `manifest_unreadable` cleanly in `composer_scripts.run` and a syntax gap in `command_nodes`.
    bad_res = composer_scripts.run(_ctx({"composer.json": '{"scripts": {"test": "phpunit"'}))
    assert bad_res is not None
    assert bad_res["facts"] == {}
    assert [gap["kind"] for gap in bad_res["gaps"]] == ["manifest_unreadable"]
    assert bad_res["gaps"][0]["path"] == "composer.json"
    assert command_nodes.read("composer.json", '{"scripts": {"test": "phpunit"')[2] == ["syntax error: line 1"]


@pytest.mark.parametrize(
    "ci_command",
    [
        "composer test",
        "composer run test",
        "composer run-script test",
        "./vendor/bin/phpunit",
        "php vendor/bin/phpunit",
    ],
)
def test_github_actions_composer_test_binds_ci_steps_apt_packages_and_mysql_service(ci_command: str) -> None:
    composer_doc = json.dumps({
        "name": "bookstackapp/bookstack",
        "require-dev": {"phpunit/phpunit": "^11.5"},
        "scripts": {
            "test": ["@putenv APP_ENV=testing", "phpunit"],
        },
    })
    files = {"composer.json": composer_doc}
    premap_res = composer_scripts.run(_ctx(files))
    assert premap_res is not None
    suites = premap_res["facts"]["tests"]

    workflow = {
        "on": "push",
        "jobs": {
            "php-tests": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "services": {
                    "mysql": {
                        "image": "mysql:8.4",
                        "env": {
                            "MYSQL_ROOT_PASSWORD": "secret",
                            "MYSQL_DATABASE": "bookstack-test",
                        },
                        "ports": ["3306:3306"],
                    }
                },
                "steps": [
                    {
                        "name": "Install PHP extensions",
                        "daodanUbuntu": True,
                        "run": "sudo apt-get install -y libpng-dev libzip-dev",
                    },
                    {
                        "name": "Install Composer dependencies",
                        "daodanUbuntu": True,
                        "run": "composer install --no-interaction --no-progress",
                    },
                    {
                        "name": "Prepare database",
                        "daodanUbuntu": True,
                        "run": "php artisan migrate:fresh --database=mysql_testing",
                    },
                    {
                        "name": "Run PHPUnit",
                        "daodanUbuntu": True,
                        "env": {"TEST_DATABASE_URL": "mysql://root:secret@127.0.0.1:3306/bookstack-test"},
                        "run": ci_command,
                    },
                ],
            }
        },
    }
    facts, gaps = _workflows(files, (".github/workflows/tests-php.yml", workflow), tests=suites)
    assert gaps == []
    assert all(job.get("tests") is not False for job in facts["ci_jobs"])
    assert [pkg["name"] for pkg in facts["packages"] if not pkg.get("optional")] == ["libpng-dev", "libzip-dev"]

    test_step = next(step for step in facts["ci_steps"] if step.get("test"))
    assert test_step["tests"] == "composer.json#scripts.test"
    expected_env = {"TEST_DATABASE_URL": "mysql://root:secret@127.0.0.1:3306/bookstack-test"}
    if ci_command.startswith("composer "):
        expected_env["APP_ENV"] = "testing"
    assert test_step["env"] == expected_env

    record = {**facts, "tests": suites}
    ci_info = dynamic.ci_steps(record, suites)
    assert [step["declared_in"] for step in ci_info["steps"]] == [
        ".github/workflows/tests-php.yml#jobs.php-tests.steps.0",
        ".github/workflows/tests-php.yml#jobs.php-tests.steps.1",
        ".github/workflows/tests-php.yml#jobs.php-tests.steps.2",
    ]
    assert ci_info["env"] == expected_env

    svc_plans = dynamic.service_plans(record, ["."])
    assert [svc["image"] for svc in svc_plans["."]["services"]] == ["mysql:8.4"]

    # Nested monorepo isolation: a job in `api/` binds only to `api/composer.json#scripts.test` (and its MySQL service
    # scopes to `"api"`), leaving root `composer.json#scripts.test` unbound.
    mono_files = {"composer.json": composer_doc, "api/composer.json": composer_doc}
    mono_suites = composer_scripts.run(_ctx(mono_files))["facts"]["tests"]
    mono_wf = {
        "jobs": {
            "api-tests": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "services": {"mysql": {"image": "mysql:8.4", "ports": ["3306:3306"]}},
                "steps": [{"daodanUbuntu": True, "working-directory": "api", "run": ci_command}],
            }
        }
    }
    mono_facts, mono_gaps = _workflows(mono_files, (".github/workflows/api.yml", mono_wf), tests=mono_suites)
    assert mono_gaps == []
    assert [s["tests"] for s in mono_facts["ci_steps"] if s.get("test")] == ["api/composer.json#scripts.test"]
    mono_svc = dynamic.service_plans({**mono_facts, "tests": mono_suites}, [".", "api"])
    assert mono_svc["."]["services"] == []
    assert [svc["image"] for svc in mono_svc["api"]["services"]] == ["mysql:8.4"]


def test_polyglot_premap_and_dynamic_step_emit_clean_gaps_without_hijacking_phpunit_or_executing_host_code(
    tmp_path: Path,
) -> None:
    mark = tmp_path / "host-execution-mark"
    repo_files = {
        "composer.json": json.dumps({
            "name": "bookstackapp/bookstack",
            "require": {"php": "^8.2"},
            "require-dev": {"phpunit/phpunit": "^11.5"},
            "scripts": {
                "post-autoload-dump": [f"touch {mark.as_posix()}", "@php artisan package:discover --ansi"],
                "danger": f"$(touch {mark.as_posix()})",
                "test": "phpunit",
                "serve": [
                    "Composer\\\\Config::disableProcessTimeout",
                    "php -S 127.0.0.1:8080 -t public",
                ],
            },
        }, indent=2),
        "package.json": json.dumps({
            "name": "bookstack-assets",
            "private": True,
            "scripts": {"build": "vite build"},
        }, indent=2),
        "app/Page.php": "<?php\nnamespace BookStack;\nclass Page {}\n",
        "resources/js/app.js": "export const ready = true;\n",
    }
    project = tmp_path / "project"
    for rel, text in repo_files.items():
        target = project / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")

    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    readers_only = tuple(source for source in premap.SOURCES if isinstance(source, StaticSource))
    record = premap.write(manifest, sources=readers_only)

    assert record["tests"] == [
        {
            "root": ".",
            "runner": "phpunit",
            "argv": ["phpunit"],
            "declared_in": "composer.json#scripts.test",
            "args": [],
            "sources": [f"{composer_scripts.NAME}@{composer_scripts.VERSION}"],
        }
    ]
    assert record["starts"] == [
        {
            "root": ".",
            "mode": "start",
            "runner": "composer",
            "argv": ["composer", "run-script", "serve"],
            "declared_in": "composer.json#scripts.serve",
            "port": 8080,
            "needs_build": False,
            "sources": [f"{composer_scripts.NAME}@{composer_scripts.VERSION}"],
        }
    ]
    assert command_nodes.reader("composer.json") is not None
    static_nodes, _, static_gaps = command_nodes.read("composer.json", repo_files["composer.json"])
    assert static_gaps == []
    node_ids = {node["id"] for node in static_nodes}
    assert {"composer.json:test", "composer.json:serve", "composer.json:danger"} <= node_ids
    assert "composer.json:post-autoload-dump" not in node_ids

    # Polyglot safety: the JavaScript observer at root `.` must NEVER hijack `phpunit` via `dynamic.scripted`.
    assert test_runners.PHPUNIT_RUNNER in test_runners.UNOBSERVED_RUNNERS
    assert test_runners.PHPUNIT_RUNNER not in test_runners.ALL_OBSERVED_RUNNERS
    assert dynamic.scripted(record, ["."]) == []
    js_planned = js_observer.plan(record, sorted(repo_files), repo_files.get)
    assert js_planned["runs"] == []
    assert dynamic.offered(js_observer, record, sorted(repo_files), repo_files.get) == []

    # App start planner reports `start_runner_not_supported` cleanly for `runner="composer"`.
    app_planned = dynamic_app.plan(record)
    assert app_planned["apps"] == []
    assert [(gap["kind"], gap["runner"], gap["path"]) for gap in app_planned["gaps"]] == [
        ("start_runner_not_supported", "composer", "composer.json#scripts.serve")
    ]

    # Full Step 7 `RunAndObserve.run` execution starts no container and emits `runner_not_observed` for `phpunit`.
    seen: list[dict] = []
    bus = pipeline.events.Bus()
    bus.subscribe(seen.append)
    no_container = mock.Mock(side_effect=AssertionError("unexpected container launch"))
    with mock.patch.object(container, "find_engine", return_value=container.Engine("fake", ("fake",))), \
            mock.patch.object(container, "run_in_container", side_effect=no_container):
        pipeline.RunAndObserve.run(pipeline.Context(manifest, bus, run_commands="preselected"))

    observed_gaps = [
        event["data"]["gap"]
        for event in seen
        if event["kind"] == "gap" and event["data"]["gap"]["kind"] == "runner_not_observed"
    ]
    assert len(observed_gaps) == 1
    assert (observed_gaps[0]["path"], observed_gaps[0]["runner"]) == (".", "phpunit")
    assert "composer.json#scripts.test" in observed_gaps[0]["detail"]
    assert not mark.exists()


def test_direct_ci_phpunit_without_composer_script_inline_env_chaining_and_python_polyglot_guard(
    tmp_path: Path,
) -> None:
    # 1. Symfony-Demo-style repository: no `"scripts": {"test": ...}` in `composer.json`, direct `./vendor/bin/simple-phpunit` in CI.
    symfony_files = {
        "composer.json": json.dumps({
            "name": "symfony/symfony-demo",
            "require": {"php": ">=8.2"},
            "require-dev": {"symfony/phpunit-bridge": "^7.2"},
            "scripts": {
                "auto-scripts": {"cache:clear": "symfony-cmd"},
                "serve:http": "@php artisan octane:start",
                "serve": "PORT=8085 composer serve:http",
            },
        }),
    }
    pre_res = composer_scripts.run(_ctx(symfony_files))
    assert pre_res is not None
    assert "tests" not in pre_res["facts"]
    assert pre_res["facts"]["starts"][0]["port"] == 8085

    wf = {
        "on": "push",
        "jobs": {
            "tests": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "services": {"postgres": {"image": "postgres:16", "ports": ["5432:5432"]}},
                "steps": [
                    {"daodanUbuntu": True, "run": "sudo apt-get install -y php-intl php-sqlite3"},
                    {"daodanUbuntu": True, "env": {"APP_ENV": "test"}, "run": "./vendor/bin/simple-phpunit"},
                ],
            }
        },
    }
    facts, gaps = _workflows(symfony_files, (".github/workflows/ci.yml", wf), tests=[])
    assert gaps == []
    assert facts["tests"] == [
        {
            "root": ".",
            "runner": "phpunit",
            "argv": ["./vendor/bin/simple-phpunit"],
            "declared_in": ".github/workflows/ci.yml#jobs.tests.steps.1",
            "source": "ci",
        }
    ]
    assert [pkg["name"] for pkg in facts["packages"] if not pkg.get("optional")] == ["php-intl", "php-sqlite3"]
    svc_plans = dynamic.service_plans(facts, ["."])
    assert [svc["image"] for svc in svc_plans["."]["services"]] == ["postgres:16"]

    # 2. Polyglot Python + PHP root: `fallback_family` must NOT classify `runner="composer"` as `family="python"`.
    poly = tmp_path / "poly-py-php"
    for rel, body in {
        "pyproject.toml": '[project]\nname = "py-helper"\nversion = "0.1.0"\n',
        "composer.json": symfony_files["composer.json"],
    }.items():
        p = poly / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8", newline="\n")
    manifest = tmp_path / "poly-out" / "manifest.sqlite"
    snapshot.read_project(poly, manifest)
    readers_only = tuple(source for source in premap.SOURCES if isinstance(source, StaticSource))
    poly_record = premap.write(manifest, sources=readers_only)
    planned = dynamic_app.plan(poly_record)
    assert planned["apps"] == []
    assert [(g["kind"], g["runner"]) for g in planned["gaps"]] == [("start_runner_not_supported", "composer")]
