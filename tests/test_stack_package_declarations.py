"""The stack step supplies package facts, including declarations outside its technology catalogue."""
import json
from collections import Counter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from test_codebase_map_stack_recognition import snapshot_of

from daodan.core import app_view, confinement, premap, service_registry, stack_analyser, stack_recognition, technologies


SOURCE = f"stack-analyser@{stack_analyser.VERSION}"


def test_stack_keeps_python_constraints_distinct_from_selected_releases():
    item = {"type": "python", "path": "pyproject.toml", "source": "stack-analyser"}
    packages = []
    stack_recognition.found({"declarations": [
        {**item, "name": "Demo_Lib", "version": ">=1, <2"},
        {**item, "name": "other", "version": "^3.1"}]},
        {"entries": []}, {item["path"]}, (), packages=packages)
    assert {row["name"]: row["version"] for row in packages} == {"demo-lib": "<2,>=1", "other": "^3.1"}


def test_only_sited_declarations_cross_the_stack_boundary():
    item = {"type": "npm", "name": "unknown", "path": "package.json", "source": "stack-analyser"}
    packages = []
    _, gaps = stack_recognition.found(
        {"dependencies": [["npm", "guessed", "1.0"]], "childs": [{"declarations": [item]}],
         "declarations": [item, {**item, "path": "../package.json"}, {**item, "line": True},
                          {**item, "path": "vendor/package.json"}, {**item, "source": "other"},
                          {**item, "type": "unknown"}, {**item, "version": []}]},
        {"entries": []}, {"package.json", "vendor/package.json"}, ("vendor",), packages=packages)
    assert packages == [{"ecosystem": "npm", "name": "unknown", "declared_in": "package.json"}]
    assert {"kind": "evidence_malformed", "count": 5} in gaps


def test_recovery_invalidates_the_pre_map_even_with_unchanged_tool_ids(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"package.json": '{"name":"demo"}'})
    sources = (premap.stack_packages,)
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: {"childs": [], "evidence": [], "mentions": [], "hostGaps": []})
    record = stack_recognition.ensure(manifest)
    assert not premap.write(manifest, sources).get("packages")
    assert premap.state(manifest, sources)["state"] == "fresh"
    record.update(packages=[{"ecosystem": "npm", "name": "demo-lib", "declared_in": "package.json"}],
                  package_source=stack_analyser.VERSION)
    stack_recognition._publish(manifest, record)
    assert premap.state(manifest, sources)["state"] == "stale"
    [item] = premap.write(manifest, sources)["packages"]
    assert item["sources"] == [SOURCE]
    for changed in ({"inventory_digest": "different"}, {"package_source": "older"}, {"ran": []}):
        stack_recognition._publish(manifest, {**record, **changed})
        assert not premap.write(manifest, sources).get("packages")


def test_changed_cache_is_never_used_even_with_valid_paths_and_unchanged_inventory(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"package.json": '{"name":"demo"}'})
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "cache"))
    scan = Mock(return_value={"childs": [], "evidence": [], "mentions": [], "hostGaps": [], "declarations": [
        {"source": "stack-analyser", "type": "npm", "name": "real", "path": "package.json"}]})
    monkeypatch.setattr(stack_analyser, "run", scan)
    record = stack_recognition.ensure(manifest)
    target = stack_recognition.path(manifest)
    [original] = record["packages"]
    for edited in ([{**original, "name": "changed"}], [{**original, "declared_in": "../outside"}], [None]):
        target.write_text(json.dumps({**record, "packages": edited}))
        assert stack_recognition.recorded(manifest) == {}
        assert stack_recognition.state(manifest) == "stale"
        assert not premap.write(manifest, (premap.stack_packages,)).get("packages")
        assert stack_recognition.ensure(manifest) == record
    assert scan.call_count == 4
    stack_recognition._receipt(target).unlink()
    assert stack_recognition.recorded(manifest) == {}
    assert stack_recognition.ensure(manifest) == record
    assert scan.call_count == 5


def test_cache_link_is_refused_even_when_its_bytes_are_authentic(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"main.py": "pass"})
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: {"childs": [], "evidence": [], "mentions": [], "hostGaps": []})
    record = stack_recognition.ensure(manifest)
    target = stack_recognition.path(manifest)
    outside = target.rename(tmp_path / "outside")
    try:
        target.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation unavailable")
    assert stack_recognition.recorded(manifest) == {}
    with pytest.raises(confinement.ConfinementError):
        stack_recognition.ensure(manifest)
    assert json.loads(outside.read_bytes()) == record


