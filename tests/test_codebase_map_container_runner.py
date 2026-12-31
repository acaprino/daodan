"""The runner of the pre-map's model commands: what it hands Daodan's container runner, and what it answers.

`container.run_commands` is replaced by a recorder: the real run is the smoke at the end, on a real engine only
with DAODAN_PREMAP_SMOKE=1 (one project per tool, the engine left as it was found).
"""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import shutil
from unittest import mock

import pytest
from secret_formats import BY_NAME

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import entry_points  # noqa: E402
from daodan.core import premap, preparation  # noqa: E402
from daodan.core import container_runner  # noqa: E402
from daodan.core import snapshot  # noqa: E402


def manifest_of(tmp_path, files):
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return project, manifest


def write_both(manifest, sources, runner=None) -> dict:
    """What `premap.write` gave for a tuple of the pre-map's readers and of the sources of the entry points: the pre-map of the
    first, then the record of the entry points of the others on it, which is returned."""
    def entry(source):
        return source.__name__.startswith("daodan.core.entry_points.")
    stated = premap.write(manifest, sources=tuple(source for source in sources if not entry(source)))
    return entry_points.write(manifest, sources=tuple(source for source in sources if entry(source)),
                              runner=runner, stated=stated)


def bound(manifest, record) -> list[dict]:
    """The rows of the pre-map as the links bind them (`binder.bind`, as `flows.link_facts` calls it): the pre-map's rows are on
    the module with their `exports`, and the binder ties each to its function."""
    from daodan.core import binder
    from daodan.core import flows
    from daodan.core import semantic_store
    from daodan.core.snapshot_store import open_snapshot
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        return binder.bind(record.get("framework_entries", []), flows.Facts(store, db), semantic_store._Resolver(db))


def recorder(answers=None, state="done"):
    calls = []

    def run_commands(project, commands, **options):
        calls.append({"project": project, "commands": commands, **options})
        given = [{"returncode": 0, "stdout": "", "stderr": ""}] + (answers or [
            {"returncode": 0, "stdout": f"out {n}", "stderr": ""} for n in range(len(commands) - 1)])
        return {"state": state, "root": "/work", "results": given, "cause": "no engine", "remedy": "start one"}
    return calls, run_commands


def command(tool, phase="execute", **fields):
    return {"tool": tool, "argv": [tool, "x"], "cwd": ".", "env": {"A": "1"}, "phase": phase, **fields}


ASKING = ("github.com", "codeload.github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com",
          "dotnetcli.azureedge.net", "playwright.azureedge.net", "storage.googleapis.com", "aka.ms", "cache-redirector.jetbrains.com", "d2xrhe97vsfxuc.cloudfront.net",
          "scala.jfrog.io")  # the fixed hosts of the tools that ask (T0.C.1): the runs below take them as approved


@pytest.fixture
def undecided():
    """A test that asks for this fixture leaves those hosts undecided."""


@pytest.fixture(autouse=True)
def approved(request, monkeypatch):
    if "undecided" in request.fixturenames:
        return
    decide = egress.decide
    monkeypatch.setattr(egress, "decide", lambda host, project, state, session=None: "allow" if host in ASKING
                        else decide(host, project, state, session))


@pytest.fixture
def no_download(monkeypatch):
    monkeypatch.setattr(container_runner, "fetched", lambda url, sha, name: Path("/host") / name)


def test_one_container_run_per_source_with_its_setup_first_and_its_answers_back(tmp_path, no_download):
    project, manifest = manifest_of(tmp_path, {"go.mod": "module m\n"})
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        answers = container_runner.runner(manifest)([command("go", "prepare"), command("go")])
    [call] = calls
    assert call["project"] == project and call["image"] == container_runner.IMAGE
    first, *rest = call["commands"]
    assert first["phase"] == "prepare" and "latest go" in first["argv"][-1]
    assert [c["argv"] for c in rest] == [["go", "x"], ["go", "x"]]
    assert first["env"]["TAR_OPTIONS"] == "--no-same-owner"
    assert all("TAR_OPTIONS" not in c["env"] for c in rest)
    assert rest[0]["env"]["A"] == "1" and rest[0]["env"]["PATH"].startswith(container_runner.T)
    assert call["env"] == container_runner.ENV  # separate lifecycle phases use the same tool paths
    assert call["inputs"]() == {f"{container_runner.IN}/mise": Path("/host/mise")}
    assert set(call["registries"]) == set(container.REGISTRIES) | set(preparation.MISE_OWN + preparation.MISE_HOSTS["go"])
    assert call["out_dir"] == manifest.parent / "premap-runs" / "go"
    assert answers == [{"returncode": 0, "stdout": "out 0", "stderr": "", "root": "/work"},
                       {"returncode": 0, "stdout": "out 1", "stderr": "", "root": "/work"}]


def test_what_the_copy_of_the_project_left_out_rides_on_the_first_answer(tmp_path, no_download):
    """A link Git tracks to outside the project stays out of the copy (`container.copy_perimeter`): a gap of the
    run, as the preparation's are."""
    left = {"kind": "link_outside", "path": "x.go", "target": "../y.go", "detail": "x.go links outside"}
    _, manifest = manifest_of(tmp_path, {"go.mod": "module m\n"})
    _calls, fake = recorder()
    with mock.patch.object(container, "run_commands", lambda *given, **options: {**fake(*given, **options),
                                                                                  "gaps": [left]}):
        answers = container_runner.runner(manifest)([command("go", "prepare")])
    assert answers[0]["gaps"] == [left]


def test_a_setup_that_installs_from_a_registry_runs_in_the_preparation(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"tsconfig.json": "{}\n"})
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        container_runner.runner(manifest)([command("tsc")])
    first = calls[0]["commands"][0]
    assert first["phase"] == "prepare" and f"typescript@{premap.tsc.VERSION}" in first["argv"][-1]
    assert calls[0]["commands"][1]["phase"] == "execute"


SVELTEKIT = {"package.json": '{"name": "notes", "devDependencies": {"@sveltejs/kit": "^2.7.0"}}\n',
             "tsconfig.json": '{"extends": "./.svelte-kit/tsconfig.json"}\n', "src/lib/index.ts": "export {};\n",
             "docs/package.json": '{"name": "docs", "packageManager": "yarn@4.5.0"}\n', "docs/yarn.lock": "\n"}


def test_tsc_reads_the_tsconfigs_after_the_packages_are_restored_with_what_their_install_generates(tmp_path,
                                                                                                    no_download):
    """A tsconfig extends a file of an installed package, or one a framework generates when the packages are
    installed (SvelteKit's `.svelte-kit/tsconfig.json`): the setup restores each package folder of the snapshot the
    project's own way, its lifecycle scripts after with no network, before any `tsc --showConfig`; the commands stay TypeScript's own."""
    from daodan.core import preparation
    from daodan.core.snapshot_store import open_snapshot
    project, manifest = manifest_of(tmp_path, SVELTEKIT)
    with open_snapshot(manifest) as store:
        asked = premap.tsc.commands(premap.Context(manifest, store))
    assert [c["argv"] for c in asked] == [["tsc", "--showConfig", "-p", "tsconfig.json"],
                                          [*premap.tsc.BASES, "tsconfig.json"]]
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        container_runner.runner(manifest)(asked)
    first, *rest = calls[0]["commands"]
    assert [c["argv"] for c in rest] == [c["argv"] for c in asked] and rest[0]["phase"] == "execute"
    setup = first["argv"][-1]
    plan = preparation.node_prepare(["package.json", "docs/package.json", "docs/yarn.lock"],
                                    lambda rel: (project / rel).read_text(encoding="utf-8"), runtime_roots=())
    assert plan["restores"] == {"npm": ["."], "yarn": ["docs"]}
    assert first["phase"] == "prepare" and first["cwd"] == "."
    assert setup.index(f"typescript@{premap.tsc.VERSION}") < setup.index(f"( {plan['lines'][0]} )") < setup.index(
        f"( {plan['lines'][1]} )")
    assert "npm install --ignore-scripts" in plan["lines"][0]  # the lifecycle scripts after, with no network
    assert calls[0]["generate"] == "\n".join(plan["generate"])
    assert set(calls[0]["registries"]) == set(container.REGISTRIES) | set(preparation.MISE_OWN + preparation.MISE_HOSTS["node"]) | {"repo.yarnpkg.com"}
    assert "repo.yarnpkg.com" in calls[0]["registries"]
    assert calls[0]["memory"] == 3 * 2**30


