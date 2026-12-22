"""From a project's own files to the security report: a package is compared with the public advisories only where the
files say, or nothing denies, that it comes from the public registry (D09.2). Synthetic projects, no network, no tool:
what a tool answers in Daodan's container is replayed."""
import copy
import gzip
import json
from pathlib import Path

import pytest

from daodan.core import premap, snapshot, technologies
from daodan.core.premap import cargo, module_graph, npm, npm_lock, python_build, renovate, requirements
from daodan.security import scan
from test_security import _feeds, _update

CORP, NPM, PYPI = "https://corp.example", "https://registry.npmjs.org", "https://pypi.org"


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    path = tmp_path_factory.mktemp("catalog") / "security.sqlite3"
    assert all(feed["state"] == "ready" for feed in _update(path, _feeds()).values())
    return path


def record(tmp_path, files, sources, runner=None):
    project, manifest = tmp_path / "project", tmp_path / "map/manifest.sqlite"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text if isinstance(text, str) else json.dumps(text), encoding="utf-8")
    snapshot.read_project(project, manifest)
    facts = premap.write(manifest, sources=sources, runner=runner)
    assert not [gap for gap in facts["gaps"] if gap["kind"] == "source_failed"]
    return manifest, facts


def origins_of(database, name, facts, environment=None, references=(), stack=None):
    """The origins of a package's components, None for one that the public advisories were asked about."""
    report = scan.report(database, stack or {"modules": []}, facts, environment, references=references)
    rows = [row for row in report["components"] if row["name"] == name]
    public = [row for row in rows if "origin" not in row]
    assert all(row["state"] == "unsupported_source" for row in rows if "origin" in row)
    # Every release here is an affected one: the public one is found, or a candidate when only a range is known.
    assert bool(public) == bool(report["findings"] or [row for row in report["unresolved"] if row["candidates"]])
    return {row.get("origin") for row in rows}


INDEX = f"--index-url {CORP}/simple\n"
PROJECT = '[project]\nname="app"\nversion="1"\ndependencies=["requests"]\n'
EXPLICIT = PROJECT.replace("requests", "our-lib") + ('[tool.uv.sources]\nour-lib={index="corp"}\n[[tool.uv.index]]\n'
                                                     f'name="corp"\nurl="{CORP}/simple"\nexplicit=true\n')


def uv_lock(origin, our_lib=None):
    our_lib = our_lib or f'registry = "{origin}/simple"'
    return ('version = 1\n[[package]]\nname = "app"\nversion = "1"\nsource = { virtual = "." }\n'
            f'[[package]]\nname = "requests"\nversion = "2.0.0"\nsource = {{ registry = "{PYPI}/simple" }}\n'
            f'[[package]]\nname = "our-lib"\nversion = "1.9"\nsource = {{ {our_lib} }}\n')


@pytest.mark.parametrize("files,root,importing,origin", [
    # pip reads an index for the whole run: for the file that sets it, those it includes and the constraints.
    ({"svc/requirements.txt": f"{INDEX}-r ../common/requirements.txt\n", "common/requirements.txt": "our-lib==1.9\n"},
     "svc", "svc/main.py", CORP),
    ({"requirements.txt": f"{INDEX}-r deps/base.txt\n", "deps/base.txt": "our-lib==1.9\n",
      "pyproject.toml": f'{PROJECT}[[tool.uv.index]]\nurl="{PYPI}/simple"\ndefault=true\n'}, ".", "main.py", CORP),
    ({"requirements.txt": "-c constraints.txt\nour-lib\n", "constraints.txt": f"{INDEX}our-lib==1.9\n"},
     ".", "main.py", CORP),
    ({"requirements.txt": "-c limits.txt\nour-lib\n", "limits.txt": "our-lib @ git+https://git.example/our-lib@v1.9\n"},
     ".", "main.py", "https://git.example"),
    ({"requirements.in": f"{INDEX}our-lib\n", "requirements.txt":
      "#    pip-compile --no-emit-index-url requirements.in\nour-lib==1.9\n"}, ".", "main.py", CORP),
    # It says nothing of the packages that another file selects.
    ({"requirements.txt": f"--extra-index-url {CORP}/simple\ncorp-lib==1.0\n", "svc/requirements.txt": "our-lib==1.9\n"},
     ".", "svc/main.py", None),
    ({"requirements-dev.txt": f"--extra-index-url {CORP}/simple\ncorp-lib==1.0\n",
      "pyproject.toml": PROJECT.replace("requests", "our-lib==1.9")}, ".", "main.py", None),
    # A lockfile answers for the packages that only it names.
    ({"pyproject.toml": PROJECT, "uv.lock": uv_lock(PYPI), "docs/requirements.txt": "git+https://git.example/theme.git\n"},
     ".", "main.py", None),
    ({"pyproject.toml": PROJECT, "uv.lock": uv_lock(PYPI), "tools/requirements.txt": f"--extra-index-url {CORP}\ntorch\n"},
     ".", "main.py", None),
    ({"pyproject.toml": PROJECT, "uv.lock": uv_lock(CORP)}, ".", "main.py", CORP),  # an extra or a group: no export has it
    ({"pyproject.toml": PROJECT, "uv.lock": uv_lock(PYPI, 'directory = "../our-lib"')}, ".", "main.py", "file:"),
    ({"pyproject.toml": EXPLICIT, "uv.lock": "<<<<<<< HEAD\n"}, ".", "main.py", CORP),
    ({"pyproject.toml": f'{PROJECT}[[tool.uv.index]]\nurl="{CORP}/simple"\n', "uv.lock": uv_lock(PYPI)}, ".", "main.py", None),
    ({"pyproject.toml": f'{PROJECT}[[tool.uv.index]]\nurl="{CORP}/simple"\n', "uv.lock": "<<<<<<< HEAD\n"},
     ".", "main.py", CORP),
    # The environment's file selects the package, wherever the code that imports it stands.
    ({"backend/requirements.txt": f"{INDEX}our-lib==1.9\n"}, ".", "scripts/deploy.py", CORP),
    ({"C#/requirements.txt": f"{INDEX}our-lib==1.9\n"}, ".", "C#/main.py", CORP),
    ({"pyproject.toml": f'{PROJECT}[[tool.pdm.source]]\nname="corp"\nurl="{CORP}/simple"\n'}, ".", "main.py", CORP),
], ids=["shared file", "included file", "constraints", "constraint URL", "compiled file", "nested service",
        "development file", "docs", "tools", "group", "folder", "unreadable lock", "index and lock",
        "index and unreadable lock", "script", "hash folder", "pdm"])
