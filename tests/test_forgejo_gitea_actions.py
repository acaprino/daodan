"""Forgejo Actions and Gitea Actions workflows (`.forgejo/workflows/`, `.gitea/workflows/`), read as GitHub's.

The reader runs for real where it runs no project code: the shell loop the container runs (`renovate.EACH`) on a
checkout in a temporary folder, with the YAML library Renovate pins and GitHub's `@actions/expressions` that
`renovate.EXPRESSIONS` pins, both unpacked from their npm tarballs. Those downloads are the only network these tests
use. Without Node, `sh`, `tar` or the downloads the tests that need them are skipped, with the cause."""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import urllib.request

import pytest

from daodan.core import container, dynamic, preparation, premap, review_roster, snapshot, system_brief
from daodan.core.entry_points import flow_entries
from daodan.core.premap import renovate
from daodan.core.snapshot_store import open_snapshot

FORGEJO, GITEA = ".forgejo/workflows/test-php.yml", ".gitea/workflows/ci.yaml"
# The YAML library of Renovate 44.239.1 (its package.json), whose command line `EACH` runs.
YAML = ("https://registry.npmjs.org/yaml/-/yaml-2.9.1.tgz",
        "4ef6c54cf559b8a207b7b518378230805a1c84af239b14960e8c67c7d59de5d3", "yaml.tgz")
REPORT = json.dumps({"repositories": {"local": {"packageFiles": {}}}})
DATABASE_URL = "mysql://bookstack-test:bookstack-test@localhost/bookstack-test"
SUITE = {"root": ".", "runner": "phpunit", "argv": ["phpunit"], "declared_in": "composer.json#scripts.test"}

# As BookStack's `.forgejo/workflows/test-php.yml` is written (commit 0b6b667e): a container job on the label
# `docker`, a matrix of PHP versions in the interpreter's name, and MySQL started as a service of the image.
BOOKSTACK = """\
name: test-php
on:
  push:
  pull_request:
jobs:
  build:
    if: ${{ github.ref != 'refs/heads/l10n_development' }}
    runs-on: docker
    container:
      image: docker.io/setupphp/node:noble
    strategy:
      matrix:
        php: ['8.3', '8.4', '8.5', '8.6']
    steps:
      - uses: https://code.forgejo.org/actions/checkout@v6
      - name: Setup PHP
        uses: https://github.com/shivammathur/setup-php@v2
        with:
          php-version: ${{ matrix.php }}
      - run: sudo apt-get install -y libpng-dev
      - name: Install composer dependencies
        run: composer install --prefer-dist --no-interaction --ansi
      - name: Start MySQL
        run: sudo systemctl start mysql
      - name: Start migration
        run: php${{ matrix.php }} artisan migrate --force -n --database=mysql_testing
      - name: Run PHP tests
        run: php${{ matrix.php }} ./vendor/bin/phpunit
        env:
          TEST_DATABASE_URL: 'mysql://bookstack-test:bookstack-test@localhost/bookstack-test'
"""
# The same suite on a label Daodan can place, with MySQL as a service container of the job.
UBUNTU_SERVICE = """\
on: push
jobs:
  build:
    runs-on: ubuntu-24.04
    strategy:
      matrix:
        php: ['8.3', '8.4', '8.5', '8.6']
    services:
      mysql:
        image: mysql:8.4
        env:
          MYSQL_DATABASE: bookstack-test
        ports: ['3306:3306']
    steps:
      - uses: https://code.forgejo.org/actions/checkout@v6
      - run: sudo apt-get install -y libpng-dev
      - run: composer install --no-interaction
      - run: php${{ matrix.php }} artisan migrate --force
      - run: php${{ matrix.php }} ./vendor/bin/phpunit
        env:
          TEST_DATABASE_URL: 'mysql://bookstack-test:bookstack-test@localhost/bookstack-test'
"""
GITEA_CI = """\
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:17
        ports: ['5432:5432']
    steps:
      - uses: https://gitea.com/actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '22'
      - run: sudo apt-get install -y libpq-dev
      - run: docker compose -f compose.yml up -d cache
      - run: docker build -t shop .
      - run: go test ./...
"""