def test_read_only_cache_loses_trust_on_restart_and_checks_size_before_decoding(tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {"main.py": "pass"})
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: {"childs": [], "evidence": [], "mentions": [], "hostGaps": []})
    monkeypatch.setattr(stack_recognition, "_temporary", {})
    monkeypatch.setattr(stack_recognition, "_receipt", lambda target: manifest / "digest")  # parent is a file
    record = stack_recognition.ensure(manifest)
    assert stack_recognition.recorded(manifest) == record
    with monkeypatch.context() as cap:
        cap.setattr(stack_recognition, "MAX_RECORD_BYTES", 1)
        assert stack_recognition.recorded(manifest) == {}
    stack_recognition._temporary.clear()
    assert stack_recognition.recorded(manifest) == {}


def test_real_cli_keeps_private_git_urls_out_of_the_file(real_stack, tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    url = "git+https://user:example-only@example.org/repo.git"
    (project / "package.json").write_text(json.dumps({"name": "app", "dependencies": {"demo": url}}))
    answer = stack_analyser.run(project)
    assert "example-only" not in json.dumps(answer)
    assert '"dependencies":' not in json.dumps(answer)
    assert '"demo"' in json.dumps(answer)


def test_large_package_join_preserves_sites_conditions_and_source_multiplicity(monkeypatch):
    rows = [{"ecosystem": "pypi", "name": f"Demo_Lib_{i}", "declared_in": "requirements.txt",
             "marker": 'sys_platform == "win32"'} for i in range(2500)]
    copies = [{**row, "name": row["name"].lower().replace("_", "-"), "declared_in": "requirements.txt#L2"}
              for row in reversed(rows)]
    parts = [{"rank": "reader", "source": "a", "facts": {"packages": rows}},
             {"rank": "scanner", "source": "b", "facts": {"packages": copies + [copies[0]]}}]
    original = premap._same
    comparisons = 0

    def counted(*args):
        nonlocal comparisons
        comparisons += 1
        return original(*args)

    monkeypatch.setattr(premap, "_same", counted)
    assert "packages" not in premap.join(parts, for_model=True)
    joined = premap.join(parts)["packages"]
    assert comparisons < 10 * len(rows)
    assert len(joined) == len(rows) + 1 and joined[-1]["sources"] == ["b"]
    assert all(p["sources"] == ["a", "b"] and p["declared_in"].endswith("#L2") for p in joined[:-1])


@pytest.mark.parametrize("workspace, app, library", [
    ("go.work", "./a", "./b"),
    ("a/go.work", ".", "../b"),
])
def test_go_indirect_requirements_from_the_tool_keep_their_role_and_local_boundary(workspace, app, library):
    from daodan.core.premap import go
    from daodan.security import scan

    ctx = SimpleNamespace(inventory=SimpleNamespace(files=[workspace, "a/go.mod", "b/go.mod"]))
    commands = go.commands(ctx)
    work = {"Use": [{"DiskPath": app}, {"DiskPath": library}],
            "Replace": [{"Old": {"Path": "example.org/override"}, "New": {"Path": library}}]}
    requires = [{"Path": "example.org/" + name, "Version": "v1.0.0", "Indirect": True}
                for name in ("external", "b", "local", "remote", "override")]
    replaces = [{"Old": {"Path": "example.org/local"}, "New": {"Path": "../b"}},
                {"Old": {"Path": "example.org/remote", "Version": "v1.0.0"},
                 "New": {"Path": "example.org/fork", "Version": "v1.2.3"}},
                {"Old": {"Path": "example.org/override"}, "New": {"Path": "example.org/wrong", "Version": "v1.0.0"}}]
    results = []
    for command in commands:
        root = command["cwd"]
        module = {"Path": "example.org/" + root, "Dir": "/work/" + root}
        edit = {"Module": module, **({"Require": requires, "Replace": replaces} if root == "a" else {})}
        output = {"go work edit -json": work, "go mod edit -json": edit, "go list -m -json": module,
                  "go env -json GOPROXY": {"GOPROXY": "off"}}.get(" ".join(command["argv"]))
        results.append({"returncode": 0, "root": "/work", "stderr": "",
                        "stdout": json.dumps(output) if output else ""})
    result = go.read(ctx, commands, results)
    assert not result["gaps"]
    facts = result["facts"]
    assert all(unit["depends_on"] == [] for unit in facts["units"])
    declared = {"ecosystem": "go", "declared_in": "a/go.mod", "group": "indirect"}
    assert facts["packages"] == [
        {**declared, "name": "example.org/external", "version": "v1.0.0"},
        {**declared, "name": "example.org/fork", "alias": "example.org/remote", "version": "v1.2.3"}]
    report = scan.report(None, {"modules": []}, facts)
    assert len(report["components"]) == 2
    for row in report["components"]:
        assert row["state"] == "unsupported_ecosystem"
        assert "requirement" in row and "version" not in row
        assert [(s["kind"], s["group"]) for s in row["evidence"]] == [("declared", "indirect")]


def test_mercury_go_indirect_joins_the_native_site_without_a_technology_or_lock(real_stack, tmp_path):
    manifest = snapshot_of(tmp_path, {
        "go.mod": "module example.org/shop\nrequire github.com/gin-gonic/gin v1.9.0 // indirect\n",
        "go.sum": "example.org/other v1.2.3 h1:fake=\n",
    })
    stack = stack_recognition.ensure(manifest)
    assert "stack-analyser" in stack["ran"], stack["gaps"]
    assert "gin" not in {entry["id"] for entry in stack["found"]}
    assert not stack.get("lockfiles")
    [item] = premap.stack_packages.declarations(stack)
    native = {"ecosystem": "go", "name": "github.com/gin-gonic/gin", "version": "v1.9.0",
              "declared_in": "go.mod", "group": "indirect"}
    assert item == native
    [joined] = premap.join([{"rank": "scanner", "source": SOURCE, "facts": {"packages": [item]}},
                            {"rank": "model", "source": "go", "facts": {"packages": [native]}}])["packages"]
    assert joined["group"] == "indirect" and set(joined["sources"]) == {SOURCE, "go"}


def test_real_stack_contributes_packages_once_at_the_right_site(real_stack, tmp_path, monkeypatch):
    manifest = snapshot_of(tmp_path, {
        "web/package.json": '{"name":"web","dependencies":{"outside-catalogue":"^2","local":"workspace:*"}}',
        "api/package.json": '{"name":"api","dependencies":{"outside-catalogue":"^3"}}',
        "service/go.mod": "module example.com/app\nrequire example.com/other v1.2.3\n",
    })
    stack = stack_recognition.ensure(manifest)
    assert "stack-analyser" in stack["ran"], stack["gaps"]
    scan = Mock(side_effect=AssertionError("second scan"))
    monkeypatch.setattr(stack_analyser, "run", scan)
    facts = premap.write(manifest, (premap.stack_packages,))
    assert {(p["ecosystem"], p["name"], p["declared_in"], p["version"]) for p in facts["packages"]} == {
        ("npm", "outside-catalogue", "web/package.json", "^2"),
        ("npm", "outside-catalogue", "api/package.json", "^3"),
        ("go", "example.com/other", "service/go.mod", "v1.2.3")}
    assert len(facts["packages"]) == 3
    assert all(p["sources"] == [SOURCE] for p in facts["packages"])
    assert premap.state(manifest, (premap.stack_packages,))["state"] == "fresh"
    scan.assert_not_called()


def test_real_lockfiles_answer_the_requests_and_say_what_needs_each_release(real_stack, tmp_path):
    from daodan.security import inventory

    manifest = snapshot_of(tmp_path, {
        "web/package.json": '{"name":"web","dependencies":{"acme-ui":"^1.0.0","vue":"^3.5.0"},'
                            '"devDependencies":{"vitest":"^3.2.0"}}',
        "web/yarn.lock": """# yarn lockfile v1


acme-ui@^1.0.0:
  version "1.2.0"
  resolved "https://user:example-only@npm.example.org/acme-ui/-/acme-ui-1.2.0.tgz#0123"

picocolors@^1.0.0:
  version "1.1.1"
  resolved "https://registry.yarnpkg.com/picocolors/-/picocolors-1.1.1.tgz#0123"

vitest@^3.2.0:
  version "3.2.4"
  resolved "https://registry.yarnpkg.com/vitest/-/vitest-3.2.4.tgz#0123"

vue@^3.5.0:
  version "3.5.22"
  resolved "https://registry.yarnpkg.com/vue/-/vue-3.5.22.tgz#0123"
""",
        "jobs/Pipfile": """[[source]]
name = "pypi"
url = "https://pypi.org/simple"
[packages]
acme-lib = {version = "*", index = "acme"}
rich = "*"
""",
        "jobs/Pipfile.lock": json.dumps({
            "_meta": {"sources": [{"name": "pypi", "url": "https://pypi.org/simple"},
                                  {"name": "acme", "url": "https://pypi.example.org/simple"}]},
            "default": {"acme-lib": {"version": "==1.0.0", "index": "acme"}, "rich": {"version": "==14.2.0", "index": "pypi"}},
            "develop": {"rich": {"version": "==14.2.0", "index": "pypi"}}}),
        "old/package.json": '{"name":"old","dependencies":{"express":"^4.0.0"},"devDependencies":{"mocha":"^11.0.0"}}',
        "old/package-lock.json": json.dumps({"lockfileVersion": 1, "dependencies": {
            "express": {"version": "4.21.2"}, "mocha": {"version": "11.7.4", "dev": True}}}),
        "api/pyproject.toml": """[project]
name = "api"
version = "0.1.0"
dependencies = ["requests>=2"]
[dependency-groups]
dev = ["pytest>=9"]
""",
        "api/uv.lock": """version = 1
[[package]]
name = "api"
version = "0.1.0"
source = { editable = "." }
[[package]]
name = "pytest"
version = "8.4.2"
source = { registry = "https://pypi.org/simple" }
[[package]]
name = "requests"
version = "2.32.5"
source = { registry = "https://pypi.org/simple" }
""",
        "broken/uv.lock": "[[package",
    })
    stack = stack_recognition.ensure(manifest)
    assert [gap for gap in stack["gaps"] if gap["kind"] == "lockfile_unreadable"] == [
        {"kind": "lockfile_unreadable", "path": "broken/uv.lock", "reason": "invalid"}]
    facts = premap.write(manifest, (premap.npm_lock, premap.python_build, premap.stack_packages))
    # Mercury reads Yarn's by itself, and SCALIBR's readers the others, npm 6 included.
    assert sorted(row["path"] for row in facts["lockfiles"]) == ["api/uv.lock", "jobs/Pipfile.lock", "old/package-lock.json"]
    assert [row["path"] for row in facts["node_lockfiles"]] == ["web/yarn.lock"]
    assert not [gap for gap in facts["gaps"] if gap["kind"] == "lock_format_unsupported"]
    rows = [one.describe() for one in inventory.components({"modules": []}, facts, None, Counter())]
    assert {(row["name"], row.get("version") or row.get("requirement"), row.get("origin")): row.get("scope") for row in rows} == {
        # Two private packages, which the public registries can have under the same names. The project itself is not one.
        ("acme-ui", "1.2.0", "https://npm.example.org"): ["runtime"],
        ("acme-lib", "1.0.0", "https://pypi.example.org"): ["runtime"],
        ("rich", "14.2.0", None): ["runtime", "dev"],  # Pipenv writes it once for each use
        ("express", "4.21.2", None): ["runtime"], ("mocha", "11.7.4", None): ["dev"],
        ("picocolors", "1.1.1", None): None, ("vue", "3.5.22", None): ["runtime"],
        ("vitest", "3.2.4", None): ["dev"],  # its Yarn descriptor is reachable only from devDependencies
        ("requests", "2.32.5", None): ["runtime"],
        ("pytest", "8.4.2", None): None, ("pytest", ">=9", None): ["dev"]}  # the lockfile is older than the request


def test_lockfiles_that_do_not_fit_together_are_gaps_and_the_scan_stays(real_stack, tmp_path, monkeypatch):
    """Each of these is an ordinary file. Mercury and Daodan count them in the same way, up to the last row."""
    def crates(count):
        names = [f"part-{number}" for number in range(count)]
        return "\n".join(f'[[package]]\nname = "{name}"\nversion = "1.0.0"\n'
                         'source = "registry+https://github.com/rust-lang/crates.io-index"\ndependencies = ['
                         + "".join(f'\n "{other}",' for other in names if other != name) + "\n]\n" for name in names)

    def gems(count):
        return "GEM\n  remote: https://rubygems.org/\n  specs:\n" + "".join(
            f"    gem-{number} (1.0)\n" for number in range(count))

    npm = {"lockfileVersion": 3, "packages": {"node_modules/ms": {"version": "2.1.3"}}}
    manifest = snapshot_of(tmp_path, {
        "a/Cargo.lock": crates(447),  # 447 packages and 199,362 links
        "b/Gemfile.lock": gems(192), "c/Gemfile.lock": gems(190), "d/package-lock.json": json.dumps(npm),
        "e/package-lock.json": json.dumps(npm), "pyproject.toml": '[project]\nname = "shop"\ndependencies = ["flask>=3"]\n'})
    answers = []
    scan = stack_analyser.run
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: answers.append(scan(*a, **kw)) or answers[0])
    stack = stack_recognition.ensure(manifest)

    assert stack["ran"] == ["stack-analyser"] and [row["name"] for row in stack["packages"]] == ["flask"]
    assert [(row["path"], len(row["packages"])) for row in stack["lockfiles"]] == [("a/Cargo.lock", 447), ("c/Gemfile.lock", 190)]
    assert [row["path"] for row in stack["npm_selections"]] == ["d/package-lock.json"]
    assert [gap for gap in stack["gaps"] if gap["kind"] != "host_contract_missing"] == [
        {"kind": "lockfile_unreadable", "path": path, "reason": "too-large"} for path in ("b/Gemfile.lock", "e/package-lock.json")]
    monkeypatch.setattr(stack_analyser, "MAX_LOCK_ROWS", stack_analyser.MAX_LOCK_ROWS - 1)
    with pytest.raises(stack_analyser.Gap, match="exceeds 199999 lockfile rows"):
        stack_analyser._check_size(answers[0])