def test_a_python_package_comes_from_the_run_or_the_lock_that_selects_it(
        database, tmp_path, files, root, importing, origin):
    manifest, facts = record(tmp_path, {importing: "import our_lib\n", **files}, (module_graph, python_build, requirements))
    reference = {"manager": "pip", "package": "our-lib", "version": "1.9", "path": importing, "source": "scip-python",
                 "language": "python"}
    environment = {"source": "scip-python", "packages": {root: {"our-lib": "1.9"}}}
    stack = technologies.ensure(manifest, facts=facts)
    assert origins_of(database, "our-lib", facts, environment, [reference], stack) == {origin}
    if "our-lib" in json.dumps(facts.get("packages", ())):  # nothing installed: the declaration says the same
        assert origins_of(database, "our-lib", facts, stack=stack) == {origin}


NAME = "@scope/example"
PACKAGE = {"name": "app", "dependencies": {NAME: "^2.1.0"}}


def package_lock(url, **packages):
    return {"lockfileVersion": 3, "packages": {"": {}, f"node_modules/{NAME}": {"version": "2.1.0", "resolved": url}, **packages}}


def deep_lock(depth=1200):
    level = '{"a": {"version": "1.0.0", "resolved": "%s/a/-/a-1.0.0.tgz", "dependencies": ' % NPM
    return '{"lockfileVersion": 1, "dependencies": ' + level * depth + "{}" + "}}" * depth + "}"


@pytest.mark.parametrize("files,npmrc,origin", [
    # The root's lock names the package, the member's settings say nothing of it.
    ({"package.json": {"name": "root", "workspaces": ["web"]}, "web/package.json": PACKAGE,
      "package-lock.json": package_lock(f"{CORP}/example-2.1.0.tgz")}, {".": [["*", NPM]], "web": []}, CORP),
    ({"web/package.json": PACKAGE, "web/.yarnrc.yml": f'npmRegistryServer: "{CORP}"\n'}, {"web": [["*", NPM]]}, CORP),
    ({"web/package.json": PACKAGE, "web/.yarnrc.yml": 'npmRegistryServer: "${NPM_REGISTRY:-%s}"\n' % NPM}, {}, None),
    ({"web/package.json": PACKAGE, "web/.yarnrc.yml": 'npmRegistryServer: "${NPM_REGISTRY-%s}"\n' % CORP}, {}, CORP),
    ({"web/package.json": PACKAGE, "web/pnpm-workspace.yaml":
      f"packages: [.]\nregistries:\n  default: {NPM}/\n  '@scope': {CORP}/\n"}, {}, CORP),
    ({"web/package.json": PACKAGE, "web/pnpm-workspace.yaml": f"packages: [.]\nregistries:\n  default: {CORP}/\n"}, {}, CORP),
    ({"web/package.json": PACKAGE, "web/pnpm-lock.yaml": f"lockfileVersion: '9.0'\npackages:\n  '{NAME}@file:vendor':\n"
      "    resolution: {directory: vendor, type: directory}\n"}, {}, "file:"),
    ({"web/package.json": PACKAGE, "web/bun.lock": {"packages": {NAME: [
        f"{NAME}@git+https://git.example/example.git#01", {}, "01"]}}}, {}, "https://git.example"),
    ({"web/package.json": PACKAGE, "web/bun.lock": {"packages": {NAME: [
        f"{NAME}@github:scope/example#01", {}, "scope-example-01"]}}}, {}, "https://github.com"),
    ({"web/package.json": PACKAGE, "web/bun.lock": {"packages": {NAME: [f"{NAME}@file:vendor", {}]}}}, {}, "file:"),
    # A fork under another key: its lock says which package it is.
    ({"web/package.json": {"dependencies": {"fork": "git+https://git.example/example.git"}}, "web/package-lock.json":
      package_lock(f"{NPM}/x.tgz", **{f"node_modules/{NAME}": {"version": "1.0.0", "resolved": "git+https://git.example/x#01"},
                                      "node_modules/fork": {"name": NAME, "version": "2.1.0", "resolved": "git+https://git.example/x#01"}})},
     {}, "https://git.example"),
    # A lockfile that is not one npm writes, in another folder, takes nothing away.
    ({"web/package.json": PACKAGE, "bad/package.json": {}, "bad/package-lock.json": {
        "packages": {"node_modules/x": {"name": 123, "version": "1.0.0", "resolved": f"{NPM}/x.tgz"}}}}, {}, None),
    ({"web/package.json": PACKAGE, "bad/package.json": {}, "bad/package-lock.json": deep_lock()}, {}, None),
], ids=["member", "yarn beside npmrc", "yarn variable", "yarn private variable", "pnpm workspace", "pnpm default",
        "pnpm folder", "bun git", "bun github", "bun folder", "fork", "lock name", "deep lock"])