def write(root: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    return root


@pytest.fixture(scope="module")
def tools(tmp_path_factory) -> dict:
    """The programs `EACH` runs in the container, unpacked where it expects them."""
    missing = [name for name in ("node", "sh", "tar") if shutil.which(name) is None]
    if missing or os.name == "nt":
        pytest.skip(f"the workflow reader needs {', '.join(missing) or 'a POSIX shell'}")
    home = tmp_path_factory.mktemp("workflow-reader")
    for url, digest, name in (YAML, renovate.EXPRESSIONS):
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                data = response.read()
        except OSError as error:
            pytest.skip(f"download of {url} failed: {type(error).__name__}: {error}")
        assert hashlib.sha256(data).hexdigest() == digest, url
        (home / name).write_bytes(data)
    (home / "yaml").mkdir()
    subprocess.run(["tar", "--no-same-owner", "-xzf", str(home / "yaml.tgz"), "-C", str(home / "yaml"),
                    "--strip-components=1"], check=True)
    shutil.copyfile(Path(renovate.__file__).with_name("workflow_linux.mjs"), home / "workflow_linux.mjs")
    return {"home": home, "each": renovate.EACH.replace(renovate.YAML, f'"{home}/yaml/bin.mjs"')
            .replace("/tmp/daodan-", f"{home}/daodan-")}  # one scratch folder for each run of the tests


@contextlib.contextmanager
def context(project: Path):
    manifest = project.parent / f"{project.name}-out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        yield premap.Context(manifest, store)


def answer(tools: dict, project: Path) -> dict:
    """What the container's command prints for the checkout `project`."""
    ran = subprocess.run(["sh", "-c", tools["each"]], cwd=project, capture_output=True, text=True, timeout=300,
                         env={**os.environ, "DAODAN_WORKFLOW": str(tools["home"])}, check=False)
    return {"returncode": ran.returncode, "stdout": ran.stdout, "stderr": ran.stderr, "root": str(project)}


def read(tools: dict, project: Path, tests=()) -> tuple[dict, list[dict]]:
    """The facts and gaps the pre-map keeps of the checkout: Renovate's own report empty, its CI command run."""
    with context(project) as ctx:
        ctx.stated = {"tests": list(tests)}
        commands = renovate.commands(ctx)
        assert [command["argv"] for command in commands][1:] == [["sh", "-c", renovate.EACH]]
        out = renovate.read(ctx, commands, [{"returncode": 0, "stdout": REPORT, "stderr": ""}, answer(tools, project)])
    return out["facts"], out.get("gaps", [])


def verdicts(tools: dict, project: Path, job: dict) -> tuple:
    """`(the job's daodanUbuntu, its steps as the evaluator writes them)` in a Forgejo workflow on `push`."""
    write(project, {".forgejo/workflows/ci.yml": json.dumps({"on": "push", "jobs": {"j": job}})})
    said = answer(tools, project)
    assert said["returncode"] == 0 and not said["stderr"], said
    annotated = json.loads(said["stdout"].splitlines()[1])["jobs"]["j"]
    return annotated["daodanUbuntu"], annotated.get("steps")


# ------------------------------------------------------------------------------------------------ positive cases

def test_a_bookstack_like_forgejo_workflow_declares_its_suite_and_says_why_no_step_runs(tools, tmp_path):
    """The label `docker` and the container are not Daodan's Ubuntu: the suite, the packages and the job stay
    reported, and no step of the job is one to run."""
    facts, gaps = read(tools, write(tmp_path / "shop", {FORGEJO: BOOKSTACK}))
    assert [gap for gap in gaps if gap["kind"] in ("ci_not_read", "model_failed")] == []
    assert facts["tests"] == [{"root": ".", "runner": "phpunit", "argv": ["php", "./vendor/bin/phpunit"],
                               "declared_in": f"{FORGEJO}#jobs.build.steps.6", "source": "ci"}]
    [job] = facts["ci_jobs"]
    assert (job["declared_in"], job["ubuntu"], job["steps"]) == (f"{FORGEJO}#jobs.build", None, [None] * 7)
    assert [step for step in facts["ci_steps"] if "run" in step and not step.get("optional")] == []
    [cause] = {step["cause"] for step in facts["ci_steps"] if step.get("tests") and "cause" in step}
    assert "docker.io/setupphp/node:noble" in cause
    assert [(package["name"], package.get("optional")) for package in facts["packages"]] == [("libpng-dev", True)]
    assert dynamic.ci_steps(facts, facts["tests"])["steps"] == []


def test_a_matrix_of_interpreters_binds_the_step_to_the_stated_composer_suite(tools, tmp_path):
    """`php8.3 … php8.6 ./vendor/bin/phpunit` is the suite `composer test` runs: one suite, on a job Daodan can run,
    with its database, its packages and its variables."""
    project = write(tmp_path / "shop", {
        FORGEJO: UBUNTU_SERVICE, "composer.json": '{"name": "shop/app", "scripts": {"test": "phpunit"}}\n'})
    facts, gaps = read(tools, project, tests=[SUITE])
    assert "tests" not in facts and [gap for gap in gaps if gap["kind"] == "ci_not_read"] == []
    assert [(job["ubuntu"], job.get("tests")) for job in facts["ci_jobs"]] == [(True, None)]
    [mysql] = facts["services"]
    assert (mysql["name"], mysql["image"], mysql["host"], mysql["ports"], mysql["declared_in"]) == (
        "mysql", "mysql:8.4", "localhost", ["3306:3306"], f"{FORGEJO}#jobs.build.services.mysql")
    assert [package["name"] for package in facts["packages"] if not package.get("optional")] == ["libpng-dev"]
    [step] = [step for step in facts["ci_steps"] if step.get("test")]
    assert (step["declared_in"], step["tests"]) == (f"{FORGEJO}#jobs.build.steps.4", SUITE["declared_in"])
    assert step["env"] == {"TEST_DATABASE_URL": DATABASE_URL} and "computed" not in step
    # No row's version is chosen: the migration before the tests stays a step the person has to run.
    [migration] = [step for step in facts["ci_steps"] if step["declared_in"].endswith("steps.3")]
    assert "expression" in migration["cause"] and "run" not in migration
    assert "8.3" not in json.dumps(facts["ci_steps"])


def test_a_gitea_workflow_gives_services_toolchains_compose_builds_packages_and_tests(tools, tmp_path):
    project = write(tmp_path / "shop", {
        GITEA: GITEA_CI, "go.mod": "module shop\n\ngo 1.25\n", "Dockerfile": "FROM scratch\n",
        "compose.yml": "services:\n  cache:\n    image: redis:7\n"})
    facts, gaps = read(tools, project)
    assert [gap for gap in gaps if gap["kind"] in ("ci_not_read", "model_failed")] == []
    assert [(test["runner"], test["declared_in"]) for test in facts["tests"]] == [
        ("go test", f"{GITEA}#jobs.test.steps.5")]
    assert [service["image"] for service in facts["services"]] == ["postgres:17"]
    assert [(tool["tool"], tool["version"], tool["root"]) for tool in facts["toolchains"]] == [("node", "22", ".")]
    assert [one["declared_in"] for one in facts["compose"]] == [f"{GITEA}#jobs.test.steps.3"]
    assert f"{GITEA}#jobs.test.steps.4" in {build["declared_in"] for build in facts["ci_builds"]}
    assert "libpq-dev" in {package["name"] for package in facts["packages"]}
    assert [trigger["event"] for trigger in facts["workflow_triggers"]] == ["push"]


def test_the_workflows_of_github_forgejo_and_gitea_live_together(tools, tmp_path):
    """Daodan cannot tell which forge a checkout comes from: it reads each folder, and one suite stays one suite."""
    job = "on: push\njobs:\n  t:\n    runs-on: ubuntu-latest\n    steps:\n      - run: {}\n"
    files = {".github/workflows/ci.yml": job.format("pytest"), ".forgejo/workflows/ci.yml": job.format("go test ./..."),
             ".gitea/workflows/ci.yml": job.format("pytest")}
    facts, gaps = read(tools, write(tmp_path / "shop", files))
    assert {entry["declared_in"].partition("#")[0] for entry in facts["ci_jobs"]} == set(files)
    assert [(entry["runner"], entry["declared_in"].partition("#")[0]) for entry in facts["tests"]] == [
        ("pytest", ".github/workflows/ci.yml"), ("go test", ".forgejo/workflows/ci.yml")]
    assert [gap for gap in gaps if gap["kind"] == "ci_not_read"] == []


# ------------------------------------------------------------------------------------------------ the runner

@pytest.mark.parametrize("label,expected", [
    ("ubuntu-latest", True), ("ubuntu-24.04", True), ("ubuntu-22.04", True), (["ubuntu-latest"], True),
    # labels an administrator of a Forgejo or Gitea runner defines
    ("docker", None), ("self-hosted", None), ("debian-latest", None), (["self-hosted", "ubuntu-latest"], None),
    ("ubuntu-latest:docker://node:20-bookworm", None), ("ubuntu-latest:host", None), ("codeberg-tiny", None),
    ("windows-latest", False), ("macos-latest", False),
], ids=str)
def test_only_a_plain_ubuntu_label_places_the_job_on_daodan_s_ubuntu(tools, tmp_path, label, expected):
    assert verdicts(tools, tmp_path, {"runs-on": label, "steps": [{"run": "pytest"}]})[0] is expected


def test_an_unresolved_runner_keeps_the_declarations_and_a_foreign_one_gives_none(tools, tmp_path):
    job = ("on: push\njobs:\n  t:\n    runs-on: {}\n    services: {{db: {{image: 'postgres:17'}}}}\n"
           "    steps:\n      - run: docker compose up -d\n      - run: pytest\n")
    compose = {"compose.yml": "services:\n  cache:\n    image: redis:7\n"}
    facts, _ = read(tools, write(tmp_path / "self", {GITEA: job.format("docker"), **compose}))
    assert [entry["source"] for entry in facts["tests"]] == ["ci"]
    assert facts["services"] and facts["compose"] and facts["ci_jobs"][0]["ubuntu"] is None
    assert not any("run" in step and not step.get("optional") for step in facts["ci_steps"])
    facts, _ = read(tools, write(tmp_path / "windows", {GITEA: job.format("windows-latest"), **compose}))
    assert facts["ci_jobs"][0]["ubuntu"] is False
    assert not {"tests", "services", "ci_steps"} & set(facts)


@pytest.mark.parametrize("name,expected", [("github", [True, False]), ("gitea", [True, False]),
                                           ("forgejo", [True, False]), ("forge", [True, False]), ("other", [None, None])])
def test_the_forge_s_own_name_of_the_run_s_context_is_github_s(tools, tmp_path, name, expected):
    steps = [{"if": f"{name}.event_name == '{event}'", "run": "pytest"} for event in ("push", "pull_request")]
    assert [step["daodanUbuntu"] for step in verdicts(tools, tmp_path, {"runs-on": "ubuntu-latest", "steps": steps})[1]] \
        == expected


@pytest.mark.parametrize("run,rows,runner", [
    ("php${{ matrix.v }} vendor/bin/phpunit", ["8.3", "8.4"], "phpunit"),
    ("python${{ matrix.v }} -m pytest", ["3.12", "3.13"], "pytest"),
    ("cargo test ${{ matrix.v }}", ["--lib", "--no-default-features"], None),  # each row asks another suite
    ("${{ matrix.v }}", ["pytest", "ruff check ."], None),  # one row tests, the other does not
    ("php${{ matrix.v }} vendor/bin/phpunit ${{ secrets.FLAGS }}", ["8.3"], None),  # no row holds a secret
])
def test_a_step_with_matrix_expressions_is_a_suite_only_where_every_row_runs_the_same(tools, tmp_path, run, rows, runner):
    doc = {"on": "push", "jobs": {"t": {"runs-on": "ubuntu-latest", "strategy": {"matrix": {"v": rows}},
                                        "steps": [{"run": run}]}}}
    facts, _ = read(tools, write(tmp_path / "shop", {GITEA: json.dumps(doc)}))
    assert [entry["runner"] for entry in facts.get("tests", ())] == ([runner] if runner else [])
    for entry in facts.get("tests", ()):
        assert not any(row in word for row in rows for word in entry["argv"]), "no row's value is kept"


def job_of(*runs: str, **matrix) -> dict:
    return {"runs-on": "ubuntu-latest", **({"strategy": {"matrix": matrix}} if matrix else {}),
            "steps": [{"run": run} for run in runs]}


@pytest.mark.parametrize("runs,suites", [
    (["pytest tests/unit\nvendor/bin/phpunit ${{ matrix.args }}"], [("pytest", ["pytest", "tests/unit"])]),
    (["cargo install cargo-nextest\ncd api\ncargo nextest run\nmv out ${{ matrix.args }}"],
     [("cargo nextest", ["cargo", "nextest", "run"])]),
])
def test_what_stands_before_the_expression_is_a_suite_though_the_rows_differ(tools, tmp_path, runs, suites):
    jobs = {"tests": job_of(*runs, args=["--filter=A", "--filter=B"])}
    facts, _ = read(tools, write(tmp_path / "shop", {FORGEJO: json.dumps({"on": "push", "jobs": jobs})}))
    assert [(entry["runner"], entry["argv"]) for entry in facts["tests"]] == suites


def test_a_suite_only_the_rows_write_never_takes_the_place_of_a_written_one(tools, tmp_path):
    jobs = {"shards": {**job_of("RUST_LOG=${{ matrix.x }} cargo nextest run", x=["info", "debug"]),
                       "defaults": {"run": {"working-directory": "crates/core"}}},
            "full": job_of("sudo apt-get install -y cmake", "cargo nextest run")}
    facts, _ = read(tools, write(tmp_path / "shop", {".github/workflows/ci.yml": json.dumps({"on": "push", "jobs": jobs})}))
    assert (".", ".github/workflows/ci.yml#jobs.full.steps.1") in [
        (entry["root"], entry["declared_in"]) for entry in facts["tests"]]


def test_a_written_suite_stays_where_the_rows_add_only_a_stated_one(tools, tmp_path):
    stated = {"root": ".", "runner": "pytest", "argv": ["pytest"], "declared_in": "pyproject.toml#pytest"}
    jobs = {"tests": job_of("go test ./...\npytest ${{ matrix.x }}", x=["-x", "-v"])}
    project = write(tmp_path / "shop", {GITEA: json.dumps({"on": "push", "jobs": jobs})})
    facts, _ = read(tools, project, tests=[stated])
    assert [entry["argv"] for entry in facts["tests"]] == [["go", "test", "./..."]]


def test_a_subcommand_the_matrix_writes_leaves_the_suite_to_the_job_that_writes_it_out(tools, tmp_path):
    jobs = {"rows": job_of("cargo nextest ${{ matrix.args }}", args=["run", "run --retries 2"]),
            "full": {**job_of("sudo apt-get install -y cmake", "cargo nextest run"), "env": {"Z": "1"}}}
    facts, _ = read(tools, write(tmp_path / "shop", {".github/workflows/ci.yml": json.dumps({"on": "push", "jobs": jobs})}))
    [step] = [step for step in facts["ci_steps"] if step.get("test")]
    assert step["declared_in"].endswith("#jobs.full.steps.1") and step["env"] == {"Z": "1"}


def test_mysql_started_as_a_service_of_the_image_prepares_the_suite_with_its_variable(tools, tmp_path):
    steps = [{"run": "sudo systemctl start mysql"}, {"run": "php${{ matrix.php }} vendor/bin/phpunit",
                                                    "env": {"TEST_DATABASE_URL": DATABASE_URL}}]
    doc = {"on": "push", "jobs": {"t": {**job_of(php=["8.3", "8.4"]), "steps": steps}}}
    facts, _ = read(tools, write(tmp_path / "shop", {FORGEJO: json.dumps(doc)}))
    [start, suite] = facts["ci_steps"]
    assert (start["run"], start["tests"]) == ("sudo systemctl start mysql", f"{FORGEJO}#jobs.t.steps.1")
    assert suite["test"] is True and suite["env"] == {"TEST_DATABASE_URL": DATABASE_URL}


@pytest.mark.parametrize("run,matrix", [
    ("DB=${{ matrix.v }} pytest", {"v": ["mysql", "pgsql"]}),
    ("export DB=${{ matrix.v }}\npytest", {"v": ["mysql", "pgsql"]}),
    ("${{ matrix.v }}\npytest", {"v": ["true", "export DB=pgsql"]}),
    ("${{ matrix.v }}\npytest", {"v": ["export DB=pgsql", "true"]}),
])
def test_a_variable_that_changes_with_the_row_is_the_ci_s_to_decide(tools, tmp_path, run, matrix):
    doc = {"on": "push", "jobs": {"t": job_of("make seed", run, **matrix)}}
    facts, _ = read(tools, write(tmp_path / "shop", {GITEA: json.dumps(doc)}))
    [step] = [step for step in facts["ci_steps"] if step.get("test")]
    assert step["computed"] == ["DB"] and step["env"] == {"DB": renovate.MATRIX}
    assert [one["run"] for one in facts["ci_steps"] if "run" in one] == ["make seed"]
    assert "tests" not in facts["ci_jobs"][0], "the job runs a suite Daodan reads"


def test_what_a_step_exports_after_its_tests_is_not_theirs(tools, tmp_path):
    run = "cd ${{ matrix.dir }}\nexport BEFORE=1\npython${{ matrix.py }} -m pytest\nexport AFTER=1"
    doc = {"on": "push", "jobs": {"t": job_of(run, dir=["api"], py=["3.12", "3.13"])}}
    facts, _ = read(tools, write(tmp_path / "shop", {GITEA: json.dumps(doc), "api/pyproject.toml": "[project]\n"}))
    assert [entry["root"] for entry in facts["tests"]] == ["api"]
    [step] = [step for step in facts["ci_steps"] if step.get("test")]
    assert step["env"] == {"BEFORE": "1"} and "computed" not in step


def test_the_job_that_writes_the_command_out_prepares_the_suite_before_one_with_a_matrix(tools, tmp_path):
    jobs = {"shards": job_of("make build-${{ matrix.v }}", "pytest --shard=${{ matrix.v }}", v=[1, 2]),
            "full": {"runs-on": "ubuntu-latest", "steps": [{"run": "make fixtures"}, {"run": "pytest"}]}}
    stated = {"root": ".", "runner": "pytest", "argv": ["pytest"], "declared_in": "pyproject.toml#pytest"}
    project = write(tmp_path / "shop", {".github/workflows/ci.yml": json.dumps({"on": "push", "jobs": jobs})})
    facts, _ = read(tools, project, tests=[stated])
    assert [step["run"] for step in facts["ci_steps"] if "run" in step] == ["make fixtures"]
    [step] = [step for step in facts["ci_steps"] if step.get("test")]
    assert step["declared_in"].endswith("#jobs.full.steps.1")


@pytest.mark.parametrize("folder", ["${{ matrix.package }}", "/opt/x"])
def test_a_command_written_out_in_a_folder_daodan_cannot_tell_leaves_the_suite_to_the_matrix_job(tools, tmp_path, folder):
    jobs = {"full": job_of("make fixtures", "pytest --shard=${{ matrix.v }}", v=[1, 2]),
            "packages": {**job_of("make seed", "pytest", package=["a", "b"]),
                         "defaults": {"run": {"working-directory": folder}}}}
    stated = {"root": ".", "runner": "pytest", "argv": ["pytest"], "declared_in": "pyproject.toml#pytest"}
    project = write(tmp_path / "shop", {".github/workflows/ci.yml": json.dumps({"on": "push", "jobs": jobs})})
    facts, _ = read(tools, project, tests=[stated])
    assert "make fixtures" in [step.get("run") for step in facts["ci_steps"]]


def test_an_install_before_a_matrix_step_and_a_literal_one_of_the_same_job_is_said_once(tools, tmp_path):
    jobs = {"tests": {**job_of("make", "sudo apt-get install -y libpq-dev", "pytest -n ${{ matrix.n }}",
                               "pytest tests/b.py", n=[1, 2]), "runs-on": "ubuntu-22.04"}}
    stated = {"root": ".", "runner": "pytest", "argv": ["pytest"], "declared_in": "pyproject.toml#pytest"}
    project = write(tmp_path / "shop", {".github/workflows/ci.yml": json.dumps({"on": "push", "jobs": jobs})})
    facts, gaps = read(tools, project, tests=[stated])
    causes = [step["cause"] for step in facts["ci_steps"] if "libpq-dev" in step.get("cause", "")]
    assert len(causes) == 1 and not [gap for gap in gaps if "ubuntu-22.04" in str(gap)]


def test_the_project_s_yaml_cannot_write_the_evaluator_s_marks(tools, tmp_path):
    job = {"runs-on": "docker", "daodanUbuntu": True,
           "steps": [{"run": "make ${{ inputs.goal }}", "daodanRuns": ["pytest"], "daodanUbuntu": True}]}
    verdict, [step] = verdicts(tools, tmp_path, job)
    assert verdict is None and step["daodanUbuntu"] is None and "daodanRuns" not in step


# ------------------------------------------------------------------------------------------- what is not a workflow

@pytest.mark.parametrize("rel", [FORGEJO, GITEA, ".forgejo/workflows/release.yaml", ".gitea/workflows/ci.yml"])
def test_a_workflow_in_its_folder_is_read_and_never_reported_unread(rel):
    assert renovate.ci_file(rel) and renovate.is_workflow(rel)
    assert not renovate.unread_ci_file(rel) and renovate.matching_ci_managers(rel) == []


@pytest.mark.parametrize("rel,unread", [
    (".forgejo/actions/my-action/action.yml", False), (".gitea/actions/build/action.yaml", False),
    (".gitea/ISSUE_TEMPLATE/bug.yml", False), (".forgejo/workflows/action.yml.bak", False),
    (".gitea/workflows/README.md", False), (".github/workflows/lib/reuse.yml", False),
    (".forgejo/workflows/lib/reuse.yml", True), (".gitea/workflows/nightly/ci.yaml", True),
    ("services/api/.forgejo/workflows/ci.yml", True), ("services/api/.gitea/workflows/ci.yml", True),
])
def test_actions_templates_and_nested_folders_are_not_workflows(rel, unread):
    """A folder in a service of the repository is reported as unread, like GitHub's. So is a subfolder of the root one,
    whose workflows Forgejo and Gitea run (`ListEntriesRecursiveFast`) and Daodan does not read."""
    assert not renovate.ci_file(rel) and renovate.unread_ci_file(rel) is unread


def test_an_unread_ci_is_still_reported_once_beside_the_workflows_read(tools, tmp_path):
    files = {FORGEJO: BOOKSTACK, GITEA: GITEA_CI, ".woodpecker.yml": "steps: []\n", "Jenkinsfile": "pipeline {}\n",
             "services/api/.forgejo/workflows/ci.yml": GITEA_CI, ".gitea/ISSUE_TEMPLATE/bug.yml": "name: Bug\n",
             ".forgejo/actions/my-action/action.yml": "runs:\n  using: composite\n  steps: []\n"}
    _, gaps = read(tools, write(tmp_path / "shop", files))
    assert sorted(gap["path"] for gap in gaps if gap["kind"] == "ci_not_read") == [
        ".woodpecker.yml", "Jenkinsfile", "services/api/.forgejo/workflows/ci.yml"]


@pytest.mark.parametrize("link", [".forgejo", ".gitea", ".forgejo/workflows", ".gitea/workflows",
                                  ".forgejo/workflows/ci.yml", ".gitea/workflows/ci.yml"])
def test_no_workflow_is_read_through_a_link(tools, tmp_path, link):
    """A checkout can hold a link to a folder of the host: neither the check on the host nor the command in the
    container follows it."""
    outside = write(tmp_path / "outside", {"workflows/ci.yml": GITEA_CI, "ci.yml": GITEA_CI})
    project = write(tmp_path / "shop", {"README.md": "# Shop\n"})
    (project / link).parent.mkdir(parents=True, exist_ok=True)
    source = outside / "ci.yml" if link.endswith(".yml") else outside / "workflows" if "/" in link else outside
    (project / link).symlink_to(source, target_is_directory=source.is_dir())
    said = answer(tools, project)
    assert (said["returncode"], said["stdout"]) == (0, "")
    with context(project) as ctx:
        assert len(renovate.commands(ctx)) == 1  # Renovate's own, without the workflow reader


def test_a_workflow_yaml_does_not_parse_is_a_gap_and_the_others_are_read(tools, tmp_path):
    facts, gaps = read(tools, write(tmp_path / "shop", {
        ".forgejo/workflows/bad.yml": "on: push\njobs: [unclosed\n", GITEA: GITEA_CI, "go.mod": "module shop\n"}))
    [gap] = [gap for gap in gaps if gap["kind"] == "model_failed"]
    assert gap["path"] == ".forgejo/workflows/bad.yml" and "does not read it" in gap["detail"]
    assert {job["declared_in"].partition("#")[0] for job in facts["ci_jobs"]} == {GITEA}


def test_a_reader_that_fails_has_its_gap_on_the_folder_of_the_workflows(tmp_path):
    with context(write(tmp_path / "shop", {GITEA: GITEA_CI})) as ctx:
        commands = renovate.commands(ctx)
        assert commands[1]["env"] == {"DAODAN_WORKFLOW": preparation.IN}
        out = renovate.read(ctx, commands, [{"returncode": 0, "stdout": REPORT, "stderr": ""},
                                            {"returncode": 1, "stdout": "", "stderr": "node: not found"}])
    [gap] = [gap for gap in out["gaps"] if gap["kind"] == "model_failed"]
    assert gap["path"] == ".gitea/workflows"
    gap = {**gap, "source": premap.label(renovate)}
    assert gap in flow_entries.from_premap({"declared_entries": [], "gaps": [gap]}, None)[1]


# ------------------------------------------------------------------------------------------------ nothing runs

def test_no_command_of_a_workflow_runs_while_daodan_reads_it(tools, tmp_path):
    """Each `run:` and each place a shell could read leaves a mark if it runs: on the host, and in the command the
    container runs to read the files."""
    mark = tmp_path / "PWNED"
    trap = f"touch {mark}"
    doc = {"name": f"$({trap})", "on": "push", "env": {"X": f"`{trap}`"}, "jobs": {
        "t": {"runs-on": "ubuntu-latest", "strategy": {"matrix": {"v": [f"; {trap} ;", f"$({trap})"]}},
              "steps": [{"run": trap}, {"run": f"{trap} && pytest"}, {"run": "pytest ${{ matrix.v }}"},
                        {"uses": f"https://example.org/$({trap})/action@v1"}, {"run": trap, "shell": f"{trap} {{0}}"}]}}}
    project = write(tmp_path / "shop", {
        FORGEJO: json.dumps(doc), GITEA: json.dumps(doc), f".gitea/workflows/$(touch {mark.name}).yml": json.dumps(doc),
        "conftest.py": f"open({str(mark)!r}, 'w')\n", "pyproject.toml": '[project]\nname = "shop"\nversion = "1"\n'})
    facts, _ = read(tools, project)
    assert len(facts["ci_jobs"]) == 3, "the three workflows were read"
    assert not mark.exists() and not (project / mark.name).exists()


# ------------------------------------------------------------------------------------- the rest that names a workflow

def test_an_action_s_address_on_github_is_its_short_name_in_the_inventory(tmp_path):
    """Stack Analyzer states `o/r` and Renovate the address: one package. Another host stays in the name."""
    names = ["https://github.com/shivammathur/setup-php", "https://code.forgejo.org/actions/checkout",
             "https://bot:s3cret@git.example.org/o/r"]
    report = {"repositories": {"local": {"packageFiles": {"github-actions": [{"packageFile": FORGEJO, "deps": [
        {"depName": name, "packageName": "/".join(name.split("/")[3:]), "depType": "action", "currentValue": "v2"}
        for name in names]}]}}}}
    with context(write(tmp_path / "shop", {"README.md": "# Shop\n"})) as ctx:
        commands = renovate.commands(ctx)
        out = renovate.read(ctx, commands, [{"returncode": 0, "stdout": json.dumps(report), "stderr": ""}])
    assert [entry["name"] for entry in out["facts"]["packages"]] == [
        "shivammathur/setup-php", names[1], "https://git.example.org/o/r"]


def test_an_action_named_by_its_address_is_the_action_of_its_repository():
    for uses, action in (("https://code.forgejo.org/actions/checkout@v6", "actions/checkout"),
                         ("https://gitea.com/docker/build-push-action@v6", "docker/build-push-action"),
                         ("https://github.com/o/r/sub/path@v1", "o/r/sub/path"), ("actions/checkout@v4", "actions/checkout"),
                         ("./.forgejo/actions/x", "./.forgejo/actions/x"), ("docker://alpine:3", "docker://alpine:3"),
                         ("https://[bad/x@v1", "https://[bad/x")):
        assert renovate._action(uses) == action, uses
    step = renovate._step_fact("w#s", {"uses": "https://bot:s3cret@git.example.org/o/r@v1"}, ".", {}, None)
    assert "s3cret" not in step["cause"] and "git.example.org/o/r" in step["cause"]
    assert renovate._step_fact("w#s", {"uses": "https://code.forgejo.org/actions/checkout@v6"}, ".", {}, None) is None


@pytest.mark.parametrize("folder", renovate.WORKFLOW_FOLDERS)
def test_the_steps_the_toolchains_and_the_reviews_treat_the_three_folders_alike(folder):
    place = f"{folder}/ci.yml#jobs.t.steps.0"
    script = container.steps_script([{"declared_in": place, "run": "true", "cwd": "."}], 60, "t")
    assert "GITHUB_ENV" in script and "RUNNER_OS=Linux" in script
    own = {".forgejo": "FORGEJO_", ".gitea": "GITEA_"}
    assert {name for name in own.values() if f"export {name}ENV=" in script} == {
        name for dot, name in own.items() if folder.startswith(dot)}
    stated = [{"tool": "node", "version": "22", "declared_in": f"{folder}/ci.yml"}]
    assert preparation.base.nearest_toolchains(stated, "apps/web", {"node"}) == stated
    assert system_brief._runtime_name(f"{folder}/ci.yml")
    for signal in ("build-release", "operability"):
        assert review_roster.SIGNAL_PATHS[signal].search(f"{folder}/ci.yml")


def test_a_gitlab_line_gets_no_command_files():
    script = container.steps_script([{"declared_in": ".gitlab-ci.yml#t.script.0", "run": "true", "cwd": "."}], 60, "t")
    assert "GITHUB_ENV" not in script