FIXTURE = ROOT / "tests/fixtures/benchmarks/project-model/fixtures/js-sveltekit"


def test_a_package_with_only_its_manifest_is_installed_by_npm_with_its_lifecycle_scripts(tmp_path, no_download):
    """js-sveltekit: a package.json with devDependencies, no lockfile, no `packageManager`. npm, the default
    manager, resolves and installs there without the lifecycle scripts, on the proxy's network; `npm rebuild` then
    runs them with no network (SvelteKit's writes the tsconfig the project's extends) before tsc reads it."""
    from daodan.core import preparation
    from daodan.core.snapshot_store import open_snapshot
    files = {path.relative_to(FIXTURE).as_posix(): path.read_text(encoding="utf-8")
             for path in sorted(FIXTURE.rglob("*")) if path.is_file() and path.name != "expected.json"}
    assert "package.json" in files and not {"package-lock.json", "yarn.lock", "pnpm-lock.yaml"} & set(files)
    _, manifest = manifest_of(tmp_path, files)
    with open_snapshot(manifest) as store:
        asked = premap.tsc.commands(premap.Context(manifest, store))
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        answer, *_ = container_runner.runner(manifest)(asked)
    first = calls[0]["commands"][0]
    plan = preparation.node_prepare(files, files.get, runtime_roots=())
    line, = plan["lines"]
    assert "npm install --ignore-scripts --no-audit --no-fund" in line and "timeout" not in line
    assert f"( {line} )" in first["argv"][-1] and first["phase"] == "prepare"
    assert calls[0]["generate"] == plan["generate"][0]
    assert "timeout 600 sh -c" in calls[0]["generate"] and "npm rebuild" in calls[0]["generate"]
    assert "gaps" not in answer


def test_each_nested_app_with_its_own_lockfile_is_restored_beside_the_root_and_no_gap_is_left(tmp_path, no_download):
    """A root and independent apps below, each with its own package.json and package-lock.json, no workspaces."""
    from daodan.core import preparation
    apps = ("admin-app", "landing-app")
    files = {"package.json": '{"name": "root", "dependencies": {"ms": "2.1.3"}}\n',
             "package-lock.json": '{"lockfileVersion": 3, "packages": {}}\n', "tsconfig.json": "{}\n"}
    for app in apps:
        files[f"{app}/package.json"] = '{"name": "' + app + '", "dependencies": {"ms": "2.1.3"}}\n'
        files[f"{app}/package-lock.json"] = '{"lockfileVersion": 3, "packages": {}}\n'
    _, manifest = manifest_of(tmp_path, files)
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        [answer] = container_runner.runner(manifest)([command("tsc")])
    plan = preparation.node_prepare(files, files.get, runtime_roots=())
    assert plan["restores"]["npm"] == [".", *apps]
    assert all(f"( {line} )" in calls[0]["commands"][0]["argv"][-1] for line in plan["lines"])
    assert "gaps" not in answer


def test_a_folder_the_pre_map_refused_for_its_yarn_lock_is_not_restored(tmp_path, no_download):
    """The pre-map's `local_dependency_refused` gap of a `yarn.lock` entry outside the copy (`premap/mercury_yarn.py`),
    given as `refused`, keeps that folder's restore out of the setup; the other folder still restores."""
    from daodan.core import preparation
    files = {"tsconfig.json": "{}\n"}
    for app in ("ok", "out"):
        files[f"{app}/package.json"] = '{"name": "' + app + '", "dependencies": {"ms": "2.1.3"}}\n'
        files[f"{app}/yarn.lock"] = "# yarn lockfile v1\n"
    _, manifest = manifest_of(tmp_path, files)
    refused = [{"kind": "local_dependency_refused", "path": "out", "file": "out/yarn.lock",
                "entry": "y@file:../../outside/y", "detail": "outside", "source": "renovate@44.239.1"}]
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        [answer] = container_runner.runner(manifest)([command("tsc")], refused=refused)
    setup = calls[0]["commands"][0]["argv"][-1]
    plan = preparation.node_prepare(files, files.get, refused, runtime_roots=())
    assert plan["restores"] == {"yarn": ["ok"]}
    assert "corepack yarn install" in setup and plan["lines"][0] in setup and "'out'" not in setup
    assert "gaps" not in answer  # the refusal is the pre-map's gap, not said again


def test_the_pre_map_gives_a_runner_the_yarn_lock_refusals_of_the_sources_before(tmp_path):
    """`premap.derive` passes each runner that takes `refused` the `yarn.lock` refusals stated so far."""
    from daodan.core import preparation
    seen = []

    def runner(commands, toolchains=(), refused=()):
        seen.append((commands[0]["tool"], [gap["file"] for gap in refused]))
        if commands[0]["tool"] == "mercury":
            yarn = '{"ok/yarn.lock": {"descriptors": ["y@file:../../y"], "origins": []}}'
            return [{"returncode": 0, "stdout": yarn, "stderr": "", "root": "/work"}]
        return [{"returncode": 1, "stdout": "", "stderr": "no", "root": "/work"} for _ in commands]

    _, manifest = manifest_of(tmp_path, {"ok/package.json": '{"name": "ok"}\n', "ok/yarn.lock": "# yarn lockfile v1\n",
                                         "tsconfig.json": "{}\n"})
    record = premap.write(manifest, runner=runner)
    assert [gap["file"] for gap in preparation.refusals(record)] == ["ok/yarn.lock"]
    after = [files for tool, files in seen[[tool for tool, _ in seen].index("mercury") + 1:]]
    assert after and all(files == ["ok/yarn.lock"] for files in after)


def test_a_package_folder_no_restore_installs_is_a_gap_on_the_answers(tmp_path, no_download):
    """A package under the root's restore that its workspaces do not name declares dependencies nobody installs."""
    _, manifest = manifest_of(tmp_path, {
        "package.json": '{"name": "root", "workspaces": ["packages/*"]}\n', "tsconfig.json": "{}\n",
        "packages/ui/package.json": '{"name": "ui", "dependencies": {"ms": "2.1.3"}}\n',
        "tools/gen/package.json": '{"name": "gen", "dependencies": {"chalk": "5.3.0"}}\n',
        "tools/empty/package.json": '{"name": "empty"}\n'})
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        [answer] = container_runner.runner(manifest)([command("tsc")])
    assert answer["gaps"] == [{"kind": "restore_failed", "manager": "npm", "path": "tools/gen",
                               "detail": "its packages are not installed: no workspace above names this folder"}]


def test_a_restore_or_a_generation_that_fails_before_tsc_is_a_gap_on_the_answers(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, SVELTEKIT)
    setup = {"returncode": 0, "stdout": "", "stderr": (
        "DAODAN-GENERATE-FAILED npm .\nnpm error command sh -c node postinstall.js\nDAODAN-GENERATE-END\n"
        "DAODAN-RESTORE-FAILED yarn docs\nYN0001: Error: no lockfile entry\nDAODAN-RESTORE-END\n")}
    calls, fake = recorder()

    def run_commands(project, commands, **options):
        result = fake(project, commands, **options)
        result["results"][0] = setup
        return result

    with mock.patch.object(container, "run_commands", run_commands):
        [answer] = container_runner.runner(manifest)([command("tsc")])
    assert [(g["kind"], g["manager"], g["path"]) for g in answer["gaps"]] == [
        ("restore_failed", "yarn", "docs"), ("generation_failed", "npm", ".")]
    assert answer["returncode"] == 0  # the tsconfigs are still read


def test_only_tsc_restores_the_packages_before_its_commands(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, SVELTEKIT)
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        container_runner.runner(manifest)([command("npm")])
    setup = calls[0]["commands"][0]["argv"][-1]
    assert "npm install" not in setup and "npm ci" not in setup and "latest node" in setup


def test_bazel_reaches_its_own_hosts_beside_the_registries_and_no_other_tool_does(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"MODULE.bazel": "module(name = 'x')\n"})
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        container_runner.runner(manifest)([command("bazel", "prepare")])
        container_runner.runner(manifest)([command("cmake")])
    bazel_run, cmake_run = calls
    assert set(bazel_run["registries"]) == set(container.REGISTRIES) | set(preparation.MISE_OWN) | {
        "github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com", "codeload.github.com"}
    assert {"bcr.bazel.build", "mirror.bazel.build"} <= set(container.REGISTRIES)
    assert set(cmake_run["registries"]) == set(container.REGISTRIES) | set(preparation.MISE_OWN)
    assert cmake_run["commands"][0]["phase"] == "prepare" and "latest cmake" in cmake_run["commands"][0]["argv"][-1]