def test_a_published_crate_that_replace_takes_out_of_the_lock_is_no_package(real_stack, tmp_path):
    """`[replace]` builds the crate of the folder, and Cargo keeps the row of the published one. That row once gave its advisories."""
    crates = "registry+https://github.com/rust-lang/crates.io-index"
    manifest = snapshot_of(tmp_path, {
        "Cargo.toml": '[workspace]\nmembers = ["app"]\n[replace]\n"widget:1.5.0" = { path = "vendor/widget" }\n',
        "app/Cargo.toml": '[package]\nname = "app"\nversion = "0.1.0"\n[dependencies]\nwidget = "1.5"\n', "app/src/lib.rs": "",
        "vendor/widget/Cargo.toml": '[package]\nname = "widget"\nversion = "1.5.0"\n', "vendor/widget/src/lib.rs": "",
        "Cargo.lock": f'''version = 4
[[package]]
name = "app"
version = "0.1.0"
dependencies = ["widget 1.5.0 ({crates})"]
[[package]]
name = "widget"
version = "1.5.0"
[[package]]
name = "widget"
version = "1.5.0"
source = "{crates}"
replace = "widget 1.5.0"
'''})
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, (premap.stack_packages,))
    assert not [lock for lock in facts.get("lockfiles", ()) if lock.get("packages")]
    assert [(row["path"], row["origins"]) for row in facts["package_origins"]] == [(".", {"app": "file:", "widget": "file:"})]