def test_an_npm_package_comes_from_where_its_lock_or_its_settings_take_it(database, tmp_path, files, npmrc, origin):
    def replay(commands, **_):
        return [{"returncode": 0, "stderr": "", "stdout": json.dumps(npmrc[command["cwd"]])}
                if command["argv"] == npm.ORIGINS and command["cwd"] in npmrc
                else {"returncode": 1, "stdout": "", "stderr": "not run"} for command in commands]

    _, facts = record(tmp_path, {"web/index.js": f"import '{NAME}'\n", **files}, (npm_lock, npm), replay)
    facts["node_installations"] = [{"root": "web", "observed_at": 1, "installed": [
        {"name": NAME, "version": "2.1.0", "direct": True, "location": f"node_modules/{NAME}"}]}]
    reference = {"manager": "npm", "package": NAME, "version": "2.1.0", "path": "web/index.js", "source": "scip-typescript",
                 "language": "javascript"}
    assert origins_of(database, NAME, facts, references=[reference]) == {origin}


CRATES = "registry+https://github.com/rust-lang/crates.io-index"
MODEL = Path(__file__).parent / "fixtures/benchmarks/project-model"


@pytest.mark.parametrize("crate,index,origin", [
    ("widget", CRATES, None), ("widget", f"registry+https://user:token@{CORP.partition('//')[2]}/index", CORP),
    ("corp-widget", f"registry+{CORP}/index", CORP), ("other", CRATES, None)])
def test_a_crate_of_a_virtual_workspace_is_the_one_the_lock_names_not_its_key(database, tmp_path, crate, index, origin):
    """The recorded answers of Cargo and Renovate, with one dependency of the workspace, `widget = { package = … }`, from
    another registry. `Cargo.toml` at the root declares it and has no unit."""
    with gzip.open(MODEL / "results/premap-runs/sys-rust-workspace.json.gz") as stream:
        runs = json.load(stream)["runs"]

    def replay(commands, **_):
        answers = []
        for command in commands:
            answer = copy.deepcopy(next((run["result"] for run in runs if run["command"]["argv"] == command["argv"]
                                         and run["command"]["cwd"] == command["cwd"]), None))
            answers.append(answer or {"returncode": 1, "stdout": "", "stderr": "not run"})
            if not (answer and answer["stdout"].startswith("{")):
                continue
            data = json.loads(answer["stdout"])
            for package in data.get("packages", ()):
                if package["name"] == "itoa":
                    package.update(name=crate, version="1.9.9", source=index)
                for need in package["dependencies"]:
                    if need["name"] == "itoa":
                        need.update(name=crate, rename="widget", source=index)
            for file in data.get("repositories", {}).get("local", {}).get("packageFiles", {}).get("cargo", ()):
                for need in file["deps"]:
                    if need["depName"] == "itoa":
                        need.update(depName="widget", packageName=crate, **(
                            {"currentValue": "1.9", "lockedVersion": "1.9.9"} if file["packageFile"] == "Cargo.toml" else {}))
            answer["stdout"] = json.dumps(data)
        return answers

    fixture = MODEL / "fixtures/sys-rust-workspace"
    files = {path.relative_to(fixture).as_posix(): path.read_text() for path in fixture.rglob("*") if path.is_file()}
    manifest, facts = record(tmp_path, files, (cargo, renovate), replay)
    assert "token" not in json.dumps(facts)
    stack = technologies.ensure(manifest, facts=facts)
    report = scan.report(database, stack, facts)
    rows = [row for row in report["components"] if row["ecosystem"] == "crates" and "widget" in row["name"] or row["name"] == crate]
    assert {(row["name"], row.get("origin")) for row in rows} == {(crate, origin)}
    assert bool(report["findings"]) == (crate == "widget" and origin is None)