def test_without_an_engine_the_source_states_nothing_and_its_gap_says_why(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"Cargo.toml": "[package]\nname = 'a'\nversion = '0.1.0'\n"})
    _, fake = recorder(state="gap")
    with mock.patch.object(container, "run_commands", fake):
        record = premap.write(manifest, sources=(premap.cargo,), runner=container_runner.runner(manifest))
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_not_run"]
    assert "no engine" in json.dumps(gap) and not record["units"]


def test_a_failed_setup_fails_the_source(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"go.mod": "module m\n"})
    _, fake = recorder(answers=[])
    with mock.patch.object(container, "run_commands", lambda *a, **k: {
            **fake(*a, **k), "results": [{"returncode": 2, "stdout": "", "stderr": "tar: go.tar.gz: not found"}, {}]}):
        with pytest.raises(RuntimeError, match="not found"):
            container_runner.runner(manifest)([command("go")])


@pytest.mark.parametrize("at", (0, 20))  # a cut that falls between two tokens in one falls in a token in the other
@pytest.mark.parametrize("code, printed", [
    (2, "{}"), (0, "DAODAN-RESTORE-FAILED npm .\n{}\nDAODAN-RESTORE-END\n"), (0, "DAODAN-MISSING rust@1.99.9 {}\n")])
def test_a_secret_in_what_the_setup_says_is_masked_before_a_gap_shortens_it(tmp_path, no_download, code, printed, at):
    _, manifest = manifest_of(tmp_path, {"Cargo.toml": "[package]\nname = 'a'\nversion = '0.1.0'\n"})
    token = BY_NAME["github-classic-pat"].value("setup")
    setup = {"returncode": code, "stdout": "", "stderr": printed.format(f"{'x' * at}{f' {token}' * 40} {'y' * at}")}
    _, fake = recorder()
    with mock.patch.object(container, "run_commands", lambda *given, **options: {
            **(result := fake(*given, **options)), "results": [setup, *result["results"][1:]]}):
        record = premap.write(manifest, sources=(premap.cargo,), runner=container_runner.runner(manifest))
    kept = json.dumps([record["gaps"], record["sources"]])
    assert "*" * len(token) in kept and token[:4] not in kept and token[-4:] not in kept


def test_installed_packages_use_the_restore_in_kiri(tmp_path, no_download):
    project, manifest = manifest_of(tmp_path, {
        "package.json": json.dumps({"name": "demo", "dependencies": {"lib-ciao": "latest"},
                                    "scripts": {"prepare": "touch executed"}})})
    sources = (premap.npm_lock, premap.npm_installed)
    offline = premap.write(manifest, sources=sources)
    assert not offline.get("node_installations")
    assert any(g["kind"] == "model_not_run" for g in offline["gaps"])
    tree = {"root": ".", "installed": [{"name": "lib-ciao", "version": "20.1.7", "direct": True,
                                        "tag": "latest", "available": "20.1.8", "location": "node_modules/lib-ciao"}]}
    calls, fake = recorder([{"returncode": 0, "stdout": json.dumps([tree]), "stderr": ""}])
    with mock.patch.object(container, "run_commands", fake):
        record = premap.write(manifest, sources=sources, runner=container_runner.runner(manifest))
    setup, probe = calls[0]["commands"]
    assert "npm install --ignore-scripts" in setup["argv"][-1]
    assert probe["tool"] == "npm-installed" and probe["argv"][1].endswith("/npm_installed.cjs")
    assert record["node_installations"][0]["installed"] == tree["installed"]
    assert not (project / "executed").exists()


def test_every_model_source_of_the_premap_has_a_setup():
    tools = {"go": premap.go, "zig": premap.zig, "clojure": premap.clojure, "cargo": premap.cargo,
             "uv": premap.uv, "poetry": premap.poetry, "uv-pip": premap.uv_pip, "tox": premap.tox, "tsc": premap.tsc, "npm": premap.npm,
             "npm-installed": premap.npm_installed, "nx": premap.nx, "lerna": premap.lerna, "turbo": premap.turbo,
             "renovate": premap.renovate, "compose": premap.compose, "profiles": premap.profiles,
             "angular-workspace": premap.angular_workspace,
             "daodan-dockerfile": premap.dockerfile, "cmake": premap.cmake, "meson": premap.meson,
             "bazel": premap.bazel, "make": premap.make, "autotools-model": premap.autotools.MODEL, "ant": premap.ant, "gradle": premap.gradle, "maven": premap.maven,
             "sbt": premap.sbt, "dotnet": premap.dotnet, "noir": entry_points.noir, "next": entry_points.nextjs,
             "react-router": entry_points.react_router, "nuxt": entry_points.nuxt, "sveltekit": entry_points.sveltekit, "angular": entry_points.angular, "astro": entry_points.astro}
    tools.update({source.NAME: source for source in premap.task_commands.SOURCES})
    mercury = {premap.mercury_ci, premap.mercury_yarn}
    assert "mercury" in container_runner.TOOLS
    assert {s for s in (*premap.SOURCES, *entry_points.SOURCES) if hasattr(s, "commands")} == set(tools.values()) | mercury
    assert set(tools) <= set(container_runner.TOOLS)


# ------------------------------------------------- smoke, on a real engine

SMOKE = os.environ.get("DAODAN_PREMAP_SMOKE") == "1"
CORPUS = ROOT / "tests/fixtures/benchmarks/project-model/fixtures"
CASES = {  # tool -> (corpus fixture, or the folder of one, the source), one project each
    "noir": ("js-nextjs", entry_points.noir),
    "next": (ROOT / "tests/fixtures/benchmarks/system-map/real-paths/next-shop", entry_points.nextjs),  # every version: test_next_versions.py
    "react-router": (ROOT / "tests/fixtures/benchmarks/react-router-routes/fixture/framework", entry_points.react_router),
    "nuxt": (ROOT / "tests/fixtures/benchmarks/nuxt-routes/fixture/nuxt3", entry_points.nuxt),
    "go": ("sys-go-buildtags", premap.go), "cargo": ("sys-rust-features", premap.cargo),
    "uv": ("py-uv-workspace", premap.uv), "tsc": ("js-vite-react-ts", premap.tsc),
    "npm-installed": ("js-npm-single", premap.npm_installed),
    "npm": ("js-npm-workspaces", premap.npm), "renovate": ("js-npm-single", premap.renovate),
    "cmake": ("sys-cmake-targets", premap.cmake),
    "meson": ("sys-meson", premap.meson), "bazel": ("sys-bazel", premap.bazel),
    "make": ("sys-make-plain", premap.make), "gradle": ("jvm-gradle-groovy-wrapper", premap.gradle),
    "maven": ("jvm-maven-multi-bom-profile", premap.maven), "sbt": ("jvm-sbt-two-subprojects", premap.sbt),
    "dotnet": ("mix-dotnet-central", premap.dotnet)}
FIRST = {"dotnet": (premap.renovate,)}  # global.json pins the SDK: Renovate reads it, the preparation installs it