def test_the_lockfiles_of_a_folder_say_together_where_its_packages_come_from():
    """A package of the public registry needs no name, and what the lockfile does not say is left to the settings."""
    rows = [{"path": "api/Pipfile.lock", "ecosystem": "pypi", "packages": [["requests", "2.32.5"]],
             "origins": {"https://pypi.org": ["requests"], "https://pypi.example.org": ["Acme_Lib"]}},
            {"path": "api/pylock.toml", "ecosystem": "pypi", "packages": [["requests", "2.32.5"]],
             "origins": {"https://pypi.org": ["requests"], "file:": ["shared"], "": ["rich"]}},
            {"path": "yarn.lock", "ecosystem": "npm", "packages": [["vue", "3.5.0"]], "ignored": 1,
             "origins": {"": ["vue"], "https://github.com": ["forked"]}},
            {"path": "Gemfile.lock", "ignored": 3}]
    stack = {"package_source": stack_analyser.VERSION, "ran": ["stack-analyser"], "lockfiles": rows}
    facts = premap.stack_packages.run(SimpleNamespace(stack=stack))["facts"]
    assert facts["package_origins"] == [
        {"ecosystem": "pypi", "path": "api", "origins": {
            "==": "https://pypi.org", "acme-lib": "https://pypi.example.org", "rich": "?", "shared": "file:"}},
        {"ecosystem": "npm", "path": ".", "origins": {"forked": "https://github.com", "vue": "?"}}]
    assert facts["lockfiles"] == [{key: row[key] for key in row if key != "origins"} for row in rows]