@pytest.mark.skipif(not SMOKE, reason="set DAODAN_PREMAP_SMOKE=1 to run each source in a real container")
@pytest.mark.parametrize("tool", sorted(CASES))
def test_smoke_each_tool_runs_in_the_container_and_states_its_facts(tmp_path, tool, request):
    name, source = CASES[tool]
    sources = (*FIRST.get(tool, ()), source)  # what states the toolchain the tool runs on, then the tool
    found = container.find_engine()
    request.addfinalizer(found.stop)  # ended once, after the check of what the engine still holds
    engine = found._replace(stop=lambda: None)  # a run ends the engine it is handed: here every run shares this one
    held = lambda: (container.cli(engine, "ps", "-a", "-q").stdout, container.cli(engine, "volume", "ls", "-q").stdout)  # noqa: E731
    before = held()
    project = tmp_path / "proj"
    shutil.copytree(CORPUS / name, project, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    writer = entry_points if source in entry_points.SOURCES else premap  # Noir and the frameworks write their own record
    if writer is entry_points:
        premap.write(manifest)
    record = writer.write(manifest, sources=sources, runner=container_runner.runner(manifest, engine=engine))
    print(json.dumps({"tool": tool, "sources": record["sources"], "units": len(record.get("units", ())),
                      "gaps": record["gaps"][:5]}, indent=1)[:3000])
    assert [s["state"] for s in record["sources"]] == ["ran"] * len(sources), record["sources"]
    assert not [g for g in record["gaps"] if g["kind"] in ("source_failed", "model_failed")]
    if tool == "npm-installed":
        [tree] = record["node_installations"]
        assert {(p["name"], p["version"]) for p in tree["installed"]} == {("lodash", "4.17.21"), ("ms", "2.1.3")}
        from daodan.security import catalog, scan
        cache = tmp_path / "test" / "catalog.sqlite"
        advisory = {"id": "MAL-synthetic", "source": "MAL", "versions": ["2.1.3"], "modified": "2026-01-01",
                    "aliases": [], "ranges": []}
        with catalog.writer(cache) as db, db:
            count = catalog.replace(db, "npm", [("ms", advisory)])
            catalog.record(db, "npm", None, 1, 1, count)
        report = scan.report(cache, {"modules": []}, record)
        assert report["checked"] == 2
        [finding] = report["findings"]
        assert finding["id"] == "MAL-synthetic" and finding["evidence"][0]["kind"] == "installed"
    if tool == "noir":
        assert any(r["method"] == "GET" and r["path"] == "/api/health" for r in entry_points.noir.recorded(manifest))
    if tool == "next":
        assert {(r["path"], r["site"]) for r in record["framework_entries"]} >= {
            ("/api/pay", "app/api/pay/route.ts"), ("/checkout", "app/checkout/page.tsx")}
    if tool == "react-router":  # a row is the route's module; the links bind its exports (`binder`)
        assert {(r["path"], r["site"]) for r in record["framework_entries"]} >= {
            ("/api/pay", "app/routes/api/pay.ts"), ("/checkout", "app/routes/shop/checkout.tsx")}
    if tool == "nuxt":
        assert {(r["path"], r.get("method"), r["site"].split(":")[0]) for r in record["framework_entries"]} >= {
            ("/api/hello", "GET", "server/api/hello.get.ts"), ("/api/users", "POST", "server/api/users/index.post.ts")}
    assert held() == before


def test_the_stated_toolchains_are_installed_by_mise_at_their_version_and_the_rest_are_gaps():
    from daodan.core import preparation
    plan = preparation.toolchains([{"tool": "node", "version": "20.11.0"}, {"tool": "go", "version": "1.22"},
                                   {"tool": "node", "version": ">=20"}, {"tool": "fortran", "version": "2018"}])
    assert plan["files"] == [preparation.MISE]
    installs = [line for line in plan["lines"] if " install " in line]
    assert [line.split(" install ")[1].split(" ")[0] for line in installs] == ["go@1.22", "node@20.11.0"]
    assert all("DAODAN-MISSING" in line for line in installs)  # a failed install leaves the run going
    assert {"nodejs.org", "go.dev", "mise-versions.jdx.dev"} <= set(plan["hosts"])
    assert [(g["tool"], g["version"]) for g in plan["gaps"]] == [("fortran", "2018")]  # the range beside 20.11.0: none
    assert preparation.toolchains([]) == {"files": [], "lines": [], "hosts": (), "gaps": []}


def test_the_go_lines_are_minimums_and_the_highest_builds_every_module():
    """chi states go 1.24 in go.mod, 1.22 and 1.16 in two example modules. A go line is the least Go its
    module or workspace needs, a toolchain line (goV) the toolchain it prefers, and the go command runs its own
    toolchain when that is at least as new as both, else the newer one they name (go.dev/doc/toolchain): the
    highest of them builds every module, and a version a file pins runs only when it is newer still. sys-go-toolchain
    pins 1.22.5 in .tool-versions, its go.mod says go 1.23.4 and toolchain go1.24.1: Go itself runs 1.24.1. Any other
    statement keeps one version per tool per run."""
    from daodan.core import preparation

    def chosen(stated):
        plan = preparation.toolchains(stated)
        return ([line.split(" install ")[1].split(" ")[0] for line in plan["lines"] if " install " in line],
                [(g["tool"], g["version"], g["path"], g["detail"]) for g in plan["gaps"]])

    assert chosen([{"tool": "go", "version": "1.22", "declared_in": "_examples/rest/go.mod"},
                   {"tool": "go", "version": "1.16", "declared_in": "_examples/versions/go.mod"},
                   {"tool": "go", "version": "1.24", "declared_in": "go.mod"}]) == (["go@1.24"], [])
    assert chosen([{"tool": "go", "version": "1.22.5", "declared_in": ".tool-versions"},
                   {"tool": "go", "version": "1.23.4", "declared_in": "go.mod#go"},
                   {"tool": "go", "version": "go1.24.1", "declared_in": "go.mod#toolchain"}]) == (["go@1.24.1"], [])
    assert chosen([{"tool": "go", "version": "1.25.0", "declared_in": ".go-version"},
                   {"tool": "go", "version": "1.24", "declared_in": "tools/go.work"}]) == (["go@1.25.0"], [])
    assert chosen([{"tool": "go", "version": "1.22", "declared_in": "Dockerfile"},
                   {"tool": "go", "version": "1.23", "declared_in": ".go-version"},
                   {"tool": "go", "version": "1.24", "declared_in": "go.mod"},
                   {"tool": "node", "version": "20.11.0", "declared_in": ".nvmrc"},
                   {"tool": "node", "version": "22", "declared_in": "Dockerfile"}]) == (["go@1.24", "node@20.11.0"], [
        ("go", "1.23", ".go-version", "go 1.23: go 1.24 runs these commands: one version per tool per run"),
        ("node", "22", "Dockerfile", "node 22: node 20.11.0 runs these commands: one version per tool per run")])


@pytest.mark.parametrize(("version", "declared_in", "installed"), [
    ("1.22.4", ".go-version", "1.22.4"),
    ("1.16", "go.mod", None),
    ("go1.22.4", "go.work", None),
    ("99.1.0", "go.mod", "99.1.0"),
])
def test_the_runner_prepares_the_go_toolchain(tmp_path, no_download, version, declared_in, installed):
    _, manifest = manifest_of(tmp_path, {"go.mod": "module m\n"})
    stated = [{"tool": "go", "version": version, "declared_in": declared_in}]
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        container_runner.runner(manifest, toolchains=stated)([command("go")])
    [call] = calls
    first, inputs = call["commands"][0], call["inputs"]()
    assert (f"{container_runner.IN}/go.tar.gz" in inputs) == (not installed)
    if installed:
        assert first["phase"] == "prepare" and f"install go@{installed}" in first["argv"][-1]
        assert "go.dev" in call["registries"] and f"{container_runner.IN}/mise" in inputs
    else:
        assert first["phase"] == "execute" and "install go@" not in first["argv"][-1]
        assert call["registries"] == container.REGISTRIES and f"{container_runner.IN}/mise" not in inputs


def test_only_the_toolchains_a_tool_runs_on_are_installed(tmp_path, no_download):
    """Go's commands get the project's Go, not its Node; the Node a tsc command runs on is the project's."""
    _, manifest = manifest_of(tmp_path, {"go.mod": "module m\n"})
    stated = [{"tool": "go", "version": "1.22.4"}, {"tool": "node", "version": "20.11.0"}]
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        run = container_runner.runner(manifest, toolchains=stated)
        run([command("go")])
        run([command("tsc", "prepare")])
    go_setup, tsc_setup = (c["commands"][0]["argv"][-1] for c in calls)
    assert "install go@1.22.4" in go_setup and "node@" not in go_setup
    assert "install node@20.11.0" in tsc_setup and "go@" not in tsc_setup


def test_uv_reads_the_lock_on_no_python_of_the_project(tmp_path, no_download):
    """`uv export --frozen` and `uv tree --frozen --universal` need no interpreter (measured on Modal, 28 November 2026:
    Bank of Anthos states Python 3.14, the image holds 3.12, both answer). The project's Python is not installed for
    them. The resolver needs its approved hosts for uv only."""
    from daodan.core import premap
    _, manifest = manifest_of(tmp_path, {"pyproject.toml": "[project]\nname = 'a'\n"})
    calls, fake = recorder()
    commands = [{"tool": "uv", "argv": argv, "cwd": ".", "env": premap.uv.ENV, "phase": "execute"}
                for argv in (premap.uv.EXPORT, premap.uv.TREE)]
    with mock.patch.object(container, "run_commands", fake):
        answers = container_runner.runner(manifest, toolchains=[{"tool": "python", "version": "3.14.7"}])(commands)
    [call] = calls
    assert "--universal" in premap.uv.TREE and len(answers) == 2
    command = call["commands"][0]
    assert "python@" not in command["argv"][-1] and command["phase"] == "prepare"
    assert "latest uv" in command["argv"][-1] and "github.com" in call["registries"]


def test_a_toolchain_the_preparation_could_not_install_is_a_gap_on_the_answers(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"go.mod": "module m\n"})
    setup = {"returncode": 0, "stdout": "", "stderr": "mise ERROR no such version\nDAODAN-MISSING go@1.99.9\n"}
    calls, fake = recorder()

    def run_commands(project, commands, **options):
        result = fake(project, commands, **options)
        result["results"][0] = setup
        return result

    with mock.patch.object(container, "run_commands", run_commands):
        answers = container_runner.runner(manifest, toolchains=[{"tool": "go", "version": "1.99.9"}])(
            [command("go"), command("go")])
    gaps = [g for a in answers for g in a.get("gaps", ())]
    assert [(g["kind"], g["tool"], g["version"]) for g in gaps] == [("toolchain_unavailable", "go", "1.99.9")]
    assert "1.99.9" in gaps[0]["detail"]


def test_the_log_of_the_preparation_and_the_setup_are_read_as_one_log(tmp_path, no_download):
    """A toolchain the log of the preparation (`prepare.log`) and the setup's stderr both say is one gap."""
    _, manifest = manifest_of(tmp_path, {"go.mod": "module m\n"})
    log = tmp_path / "run" / "prepare.log"
    log.parent.mkdir()
    log.write_text("DAODAN-MISSING go@1.99.9 no such version\n", encoding="utf-8")
    setup = {"returncode": 0, "stdout": "", "stderr": "DAODAN-MISSING go@1.99.9\n"}
    calls, fake = recorder()

    def run_commands(project, commands, **options):
        result = fake(project, commands, **options)
        result["results"][0] = setup
        return {**result, "record": str(log.parent / container.RECORD_NAME)}

    with mock.patch.object(container, "run_commands", run_commands):
        answers = container_runner.runner(manifest, toolchains=[{"tool": "go", "version": "1.99.9"}])([command("go")])
    gaps = [g for a in answers for g in a.get("gaps", ())]
    assert [(g["kind"], g["tool"], g["version"]) for g in gaps] == [("toolchain_unavailable", "go", "1.99.9")]
    assert gaps[0]["detail"] == "go 1.99.9: no such version"


def test_a_stated_version_that_is_a_range_is_a_gap_and_the_run_goes_on(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"Cargo.toml": "[package]\nname = 'm'\n"})
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        answers = container_runner.runner(manifest, toolchains=[{"tool": "rust", "version": ">=1.80"}])(
            [command("cargo")])
    assert "mise" not in calls[0]["commands"][0]["argv"][-1]
    assert [(g["kind"], g["version"]) for g in answers[0]["gaps"]] == [("toolchain_unavailable", ">=1.80")]


def test_every_need_names_the_version_a_failed_install_reports():
    from daodan.core import preparation
    assert all(spec.get("version") for spec in preparation.NEEDS.values())
    lines = preparation.setup(set(preparation.NEEDS))["lines"]
    assert all("DAODAN-MISSING" in line for line in lines)
    for tool in preparation.NATIVE_HOSTS:
        [line] = preparation.toolchains([], required=[tool])["lines"]
        assert f"DAODAN-MISSING {tool}@latest" in line


def test_the_needs_install_as_root_before_the_setup_and_one_into_the_image_keeps_one_root_preparation():
    """`T3.A.6b`: the recipes of `NEEDS` are the tools `container.tool_phase` installs as root, out of the setup that
    then runs as 65532; apt's git installs into the image, which a phase apart would lose: none apart then."""
    from daodan.core import preparation
    first, *_, tools = container_runner.plan("cargo", [command("cargo", needs=["rust"])])
    assert tools == {"lines": [], "caps": []}
    assert "latest rust" in first["argv"][-1]
    first, *_, tools = container_runner.plan("cargo", [command("cargo", needs=["rust", "git"])])
    assert tools is None and all(line in first["argv"][-1] for line in preparation.setup(["git"])["lines"])


def test_an_offline_tool_runs_preparation_when_its_command_needs_a_toolchain(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"Taskfile.yml": "version: '3'\n"})
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        run = container_runner.runner(manifest)
        run([command("task")])
        run([command("task", needs=["go"])])
    plain, build = calls
    assert plain["commands"][0]["phase"] == "prepare"
    assert "latest task" in plain["commands"][0]["argv"][-1]
    assert build["commands"][0]["phase"] == "prepare"
    assert "go@" in build["tools"]["lines"][0]
    assert build["commands"][1]["phase"] == "execute"



def test_cargo_runs_on_the_rust_the_project_states_behind_mise():
    from daodan.core import preparation
    first, *_ = container_runner.plan("cargo", [command("cargo")], [{"tool": "rust", "version": "1.80.0"}])
    assert "install rust@1.80.0" in first["argv"][-1] and first["phase"] == "prepare"
    [line] = [x for x in preparation.toolchains([{"tool": "rust", "version": "1.80.0"}])["lines"] if " install " in x]
    assert "bin-paths rust@1.80.0" in line and " x rust@1.80.0 -- " in line  # rustup's proxies need mise's env


def test_dotnet_runs_on_the_sdk_the_project_states(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"global.json": '{"sdk": {"version": "8.0.404"}}\n'})
    calls, fake = recorder()
    stated = [{"tool": "dotnet", "version": "8.0.404", "declared_in": "global.json"},
              {"tool": "dotnet-target", "version": "net8.0", "declared_in": "a.csproj#TargetFramework"}]
    with mock.patch.object(container, "run_commands", fake):
        answers = container_runner.runner(manifest)([command("dotnet")], toolchains=stated)
    setup = calls[0]["commands"][0]["argv"][2]
    assert " install dotnet@8.0.404 " in setup and "net8.0" not in setup
    assert "dot.net" in calls[0]["registries"]  # where mise takes Microsoft's install script
    assert "gaps" not in answers[0]  # the target framework is not a toolchain to install


def test_the_jvm_build_tools_run_on_the_common_base_with_the_jdk_and_the_jvm_s_home_set(tmp_path, no_download):
    from daodan.core import preparation
    _, manifest = manifest_of(tmp_path, {"pom.xml": "<project/>\n"})
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        for tool in ("maven", "gradle", "sbt"):
            container_runner.runner(manifest)([command(tool, "prepare"), command(tool)])
        container_runner.runner(manifest)([command("dotnet")])
    images = [c["image"] for c in calls]
    assert images[:3] == [preparation.IMAGE] * 3 and images[3] == container_runner.IMAGE
    for call, tool in zip(calls[:3], ("maven", "gradle", "sbt")):
        assert f"{preparation.IN}/mise" in call["inputs"]() and preparation.JDK_IN in call["inputs"]()
        setup = call["commands"][0]["argv"][-1]
        assert preparation.UNPACK_JDK in setup and "latest java" not in setup and f"latest {tool}" in setup
        for given in call["commands"][1:]:  # the JVM takes its home from the account, not HOME: each command is given
            script = given["argv"][2]       # it; the execution's container keeps the state volume, not the link
            assert script == f'{preparation.JAVA_USER_HOME}; exec "$@"' and "-Duser.home=$HOME" in script
            assert given["argv"][-2:] == [tool, "x"]
    assert calls[3]["commands"][1]["argv"] == ["dotnet", "x"]
    calls.clear()
    with mock.patch.object(container, "run_commands", fake):
        container_runner.runner(manifest)([command("maven", "prepare")],
                                          [{"tool": "java", "version": "21", "declared_in": ".java-version"}])
    assert preparation.JDK_IN not in calls[0]["inputs"]()
    assert "install java@21" in calls[0]["commands"][0]["argv"][-1]