NPM_LEFT = {"package-lock.json": json.dumps({"lockfileVersion": 3, "packages": {"node_modules/vue": {
    "version": "3.5.10", "resolved": "https://registry.npmjs.org/vue/-/vue-3.5.10.tgz"}}})}
PDM_LEFT = {"Pipfile.lock": json.dumps({"_meta": {"sources": [{"name": "pypi", "url": "https://pypi.org/simple"}]},
                                        "default": {"requests": {"version": "==2.31.0", "index": "pypi"}}})}


@pytest.mark.parametrize("files", [
    {**NPM_LEFT, ".yarnrc.yml": "npmScopes:\n  acme:\n    npmRegistryServer: https://npm.acme.example\n", "yarn.lock": """__metadata:
  version: 8

"@acme/ui@npm:^1.0.0":
  version: 1.2.0
  resolution: "@acme/ui@npm:1.2.0"
  linkType: hard
"""},
    {**NPM_LEFT, "pnpm-workspace.yaml": 'registries:\n  "@acme": https://npm.acme.example\n', "pnpm-lock.yaml": """lockfileVersion: '9.0'

packages:

  '@acme/ui@1.2.0':
    resolution: {integrity: sha512-aa}
"""},
    {**PDM_LEFT, "pyproject.toml": '[[tool.pdm.source]]\nname = "acme"\nurl = "https://pypi.acme.example/simple"\n',
     "pdm.lock": '[[package]]\nname = "acme-lib"\nversion = "1.0.0"\ngroups = ["default"]\n'}], ids=["yarn", "pnpm", "pdm"])
def test_a_lockfile_left_behind_does_not_say_where_the_packages_of_the_other_come_from(real_stack, tmp_path, files):
    """It names the public registry. The lockfile in use holds a private package, whose registry only the settings say."""
    from daodan.security import inventory

    manifest = snapshot_of(tmp_path, {"package.json": "{}", **files})
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, (premap.npm_lock, premap.python_build, premap.stack_packages))
    rows = [one.describe() for one in inventory.components({"modules": []}, facts, None, Counter())]
    assert {row["name"]: row.get("origin") for row in rows} in (
        {"@acme/ui": "https://npm.acme.example", "vue": None}, {"acme-lib": "https://pypi.acme.example", "requests": None})


@pytest.mark.parametrize("files", [
    {**NPM_LEFT, "pnpm-workspace.yaml": "registries:\n  default: https://npm.acme.example\n", "pnpm-lock.yaml": """lockfileVersion: '9.0'

packages:

  vue@3.5.0:
    resolution: {integrity: sha512-aa}
"""},
    {**PDM_LEFT, "pyproject.toml": '[[tool.pdm.source]]\nname = "acme"\nurl = "https://pypi.acme.example/simple"\n',
     "pdm.lock": '[[package]]\nname = "requests"\nversion = "2.32.5"\ngroups = ["default"]\n'}], ids=["npm", "pdm"])
def test_of_two_lockfiles_that_hold_a_package_the_one_that_writes_its_address_says_where_it_comes_from(
        real_stack, tmp_path, files):
    """The settings give a private registry to every package, and one of the lockfiles names the public one. With the
    settings' word nobody would look for the advisories of its release."""
    from daodan.security import inventory

    manifest = snapshot_of(tmp_path, {"package.json": "{}", **files})
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, (premap.npm_lock, premap.python_build, premap.stack_packages))
    rows = [one.describe() for one in inventory.components({"modules": []}, facts, None, Counter())]
    assert sorted((row["name"], row["version"], row.get("origin")) for row in rows) in (
        [("vue", "3.5.0", None), ("vue", "3.5.10", None)], [("requests", "2.31.0", None), ("requests", "2.32.5", None)])