def test_jvm_installer_uses_daodans_checksum_verified_mise(tmp_path, monkeypatch):
    from daodan.core import preparation
    asked = []
    monkeypatch.setattr(container_runner, "fetched", lambda url, sha, name: asked.append((url, sha, name))
                        or Path("/host") / name)
    _, manifest = manifest_of(tmp_path, {"pom.xml": "<project/>\n"})
    calls, fake = recorder()
    with mock.patch.object(container, "run_commands", fake):
        container_runner.runner(manifest)([command("maven", "prepare")])
    calls[0]["inputs"]()
    assert asked == [container_runner.JDK, preparation.MISE]


def test_a_gradle_build_that_asks_for_a_newer_jvm_runs_again_on_the_jdk_the_project_states_or_gradle_names(
        tmp_path, no_download):
    """kotlinconf: a plugin of the build needs JVM 21 and Gradle runs on the image's 17. The model runs
    again on the JDK the project states at or above 21 (its devcontainer's), else on the 21 Gradle's error names,
    which is a gap; the second run installs it with mise and Gradle runs on it (JAVA_HOME)."""
    _, manifest = manifest_of(tmp_path, {"settings.gradle.kts": 'rootProject.name = "k"\n'})
    asked = {"returncode": 1, "stdout": "", "stderr": "> Dependency requires at least JVM runtime version 21. This "
                                                      "build uses a Java 17 JVM.\n"}
    image = {"tool": "java", "version": "21", "declared_in": ".devcontainer/devcontainer.json"}
    for stated, installed, kinds in (([], "java@21", ["jdk_from_build_error"]),
                                     ([{**image, "version": "25"}], "java@25", []),
                                     ([{**image, "version": "17"}], "java@21", ["jdk_from_build_error"])):
        calls = []

        def run_commands(project, commands, **options):
            calls.append({"commands": commands, **options})
            answer = asked if len(calls) == 1 else {"returncode": 0, "stdout": "", "stderr": ""}
            return {"state": "done", "root": "/work", "results": [{"returncode": 0, "stdout": "", "stderr": ""},
                                                                  answer]}
        with mock.patch.object(container, "run_commands", run_commands):
            [answer] = container_runner.runner(manifest)([command("gradle", "prepare")], stated)
        assert len(calls) == 2, stated
        initial = calls[0]["commands"][0]["argv"][2]
        assert (f"install java@{stated[0]['version']}" in initial) if (stated and int(stated[0]["version"]) > 17) else (
            preparation.UNPACK_JDK in initial and "latest java" not in initial)
        assert f"install {installed}" in calls[1]["commands"][0]["argv"][2]
        assert "JAVA_HOME" in calls[1]["commands"][1]["argv"][2]
        assert answer["returncode"] == 0
        assert [g["kind"] for g in answer.get("gaps", [])] == kinds
        assert all("JVM runtime version 21" in g["detail"] for g in answer.get("gaps", []))


def test_each_answer_carries_the_memory_limit_of_the_run_it_comes_from_the_run_again_on_a_newer_jdk_too(
        tmp_path, no_download):
    """The gap of a command killed at the memory limit of its run names that limit (`premap._killed`): an answer of the run
    again on the JDK the build asks for has the limit of that run, which the host gave it then."""
    _, manifest = manifest_of(tmp_path, {"settings.gradle.kts": 'rootProject.name = "k"\n'})
    asked = {"returncode": 1, "stdout": "", "stderr": "> Dependency requires at least JVM runtime version 21. This "
                                                      "build uses a Java 17 JVM.\n"}
    ok, killed = ({"returncode": code, "stdout": "", "stderr": ""} for code in (0, 137))
    runs = [{"root": "/work", "memory": 3 * 2**30, "results": [ok, asked, ok]},
            {"root": "/again", "memory": 6 * 2**30, "results": [ok, killed]}]

    def run_commands(project, commands, **options):
        return {"state": "done", **runs.pop(0)}
    with mock.patch.object(container, "run_commands", run_commands):
        answers = container_runner.runner(manifest)([command("gradle", "prepare"), command("gradle", "prepare")])
    assert not runs and [(a["returncode"], a["root"], a["memory"]) for a in answers] == [
        (137, "/again", 6 * 2**30), (0, "/work", 3 * 2**30)]


def configures(manifest, runs, opens=()):
    """The answers of `runner` for a preset's listing, the configure of `app`, whose menu `opens` programs, and the one of
    `lib`, the calls it made."""
    calls, folders = [], ("app", "app", "lib")
    script = ["sh", "-c", container_runner.cmake.SCRIPT, "cmake", "", "key"]
    presets = ["sh", "-c", container_runner.cmake.LISTED, "presets", "key"]
    given = [command("cmake", cwd="app", argv=presets), command("cmake", cwd="app", argv=script, opens=opens),
             command("cmake", cwd="lib", argv=script)]

    def run_commands(project, commands, **options):
        calls.append({"commands": commands, **options})
        return {"state": "done", "root": f"/work{len(calls)}", **copy.deepcopy(runs[len(calls) - 1])}
    with mock.patch.object(container, "run_commands", run_commands):
        answers = container_runner.runner(manifest)(given)
    assert [one["cwd"] for one in calls[0]["commands"][1:]] == list(folders)
    return answers, calls


def said(code, stdout="", stderr=""):
    return {"returncode": code, "stdout": stdout, "stderr": stderr}


def rounds_said(configured, *packages, choices={}, refused=()):
    """What `configure_packages.py` prints for one folder."""
    return said(0, container_runner.configure_packages.MARK + json.dumps(
        {"configured": configured, "packages": packages, "choices": choices, "refused": refused}) + "\n")


def test_a_configure_that_fails_runs_again_on_an_image_with_the_packages_its_tool_did_not_find(tmp_path, no_download):
    """The folder's commands run again where the preparation, root on an image kept for the execution, repeats the
    configure until it passes; the folder whose configure passed does not. The answers have the packages."""
    _, manifest = manifest_of(tmp_path, {"app/CMakeLists.txt": "find_package(Qt6 REQUIRED)\n", "lib/CMakeLists.txt": "\n"})
    first = {"results": [said(0), said(0, "presets"), said(1, stderr="no Qt6"), said(0, "lib")]}
    again = {"results": [said(0), said(0, "presets with Qt"), said(0, "model"), rounds_said(True, "qt6-base-dev")]}
    answers, calls = configures(manifest, [first, again])
    assert [(a["stdout"], a["root"], a.get("packages")) for a in answers] == [
        ("presets with Qt", "/work2", ["qt6-base-dev"]), ("model", "/work2", ["qt6-base-dev"]), ("lib", "/work1", None)]
    assert not any(a.get("gaps") for a in answers)
    assert calls[0]["tools"] is not None and "keep_root" not in calls[0]
    assert calls[1]["tools"] is None and calls[1]["keep_root"] is True  # root: APT installs into the image
    assert set(preparation.ARCHIVES) <= set(calls[1]["registries"])
    setup, listed, configure, rounds = calls[1]["commands"]
    assert setup["phase"] == rounds["phase"] == "prepare" and {listed["phase"], configure["phase"]} == {"execute"}
    assert {one["cwd"] for one in (listed, configure, rounds)} == {"app"}
    assert rounds["argv"] == ["python3", "-I", f"{preparation.IN}/configure_packages.py", container.WORKDIR, preparation.IN,
                              "", *configure["argv"]]
    own = {"configure_packages.py", *container_runner.configure_packages.TABLES.values()}
    assert {f"{preparation.IN}/{name}" for name in own} <= set(calls[1]["inputs"]())


def test_the_files_the_second_run_carries_are_daodan_s_own():
    for url, digest, name in preparation.NEEDS["configure-packages"]["files"]:
        assert container_runner.fetched(url, digest, name).is_file(), name


def test_a_name_in_two_packages_and_a_second_run_that_ends_early_are_gaps(tmp_path, no_download):
    _, manifest = manifest_of(tmp_path, {"app/CMakeLists.txt": "\n", "lib/CMakeLists.txt": "\n"})
    first = {"results": [said(0), said(0), said(1, stderr="no Lua"), said(137)]}  # one killed for memory runs once
    choice = {"results": [said(0), said(0), said(1, stderr="still no Lua"),
                          rounds_said(False, choices={"liblua.so": ["a-dev", "b-dev"]})]}
    answers, calls = configures(manifest, [first, choice])
    assert [a["returncode"] for a in answers] == [0, 1, 137] and answers[1]["stderr"] == "still no Lua"
    [gap] = answers[0]["gaps"]
    assert (gap["kind"], gap["path"]) == ("system_package_unavailable", "app") and "a-dev or b-dev" in gap["detail"]

    # a second run with no end, or whose program stopped (APT refused, an error of its own): the first answers stand
    done = [said(0), said(0), said(0, "model")]
    for second, cause in (({"state": "failed", "cause": "the preparation timed out"}, "the preparation timed out"),
                          ({"state": "timeout"}, f"its commands did not end in their {container_runner.SECONDS} seconds"),
                          ({"results": [*done, said(1, stderr="APT did not install python3-yaml")]}, "python3-yaml"),
                          ({"results": [said(100, stderr="no space left")]}, "no space left")):
        answers, calls = configures(manifest, [first, second])
        assert [(a["returncode"], a["stderr"], a["root"]) for a in answers][1] == (1, "no Lua", "/work1"), cause
        [gap] = answers[0]["gaps"]
        assert gap["kind"] == "system_packages_failed" and "app did not end: " in gap["detail"] and cause in gap["detail"]


def test_the_packages_of_two_folders_add_up_and_a_good_answer_stays(tmp_path, no_download):
    """The rounds of all the folders end before the execution, which configures each on an image with all the packages:
    each has them all, or its program would start without what its answer was read with."""
    _, manifest = manifest_of(tmp_path, {"app/CMakeLists.txt": "\n", "lib/CMakeLists.txt": "\n"})
    first = {"results": [said(0), said(0, "presets"), said(1), said(1)]}
    # `app` that its own rounds left without gettext passes at last with that of `lib`
    for passed in (True, False):
        again = {"results": [said(0), said(1, "worse"), said(0, "app"), said(0, "lib"),
                             rounds_said(passed, "qt6-base-dev"), rounds_said(True, "gettext")]}
        answers, _ = configures(manifest, [first, again])
        assert [(a["stdout"], a.get("packages")) for a in answers] == [
            ("presets", None), ("app", ["qt6-base-dev", "gettext"]), ("lib", ["qt6-base-dev", "gettext"])]


def test_a_preset_that_configured_stays_where_it_fails_with_the_toolkit(tmp_path, no_download):
    """**Example.** The shop's preset `full` asks for a printing library only where it finds Qt, and Ubuntu does not have it.
    The run on the image with Qt loses that preset alone: the listing ends well whatever a preset does."""
    _, manifest = manifest_of(tmp_path, {"app/CMakeLists.txt": "\n", "lib/CMakeLists.txt": "\n"})
    def listing(*presets):
        return said(0, "Available configure presets:\n" + "".join(f"\x1d{name}\n{code}\n{text}\n" for name, code, text in presets))
    first = {"results": [said(0), listing(("full", 0, "model"), ("qt", 1, "no Qt"), ("old", 1, "too old")), said(1), said(0)]}
    again = {"results": [said(0), listing(("full", 1, "no printing"), ("qt", 0, "Qt"), ("old", 1, "still")), said(0, "app"),
                         rounds_said(True, "qt6-base-dev")]}
    answers, _ = configures(manifest, [first, again])
    assert answers[0]["stdout"] == listing(("full", 0, "model"), ("qt", 0, "Qt"), ("old", 1, "still"))["stdout"]


def test_a_configure_whose_restore_failed_gets_no_package_in_place_of_the_declared_ones(tmp_path, no_download):
    """vcpkg could not build `fmt`: that is the cause, and Ubuntu's `libfmt-dev` is not the version the project declares."""
    _, manifest = manifest_of(tmp_path, {"app/CMakeLists.txt": "\n"})
    restore = command("cmake", "prepare", cwd="app", needs=["vcpkg"])
    configure = command("cmake", cwd="app", argv=["sh", "-c", container_runner.cmake.SCRIPT, "cmake", "", "key"])
    # one that passed first and fails in the second run: what the rounds installed is of a build without vcpkg's `fmt`
    lost = {"results": [said(0), said(1, stderr="no download"), said(0, "Ubuntu's fmt"), rounds_said(True, "libfmt-dev")]}
    for code, runs in ((1, 1), (0, 2)):
        results = [{"results": [said(0), said(code), said(1)]}, lost]
        calls = []

        def run_commands(project, commands, **options):
            calls.append(commands)
            return {"state": "done", "root": "/work", **copy.deepcopy(results[len(calls) - 1])}
        with mock.patch.object(container, "run_commands", run_commands):
            answers = container_runner.runner(manifest)([restore, configure])
        assert len(calls) == runs and [a["returncode"] for a in answers] == [code, 1]
        assert not any("packages" in a for a in answers)
        assert [(g["kind"], "no download" in g["detail"]) for g in answers[0].get("gaps", ())] == [
            ("system_packages_failed", True)] * (runs - 1)


def built(*names, before=""):
    """The answer of a configure that builds the programs `names`."""
    return said(0, before + "".join(f"\x1etarget-{name}.json\n" + json.dumps({"type": "EXECUTABLE", "nameOnDisk": name}) for name in names))


def test_a_configure_that_passes_runs_once(tmp_path, no_download):
    """The programs that the menu's entries open are built, by a preset, by the folder's own configure or by another's."""
    _, manifest = manifest_of(tmp_path, {"app/CMakeLists.txt": "\n", "lib/CMakeLists.txt": "\n"})
    runs = [{"results": [said(0), built("desk", before="\x1ddev\n0\n"), built("till"), built("labels")]}]
    answers, calls = configures(manifest, runs, ["till", "labels", "desk"])
    assert len(calls) == 1 and not any("packages" in a for a in answers)


def test_a_configure_that_leaves_out_a_program_of_the_menu_runs_again_with_its_toolkit(tmp_path, no_download):
    """**Example.** The shop builds `till` only where it finds GTK, and its menu entry opens it: the configure passes
    without it, so the rounds look for a toolkit. The other folder, with no entry, does not run again. The rounds know
    the server that this configure builds too, and `labels`, which the other one builds, is not theirs to look for."""
    _, manifest = manifest_of(tmp_path, {"app/CMakeLists.txt": "\n", "lib/CMakeLists.txt": "\n"})
    first = {"results": [said(0), said(0, "presets"), built("server"), built("labels")]}
    again = {"results": [said(0), said(0, "presets"), built("server", "till"), rounds_said(True, "libgtk-4-dev")]}
    answers, calls = configures(manifest, [first, again], ["till", "server", "labels"])
    assert [a.get("packages") for a in answers] == [["libgtk-4-dev"], ["libgtk-4-dev"], None]
    assert answers[1]["stdout"] == built("server", "till")["stdout"]
    assert [one["argv"][5] for one in calls[1]["commands"] if "python3" in one["argv"]] == ["till/server"]


def test_a_run_its_time_limit_ended_is_the_source_s_gap_that_names_the_limit(tmp_path, no_download):
    """The engine ends the execution of a run at its `timeout`, the seconds all its commands have, and writes no cause."""
    _, manifest = manifest_of(tmp_path, {"Cargo.toml": "[package]\nname = 'a'\nversion = '0.1.0'\n"})
    calls = []

    def run_commands(project, commands, **options):
        calls.append(options)
        return {"state": "timeout", "root": "/work",
                "results": [{"returncode": None, "stdout": "", "stderr": ""} for _ in commands]}
    with mock.patch.object(container, "run_commands", run_commands):
        record = premap.write(manifest, sources=(premap.cargo,), runner=container_runner.runner(manifest))
    [gap] = [g for g in record["gaps"] if g["kind"] == "source_failed"]
    assert gap["detail"] == "RuntimeError: the commands of the cargo container run did not end in their 1800 seconds"
    assert [call["timeout"] for call in calls] == [container_runner.SECONDS] and not record["units"]