def test_a_public_package_beside_a_private_index_stays_public(real_stack, tmp_path):
    """uv.lock writes both, and step 4 reads them there: the settings do not decide."""
    from daodan.security import inventory

    manifest = snapshot_of(tmp_path, {
        "pyproject.toml": '[[tool.uv.index]]\nname = "acme"\nurl = "https://pypi.acme.example/simple"\n',
        "uv.lock": """version = 1
[[package]]
name = "acme-lib"
version = "1.0.0"
source = { registry = "https://pypi.acme.example/simple" }
[[package]]
name = "requests"
version = "2.32.5"
source = { registry = "https://pypi.org/simple" }
"""})
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, (premap.python_build, premap.stack_packages))
    rows = [one.describe() for one in inventory.components({"modules": []}, facts, None, Counter())]
    assert {row["name"]: row.get("origin") for row in rows} == {"acme-lib": "https://pypi.acme.example", "requests": None}


@pytest.mark.parametrize("target,release,matched", [
    ("@scope/real", "2.1.0", True), ("@scope/real", "1.5.0", False), ("other", "2.1.0", False)])
def test_npm_alias_checks_the_requested_package_and_version(real_stack, tmp_path, monkeypatch, target, release, matched):
    from daodan.security import inventory

    manifest = snapshot_of(tmp_path, {
        "index.js": "export const app = 1",
        "package.json": '{"name":"app","dependencies":{"pretty":"npm:@scope/real@^2"}}',
        "package-lock.json": json.dumps({"lockfileVersion": 3, "packages": {
            "node_modules/pretty": {"name": target, "version": release}}}),
    })
    stack = stack_recognition.ensure(manifest)
    [request] = stack["packages"]
    assert request.get("version") == "^2"
    monkeypatch.setattr(stack_analyser, "npm_aliases", Mock(side_effect=AssertionError("parsed an alias twice")))
    facts = premap.write(manifest, (premap.npm_lock, premap.stack_packages))
    stack_analyser.npm_aliases.assert_not_called()
    [declaration] = facts["packages"]
    assert not declaration.get("conflicts") and declaration["version"] == "^2"
    [unit] = technologies.ensure(manifest, facts=facts)["units"]
    rows = app_view._dependencies(unit)
    assert (rows[0]["name"], rows[0]["version"]) == ("pretty", "^2")
    assert [row["state"] for row in rows] == (["declared_resolved"] if matched else ["declared", "resolved"])
    assert rows[-1]["resolved_version"] == release
    for modules in ([], [unit]):
        evidence = list(inventory.inventory({"modules": modules}, facts, None, Counter()))
        assert [(name, version, site.get("requirement")) for _, name, version, site in evidence
                if site["kind"] == "declared"] == [("@scope/real", *(("2.1.0", "^2") if matched else ("^2", None)))]


def test_alias_groups_and_distinct_import_names_survive_the_merge(real_stack, tmp_path):
    manifest = snapshot_of(tmp_path, {"package.json": json.dumps({
        "dependencies": {"one": "npm:@scope/lib@^1", "two": "npm:@scope/lib@beta"},
        "peerDependencies": {"one": "npm:another@^1"}})})
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, (premap.npm_lock, premap.stack_packages))
    assert sorted((p["name"], p["package_name"], p["group"], p["version"]) for p in facts["packages"]) == [
        ("one", "@scope/lib", "dependencies", "^1"), ("one", "another", "peerDependencies", "^1"),
        ("two", "@scope/lib", "dependencies", "beta")]
    assert all(len(p["sources"]) == 2 and not p.get("conflicts") for p in facts["packages"])


@pytest.mark.parametrize("manager,catalog", [("pnpm", "pnpm-workspace.yaml"), ("yarn", ".yarnrc.yml")])
def test_catalog_alias_keeps_the_request_and_the_member_that_runs_the_cli(real_stack, tmp_path, manager, catalog):
    from daodan.core.entry_points import react_router
    from daodan.core.snapshot_store import open_snapshot

    member = "web/package.json"
    manifest = snapshot_of(tmp_path, {member: '{"devDependencies":{"cli":"catalog:"}}',
                                      catalog: "catalog:\n  cli: 'npm:@react-router/dev@^7'\n",
                                      "package.json": json.dumps({"packageManager": manager + "@1.0.0"})})
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, (premap.npm_lock, premap.stack_packages))
    [request] = facts["packages"]
    assert (request["name"], request["package_name"], request["version"]) == ("cli", "@react-router/dev", "^7")
    assert request["declared_in"] == catalog and request["used_in"] == [member + "#L1"]
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        context.stated = facts
        [command] = react_router.commands(context)
    assert (command["cwd"], command["argv"][-3]) == ("web", "react-router")