def test_a_gradle_build_that_fails_runs_once_and_never_opens_the_repositories_its_settings_declare(tmp_path,
                                                                                                    no_download,
                                                                                                    monkeypatch):
    """kotlinconf: a plugin of `pluginManagement` comes from a repository the settings declare, which is
    no registry. The settings record names it before the configure fails (`gradle.retry` lists it, for a preventive
    request), but the runner no longer runs again reaching it by itself: the host opens only once the user approved
    it (`egress`), and the build runs once, whatever its answer."""
    from daodan.core.premap import gradle
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("93.184.216.34", 0))])
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    project, manifest = manifest_of(tmp_path, {"settings.gradle.kts": 'rootProject.name = "k"\n'})
    build ="\x1e" + json.dumps({"kind": "build", "root": "/work", "name": "k", "nested": False, "gradle": "9.9.1",
                                 "projects": [], "repositories": ["https://plugins.gradle.org/m2",
                                                                  "https://maven.example.dev/releases"]})
    failed = {"returncode": 1, "stdout": build + "\n", "stderr": "Could not resolve all artifacts for configuration"
                                                                 " 'classpath'.\n"}
    assert gradle.retry(failed) == ["maven.example.dev", "plugins.gradle.org"]
    assert "retry" not in container_runner.TOOLS["gradle"]
    calls = []

    def run_commands(project, commands, **options):
        calls.append(options)
        return {"state": "done", "root": "/work", "results": [{"returncode": 0, "stdout": "", "stderr": ""}, failed]}
    with mock.patch.object(container, "run_commands", run_commands):
        [answer] = container_runner.runner(manifest)([command("gradle", "prepare")])
    assert len(calls) == 1 and "maven.example.dev" not in calls[0]["registries"]
    assert answer["returncode"] == 1
    [gap] = answer["gaps"]  # the declared repository nobody decided is a request, and the build's result stands
    assert (gap["kind"], gap["hosts"]) == ("approval_required", ["maven.example.dev"])
    assert gap["detail"].startswith("the step ran without hosts the user has not approved: maven.example.dev:443")
    assert [row["host"] for row in egress.pending(str(project.resolve()))] == ["maven.example.dev"]


def test_a_renovate_preset_on_a_host_is_asked_and_once_approved_the_one_run_reaches_it_behind_the_proxy(
        tmp_path, no_download, monkeypatch):
    """A preset Renovate's config extends on GitHub ends the repository when the host is closed (the answer recorded
    on Modal, `fixtures/premap/renovate/ended.json`): the host of the URL it asked at is a request, with the
    `approval_required` gap beside the reader's `model_failed`. Once the user approved it, the extraction, in the
    execution behind the run's proxy that opens it (`container.start_proxy`, `T1.F.3`), runs once: no run again, even
    when its answer still names the host, and no request. Refused, nothing is asked and the extraction runs once:
    `host_denied`, and the reader's gap stays."""
    from daodan.core.premap import renovate
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("140.82.121.6", 0))])
    ended = json.loads((ROOT / "tests/fixtures/premap/renovate/ended.json").read_text(encoding="utf-8"))
    ended = ended["preset"]["answer"]
    project, manifest = manifest_of(tmp_path, {".python-version": "3.12\n", "renovate.json": "{}\n"})
    name = str(project.resolve())
    for reply in (None, "always", "no"):
        monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / f"shared-{reply}"))  # the user's answers, each case its own
        monkeypatch.setattr(egress, "project_file_of", lambda project, reply=reply: tmp_path / f"lists-{reply}.daodan")
        egress.begin(name)  # and no request of the case before, in this process either
        calls = []

        def run_commands(project, commands, **options):
            calls.append({"commands": commands, **options})
            return {"state": "done", "root": "/work", "results": [{"returncode": 0, "stdout": "", "stderr": ""},
                                                                  ended]}
        if reply:
            egress.respond("api.github.com", name, reply)
        with mock.patch.object(container, "run_commands", run_commands):
            [answer] = container_runner.runner(manifest)([command("renovate")])
        kinds = [gap["kind"] for gap in answer.get("gaps", [])]
        assert len(calls) == 1 and calls[0]["commands"][1]["phase"] == "execute"  # the execution, behind the proxy
        if reply == "always":  # open in the run itself: nothing asked, nothing denied, no second run
            assert answer["stdout"] == ended["stdout"] and kinds == [] and not egress.pending(name)
            continue
        assert "api.github.com" not in calls[0]["registries"]
        assert answer["stdout"] == ended["stdout"] and renovate.asked(answer) == ["api.github.com"]
        if reply is None:  # nobody decided: a request of Renovate's, and the gap until the user answers
            [gap] = answer["gaps"]
            assert (gap["kind"], gap["hosts"]) == ("approval_required", ["api.github.com"])
            assert [(row["host"], row["tool"]) for row in egress.pending(name)] == [("api.github.com", "renovate")]
        else:  # refused: no request
            assert kinds == ["host_denied"] and not egress.pending(name)


def test_a_tool_whose_fixed_hosts_ask_does_not_start_and_says_approval_required(tmp_path, no_download, monkeypatch,
                                                                              undecided):
    """The runner stops, before any engine is looked for, at the hosts of the tool (Bazel's GitHub among them) that
    nobody decided (`egress.preflight`), and the pre-map source is `model_not_run` with the gap."""
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("93.184.216.34", 0))])
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    asked = []
    monkeypatch.setattr(container, "find_engine", lambda: asked.append("engine"))
    project, manifest = manifest_of(tmp_path, {"MODULE.bazel": "module(name = 'x')\n"})
    record = premap.write(manifest, sources=(premap.bazel,), runner=container_runner.runner(manifest))
    assert asked == []  # not even an engine was looked for
    kinds = [gap["kind"] for gap in record["gaps"]]
    assert "model_not_run" in kinds and "approval_required" in kinds
    [gap] = [gap for gap in record["gaps"] if gap["kind"] == "approval_required"]
    assert "github.com" in gap["hosts"] and "did not start" in gap["detail"]
    assert "github.com" in [row["host"] for row in egress.pending(str(project.resolve()))]


def test_premap_runner_accepts_manifest_inside_canonical_project_store(tmp_path, no_download, monkeypatch):
    """`T3.C.2`: when the analysis archive lives inside `<project>/.daodan/map` (`MapService`), `premap-runs/` beside the
    manifest is accepted by `container.run_commands` instead of raising `the output folder must be outside the project`."""
    from daodan.core import mcp_service
    project = tmp_path / "repo"
    project.mkdir()
    (project / "app.py").write_text("x = 1\n", encoding="utf-8")
    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    manifest = project / ".daodan/map/runs/r1/snapshot/manifest.sqlite"
    monkeypatch.setattr(container, "find_engine", lambda: (_ for _ in ()).throw(container.Gap("no engine", "start one")))
    monkeypatch.setattr(container, "free_memory", lambda: 64 * 2**30)
    with pytest.raises(container.Gap, match="no engine"):
        container_runner.runner(manifest)([command("noir")])
    assert (manifest.parent / "premap-runs/noir/container-runs.jsonl").is_file()


@pytest.mark.skipif(not SMOKE, reason="set DAODAN_PREMAP_SMOKE=1 to run a real container")
def test_kiri_resolves_a_node_channel_before_restoring_a_moving_npm_tag(tmp_path, undecided, request):
    from daodan.core import preparation, versions
    project, manifest = manifest_of(tmp_path, {
        "package.json": '{"name":"example","dependencies":{"semver":"latest"},"engines":{"node":">=20"}}',
        ".nvmrc": "lts/*\n",
    })
    engine = container.find_engine()
    request.addfinalizer(engine.stop)
    stated = [{"tool": "node", "version": "lts/*", "declared_in": ".nvmrc"},
              {"tool": "node", "version": ">=20", "declared_in": "package.json#engines"}]
    root = str(project.resolve())
    with egress.analysis(root):
        waiting, _ = egress.preflight(root, preparation.toolchains(stated)["hosts"])
        if waiting:
            hosts = [row["host"] for row in waiting]
            egress.reply(root, hosts, "once")
            print(json.dumps({"project": root, "hosts": hosts, "answer": "once"}))
        run = container_runner.runner(manifest, engine=engine, toolchains=stated)
        record = premap.write(manifest, sources=(premap.npm_installed,), runner=run)
        assert record.get("node_installations"), record["gaps"]
        [tree] = record["node_installations"]
        [direct] = [row for row in tree["installed"] if row["direct"]]
        assert direct["tag"] == "latest" and direct["name"] == "semver"
        assert versions.admits("npm", direct["tag"], direct["version"], dist_tags={"latest": direct["available"]})
        print(json.dumps(direct))