def test_an_unconditional_reader_can_confirm_only_the_matching_variant():
    site = {"ecosystem": "pypi", "name": "Demo_Lib", "version": "==2", "declared_in": "pyproject.toml#L3"}
    rows = premap.join([
        {"rank": "reader", "source": "reader", "facts": {"packages": [site]}},
        {"rank": "scanner", "source": SOURCE, "facts": {"packages": [
            {**site, "name": "demo-lib", "version": "==1", "marker": 'sys_platform == "win32"'},
            {**site, "name": "demo-lib", "marker": 'sys_platform != "win32"'}]}}])["packages"]
    assert len(rows) == 2
    assert {p["marker"]: (p["version"], p["sources"]) for p in rows} == {
        'sys_platform == "win32"': ("==1", [SOURCE]),
        'sys_platform != "win32"': ("==2", ["reader", SOURCE])}
    assert not any(p.get("conflicts") for p in rows)


def test_real_workflow_keeps_each_action_ref_and_merges_only_matching_sources(real_stack, tmp_path):
    path = ".github/workflows/test.yml"
    manifest = snapshot_of(tmp_path, {path: "on: push\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n"
                                      "      - uses: org/tool@stable\n      - uses: org/tool@nightly\n"
                                      "      - uses: org/tool@stable\n"})
    stack = stack_recognition.ensure(manifest)
    [nightly] = [p for p in stack["packages"] if p["version"] == "nightly"]
    facts = premap.join([{"rank": "reader", "source": "reader", "facts": {"packages": [nightly]}},
                         {"rank": "scanner", "source": SOURCE, "facts": {"packages": stack["packages"]}}])
    assert len(facts["packages"]) == 2
    assert {p["version"]: p["sources"] for p in facts["packages"]} == {
        "nightly": ["reader", SOURCE], "stable": [SOURCE]}


def test_real_stack_and_pip_keep_both_markers_through_the_view(real_stack, tmp_path):
    manifest = snapshot_of(tmp_path, {
        "requirements.txt": "# conditions\nDemo_Lib==1 ; sys_platform == 'win32'\ndemo-lib>=2,<4 ; sys_platform != 'win32'\n",
        "main.py": "print('demo')\n",
    })
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, (premap.module_graph, premap.requirements, premap.stack_packages))
    assert len(facts["packages"]) == 2
    assert all(SOURCE in p["sources"] and premap.label(premap.requirements) in p["sources"]
               and not p.get("conflicts") for p in facts["packages"])
    stack = technologies.derive(manifest, service_registry.load(), facts)
    [module] = [m for m in stack["units"] if m["libraries"]]
    rows = app_view._dependencies(module)
    assert {(row["source"], row["marker"], row["version"]) for row in rows} == {
        ("requirements.txt:2", 'sys_platform == "win32"', "==1"),
        ("requirements.txt:3", 'sys_platform != "win32"', "<4,>=2")}
    assert all(SOURCE in row["declaration_sources"] for row in rows)
    module["resolved_libraries"] = [{"name": "demo-lib", "ecosystem": "pypi", "version": "1", "direct": True,
                                     "marker": 'sys_platform == "win32"', "path": "uv.lock"}]
    assert {row["marker"]: row["state"] for row in app_view._dependencies(module)} == {
        'sys_platform == "win32"': "declared_resolved", 'sys_platform != "win32"': "declared"}
    module["installed_libraries"] = [{"name": "demo_lib", "ecosystem": "pypi", "version": "1.0", "source": "indexer"}]
    rows = app_view._dependencies(module)
    assert len(rows) == 2
    assert {row["marker"]: row.get("installed_version") for row in rows} == {
        'sys_platform == "win32"': "1.0", 'sys_platform != "win32"': None}
    assert all(SOURCE in row["declaration_sources"] for row in rows)
